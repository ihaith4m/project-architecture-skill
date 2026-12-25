#!/usr/bin/env python3
"""Fail when source code breaks the layer rules in architecture.json.

Standard library only (Python 3.10+). Reads PHP, TypeScript, JavaScript, Vue and Svelte.

    python check_layers.py                      check, exit 1 on violations
    python check_layers.py --write-baseline     accept today's violations, fail only on new ones

Exit codes: 0 clean, 1 violations, 2 the check itself could not run (bad config, no files).
It reads imports, not types: a class reached only through dependency injection strings,
or a PHP name relative to the current namespace, is not seen.
"""
import argparse
import fnmatch
import json
import os
import posixpath
import re
import sys

JS_EXT = (".ts", ".tsx", ".mts", ".cts", ".js", ".jsx", ".mjs", ".cjs", ".vue", ".svelte")
EXTENSIONS = JS_EXT + (".php",)
SKIP_DIRS = {"node_modules", ".git"}
SKIP_AT_ROOT = {"vendor", "dist", "build", "out", "coverage", "storage"}
NODE_BUILTINS = set(
    "assert async_hooks buffer child_process cluster console crypto dgram dns events fs http http2 "
    "https inspector module net os path perf_hooks process querystring readline repl stream "
    "string_decoder timers tls tty url util v8 vm worker_threads zlib".split()
)
CONFIG_KEYS = {"include", "ignore", "aliases", "phpNamespaces", "layers", "modules"}
LAYER_KEYS = {"name", "paths", "mayUse", "external", "denyExternal", "forbid", "why"}
MODULE_KEYS = {"roots", "public", "allowCycles"}


class ConfigError(Exception):
    pass


# ---------------------------------------------------------------- reading source

def mask(source, php):
    """Blank comments and pull string literals out, keeping line numbers.

    Returns (code, strings); each literal becomes "<n>" where n indexes `strings`.
    """
    out, strings = [], []
    i, n = 0, len(source)
    in_code = not php

    def literal(text):
        strings.append(text)
        out.append('"<%d>"' % (len(strings) - 1) + "\n" * text.count("\n"))

    while i < n:
        c = source[i]
        two = source[i:i + 2]
        if not in_code:
            if two == "<?" and source[i:i + 5].lower() != "<?xml":
                i += 5 if source[i:i + 5].lower() == "<?php" else 3 if source.startswith("<?=", i) else 2
                in_code = True
                out.append(";")
            else:
                out.append("\n" if c == "\n" else "")
                i += 1
            continue
        if php and two == "?>":
            in_code = False
            out.append(";")
            i += 2
        elif two == "//" or (php and c == "#" and two != "#["):
            while i < n and source[i] != "\n" and not (php and source.startswith("?>", i)):
                i += 1
        elif two == "/*":
            end = source.find("*/", i + 2)
            end = n if end < 0 else end + 2
            out.append(" " + "\n" * source.count("\n", i, end))
            i = end
        elif php and source.startswith("<<<", i):
            m = re.match(r"<<<[ \t]*(['\"]?)(\w+)\1\r?\n", source[i:])
            end = re.compile(r"^[ \t]*%s\b" % m.group(2), re.M).search(source, i + m.end()) if m else None
            if not end:
                out.append(c)
                i += 1
                continue
            literal(source[i + m.end():end.start()])
            i = end.end()
        elif c in "'\"":
            j = i + 1
            while j < n and source[j] != c and (php or source[j] != "\n"):
                j += 2 if source[j] == "\\" else 1
            literal(source[i + 1:j])
            # An unclosed JS quote is an apostrophe in JSX text: carry on after the line.
            i = j + 1 if j < n and source[j] == c else j
        elif c == "`" and not php:
            j = end_of_template(source, i)
            literal(source[i + 1:j - 1])
            i = j
        elif c == "/" and not php and starts_regex(out):
            m = re.match(r"/(?:\\.|\[(?:\\.|[^\]\\\n])*\]|[^/\\\[\n])+/", source[i:])
            if m:
                literal("")
                i += m.end()
            else:
                out.append(c)
                i += 1
        else:
            out.append(c)
            i += 1
    return "".join(out), strings


def starts_regex(out):
    tail = "".join(out[-12:]).rstrip()
    return not tail or tail[-1] in "(,=:[!&|?{};+-*%~^" or tail.endswith("=>") or bool(re.search(r"\b(return|typeof|case|in|of)$", tail))


