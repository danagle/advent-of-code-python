"""
Advent of Code 2026
Day 9: Peaceful Parlor
https://adventofcode.com/2026/day/9
"""

from collections import deque
from pathlib import Path

# Orthogonal movement deltas: (row_delta, col_delta, opposite_dir_index)
# Direction indices: 0 = Up, 1 = Down, 2 = Left, 3 = Right
DIRS: list[tuple[int, int, int]] = [
    (-1, 0, 1),
    (1, 0, 0),
    (0, -1, 3),
    (0, 1, 2),
]

# Required connection flags per trace shape in (Up, Down, Left, Right) order
CHAR_TO_EDGES: dict[str, tuple[bool, bool, bool, bool]] = {
    "|": (True, True, False, False),
    "-": (False, False, True, True),
    "F": (False, True, False, True),
    "7": (False, True, True, False),
    "L": (True, False, False, True),
    "J": (True, False, True, False),
}

# Reverse lookup from resolved (Up, Down, Left, Right) connections to tile shape
EDGES_TO_CHAR: dict[tuple[bool, bool, bool, bool], str] = {
    edges: ch for ch, edges in CHAR_TO_EDGES.items()
}

# Base print time (in microseconds) for each trace shape
PRINT_TIMES: dict[str, int] = {
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13,
}


def read_input_file(filepath: str = "input.txt") -> list[list[str]]:
    """Read and parse the mainboard grid from disk into a 2D character list."""
    lines = Path(filepath).read_text(encoding="utf-8").strip().splitlines()
    return [list(line.rstrip()) for line in lines if line.strip()]


def score_grid(
    grid: list[list[str]],
    cell_id: dict[tuple[int, int], int],
    cell_dir_edge: list[list[int]],
    edge_values: list[bool | None],
    allow_partial: bool,
) -> int:
    """
    Convert resolved edge states into tile characters and compute total print time.
    When allow_partial is True (Part 1), unresolved cells stay as '.'; when False
    (Part 2), every non-'#' cell must have all 4 directions resolved.
    """
    rows = len(grid)
    cols = len(grid[0])
    out_rows: list[list[str]] = []

    for r in range(rows):
        row_chars: list[str] = []
        for c in range(cols):
            if grid[r][c] == "#":
                row_chars.append("#")
                continue

            u = cell_id[(r, c)]
            # Look up edge state for each of the 4 directions (-1 means wall/out-of-bounds)
            dir_states = [
                None if cell_dir_edge[u][d] == -1 else edge_values[cell_dir_edge[u][d]]
                for d in range(4)
            ]
            # Out-of-bounds / '#' directions are implicitly False (no connection)
            resolved_tuple = tuple(
                False if cell_dir_edge[u][d] == -1 else dir_states[d] for d in range(4)
            )

            if all(v is not None for v in resolved_tuple):
                ch = EDGES_TO_CHAR[resolved_tuple]
                row_chars.append(ch)
            elif allow_partial:
                row_chars.append(".")
            else:
                raise ValueError(f"Unresolved tile at ({r}, {c})")

        out_rows.append(row_chars)

    # Sum base_time * (1 + row + 1000 * col) across all resolved traces
    total_time = 0
    for r, row in enumerate(out_rows):
        for c, ch in enumerate(row):
            if ch in PRINT_TIMES:
                pos_factor = 1 + r + 1000 * c
                total_time += PRINT_TIMES[ch] * pos_factor
    return total_time


