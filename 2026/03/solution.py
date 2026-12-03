"""
Advent of Code 2026
Day 3: Foggy Forest
https://adventofcode.com/2026/day/3
"""
from pathlib import Path


def read_input_file(filepath: str = "input.txt") -> liist[str]:
    """Reads in the input file."""
    return Path(filepath).read_text(encoding="utf-8").strip().splitlines()


def count_tree_squares(grid: list[str]) -> int:
    h = len(grid)
    w = len(grid[0])

    trees: set[tuple[int, int]] = set()
    row_cols: list[list[int]] = [[] for _ in range(h)]

    for r, line in enumerate(grid):
        for c, ch in enumerate(line):
            if ch == "#":
                trees.add((r, c))
                row_cols[r].append(c)

    count = 0
    for r in range(h):
        cols = row_cols[r]
        n = len(cols)
        for i in range(n):
            c1 = cols[i]
            for j in range(i + 1, n):
                c2 = cols[j]
                d = c2 - c1
                r2 = r + d
                if r2 < h and (r2, c1) in trees and (r2, c2) in trees:
                    count += 1

    return count


def count_all_squares(grid: list[str]) -> int:
    trees = [
        (r, c)
        for r, line in enumerate(grid)
        for c, ch in enumerate(line)
        if ch == "#"
    ]
    tree_set = set(trees)

    directed_matches = 0
    for r1, c1 in trees:
        for r2, c2 in trees:
            if r1 == r2 and c1 == c2:
                continue
            dr = r2 - r1
            dc = c2 - c1
            if (r1 - dc, c1 + dr) in tree_set and (r2 - dc, c2 + dr) in tree_set:
                directed_matches += 1

    return directed_matches // 4


def count_squares(rows: list[str], aligned_only: bool = False) -> int:
    trees = [
        (r, c)
        for r, line in enumerate(rows)
        for c, ch in enumerate(line)
        if ch == "#"
    ]
    tree_set = set(trees)

    directed_matches = 0
    for r1, c1 in trees:
        for r2, c2 in trees:
            if r1 == r2 and c1 == c2:
                continue
            dr = r2 - r1
            dc = c2 - c1
            if aligned_only and dr != 0 and dc != 0:
                continue
            if (r1 - dc, c1 + dr) in tree_set and (r2 - dc, c2 + dr) in tree_set:
                directed_matches += 1

    return directed_matches // 4


if __name__ == "__main__":
    trees_map = read_input_file()
    print("Part 1:", count_squares(trees_map, aligned_only=True))
    print("Part 2:", count_squares(trees_map, aligned_only=False))
