from __future__ import annotations

import pathlib
from collections import defaultdict

NODE = "#"


class Node:
    x: int
    y: int
    map_id: NodesMap

    def __init__(self, x, y, map_id) -> None:
        self.x, self.y, self.map_id = x, y, map_id

    def __str__(self) -> str:
        return f"({self.x},{self.y})"

    def __repr__(self) -> str:
        return f"Node({self.x},{self.y})"

    def x_distance(self, node: Node):
        if self.x == node.x:
            return 0
        return abs(self.x - node.x)

    def check_is_square_top_left(self, top_right_candidate: int, rotation: int = 0):
        top_right_node = self.map_id.get((top_right_candidate, self.y - rotation))
        if not top_right_node:
            return False
        distance = self.x_distance(top_right_node)
        bottom_left_node = self.map_id.get((self.x + rotation, self.y+distance))
        bottom_right_node = self.map_id.get((top_right_node.x + rotation, self.y+distance-rotation))
        return bool(bottom_left_node) and bool(bottom_right_node)

class NodesMap:
    max_x: int
    max_y: int
    nodes_y_x: dict[int, dict[int, Node]]
    nodes_rows_iterator_list: list[list[int]]

    def __init__(self, raw_map: list[str]) -> None:
        if not raw_map:
            raise ValueError("Received empty map")
        self.max_y = len(raw_map)
        self.max_x = len(raw_map[0])
        self.nodes_y_x = defaultdict(dict)
        self.nodes_x_y = defaultdict(dict)
        self.nodes_rows_iterator_list = []
        for y, row in enumerate(raw_map):
            self.nodes_rows_iterator_list.append([])
            for x, raw_node in enumerate(row):
                if raw_node == NODE:
                    self.nodes_rows_iterator_list[-1].append(x)
                    self.nodes_y_x[y][x] = self.nodes_x_y[x][y] = Node(x, y, self)

    def __str__(self) -> str:
        result = ""
        for y in range(self.max_y):
            for x in range(self.max_y):
                result += NODE if self.nodes_y_x.get(y, {}).get(x) else "."
            result += "\n"
        return result

    def __repr__(self) -> str:
        return f"Map({self.max_x}x{self.max_y})"

    def __getitem__(self, key: tuple[int, int]) -> Node:
        x, y = key
        return self.nodes_y_x[y][x]

    def get(self, key: tuple[int, int], default = None):
        try:
            return self[key]
        except KeyError:
            return default
        

    def count_squares(self):  # Part 1 AoC
        # Iterate over the nodes in order by lines left to right
        # Check squares counting the first node as the top left vertex -> avoids counting the same square multiple times
        # In the loops we skip the last elements as they cannot be the top left of any square
        for y, row_list in enumerate(self.nodes_rows_iterator_list[:-1]):
            for i, x in enumerate(row_list[:-1]):
                curr_top_left = self.nodes_y_x[y][x]

                for candidate in row_list[i+1:]:
                    if curr_top_left.check_is_square_top_left(candidate):
                        yield 1

    def count_squares_with_skew(self):  # Part 2 AoC
        # Not happy with this solution, feels pretty slow
        total = len(self.nodes_rows_iterator_list[:-1])
        for y, row_list in enumerate(self.nodes_rows_iterator_list[:-1]):
            print(f"{y}/{total}", end="\r")
            for i, x in enumerate(row_list):
                curr_top_left = self.nodes_y_x[y][x]

                # Check not skewed
                for candidate in row_list[i+1:]:
                    if curr_top_left.check_is_square_top_left(candidate):
                        yield 1

                # Check skewed
                for candidate in range(x+1, self.max_x):
                    curr_distance = candidate - x
                    if y + curr_distance > self.max_y:
                        break  # For sure bottom left is outside the map
                    possible_candidates = sorted(self.nodes_x_y.get(candidate, {}))
                    for candidate_y in possible_candidates:
                        if candidate_y >= y:
                            break  # Only nodes above current one
                        rotation = y - candidate_y
                        if candidate + rotation > self.max_x:
                            continue  # For sure bottom right is outside the map
                        if curr_top_left.check_is_square_top_left(candidate, rotation):
                            yield 1

# https://adventofcode.com/2026/day/3
# input = pathlib.Path("example1.txt").read_text().strip().splitlines()
input = pathlib.Path("input1.txt").read_text().strip().splitlines()

parsed_map = NodesMap(input)
print(parsed_map)

result = sum(parsed_map.count_squares_with_skew())
print(f"Result: {result}")
