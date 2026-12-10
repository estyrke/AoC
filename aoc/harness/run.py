import importlib
import sys
import time
import traceback
from io import StringIO
from types import ModuleType

from . import log, site
from .answers import History
from .get import get, py_value, save_puzzle
from .legacy_runner import LegacyRunner
from .paths import Paths

logger = log.getLogger(__name__)


def fmt_duration(seconds: float) -> str:
    return f"{seconds * 1000:.0f} ms" if seconds < 1 else f"{seconds:.2f} s"


class Runner:
    def __init__(self, year: int, day: int, part: int | None):
        self.paths = Paths(year, day)
        self.year = year
        self.day = day

        if not self.paths.solution.exists() or not self.paths.input.exists():
            get(year, day)

        self.history = History(self.paths.answers)
        self.specific_part = part is not None
        if part is None:
            part = self.history.next_part()
            if part is None:
                logger.info("Both parts already solved, running part 2")
                part = 2
            else:
                logger.info(f"Running part {part}")
        self.part = part
        self.answer_part_1 = self.history.correct(1) if part == 2 else None

    def run(self, test: bool):
        mtime = None
        while True:
            mtime = self.wait_for_change(mtime)
            answer = self.run_once()
            if answer is None:
                continue
            if test:
                logger.warning(f"NOT posting answer {answer}")
                return
            if self.handle_answer(answer):
                return
            # handle_answer may have edited the solution file; wait for the user's next save
            mtime = self.paths.solution.stat().st_mtime

    # ---- Submission ----

    def handle_answer(self, answer) -> bool:
        """Submit if it might be right. Returns True when the day is complete."""
        accepted = self.history.correct(self.part)
        if accepted is not None:
            if str(answer) == accepted:
                logger.info(f"{answer} is the already accepted answer for part {self.part}")
                return self.advance()
            logger.error(f"NOT posting {answer}: part {self.part} was already solved with {accepted}")
            return False

        if (reason := self.history.rejection(self.part, answer)) is not None:
            logger.error(f"NOT posting {answer}: {reason}")
            return False

        s = site.session()
        while True:
            logger.info(f"Posting answer {answer} for part {self.part}")
            verdict = site.submit(s, self.year, self.day, self.part, answer)
            print(verdict.text, flush=True)
            if verdict.kind != "wait":
                break
            if not self.countdown(verdict.wait_seconds + 1):
                return False

        self.history.record(self.part, answer, verdict)

        if verdict.kind == "correct":
            return self.advance()
        if verdict.kind == "done":
            html = save_puzzle(s, self.paths)
            self.history.sync(site.known_answers(html))
            if self.history.correct(self.part) is not None:
                return self.advance()
        return False

    def countdown(self, seconds: int) -> bool:
        """Wait out the submission cooldown. Ctrl-C aborts (returns False) and goes back to watching."""
        try:
            for left in range(seconds, 0, -1):
                print(f"\rResubmitting in {left}s (Ctrl-C to cancel)  ", end="", flush=True)
                time.sleep(1)
            print()
            return True
        except KeyboardInterrupt:
            print()
            logger.warning("Cancelled, watching for changes")
            return False

    def advance(self) -> bool:
        """Move on after a correct answer. Returns True when the day is complete."""
        if self.part == 2:
            logger.info(f"Day {self.day} complete!")
            return True

        if self.specific_part:
            logger.info("Executed part 1 specifically, not advancing to part 2")
            return True

        self.answer_part_1 = self.history.correct(1)
        self.part = 2

        html = save_puzzle(site.session(), self.paths)
        self.history.sync(site.known_answers(html))
        parts = site.articles(html)
        if len(parts) < 2:
            logger.warning("Could not find part 2 on the puzzle page")
            return False

        print("\n" + site.to_markdown(parts[1]) + "\n", flush=True)
        self.fill_part2_example(parts[1])
        logger.info("Now watching for part 2")
        return False

    def fill_part2_example(self, article):
        if site.example_inputs(article):
            logger.warning("Part 2 has its own code block(s) - check whether part2_test_input should change")
        answer = site.example_answer(article)
        if answer is None:
            return
        code = self.paths.solution.read_text()
        if "\npart2_test_output = None\n" not in code:
            logger.info(f"Part 2 example answer (guessed): {answer}")
            return
        code = code.replace("\npart2_test_output = None\n", f"\npart2_test_output = {py_value(answer)}\n", 1)
        self.paths.solution.write_text(code)
        logger.info(f"Set part2_test_output = {py_value(answer)} (guessed - check it)")

    # ---- Running ----

    def try_load(self) -> ModuleType | None:
        try:
            mod = importlib.import_module(self.paths.module)
            importlib.reload(mod)
        except Exception:  # noqa: BLE001
            traceback.print_exc()
            return None
        return mod

    def run_once(self):
        mod = self.try_load()
        if mod is None:
            return None

        if self.run_test(mod) is False:
            return None

        if self.part == 2 and self.answer_part_1 is None:
            self.answer_part_1 = self.run_real(mod, 1)

        answer = self.run_real(mod, self.part)

        if self.part == 2 and answer is not None and str(answer) == str(self.answer_part_1):
            logger.warning(f"Answer {answer} for part 2 is the same as for part 1 - NOT posting!")
            return None
        return answer

    def call(self, mod: ModuleType, part: int, inp, is_test: bool):
        mod.__dict__["IS_TEST"] = is_test
        start = time.perf_counter()
        result = mod.__dict__[f"part{part}"](inp)
        return result, time.perf_counter() - start

    def run_test(self, mod: ModuleType) -> bool | None:
        test_input = getattr(mod, f"part{self.part}_test_input", None)
        test_output = getattr(mod, f"part{self.part}_test_output", None)

        if not test_input:
            return None

        assert isinstance(test_input, str)

        # The real input always ends with a newline, so ensure the test input does too
        if not test_input.endswith("\n"):
            test_input = test_input + "\n"

        try:
            test_answer, elapsed = self.call(mod, self.part, StringIO(test_input), True)
        except KeyboardInterrupt:
            logger.warning("Interrupted")
            return False
        except Exception:  # noqa: BLE001
            traceback.print_exc()
            return False

        took = f"({fmt_duration(elapsed)})"
        if test_output is None:
            if test_answer is not None:
                logger.info(f"Test answer was {test_answer} {took}")
            return None
        if test_answer == test_output:
            logger.info(f"Test answer was {test_answer} (OK!) {took}")
            return True
        logger.error(f"Test answer was {test_answer}, expected {test_output} {took}")
        return False

    def run_real(self, mod: ModuleType, part: int):
        answer, elapsed = None, 0.0
        with open(self.paths.input) as inp:
            try:
                answer, elapsed = self.call(mod, part, inp, False)
            except KeyboardInterrupt:
                logger.warning("Interrupted!")
            except Exception:  # noqa: BLE001
                logger.error(traceback.format_exc())

        if answer is not None:
            logger.info(f"Part {part} answer is {answer} ({fmt_duration(elapsed)})")
        else:
            logger.warning("No answer...")
        return answer

    def wait_for_change(self, prev_mtime: float | None) -> float:
        while True:
            mtime = self.paths.solution.stat().st_mtime
            if mtime != prev_mtime:
                return mtime
            time.sleep(0.2)


