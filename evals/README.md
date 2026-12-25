# Trial tasks

Four tasks used to compare an assistant with and without the skill. Each folder has:

- `prompt.md`: the request, below the `---` header. The header holds limits for the runner the cases were written for (turns, time, tools); ignore it when running by hand.
- `files/` and `place-files.sh` (two tasks): the starting project. Run `bash place-files.sh` from an empty working folder to copy it in.
- `graders/`: one criterion per file. Each is judged true or false by reading the result.
- `case.yaml`: the name and the expected outcome in one sentence.

## Running one by hand

1. Make an empty folder. If the task has `place-files.sh`, run it there.
2. Start your assistant in that folder with the skill installed, and paste the request.
3. Go through `graders/` and mark each criterion met or not met. Quote the file and line that decided it.
4. Repeat in a fresh folder with the skill removed.
5. Report both scores, the assistant and model, and how many runs you did. Results go in `evals/results/`, which is not committed.
