import fileinput
from collections.abc import Sequence
from functools import cache
from io import StringIO, TextIOBase

from aoc.tools.a_star import a_star
from aoc.tools.dfs import dfs
from aoc.tools.grid import Grid

part1_test_input = """###################
#@#...#@....#@....#
#.#.#.#.###.#.#####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################

#########################
#@..#.#@....#@..#.#@....#
#.###.#.#####.#.#.#####.#
#.....#.#...#.#.#.#.#...#
#####.#.#.###.###.#.#.###
#....S#....S#....S#....S#
#########################

#########################
#@..#...#@....#.#@......#
#.#.#.#.#.#####.#.#.#####
#.#...#.#.#.....#.#.....#
#.#######.#.###.#.#####.#
#...#...#.#...#.#.#...#.#
#.#.#.###.###.#.#.###.#.#
#.#....S#.....#S#...#..S#
#########################"""

part1_test_output = 48384


def part1(inp: TextIOBase):
    answer = 1

    for block in inp.read().split("\n\n"):
        g = Grid(block.splitlines())
        robots = []
        shelters = set()
        for y in range(g.height):
            for x in range(g.width):
                if g.at((y, x)) == "@":
                    robots.append((y, x))
                elif g.at((y, x)) == "S":
                    shelters.add((y, x))

        def neigh_fn(pos: tuple[int, int], g=g):
            return [n for n in g.neigh4(pos[0], pos[1]) if g.at(n) != "#"]

        dists = [dfs(r, neigh_fn, lambda x, s=shelters: x in s, raise_exc=True) for r in robots]
        answer *= sum(dists)
    return answer


part2_test_input = part1_test_input

part2_test_output = 21 * 16 * 34


def calc_dist(g, robots, shelters):
    State = tuple[tuple[int, int], ...]

    def neigh_fn_single(pos: tuple[int, int], g=g):
        return [n for n in g.neigh4(pos[0], pos[1]) if g.at(n) != "#"]

    @cache
    def cached_dfs(r: tuple[int, int]):
        return dfs(r, neigh_fn_single, lambda q: q in shelters, raise_exc=True)

    def get_dists(robots: Sequence[tuple[int, int]]):
        return [cached_dfs(r) for r in robots]

    def neigh_fn(state: State) -> list[tuple[State, int]]:
        neighs = []
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            new = tuple((y + dy, x + dx) if g.at((y + dy, x + dx)) != "#" else (y, x) for y, x in state)
            if new != state:
                neighs.append((new, 1))

        return neighs

    def goal_fn(state: State) -> bool:
        return set(state) - shelters == set()

    def heuristic(state: State) -> float:
        return max(get_dists(state))

    dist = a_star(tuple(robots), neigh_fn, goal_fn, heuristic, raise_exc=True)
    assert dist
    return len(dist) - 1


def part2(inp: TextIOBase):
    answer = 1

    for block in inp.read().split("\n\n"):
        g = Grid(block.splitlines())
        robots = []
        shelters = set()
        for y in range(g.height):
            for x in range(g.width):
                if g.at((y, x)) == "@":
                    robots.append((y, x))
                elif g.at((y, x)) == "S":
                    shelters.add((y, x))

        answer *= calc_dist(g, robots, shelters)
    return answer


if __name__ == "__main__":
    with fileinput.input(encoding="utf-8") as f:
        inp = "".join(f)
    print(part1(StringIO(inp)))
    print(part2(StringIO(inp)))
