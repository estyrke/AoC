from collections import deque
from collections.abc import Callable, Hashable, Sequence
from typing import Literal, overload


@overload
def bfs[T: Hashable](start: T, neighbors_fn: Callable[[T], Sequence[T]]) -> dict[T, int]: ...


@overload
def bfs[T: Hashable](
    start: T,
    neighbors_fn: Callable[[T], Sequence[T]],
    goal_fn: Callable[[T], bool],
    *,
    raise_exc: Literal[False] = False,
) -> int | None: ...


@overload
def bfs[T: Hashable](
    start: T, neighbors_fn: Callable[[T], Sequence[T]], goal_fn: Callable[[T], bool], *, raise_exc: Literal[True]
) -> int: ...


def bfs[T: Hashable](
    start: T,
    neighbors_fn: Callable[[T], Sequence[T]],
    goal_fn: Callable[[T], bool] | None = None,
    *,
    raise_exc: bool = False,
) -> dict[T, int] | int | None:
    queue = deque([start])
    dist = {start: 0}

    while queue:
        curr = queue.popleft()
        if goal_fn and goal_fn(curr):
            return dist[curr]

        for nxt in neighbors_fn(curr):
            if nxt not in dist:
                dist[nxt] = dist[curr] + 1
                queue.append(nxt)

    if goal_fn and raise_exc:
        raise ValueError("Goal does not exist")
    return None if goal_fn else dist
