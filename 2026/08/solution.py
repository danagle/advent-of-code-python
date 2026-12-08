"""
Advent of Code 2026
Day 8: Word Pass
https://adventofcode.com/2026/day/8
"""

from math import isqrt
from pathlib import Path


def read_input_file(filepath: str = "input.txt") -> tuple[str, int, int]:
    """Read and parse the input file."""
    lines = Path(filepath).read_text(encoding="utf-8").strip().splitlines()
    parts = [line.strip().split()[-1] for line in lines]
    assert len(parts) == 3
    return parts[0], int(parts[1]), int(parts[2])


def generate_password(seed: str, start: int, length: int) -> str:
    # Retrieves characters by mapping positions in the expanded string
    # back through the generation steps to their original position in
    # the seed, avoiding construction of the full string.

    m = len(seed)

    def char_at(pos):
        while pos > m:
            # Find smallest k such that:
            # m + k(k+1)/2 >= pos
            d = pos - m
            k = (isqrt(1 + 8 * d) - 1) // 2
            if m + k * (k + 1) // 2 < pos:
                k += 1

            prev_len = m + (k - 1) * k // 2

            if pos <= prev_len:
                continue

            t = pos - prev_len  # position inside appended block
            pos = 2 * k - t  # corresponding source position

        return seed[pos - 1]

    return "".join(char_at(start + i) for i in range(length))


if __name__ == "__main__":
    seed, start, length = read_input_file()
    p1 = generate_password(seed, start, length)
    print("Part 1:", p1)
    start += 100_000_000_000_000
    p2 = generate_password(seed, start, length)
    print("Part 2:", p2)
