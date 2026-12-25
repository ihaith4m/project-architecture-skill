# TypeScript front ends

The same split applies, with the UI as an entry point.

```
src/
  features/
    checkout/
      index.ts
      model/            state and rules as plain functions, no React or Vue import
      api/              calls to the server, response parsing
      ui/               components and hooks
  components/           buttons, dialogs: know nothing about the business
  app/ (or pages/)      routing: composes features, holds no rules
```

- Components show state and report events. A calculation the business cares about goes in `model/` as a function, where it can be tested without rendering.
- Data from the server belongs in the framework's loader or a query cache. Copying it into a global store creates two versions of the truth.
- Features don't import each other's internals; the page composes them.
- **Next.js and similar**: server and client code sit side by side, so mark server-only modules (`import 'server-only'`). A server action or route handler is a public endpoint: check the user's permission inside it, not only in the page that shows the button. Keep `app/` to routing and composition.
- **A small website** with a few pages and a contact form needs pages, components and one `lib` file per outside service. Don't build modules for it.
