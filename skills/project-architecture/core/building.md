# Building

Build one real action end to end, from entry point through the rules to storage, with a test on the rules, before building other modules out. Choose an action that has a real rule and writes something; a list screen proves little. If the action needs other modules to exist, give them only what it uses. It proves the structure on real code and becomes the example the rest copies. After it, build one module at a time. Create folders when there is a file to put in them; empty scaffolding is a guess.

In an existing project the example to copy is the project's own closest action. If that action bends a rule of the structure, don't copy the bend: follow the rule and say so in the report.

Validate untrusted input once, where it enters, and turn it into typed values. Inside, trust the types. Expected failures ("already shipped") are named errors or results that the entry point translates; unexpected ones propagate and get logged.

Follow the language's own conventions for names, file layout and error handling. A structure that fights the language gets abandoned by the next person who works on it.

## Tests

- Rules: tested directly, with no database and no framework. This is where most tests belong.
- An action: tested through the module's public entry, against real storage when that is fast, or a fake of something slow or external.
- One entry point, end to end, to prove the wiring.

Don't replace the code you own with mocks; a test that only checks which methods were called breaks on every refactoring and catches nothing. When a change breaks existing tests, update them in the same change. When rules depend on two things happening at once, try it for real with two processes.

## Stored data

Data outlives code. A project that stores data needs a way to change its shape: numbered migrations that run at start-up or deployment. Before changing a table or a file format, check that existing data still loads. If the project has no way to migrate, say so in the report.
