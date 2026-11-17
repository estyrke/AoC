"""Local record of submitted answers, so known-bad answers are never posted twice."""

import json
import re
from pathlib import Path
from typing import Optional

from aoc.site import Verdict


def _as_int(answer: str) -> Optional[int]:
    return int(answer) if re.fullmatch(r"-?\d+", answer) else None


class History:
    def __init__(self, path: Path):
        self.path = path
        self.data: dict[str, dict] = json.loads(path.read_text()) if path.exists() else {}

    def _part(self, part: int) -> dict:
        return self.data.setdefault(str(part), {"correct": None, "wrong": [], "low": None, "high": None})

    def save(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(self.data, indent=2) + "\n")

    def correct(self, part: int) -> Optional[str]:
        return self._part(part)["correct"]

    def next_part(self) -> Optional[int]:
        """The first unsolved part, or None when both are solved."""
        for part in (1, 2):
            if self.correct(part) is None:
                return part
        return None

    def rejection(self, part: int, answer) -> Optional[str]:
        """Reason why `answer` is certainly wrong, if we know one."""
        a = str(answer)
        p = self._part(part)
        if a in p["wrong"]:
            return "already submitted and rejected"
        if (n := _as_int(a)) is not None:
            if p["low"] is not None and n <= p["low"]:
                return f"too low (an answer of {p['low']} was already too low)"
            if p["high"] is not None and n >= p["high"]:
                return f"too high (an answer of {p['high']} was already too high)"
        return None

    def set_correct(self, part: int, answer):
        self._part(part)["correct"] = str(answer)
        self.save()

    def record(self, part: int, answer, verdict: Verdict):
        a = str(answer)
        p = self._part(part)
        if verdict.kind == "correct":
            p["correct"] = a
        elif verdict.kind == "wrong":
            if a not in p["wrong"]:
                p["wrong"].append(a)
            n = _as_int(a)
            if n is not None and verdict.hint == "low":
                p["low"] = n if p["low"] is None else max(p["low"], n)
            if n is not None and verdict.hint == "high":
                p["high"] = n if p["high"] is None else min(p["high"], n)
        self.save()

    def sync(self, accepted: list[str]):
        """Take in the accepted answers shown on the puzzle page."""
        for part, answer in enumerate(accepted[:2], start=1):
            self._part(part)["correct"] = answer
        self.save()
