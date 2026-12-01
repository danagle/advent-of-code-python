"""
Advent of Code 2026
Day 1: Dusty Shed
https://adventofcode.com/2026/day/1
"""

from collections import Counter
from math import prod
from pathlib import Path


def read_input_file(filepath="input.txt"):
    """Count container ID numbers in the input file."""
    return Counter(
        map(int, Path(filepath).read_text(encoding="utf-8").strip().splitlines())
    )


if __name__ == "__main__":
    counts = read_input_file()
    p1 = prod(a for a, _ in counts.most_common()[:3])
    p2 = prod(a for a, _ in counts.most_common()[-3:])
    print("Part 1:", p1)
    print("Part 2:", p2)
