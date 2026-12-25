"""Each shipped template accepts a sensible project and rejects typical mistakes."""
import os, unittest
import test_check_layers
Base, SCRIPT = test_check_layers.Checker, test_check_layers.SCRIPT
STACKS = os.path.normpath(os.path.join(os.path.dirname(SCRIPT), "../stacks"))
FILES = {"typescript": "typescript/architecture.json", "electron": "electron/architecture.json", "php": "php/architecture.json", "laravel": "php/architecture.laravel.json", "web": "typescript/architecture.web.json"}
def load(n):
    with open(os.path.join(STACKS, FILES[n]), encoding="utf-8") as f: return f.read()
TS_OK = {
 "src/main.ts": "import { start } from './app/server'",
 "src/app/server.ts": "import { createCancel } from '@/modules/orders'\nimport { db } from '../modules/orders/adapters/db'",
 "src/modules/orders/index.ts": "export { createCancel } from './application/cancel'\nexport { X } from './domain/order'",
 "src/modules/orders/domain/order.ts": "export const f = (repo) => repo.fetch(1)",
 "src/modules/orders/application/cancel.ts": "import { f } from '../domain/order.js'\nimport { getCustomer } from '../../customers'\nimport { ok } from '../../../shared/result'",
 "src/modules/orders/adapters/db.ts": "import { db } from '../../../platform/database'\nimport type { Orders } from '../application/cancel'",
 "src/modules/customers/index.ts": "export { getCustomer } from './customers'",
 "src/modules/customers/customers.ts": "import { store } from './store'",
 "src/modules/customers/store.ts": "import pg from 'pg'",
 "src/platform/database.ts": "import pg from 'pg'\nimport { ok } from '../shared/result'",
 "src/shared/result.ts": ""}
EL_OK = {
 "src/shared/ipc.ts": "export const IPC = {}",
 "src/main/index.ts": "import { app } from 'electron'\nimport './ipc/notes'\nimport { Db } from '../modules/notes/adapters/db'",
 "src/main/ipc/notes.ts": "import { save } from '../../modules/notes'\nimport { IPC } from '../../shared/ipc'",
 "src/preload/index.ts": "import { contextBridge } from 'electron'\nimport { IPC } from '../shared/ipc'",
 "src/renderer/App.tsx": "import React from 'react'\nimport './app.css'\nimport type { Note } from '../shared/ipc'",
 "src/modules/notes/index.ts": "export { save } from './application/save'",
 "src/modules/notes/application/save.ts": "import { n } from '../domain/note'\nimport type { Note } from '../../../shared/ipc'",
 "src/modules/notes/domain/note.ts": "",
 "src/modules/notes/adapters/db.ts": "import fs from 'node:fs'\nimport { safeStorage } from 'electron'",
 "src/workers/indexer.ts": "import { save } from '../modules/notes'\nimport { IPC } from '../shared/ipc'"}
WEB_OK = {
 "src/main.tsx": "import { App } from './app/App'",
 "src/app/App.tsx": "import { Checkout } from '@/features/checkout'\nimport { Button } from '../components/Button'",
 "src/features/checkout/index.ts": "export { Checkout } from './ui/Checkout'",
 "src/features/checkout/model/total.ts": "import { ok } from '../../../shared/result'",
 "src/features/checkout/api/orders.ts": "import { total } from '../model/total'",
 "src/features/checkout/ui/Checkout.tsx": "import React from 'react'\nimport { total } from '../model/total'\nimport { Button } from '../../../components/Button'",
 "src/features/cart/index.ts": "",
 "src/features/cart/model/x.ts": "",
 "src/components/Button.tsx": "import React from 'react'",
 "src/shared/result.ts": ""}
PHP_OK = {
 "src/Http/Router.php": "<?php\n$m = $_SERVER['REQUEST_METHOD'];",
 "src/Modules/Orders/Domain/Order.php": "<?php\nuse App\\Modules\\Orders\\Domain\\Status;\nuse App\\Modules\\Orders\\Contracts\\OrderCannotBeCancelled;\nfinal class Order {}",
 "src/Modules/Orders/Contracts/OrderCannotBeCancelled.php": "<?php",
 "src/Kernel.php": "<?php",
 "src/Modules/Orders/Application/Cancel.php": "<?php\nuse App\\Modules\\Orders\\Domain\\Order;\nuse App\\Modules\\Customers\\Contracts\\Customers;",
 "src/Modules/Orders/Infrastructure/PdoOrders.php": "<?php\nuse PDO;\nuse App\\Modules\\Orders\\Application\\Orders;\nfunction f(PDO $p) {}",
 "src/Modules/Orders/Http/C.php": "<?php\nuse App\\Modules\\Orders\\Application\\Cancel;\n$x = $_POST['id'];",
 "src/Modules/Staff/Accounts.php": "<?php\nuse PDO;\nfinal class Accounts { function __construct(private PDO $p) {} }",
 "src/Modules/Staff/Http/Login.php": "<?php\nuse App\\Modules\\Staff\\Accounts;",
 "src/Modules/Customers/Contracts/Customers.php": "<?php"}
