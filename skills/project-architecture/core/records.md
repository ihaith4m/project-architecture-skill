# Leaving a record

Later sessions start without this conversation. For a new project or a changed structure, leave two things and no more.

**The project's instruction file** (`AGENTS.md`, or the file the assistant in use loads by itself). Every new project gets one. Add a section with the module map, a table of what each layer may call, and the check command. The table must say the same as the check; when one changes, change both. Leave out layers the project doesn't have. Keep it to about 25 lines plus one line per module: it is loaded every time, and long files get skimmed. Anything longer, such as the plan for modules not built yet, goes in a decision record.

When a later change alters what a module owns or uses, update its row in the same change. A map that is wrong is worse than none.

Use the file name the assistant in use loads by itself. If the project keeps its instructions in `AGENTS.md` and the assistant loads only a file of its own, add that file with one line that imports `AGENTS.md`, rather than a second copy. If the assistant supports rules that load only for matching paths, use them for an area with rules of its own.

**A decision record** in `docs/decisions/`, named `0001-short-title.md`, only for a choice that would be expensive to reverse or that someone would later question.
