import fileinput
from io import StringIO, TextIOBase

from aoc.tools.grid import Grid

part1_test_input = """#.###
.##.#
##.##
.#.#.
.##.#"""

part1_test_output = 1


def part1(inp: TextIOBase):
    answer = None

    g = Grid(inp, transform=lambda x: 1 if x == "#" else 0)

    xs = []
    ys = []
    for y in range(g.height):
        for x in range(g.width):
            if g.at((y, x)):
                xs.append(x)
                ys.append(y)

    answer = 0
    print(list(zip(xs, ys)))
    for i1 in range(len(xs)):
        for i2 in range(i1 + 1, len(xs)):
            x1, x2 = xs[i1], xs[i2]
            y1, y2 = ys[i1], ys[i2]
            if y1 != y2 or x1 >= x2:
                continue
            w = x2 - x1
            if y1 + w >= g.height:
                continue
            if g.at((y1 + w, x1)) and g.at((y2 + w, x2)):
                answer += 1
    return answer


part2_test_input = part1_test_input
part2_test_input = """#######
#######
#######
#######
#######
#######
#######"""
part2_test_output = 196


def part2(inp: TextIOBase):
    g = Grid(inp, transform=lambda x: 1 if x == "#" else 0)

    xs = []
    ys = []
    for y in range(g.height):
        for x in range(g.width):
            if g.at((y, x)):
                xs.append(x)
                ys.append(y)
                print("#", end="")
            else:
                print(".", end="")
        print()

    answer = set()
    for i1 in range(len(xs)):
        for i2 in range(i1 + 1, len(xs)):
            x1, x2 = xs[i1], xs[i2]
            y1, y2 = ys[i1], ys[i2]

            dx = x2 - x1
            dy = y2 - y1

            if dy == 0:
                continue

            x3, y3 = x2 - dy, y2 + dx
            x4, y4 = x1 - dy, y1 + dx
            try:
                if g.at((y3, x3)) and g.at((y4, x4)):
                    answer.add(tuple(sorted(((x1, y1), (x2, y2), (x3, y3), (x4, y4)))))
            except IndexError:
                pass
    return len(answer)


if __name__ == "__main__":
    inp = "".join(fileinput.input(encoding="utf-8"))
    print(part1(StringIO(inp)))
    print(part2(StringIO(inp)))
