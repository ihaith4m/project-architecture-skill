# Contributing

You don't have to write code. "I tried it on X and it did Y, which was wrong because Z" is the most useful contribution.

## Report how it behaved

Open an issue with the **Trial report** form. Say what you asked for, the stack and rough project size, what it did well and what you had to undo. Remove anything private first.

## Change the guidance

The files under `skills/project-architecture` are instructions read by a model, so length has a cost. A change should:

- **Fix something that happened.** Describe the case, or link the issue.
- **Give the reason in the text.** "Dispatch mail after commit, otherwise a worker can run before the row exists" works better than a bare rule.
- **Go where it belongs.** True for every language: `core/`. Particular to one: its folder in `stacks/`. `SKILL.md` only says what to do and where to read more.
- **Say what is opinion.** Link documentation for facts about a framework. Where experienced people disagree, say when each choice fits.
- **Not add ceremony.** If a rule adds files to small projects, explain what they buy.

`tests/test_skill_structure.py` checks the structure: no language names in `core/`, links in one direction, every page linked from `SKILL.md`, and the same sections in every stack.

If you think an existing rule is wrong, say so in an issue. Disagreement backed by a real case is welcome.

## Change the checker

`check_layers.py` uses the standard library only, so that it can be copied into any project. Please keep it that way.

1. Add a test that fails, in `tests/`.
2. Make it pass.
3. Run everything from the repository root:

```
python -m unittest discover -s tests
```

A false alarm is as bad as a miss, because people switch off a check that cries wolf. Test both directions. If you change a stack's `architecture.json`, add a clean example and a mistake it should catch to `tests/test_templates.py`.

## Add or improve a stack

You need Python 3.10 or newer and nothing else. The tests take about 20 seconds.

1. Copy `stack-template/` to `skills/project-architecture/stacks/<name>/` (lowercase, for example `rust`). Keep the `Status: draft` and `Builds on: core` lines, fill in the four sections of `guide.md` without renaming or adding `##` headings, and write `enforcement.md`. If frameworks differ a lot, give each its own page in the same folder.
2. Add a row to the stack table in `SKILL.md`, copying an existing one: lowercase name first, `draft` last. Every file in your folder must be linked from `SKILL.md` or from one of your own pages, and every Markdown page from `SKILL.md` itself.
3. Add the language to the table in `README.md`, to the `description` line at the top of `SKILL.md`, and its name and file extension to `LANGUAGE_NAMES` and `EXTENSIONS` in `tests/test_skill_structure.py`.
4. If the checker reads the language, add an `architecture.json`, link it from `enforcement.md`, and add a case to `tests/test_templates.py`.
5. Run `python -m unittest discover -s tests`. A failure lists each problem as `[rule] file: what is wrong`.

A stack page may link to its own folder, to the stack it builds on, to `core/` and to `tools/`, and to nothing else.

Nothing in `core/` or in another stack should need to change. If something does, say so in the pull request, because it may mean the core is wrong.

A stack moves from `draft` to `trialled` when someone reports using it on a real project or an `evals/` task, with what went wrong.

## Try it before and after

`evals/` holds four tasks with the criteria they are judged by; its [README](evals/README.md) says how to run one. For a change to the guidance, run the closest one before and after and say what changed in the pull request. One run proves little; say how many you did.

## Pull requests

Keep each one to a single change. Write in English. If a change alters what the skill tells an assistant to do, add a line to `CHANGELOG.md`. This is maintained in spare time: expect a first reply within about a week. Be kind, and argue about the code rather than the person. By contributing you agree that your work is released under the MIT license.
