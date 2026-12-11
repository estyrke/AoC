import fileinput
from io import StringIO, TextIOBase

from aoc.tools.input import ints

part1_test_input = """acc = acc + 48 if acc < 460
acc = 1538 - acc
acc = 2109 - acc if acc > 1055
acc = acc + 513
acc = acc + -8 if acc > 1554
acc = 3937 - acc
acc = 4773 - acc if acc > 2385
acc = acc + 1 if acc > 2380
acc = 4765 - acc if acc < 2382
acc = acc + -1 if acc < 2384
acc = 4769 - acc if acc < 2385
acc = acc + -359"""

part1_test_output = 3545


def part1(inp: TextIOBase):
    globals = {"acc": 2026}

    for l in inp:
        if " if " in l:
            exec(l.strip() + " else acc", globals=globals)
        else:
            exec(l, globals=globals)

    return globals["acc"]


part2_test_input = part1_test_input
part2_test_output = 40


def get_output_range(expr: str, *, gt_limit: int | None = None, lt_limit: int | None = None):
    tokens = expr.strip().split()
    if tokens[2] == "acc":
        # acc = acc + offset if acc > op
        g = {"acc": 0}
        exec(expr, globals=g)
        offset = g["acc"]
        # return result - offset
        return (
            slice(
                gt_limit + offset + 1 if gt_limit is not None else None,
                lt_limit + offset if lt_limit is not None else None,
            ),
            1,
            -offset,
        )
    else:
        assert tokens[4] == "acc"
        # acc = offset + acc
        g0 = {"acc": 0}
        exec(expr, globals=g0)
        g1 = {"acc": 1}
        exec(expr, globals=g1)
        offset = g0["acc"]
        if g1["acc"] >= g0["acc"]:
            # result = offset + acc
            # return result - offset
            return (
                slice(
                    gt_limit + offset + 1 if gt_limit is not None else None,
                    lt_limit + offset if lt_limit is not None else None,
                ),
                1,
                -offset,
            )
        else:
            # acc = offset - acc if acc > op
            # return offset - result
            # acc = 2109 - acc if acc > 1055

            return (
                slice(
                    offset - lt_limit if lt_limit is not None else None,
                    offset - gt_limit + 1 if gt_limit is not None else None,
                ),
                -1,
                offset,
            )


def get_ranges_producing(prog: list[str], result: int):
    ranges_per_line = []
    for line in prog:
        ranges: list[tuple[slice, int, int]] = []
        if " if " in line:
            expr, cond = line.split(" if ")

            op = ints(cond)[0]

            if ">" in cond:
                r1 = (slice(None, op + 1), 1, 0)
                r2 = get_output_range(expr, gt_limit=op)
                ranges.append(r1)
                ranges.append(r2)

            else:
                assert "<" in cond
                ranges.append((slice(op, None), 1, 0))
                ranges.append(get_output_range(expr, lt_limit=op))
        else:
            ranges.append(get_output_range(line))

        ranges_per_line.append(ranges)

    counts: list[tuple[int, int]] = [(result, result)]
    for lineno in range(len(prog) - 1, -1, -1):
        ranges = ranges_per_line[lineno]
        new_counts: list[tuple[int, int]] = []
        for r, mul, add in ranges:
            for num in counts:
                if (r.start is None or num[0] >= r.start) and (r.stop is None or num[1] < r.stop):
                    # Wholly within range
                    shifted = (num[0] * mul + add, num[1] * mul + add)
                    new_counts.append((min(shifted), max(shifted)))
                elif (r.start is not None and num[1] <= r.start) or (r.stop is not None and num[0] >= r.stop):
                    # Wholly outside range
                    pass
                else:
                    # Split over boundary
                    if r.start is not None and num[0] <= r.start < num[1]:
                        shifted = (r.start * mul + add, num[1] * mul + add)
                        new_counts.append((min(shifted), max(shifted)))
                    elif r.stop is not None and num[0] <= r.stop <= num[1]:
                        shifted = (num[0] * mul + add, (r.stop - 1) * mul + add)
                        new_counts.append((min(shifted), max(shifted)))
                    else:
                        assert False

        merged_counts = []
        for r in sorted(new_counts):
            if len(merged_counts) == 0 or r[0] > merged_counts[-1][1] + 1:
                merged_counts.append(r)
            else:
                assert r[0] == merged_counts[-1][1] + 1, (merged_counts, r)
                merged_counts[-1] = (merged_counts[-1][0], r[1])

        counts = merged_counts
    return counts


def part2(inp: TextIOBase):
    prog = inp.readlines()

    ranges = get_ranges_producing(prog, 2026)
    num_inputs = sum(e - s + 1 for s, e in ranges)
    print(num_inputs)
    return num_inputs


if __name__ == "__main__":
    with fileinput.input(encoding="utf-8") as f:
        inp = "".join(f)
    print(part1(StringIO(inp)))
    print(part2(StringIO(inp)))
