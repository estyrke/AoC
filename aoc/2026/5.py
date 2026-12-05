import fileinput
from io import StringIO, TextIOBase

part1_test_input = """[9] [*9] [/2] [1->9] [oct] [bksp]"""

part1_test_output = 4268


def tr2(x: str, n: int) -> int:
    if "*" in x:
        n2 = int(x[1:])
        return n * n2
    elif "/" in x:
        n2 = int(x[1:])
        return n // n2
    elif "->" in x:
        f, t = x.split("->", 1)
        return int(str(n).replace(f, t))
    elif x == "oct":
        return int(oct(n)[2:])
    elif x == "bksp":
        return int(str(n)[:-1]) if n > 9 else 0
    else:
        return int(str(n) + x)


def part1(inp: TextIOBase):
    btns = inp.readline().strip().split()
    edges = []
    for b in btns:
        edges.append(b.strip("[]"))

    vals = [0]
    visited = {0}
    for i in range(3):
        assert len(vals) < 100
        old_vals = list(vals)
        for edge in edges:
            for v in old_vals:
                new = tr2(edge, v)
                if new not in visited:
                    vals.append(new)
                    visited.add(new)

    return sum(vals)


part2_test_input = part1_test_input

part2_test_output = 35332647


def part2(inp: TextIOBase):
    btns = inp.readline().strip().split()
    edges = []
    for b in btns:
        edges.append(b.strip("[]"))

    vals = [0]
    visited = {0}
    while True:
        assert len(vals) < 10000
        old_vals = list(vals)
        for edge in edges:
            for v in old_vals:
                new = tr2(edge, v)
                if new not in visited and new < 10000:
                    vals.append(new)
                    visited.add(new)
        if old_vals == vals:
            break
    return sum(vals)


if __name__ == "__main__":
    inp = "".join(fileinput.input(encoding="utf-8"))
    print(part1(StringIO(inp)))
    print(part2(StringIO(inp)))