def end_of_template(source, i):
    """Index just after the template literal that starts at i, following ${ nested ` }."""
    i += 1
    while i < len(source):
        if source[i] == "\\":
            i += 2
        elif source[i] == "`":
            return i + 1
        elif source.startswith("${", i):
            depth, i = 1, i + 2
            while i < len(source) and depth:
                if source[i] == "`":
                    i = end_of_template(source, i)
                    continue
                depth += {"{": 1, "}": -1}.get(source[i], 0)
                i += 1
        else:
            i += 1
    return i


def script_blocks(source):
    """Keep only <script> bodies of a .vue or .svelte file, with line numbers intact."""
    out, last = [], 0
    for m in re.finditer(r"<script\b[^>]*>(.*?)</script>", source, re.S | re.I):
        out.append("\n" * source.count("\n", last, m.start(1)) + m.group(1) + ";")
        last = m.end(1)
    return "".join(out)


JS_IMPORT = re.compile(
    r'\b(?:import|export)\b(?:(?!\b(?:import|export)\b)[^";])*?\bfrom\s*"<(\d+)>"'
    r'|\bimport\s*"<(\d+)>"'
    r'|\b(?:import|require)\s*\(\s*"<(\d+)>"'
)
PHP_USE = re.compile(r"(?:^|(?<=[;{}]))\s*use\s+(?:function\s+|const\s+)?([\\\w][^;()]*);", re.M)
PHP_INCLUDE = re.compile(
    r'\b(?:include|require)(?:_once)?\b\s*\(?\s*(__DIR__\s*\.\s*|dirname\s*\(\s*__DIR__\s*\)\s*\.\s*)?"<(\d+)>"\s*\)?\s*;')
PHP_FQN = re.compile(r"(?<![\w\\])\\([A-Za-z_]\w*(?:\\\w+)+)")


def line_of(text, pos):
    return text.count("\n", 0, pos) + 1


def imports_of(path, source):
    """Return ([(target, line)], code without strings or comments)."""
    if path.endswith(".php"):
        code, strings = mask(source, True)
        found = []
        for m in PHP_INCLUDE.finditer(code):
            base = "" if not m.group(1) else "../" if "dirname" in m.group(1) else "./"
            found.append(("include:" + base + strings[int(m.group(2))].lstrip("/" if base else ""), line_of(code, m.start())))
        for m in PHP_USE.finditer(code):
            line = line_of(code, m.start(1))
            for name in expand_use(m.group(1)):
                if "\\" in name:
                    found.append((name, line))
        body = PHP_USE.sub(lambda m: "\n" * m.group(0).count("\n") + ";", code)
        found += [(m.group(1), line_of(body, m.start())) for m in PHP_FQN.finditer(body)]
        return found, code
    if path.endswith((".vue", ".svelte")):
        source = script_blocks(source)
    code, strings = mask(source, False)
    found = []
    for m in JS_IMPORT.finditer(code):
        index = next(g for g in m.groups() if g is not None)
        found.append((strings[int(index)], line_of(code, m.end())))
    return found, code


def expand_use(clause):
    clause = re.sub(r"\s+", " ", clause).strip()
    group = re.match(r"^(.*)\{(.*)\}$", clause)
    names = [group.group(1).strip() + p.strip() for p in group.group(2).split(",") if p.strip()] if group \
        else clause.split(",")
    return [re.sub(r"^(function|const) ", "", re.split(r" as ", n.strip(), flags=re.I)[0]).strip().lstrip("\\")
            for n in names]


# ---------------------------------------------------------------- configuration

def glob_regex(pattern):
    out, i = [], 0
    while i < len(pattern):
        if pattern.startswith("**/", i):
            out.append("(?:.*/)?")
            i += 3
        elif pattern.startswith("**", i):
            out.append(".*")
            i += 2
        elif pattern[i] == "*":
            out.append("[^/]*")
            i += 1
        else:
            out.append(re.escape(pattern[i]))
            i += 1
    return re.compile("^" + "".join(out) + "$")


def matches(path, regexes):
    return any(r.match(path) for r in regexes)


def reject_unknown(where, given, allowed):
    unknown = sorted(k for k in given if k not in allowed and not k.startswith("_"))
    if unknown:
        raise ConfigError("%s: unknown key(s) %s; allowed: %s" % (where, ", ".join(unknown), ", ".join(sorted(allowed))))


