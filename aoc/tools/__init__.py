from io import TextIOBase

import parse

lazy from .a_star import a_star
lazy from .bfs import bfs
lazy from .dfs import dfs
lazy from .dijkstra import dijkstra

__all__ = ["a_star", "bfs", "dfs", "dijkstra", "parse_input"]


def parse_input(inp: TextIOBase, pattern: str):
    parser = parse.compile(pattern)
    for line in inp:
        result = parser.parse(line.strip())
        if result is None:
            raise RuntimeError(f"Failed to parse input line {line} using pattern {pattern}")
        yield result.fixed
