"""Tests for check_layers.py. Run from the repository root: python -m unittest discover -s tests"""
import json
import os
import subprocess
import sys
import tempfile
import unittest

SCRIPT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../skills/project-architecture/tools/check_layers.py"))

TS = {
    "include": ["src"],
    "aliases": {"@/": "src/"},
    "layers": [
        {"name": "domain", "paths": ["src/modules/*/domain/**"], "mayUse": [], "external": []},
        {"name": "application", "paths": ["src/modules/*/application/**", "src/modules/*/index.ts"], "mayUse": ["domain"], "external": ["zod"]},
        {"name": "adapters", "paths": ["src/modules/*/adapters/**"], "mayUse": ["application", "domain"]},
        {"name": "app", "paths": ["src/app/**"], "mayUse": ["application", "adapters", "domain"]},
    ],
    "modules": {"roots": ["src/modules"], "public": ["index.ts"]},
}
PHP = {
    "include": ["app"],
    "phpNamespaces": {"App\\": "app/"},
    "layers": [
        {"name": "domain", "paths": ["app/Modules/*/Domain/**"], "external": [], "forbid": ["\\bDB::", "\\benv\\s*\\("]},
        {"name": "application", "paths": ["app/Modules/*/Application/**"], "mayUse": ["domain"], "external": ["Illuminate\\Support\\*"]},
        {"name": "http", "paths": ["app/Http/**"], "mayUse": ["application"]},
    ],
}


