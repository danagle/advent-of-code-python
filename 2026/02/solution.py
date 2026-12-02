"""
Advent of Code 2026
Day 2: Fulminating Farmland
https://adventofcode.com/2026/day/2
"""

from pathlib import Path

COLORS = ("r", "o", "y", "g", "b", "v")
COLOR_INDEX = {color: idx for idx, color in enumerate(COLORS)}
SORTED_ORDER = ("r", "v", "b", "g", "y", "o")


def read_input_file(filepath: str = "input.txt") -> str:
    """Reads in the input file."""
    return Path(filepath).read_text(encoding="utf-8").strip()


def step_cost(from_color: str, to_color: str) -> int:
    a = COLOR_INDEX[from_color]
    b = COLOR_INDEX[to_color]
    return ((b - a - 1) % 6) + 1


def total_moves(sequence: str, start: str = "r") -> int:
    total = 0
    current = start
    for color in sequence:
        total += step_cost(current, color)
        current = color
    return total


if __name__ == "__main__":
    sequence = read_input_file()

    print("Part 1:", total_moves(sequence))

    sorted_sequence = "".join(color * sequence.count(color) for color in SORTED_ORDER)
    print("Part 2:", total_moves(sorted_sequence))
