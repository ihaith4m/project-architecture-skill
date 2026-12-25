---
name: project-architecture
description: Designs, builds and protects the architecture of a software project the way a senior architect would - modules, layers, boundaries and an automated check that keeps them. Works for any programming language, with extra guidance for PHP, TypeScript, Electron, Python, Java, C# and Go. Use it when starting any new app, website, API or desktop program, adding a feature that needs new files or folders, deciding where code belongs, splitting a project into modules, or refactoring and reorganising messy, tangled or "random" code, even if the user never says "architecture". The request may be written in any human language. Not for one-line fixes, styling, throwaway scripts, or explaining code.
---

# Project architecture

Good structure makes the next change small. Code written request by request, with each piece put wherever was handy, works at first and then makes every change touch everything. Your job is to decide where things belong before writing them, to choose the lightest structure that does the job, and to leave behind a check that stops the structure from eroding.

Too much structure is as real a failure as too little. An interface with one implementation, a class that only forwards a call, or four folders for one form all cost reading time and hide nothing.

This file says what to do and in which order. The reasoning is in `core/`, which holds for any language. What is particular to a language or framework is in `stacks/`.

## 1. Look first

Size the work before reading widely, because most requests need far less than a full design:

| Request | What to do |
|---|---|
| Fix or small change | Read the code around it and make the change inside the existing boundaries. Read nothing more of this skill. |
| Small new project (a script, a few pages, one form) | Steps 2, 4 and 7. A few well-named files, no module folders, no check. |
| New feature in an existing project | Steps 2, 3 and 4 for the module that owns it, then step 7. |
| New project | All steps. |
| Untangling existing code | [core/existing-code.md](core/existing-code.md), then all steps for one module at a time. |

For anything larger than a fix, read what exists before proposing anything: the manifest, the folder tree, the project's instruction file for assistants (`AGENTS.md` or the one your assistant loads), any decision records, and one existing feature from entry point to database. In a project with a consistent structure, follow that structure even if you would have picked another: the project's conventions win over this skill's layouts, because two styles in one codebase are worse than either. Where there is no consistent structure, use this skill's for new code and leave old code alone unless asked.

**A feature in an existing project.** Run the existing tests first, so you know what already failed. Run the project's boundary check if it has one; don't install one. When the feature changes what a module owns, update the module map in the instruction file.

**Ask only for decisions the user alone can make**, such as which business areas exist, whether several users share data, or whether it must work offline. Find facts in the code yourself. Ask at most four questions, once, each with the answer you recommend. If the request already settles them, or nobody can answer, carry on and list every assumption in the report and in the instruction file.

## 2. Read the stack

Read the guide for the project's stack, and the extra page that fits. If a stack builds on another, read that guide too.

| Stack | Use when | Guide | Extra pages | Enforcement | Status |
|---|---|---|---|---|---|
| php | `composer.json`, `.php` files | [guide](stacks/php/guide.md) | [Laravel](stacks/php/laravel.md), [Symfony](stacks/php/symfony.md), [no framework](stacks/php/plain.md) | [page](stacks/php/enforcement.md) | trialled |
| typescript | `package.json` | [guide](stacks/typescript/guide.md) | [back end](stacks/typescript/backend.md), [front end](stacks/typescript/web.md) | [page](stacks/typescript/enforcement.md) | trialled |
| electron | `electron` in `package.json`; builds on typescript | [guide](stacks/electron/guide.md) | [security](stacks/electron/security.md), always | [page](stacks/electron/enforcement.md) | trialled |
| python | `pyproject.toml`, `.py` files | [guide](stacks/python/guide.md) | | [page](stacks/python/enforcement.md) | trialled |
| java | `pom.xml`, `build.gradle`, `build.gradle.kts` | [guide](stacks/java/guide.md) | | [page](stacks/java/enforcement.md) | draft |
| csharp | `.csproj`, `.sln`, `.slnx` | [guide](stacks/csharp/guide.md) | | [page](stacks/csharp/enforcement.md) | draft |
| go | `go.mod` | [guide](stacks/go/guide.md) | | [page](stacks/go/enforcement.md) | draft |

A **draft** has never been tried on a project: check its commands against the tool's current documentation. For a stack that isn't listed, use `core/` alone, follow the language's own conventions, and look up its usual tool for checking dependencies.

## 3. Design

- [core/modules.md](core/modules.md): split by business area, one public entry each, one owner for each piece of data.
- [core/layers.md](core/layers.md): choose how deep each module goes, and which way its dependencies point.
- [core/large-systems.md](core/large-systems.md): only for more than about six modules, or when records in different modules must agree.

With more than three or four modules, put the module map in front of the user before building: one line per module with what it owns and what it uses, and the first action you will build. It is the cheapest moment to change it.

## 4. Build

[core/building.md](core/building.md): one real action from end to end, with a test on its rules, before anything else.

## 5. Protect

[core/enforcement.md](core/enforcement.md): put the boundaries in a check that fails, and see it fail once. The stack's enforcement page names the tool. Read [tools/README.md](tools/README.md) only if that page uses the bundled checker, which needs Python 3.10 or newer.

## 6. Record

[core/records.md](core/records.md): a short section for the project's instruction file ([template](templates/instructions-section.md)) and, when a choice deserves it, a [decision record](templates/decision-record.md).

## 7. Report

Answer in the user's language, in plain words, assuming they won't read the code: what was built, the module map in a few lines, where the next feature would go, what you assumed, and what you ran and what you could not run. If a runtime was missing and the code was never executed, say that. For a feature, say where it lives and why, and which existing behaviour changed. Keep the reasoning to the one or two choices they might disagree with.
