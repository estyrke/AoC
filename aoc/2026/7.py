import fileinput
from io import StringIO, TextIOBase
from typing import Literal

import z3
from z3 import Real

from aoc.tools.input import ints

part1_test_input = """A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B"""

part1_test_output = "10185,13797"
IS_TEST = False


def get_pos(tgt: str, map: dict[str, tuple[int, int]], rel: list):
    if tgt in map:
        return map[tgt]
    for i, next in enumerate(rel):
        if tgt == next[0]:
            if len(next) == 3:
                _, n1, n2 = next
                # print(f"{tgt} is between {n1} and {n2}")
                p1 = get_pos(n1, map, rel[:i] + rel[i + 1 :])
                p2 = get_pos(n2, map, rel[:i] + rel[i + 1 :])

                if p1 is None or p2 is None:
                    return None
                map[tgt] = ((p1[0] + p2[0]) // 2, (p1[1] + p2[1]) // 2)
            else:
                _, src_n, x, y = next

                # print(f"{tgt} is {x}, {y} from {src_n}")
                src = get_pos(src_n, map, rel[:i] + rel[i + 1 :])
                if src is None:
                    return None
                map[tgt] = (src[0] + x, src[1] + y)
    return map[tgt]


def part1(inp: TextIOBase):
    map: dict[str, tuple[int, int]] = {}
    rel = []
    for l in inp:
        tokens = l.split()
        if " at " in l:
            tgt = tokens[0]
            coord = tokens[-1]
            map[tgt] = (ints(coord)[0], ints(coord)[1])
        elif " from " in l:
            tgt = tokens[0]
            src = tokens[-1]
            coord = tokens[2]
            rel.append([tgt, src] + ints(coord))
        elif " between " in l:
            tgt = tokens[0]
            p1 = tokens[-3]
            p2 = tokens[-1]
            rel.append([tgt, p1, p2])

    # print(map)
    # print(rel)
    # while rel:
    res = get_pos("SHOVEL", map, rel)
    assert res
    return f"{res[0]},{res[1]}"


part2_test_input = part1_test_input

part2_test_output = "10185,13797"

RelT = list[
    tuple[Literal["at"], str, int, int]
    | tuple[Literal["between"], str, str, str]
    | tuple[Literal["from"], str, str, int, int]
]


def find_required(tgt: str, rel: RelT):
    req = set()
    queue = [tgt]
    while queue:
        t2 = queue.pop(0)
        req.add(t2)
        for r in rel:
            if t2 in r[1:]:
                for other in r[1:]:
                    if type(other) is str and other != t2 and other not in req and other not in queue:
                        queue.append(other)
    return req


def part2(inp: TextIOBase):
    lines = inp.readlines()

    rel: RelT = []
    vars = set()
    s = z3.Solver()

    for l in lines:
        tokens = l.split()
        if " at " in l:
            tgt = tokens[0]
            coord = tokens[-1]
            x, y = ints(coord)
            rel.append(("at", tgt, x, y))
            vars.add(tgt)
        elif " from " in l:
            tgt = tokens[0]
            src = tokens[-1]
            x, y = ints(tokens[2])
            rel.append(("from", tgt, src, x, y))
            vars.add(tgt)
            vars.add(src)
        elif " between " in l:
            tgt = tokens[0]
            p1 = tokens[-3]
            p2 = tokens[-1]
            rel.append(("between", tgt, p1, p2))
            vars.add(tgt)
            vars.add(p1)
            vars.add(p2)
        else:
            assert False

    if IS_TEST:
        target = "SHOVEL"
    else:
        target = "X"
    req = find_required(target, rel)

    eqs = 0
    for r in rel:
        if r[0] == "at":
            tgt, x, y = r[1:]
            if tgt in req:
                eqs += 1
                s.add(Real(f"{tgt}_x") == x)
                s.add(Real(f"{tgt}_y") == y)
        elif r[0] == "from":
            tgt, src, x, y = r[1:]
            if tgt in req or src in req:
                assert tgt in req
                assert src in req
                eqs += 1
                s.add(Real(f"{tgt}_x") == Real(f"{src}_x") + x)
                s.add(Real(f"{tgt}_y") == Real(f"{src}_y") + y)
        elif r[0] == "between":
            tgt, p1, p2 = r[1:]
            if tgt in req or p1 in req or p2 in req:
                assert tgt in req
                assert p1 in req
                assert p2 in req
                eqs += 1
                s.add(Real(f"{tgt}_x") * 2 == Real(f"{p1}_x") + Real(f"{p2}_x"))
                s.add(Real(f"{tgt}_y") * 2 == Real(f"{p1}_y") + Real(f"{p2}_y"))
        else:
            assert False

    s.check()

    m = s.model()

    x = m[Real(f"{target}_x")]
    y = m[Real(f"{target}_y")]
    res = f"{x},{y}"

    return res


if __name__ == "__main__":
    inp = "".join(fileinput.input(encoding="utf-8"))
    print(part1(StringIO(inp)))
    print(part2(StringIO(inp)))