USAGE = """usage: aoc_run [<year> <day>] [<part>] [test]

  aoc_run              today's puzzle, first unsolved part
  aoc_run 2            today's puzzle, part 2
  aoc_run 2024 5       2024 day 5, first unsolved part
  aoc_run 2024 5 1     2024 day 5, part 1
  ... test             run but never post"""


def parse_args(argv: list[str]) -> tuple[int, int, int | None, bool]:
    test = "test" in argv
    try:
        nums = [int(a) for a in argv if a != "test"]
    except ValueError:
        sys.exit(USAGE)
    if len(nums) == 0:
        return *site.default_day(), None, test
    if len(nums) == 1:
        return *site.default_day(), nums[0], test
    if len(nums) == 2:
        return nums[0], nums[1], None, test
    if len(nums) == 3:
        return nums[0], nums[1], nums[2], test
    sys.exit(USAGE)


def main():
    log.init_logging()
    year, day, part, test = parse_args(sys.argv[1:])

    if year in [2020, 2021]:
        # 2021 and 2020 used a different file layout (I have been doing AoC
        # retroactively "backwards" from 2021)
        return LegacyRunner(year, day, part or 1).run(test, True)

    try:
        Runner(year, day, part).run(test)
    except site.SiteError as e:
        logger.error(str(e))
        sys.exit(1)
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