def need(where, value, kind, of=None):
    names = {dict: "an object", list: "a list", str: "a string"}
    kinds = {str: "strings", dict: "objects"}
    if not isinstance(value, kind) or (of and not all(isinstance(v, of) for v in (value.values() if kind is dict else value))):
        raise ConfigError("%s must be %s%s" % (where, names[kind], " of %s" % kinds[of] if of else ""))
    return value


class Config:
    def __init__(self, root, raw):
        need("architecture.json", raw, dict)
        for k in ("include", "ignore"):
            need(k, raw.get(k, []), list, str)
        for k in ("aliases", "phpNamespaces"):
            need(k, raw.get(k, {}), dict, str)
        need("layers", raw.get("layers", []), list, dict)
        need("modules", raw.get("modules") or {}, dict)
        for k in ("roots", "public"):
            need("modules." + k, (raw.get("modules") or {}).get(k, []), list, str)
        seen = set()
        for layer in raw.get("layers", []):
            need("layer name", layer.get("name", ""), str)
            for k in ("paths", "mayUse", "external", "denyExternal", "forbid"):
                need("layer %r: %s" % (layer.get("name"), k), layer.get(k, []), list, str)
            if layer.get("name") in seen:
                raise ConfigError("layer %r is defined twice" % layer["name"])
            seen.add(layer.get("name"))
        reject_unknown("architecture.json", raw, CONFIG_KEYS)
        self.root = root
        self.include = raw.get("include") or ["src"]
        self.ignore = [glob_regex(p) for p in raw.get("ignore", [])]
        self.aliases = sorted(raw.get("aliases", {}).items(), key=lambda kv: -len(kv[0]))
        self.layers = []
        for layer in raw.get("layers", []):
            reject_unknown("layer %r" % layer.get("name"), layer, LAYER_KEYS)
            if not layer.get("name") or not layer.get("paths"):
                raise ConfigError("every layer needs a name and paths")
            try:
                forbid = [(p, re.compile(p)) for p in layer.get("forbid", [])]
            except re.error as e:
                raise ConfigError("layer %r: bad forbid pattern: %s" % (layer["name"], e))
            self.layers.append(dict(layer, regexes=[glob_regex(p) for p in layer["paths"]], forbid=forbid))
        if not self.layers:
            raise ConfigError("no layers defined")
        names = {l["name"] for l in self.layers}
        for layer in self.layers:
            missing = set(layer.get("mayUse", [])) - names
            if missing:
                raise ConfigError("layer %r: mayUse names unknown layer(s) %s" % (layer["name"], ", ".join(sorted(missing))))
        modules = raw.get("modules") or {}
        reject_unknown("modules", modules, MODULE_KEYS)
        self.module_roots = [posixpath.normpath(r.replace("\\", "/")).strip("/") for r in modules.get("roots", [])]
        self.public = [glob_regex(p) for p in modules.get("public", [])]
        self.allow_cycles = bool(modules.get("allowCycles"))
        self.namespaces = self.read_namespaces(raw.get("phpNamespaces", {}))

    def read_namespaces(self, declared):
        spaces = {}
        composer = os.path.join(self.root, "composer.json")
        if os.path.exists(composer):
            with open(composer, encoding="utf-8-sig") as f:
                data = json.load(f)
            for section in ("autoload", "autoload-dev"):
                for prefix, path in ((data.get(section) or {}).get("psr-4") or {}).items():
                    spaces[prefix] = path[0] if isinstance(path, list) else path
        spaces.update(declared)
        return sorted(((p.strip("\\") + "\\", d.strip("/")) for p, d in spaces.items()), key=lambda kv: -len(kv[0]))

    def layer_of(self, path):
        return next((l for l in self.layers if matches(path, l["regexes"])), None)

    def module_of(self, path):
        """(root/name, path inside the module), or (None, None)."""
        for root in self.module_roots:
            if path.startswith(root + "/"):
                name, _, inside = path[len(root) + 1:].partition("/")
                if inside:
                    return root + "/" + name, inside
        return None, None


# ---------------------------------------------------------------- resolving imports

def find_file(root, path):
    """Turn an import path into the real file it names, or None."""
    path = posixpath.normpath(path)
    stem = re.sub(r"\.([mc]?)jsx?$", "", path)
    candidates = [path] + [b + e for b in (path, stem) for e in JS_EXT] + [path + "/index" + e for e in JS_EXT]
    return next((c for c in candidates if os.path.isfile(os.path.join(root, c))), None)


