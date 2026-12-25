# Bundled checker

[check_layers.py](check_layers.py) needs only Python 3.10 or newer and reads PHP, TypeScript, JavaScript, Vue and Svelte.

1. Copy the stack's `architecture.json` to the project root and edit it to match the real folders.
2. Copy `check_layers.py` into the project, for example to `tools/`, and run `python tools/check_layers.py`. Exit code 0 is clean, 1 means violations, 2 means the check could not run.
3. See it fail once on a deliberate violation.

## Configuration

`architecture.json`, with paths relative to its own folder:

```json
{
  "include": ["src"],
  "ignore": ["**/*.test.ts"],
  "aliases": { "@/": "src/" },
  "phpNamespaces": { "App\\": "app/" },
  "layers": [
    {
      "name": "domain",
      "paths": ["src/modules/*/domain/**"],
      "mayUse": [],
      "external": [],
      "denyExternal": [],
      "forbid": ["\\bprocess\\.env\\b"],
      "why": "rules must run without a framework"
    }
  ],
  "modules": { "roots": ["src/modules"], "public": ["index.ts"], "allowCycles": false }
}
```

| Key | Meaning |
|---|---|
| `include` | folders to read, `["src"]` if left out |
| `ignore` | globs of files to leave out, both as files to check and as import targets |
| `aliases` | path aliases from `tsconfig.json` or the bundler, as prefixes: `"@/": "src/"`, without the `*` that `tsconfig.json` uses. An import that looks like a project path but matches no alias is reported as `[alias]` |
| `paths` | globs; `*` stays within one folder, `**` crosses folders. The first matching layer wins, so list specific layers first |
| `mayUse` | other layers it may import. Its own layer is always allowed |
| `external` | allowed packages or PHP namespaces. Leave it out to allow all; `[]` allows none. Node built-ins are written `node:fs` |
| `denyExternal` | packages refused even so, such as `electron` or `node:*` |
| `forbid` | regular expressions searched in code, with comments and strings removed. For globals and static calls that aren't imports |
| `modules.roots` | the folders whose subfolders are modules |
| `modules.allowCycles` | `true` switches off the report of modules that depend on each other |
| `modules.public` | the files inside a module that other modules may import. Code outside `roots`, such as the wiring, isn't restricted |
| `phpNamespaces` | only needed if `composer.json` has no `psr-4` section |

Any key starting with `_` is ignored, so use `"_note"` for remarks. A source file that belongs to no layer is reported: that is how a new `helpers/` folder gets noticed.

It reads imports, not types. In PHP it follows `use`, fully qualified names, and `include`/`require` with a literal path. It can't see classes resolved from strings, PHP names relative to the current namespace, global PHP classes, or what a framework connects by itself. For PHP projects with Composer, Deptrac sees more.

Each line of output names its rule: `[layer]`, `[external]`, `[forbidden]`, `[module]`, `[cycle]`, `[unassigned]` or `[alias]`.

Not read: `node_modules` and `.git` anywhere; `vendor`, `dist`, `build`, `out`, `coverage` and `storage` directly beside the configuration; `.d.ts` and `.blade.php` files. An imported stylesheet, image or data file is not source and needs no layer. `forbid` runs after strings are removed, so it misses a global used inside a string. A `<script src="...">` in a Vue or Svelte file is not followed.

`--config path/to/architecture.json` reads a configuration elsewhere; paths in it are relative to its folder. `--write-baseline` accepts today's violations in `architecture-baseline.json`, and `--baseline` names another file. A baseline entry is a rule, a file and a target, without a line number: a second import of an accepted target in the same file is not reported as new.

## Existing code

List `legacy` last, because the first matching layer wins, and leave it out of the other layers' `mayUse`:

```json
{ "name": "legacy", "paths": ["app/**"], "mayUse": ["domain", "application", "adapters"] }
```

Then run `python tools/check_layers.py --write-baseline`. From then on it fails only on new violations. Rewrite the baseline after paying off debts, never to silence new code.
