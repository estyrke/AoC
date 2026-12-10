import fileinput
from io import StringIO, TextIOBase

part1_test_input = """"""

part1_test_output = None


def part1(inp: TextIOBase):
    answer = None

    return answer


part2_test_input = part1_test_input

part2_test_output = None


def part2(inp: TextIOBase):
    answer = None

    return answer


if __name__ == "__main__":
    with fileinput.input(encoding="utf-8") as f:
        inp = "".join(f)
    print(part1(StringIO(inp)))
    print(part2(StringIO(inp)))