def resolve(cfg, importer, target):
    """Return ("file", path), ("external", name) or ("unknown", reason)."""
    if target.startswith("include:"):
        # Templates, config files and vendor code are included too, so only files in a layer count.
        name, folder = target[8:], posixpath.dirname(importer)
        path = posixpath.normpath(posixpath.join(folder, name))
        if not name.startswith(".") and not os.path.isfile(os.path.join(cfg.root, path)):
            path = posixpath.normpath(name)
        return ("file", path) if cfg.layer_of(path) else ("skip", path)
    if importer.endswith(".php"):
        for prefix, folder in cfg.namespaces:
            if target.startswith(prefix):
                return "file", posixpath.join(folder, target[len(prefix):].replace("\\", "/") + ".php")
        return "external", target
    target = target.split("?")[0]
    if target.startswith("."):
        path = posixpath.normpath(posixpath.join(posixpath.dirname(importer), target))
        return "file", find_file(cfg.root, path) or path
    for alias, folder in cfg.aliases:
        if target == alias.rstrip("/") or target.startswith(alias if alias.endswith("/") else alias + "/"):
            path = posixpath.normpath(posixpath.join(folder, target[len(alias):].lstrip("/")))
            return "file", find_file(cfg.root, path) or path
    first = target.split("/")[0]
    if target.startswith(("@/", "~/", "#", "$")) or any(
            find_file(cfg.root, posixpath.join(base, target)) for base in cfg.include + ["."]) \
            or ("/" in target and first.lstrip("@") and any(
                os.path.isdir(os.path.join(cfg.root, base, first.lstrip("@"))) for base in cfg.include)):
        return "unknown", "looks like a path alias; add it to \"aliases\""
    name = target[5:] if target.startswith("node:") else target
    return "external", "node:" + name if name.split("/")[0] in NODE_BUILTINS else target


def external_allowed(name, patterns):
    parts = name.split("/")
    package = "/".join(parts[:2] if name.startswith("@") else parts[:1])
    return any(fnmatch.fnmatchcase(name, p) or fnmatch.fnmatchcase(package, p) for p in patterns)


# ---------------------------------------------------------------- checking

def source_files(cfg):
    seen = set()
    for base in cfg.include:
        top = os.path.join(cfg.root, base)
        if not os.path.exists(top):
            raise ConfigError("include path does not exist: %s" % base)
        for folder, dirs, names in os.walk(top):
            real = os.path.realpath(folder)
            if real in seen:  # a symlink or junction back to a folder already walked
                dirs[:] = []
                continue
            seen.add(real)
            at_root = os.path.abspath(folder) == os.path.abspath(cfg.root)
            dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS and not (at_root and d in SKIP_AT_ROOT))
            for name in sorted(names):
                path = os.path.relpath(os.path.join(folder, name), cfg.root).replace(os.sep, "/")
                if name.endswith(EXTENSIONS) and not name.endswith((".d.ts", ".blade.php")) and not matches(path, cfg.ignore):
                    yield path


def check(cfg):
    """Return (number of files, [violation]); a violation is (rule, file, line, target, message)."""
    violations, edges, count = [], {}, 0
    for path in source_files(cfg):
        count += 1
        with open(os.path.join(cfg.root, path), encoding="utf-8-sig", errors="replace") as f:
            source = f.read()
        layer = cfg.layer_of(path)
        if layer is None:
            violations.append(("unassigned", path, 1, "", "belongs to no layer; move it, or add its folder to a layer"))
            continue
        found, code = imports_of(path, source)
        name, why = layer["name"], (" - " + layer["why"]) if layer.get("why") else ""
        for label, regex in layer["forbid"]:
            for m in regex.finditer(code):
                violations.append(("forbidden", path, line_of(code, m.start()), label,
                                   "%s must not contain %r%s" % (name, m.group(0).strip(), why)))
        module, _ = cfg.module_of(path)
        for target, line in found:
            kind, value = resolve(cfg, path, target)
            if kind == "skip":
                continue
            if kind == "unknown":
                violations.append(("alias", path, line, target, "cannot resolve %r: %s" % (target, value)))
            elif kind == "external":
                allowed = layer.get("external")
                if (allowed is not None and not external_allowed(value, allowed)) \
                        or external_allowed(value, layer.get("denyExternal", [])):
                    violations.append(("external", path, line, value, "%s must not use %s%s" % (name, value, why)))
            else:
                if matches(value, cfg.ignore):
                    continue
                other = cfg.layer_of(value)
                other_module, inside = cfg.module_of(value)
                if other is None and posixpath.splitext(value)[1] and not value.endswith(EXTENSIONS):
                    continue  # a stylesheet, image or data file
                if other is None:
                    violations.append(("unassigned", path, line, value, "imports %s, which belongs to no layer" % value))
                elif other is not layer and other["name"] not in layer.get("mayUse", []):
                    violations.append(("layer", path, line, value, "%s must not use %s (%s)%s" % (name, other["name"], value, why)))
                if module and other_module and module != other_module:
                    edges.setdefault(module, {}).setdefault(other_module, (path, line))
                if other_module and module != other_module and cfg.public and not matches(inside, cfg.public) \
                        and (module or other is None):
                    violations.append(("module", path, line, value,
                                       "reaches inside module %s; use its public entry" % other_module))
    if not cfg.allow_cycles:
        violations += module_cycles(edges)
    return count, violations


