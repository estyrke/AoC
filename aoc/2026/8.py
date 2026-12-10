import fileinput
from cmath import sqrt
from io import StringIO, TextIOBase

from aoc.tools.input import ints

part1_test_input = """Seed: abcde
Password start: 60
Password length: 8"""

part1_test_output = "dceacbed"


def part1(inp: TextIOBase):
    seed = inp.readline().split()[1]
    start = ints(inp.readline())[0]
    length = ints(inp.readline())[0]

    for step in range(1, start + length):
        if len(seed) >= start + length:
            break

        new = list(reversed(seed[step - 1 : step * 2 - 1]))
        seed += "".join(new)

    return seed[start - 1 : start + length - 1]


part2_test_input = part1_test_input

part2_test_output = "edebcaac"


def step_start(seed_len: int, step: int) -> int:
    """
    >>> step_start(5, 0)
    0
    >>> step_start(5, 1)
    5
    >>> step_start(5, 2)
    6
    >>> step_start(5, 3)
    8
    """
    if step == 0:
        return 0
    return seed_len + step * (0 + step - 1) // 2


def step_at(seed_len: int, pos: int) -> int:
    """
    >>> step_at(5, 4)
    0
    >>> step_at(5, 5)
    1
    >>> step_at(5, 6)
    2
    >>> step_at(5, 7)
    2
    >>> step_at(5, 8)
    3
    """
    step = 0.5 + sqrt(0.25 - (seed_len * 2 - pos * 2))
    if step.imag != 0:
        assert pos < seed_len
        return 0
    return int(step.real)


def at_pos(seed: str, pos: int):
    """
    >>> at_pos("abcde", 5)
    'a'
    >>> at_pos('abcde', 6)
    'c'
    >>> at_pos('abcde', 7)
    'b'
    >>> ''.join(at_pos('abcde', 59+i) for i in range(8))
    'dceacbed'
    """
    if pos < len(seed):
        return seed[pos]

    step = step_at(len(seed), pos)
    step_s = step_start(len(seed), step)

    fold = pos - step_s + 1
    step_src_end = step * 2 - 1

    new_pos = step_src_end - fold

    return at_pos(seed, new_pos)


def part2(inp: TextIOBase):
    seed = inp.readline().split()[1]
    start = ints(inp.readline())[0] + 100_000_000_000_000
    length = ints(inp.readline())[0]
    return "".join(at_pos(seed, start + i - 1) for i in range(length))


if __name__ == "__main__":
    with fileinput.input(encoding="utf-8") as f:
        inp = "".join(f)
    print(part1(StringIO(inp)))
    print(part2(StringIO(inp)))
