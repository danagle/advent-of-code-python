"""
Advent of Code 2026
Day 6: Obscured Airfield
https://adventofcode.com/2026/day/6
"""

from collections import defaultdict, deque
from math import isqrt
from pathlib import Path


def read_input_file(filepath: str = "input.txt") -> dict[int, set[int]]:
    """Read an undirected light adjacency graph from the input file."""
    lines = Path(filepath).read_text(encoding="utf-8").strip().splitlines()
    graph: dict[int, set[int]] = defaultdict(set)

    for line in lines:
        cleaned = line.replace("-", " ").replace(",", " ").strip()
        left, *right = map(int, cleaned.split())
        for neighbour in right:
            graph[left].add(neighbour)
            graph[neighbour].add(left)

    return graph


def bfs_distances(graph: dict[int, set[int]], start: int) -> dict[int, int]:
    """Compute shortest-path distances from `start` across the graph."""
    distances = {start: 0}
    queue = deque([start])

    while queue:
        node = queue.popleft()
        next_dist = distances[node] + 1
        for neighbour in graph[node]:
            if neighbour not in distances:
                distances[neighbour] = next_dist
                queue.append(neighbour)

    return distances


def part_one(graph: dict[int, set[int]]) -> None:
    """What is the ID of the light which is exactly in the middle of the grid?"""
    # Start from the corners of the grid and peel inward layer by layer toward the centre

    # In an orthogonal grid, corner nodes have exactly 2 orthogonal neighbours
    frontier = {node for node in graph if len(graph[node]) == 2}

    seen = frontier.copy()
    # Tracks the last non-empty frontier (the grid centre for an odd-sized square grid)
    middle = frontier

    while frontier:
        middle = frontier

        # Advance one grid step inward, excluding already-visited layers
        frontier = {neighbour for node in frontier for neighbour in graph[node]} - seen

        seen.update(frontier)

    print("Part 1:", middle.pop())


def part_two(graph: dict[int, set[int]]) -> None:
    """Find the aligned grid coordinates of light ID 2026."""
    # Total nodes in a square grid is size * size
    size = isqrt(len(graph))
    # Index range along an edge is 0..side
    side = size - 1
    # Corner nodes have only 2 orthogonal neighbours
    corners = [node for node, neighbours in graph.items() if len(neighbours) == 2]

    # Anchor an arbitrary corner `origin_corner` at local coordinate (0, 0)
    origin_corner = corners[0]
    # Shortest-path grid distances from `origin_corner` to every node
    da = bfs_distances(graph, origin_corner)

    # Choose an adjacent corner `other_corner` at distance `side` along one axis (e.g., (side, 0))
    other_corner = next((c for c in corners[1:] if da.get(c) == side), None)
    # Shortest-path grid distances from `other_corner` to every node
    db = bfs_distances(graph, other_corner)

    # Local coordinates relative to origin_corner = (0, 0) and other_corner = (side, 0)
    coords: dict[int, tuple[int, int]] = {}
    for node in graph:
        # Derive local x from Manhattan distance difference, then y from total distance da
        x = (da[node] - db[node] + side) // 2
        y = da[node] - x
        coords[node] = (x, y)

    # Known target grid coordinates for reference light IDs
    anchors: dict[int, tuple[int, int]] = {
        1: (47, 30),
        2: (29, 59),
        3: (56, 35),
    }

    # All 8 dihedral symmetries (4 rotations + 4 reflections) of a 2D grid
    transforms = (
        lambda x, y: (x, y),
        lambda x, y: (-y, x),
        lambda x, y: (-x, -y),
        lambda x, y: (y, -x),
        lambda x, y: (-x, y),
        lambda x, y: (-y, -x),
        lambda x, y: (x, -y),
        lambda x, y: (y, x),
    )

    # Unpack target position of anchor 1 to solve translation offset for each orientation
    ax1, ay1 = anchors[1]
    for orient in transforms:
        # Rotate/reflect anchor 1's local coordinate and compute (tx, ty) shift
        rx1, ry1 = orient(*coords[1])
        tx, ty = ax1 - rx1, ay1 - ry1

        # Check whether this rotation/reflection + translation matches every anchor node
        if all(
            (orient(*coords[node])[0] + tx, orient(*coords[node])[1] + ty) == target
            for node, target in anchors.items()
        ):
            # Transform light 2026 into target coordinates and print the result
            target_x, target_y = orient(*coords[2026])
            print(f"Part 2: {target_x + tx},{target_y + ty}")
            return

    raise ValueError("No matching orientation found")


if __name__ == "__main__":
    lights = read_input_file()
    part_one(lights)
    part_two(lights)