LA_OK = {
 "app/Http/Controllers/OrderController.php": "<?php\nuse App\\Actions\\Orders\\Cancel;\nuse App\\Models\\Order;\nuse Illuminate\\Http\\Request;",
 "app/Actions/Orders/Cancel.php": "<?php\nuse App\\Models\\Order;\nuse App\\Jobs\\SendReceipt;\nuse Illuminate\\Support\\Facades\\DB;\nDB::transaction(fn () => 1);",
 "app/Jobs/SendReceipt.php": "<?php\nuse App\\Mail\\ReceiptMail;\nuse App\\Actions\\Orders\\Cancel;",
 "app/Mail/ReceiptMail.php": "<?php\nuse App\\Models\\Order;",
 "app/Events/OrderPlaced.php": "<?php",
 "app/Listeners/NotifyWarehouse.php": "<?php\nuse App\\Events\\OrderPlaced;",
 "app/Livewire/Cart.php": "<?php\nuse App\\Actions\\Orders\\Cancel;",
 "app/Modules/Billing/Domain/Clock.php": "<?php\ninterface Clock { public function now(): \\DateTimeImmutable; }",
 "app/Modules/Billing/Contracts/InvoiceAlreadyPaid.php": "<?php",
 "app/Modules/Billing/Domain/Money.php": "<?php\nuse App\\Modules\\Billing\\Contracts\\InvoiceAlreadyPaid;",
 "app/Modules/Billing/Infrastructure/InvoiceModel.php": "<?php\nuse Illuminate\\Database\\Eloquent\\Model;",
 "app/Modules/Billing/Database/Migrations/2026_01_01_create_invoices.php": "<?php\nuse Illuminate\\Database\\Migrations\\Migration;",
 "app/Modules/Billing/Jobs/ExpireInvoices.php": "<?php\nuse App\\Modules\\Billing\\Application\\Pay;",
 "app/Modules/Billing/Application/Expire.php": "<?php\nuse App\\Modules\\Billing\\Jobs\\ExpireInvoices;",
 "app/Modules/Billing/Http/Show.php": "<?php\nuse App\\Modules\\Billing\\Infrastructure\\InvoiceModel;",
 "app/Modules/Billing/BillingServiceProvider.php": "<?php\nuse App\\Modules\\Billing\\Http\\C;\nuse App\\Modules\\Billing\\Infrastructure\\InvoiceModel;",
 "app/Models/Order.php": "<?php\nuse Illuminate\\Database\\Eloquent\\Model;\nuse App\\Events\\OrderPlaced;",
 "app/Rules/Phone.php": "<?php",
 "app/Exceptions/Handler.php": "<?php\nuse Illuminate\\Http\\Request;",
 "app/Providers/AppServiceProvider.php": "<?php\nuse App\\Actions\\Orders\\Cancel;",
 "app/Modules/Billing/Domain/Invoice.php": "<?php\n$t = $clock->now(); $x = $this->request($y);",
 "app/Modules/Billing/Application/Pay.php": "<?php\nuse App\\Modules\\Billing\\Domain\\Invoice;",
 "app/Modules/Billing/Http/C.php": "<?php\nuse App\\Modules\\Billing\\Application\\Pay;\nuse App\\Http\\Controllers\\Controller;",
 "app/Http/Controllers/Controller.php": "<?php"}
