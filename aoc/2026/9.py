import fileinput
from collections import defaultdict, deque
from collections.abc import Sequence
from dataclasses import dataclass
from functools import cache
from io import StringIO, TextIOBase
from typing import Literal

part1_test_input = """..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
.........."""
part1_test_output = 1853455

type Grid = tuple[str, ...]
type Pos = tuple[int, int]


def neigh4(g: Sequence[Sequence], y: int, x: int) -> list[Pos]:
    return [
        (y + dy, x + dx)
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1))
        if 0 <= y + dy < len(g) and 0 <= x + dx < len(g[0])
    ]


def at(g: Grid, yx: Pos) -> str:
    return g[yx[0]][yx[1]]


def print_g(g: Grid):
    for y in range(len(g)):
        for x in range(len(g[0])):
            print(g[y][x], end="")
        print()


def g_replace(g: Grid, replacements: dict[Pos, str]) -> Grid:
    return tuple("".join(replacements.get((y, x), ch) for x, ch in enumerate(line)) for y, line in enumerate(g))


@cache
def get_expected_path_len(g: Grid):
    return len(g) * len(g[0]) - sum(l.count("#") for l in g)


def cost(y: int, x: int, ch: str) -> int:
    if ch == "|":
        bt = 2
    elif ch == "-":
        bt = 3
    elif ch == "F":
        bt = 5
    elif ch == "7":
        bt = 7
    elif ch == "L":
        bt = 11
    elif ch == "J":
        bt = 13
    else:
        assert False
    return bt * (1 + y + x * 1000)


def part1(inp: TextIOBase):
    g = tuple(l.strip() for l in inp)
    assert all(len(r) == len(g[0]) for r in g), "Row lengths differ"

    missing = set()
    for y in range(len(g)):
        for x in range(len(g[0])):
            if g[y][x] == ".":
                missing.add((y, x))

    g = fix_obvious(g, missing)

    time = 0
    for y in range(len(g)):
        for x in range(len(g[0])):
            ch = g[y][x]
            if ch in "FJL7|-":
                time += cost(y, x, ch)
    return time


part2_test_input = part1_test_input

part2_test_output = 2663193


def get_possible(g: Sequence[Sequence[str]], y: int, x: int) -> set[Literal["|", "-", "F", "J", "L", "7"]]:
    possible: set[Literal["|", "-", "F", "J", "L", "7"]] = {"|", "-", "F", "J", "L", "7"}
    if y == 0:
        possible -= set("JL|")
    elif g[y - 1][x] in "#-JL":
        possible -= set("|JL")
    elif g[y - 1][x] in "F7|":
        possible -= set("-7F")

    if x == 0:
        possible -= set("J7-")
    elif g[y][x - 1] in "#|7J":
        possible -= set("-7J")
    elif g[y][x - 1] in "-FL":
        possible -= set("|FL")

    if y == len(g) - 1:
        possible -= set("F7|")
    elif g[y + 1][x] in "#-F7":
        possible -= set("|F7")
    elif g[y + 1][x] in "|JL":
        possible -= set("-JL")

    if x == len(g[0]) - 1:
        possible -= set("FL-")
    elif g[y][x + 1] in "#|FL":
        possible -= set("-FL")
    elif g[y][x + 1] in "-7J":
        possible -= set("|7J")
    return possible


def has_loop(g: Grid, start: Pos, start_prev: Pos, *, max_len: int = 0) -> bool:
    pos, prev = start, start_prev
    new_len = 0
    while True:
        ch = at(g, pos)
        if ch == ".":
            return False
        if pos == start_prev:
            return new_len + 1 < max_len
        new_len += 1

        y, x = pos
        if ch == "L":
            new_poses = [(y - 1, x), (y, x + 1)]
        elif ch == "F":
            new_poses = [(y + 1, x), (y, x + 1)]
        elif ch == "J":
            new_poses = [(y - 1, x), (y, x - 1)]
        elif ch == "7":
            new_poses = [(y + 1, x), (y, x - 1)]
        elif ch == "-":
            new_poses = [(y, x - 1), (y, x + 1)]
        elif ch == "|":
            new_poses = [(y - 1, x), (y + 1, x)]
        else:
            assert False, "Stepped onto breakage"
        assert prev in new_poses
        pos, prev = (new_poses[1] if new_poses[0] == prev else new_poses[0]), pos


