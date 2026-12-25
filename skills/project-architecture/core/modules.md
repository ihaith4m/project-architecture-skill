# Modules

Split by business area first (`orders`, `customers`, `billing`), not by technical kind (`controllers`, `services`, `helpers`). A change request nearly always arrives as "change how orders work", so the code for orders should be in one place.

To find the boundaries, list the decisions that are hard or likely to change: how prices are calculated, which payment provider, how files are stored, the rules for cancelling. Give each decision one module that knows it and hides it from the rest. Don't split by the order in which processing happens (read, then process, then write); steps like that all share the same data format, so changing it changes them all.

A module is an area a person in the business could name, not one table: orders with their lines and statuses are one module. Two candidates that always change together are one module.

Test the split before writing code. Take two or three changes the user is likely to ask for and count the modules each one touches. If a small change touches several, move the boundary.

A new feature goes into an existing module unless it owns data and rules that no existing module needs to ask about. If the feature and a module would each have to ask the other, the feature belongs inside that module.

Rules between modules:

- Each module has one small public entry. Other modules use that and never reach inside. It is the module's face towards other modules, not a way into the program; those are the entry points in [layers.md](layers.md).
- Plain data crosses a public entry: ids, values and small data objects. The module's internal objects and database rows stay inside.
- One module owns each piece of data and is the only one that writes it. Others ask it. The owner also owns the tables and their migrations, and nobody else queries those tables directly. A check on imports cannot see a query, so this rule needs saying out loud.
- Dependencies between modules go one way. If two need each other, either they are one module, or the shared part belongs in a third, or one should announce an event the other listens to. Prefer them in that order: the first is the lightest.
- `shared` holds only things with no business meaning (a result type, the interface for a clock). Technical plumbing that several modules need, such as the database connection, gets its own place and knows no business. `utils`, `helpers` and `common` turn into dumping grounds; name the thing for what it does and put it with its owner.
