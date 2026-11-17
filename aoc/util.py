from datetime import datetime
import os
import subprocess
from typing import Optional, cast
from pathlib import Path
from bs4.element import Tag
from markdownify import MarkdownConverter
from bs4 import BeautifulSoup
import textwrap
from dotenv import load_dotenv
import requests


load_dotenv()


class MyConverter(MarkdownConverter):
    """
    Create a custom MarkdownConverter that adds two newlines after an image
    """

    def convert_p(self, el, text, convert_as_inline):
        p = textwrap.fill(super().convert_p(el, text, convert_as_inline)) + "\n"
        return p

    def convert_li(self, el, text, convert_as_inline):
        li = textwrap.fill(super().convert_li(el, text, convert_as_inline)) + "\n"
        return li


def convert_tag_to_md(full_html: str, tag: str, index=1) -> Optional[str]:
    soup = BeautifulSoup(full_html, "html.parser")
    matching_tags = soup.find_all(tag, limit=index)

    if len(matching_tags) < index:
        return None

    description = matching_tags[index - 1].decode_contents()

    return MyConverter(heading_style="ATX").convert(description).strip()


def get_origin_remote() -> str:
    result = subprocess.run(
        ["git", "remote", "get-url", "origin"],
        check=True,
        capture_output=True,
        text=True,
        cwd=Path(__file__).resolve().parents[1],
    )
    remote = result.stdout.strip()
    if not remote:
        raise RuntimeError("Git origin remote URL is empty")
    return remote


def get_git_email() -> str:
    result = subprocess.run(
        ["git", "config", "user.email"],
        check=True,
        capture_output=True,
        text=True,
        cwd=Path(__file__).resolve().parents[1],
    )
    email = result.stdout.strip()
    if not email:
        raise RuntimeError("Git user.email is not configured")
    return email


def create_session():
    s = requests.session()
    if (cookie := session_cookie()) is not None:
        s.cookies.set("session", cookie)

    repo = get_origin_remote()
    email = get_git_email()
    s.headers["User-Agent"] = f"{repo} by {email}"
    return s


def session_cookie():
    return os.getenv("SESSION_COOKIE")


def me():
    return os.getenv("ME")


def base_url():
    return "https://adventofcode.com"


def leaderboard_url(board_id: str, year: int):
    return f"https://adventofcode.com/{year}/leaderboard/private/view/{board_id}.json"


def leaderboard_year() -> int:
    year = os.getenv("PRIVATE_LEADERBOARD_YEAR", str(datetime.now().year))
    return int(year)


def leaderboard_id() -> str:
    board_id = os.getenv("PRIVATE_LEADERBOARD_ID")
    if board_id is None:
        print("PRIVATE_LEADERBOARD_ID environment variable is not set!")
        return ""
    return board_id
