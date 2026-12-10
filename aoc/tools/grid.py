import inspect
from collections.abc import Callable, Iterable
from typing import TypeIs, TypeVar

CellT = TypeVar("CellT")
type Transform[CellT] = Callable[[str], CellT]
type TransformWithPos[CellT] = Callable[[str, int, int], CellT]


def _required_positional(fn: Callable[..., object]) -> int:
    return sum(
        p.kind in (p.POSITIONAL_ONLY, p.POSITIONAL_OR_KEYWORD) and p.default is p.empty
        for p in inspect.signature(fn).parameters.values()
    )


def transform_has_pos(cb: Transform | TransformWithPos) -> TypeIs[TransformWithPos]:
    return _required_positional(cb) == 3


class Grid[CellT]:
    """Grid input helper

    >>> from io import StringIO
    >>> g = Grid(StringIO("####\\n#..#\\n####"))
    >>> g.height, g.width
    (3, 4)
    >>> g.raw
    [['#', '#', '#', '#'], ['#', '.', '.', '#'], ['#', '#', '#', '#']]
    >>> g.at((1, 2)), g.at((1, 3))
    ('.', '#')
    >>> g.neigh4(0, 0)
    [(1, 0), (0, 1)]
    >>> g.neigh4(1, 1)
    """

    def __init__(
        self, inp: Iterable[str], *, width=None, transform: Transform[CellT] | TransformWithPos[CellT] = lambda x: x
    ):
        rows = [list(l.strip()) for l in inp]
        assert all(len(r) == len(rows[0]) for r in rows), "Row lengths differ"

        if width is not None:
            assert len(rows[0]) == width

        if transform_has_pos(transform):
            rows = [[transform(ch, y, x) for x, ch in enumerate(row)] for y, row in enumerate(rows)]
        elif transform is not str:
            rows = [[transform(ch) for ch in row] for row in rows]

        self.rows = rows

    @property
    def raw(self):
        return self.rows

    @property
    def height(self):
        return len(self.rows)

    @property
    def width(self):
        return len(self.rows[0])

    def at(self, yx: tuple[int, int]):
        y, x = yx
        if y < 0 or x < 0:
            raise IndexError
        return self.rows[y][x]

    def neigh4(self, y: int, x: int) -> list[tuple[int, int]]:
        return [
            (y + dy, x + dx)
            for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1))
            if 0 <= y + dy < self.height and 0 <= x + dx < self.width
        ]

    def neigh8(self, y: int, x: int) -> list[tuple[int, int]]:
        return [
            (y + dy, x + dx)
            for dy in (-1, 0, 1)
            for dx in (-1, 0, 1)
            if (dy != 0 or dx != 0) and 0 <= y + dy < self.height and 0 <= x + dx < self.width
        ]

    def print(self):
        for y in range(self.height):
            for x in range(self.width):
                print(self.raw[y][x], end="")
            print()
