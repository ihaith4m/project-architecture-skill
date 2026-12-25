"""Fails when an import crosses a boundary. Standard library only (Python 3.10+).

Copy into the project's tests, then edit PACKAGE and TOP_LEVEL. Layers inside a module
come from its folders: api.py, domain/, application/, adapters/. Other files directly
in a module make it a simple one.
"""
import ast
import unittest
from graphlib import CycleError, TopologicalSorter
from pathlib import Path

PACKAGE = Path(__file__).resolve().parent.parent / "shop"

# Files and folders directly in the package. A new one has to be added here on purpose.
TOP_LEVEL = {"__main__": "wiring", "main": "wiring", "cli": "entry", "web": "entry",
             "database": "platform", "settings": "platform"}

# Folders that are not checked, wherever they are.
IGNORE = {"tests", "migrations"}
LAYERS = ("domain", "application", "adapters")

MAY_USE = {
    "wiring": {"wiring", "entry", "platform", "adapters", "api"},
    "entry": {"entry", "wiring", "api"},
    "platform": {"platform"},
    "api": {"simple", "application", "domain"},
    "simple": {"simple", "platform", "api"},
    "adapters": {"adapters", "application", "domain", "platform", "api"},
    "application": {"application", "domain", "api"},
    "domain": {"domain"},
}

# The inner layers may import only these from outside the package, and may not read the clock.
INNER = {"domain", "application"}
PURE = {"__future__", "abc", "collections", "contextlib", "dataclasses", "datetime", "decimal",
        "enum", "fractions", "functools", "itertools", "math", "numbers", "operator", "re", "string", "typing"}
CLOCK = {"today", "now", "utcnow"}


def place(name):
    """'shop.orders.domain.order' -> ('orders', 'domain'); an unknown place has layer None."""
    parts = name.split(".")[1:]
    if parts and parts[0] in TOP_LEVEL:
        return None, TOP_LEVEL[parts[0]]
    if len(parts) < 2 or parts[0] in LAYERS:
        return None, None
    if parts[1] in LAYERS:
        return parts[0], parts[1]
    return parts[0], "api" if parts[1:] == ["api"] else "simple"


def imports(tree, name, files):
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            yield from (alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            base = name.split(".")[:-node.level] if node.level else []
            source = ".".join(base + ([node.module] if node.module else []))
            for alias in node.names:
                full = "%s.%s" % (source, alias.name)
                yield full if full in files else source


def dunder(node):
    """__version__ = "1.0" and the like, which an __init__.py may hold."""
    return isinstance(node, ast.Assign) and all(isinstance(t, ast.Name) and t.id.startswith("__") for t in node.targets)


def reads_clock(tree):
    """datetime.now(), date.today() ... on a name imported from datetime; clock.now() on an injected object is fine."""
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module == "datetime":
            names.update(alias.asname or alias.name for alias in node.names)
        elif isinstance(node, ast.Import):
            names.update((alias.asname or alias.name).split(".")[0] for alias in node.names if alias.name == "datetime")
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and node.attr in CLOCK:
            root = node.value
            while isinstance(root, ast.Attribute):
                root = root.value
            if isinstance(root, ast.Name) and root.id in names:
                return True
    return False


def check(package):
    files = {".".join(p.relative_to(package.parent).with_suffix("").parts): p for p in package.rglob("*.py")
             if not IGNORE & set(p.relative_to(package).parts[:-1])}
    problems, graph = [], {}
    for name, path in sorted(files.items()):
        tree = ast.parse(path.read_bytes(), str(path))  # bytes: honours a BOM or a coding line
        if path.name == "__init__.py":
            if any(not isinstance(node, ast.Expr) and not dunder(node) for node in tree.body):
                problems.append("%s: keep it empty; the public entry is api.py" % name)
            continue
        module, layer = place(name)
        if layer is None:
            problems.append("%s: belongs to no layer" % name)
            continue
        for target in sorted(set(imports(tree, name, files))):
            if target.split(".")[0] != package.name:
                if layer in INNER and target.split(".")[0] not in PURE:
                    problems.append("%s: %s may not import %s" % (name, layer, target))
                continue
            other, target_layer = place(target)
            if target_layer not in MAY_USE[layer]:
                problems.append("%s: %s may not import %s" % (name, layer, target))
            elif target_layer == "api" and other == module and layer in MAY_USE["api"]:
                problems.append("%s: imports its own module's api, which imports it back" % name)
            elif module and other and module != other:
                graph.setdefault(module, set()).add(other)
                if target_layer != "api":
                    problems.append("%s: use %s.api, not %s" % (name, other, target))
        if layer in INNER and reads_clock(tree):
            problems.append("%s: %s may not read the clock; pass the time in" % (name, layer))
    try:
        TopologicalSorter(graph).prepare()
    except CycleError as error:
        problems.append("modules import each other: %s" % " -> ".join(error.args[1]))
    return len(files), problems


class Architecture(unittest.TestCase):
    def test_boundaries(self):
        count, problems = check(PACKAGE)
        self.assertGreater(count, 0, "no files were checked")
        self.assertEqual([], problems, "\n" + "\n".join(problems))


if __name__ == "__main__":
    unittest.main()
