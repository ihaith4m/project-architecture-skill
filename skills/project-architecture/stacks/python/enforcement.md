# Enforcing boundaries: Python

Copy [test_architecture.py](test_architecture.py) into the project's `tests/`, and edit `PACKAGE` and `TOP_LEVEL` at the top. It is an ordinary test with no dependencies and needs Python 3.10 or newer.

It expects the layout of the [guide](guide.md): a package in the project root, modules with `api.py`, and `domain`, `application` and `adapters` folders. It checks:

- layers, public entries and cycles between modules;
- files that belong to no layer, which is why a new top-level file has to be added to `TOP_LEVEL`;
- the inner layers, which may import only the standard library modules that do no input or output. The list is at the top of the file; add a module there when it is plainly harmless, and say so in the change;
- `__init__.py` files, which must stay empty apart from a docstring and names such as `__version__`.

Folders named `tests` or `migrations` are not checked. `TOP_LEVEL` may name a folder as well as a file, for example `"platform": "platform"`.

For Django, or a `src/` layout, use import-linter instead.

## import-linter

If the project already uses it, or prefers a maintained tool. Run `lint-imports` from the project root. In a `layers` contract, higher lines may import lower ones, and `containers` lists only the modules that have these layer folders. The names of the other contract types change between versions, so read its documentation for the one that protects a module's public entry and the one that forbids cycles; this sample covers layers and frameworks only.

```toml
[tool.importlinter]
root_package = "shop"
include_external_packages = true

[[tool.importlinter.contracts]]
name = "Dependencies point inward"
type = "layers"
layers = ["adapters", "application", "domain"]
containers = ["shop.orders"]

[[tool.importlinter.contracts]]
name = "The domain knows no framework"
type = "forbidden"
source_modules = ["shop.orders.domain"]
forbidden_modules = ["django", "sqlalchemy", "requests", "sqlite3"]
```
