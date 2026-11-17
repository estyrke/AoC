# My Advent of Code solutions

Most of these are as I wrote them initially (trying to be as fast as I can), meaning the code is really yucky. Some are written with less time pressure,
especially everything 2020 and before (I did not participate "in real time" before 2021), and may look nicer.

Some solutions have been modified after the fact, this may or may not be indicated in the commit messages.

## Helper scripts

Dependencies are managed with [uv](https://docs.astral.sh/uv/): run `uv sync` once, then either activate `.venv` or prefix commands with `uv run` (e.g. `uv run aoc_run`).

The scripts require some environment variables; they can be set by creating a `.env` file in the repo root with the following contents:

```
SESSION_COOKIE=<adventofcode.com session cookie>
ME=<own name as it appears in private leaderboard>
PRIVATE_LEADERBOARD_ID=<id of private leaderboard>
PRIVATE_LEADERBOARD_YEAR=<year of leaderboard>
```

These scripts follow the automation guidelines on the [/r/adventofcode community wiki](https://www.reddit.com/r/adventofcode/wiki/faqs/automation). Specifically:

- Outbound calls are only made manually: `aoc_get` checks the login, downloads the input and the puzzle page; `aoc_run` posts answers and re-fetches the puzzle page after part 1 is solved. The leaderboard script caches the data it downloads for 15 minutes.
- Once inputs are downloaded, they are cached locally on disk. If you suspect your input is corrupted, you can force a new download by deleting the corresponding input file.
- Answers that are known to be wrong (already rejected, or outside a known too low/too high bound) are never posted again. When the site asks to wait before answering again, `aoc_run` waits as long as it was told and resubmits once.
- The `User-Agent` header in `aoc.util.create_session()` identifies the Git origin remote and configured `user.email`.

Puzzle text and inputs are kept locally but gitignored, as requested by the AoC author.

Files per puzzle, in `aoc/<year>/`:

| File | Committed | Contents |
| --- | --- | --- |
| `<day>.py` | yes | Solution |
| `<day>_input.txt` | no | Puzzle input |
| `<day>_puzzle.md` | no | Puzzle text (both parts once part 1 is solved) |
| `<day>_answers.json` | no | Submitted answers: accepted, rejected, too low/high bounds |

Year and day can be left out during December: the default is the puzzle that unlocks within the next hour, or else the latest unlocked one.

### `aoc_get`

`aoc_get [<year> <day>]` checks that the session cookie works, waits for the puzzle to unlock, downloads the input, opens the puzzle in the browser, saves the puzzle text and creates a code skeleton. The skeleton has `part1_test_input` set to the first code block of the puzzle and `part1_test_output` to the last emphasized value in the text. Both are guesses, so check them.

### `aoc_run`

`aoc_run [<year> <day>] [<part>] [test]` runs a solution (downloading first if not existing) and posts the answer to the site. Without a part, it starts at the first unsolved part. The script watches for changes in the solution file and tries to run it after every save. For a solution to be posted, it must pass the following conditions:

- It runs to completion
- It returns the correct response for the example given in the solution file (`part<n>_test_input` should result in `part<n>_test_output`). Note: if `part<n>_test_output` is `None`, no such test will be performed
- For part two, it returns a different result than part 1 (to avoid accidentally submitting copy/pasted part 1)
- It is not an answer already known to be wrong

A wrong answer keeps the watch loop going. When part 1 is accepted, the part 2 text is printed, `part2_test_output` is filled in with a guess from the part 2 text (if it is still `None`), and the loop continues with part 2.

`aoc_run ... test` runs a given solution and prints the computed answer but does not post it.

### No AI during the event

`.vscode/settings.json` turns off all AI features that have a setting (Copilot, inline suggestions, Pylance AI actions, GitLab Duo). Extensions without such a setting (Amazon Q, Claude Code) are avoided by opening the repo in a separate VS Code profile: run `scripts/vscode-noai-profile.sh` from a terminal outside VS Code.

### `aoc_leaderboard`

`aoc_leaderboard` fetches and prints a private leaderboard specified in the `.env` file. See `aoc_leaderboard --help` for options.
