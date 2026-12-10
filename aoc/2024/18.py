import sys
from io import StringIO, TextIOBase

from aoc.tools import bfs

part1_test_input = """5,4
4,2
4,5
3,0
2,1
6,3
2,4
1,5
0,6
3,3
2,6
5,1
1,2
5,5
2,5
6,5
1,4
0,4
6,4
1,1
6,1
1,0
0,5
1,6
2,0"""

part1_test_output = 22

IS_TEST: bool = False


def part1(inp: TextIOBase):
    if IS_TEST:
        w, h = 7, 7
        steps = 12
    else:
        w, h = 71, 71
        steps = 1024

    bytes = [tuple(int(b) for b in l.split(",")) for l in inp]

    map = [["." for _ in range(w)] for _ in range(h)]
    for i in range(steps):
        x, y = bytes[i]
        map[y][x] = "#"

    def neigh_fn(pos: tuple[int, int]) -> list[tuple[int, int]]:
        neigh = []
        x, y = pos
        for dx, dy in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
            nx, ny = x + dx, y + dy
            if nx < 0 or ny < 0 or nx >= len(map[0]) or ny >= len(map):
                continue
            if map[ny][nx] == "#":
                continue
            neigh.append((nx, ny))
        return neigh

    return bfs((0, 0), neigh_fn, lambda pos: pos == (w - 1, h - 1))


part2_test_input = part1_test_input

part2_test_output = "6,1"


def part2(inp: TextIOBase):
    if IS_TEST:
        w, h = 7, 7
    else:
        w, h = 71, 71

    bytes = [tuple(int(b) for b in l.split(",")) for l in inp]

    max_steps = len(bytes)
    min_steps = 0
    while True:
        curr_steps = (max_steps + min_steps) // 2
        print(min_steps, max_steps, curr_steps)
        map = [["." for _ in range(w)] for _ in range(h)]
        for i in range(curr_steps):
            x, y = bytes[i]
            map[y][x] = "#"

        def neigh_fn(pos: tuple[int, int], map=map) -> list[tuple[int, int]]:
            neigh = []
            x, y = pos
            for dx, dy in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
                nx, ny = x + dx, y + dy
                if nx < 0 or ny < 0 or nx >= len(map[0]) or ny >= len(map):
                    continue
                if map[ny][nx] == "#":
                    continue
                neigh.append((nx, ny))
            return neigh

        res = bfs((0, 0), neigh_fn, lambda pos: pos == (w - 1, h - 1))
        if res is None:
            max_steps = curr_steps
        else:
            min_steps = curr_steps
        if max_steps - min_steps <= 1:
            return ",".join(str(b) for b in bytes[max_steps - 1])


if __name__ == "__main__":
    inp = sys.stdin.read()
    print(part1(StringIO(inp)))
    print(part2(StringIO(inp)))
