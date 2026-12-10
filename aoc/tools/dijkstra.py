import heapq
from collections.abc import Callable, Sequence
from typing import Hashable, cast, overload


@overload
def dijkstra[T: Hashable, CostT: int | float](
    start: T, neighbors_fn: Callable[[T], Sequence[tuple[T, CostT]]]
) -> dict[T, CostT]: ...


@overload
def dijkstra[T: Hashable, CostT: int | float](
    start: T, neighbors_fn: Callable[[T], Sequence[tuple[T, CostT]]], goal_fn: Callable[[T], bool]
) -> CostT | None: ...


def dijkstra[T: Hashable, CostT: int | float](
    start: T, neighbors_fn: Callable[[T], Sequence[tuple[T, CostT]]], goal_fn: Callable[[T], bool] | None = None
) -> dict[T, CostT] | CostT | None:
    pq = [(cast("CostT", 0), start)]
    dist = {start: cast("CostT", 0)}

    while pq:
        cost, curr = heapq.heappop(pq)
        if cost > dist.get(curr, float("inf")):
            continue
        if goal_fn and goal_fn(curr):
            return cost

        for nxt, step_cost in neighbors_fn(curr):
            new_cost = cast("CostT", cost + step_cost)
            if new_cost < dist.get(nxt, float("inf")):
                dist[nxt] = new_cost
                heapq.heappush(pq, (new_cost, nxt))

    return None if goal_fn else dist
