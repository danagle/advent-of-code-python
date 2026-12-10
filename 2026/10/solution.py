"""
Advent of Code 2026
Day 10: Icy Expanse
https://adventofcode.com/2026/day/10
"""

import heapq
from collections import deque
from pathlib import Path

ALL_DIRS = [(0, 1), (0, -1), (1, 0), (-1, 0)]
INF = 10**15  # "unreachable" in BFS distance arrays
BIG = 10**9  # finite stand-in for unreachable in the Hungarian cost matrix


def read_input_file(filepath: str = "input.txt") -> list[list[str]]:
    """Split input text on blank lines into rectangular region grids."""
    lines = Path(filepath).read_text(encoding="utf-8").strip().splitlines()
    regions: list[list[str]] = []
    current: list[str] = []

    for raw_line in lines:
        line = raw_line.strip()
        if not line:
            if current:
                regions.append(current)
                current = []
        else:
            current.append(line)

    if current:
        regions.append(current)

    return regions


def build_graph(grid: list[str]) -> tuple[int, list[int], list[int], list[list[int]]]:
    """Dense integer IDs for open cells plus a move table.

    Returns (n_cells, robots, shelters, moves) where moves[d][u] is the
    neighbour of cell u in direction d, or u itself if that move is blocked.
    """
    rows = len(grid)
    cols = len(grid[0])
    cell_id: list[int] = [-1] * (rows * cols)
    robots: list[int] = []
    shelters: list[int] = []
    n_cells = 0
    for r in range(rows):
        line = grid[r]
        off = r * cols
        for c in range(cols):
            ch = line[c]
            if ch != "#":
                cell_id[off + c] = n_cells
                if ch == "@":
                    robots.append(n_cells)
                elif ch == "S":
                    shelters.append(n_cells)
                n_cells += 1

    assert len(robots) == len(shelters)

    moves: list[list[int]] = [[0] * n_cells for _ in ALL_DIRS]
    for r in range(rows):
        off = r * cols
        for c in range(cols):
            u = cell_id[off + c]
            if u < 0:
                continue
            for d_idx, (dx, dy) in enumerate(ALL_DIRS):
                nx, ny = r + dx, c + dy
                v = u
                if 0 <= nx < rows and 0 <= ny < cols:
                    w = cell_id[nx * cols + ny]
                    if w >= 0:
                        v = w
                moves[d_idx][u] = v
    return n_cells, robots, shelters, moves


def bfs_ids(
    start: int,
    n_cells: int,
    moves: list[list[int]],
    targets: Iterable[int] | None = None,
) -> list[int]:
    """BFS distances from `start` (INF if unreachable).

    If `targets` is given, stop once all are found.
    """
    dist = [INF] * n_cells
    dist[start] = 0
    q = deque([start])
    if targets is not None:
        target_set = set(targets)
        remaining = len(target_set)
    else:
        target_set = None
        remaining = 1  # never reaches 0 -> full BFS
    while q and remaining:
        u = q.popleft()
        nd = dist[u] + 1
        for tgt in moves:
            v = tgt[u]
            if nd < dist[v]:
                dist[v] = nd
                q.append(v)
                if target_set is not None and v in target_set:
                    remaining -= 1
    return dist


def hungarian_algorithm(cost: list[list[int]]) -> int:
    """Minimum-cost perfect matching on an n x n matrix; returns total cost."""
    n = len(cost)
    big = float("inf")
    u = [0] * (n + 1)
    v = [0] * (n + 1)
    p = [0] * (n + 1)  # p[j] = row (1-based) matched to column j
    way = [0] * (n + 1)
    for i in range(1, n + 1):
        p[0] = i
        j0 = 0
        minv = [big] * (n + 1)
        used = [False] * (n + 1)
        while True:
            used[j0] = True
            i0 = p[j0]
            delta = big
            j1 = 0
            row = cost[i0 - 1]
            ui0 = u[i0]
            for j in range(1, n + 1):
                if not used[j]:
                    cur = row[j - 1] - ui0 - v[j]
                    if cur < minv[j]:
                        minv[j] = cur
                        way[j] = j0
                    if minv[j] < delta:
                        delta = minv[j]
                        j1 = j
            for j in range(n + 1):
                if used[j]:
                    u[p[j]] += delta
                    v[j] -= delta
                else:
                    minv[j] -= delta
            j0 = j1
            if p[j0] == 0:
                break
        while j0:
            j1 = way[j0]
            p[j0] = p[j1]
            j0 = j1
    return sum(cost[p[j] - 1][j - 1] for j in range(1, n + 1))


