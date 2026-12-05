"""
Advent of Code 2026
Day 5: Rhythmic Factory
https://adventofcode.com/2026/day/5
"""

from pathlib import Path
from typing import Callable

Operation = Callable[[int], int]


def parse_operation(token: str) -> Operation:
    """Convert a bracket-trimmed operation token into a state transition function."""
    op = token.strip("[]")

    if op.startswith("*"):
        factor = int(op[1:])
        return lambda x, k=factor: x * k

    if op.startswith("/"):
        divisor = int(op[1:])
        return lambda x, d=divisor: x // d

    if "->" in op:
        old, new = op.split("->", maxsplit=1)
        return lambda x, src=old, dst=new: int(str(x).replace(src, dst))

    if op == "oct":
        return lambda x: int(oct(x)[2:])

    if op == "bksp":
        return lambda x: x // 10

    digit = int(op)
    return lambda x, d=digit: 10 * x + d


def read_input_file(filepath: str = "input.txt") -> list[Operation]:
    """Read operation tokens from the input file."""
    tokens = Path(filepath).read_text(encoding="utf-8").split()
    return [parse_operation(token) for token in tokens]


def expand_bounded(operations: list[Operation], max_value: int = 9999) -> set[int]:
    """Breadth-first closure starting at 0, keeping only states up to max_value."""
    frontier: set[int] = {0}
    visited: set[int] = set()

    while frontier:
        next_frontier: set[int] = set()
        for value in frontier:
            for op in operations:
                nxt = op(value)
                if nxt <= max_value and nxt not in visited:
                    visited.add(nxt)
                    next_frontier.add(nxt)
        frontier = next_frontier

    return visited


def part_one(operations: list[Operation]) -> None:
    """What is the sum of every number reachable in at most three button presses?"""
    # 3 fixed expansion steps from {0}
    reachable_3_steps: set[int] = {0}
    for _ in range(3):
        reachable_3_steps |= {op(val) for op in operations for val in reachable_3_steps}
    print("Part 1:", sum(reachable_3_steps))


def part_two(operations: list[Operation]) -> None:
    """What is the sum of every number reachable in any number of button presses?"""
    # Unbounded expansion from 0 filtered to values <= 9999
    bounded_reachable = expand_bounded(operations, max_value=9999)
    print("Part 2:", sum(bounded_reachable))


if __name__ == "__main__":
    operations = read_input_file()
    part_one(operations)
    part_two(operations)
