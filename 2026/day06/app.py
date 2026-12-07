# TODO: Improve. Solution is mostly tailored to the input, could be generalized

from __future__ import annotations

import pathlib


# https://adventofcode.com/2026/day/6
def get_input():
    # return pathlib.Path("example1.txt").read_text().strip().splitlines()
    return pathlib.Path("input1.txt").read_text().strip().splitlines()


COORDINATES = {1: (47, 30), 2: (29, 59), 3: (56, 35)}

COORDINATES_EXAMPLE = {1: (11, 20), 2: (10, 22), 3: (12, 20)}

DEST = 2026
DEST_EXAMPLE = 7


def part1():
    raw_grid = get_input()
    grid = Grid(raw_grid)
    result = grid.find_center()
    print(result)


def part2():
    raw_grid = get_input()
    grid = Grid(raw_grid)
    objective_coord = grid.find_coordinates(2026)
    print(objective_coord)


class Node:
    _id: int
    connections: set[Node]
    distance_edge: int
    coordinates: tuple[int, int] | None

    def __repr__(self):
        return f"Node({self})"

    def __str__(self):
        if not self.coordinates:
            return f"{self._id}(-,-) - {sorted(n._id for n in self.connections)}"
        return f"{self._id}({self.x},{self.y}) - {sorted(n._id for n in self.connections)}"

    def __hash__(self):
        return self._id

    def __eq__(self, value: object) -> bool:
        if not isinstance(value, Node):
            raise TypeError("Can compare Node with other Nodes")
        return self._id == value._id

    def __init__(self, _id: int, connections: set[Node] | None = None):
        self._id = _id
        self.connections = connections or set()
        self.distance_edge = -1
        self.coordinates = None

    @property
    def x(self):
        if not self.coordinates:
            raise ValueError("Node without Coordinates")
        return self.coordinates[0]

    @property
    def y(self):
        if not self.coordinates:
            raise ValueError("Node without Coordinates")
        return self.coordinates[1]

    def add_connection(self, node: set[Node]):
        self.connections.update(node)

    @classmethod
    def parse_raw_node_string(cls, raw_node):
        split = raw_node.split("-", 1)
        return int(split[0]), {int(n) for n in split[1].split(",")}

    def next_edge(self, prev_node: Node):
        if len(self.connections) == 4:
            raise ValueError("Current Node is not an edge")
        if len(prev_node.connections) == 4:
            raise ValueError("Prev Node is not an edge")
        for c in self.connections - {prev_node}:
            if len(c.connections) < 4:
                return c
        raise ValueError("Could not find other edge")

    def next_node_perpendicular(self, prev_node: Node):
        for c in self.connections - {prev_node}:
            if not (c.connections.intersection(prev_node.connections) - {self}):
                return c
        raise ValueError("Could not find perpendicular node")

    def explore_perpendicular(self, prev_node: Node, increment_coord: tuple[int, int] | None = None):
        if len(self.connections) != 4:
            return
        next_node = self.next_node_perpendicular(prev_node)
        if increment_coord and prev_node.coordinates:
            coord = (self.x + increment_coord[0], self.y + increment_coord[1])
            if next_node.coordinates and next_node.coordinates != coord:
                raise ValueError("Unexpected coordinates")
            next_node.coordinates = coord
        yield next_node
        yield from next_node.explore_perpendicular(self, increment_coord)


