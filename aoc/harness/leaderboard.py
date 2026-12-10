import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import Literal

import click
from click import IntRange
from yachalk import chalk

from .util import (
    create_session,
    leaderboard_id,
    leaderboard_url,
    leaderboard_year,
    me,
    session_cookie,
)

ME = me()
FUTURE_TS = (datetime.now() + timedelta(days=1)).timestamp()


@click.command()
@click.argument("day", metavar="DAY", help="sort by completion of DAY", default=None)
@click.argument("part", metavar="PART", help="sort by completion of PART", default=2, type=IntRange(1, 2))
@click.option("--count", "-n", "-c", metavar="N", help="print the top N entries", default=30)
@click.option("--wide/--no-wide", "-w", default=False)
def main(day: int | None, part: Literal[1, 2], count: int, wide: bool):
    """
    Prints a private Advent of Code (https://adventofcode.com/) leaderboard"""

    if session_cookie() is None:
        print("SESSION_COOKIE enviroment variable not set")
        return

    directory = Path(__file__).parents[2] / ".leaderboard_cache"
    directory.mkdir(exist_ok=True)

    board_id = leaderboard_id()
    year = leaderboard_year()
    if not year or not board_id:
        return

    file = directory / f"{board_id}_{year}.json"

    if file.exists() and datetime.fromtimestamp(file.stat().st_mtime) + timedelta(minutes=15) > datetime.now():
        print(f"Using cache dated {datetime.fromtimestamp(file.stat().st_mtime)}")
        with open(file) as fp:
            contents = json.load(fp)
    else:
        url = leaderboard_url(board_id, year)
        s = create_session()
        r = s.get(url)

        contents = r.json()

        # Write cache
        with open(file, "w") as fp:
            json.dump(contents, fp, indent=2)

    last_calendar_day = datetime(year=year, month=12, day=25)
    today = min(last_calendar_day, datetime.now()).day

    if day is None:
        sort_fn = sort_by_local_score
        day = today
    else:
        sort_fn = sort_by_day(day, part)
    members = sorted(contents["members"].values(), key=sort_fn, reverse=True)

    calculate_stars_str(members, today, wide)

    found_me = False
    for i, m in enumerate(members):
        name = (m["name"] or str(m["id"]))[:20]
        if name == ME:
            name = chalk.green(name)
            found_me = True
        else:
            name = chalk.white(name)

        day_completion = m["completion_day_level"].get(str(day), {})
        part1_ts = day_completion.get("1", {}).get("get_star_ts", None)
        part2_ts = day_completion.get("2", {}).get("get_star_ts", None)
        part1_time = datetime.fromtimestamp(part1_ts).time() if part1_ts else "---"
        part2_time = datetime.fromtimestamp(part2_ts).time() if part2_ts else "---"
        score = m["local_score"]
        stars = m["stars_str"]
        if wide:
            star_width = max(len(stars), 50)
        else:
            star_width = 50
        print(f"{i + 1:3} {score:5} {name:30} {stars:{star_width}} {part1_time}  {part2_time}")

        if (ME is None or found_me) and i + 1 >= count:
            break


def calculate_stars_str(members, day, wide: bool):
    for i, m in enumerate(members):
        m["stars_str"] = ""

    for d in range(1, day + 1):
        for part in ["1", "2"]:
            ranked = sorted(
                members,
                key=lambda m, part=part: (
                    m["completion_day_level"].get(str(d), {}).get(part, {}).get("get_star_ts", FUTURE_TS)
                ),
            )
            for i, m in enumerate(ranked):
                if not m["completion_day_level"].get(str(d), {}).get(part, {}).get("get_star_ts", False):
                    m["stars_str"] += "-- " if wide else "-"
                elif i < (100 if wide else 10):
                    m["stars_str"] += format(i + 1, "02")[-2:] + " " if wide else str(i + 1)[-1]
                else:
                    m["stars_str"] += " * " if wide else "*"


def sort_by_local_score(m):
    return m["local_score"]


def sort_by_day(day: int, part: Literal[1, 2]):
    def sort(m):
        silver_star_ts = m["completion_day_level"].get(str(day), {}).get("1", {}).get("get_star_ts", FUTURE_TS)
        gold_star_ts = m["completion_day_level"].get(str(day), {}).get("2", {}).get("get_star_ts", FUTURE_TS)
        if part == 2:
            return -gold_star_ts, -silver_star_ts, m["local_score"]
        return -silver_star_ts, m["local_score"]

    return sort


if __name__ == "__main__":
    main()
