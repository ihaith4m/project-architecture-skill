# Large systems

Read this for more than about six modules, or when records owned by different modules must agree (stock and orders, invoices and payments). A small application needs none of it.

## Plan the whole map, build one module

List every module with what it owns and which modules it uses. Arrows go one way: later documents depend on earlier ones (billing uses orders, orders uses the catalogue, never back). Record that order in the instruction file, and in the check if the tool can express it.

Build the first action in a module the others depend on. A module that does not exist yet gets only the public entry the current action needs.

## One word, several meanings

"Product" is a description and a price to sales, a count and a shelf to the warehouse, a cost to accounting. Don't build one shared record with every field. One module owns the identity; each of the others keeps its own data under that id.

## Copy what must not change

A document that has been issued keeps its own copy of the facts as they were: the invoice stores the customer's name, the price and the tax rate of that day. A pointer to the current record rewrites history the day somebody edits a price. A posted document is never edited; a correction is a new document that reverses it.

## What must agree, and when

For each rule that spans modules, decide whether it must hold at once or shortly after.

- **At once** (never sell stock that isn't there): one module owns everything the decision needs and makes it. The caller's action calls that owner's public entry inside its own transaction, and the owner holds the rule with a lock or a database constraint.
- **Shortly after** (the invoice follows the shipment): the first module stores an event in the same transaction as its own change, a worker delivers it, and the listener records which events it has handled so that receiving one twice does no harm.

Calls follow the dependency arrows. Events travel the other way.

## Numbers and money

- Document numbers come from one place that hands out the next number inside the transaction. Gaps and duplicates are an accounting problem, not a display problem.
- Money is an amount in the smallest unit with its currency beside it. Rounding is decided once and lives in one function. Tax is calculated in one module.

## Permissions

Who may do what is data, owned by one module. The others ask it through its public entry; they don't read its tables or keep their own lists of roles.

## Reports

A report across modules reads and decides nothing. Give it a module of its own that reads through queries or views each owner publishes, and writes nothing.

## Separate services

Not until a module needs its own release schedule, its own scaling or its own team. Modules with clean public entries can be split later; a distributed system is hard to merge back.