def solve_mainboard(
    grid: list[list[str]],
) -> tuple[int, int]:
    """
    Run degree-2 constraint propagation once to obtain Part 1's deduced score,
    then hand that propagated edge state into Part 2's single-loop search.

    Returns:
        (part1_score, part2_score)
    """
    rows = len(grid)
    cols = len(grid[0])

    # Assign a dense index 0..n_cells-1 to every passable (non-'#') cell
    cell_id: dict[tuple[int, int], int] = {}
    id_to_rc: list[tuple[int, int]] = []
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] != "#":
                cell_id[(r, c)] = len(id_to_rc)
                id_to_rc.append((r, c))

    n_cells = len(id_to_rc)
    if n_cells == 0:
        return 0, 0

    # Create one undirected edge per adjacent non-'#' cell pair (u < v avoids duplicates)
    edges: list[tuple[int, int]] = []
    cell_dir_edge: list[list[int]] = [[-1, -1, -1, -1] for _ in range(n_cells)]

    for u, (r, c) in enumerate(id_to_rc):
        for d, (dr, dc, opp) in enumerate(DIRS):
            nr, nc = r + dr, c + dc
            v = cell_id.get((nr, nc))
            if v is not None and u < v:
                e_idx = len(edges)
                edges.append((u, v))
                cell_dir_edge[u][d] = e_idx
                cell_dir_edge[v][opp] = e_idx

    n_edges = len(edges)
    # Edge states: None = undecided, True = active trace connection, False = blocked/no connection
    state: list[bool | None] = [None] * n_edges

    # Seed edge constraints from already-known trace characters
    for u, (r, c) in enumerate(id_to_rc):
        ch = grid[r][c]
        if ch in CHAR_TO_EDGES:
            pattern = CHAR_TO_EDGES[ch]
            for d, required in enumerate(pattern):
                e_idx = cell_dir_edge[u][d]
                if e_idx != -1:
                    state[e_idx] = required

    # Valid incident edge indices per cell (excludes '#' and out-of-bounds sides)
    incident_edges: list[list[int]] = [
        [e for e in cell_dir_edge[u] if e != -1] for u in range(n_cells)
    ]

    def propagate_degree2(edge_arr: list[bool | None]) -> bool:
        """
        Enforce that every non-'#' cell connects in exactly 2 directions.
        Returns False if any cell has >2 True or >2 False edges.
        """
        q: deque[int] = deque(range(n_cells))
        while q:
            u = q.popleft()
            inc = incident_edges[u]
            t_cnt = 0
            f_cnt = 0
            unknowns: list[int] = []

            for e_idx in inc:
                v_state = edge_arr[e_idx]
                if v_state is True:
                    t_cnt += 1
                elif v_state is False:
                    f_cnt += 1
                else:
                    unknowns.append(e_idx)

            # Out-of-bounds or '#' directions count as permanently False
            implicit_false = 4 - len(inc)
            total_false = f_cnt + implicit_false

            if t_cnt > 2 or total_false > 2:
                return False

            # Once 2 connections are True, remaining unknowns must be False
            if t_cnt == 2 and unknowns:
                for e_idx in unknowns:
                    if edge_arr[e_idx] is False:
                        return False
                    if edge_arr[e_idx] is None:
                        edge_arr[e_idx] = False
                        a, b = edges[e_idx]
                        q.append(a)
                        q.append(b)
            # Once 2 directions are False, remaining unknowns must be True
            elif total_false == 2 and unknowns:
                for e_idx in unknowns:
                    if edge_arr[e_idx] is True:
                        return False
                    if edge_arr[e_idx] is None:
                        edge_arr[e_idx] = True
                        a, b = edges[e_idx]
                        q.append(a)
                        q.append(b)

        return True

    # Pass 1: Run pure degree-2 propagation once to score uniquely deducible tiles
    if not propagate_degree2(state):
        raise ValueError("Contradiction during Part 1 degree-2 propagation")

    part1 = score_grid(grid, cell_id, cell_dir_edge, state, allow_partial=True)

    # Pass 2: Extend the propagated state with Union-Find cycle prevention + search
    def propagate_with_loop_guard(edge_arr: list[bool | None]) -> bool:
        """
        Propagate degree-2 constraints while disallowing premature sub-loops via
        Disjoint Set Union (Union-Find) over active (True) edges.
        """
        parent = list(range(n_cells))

        def find(x: int) -> int:
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        true_count_total = 0
        q: deque[int] = deque()

        def set_edge(e_idx: int, val: bool) -> bool:
            nonlocal true_count_total
            cur = edge_arr[e_idx]
            if cur is not None:
                return cur == val

            u, v = edges[e_idx]
            if val:
                ru, rv = find(u), find(v)
                if ru == rv:
                    # A cycle is valid only when it closes the final edge of all n_cells
                    if true_count_total + 1 != n_cells:
                        return False
                else:
                    parent[ru] = rv
                true_count_total += 1

            edge_arr[e_idx] = val
            q.append(u)
            q.append(v)
            return True

        # Seed Union-Find with edges already forced to True
        for e_idx, val in enumerate(edge_arr):
            if val is True:
                u, v = edges[e_idx]
                ru, rv = find(u), find(v)
                if ru == rv and true_count_total + 1 != n_cells:
                    return False
                parent[ru] = rv
                true_count_total += 1

        for u in range(n_cells):
            q.append(u)

        while q:
            u = q.popleft()
            inc = incident_edges[u]
            t_cnt = 0
            f_cnt = 0
            unknowns: list[int] = []

            for e_idx in inc:
                v_state = edge_arr[e_idx]
                if v_state is True:
                    t_cnt += 1
                elif v_state is False:
                    f_cnt += 1
                else:
                    unknowns.append(e_idx)

            implicit_false = 4 - len(inc)
            total_false = f_cnt + implicit_false

            if t_cnt > 2 or total_false > 2:
                return False

            if t_cnt == 2 and unknowns:
                for e_idx in unknowns:
                    if not set_edge(e_idx, False):
                        return False
            elif total_false == 2 and unknowns:
                for e_idx in unknowns:
                    if not set_edge(e_idx, True):
                        return False
            elif unknowns and true_count_total + 1 < n_cells:
                # Block any undecided edge whose endpoints are already in the same chain
                for e_idx in unknowns:
                    a, b = edges[e_idx]
                    if find(a) == find(b):
                        if not set_edge(e_idx, False):
                            return False

        return True

    def backtrack(edge_arr: list[bool | None]) -> list[bool | None] | None:
        """Search over remaining undecided edges to form one single closed loop."""
        if not propagate_with_loop_guard(edge_arr):
            return None

        # Prefer an undecided edge touching a cell with degree 1 to extend open paths
        best_edge = -1
        for u in range(n_cells):
            inc = incident_edges[u]
            t_cnt = sum(1 for e in inc if edge_arr[e] is True)
            if t_cnt == 1:
                for e in inc:
                    if edge_arr[e] is None:
                        best_edge = e
                        break
                if best_edge != -1:
                    break

        # Fallback to the first undecided edge anywhere on the board
        if best_edge == -1:
            for e_idx, val in enumerate(edge_arr):
                if val is None:
                    best_edge = e_idx
                    break

        # Base case: all edges decided; verify all n_cells are part of the loop
        if best_edge == -1:
            if sum(1 for v in edge_arr if v is True) == n_cells:
                return edge_arr
            return None

        # Branch on True first, then False
        for guess in (True, False):
            branch = edge_arr.copy()
            branch[best_edge] = guess
            res = backtrack(branch)
            if res is not None:
                return res

        return None

    solved_edges = backtrack(state)

    part2 = score_grid(grid, cell_id, cell_dir_edge, solved_edges, allow_partial=False)

    return part1, part2


if __name__ == "__main__":
    grid = read_input_file()
    p1, p2 = solve_mainboard(grid)
    print("Part 1:", p1)
    print("Part 2:", p2)