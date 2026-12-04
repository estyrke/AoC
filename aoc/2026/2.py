import fileinput
from io import StringIO, TextIOBase

part1_test_input = """obbvb"""

part1_test_output = 16


def part1(inp: TextIOBase):
    order = "roygbv"

    program = inp.read().strip()

    pos = 0
    dist = 0
    for ch in program:
        next = order.index(ch)
        if next > pos:
            dist += next - pos
        else:
            dist += next - pos + len(order)
        pos = next
    return dist


part2_test_input = "rybryb"

part2_test_output = 32


def part2(inp: TextIOBase):
    order = "roygbv"

    program = list(inp.read().strip())

    pos = 0
    dist = 0

    while program:
        longest = (order + order)[pos + len(order) : pos : -1]
        next = None
        for ch in longest:
            if ch in program:
                next = program.pop(program.index(ch))
                break
        assert next is not None
        next = order.index(next)
        if next > pos:
            dist += next - pos
        else:
            dist += next - pos + len(order)
        pos = next

    return dist


if __name__ == "__main__":
    inp = "".join(fileinput.input(encoding="utf-8"))
    print(part1(StringIO(inp)))
    print(part2(StringIO(inp)))
