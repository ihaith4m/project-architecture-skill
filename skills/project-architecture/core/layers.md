# Depth and layers

Depth is chosen for each module, not for the whole project. A settings screen and a pricing engine in one app deserve different treatment.

| Depth | Use when | Shape |
|---|---|---|
| **Simple** | Data goes in and comes out; rules are "required" and "unique" | Entry point → one function or class per business action → database, through the framework or with plain queries in the module's one file |
| **Layered** | There are real rules: states, calculations, permissions, several records changing together | `domain` (rules), `application` (actions), `adapters` (database, files, outside services) |

Start simple and deepen a module when a rule shows up. Going from simple to layered inside one module is cheap when its public entry stays the same, which is why the module boundary matters more than the layers.

## Layers

Inside a layered module, dependencies point inward:

```
entry points (HTTP, CLI, jobs, IPC, UI)  →  application  →  domain
adapters (database, files, APIs)         →  application  →  domain
```

- **domain**: the rules, as plain code. It uses its own files and the plain values in `shared`, and nothing else: no framework, database, network, clock or environment, so it can be tested in milliseconds and read without knowing the framework. Date types are fine; reading the current time is not, so pass it in.
- **application**: one unit per thing a user does, named for it: `CancelOrder`, not `OrderService` with fifteen methods. It loads, asks the domain to decide, and saves.
- **adapters**: translate between the outside and the application. No business decisions.
- **entry points**: every way into the program, a queued job or a scheduled task as much as a web request. They validate the shape of the input, establish who is calling, call one action and format the answer. If an entry point has an `if` about the business, that rule belongs further in, because the next entry point will forget it. Some stacks keep entry points in the adapters folder; what differs is the rule, not necessarily the folder.
- **one place wires it together** (container, `main`). It reads configuration and secrets once and passes them in. Nothing else constructs its own database client, and nothing else may import another module's adapters.

## Transactions

The check and the write it allows belong in one transaction, on a record that is locked or re-checked when it is written. Otherwise two requests both pass the check and both write. One action is one transaction.

A rule that must never break (no seat sold twice, stock never below zero) also gets a database constraint. Code alone cannot hold it once two programs write at the same moment.

The mechanism stays behind the storage interface: `update(id, change)` when one record changes, a `transaction()` block when the action first reads several things. Send emails and call outside services after the transaction commits.

## Permissions

"Is logged in" and "has this role" can be checked at the entry point, with whatever the framework offers. A permission that depends on the record or on the business ("only the author may edit, and not after approval") is a rule: the action or the domain decides it, so that every entry point gets the same answer.

## Interfaces

Add one where there are, or clearly will be, two implementations (a fake for tests of something slow or external counts), or where domain or application code would otherwise import an outside tool. The side that uses it defines it, in its own terms. Before keeping any layer, class or interface, imagine deleting it: if nothing gets harder, delete it.
