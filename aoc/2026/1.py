import fileinput
from collections import defaultdict
from functools import reduce
from io import StringIO, TextIOBase
from operator import mul

from aoc.tools.input import transform_lines

part1_test_input = """57
57
55
57
76
78
57
45
43
78
43
76
43
78
57
45
57
76
43
43
76"""

part1_test_output = 186276


def part1(inp: TextIOBase):
    ids = transform_lines(inp, int)

    counts = defaultdict(int)
    for id in ids:
        counts[id] += 1

    s = sorted(counts.items(), key=lambda x: -x[1])

    return reduce(mul, [x[0] for x in s[:3]], 1)


part2_test_input = part1_test_input

part2_test_output = 193050


def part2(inp: TextIOBase):
    ids = transform_lines(inp, int)

    counts = defaultdict(int)
    for id in ids:
        counts[id] += 1

    s = sorted(counts.items(), key=lambda x: x[1])

    return reduce(mul, [x[0] for x in s[:3]], 1)


if __name__ == "__main__":
    inp = "".join(fileinput.input(encoding="utf-8"))
    print(part1(StringIO(inp)))
    print(part2(StringIO(inp)))
