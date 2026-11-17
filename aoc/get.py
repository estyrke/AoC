import re
import sys
import time
import webbrowser
from datetime import datetime
from logging import StreamHandler
from pathlib import Path
from typing import Optional, cast

from aoc import log, site
from aoc.answers import History
from aoc.paths import Paths

logger = log.getLogger(__name__)


def main():
    log.init_logging()
    args = [int(a) for a in sys.argv[1:]]
    if len(args) == 0:
        year, day = site.default_day()
    elif len(args) == 2:
        year, day = args
    else:
        sys.exit("usage: aoc_get [<year> <day>]")

    try:
        get(year, day)
    except site.SiteError as e:
        logger.error(str(e))
        sys.exit(1)


def wait_for_unlock(year: int, day: int):
    puzzle_start = site.unlock_time(year, day).astimezone()
    if datetime.now().astimezone() >= puzzle_start:
        return
    handler = cast(StreamHandler, logger.root.handlers[0])
    try:
        while (now := datetime.now().astimezone()) < puzzle_start:
            handler.terminator = "\r"
            logger.info(f"Day {day} unlocks in {str(puzzle_start - now).split('.')[0]}  ")
            handler.terminator = "\n"
            time.sleep(min(1, (puzzle_start - now).total_seconds()))
    except KeyboardInterrupt:
        handler.terminator = "\n"
        logger.info("")
        sys.exit(1)
    logger.info("")
    time.sleep(1)  # Small margin for clock differences


def get(year: int, day: int, open_browser: bool = True):
    paths = Paths(year, day)
    s = site.session()

    if not paths.input.exists():
        site.check_login(s)  # Before waiting, so an expired cookie isn't discovered at unlock time
        wait_for_unlock(year, day)

        logger.info("Getting input for %d day %d", year, day)
        text = site.fetch_input(s, year, day)
        paths.dir.mkdir(parents=True, exist_ok=True)
        paths.input.write_text(text)
        if open_browser:
            webbrowser.open(site.day_url(year, day))

    html = save_puzzle(s, paths)
    History(paths.answers).sync(site.known_answers(html))

    if not paths.solution.exists():
        logger.info("Generating code scaffold for day %d", day)
        paths.solution.write_text(make_scaffold(html))
        logger.info("Solution file: %s", paths.solution)


def save_puzzle(s, paths: Paths) -> str:
    """Fetch the puzzle page, save it as markdown, and return the HTML."""
    html = site.fetch_page(s, paths.year, paths.day)
    paths.puzzle.write_text(site.puzzle_markdown(html))
    logger.info("Puzzle text: %s", paths.puzzle)
    return html


def py_str(text: str) -> str:
    if '"""' in text or text.endswith("\\"):
        return repr(text)
    prefix = "r" if "\\" in text else ""
    return prefix + '"""' + text + '"""'


def py_value(answer: str) -> str:
    return str(int(answer)) if re.fullmatch(r"-?\d+", answer) else repr(answer)


def make_scaffold(html: Optional[str] = None) -> str:
    code = (Path(__file__).parent / "templates" / "solution_template.py").read_text()
    parts = site.articles(html) if html else []
    if not parts:
        return code

    examples = site.example_inputs(parts[0])
    answer = site.example_answer(parts[0])
    if examples:
        # Usually the first <pre> is the example input, but not always - check it!
        example = examples[0].rstrip("\n")
        code = code.replace('part1_test_input = """"""', f"part1_test_input = {py_str(example)}", 1)
        logger.info("Example input (first of %d code block(s)):\n%s", len(examples), example)
    if answer is not None:
        code = code.replace("part1_test_output = None", f"part1_test_output = {py_value(answer)}", 1)
        logger.info("Example answer (guessed): %s", answer)
    return code


if __name__ == "__main__":
    main()
