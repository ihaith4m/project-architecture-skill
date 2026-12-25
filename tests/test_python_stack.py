"""The check shipped for Python projects accepts a sensible project and rejects typical mistakes."""
import importlib.util
import tempfile
import unittest
from pathlib import Path

SOURCE = Path(__file__).resolve().parent.parent / "skills/project-architecture/stacks/python/test_architecture.py"
spec = importlib.util.spec_from_file_location("shipped_check", SOURCE)
shipped = importlib.util.module_from_spec(spec)
spec.loader.exec_module(shipped)

GOOD = {
    "__init__.py": "",
    "__main__.py": "from shop.cli import main",
    "main.py": "from shop.database import connect\nfrom shop.orders.adapters.sqlite_orders import SqliteOrders",
    "cli.py": "import argparse\nfrom shop.main import build\nfrom shop.orders.api import cancel_order",
    "database.py": "import sqlite3",
    "orders/__init__.py": '"""Orders."""',
    "orders/api.py": "from .application.cancel_order import cancel_order",
    "orders/domain/order.py": "from dataclasses import dataclass\nfrom datetime import date",
    "orders/application/cancel_order.py": "from ..domain.order import Order\nfrom shop.customers import api",
    "orders/adapters/sqlite_orders.py": "import sqlite3\nfrom shop.database import connect\nfrom shop.orders.domain import order",
    "customers/api.py": "from shop.customers.customers import Customers",
    "customers/customers.py": "import sqlite3\nfrom shop.customers.sql import queries",
    "customers/sql/queries.py": "from shop.settings import load",
    "customers/migrations/0001_initial.py": "from shop.orders.domain.order import Order",
    "orders/tests/test_order.py": "import sqlite3",
    "orders/application/list_due.py": "def due(invoice, schedule, clock):\n    return invoice.due <= schedule.today and clock.now()",
    "settings.py": "import os",
}
CHECKED = len(GOOD) - 2  # the files under migrations/ and tests/ are not checked
MISTAKES = [
    ("orders/domain/order.py", "import sqlite3", "may not import sqlite3"),
    ("orders/domain/order.py", "from datetime import date\nd = date.today()", "clock"),
    ("orders/domain/order.py", "import datetime as dt\nd = dt.datetime.now()", "clock"),
    ("orders/application/cancel_order.py", "from shop.orders import api", "its own module's api"),
    ("domain/order.py", "import sqlite3", "belongs to no layer"),
    ("__init__.py", "import sqlite3", "keep it empty"),
    ("orders/domain/order.py", "from ..application.cancel_order import cancel_order", "domain may not import"),
    ("orders/application/cancel_order.py", "from shop.orders.adapters.sqlite_orders import SqliteOrders", "application may not import"),
    ("orders/application/cancel_order.py", "from shop.customers.customers import Customers", "application may not import"),
    ("customers/customers.py", "from shop.orders.api import cancel_order", "modules import each other"),
    ("cli.py", "from shop.orders.domain.order import Order", "entry may not import"),
    ("orders/__init__.py", "from .api import cancel_order", "keep it empty"),
    ("utils.py", "", "belongs to no layer"),
]


class PythonCheck(unittest.TestCase):
    def run_check(self, files):
        with tempfile.TemporaryDirectory() as tmp:
            package = Path(tmp) / "shop"
            for name, text in files.items():
                (package / name).parent.mkdir(parents=True, exist_ok=True)
                (package / name).write_text(text, encoding="utf-8")
            return shipped.check(package)

    def test_accepts_a_sensible_project(self):
        self.assertEqual((CHECKED, []), self.run_check(GOOD))
        self.assertEqual([], self.run_check(dict(GOOD, **{"__init__.py": '__version__ = "1.0"'}))[1])
        self.assertEqual([], self.run_check(dict(GOOD, **{"orders/domain/order.py": "# -*- coding: latin-1 -*-\nx = 1"}))[1])

    def test_rejects_mistakes(self):
        for path, text, message in MISTAKES:
            with self.subTest(text or path):
                self.assertIn(message, "\n".join(self.run_check(dict(GOOD, **{path: text}))[1]))


if __name__ == "__main__":
    unittest.main()
