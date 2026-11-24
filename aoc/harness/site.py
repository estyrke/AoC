"""Everything that talks to adventofcode.com or parses its HTML."""

import re
import sys
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Literal, Optional

import requests
from bs4 import BeautifulSoup
from bs4.element import Tag

from .util import MyConverter, base_url, create_session, session_cookie

# ---- Dates ----


def unlock_time(year: int, day: int) -> datetime:
    """Puzzles unlock at midnight EST (UTC-5)."""
    return datetime(year, 12, day, 5, 0, 0, tzinfo=timezone.utc)


def days_in_event(year: int) -> int:
    return 12 if year >= 2025 else 25


def default_day(now: Optional[datetime] = None) -> tuple[int, int]:
    """The puzzle that unlocks within the next hour, otherwise the latest unlocked one."""
    now = now or datetime.now(timezone.utc)
    t = now - timedelta(hours=5) + timedelta(hours=1)
    if t.month != 12 or t.day > days_in_event(t.year):
        sys.exit("No current puzzle - give year and day explicitly")
    return t.year, t.day


# ---- URLs ----


def day_url(year: int, day: int) -> str:
    return f"{base_url()}/{year}/day/{day}"


# ---- Requests ----


class SiteError(Exception):
    pass


def session() -> requests.Session:
    if session_cookie() is None:
        raise SiteError("SESSION_COOKIE is not set (see README)")
    return create_session()


def check_login(s: requests.Session) -> None:
    """Fail early (before waiting for unlock) if the session cookie has expired."""
    r = s.get(f"{base_url()}/events")
    if not r.ok:
        raise SiteError(f"Could not reach {r.url}: HTTP {r.status_code}")
    if "[Log In]" in r.text:
        raise SiteError("Not logged in - SESSION_COOKIE has probably expired. Get a fresh one from the browser.")


def fetch_input(s: requests.Session, year: int, day: int) -> str:
    r = s.get(f"{day_url(year, day)}/input")
    if r.status_code == 404:
        raise SiteError("Puzzle not available yet")
    if not r.ok or r.text.startswith(("Please don't", "Puzzle inputs differ by user")):
        raise SiteError(f"Could not get input (HTTP {r.status_code}): {r.text.strip()[:200]}")
    return r.text


def fetch_page(s: requests.Session, year: int, day: int) -> str:
    r = s.get(day_url(year, day))
    if not r.ok:
        raise SiteError(f"Could not get puzzle page (HTTP {r.status_code})")
    return r.text


# ---- Puzzle page parsing ----


def articles(html: str) -> list[Tag]:
    """Puzzle descriptions: one before part 1 is solved, two after."""
    return list(BeautifulSoup(html, "html.parser").find_all("article", class_="day-desc"))


def to_markdown(tag: Tag) -> str:
    return MyConverter(heading_style="ATX").convert(tag.decode_contents()).strip()


def puzzle_markdown(html: str) -> str:
    return "\n\n".join(to_markdown(a) for a in articles(html)) + "\n"


def example_inputs(article: Tag) -> list[str]:
    return [pre.get_text() for pre in article.find_all("pre")]


def example_answer(article: Tag) -> Optional[str]:
    """Guess: the last emphasized code value in the text (`<code><em>X</em></code>` or the reverse)."""
    candidates = []
    for em in article.find_all("em"):
        if em.find_parent("pre"):
            continue
        if em.parent and em.parent.name == "code" and len(em.parent.contents) == 1:
            candidates.append(em.get_text())
        elif len(em.contents) == 1 and getattr(em.contents[0], "name", None) == "code":
            candidates.append(em.get_text())
    return candidates[-1].strip() if candidates else None


def known_answers(html: str) -> list[str]:
    """Accepted answers shown on the page, in part order."""
    return re.findall(r"Your puzzle answer was <code>(.*?)</code>", html)


# ---- Answer submission ----


@dataclass
class Verdict:
    kind: Literal["correct", "wrong", "wait", "done", "unknown"]
    text: str
    hint: Optional[Literal["low", "high"]] = None
    wait_seconds: int = 0


def parse_verdict(html: str) -> Verdict:
    soup = BeautifulSoup(html, "html.parser")
    article = soup.find("article")
    text = to_markdown(article) if isinstance(article, Tag) else soup.get_text().strip()

    if "That's the right answer" in text:
        return Verdict("correct", text)
    if "You gave an answer too recently" in text:
        m = re.search(r"You have (?:(\d+)m )?(\d+)s left", text)
        secs = int(m.group(1) or 0) * 60 + int(m.group(2)) if m else 60
        return Verdict("wait", text, wait_seconds=secs)
    if "That's not the right answer" in text:
        hint = "low" if "too low" in text else "high" if "too high" in text else None
        return Verdict("wrong", text, hint=hint)
    if "You don't seem to be solving the right level" in text:
        return Verdict("done", text)
    return Verdict("unknown", text)


def submit(s: requests.Session, year: int, day: int, part: int, answer) -> Verdict:
    r = s.post(f"{day_url(year, day)}/answer", data={"level": part, "answer": answer})
    if not r.ok:
        raise SiteError(f"Posting answer failed: HTTP {r.status_code}")
    return parse_verdict(r.text)
