"""**Generated with Claude as I could not be bothered :D**

Rebuild the square grid from the node list and draw it as text.

Usage: python3 draw_grid.py [input_file] [output_file] [bottom_left_corner_id] [bottom_edge_node_id]
"""
import sys
from collections import defaultdict, deque


def parse(path):
    graph = defaultdict(set)
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            node, _, links = line.partition('-')
            node = int(node)
            graph[node]  # make sure isolated ids still exist
            for other in filter(None, links.split(',')):
                graph[node].add(int(other))
                graph[int(other)].add(node)  # links may be listed one way only
    return graph


def bfs(graph, start):
    dist = {start: 0}
    queue = deque([start])
    while queue:
        cur = queue.popleft()
        for nxt in graph[cur]:
            if nxt not in dist:
                dist[nxt] = dist[cur] + 1
                queue.append(nxt)
    return dist


def layout(graph):
    corners = sorted(n for n, links in graph.items() if len(links) == 2)
    if len(corners) != 4:
        raise ValueError(f"expected 4 corners, found {len(corners)}: {corners}")
    a = corners[0]
    da = bfs(graph, a)
    # nearest other corner lies on the same side as a: a=(0,0), b=(w-1,0)
    b = min(corners[1:], key=lambda c: da[c])
    db = bfs(graph, b)
    side = da[b]  # w - 1
    pos = {}
    for n in graph:
        x2, y2 = da[n] - db[n] + side, da[n] + db[n] - side
        if x2 % 2 or y2 % 2:
            raise ValueError(f"node {n} does not fit a square grid")
        pos[n] = (x2 // 2, y2 // 2)
    # sanity check: every link must join orthogonal neighbours
    for n, links in graph.items():
        for m in links:
            (x1, y1), (x2, y2) = pos[n], pos[m]
            if abs(x1 - x2) + abs(y1 - y2) != 1:
                raise ValueError(f"link {n}-{m} is not orthogonal in the layout")
    return pos


def put_bottom_left(graph, pos, node):
    """Mirror the layout so that the corner `node` ends up bottom-left."""
    if len(graph[node]) != 2:
        raise ValueError(f"node {node} is not a corner")
    width = max(x for x, _ in pos.values()) + 1
    height = max(y for _, y in pos.values()) + 1
    cx, cy = pos[node]
    flip_x, flip_y = cx != 0, cy != height - 1
    return {
        n: (width - 1 - x if flip_x else x, height - 1 - y if flip_y else y)
        for n, (x, y) in pos.items()
    }


def put_on_bottom_edge(pos, node):
    """Keep the bottom-left corner fixed and make sure `node` lies on the
    bottom edge, transposing along the diagonal through that corner if
    the node is currently on the left edge."""
    width = max(x for x, _ in pos.values()) + 1
    height = max(y for _, y in pos.values()) + 1
    x, y = pos[node]
    if y == height - 1:
        return pos
    if x != 0:
        raise ValueError(f"node {node} is on neither the bottom nor the left edge")
    if width != height:
        raise ValueError("transposing needs a square grid")
    return {n: (height - 1 - y, width - 1 - x) for n, (x, y) in pos.items()}


def draw(graph, pos):
    width = max(x for x, _ in pos.values()) + 1
    height = max(y for _, y in pos.values()) + 1
    cell = len(str(max(graph)))
    at = {p: n for n, p in pos.items()}
    lines = []
    for y in range(height):
        row, links_below = [], []
        for x in range(width):
            n = at.get((x, y))
            row.append(str(n).rjust(cell) if n is not None else '.'.rjust(cell))
            if x < width - 1:
                right = at.get((x + 1, y))
                row.append('--' if n is not None and right in graph[n] else '  ')
            below = at.get((x, y + 1))
            mark = '|' if n is not None and below in graph[n] else ' '
            links_below.append(mark.rjust(cell) + ('  ' if x < width - 1 else ''))
        lines.append(''.join(row).rstrip())
        if y < height - 1:
            lines.append(''.join(links_below).rstrip())
    return f"{width}x{height} grid, {len(graph)} nodes\n\n" + '\n'.join(lines) + '\n'


if __name__ == '__main__':
    src = sys.argv[1] if len(sys.argv) > 1 else 'input1.txt'
    dst = sys.argv[2] if len(sys.argv) > 2 else 'grid.txt'
    corner = int(sys.argv[3]) if len(sys.argv) > 3 else None
    bottom = int(sys.argv[4]) if len(sys.argv) > 4 else None
    graph = parse(src)
    pos = layout(graph)
    if corner is not None:
        pos = put_bottom_left(graph, pos, corner)
    if bottom is not None:
        pos = put_on_bottom_edge(pos, bottom)
    text = draw(graph, pos)
    with open(dst, 'w') as f:
        f.write(text)
    print(f"written {dst}")
