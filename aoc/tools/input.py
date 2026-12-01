import re
from collections.abc import Callable
from io import TextIOBase


def read_block(inp: TextIOBase) -> list[str]:
    lines = []
    while line := inp.readline():
        line = line.rstrip("\n")
        if not line and not lines:
            # Skip leading blanks
            continue
        elif not line:
            # Break on next blank
            break
        lines.append(line)
    return lines


def transform_lines[T](inp: str | list[str] | TextIOBase, fn: Callable[[str], T]) -> list[T]:
    """
    >>> transform_lines("1x2\\n3@4", ints)
    [[1, 2], [3, 4]]

    Returns:
        _type_: _description_
    """
    if isinstance(inp, TextIOBase):
        return [fn(l.rstrip("\n")) for l in inp.readlines()]
    elif isinstance(inp, str):
        return [fn(l) for l in inp.splitlines()]
    else:
        return [fn(l) for l in inp]


def regex(r: str, flags=0) -> Callable[[str], tuple[str, ...]]:
    pat = re.compile(r, flags)

    def fn(line: str) -> tuple:
        m = pat.fullmatch(line)
        if m is None:
            raise ValueError(f"{line} does not match regex {pat}")
        return m.groups()

    return fn


int_re = re.compile(r"-?\d+")


def ints(line: str) -> list[int]:
    return [int(i) for i in int_re.findall(line)]