def module_cycles(edges):
    found, seen = [], set()

    def visit(node, trail):
        for nxt in sorted(edges.get(node, {})):
            if nxt in trail:
                cycle = trail[trail.index(nxt):]
                if frozenset(cycle) not in seen:
                    seen.add(frozenset(cycle))
                    path, line = edges[node][nxt]
                    text = " -> ".join(m.rsplit("/", 1)[1] for m in cycle + [nxt])
                    found.append(("cycle", path, line, " ".join(sorted(cycle)), "modules depend on each other: " + text))
            elif nxt not in done:
                visit(nxt, trail + [nxt])
        done.add(node)

    done = set()
    for start in sorted(edges):
        if start not in done:
            visit(start, [start])
    return found


def key(violation):
    rule, path, _, target, _ = violation
    return "%s|%s|%s" % (rule, path, target)


def main():
    parser = argparse.ArgumentParser(description="Check source code against architecture.json")
    parser.add_argument("--config", default="architecture.json", help="paths inside it are relative to its folder")
    parser.add_argument("--baseline", default="architecture-baseline.json")
    parser.add_argument("--write-baseline", action="store_true", help="accept the violations that exist today")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    sys.setrecursionlimit(10000)
    try:
        with open(args.config, encoding="utf-8-sig") as f:
            raw = json.load(f)
        root = os.path.dirname(os.path.abspath(args.config))
        count, violations = check(Config(root, raw))
        baseline_path = os.path.join(root, args.baseline)
        baseline = set()
        if os.path.exists(baseline_path) and not args.write_baseline:
            with open(baseline_path, encoding="utf-8-sig") as f:
                baseline = set(json.load(f))
        if not all(isinstance(k, str) for k in baseline):
            raise ConfigError("%s must be a list of strings" % args.baseline)
    except (ConfigError, OSError, ValueError) as e:
        print("ERROR: %s" % e)
        return 2
    except Exception as e:  # a bug here must not look like "violations found"
        print("ERROR: the checker failed (%s: %s); please report it" % (type(e).__name__, e))
        return 2
    if count == 0:
        print("ERROR: no source files found under \"include\"; nothing was checked")
        return 2
    if args.write_baseline:
        keys = sorted({key(v) for v in violations})
        try:
            with open(baseline_path, "w", encoding="utf-8") as f:
                json.dump(keys, f, indent=2, ensure_ascii=False)
                f.write("\n")
        except OSError as e:
            print("ERROR: %s" % e)
            return 2
        print("Baseline written: %d accepted violation(s) in %s" % (len(keys), args.baseline))
        return 0
    new = [v for v in violations if key(v) not in baseline]
    for rule, path, line, _, message in sorted(new, key=lambda v: (v[1], v[2])):
        print("%s:%d [%s] %s" % (path, line, rule, message))
    fixed = baseline - {key(v) for v in violations}
    if fixed:
        print("%d baseline entr%s no longer needed; run --write-baseline to drop them"
              % (len(fixed), "y is" if len(fixed) == 1 else "ies are"))
    known = len(violations) - len(new)
    print("%s: %d file(s) checked, %d violation(s)%s"
          % ("FAILED" if new else "OK", count, len(new), ", %d known in baseline" % known if known else ""))
    return 1 if new else 0


if __name__ == "__main__":
    sys.exit(main())
