# TypeScript

Status: trialled
Builds on: core

## Layout

```
src/
  modules/
    orders/
      index.ts          public entry: exports only what other modules may use
      domain/           rules; imports nothing outside this folder
      application/      place-order.ts, cancel-order.ts, and the interfaces they need
      adapters/         database, HTTP clients, routes
    customers/
      index.ts
      customers.ts      simple module: one or two files, no layer folders
      store.ts
  app/                  wiring: config, server start, routes mounted
  platform/             plumbing several modules' adapters use: database connection, transactions, mailer
  shared/               no business meaning: clock, result type, logger interface
```

A simple module can be two files. Add the layer folders when the rules arrive; `index.ts` stays the same, so nobody else notices.

A script, a small command line tool or an API with a handful of routes needs none of this: a few files in `src/` and one `lib` file per outside service. Add `modules/` when there are two business areas, and `platform/` and `shared/` when a second module needs what they would hold.

When a front end and a back end share one repository, the contract between them (request and response schemas, and the types inferred from them) is a package of its own that imports neither side. Share schemas, never database types.

For servers and APIs read [backend.md](backend.md). For websites and front ends read [web.md](web.md).

## Rules

- `strict: true` from the first commit, plus `noUncheckedIndexedAccess`. Turning them on later is far more work.
- Model states as a union so that impossible combinations don't compile: `{ status: 'shipped'; shippedAt: Date } | { status: 'placed' }`, rather than one type full of optional fields.
- Types vanish at runtime. Anything from the network, a file, storage or IPC needs a schema check before it is called `Order`. `as Order` is a promise nobody verified.
- Turn on `verbatimModuleSyntax`, so that types must be imported with `import type` and a type-only dependency never loads code.
- A module's `index.ts` lists named exports. `export *` makes everything public. Barrels *inside* a module cause import cycles and slow builds; only the module's edge needs one.
- Configure path aliases once (`tsconfig.json`) and mirror them in the layer check, or the check can't see through them.

## Example

```ts
// domain/order.ts
export type OrderStatus = 'placed' | 'shipped' | 'cancelled';
export type Order = Readonly<{ id: string; status: OrderStatus; totalCents: number }>;

export class OrderAlreadyShipped extends Error {
  readonly orderId: string;
  constructor(orderId: string) {
    super(`order ${orderId} has already shipped`);
    this.name = 'OrderAlreadyShipped';
    this.orderId = orderId;
  }
}

export function cancel(order: Order): Order {
  if (order.status === 'shipped') throw new OrderAlreadyShipped(order.id);
  return { ...order, status: 'cancelled' };
}

// application/cancel-order.ts
import { cancel, type Order } from '../domain/order.js';

export interface Orders {
  /** Loads, applies the change and saves as one transaction. Rejects with OrderNotFound. */
  update(id: string, change: (order: Order) => Order): Promise<Order>;
}

export const createCancelOrder = (deps: { orders: Orders }) =>
  (orderId: string) => deps.orders.update(orderId, cancel);

// index.ts
export { createCancelOrder, type Orders } from './application/cancel-order.js';
export { OrderAlreadyShipped } from './domain/order.js';
```

Putting "load, change, save" behind one method keeps the transaction and its locking in the adapter without leaking a transaction object into the application.

## Mistakes to catch

- `types/`, `interfaces/`, `utils/` at the top level. A type belongs with the module that owns it.
- An interface per class "for testing", when passing a plain object would do.
- `any`, or a cast, at exactly the point where outside data enters.
- A module that does work when imported (opens a connection, reads a file). Export a function that the wiring calls.
- Business rules inside `useEffect` or a store's middleware.
