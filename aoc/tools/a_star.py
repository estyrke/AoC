import heapq
from collections.abc import Callable, Hashable, Sequence
from typing import Literal, overload


@overload
def a_star[T: Hashable](
    start: T,
    neighbors_fn: Callable[[T], Sequence[tuple[T, float]]],
    goal_fn: Callable[[T], bool],
    heuristic_fn: Callable[[T], float],
    *,
    raise_exc: Literal[False] = False,
) -> list[T] | None: ...


@overload
def a_star[T: Hashable](
    start: T,
    neighbors_fn: Callable[[T], Sequence[tuple[T, float]]],
    goal_fn: Callable[[T], bool],
    heuristic_fn: Callable[[T], float],
    *,
    raise_exc: Literal[True],
) -> list[T]: ...


def a_star[T: Hashable](
    start: T,
    neighbors_fn: Callable[[T], Sequence[tuple[T, float]]],
    goal_fn: Callable[[T], bool],
    heuristic_fn: Callable[[T], float],
    *,
    raise_exc: bool = False,
) -> list[T] | None:
    open_set = []
    counter = 0

    heapq.heappush(open_set, (heuristic_fn(start), counter, start))

    came_from = {}
    g_score = {start: 0.0}
    closed_set = set()

    while open_set:
        _, _, curr = heapq.heappop(open_set)
        if goal_fn(curr):
            path = [curr]
            while curr in came_from:
                curr = came_from[curr]
                path.append(curr)

            return path

        if curr in closed_set:
            continue
        closed_set.add(curr)

        for nxt, nxt_cost in neighbors_fn(curr):
            if nxt in closed_set:
                continue

            tentative_g = g_score[curr] + nxt_cost
            if tentative_g < g_score.get(nxt, float("inf")):
                came_from[nxt] = curr
                g_score[nxt] = tentative_g
                f_score = tentative_g + heuristic_fn(nxt)
                counter += 1
                heapq.heappush(open_set, (f_score, counter, nxt))

    if raise_exc:
        raise ValueError("Goal does not exist")
    return None
