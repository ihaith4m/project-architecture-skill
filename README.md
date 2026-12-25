# Project Architecture Skill

An agent skill for software architecture: it makes an AI coding assistant decide where code belongs *before* writing it. Clean, layered, modular architecture for PHP, Laravel, Symfony, TypeScript, Node.js, Electron, Python, Java, C# and Go, with an automated check that keeps the boundaries.

A skill is a folder of instructions that an AI coding assistant or AI agent loads when a task calls for it. This one follows the open [Agent Skills](https://agentskills.io) format (`SKILL.md`), so it works with any coding agent that supports that format: Codex, Cursor, Antigravity, Gemini CLI, GitHub Copilot and others.

**General and specific at once.** The core holds for any programming language. Each language or framework adds a folder with only what is particular to it, and an assistant reads just the one your project needs.

## How it is built

The skill follows the rules it teaches, and a test fails if it stops doing so.

```
skills/project-architecture/
  SKILL.md        the entry: what to do, in which order, and where to read more
  core/           the rules, for any language: modules, layers, building, enforcement, large systems
  stacks/         one folder per language or framework, all with the same shape
  tools/          a small checker that fails when boundaries are broken
  templates/      what gets written into your project
```

Dependencies point one way: `SKILL.md` → `stacks/` → `core/`. The core names no language, and stacks don't use each other unless one declares that it builds on another. So you can add or rewrite a language without touching anything else.

| Stack | Covers | Status |
|---|---|---|
| php | Laravel, Symfony, no framework | trialled |
| typescript | back end, front end | trialled |
| electron | desktop apps; builds on typescript | trialled |
| python | programs and services, with its own ready-made check | trialled |
| java, csharp, go | a first version for each | draft |

For any other language, the core works alone.

## What it does

- **Splits by business area first** (`orders`, `customers`, `billing`), then layers inside each module.
- **Chooses depth per module.** A settings screen stays simple. A pricing engine gets a domain layer. A one-field change gets nothing extra.
- **Follows the project it is in.** Existing conventions win over the skill's own preferences.
- **Enforces the result.** New projects get a check that exits with an error on a forbidden import.
- **Leaves a short record**, so the next session knows the structure.

It borrows from domain-driven design (DDD), clean architecture, hexagonal architecture, the modular monolith and Parnas's information hiding, but does not apply any of them everywhere.

## Install

Download or clone this repository, then copy the folder `skills/project-architecture` into the skills folder of your AI coding assistant: the one in your home folder to use it in all your projects, or the one inside a project to use it there only. Your assistant's documentation says where that folder is.

Then ask for what you want as usual, or call it by name with `/project-architecture`. The skill is plain Markdown, two small Python files and a few JSON configurations, so other assistants that read skill folders can use it too.

Try it: in an empty folder, ask "Build a small invoicing app in TypeScript with customers and invoices", then look at where it put the rules and at the check it left behind.

Read any skill before you install it, this one included.

## The checker on its own

`check_layers.py` works without the skill. It needs Python 3.10 or newer and nothing else, and reads PHP, TypeScript, JavaScript, Vue and Svelte.

```
cp skills/project-architecture/stacks/typescript/architecture.json my-app/architecture.json
mkdir -p my-app/tools
cp skills/project-architecture/tools/check_layers.py my-app/tools/
cd my-app && python tools/check_layers.py
```

Edit `architecture.json` to match your folders. A failure looks like this:

```
src/modules/orders/domain/order.ts:3 [external] domain must not use pg - rules must run without a framework, network or clock
FAILED: 24 file(s) checked, 1 violation(s)
```

It reports forbidden layers, packages and globals, reaching inside another module, dependency cycles between modules, and files that belong to no layer. It reads imports, not types, so it misses classes resolved from strings and similar. The [checker's page](skills/project-architecture/tools/README.md) lists the configuration keys and limits. For other languages, each stack's `enforcement.md` names the usual tool.

## Contributing

Developers who build real systems are invited to shape this skill with their experience:

- **Try it on a project** and report what it did, with the Trial report issue form.
- **Improve a stack** you work in every day: PHP, TypeScript, Electron, Python, Java, C# or Go.
- **Add a stack**: Rust, Kotlin, Swift, Flutter, Ruby and others. Start from [stack-template](stack-template/guide.md).
- **Extend the checker** to more languages and project layouts.

[CONTRIBUTING.md](CONTRIBUTING.md) explains how.

## Sources

- D. L. Parnas, *On the Criteria To Be Used in Decomposing Systems into Modules*, 1972
- Martin Fowler, [Presentation Domain Data Layering](https://martinfowler.com/bliki/PresentationDomainDataLayering.html)
- [Electron security checklist](https://www.electronjs.org/docs/latest/tutorial/security)
- The layering used in [VS Code](https://github.com/microsoft/vscode) and [Mattermost Desktop](https://github.com/mattermost/desktop)

## Author

Created and maintained by Haitham H Titi ([@ihaith4m](https://github.com/ihaith4m)).

## License

[MIT](LICENSE)