def part_one(
    n_cells: int, robots: list[int], shelters: list[int], moves: list[list[int]]
):
    """Robots walk independently; minimize the total distance walked when each
    robot is matched to its own shelter (assignment problem, solved with the
    Hungarian algorithm)."""
    cost = []

    for r in robots:
        d = bfs_ids(r, n_cells, moves, shelters)
        cost.append([d[s] if d[s] < INF else BIG for s in shelters])

    return hungarian_algorithm(cost)


def can_match(masks: list[int]) -> bool:
    """Perfect bipartite matching exists? masks[u] = allowed shelters of robot u."""
    n = len(masks)
    used: int = 0
    for m in masks:
        avail: int = m & ~used
        if not avail:
            break
        used |= avail & -avail
    else:
        return True

    match: list[int] = [-1] * n  # shelter -> robot
    seen: int = 0

    def aug(u: int) -> bool:  # Kuhn's augmenting path on bitmasks
        nonlocal seen
        avail: int = masks[u] & ~seen
        while avail:
            low: int = avail & -avail
            seen |= low
            v: int = low.bit_length() - 1
            if match[v] < 0 or aug(match[v]):
                match[v] = u
                return True
            avail = masks[u] & ~seen
        return False

    for u in range(n):
        seen = 0
        if not aug(u):
            return False
    return True


def feasible(rows: list[list[int]], threshold: int) -> bool:
    masks = [sum(1 << j for j, d in enumerate(row) if d <= threshold) for row in rows]
    return all(masks) and can_match(masks)


def bottleneck(rows: list[list[int]]) -> int:
    """min over assignments of the max robot-shelter distance (start state only)."""
    vals = sorted({d for row in rows for d in row if d < INF})
    if not vals or not feasible(rows, vals[-1]):
        return INF
    lo, hi = 0, len(vals) - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if feasible(rows, vals[mid]):
            hi = mid
        else:
            lo = mid + 1
    return vals[lo]


def part_two(
    n_cells: int, robots: list[int], shelters: list[int], moves: list[list[int]]
):
    """All robots move one step at a time in the SAME direction (a blocked robot stays
    put); minimize the number of moves until every robot is on its own shelter (A* over
    joint states with a bottleneck-matching heuristic)."""
    shelter_dsts = [bfs_ids(s, n_cells, moves) for s in shelters]

    mask_cache = {}  # (cell, T) -> bitmask of shelters within T steps

    def mask_at(p, T):
        key = (p << 24) | T
        m = mask_cache.get(key)
        if m is None:
            m = 0
            for j, sd in enumerate(shelter_dsts):
                if sd[p] <= T:
                    m |= 1 << j
            mask_cache[key] = m
        return m

    def matchable(state, T):
        masks = [mask_at(p, T) for p in state]
        return all(masks) and can_match(masks)

    def heuristic_hinted(state, hint):
        # One move changes every robot-shelter distance by at most 1, so the
        # child's value is within +-1 of the parent's (hint >= 1 here).
        base = hint - 1
        if matchable(state, base):
            return base
        if matchable(state, base + 1):
            return base + 1
        return base + 2

    start = tuple(robots)
    h0 = bottleneck([[sd[p] for sd in shelter_dsts] for p in start])
    if h0 >= INF:
        raise RuntimeError("No path found")
    if h0 == 0:
        return 0

    g_best = {start: 0}
    h_of = {start: h0}
    heap = [(h0, h0, start)]

    while heap:
        f, h, state = heapq.heappop(heap)
        g = f - h
        if g > g_best[state]:
            continue  # stale entry

        ng = g + 1
        for targets in moves:
            new = tuple(map(targets.__getitem__, state))
            if ng < g_best.get(new, INF):
                g_best[new] = ng
                nh = h_of.get(new)
                if nh is None:
                    nh = heuristic_hinted(new, h)
                    h_of[new] = nh
                if nh == 0:
                    # Unit costs + admissible h: a goal generated from the best
                    # open node (h >= 1) is already optimal.
                    return ng
                heapq.heappush(heap, (ng + nh, nh, new))

    raise RuntimeError("No path found")


if __name__ == "__main__":
    regions = read_input_file()
    p1 = p2 = 1
    for region in regions:
        n_cells, robots, shelters, moves = build_graph(region)
        p1 *= part_one(n_cells, robots, shelters, moves)
        p2 *= part_two(n_cells, robots, shelters, moves)
    print("Part 1:", p1)
    print("Part 2:", p2)
