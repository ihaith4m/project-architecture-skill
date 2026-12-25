# TypeScript back ends

- Route handlers parse input with a schema (Zod, Valibot, or whatever the project has), call one action and map the result to a status code. Expected errors are mapped to responses in one place.
- Read `process.env` in one config file that validates at startup and exports a typed object. A missing setting should stop the app at boot, not fail at midnight.
- Pass dependencies as arguments (`createCancelOrder({ orders })`). A DI container earns its place only if the framework brings one, as NestJS does.
- In NestJS, a Nest module is the business module. Its `exports` control what other modules can inject, not what they can import, so keep an `index.ts` that re-exports the module class and the exported providers, and import only that from outside. Keep decorators out of `domain`. For `application`, either register actions with `useFactory` in the module file so that they need no decorator, or add `"@nestjs/common"` to that layer's `external` list in `architecture.json`. The `*.module.ts` file is wiring: put it in `adapters/`.
- An ORM's generated types are the database's shape. Let them travel through a simple module; in a layered one, map them in the adapter so a column rename stops there.
