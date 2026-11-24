from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Paths:
    """Local files belonging to one puzzle. Only `solution` is committed."""

    year: int
    day: int

    @property
    def dir(self) -> Path:
        return Path(__file__).parents[1] / str(self.year)

    @property
    def solution(self) -> Path:
        return self.dir / f"{self.day}.py"

    @property
    def input(self) -> Path:
        return self.dir / f"{self.day}_input.txt"

    @property
    def puzzle(self) -> Path:
        return self.dir / f"{self.day}_puzzle.md"

    @property
    def answers(self) -> Path:
        return self.dir / f"{self.day}_answers.json"

    @property
    def module(self) -> str:
        return f"aoc.{self.year}.{self.day}"