CASES = {
 "typescript": (TS_OK, [("src/modules/orders/domain/order.ts", "import pg from 'pg'", "[external]"), ("src/modules/orders/domain/order.ts", "const r = fetch ('/x')", "[forbidden]"),
   ("src/modules/orders/application/cancel.ts", "import { db } from '../adapters/db'", "[layer]"), ("src/modules/customers/customers.ts", "import { f } from '../orders/domain/order'", "[module]"),
   ("src/modules/customers/customers.ts", "import { c } from '../orders'", "[cycle]"), ("src/modules/orders/domain/order.ts", "const t = new Date()", "[forbidden]"), ("src/modules/orders/application/cancel.ts", "import { db } from '../../../platform/database'", "[layer]"), ("src/platform/database.ts", "import { c } from '../modules/orders'", "[layer]"), ("src/utils/x.ts", "", "[unassigned]")]),
 "electron": (EL_OK, [("src/renderer/App.tsx", "import { ipcRenderer } from 'electron'", "[external]"), ("src/renderer/App.tsx", "import fs from 'fs'", "[external]"), ("src/renderer/App.tsx", "import { dialog } from '@electron/remote'", "[external]"), ("src/renderer/App.tsx", "import { save } from '../modules/notes'", "[layer]"),
   ("src/modules/notes/application/save.ts", "import { app } from 'electron'", "[external]"), ("src/shared/ipc.ts", "import { app } from 'electron'", "[external]"), ("src/preload/index.ts", "import fs from 'node:fs'", "[external]"), ("src/modules/notes/domain/note.ts", "const t = Date.now()", "[forbidden]"), ("src/workers/indexer.ts", "import { x } from '../renderer/App'", "[layer]")]),
 "web": (WEB_OK, [("src/features/checkout/model/total.ts", "import React from 'react'", "[external]"), ("src/features/checkout/ui/Checkout.tsx", "import { x } from '../../cart/model/x'", "[module]"),
   ("src/components/Button.tsx", "import { Checkout } from '../features/checkout'", "[layer]"), ("src/app/App.tsx", "import { total } from '../features/checkout/model/total'", "[layer]"), ("src/features/checkout/helpers.ts", "", "[unassigned]")]),
 "php": (PHP_OK, [("src/Modules/Orders/Domain/Order.php", "<?php\n$x = $_SESSION['u'];", "[forbidden]"), ("src/Modules/Orders/Http/C.php", "<?php\n$p = new PDO('x');", "[forbidden]"),
   ("src/Modules/Orders/Application/Cancel.php", "<?php\nuse App\\Modules\\Customers\\Domain\\Customer;", "[module]"), ("src/Modules/Staff/Accounts.php", "<?php\n$x = $_POST['p'];", "[forbidden]"), ("src/Modules/Orders/Domain/Order.php", "<?php\nfunction f(PDOStatement $s) {}", "[forbidden]"), ("src/helpers.php", "<?php", "[unassigned]")]),
 "laravel": (LA_OK, [("app/Http/Controllers/OrderController.php", "<?php\nDB::table('x');", "[forbidden]"), ("app/Actions/Orders/Cancel.php", "<?php\nuse App\\Http\\Requests\\R;", "[layer]"), ("app/Actions/Orders/Cancel.php", "<?php\n$u = request()->user();", "[forbidden]"),
   ("app/Modules/Billing/Domain/Invoice.php", "<?php\nuse Illuminate\\Support\\Carbon;", "[external]"), ("app/Modules/Billing/Domain/Invoice.php", "<?php\n$t = now();", "[forbidden]"), ("app/Modules/Billing/Domain/Invoice.php", "<?php\nuse App\\Modules\\Billing\\Infrastructure\\InvoiceModel;", "[layer]"),
   ("app/Jobs/SendReceipt.php", "<?php\nDB::table('x');", "[forbidden]"), ("app/Actions/Orders/Cancel.php", "<?php\nuse Illuminate\\Http\\Request;", "[external]"),
   ("app/Http/Controllers/OrderController.php", "<?php\n$k = env('KEY');", "[forbidden]"), ("app/Models/Order.php", "<?php\nuse Illuminate\\Http\\Request;", "[external]"), ("app/Modules/Billing/Infrastructure/InvoiceModel.php", "<?php\nuse App\\Modules\\Billing\\Http\\C;", "[layer]"), ("app/Helpers/x.php", "<?php", "[unassigned]")])}
class Templates(unittest.TestCase):
    run_check, write, again = Base.run_check, Base.write, Base.again
    def test_templates(self):
        for name, (good, mistakes) in CASES.items():
            with self.subTest(name):
                code, out = self.run_check(load(name), good); self.assertEqual(0, code, out)
            for path, text, rule in mistakes:
                with self.subTest(name + " " + text):
                    code, out = self.run_check(load(name), dict(good, **{path: text})); self.assertEqual(1, code, out); self.assertIn(rule, out)
del Base  # otherwise unittest would run the checker tests a second time
if __name__ == "__main__": unittest.main()