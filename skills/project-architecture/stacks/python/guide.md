# Python

Status: trialled
Builds on: core

## Layout

```
shop/
  __init__.py           empty, here and in every folder
  __main__.py           lets `python -m shop` start the program
  main.py               wiring: settings, database, server start
  cli.py                entry point, if there is a command line
  web.py                entry point, if there is a web server: creates the app, mounts each module's routes
  database.py           plumbing: connection and transactions, knows no business
  orders/
    api.py              public entry: what other modules may import
    domain/             rules: dataclasses and functions, no framework
    application/        place_order.py, cancel_order.py
    adapters/           database, HTTP clients, routes.py
  customers/
    api.py
    customers.py        simple module: one file, no layer folders
tests/
```

With the package in the project root, `python -m shop` and `python -m unittest` work from that folder without installing anything; pytest needs `pythonpath = ["."]` in its settings. Use `src/shop/` for a library, or for a program that is always installed as a package.

In FastAPI or Flask, a route function is an entry point: it parses with the framework's models, calls one action and maps the result. Request and response models stay in `routes.py`; the domain keeps its own dataclasses.

`api.py` exports actions, their errors and the interfaces they need. The wiring imports adapters directly to build them.

In Django, an app is the module. Keep its conventions, put business actions in functions that views, commands and tasks all call, and add a `domain` package only when an app has real rules.

## Rules

- Use `api.py` as the public entry rather than `__init__.py`. Python runs a package's `__init__.py` before anything inside it, so re-exporting there loads the whole module and invites import cycles.
- Frozen dataclasses for values and enums for states. Validation libraries belong at the edge, where outside data enters.
- `typing.Protocol` for an interface the application needs. The adapter doesn't have to inherit from it.
- Read the environment in one settings object, created by the wiring.
- `Decimal` or integer cents for money.
- When an action reads before it writes, SQLite needs the write lock from the start, or two programs both pass the same check and then both write. The `sqlite3` module opens its own transaction only before a write, so connect with `isolation_level=None` and a `timeout`, and run `BEGIN IMMEDIATE` yourself before the first read. Catch "database is locked" (`sqlite3.OperationalError`) as an expected failure, not a crash.
- With `async`, the same layers apply. Don't hold a transaction open across a call to an outside service.

## Example

```python
# orders/domain/order.py
from dataclasses import dataclass, replace
from enum import Enum

class Status(Enum):
    PLACED = "placed"
    SHIPPED = "shipped"
    CANCELLED = "cancelled"

class AlreadyShipped(Exception):
    pass

@dataclass(frozen=True)
class Order:
    id: str
    status: Status

    def cancel(self) -> "Order":
        if self.status is Status.SHIPPED:
            raise AlreadyShipped(self.id)
        return replace(self, status=Status.CANCELLED)

# orders/application/cancel_order.py
from collections.abc import Callable
from typing import Protocol
from shop.orders.domain.order import Order

class Orders(Protocol):
    def update(self, order_id: str, change: Callable[[Order], Order]) -> Order:
        """Load, change and save in one transaction."""

def cancel_order(orders: Orders, order_id: str) -> Order:
    return orders.update(order_id, Order.cancel)
```

## Mistakes to catch

- Work done at import time: a connection opened or a file read at the top of a module.
- An ORM model used as the domain model of a module with real rules, so that no rule can be tested without a database.
- `utils.py` and `helpers.py`.
- Business rules in serializers, signals or middleware.
- Dictionaries with undocumented keys passed between layers.
