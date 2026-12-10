import fileinput
from io import StringIO, TextIOBase

from z3 import Int, IntNumRef, Optimize, Sum

from aoc.tools import bfs

part1_test_input = """[.##.] (3) (1,3) (2) (2,3) (0,2) (0,1) {3,5,4,7}
[...#.] (0,2,3,4) (2,3) (0,4) (0,1,2) (1,2,3,4) {7,5,12,7,2}
[.###.#] (0,1,2,3,4) (0,3,4) (0,1,2,4,5) (1,2) {10,11,11,5,10,5}"""

part1_test_output = 7


def part1(inp: TextIOBase):
    answer = 0

    for line in inp:
        pars = line.strip().split()
        btn = pars[0].strip("[]")
        wiring = [[int(y) for y in x.strip("()").split(",")] for x in pars[1:-1]]
        _jolt = [int(x) for x in pars[-1].strip("{}").split(",")]

        def neigh_fn(state: tuple[bool, ...], wiring=wiring):
            neigh = []
            for btn in wiring:
                neigh.append(tuple(not l if i in btn else l for i, l in enumerate(state)))
            return neigh

        answer += bfs(
            (False,) * len(btn), neigh_fn, lambda state, btn=btn: state == tuple(c == "#" for c in btn), raise_exc=True
        )

    return answer


part2_test_input = part1_test_input

part2_test_output = 33


def part2(inp: TextIOBase):
    answer = 0

    for line in inp:
        pars = line.strip().split()
        wiring = [[int(y) for y in x.strip("()").split(",")] for x in pars[1:-1]]
        jolt = [int(x) for x in pars[-1].strip("{}").split(",")]

        incs: list[list[int]] = []
        for w in wiring:
            inc = [0] * len(jolt)
            for pos in w:
                inc[pos] = 1

            incs.append(inc)

        s = Optimize()
        presses = [Int(f"btn{i}") for i, inc in enumerate(incs)]
        for p in presses:
            s.add(p >= 0)
        for i, j in enumerate(jolt):
            p = []
            for press, inc in zip(presses, incs, strict=True):
                if inc[i]:
                    p.append(press)
            s.add(Sum(p) == j)
        s.minimize(Sum(presses))
        s.check()
        m = s.model()  # 3 5 4 7
        for p in presses:
            val = m[p]
            assert isinstance(val, IntNumRef), type(val)
            answer += val.as_long()

    return answer


if __name__ == "__main__":
    with fileinput.input(encoding="utf-8") as f:
        inp = "".join(f)
    print(part1(StringIO(inp)))
    print(part2(StringIO(inp)))