class Grid:
    nodes_dict: dict[int, Node]

    def __init__(self, raw_input: list[str]):
        self.nodes_dict = {}
        for raw_node in raw_input:
            curr_id, curr_conn_list = Node.parse_raw_node_string(raw_node)
            curr_node = self.get_node_id(curr_id)
            connection_nodes = set(self.get_nodes(curr_conn_list))
            curr_node.add_connection(connection_nodes)
            for n in connection_nodes:
                n.add_connection({curr_node})
        self.nodes = set(self.nodes_dict.values())
        self.edges = {n for n in self.nodes if len(n.connections) == 3}
        self.corners = {n for n in self.nodes if len(n.connections) == 2}

        # Assign Coord
        for i, coord in COORDINATES.items():
            self.nodes_dict[i].coordinates = coord

    def find_coordinates(self, objective: int):
        objective_node = self[objective]
        origin, x_dir, _ = self.find_origin()
        assert origin.coordinates

        x_dir.coordinates = (origin.x+1, origin.y)
        return self.find_objective_node_x_dir(origin, x_dir, objective_node)

    def find_objective_node_x_dir(self, prev_edge: Node, curr_edge: Node, objective: Node):
        node = next(iter(n for n in curr_edge.connections if len(n.connections) == 4))
        node.coordinates = (curr_edge.x, curr_edge.y+1)
        if node == objective:
            return node.coordinates

        for next_node in node.explore_perpendicular(curr_edge, (0, 1)):
            if next_node == objective:
                return next_node.coordinates

        next_edge = curr_edge.next_edge(prev_edge)
        next_edge.coordinates = (curr_edge.x+1, curr_edge.y)
        return self.find_objective_node_x_dir(curr_edge, next_edge, objective)


        # COORDINATES = {1: (47, 30), 2: (29, 59), 3: (56, 35)}
        # min X -> 2
        # min Y -> 1
        # Origin -> Corner from which in one direction I find first 2 (X axis) and the other 1 (Y axis)

    def find_origin(self):
        x_min, y_min = self.min_coordinates()
        for corner in self.corners:
            dir1, dir2 = corner.connections

            path_1 = [(dir1, 0)]
            dir1_res = self.find_known_coord(corner, dir1, path_1)
            path_2 = [(dir2, 0)]
            dir2_res = self.find_known_coord(corner, dir2, path_2)
            if dir1_res == x_min and dir2_res == y_min:  # dir_1=X dir_2=Y
                x_increment = len(path_1)
                y_increment = len(path_2)
                corner.coordinates = (x_min.x-x_increment, y_min.y-y_increment)
                return corner, dir1, dir2
            elif dir2_res == 2 and dir1_res == 1:  # dir_2=X dir_1=Y
                corner.coordinates = (x_min.x-len(path_2), y_min.y-len(path_1))
                return corner, dir2, dir1
        raise ValueError("Could not find origin")

    def find_known_coord(self, prev_edge: Node, curr_edge: Node, path: list[tuple[Node, int]]):
        node = next(iter(n for n in curr_edge.connections if len(n.connections) == 4))
        if node.coordinates:
            return node
        for next_node in node.explore_perpendicular(curr_edge):
            path[-1] = (path[-1][0], path[-1][1]+1)
            if next_node.coordinates:
                return next_node

        next_edge = curr_edge.next_edge(prev_edge)
        path.append((next_edge, 0))
        return self.find_known_coord(curr_edge, next_edge, path)

    def find_center(self):
        candidate_corner = next(iter(self.corners))
        candidate_edge = next(iter(candidate_corner.connections))
        positions = {1: candidate_edge}
        side_len = self.count_edges_until_corner(candidate_edge, candidate_corner, 1, positions)
        center_side = side_len // 2  # We're looking for the center node so it's for sure divisible
        center_node = positions[center_side]
        not_edge_node = next(iter(n for n in center_node.connections if len(n.connections) == 4))

        # Same thing but going through the middle of the grid
        positions = {1: not_edge_node}
        count_len = self.count_nodes_until_edge(not_edge_node, center_node, 1, positions)
        center_grid = count_len // 2
        center_node = positions[center_grid]
        return center_node._id

    def count_nodes_until_edge(self, curr_node: Node, prev_node: Node, count: int, positions: dict[int, Node]):
        next_node = curr_node.next_node_perpendicular(prev_node)
        positions[count + 1] = next_node
        if len(next_node.connections) < 4:
            return count + 1
        return self.count_nodes_until_edge(next_node, curr_node, count + 1, positions)

    def count_edges_until_corner(self, curr_edge: Node, prev_node: Node, count: int, positions: dict[int, Node]):
        next_edge = curr_edge.next_edge(prev_node)
        positions[count + 1] = next_edge
        if len(next_edge.connections) == 2:  # Corner
            return count + 1
        return self.count_edges_until_corner(next_edge, curr_edge, count + 1, positions)

    def distance_from_edge(self, node: Node):
        if node.distance_edge >= 0:
            return node.distance_edge
        for conn in node.connections:
            if conn.distance_edge >= 0:
                node.distance_edge = conn.distance_edge + 1
                return conn.distance_edge

    def __getitem__(self, key: int):
        return self.nodes_dict[key]

    def get(self, key, default=None):
        try:
            return self[key]
        except KeyError:
            return default

    def get_nodes(self, ids: set[int]):
        for curr_id in ids:
            yield self.get_node_id(curr_id)

    def get_node_id(self, id: int):
        if id not in self.nodes_dict:
            self.nodes_dict[id] = Node(id)
        return self.nodes_dict[id]

    def min_coordinates(self):
        x_min = min(c[0] for c in COORDINATES.values())
        y_min = min(c[1] for c in COORDINATES.values())
        for x_candidate, (x, _) in COORDINATES.items():
            if x == x_min:
                yield self[x_candidate]

        for y_candidate, (_, y) in COORDINATES.items():
            if y == y_min:
                yield self[y_candidate]


part2()
