# Enforcing boundaries: TypeScript

Use the [bundled checker](../../tools/README.md) with [architecture.json](architecture.json). For a front end laid out as in [web.md](web.md), use [architecture.web.json](architecture.web.json) instead.

A small website or a script without `modules/` needs no boundary check. `tsc --noEmit` and the framework's linter are enough.

Every path alias in `tsconfig.json` or the bundler (`@/`, `@renderer`, `@main`) must also be listed under `aliases`. An alias the checker doesn't know looks like an installed package and passes unchecked.

## dependency-cruiser

`.dependency-cruiser.cjs`. Patterns are regular expressions, and `$1` in `to` is the group captured in `from`:

```js
module.exports = {
  forbidden: [
    { name: 'domain-is-pure', severity: 'error',
      from: { path: '^src/modules/([^/]+)/domain/' },
      to: { pathNot: '^src/modules/$1/domain/' } },
    { name: 'application-stays-inside', severity: 'error',
      from: { path: '^src/modules/([^/]+)/application/' },
      to: { path: '^src/modules/$1/adapters/' } },
    { name: 'modules-use-public-entry', severity: 'error',
      from: { path: '^src/modules/([^/]+)/' },
      to: { path: '^src/modules/[^/]+/', pathNot: ['^src/modules/$1/', '^src/modules/[^/]+/index\\.ts$'] } },
    { name: 'no-circular', severity: 'error', from: {}, to: { circular: true } },
  ],
  options: { tsPreCompilationDeps: true, tsConfig: { fileName: 'tsconfig.json' }, doNotFollow: { path: 'node_modules' } },
};
```

Severity defaults to `warn`, which doesn't fail the run, so set `error`. `tsPreCompilationDeps` makes type-only imports count.

dependency-cruiser needs a TypeScript compiler it can load. With a compiler it cannot use, it behaves as if none were installed, finds no `.ts` modules and passes. TypeScript 7.0 is such a case; dependency-cruiser 18.8 or newer works with TypeScript 7.1 or newer. Whatever the versions, read the summary line: if it reports zero modules, the check did not run. `npx depcruise --info` shows which compilers it found.