class Checker(unittest.TestCase):
    def run_check(self, config, files, *args):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        for path, text in files.items():
            self.write(path, text)
        self.write("architecture.json", config if isinstance(config, str) else json.dumps(config))
        return self.again(*args)

    def write(self, path, text):
        full = os.path.join(self.tmp.name, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8") as f:
            f.write(text)

    def again(self, *args):
        p = subprocess.run([sys.executable, SCRIPT, *args], cwd=self.tmp.name, capture_output=True, text=True, encoding="utf-8")
        self.assertEqual("", p.stderr)
        return p.returncode, p.stdout

    def bad(self, config, files, *expected):
        code, out = self.run_check(config, files)
        self.assertEqual(1, code, out)
        for e in expected:
            self.assertIn(e, out)
        return out

    def ok(self, config, files):
        code, out = self.run_check(config, files)
        self.assertEqual(0, code, out)

    # --- cannot run
    def test_no_files_is_an_error(self):
        code, out = self.run_check(TS, {"src/readme.md": "x"})
        self.assertEqual(2, code)
        self.assertIn("nothing was checked", out)

    def test_missing_folder_bad_json_and_typos(self):
        self.assertEqual(2, self.run_check(TS, {})[0])
        self.assertEqual(2, self.run_check("{", {"src/a.ts": ""})[0])
        code, out = self.run_check(dict(TS, layer=[]), {"src/a.ts": ""})
        self.assertEqual(2, code)
        self.assertIn("unknown key", out)
        c = json.loads(json.dumps(TS)); c["layers"][0]["mayUse"] = ["nope"]
        self.assertEqual(2, self.run_check(c, {"src/a.ts": ""})[0])

    def test_wrong_shapes_cannot_run(self):
        def changed(**keys):
            return dict(TS, **keys)
        one = json.loads(json.dumps(TS)); one["layers"][0]["mayUse"] = "domain"
        two = json.loads(json.dumps(TS)); two["layers"].append(dict(two["layers"][0]))
        for config in ["[]", "null", changed(layers={"a": 1}), changed(layers=["domain"]), changed(aliases=["@/"]),
                       changed(ignore="x"), changed(modules={"roots": "src/modules"}), one, two]:
            with self.subTest(str(config)[:40]):
                code, out = self.run_check(config, {"src/app/a.ts": ""})
                self.assertEqual(2, code, out)
                self.assertIn("ERROR", out)

    def test_module_roots_are_normalised(self):
        files = {"src/modules/a/application/x.ts": "import { y } from '../../b/application/y'", "src/modules/b/application/y.ts": ""}
        for roots in (["./src/modules"], ["src\\modules"], ["src/modules/"]):
            with self.subTest(roots):
                self.bad(dict(TS, modules={"roots": roots, "public": ["index.ts"]}), files, "[module]")

    # --- TypeScript
    def test_folders_named_like_build_output_are_checked(self):
        files = {"src/modules/%s/domain/a.ts" % name: "import fs from 'fs'" for name in ("storage", "coverage", "vendor", "build")}
        out = self.bad(TS, files)
        self.assertEqual(4, out.count("[external]"), out)
        self.ok(TS, {"src/app/a.ts": "", "build/b.ts": "import fs from 'fs'", "node_modules/x/src/c.ts": ""})

    def test_unknown_aliases_are_not_taken_for_packages(self):
        files = {"src/modules/o/domain/a.ts": "", "lib/x.ts": ""}
        for target in ("@modules/o/domain/a", "$lib/x", "src/modules/o/domain/a"):
            with self.subTest(target):
                self.bad(TS, dict(files, **{"src/app/main.ts": "import { x } from '%s'" % target}), "[alias]")
        self.ok(TS, dict(files, **{"src/app/main.ts": "import a from '@scope/pkg/sub'\nimport b from 'react-dom/client'\nimport c from 'lodash/fp'"}))

    def test_stylesheets_images_and_data_are_not_source(self):
        self.ok(TS, {"src/app/App.tsx": "import logo from '../assets/logo.svg'\nimport '../styles/global.css'\nimport pkg from '../../package.json'",
                     "src/assets/logo.svg": "", "src/styles/global.css": "", "package.json": "{}"})
        self.bad(TS, {"src/app/App.tsx": "import { h } from '../utils/helpers'", "src/utils/helpers.ts": ""}, "[unassigned]")

    def test_large_file_without_semicolons_is_fast(self):
        self.ok(TS, {"src/app/big.ts": "\n".join("export const a%d = %d" % (n, n) for n in range(6000))})

    def test_regex_after_an_arrow(self):
        self.bad(TS, {"src/modules/o/domain/a.ts": "const f = (s) => /`/.test(s)\nconst m = require('fs')"}, "a.ts:2 [external]")

    def test_clean_ts(self):
        self.ok(TS, {
            "src/modules/orders/domain/order.ts": "export type Order = { id: string }",
            "src/modules/orders/application/place.ts": "import { Order } from '../domain/order.js'\nimport { z } from 'zod'",
            "src/modules/orders/index.ts": "export * from './application/place'",
            "src/modules/orders/adapters/db.ts": "import fs from 'node:fs'\nimport { Order } from '@/modules/orders/domain/order'",
            "src/modules/billing/application/bill.ts": "import { place } from '../../orders'",
            "src/app/main.ts": "import { db } from '../modules/orders/adapters/db'",
        })

    def test_domain_imports_outward(self):
        self.bad(TS, {"src/modules/o/domain/a.ts": "// hi\n\nimport { x } from '../adapters/db'", "src/modules/o/adapters/db.ts": ""},
                 "src/modules/o/domain/a.ts:3 [layer]")

    def test_every_import_form(self):
        for form in ["import x from 'fs'", 'import "electron"', "import type { A } from 'electron'", "export * from 'electron'",
                     "const e = require('electron')", "const e = await import('electron')", "import {\n a,\n b\n} from 'electron'",
                     "import fs from 'node:fs/promises'", "import x, { type Y } from '@scope/p/sub'"]:
            with self.subTest(form):
                self.bad(TS, {"src/modules/o/domain/a.ts": form}, "[external]")

    def test_not_imports(self):
        for text in ["// import x from 'fs'", "/* import x from 'fs' */", "const s = \"import x from 'fs'\"",
                     "const t = `import x from 'fs' ${a ? `b'` : \"c\"}`", "const r = /import 'fs'/", "const a = b / c; const q = d / e",
                     "const r = /[/'\"]/g; const u = 'x'", "obj.from('fs')"]:
            with self.subTest(text):
                self.ok(TS, {"src/modules/o/domain/a.ts": text})

    def test_import_after_tricky_text(self):
        for text in ["const r = /[/'\"]/g\nimport x from 'fs'", "const J = <p>don't</p>\nimport x from 'fs'",
                     "const t = `${a}`\nimport x from 'fs'", "export const n = 1\nimport x from 'fs'"]:
            with self.subTest(text):
                self.bad(TS, {"src/modules/o/domain/a.tsx": text}, "a.tsx:2 [external]")

    def test_deny_external(self):
        c = {"include": ["src"], "layers": [{"name": "renderer", "paths": ["src/**"], "denyExternal": ["electron", "node:*"]}]}
        self.ok(c, {"src/a.tsx": "import React from 'react'"})
        for name in ("electron", "electron/renderer", "fs", "node:path", "fs/promises"):
            with self.subTest(name):
                self.bad(c, {"src/a.tsx": "import x from '%s'" % name}, "[external]")

    def test_vue(self):
        self.bad(TS, {"src/modules/o/domain/a.vue": "<template>don't</template>\n<script setup lang=\"ts\">\nimport x from 'fs'\n</script>"},
                 "a.vue:3 [external]")
        self.bad(TS, {"src/modules/o/domain/a.vue": "<script lang=\"ts\">\nexport default {}\n</script>\n<script setup lang=\"ts\">\nimport x from 'fs'\n</script>"},
                 "a.vue:5 [external]")

    def test_reaching_inside_module_and_cycle(self):
        out = self.bad(TS, {
            "src/modules/a/application/x.ts": "import { y } from '../../b/application/y'",
            "src/modules/b/application/y.ts": "import { x } from '../../a'",
            "src/modules/a/index.ts": "",
        }, "[module]", "[cycle]", "a -> b -> a")
        self.assertEqual(1, out.count("[cycle]"))

    def test_unassigned_and_unknown_alias(self):
        self.bad(TS, {"src/utils/helpers.ts": ""}, "[unassigned]")
        self.bad(TS, {"src/app/m.ts": "import x from '~/thing'"}, "[alias]")

    # --- PHP
    def test_clean_php(self):
        self.ok(PHP, {
            "app/Modules/Orders/Domain/Order.php": "<?php\nnamespace App\\Modules\\Orders\\Domain;\nfinal class Order { use Helper; function f() { return array_map(function ($a) use ($b) { return $a; }, []); } }",
            "app/Modules/Orders/Application/Place.php": "<?php\nuse App\\Modules\\Orders\\Domain\\Order;\nuse Illuminate\\Support\\Collection;",
            "app/Http/C.php": "<?php\nuse App\\Modules\\Orders\\Application\\Place;\nuse Illuminate\\Http\\Request;",
        })

    def test_php_forms(self):
        for form in ["use Illuminate\\Http\\Request;", "use Illuminate\\Http\\{Request, Response as R};", "$x = new \\Illuminate\\Http\\Request();",
                     "use A\\B, C\\D;", "#[Attr]\nuse Illuminate\\Http\\Request;", "use function A\\b;"]:
            with self.subTest(form):
                self.bad(PHP, {"app/Modules/O/Domain/A.php": "<?php\n" + form}, "[external]")

    def test_php_include(self):
        c = {"include": ["."], "layers": [{"name": "rules", "paths": ["orders/**"]}, {"name": "pages", "paths": ["*.php", "admin/**"], "mayUse": ["rules"]}]}
        good = {"db.php": "<?php", "order.php": "<?php\ninclude 'db.php';\nrequire_once __DIR__ . '/orders/cancel.php';", "admin/x.php": "<?php include '../db.php';",
                "orders/cancel.php": "<?php\nrequire 'fees.php';\nrequire __DIR__ . '/../vendor/autoload.php';\n$t = require __DIR__ . '/../lang/' . $l . '.php';", "orders/fees.php": "<?php"}
        self.ok(c, good)
        for form in ("include '../db.php';", "require_once(__DIR__ . '/../db.php');", "require dirname(__DIR__) . '/db.php';", "$x = include 'db.php';"):
            with self.subTest(form):
                self.bad(c, dict(good, **{"orders/cancel.php": "<?php\n" + form}), "orders/cancel.php:2 [layer]")

    def test_php_layer_and_forbid(self):
        self.bad(PHP, {"app/Modules/O/Domain/A.php": "<?php\nuse App\\Http\\C;\n$a = DB::table('x');\n$k = env('K');", "app/Http/C.php": "<?php"},
                 ":2 [layer]", ":3 [forbidden]", ":4 [forbidden]")

    def test_php_short_and_upper_case_open_tags(self):
        for tag in ("<?", "<?PHP"):
            with self.subTest(tag):
                self.bad(PHP, {"app/Modules/O/Domain/A.php": tag + "\nuse App\\Http\\C;\nDB::x();", "app/Http/C.php": "<?php"},
                         ":2 [layer]", ":3 [forbidden]")
        self.ok(PHP, {"app/Modules/O/Domain/A.php": "<?xml version='1.0'?>\nuse App\\Http\\C; DB::x();\n<?php\n"})

    def test_php_not_code(self):
        for text in ["// DB::x", "# use A\\B;", "/* env('x') */", "$s = 'DB::x';", "$s = <<<SQL\nDB::x use A\\B;\nSQL;\n$y = 1;", "?>\nuse A\\B; DB::x\n<?php"]:
            with self.subTest(text):
                self.ok(PHP, {"app/Modules/O/Domain/A.php": "<?php\n" + text})

    def test_composer_namespaces_and_bom(self):
        c = dict(PHP); c.pop("phpNamespaces")
        self.bad(c, {"composer.json": "\ufeff" + json.dumps({"autoload": {"psr-4": {"App\\": "app/"}}}),
                     "app/Modules/O/Domain/A.php": "\ufeff<?php\nuse App\\Http\\C;"}, "[layer]")

    # --- baseline
    def test_baseline(self):
        a = "src/modules/o/domain/a.ts"
        self.run_check(TS, {a: "import x from 'fs'"})
        self.assertEqual(0, self.again("--write-baseline")[0])
        self.assertEqual(0, self.again()[0])
        self.write(a, "\n\nimport x from 'fs'\nimport y from 'net'")
        code, out = self.again()
        self.assertEqual(1, code)
        self.assertIn("node:net", out)
        self.assertNotIn("must not use node:fs", out)
        self.write(a, "")
        code, out = self.again()
        self.assertEqual(0, code)
        self.assertIn("no longer needed", out)


if __name__ == "__main__":
    unittest.main()
