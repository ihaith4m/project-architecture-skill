# Bringing order to existing code

The code works and people depend on it. The aim is a structure that improves with each change while the program keeps running, not a rewrite. If the user asked for a fix or a feature, do that; describe the wider problem in a sentence or two and let them choose.

## 1. Find what hurts

Look for evidence rather than style:

- With git history, the files that change most often and the files that change together. Large, frequently changed files are where structure pays back. A messy file nobody touches can stay messy.
- The same rule written in several places. Search for a business term (`discount`, `is_admin`) and list where it is decided.
- Import cycles, and files that everything imports.
- Which tests exist and whether they run.

Report the two or three things that matter most, each with a file and a consequence ("the discount is calculated in 3 places and the invoice screen rounds differently").

## 2. Draw the target, then stop the bleeding

This step is for when the user asked to improve the structure. For a single feature, put its rules in one place, call them from every entry point, and go no further.

Decide the target with [modules.md](modules.md) and [layers.md](layers.md), and describe it in a check ([enforcement.md](enforcement.md)). Put the old folders in a layer called `legacy`. It may use the new layers; the new layers may not use it. Accept today's violations in a baseline, which most tools support.

From now on the check fails only on new violations. The baseline is a list of debts, so it should only shrink: rewrite it after paying some off, never to silence new code.

## 3. Move one piece at a time

1. Choose one action that hurts, such as "cancel an order".
2. Pin down what it does today with a test through its outermost entry point, odd behaviour included. Without a way to run tests, write down the inputs and outputs you will compare by hand and tell the user the risk.
3. Move the rule into its new home, unchanged.
4. Make the old place call the new one. Delete duplicates once each caller has moved.
5. Run the tests and the check.

Moving and changing behaviour are separate steps. If you find a bug on the way, report it and fix it separately; mixed together, nobody can tell which one broke something.

Keep each step small enough to undo. Leave the program working at the end of every one.

## 4. Know when to stop

Stop when the piece the user cares about is easy to change. The rest moves when somebody next needs to change it.
