from __future__ import annotations

import pathlib

# https://adventofcode.com/2026/day/6
def get_input():
    return pathlib.Path("example1.txt").read_text().strip().split()
    # return pathlib.Path("input1.txt").read_text().strip().split()

def part1():
    ...

def part2():
    ...


class Node:
    _id: int
    raw_node: str
    connections: set[int]

    def __repr__(self):
        return self.raw_node

    def __str__(self):
        return self.raw_node

    def __hash__(self):
        return self._id

    def __init__(self, raw_node: str):
        self.raw_node = raw_node
        split = raw_node.split("-", 1)
        self._id = int(split[0])
        self.connections = {int(n) for n in split[1].split(",")}

class Grid:
    nodes: dict[int: Node]

    def __init__(self, raw_input: list[str]):
        self.nodes = {node._id: node for node in (Node(raw_node) for raw_node in raw_input)}
        self.edges = 
