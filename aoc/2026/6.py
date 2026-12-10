import fileinput
from collections import defaultdict
from io import StringIO, TextIOBase

import networkx as nx

from aoc.tools.input import ints, transform_lines

part1_test_input = """7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3"""

part1_test_output = 6


def part1(inp: TextIOBase):
    lights = transform_lines(inp, lambda x: (int(x.split("-")[0]), ints(x.split("-")[1])))
    g = nx.Graph()
    for l in lights:
        n1, n2s = l
        g.add_edges_from((n1, n2) for n2 in n2s)

    return nx.center(g)[0]


part2_test_input = part1_test_input

part2_test_output = "12,22"


def transpose(g: nx.Graph, dx: int, dy: int):
    for ni in g.nodes:
        n = g.nodes[ni]
        n["pos"] = (n["pos"][0] + dx, n["pos"][1] + dy)


def rotate_cw(g):
    for ni in g.nodes:
        n = g.nodes[ni]
        n["pos"] = (-n["pos"][1], n["pos"][0])


def flip_x(g):
    for ni in g.nodes:
        n = g.nodes[ni]
        n["pos"] = (-n["pos"][0], n["pos"][1])


def part2(inp: TextIOBase):
    lights = transform_lines(inp, lambda x: (int(x.split("-")[0]), ints(x.split("-")[1])))
    lights_test = transform_lines(part2_test_input, lambda x: (int(x.split("-")[0]), ints(x.split("-")[1])))
    if lights_test == lights:
        node_id = 7
        c1, c2, _c3 = (11, 20), (10, 22), (12, 20)
    else:
        node_id = 2026
        c1, c2, _c3 = (47, 30), (29, 59), (56, 35)

    g = nx.Graph()
    for l in lights:
        n1, n2s = l
        g.add_edges_from((n1, n2) for n2 in n2s)

    deg = defaultdict(list)
    for k, v in nx.degree(g):
        deg[v].append(k)
    corners = deg[2]
    assert len(corners) == 4

    g.nodes[corners[0]]["pos"] = (0, 0)
    for node, succ in nx.bfs_successors(g, corners[0]):
        for i, s in enumerate(succ):
            neigh = nx.neighbors(g, s)
            poses = [g.nodes[n]["pos"] for n in neigh if "pos" in g.nodes[n]]
            if len(poses) == 1:
                if poses[0] == (0, 0):
                    if i == 0:
                        g.nodes[s]["pos"] = (poses[0][0] + 1, poses[0][1])
                    else:
                        g.nodes[s]["pos"] = (poses[0][0], poses[0][1] + 1)
                elif poses[0][0] == 0:
                    g.nodes[s]["pos"] = (poses[0][0], poses[0][1] + 1)
                elif poses[0][1] == 0:
                    g.nodes[s]["pos"] = (poses[0][0] + 1, poses[0][1])
                else:
                    assert False
            else:
                assert len(poses) == 2
                g.nodes[s]["pos"] = (max(poses[0][0], poses[1][0]), max(poses[0][1], poses[1][1]))

    for r in range(4):
        rotate_cw(g)
        for f in range(2):
            flip_x(g)
            dx = c1[0] - g.nodes[1]["pos"][0]
            dy = c1[1] - g.nodes[1]["pos"][1]
            transpose(g, dx, dy)
            p2 = g.nodes[2]["pos"]

            if c2 == p2:
                n = g.nodes[node_id]["pos"]
                return f"{n[0]},{n[1]}"

    return None


if __name__ == "__main__":
    with fileinput.input(encoding="utf-8") as f:
        inp = "".join(f)
    print(part1(StringIO(inp)))
    print(part2(StringIO(inp)))