def loop(g: Sequence[Sequence[str]]) -> int:
    queue = deque([(0, 0)])
    visited = set()
    while queue:
        n = queue.pop()
        if n == (0, 0) and n in visited:
            return len(visited)
        if n not in visited:
            visited.add(n)
            y2, x2 = n
            if g[y2][x2] in "-LF" and (y2, x2 + 1) not in visited:
                queue.append((y2, x2 + 1))
            if g[y2][x2] in "-J7" and (y2, x2 - 1) not in visited:
                queue.append((y2, x2 - 1))
            if g[y2][x2] in "|LJ" and (y2 - 1, x2) not in visited:
                queue.append((y2 - 1, x2))
            if g[y2][x2] in "|F7" and (y2 + 1, x2) not in visited:
                queue.append((y2 + 1, x2))
    return len(visited)


def apply_overlay[T: list[str] | tuple[str, ...]](g: T, overlay: dict[Pos, str]) -> T:
    gen = ("".join(overlay.get((y, x), ch) for x, ch in enumerate(line)) for y, line in enumerate(g))
    if isinstance(g, tuple):
        # pyrefly: ignore[bad-return]
        return tuple(gen)
    # pyrefly: ignore[bad-return]
    return list(gen)


@dataclass(frozen=True)
class State:
    pos: Pos
    prev: Pos
    cost: int
    path_len: int
    overlay: str


