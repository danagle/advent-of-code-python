"""
Advent of Code 2026
Day 4: Perilous Pier
https://adventofcode.com/2026/day/4
"""

from pathlib import Path


def is_valid_period(barcode: str, period: int) -> bool:
    """Return True if repeating a pattern of length `period` can match `barcode`."""
    n = len(barcode)
    for offset in range(period):
        expected = None
        for idx in range(offset, n, period):
            ch = barcode[idx]
            if ch == "?":
                continue
            if expected is None:
                expected = ch
            elif ch != expected:
                return False
    return True


def min_instructions(barcode: str) -> int:
    """Return the shortest instruction sequence length needed to print `barcode`."""
    n = len(barcode)
    for period in range(1, n + 1):
        if is_valid_period(barcode, period):
            return period
    return n


def build_pattern(barcode: str, period: int, fallback: str = "r") -> str:
    """Reconstruct a valid instruction sequence of length `period`."""
    chars = []
    for offset in range(period):
        chosen = fallback
        for idx in range(offset, len(barcode), period):
            if barcode[idx] != "?":
                chosen = barcode[idx]
                break
        chars.append(chosen)
    return "".join(chars)


def total_instructions(barcodes: list[str]) -> int:
    """Sum the minimum instruction count across all barcodes."""
    return sum(min_instructions(barcode) for barcode in barcodes)


def read_input_file(filepath: str = "input.txt") -> list[str]:
    """Reads in the input file."""
    return Path(filepath).read_text(encoding="utf-8").strip().splitlines()


if __name__ == "__main__":
    barcodes = read_input_file()
    print("Part 1:", total_instructions(barcodes))
    print("Part 2:", min_instructions("".join(barcodes)))
