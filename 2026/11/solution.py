"""
Advent of Code 2026
Day 11: Sprawling Warehouse
https://adventofcode.com/2026/day/11
"""
from pathlib import Path


def read_input_file(filepath: str = "input.txt") -> list[list[str]]:
    """Returns each line of input text as a list of tokens."""
    lines = Path(filepath).read_text(encoding="utf-8").strip().splitlines()
    return [line.split() for line in lines if line.strip()]


def part_one(instructions: list[list[str]], acc: int = 2026) -> None:
    """What location ID does the logistics software report for item number 2026?
    
    Simulate instructions forward from `acc` and print the final accumulator value."""
    for tokens in instructions:
        # Conditional instructions have 9 tokens
        if len(tokens) == 9:
            # ["acc", "=", "acc", "+", "48", "if", "acc", "<", "460"]
            comparison = tokens[7]
            y = int(tokens[8])
            # Skip the assignment if the guard condition evaluates to False
            if comparison == "<" and acc >= y:
                continue
            if comparison == ">" and acc <= y:
                continue
        # Apply either `acc = acc + X` or `acc = X - acc`
        if tokens[2] == "acc":
            # ["acc", "=", "acc", "+", "513"]
            acc += int(tokens[4])
        else:
            # ["acc", "=", "1538", "-", "acc"]
            acc = int(tokens[2]) - acc

    print("Part 1:", acc)


def merge_intervals(intervals: list[tuple[int, int]]) -> list[tuple[int, int]]:
    """Drop empty intervals [lo, hi] and merge overlapping or adjacent ranges."""
    merged = []

    for lo, hi in sorted(intervals):
        # Empty interval: no integers satisfy lo <= val <= hi
        if lo > hi:
            continue
        # Merge if `lo` overlaps or is immediately adjacent (`prev_hi + 1`) to the last range
        if merged and lo <= merged[-1][1] + 1:
            merged[-1] = (merged[-1][0], max(hi, merged[-1][1]))
        else:
            merged.append((lo, hi))

    return merged


def part_two(instructions: list[list[str]], intervals: list[tuple[int, int]] = [(2026, 2026)]):
    """How many location IDs produce item number 2026?
    
    Process instructions in reverse so each step maps output ranges back to input ranges."""
    for tokens in reversed(instructions):
        predecessors = []
        # `tokens[2] == "acc"` -> `acc + X` otherwise `X - acc`
        addition = tokens[2] == "acc"
        x = int(tokens[4] if addition else tokens[2])

        for lo, hi in intervals:
            # Invert the operation over the output interval [lo, hi]
            if addition:
                a, b = lo - x, hi - x
            else:
                a, b = x - hi, x - lo

            if len(tokens) == 5:
                # Unconditional instruction, e.g. acc = -43291079763128 - acc
                # All inverted values are valid predecessors
                predecessors.append((a, b))
                continue

            y = int(tokens[8])

            if tokens[7] == "<":
                # ["acc", "=", "acc", "+", "48", "if", "acc", "<", "460"]
                # Branch 1: predecessor `val < y` ran the op -> clamp inverted range to [a, y - 1]
                predecessors.append((a, min(b, y - 1)))
                # Branch 2: predecessor `val >= y` skipped the op -> keep [lo, hi] clamped to [y, hi]
                predecessors.append((max(lo, y), hi))
            else:
                # Branch 1: predecessor `val > y` ran the op -> clamp inverted range to [y + 1, b]
                predecessors.append((max(a, y + 1), b))
                # Branch 2: predecessor `val <= y` skipped the op -> keep [lo, hi] clamped to [lo, y]
                predecessors.append((lo, min(hi, y)))

        # Consolidate fragmented intervals
        intervals = merge_intervals(predecessors)

    # Sum integer counts across all intervals [lo, hi]
    print("Part 2:", sum(hi - lo + 1 for lo, hi in intervals))


if __name__ == "__main__":
    lines = read_input_file()
    part_one(lines)
    part_two(lines)