def explore_fill(g: Grid, start: State):
    queue: deque[Pos] = deque([start.pos])
    visited = set()
    exits = defaultdict(list)
    entries = defaultdict(list)
    while queue:
        s = queue.pop()
        if s not in visited:
            visited.add(s)

            y, x = s
            for neigh in neigh4(g, y, x):
                if neigh in visited:
                    continue
                if at(g, neigh) == ".":
                    queue.append(neigh)
                elif (
                    (neigh[0] - y == 1 and at(g, neigh) in "JL|")
                    or (neigh[0] - y == -1 and at(g, neigh) in "F7|")
                    or (neigh[1] - x == 1 and at(g, neigh) in "J7-")
                    or (neigh[1] - x == -1 and at(g, neigh) in "FL-")
                ):
                    entries[neigh].append(s)
                    exits[s].append(neigh)

    visited = sorted(visited)
    assert all(len(e) == 1 for e in exits.values())
    overlay_index = {p: i for i, p in enumerate(visited)}

    def overlay_at(pos: Pos, overlay: str) -> str:
        if pos in overlay_index:
            return overlay[overlay_index[pos]]
        return at(g, pos)

    def get_possible_overlay(pos: Pos, overlay: str) -> list[Literal["|", "-", "F", "J", "L", "7"]]:
        possible: set[Literal["|", "-", "F", "J", "L", "7"]] = {"|", "-", "F", "J", "L", "7"}
        y, x = pos
        if y == 0:
            possible -= set("JL|")
        elif overlay_at((y - 1, x), overlay) in "#-JL":
            possible -= set("|JL")
        elif overlay_at((y - 1, x), overlay) in "F7|":
            possible -= set("-7F")

        if x == 0:
            possible -= set("J7-")
        elif overlay_at((y, x - 1), overlay) in "#|7J":
            possible -= set("-7J")
        elif overlay_at((y, x - 1), overlay) in "-FL":
            possible -= set("|FL")

        if y == len(g) - 1:
            possible -= set("F7|")
        elif overlay_at((y + 1, x), overlay) in "#-F7":
            possible -= set("|F7")
        elif overlay_at((y + 1, x), overlay) in "|JL":
            possible -= set("-JL")

        if x == len(g[0]) - 1:
            possible -= set("FL-")
        elif overlay_at((y, x + 1), overlay) in "#|FL":
            possible -= set("-FL")
        elif overlay_at((y, x + 1), overlay) in "-7J":
            possible -= set("|7J")
        return sorted(possible)

    @dataclass(frozen=True)
    class ExpState:
        pos: Pos
        prev: Pos
        overlay: str

    def get_neighbors(s: ExpState) -> list[ExpState]:
        y, x = s.pos
        ch1 = overlay_at(s.pos, s.overlay)

        assert ch1 == "."
        if ch1 == ".":
            possible_chs = get_possible_overlay(s.pos, s.overlay)
        elif ch1 in "LFJ7-|":
            possible_chs = [ch1]
        else:
            assert False, "Stepped onto breakage"

        neighs = []
        for ch in possible_chs:
            if ch == "L":
                new_poses = [(y - 1, x), (y, x + 1)]
            elif ch == "F":
                new_poses = [(y + 1, x), (y, x + 1)]
            elif ch == "J":
                new_poses = [(y - 1, x), (y, x - 1)]
            elif ch == "7":
                new_poses = [(y + 1, x), (y, x - 1)]
            elif ch == "-":
                new_poses = [(y, x - 1), (y, x + 1)]
            elif ch == "|":
                new_poses = [(y - 1, x), (y + 1, x)]
            else:
                assert False, "Stepped onto breakage"

            new_pos = new_poses[1] if new_poses[0] == s.prev else new_poses[0]

            if ch == ch1:
                neighs.append(ExpState(new_pos, s.pos, s.overlay))
            else:
                assert overlay_at(s.pos, s.overlay) == "."
                overlay_idx = overlay_index[s.pos]
                new_overlay = s.overlay[:overlay_idx] + ch + s.overlay[overlay_idx + 1 :]
                neighs.append(ExpState(new_pos, s.pos, new_overlay))
        return neighs

    queue2: deque[ExpState] = deque([ExpState(start.pos, start.prev, "." * len(visited))])
    visited2 = set()
    valid: list[dict[Pos, str]] = []
    while queue2:
        s = queue2.pop()
        if s not in visited2:
            visited2.add(s)

            if "." not in s.overlay:
                valid.append({v: s.overlay[i] for i, v in enumerate(visited)})
            elif overlay_at(s.pos, s.overlay) != ".":
                # Back on the grid, look for the next entrance
                for e1, e2s in exits.items():
                    assert len(e2s) == 1
                    if overlay_at(e1, s.overlay) == ".":
                        queue2.append(ExpState(e1, e2s[0], s.overlay))
                        break
            else:
                y, x = s.pos

                for neigh in get_neighbors(s):
                    if neigh not in visited2:
                        queue2.append(neigh)

    maybe_valid = valid
    valid = []
    for v in maybe_valid:
        g2 = apply_overlay(g, v)
        for e1, e2 in exits.items():
            assert len(e2) == 1
            if has_loop(g2, e1, e2[0], max_len=get_expected_path_len(g)):
                break
        else:
            valid.append(v)
    assert len(valid) > 0
    return valid


def fix_obvious(g: Grid, missing: set[Pos]) -> Grid:
    queue = deque(missing)
    new_g = [list(l) for l in g]

    while queue:
        y, x = queue.popleft()

        if new_g[y][x] != ".":
            continue

        possible = get_possible(new_g, y, x)

        if len(possible) == 1:
            new_g[y][x] = possible.pop()
            missing.remove((y, x))
            for n in neigh4(new_g, y, x):
                if n in missing:
                    queue.append(n)
    return tuple("".join(l) for l in new_g)


