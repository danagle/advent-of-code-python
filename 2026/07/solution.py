"""
Advent of Code 2026
Day 7: Lava Flows
https://adventofcode.com/2026/day/7
"""

from collections import defaultdict
from pathlib import Path

EPS = 1e-9


def parse_vec(s):
    return complex(*map(int, s.split(",")))


def read_input_file(filepath: str = "input.txt") -> list[tuple[str, str, object]]:
    """Read and parse rules from the input file."""
    lines = Path(filepath).read_text(encoding="utf-8").strip().splitlines()
    rules: list[tuple[str, str, object]] = []
    for line in lines:
        match line.strip().split():
            case a, _, "at", b:
                # 'RSGN is at 18679,16989'
                rules.append((a, "at", parse_vec(b)))
            case a, _, b, "from", c:
                # 'FWPKVV is -200,-196 from GJFCR'
                rules.append((a, "from", (parse_vec(b), c)))
            case a, _, "between", b, _, c:
                # 'VVBFFM is between FR and QFNRM'
                rules.append((a, "between", (b, c)))
    return rules


def fmt_complex(z: complex) -> str:
    return f"{z.real:g},{z.imag:g}"


def _elim_complex(
    target: defaultdict[str, complex],
    pivot_row: dict[str, complex],
    pivot_var: str,
) -> None:
    factor = target.get(pivot_var, 0j)
    if abs(factor) > EPS:
        for var, p_coeff in pivot_row.items():
            if var == "":
                target[""] -= factor * p_coeff
            else:
                updated = target.get(var, 0j) - factor * p_coeff
                if abs(updated) <= EPS:
                    target.pop(var, None)
                else:
                    target[var] = updated


def solve_gauss_jordan(rules: list[tuple[str, str, object]]) -> dict[str, complex]:
    """Gauss-Jordan solver over 2D coordinates stored as complex numbers."""
    pivots: dict[str, dict[str, complex]] = {}

    for name, kind, args in rules:
        row: defaultdict[str, complex] = defaultdict(complex)
        if kind == "at":
            assert isinstance(args, complex)
            row[name] = 1 + 0j
            row[""] = args
        elif kind == "from":
            delta, parent = args
            row[name] += 1 + 0j
            row[parent] -= 1 + 0j
            row[""] = delta
        elif kind == "between":
            left, right = args
            row[name] += 2 + 0j
            row[left] -= 1 + 0j
            row[right] -= 1 + 0j
            row[""] = 0j

        # Forward-eliminate known pivot variables
        for p_var in list(pivots.keys()):
            _elim_complex(row, pivots[p_var], p_var)

        # Select first non-constant variable with magnitude above EPS
        pivot_var = next((k for k in row if k != "" and abs(row[k]) > EPS), None)
        if pivot_var is None:
            continue

        pivot_val = row[pivot_var]
        normalized: dict[str, complex] = {}
        for k, val in row.items():
            scaled = val / pivot_val
            if k == "" or abs(scaled) > EPS:
                normalized[k] = scaled
        normalized[pivot_var] = 1 + 0j

        # Back-substitute new pivot out of all existing pivot rows
        for existing in pivots.values():
            _elim_complex(existing, normalized, pivot_var)

        pivots[pivot_var] = normalized

    return {var: p_row.get("", 0j) for var, p_row in pivots.items()}


if __name__ == "__main__":
    rules = read_input_file()
    solved = solve_gauss_jordan(rules)
    print("Part 1:", fmt_complex(solved["SHOVEL"]))
    print("Part 2:", fmt_complex(solved["X"]))
