## Architecture

Modules live in `<modules folder>`, one per business area. Each has a single public entry (`<entry file>`); never import anything deeper from another module, and never query another module's tables.

| Module | Owns | Depth | Uses |
|---|---|---|---|
| orders | order rules and the `orders` tables | layered | customers |
| customers | customer records | simple | - |

Inside a layered module, each layer may call only what is listed here:

| Layer | Does | May call | Never |
|---|---|---|---|
| entry points | read input, identify the caller, show the answer | application | the database, a business decision |
| application | one action per file | domain, its own interfaces, other modules' public entry | a web request, a concrete adapter |
| domain | the rules | itself and plain values from `shared` | database, network, clock, environment |
| adapters | database, files, outside services | application, domain, plumbing | a business decision |

- New business action: one file in the owning module's `application/`. Copy `orders/application/<the first action built>`. In a simple module, a function in the module's own file.
- New rule: the owning module's `domain/`, with a test next to the other tests for that file.
- Wiring happens only in `<wiring folder>`.
- The check does not see: `<for example, queries against another module's tables>`.
- Assumed, not confirmed: `<what was decided without the user; delete this line when nothing was>`.

After changing code, run `<check command>`. If it fails, move the code; don't widen the rule.
