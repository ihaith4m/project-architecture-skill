# Enforcing the boundaries

Written rules get broken quietly, often on the day they are written. For a new project, or when the user asked for better structure, put them in a check that fails.

For one feature in a project without a check, don't install one. Mention in a sentence that it could be added; tooling nobody asked for is clutter. In a project that has a check, run it, and when the feature adds a folder or a top-level file, add that to the check's configuration.

## Which check

Take the first that applies:

1. **The tool the project already has.** Extend its rules.
2. **The language itself.** Some compilers and build systems refuse a forbidden import. Nothing is more reliable.
3. **The tool named in the stack's `enforcement.md`.**
4. **The checker bundled with this skill**, if it reads the language.
5. **A short test** that lists source files and fails on a forbidden import.

## Making it trustworthy

- Prove that it bites: add one forbidden import to a real file, see it fail, remove it, see it pass. A check that has never failed may be looking at nothing.
- Confirm that it reports a number of files above zero.
- Add it to the project's existing test command or CI, if there is one.
- When it fails on code you wrote, move the code. Widening a rule to get a pass defeats the purpose. If the rule itself is wrong, say so and change it openly.

## What to forbid

- An inner layer importing an outer one.
- The domain importing a framework, database, network, clock or environment.
- A module reaching past another module's public entry.
- Cycles between modules, and, where the tool can express it, a module using one it is not meant to know.
- A source file that belongs to no layer. That is how a new dumping ground gets noticed.

## What it cannot see

A check on imports misses a query against another module's table, an object handed over by the wiring and then misused, and a rule copied into a second place. Name those in the instruction file, so that the next reader knows the check passing is not the whole answer.
