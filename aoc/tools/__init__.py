from io import TextIOBase

import parse


def parse_input(inp: TextIOBase, pattern: str):
    parser = parse.compile(pattern)
    for line in inp.readlines():
        result = parser.parse(line.strip())
        if result is None:
            raise RuntimeError(f"Failed to parse input line {line} using pattern {pattern}")
        yield result.fixed