def loop_len(g: Grid, start: Pos, start_prev: Pos) -> int:
    pos, prev = start, start_prev
    new_len = 0
    while True:
        ch = at(g, pos)
        if ch == ".":
            return 0
        if pos == start_prev:
            return new_len
        new_len += 1

        y, x = pos
        if ch == "L":
            new_poses = [(y - 1, x), (y, x + 1)]
        elif ch == "F":
            new_poses = [(y + 1, x), (y, x + 1)]
        elif ch == "J":
            new_poses = [(y - 1, x), (y, x - 1)]
        elif ch == "7":
            new_poses = [(y + 1, x), (y, x - 1)]
        elif ch == "-":
            new_poses = [(y, x - 1), (y, x + 1)]
        elif ch == "|":
            new_poses = [(y - 1, x), (y + 1, x)]
        else:
            assert False, "Stepped onto breakage"
        assert prev in new_poses
        pos, prev = (new_poses[1] if new_poses[0] == prev else new_poses[0]), pos


def part2(inp: TextIOBase):
    g = tuple(l.strip() for l in inp)
    assert all(len(r) == len(g[0]) for r in g), "Row lengths differ"

    missing = set()
    for y in range(len(g)):
        for x in range(len(g[0])):
            if g[y][x] == ".":
                missing.add((y, x))

    g = fix_obvious(g, missing)

    empty = []
    blocked = 0
    for y in range(len(g)):
        for x in range(len(g[0])):
            ch = g[y][x]
            if ch == ".":
                empty.append((y, x))
            elif ch == "#":
                blocked += 1

    expected_path_len = len(g) * len(g[0]) - blocked
    overlay_index = {(y, x): i for i, (y, x) in enumerate(empty)}

    def overlay_at(pos: Pos, overlay: str) -> str:
        if pos in overlay_index:
            return overlay[overlay_index[pos]]
        return at(g, pos)

    def get_possible_overlay(pos: Pos, overlay: str) -> list[Literal["|", "-", "F", "J", "L", "7"]]:
        possible: set[Literal["|", "-", "F", "J", "L", "7"]] = {"|", "-", "F", "J", "L", "7"}
        y, x = pos
        if y == 0:
            possible -= set("JL|")
        elif overlay_at((y - 1, x), overlay) in "#-JL":
            possible -= set("|JL")
        elif overlay_at((y - 1, x), overlay) in "F7|":
            possible -= set("-7F")

        if x == 0:
            possible -= set("J7-")
        elif overlay_at((y, x - 1), overlay) in "#|7J":
            possible -= set("-7J")
        elif overlay_at((y, x - 1), overlay) in "-FL":
            possible -= set("|FL")

        if y == len(g) - 1:
            possible -= set("F7|")
        elif overlay_at((y + 1, x), overlay) in "#-F7":
            possible -= set("|F7")
        elif overlay_at((y + 1, x), overlay) in "|JL":
            possible -= set("-JL")

        if x == len(g[0]) - 1:
            possible -= set("FL-")
        elif overlay_at((y, x + 1), overlay) in "#|FL":
            possible -= set("-FL")
        elif overlay_at((y, x + 1), overlay) in "-7J":
            possible -= set("|7J")
        return sorted(possible)

    goal = (1, 0)

    @cache
    def get_farthest_neighbor(start: Pos, start_prev: Pos) -> tuple[Pos, Pos, int, int]:
        pos, prev = start, start_prev
        new_cost = 0
        new_len = 0
        while True:
            ch = at(g, pos)
            if ch == "." or pos == start_prev or pos == goal:
                return (pos, prev, new_cost, new_len)
            new_cost += cost(pos[0], pos[1], ch)
            new_len += 1

            y, x = pos
            if ch == "L":
                new_poses = [(y - 1, x), (y, x + 1)]
            elif ch == "F":
                new_poses = [(y + 1, x), (y, x + 1)]
            elif ch == "J":
                new_poses = [(y - 1, x), (y, x - 1)]
            elif ch == "7":
                new_poses = [(y + 1, x), (y, x - 1)]
            elif ch == "-":
                new_poses = [(y, x - 1), (y, x + 1)]
            elif ch == "|":
                new_poses = [(y - 1, x), (y + 1, x)]
            else:
                assert False, "Stepped onto breakage"
            assert prev in new_poses
            pos, prev = (new_poses[1] if new_poses[0] == prev else new_poses[0]), pos

    explored_fills = {}
    filled_areas = 0
    fill_combinations = 1

    def get_neighbors(s: State) -> list[State]:
        nonlocal explored_fills, filled_areas, fill_combinations, g
        y, x = s.pos
        ch1 = overlay_at(s.pos, s.overlay)

        if ch1 == ".":
            # print("orig", s.overlay)
            neighs = []
            assert s.overlay[overlay_index[s.pos]] == "."
            if s.pos not in explored_fills:
                fills = explore_fill(g, s)
                if len(fills) == 1:
                    g = apply_overlay(g, fills[0])
                    get_farthest_neighbor.cache_clear()
                    raise StopIteration()
                filled_areas += 1
                fill_combinations *= len(fills)
                assert s.pos in fills[0]
                for pos in fills[0]:
                    explored_fills[pos] = fills
                for fill in explored_fills[s.pos]:
                    new_overlay = "".join(
                        fill[pos] if pos in fill else s.overlay[i] for pos, i in overlay_index.items()
                    )
                    assert new_overlay[overlay_index[s.pos]] != "."
                    # print(" new", new_overlay)
                    neighs.extend(get_neighbors(State(s.pos, s.prev, s.cost, s.path_len, new_overlay)))
            return neighs

        assert ch1 in "LFJ7-|", "Stepped onto breakage"

        ch = ch1
        if ch == "L":
            new_poses = [(y - 1, x), (y, x + 1)]
        elif ch == "F":
            new_poses = [(y + 1, x), (y, x + 1)]
        elif ch == "J":
            new_poses = [(y - 1, x), (y, x - 1)]
        elif ch == "7":
            new_poses = [(y + 1, x), (y, x - 1)]
        elif ch == "-":
            new_poses = [(y, x - 1), (y, x + 1)]
        elif ch == "|":
            new_poses = [(y - 1, x), (y + 1, x)]
        else:
            assert False, "Stepped onto breakage"

        assert s.prev in new_poses
        new_pos = new_poses[1] if new_poses[0] == s.prev else new_poses[0]
        if at(g, s.pos) != ".":
            # print("jump")
            new_pos, new_prev, new_cost, new_len = get_farthest_neighbor(s.pos, s.prev)

            return [State(new_pos, new_prev, s.cost + new_cost, s.path_len + new_len, s.overlay)]
            # neighs.append(State(new_pos, s.pos, s.cost + cost(y, x, ch), s.path_len + 1, s.overlay))
        else:
            assert overlay_at(s.pos, s.overlay) != "."
            new_state = State(new_pos, s.pos, s.cost + cost(y, x, ch), s.path_len + 1, s.overlay)
            return [new_state]

    while True:
        empty = []
        blocked = 0
        explored_fills = {}
        filled_areas = 0
        fill_combinations = 1

        for y in range(len(g)):
            for x in range(len(g[0])):
                ch = g[y][x]
                if ch == ".":
                    empty.append((y, x))
                elif ch == "#":
                    blocked += 1

        expected_path_len = len(g) * len(g[0]) - blocked

        overlay_index = {(y, x): i for i, (y, x) in enumerate(empty)}

        queue: deque[State] = deque([State((0, 0), goal, 0, 0, "." * len(empty))])
        visited = set()
        while queue:
            s = queue.pop()
            if s not in visited:
                visited.add(s)

                y, x = s.pos
                if s.pos == goal:
                    if s.path_len >= expected_path_len - 1:
                        final = get_possible_overlay(s.pos, s.overlay)
                        assert len(final) == 1
                        return s.cost + cost(y, x, final[0])

                    # At start without full coverage, drop branch
                    continue

                try:
                    for neigh in get_neighbors(s):
                        if neigh not in visited:
                            queue.append(neigh)
                except StopIteration:
                    # Graph updated, start over
                    break


if __name__ == "__main__":
    with fileinput.input(encoding="utf-8") as f:
        inp = "".join(f)
    print(part1(StringIO(inp)))
    print(part2(StringIO(inp)))
