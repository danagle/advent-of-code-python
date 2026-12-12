"""
Advent of Code 2026
Day 12: Unfathomable Workshop
https://adventofcode.com/2026/day/12
"""

from collections import deque
from pathlib import Path

# Moving one cell is adding the direction to the cell's position, where a
# position is `column + row * ROW_STRIDE`. A direction doubles as a "side" of a
# cell: (cell, LEFT) means "standing at the left edge of that cell".
LEFT, RIGHT, UP, DOWN = -1, 1, -1000, 1000
SIDES = (LEFT, RIGHT, UP, DOWN)
ROW_STRIDE = 1000

NESTED_LEVELS = 9  # layout levels stacked on top of the single maze level
GOAL_ROOM, GOAL_FROM, GOAL_TO = "T", LEFT, RIGHT

Cell = int
State = tuple[Cell, int]  # (cell, side of the cell we are standing on)
Grid = dict[Cell, str]  # open cells only; walls are simply absent
# crossings[room][entry side][exit side] = cost to cross that room
Crossings = dict[str, dict[int, dict[int, int]]]


def parse_grid(rows: list[str]) -> Grid:
    """Map position -> character for every non-wall cell."""
    return {
        col + row * ROW_STRIDE: char
        for row, line in enumerate(rows)
        for col, char in enumerate(line)
        if char != "#"
    }


def read_input_file(filepath: str = "input.txt") -> tuple[dict[str, Grid], dict[str, Grid], int]:
    """Reads input text and returns (layout grids, maze grids, room size N), keyed by room name."""
    text = Path(filepath).read_text(encoding="utf-8").strip()
    layouts: dict[str, Grid] = {}
    mazes: dict[str, Grid] = {}
    size = 0
    for block in text.split('Room "')[1:]:
        header, *rows = block.split()
        size = len(rows[0])
        layouts[header[0]] = parse_grid(rows[:size])
        mazes[header[0]] = parse_grid(rows[size:])
    return layouts, mazes, size


def door_states(size: int) -> dict[int, State]:
    """The state at the middle of each edge, keyed by the side it is on."""
    mid = size // 2
    last = size - 1
    return {
        LEFT: (mid * ROW_STRIDE + 0, LEFT),
        RIGHT: (mid * ROW_STRIDE + last, RIGHT),
        UP: (0 * ROW_STRIDE + mid, UP),
        DOWN: (last * ROW_STRIDE + mid, DOWN),
    }


def distances_from(grid: Grid, crossings: Crossings, start: State) -> dict[State, int]:
    """Cheapest cost from `start` to every reachable state.

    Two kinds of move:
      * cross the room occupying the current cell, from our side to another
        side, at the cost given by `crossings` (this can be 0);
      * step over the edge into the neighbouring cell, at cost 1.
    A state is re-expanded whenever a cheaper way to reach it is found.
    """
    dist: dict[State, int] = {}
    queue: deque[tuple[State, int]] = deque([(start, 0)])
    while queue:
        state, cost = queue.popleft()
        if state in dist and cost >= dist[state]:
            continue
        dist[state] = cost

        cell, side = state
        for exit_side, crossing_cost in crossings[grid[cell]][side].items():
            queue.append(((cell, exit_side), cost + crossing_cost))

        neighbour = cell + side
        if neighbour in grid:
            queue.append(((neighbour, -side), cost + 1))
    return dist


def next_level(grids: dict[str, Grid], crossings: Crossings, doors: dict[int, State]) -> Crossings:
    """Crossing costs for every room, given the costs of the rooms below it."""
    result: Crossings = {}
    for room, grid in grids.items():
        result[room] = {}
        for side, door in doors.items():
            dist = distances_from(grid, crossings, door)
            result[room][side] = {
                other: dist[other_door]
                for other, other_door in doors.items()
                if other != side and other_door in dist
            }
    return result


def part_one(layouts: dict[str, Grid], mazes: dict[str, Grid], size: int) -> int:
    doors = door_states(size)

    # Crossing an open maze cell is free, from any side to any side.
    crossings: Crossings = {
        ".": {side: {other: 0 for other in SIDES} for side in SIDES}
    }

    crossings = next_level(mazes, crossings, doors)
    for _ in range(NESTED_LEVELS):
        crossings = next_level(layouts, crossings, doors)

    return crossings[GOAL_ROOM][GOAL_FROM].get(GOAL_TO)


if __name__ == "__main__":
    layouts, mazes, size = read_input_file()
    print("Part 1:", part_one(layouts, mazes, size))
