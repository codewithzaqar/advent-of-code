"""Day 10: Icy Expanse - route robots to shelters (matching, then broadcast A*)."""
import heapq
from collections import deque

from .util import run

DELTAS = {"U": (-1, 0), "D": (1, 0), "L": (0, -1), "R": (0, 1)}
BIG = 10 ** 9


def parse(text: str) -> list[list[str]]:
    regions = []
    for block in text.strip("\n").split("\n\n"):
        rows = [list(line) for line in block.splitlines() if line.strip()]
        if rows:
            regions.append(rows)
    if not regions:
        raise ValueError("no regions found")
    return regions


def _walkable(rows, r, c):
    return 0 <= r < len(rows) and 0 <= c < len(rows[0]) and rows[r][c] != "#"


def _bfs(rows, start):
    dist = {start: 0}
    q = deque([start])
    while q:
        r, c = q.popleft()
        for dr, dc in DELTAS.values():
            nr, nc = r + dr, c + dc
            if _walkable(rows, nr, nc) and (nr, nc) not in dist:
                dist[(nr, nc)] = dist[(r, c)] + 1
                q.append((nr, nc))
    return dist


def _hungarian(cost):
    """Min-cost perfect assignment (e-maxx potential method), O(n^3)."""
    n = len(cost)
    u = [0] * (n + 1); v = [0] * (n + 1)
    p = [0] * (n + 1); way = [0] * (n + 1)
    for i in range(1, n + 1):
        p[0] = i; j0 = 0
        minv = [BIG * 10] * (n + 1); used = [False] * (n + 1)
        while True:
            used[j0] = True
            i0 = p[j0]; delta = BIG * 10; j1 = -1
            for j in range(1, n + 1):
                if not used[j]:
                    cur = cost[i0 - 1][j - 1] - u[i0] - v[j]
                    if cur < minv[j]:
                        minv[j] = cur; way[j] = j0
                    if minv[j] < delta:
                        delta = minv[j]; j1 = j
            for j in range(n + 1):
                if used[j]:
                    u[p[j]] += delta; v[j] -= delta
                else:
                    minv[j] -= delta
            j0 = j1
            if p[j0] == 0:
                break
        while True:
            j1 = way[j0]; p[j0] = p[j1]; j0 = j1
            if j0 == 0:
                break
    return -v[0]


def part1_region(rows) -> int:
    robots = [(r, c) for r, row in enumerate(rows) for c, ch in enumerate(row) if ch == "@"]
    shelters = [(r, c) for r, row in enumerate(rows) for c, ch in enumerate(row) if ch == "S"]
    dists = [_bfs(rows, rb) for rb in robots]
    cost = [[d.get(s, BIG) for s in shelters] for d in dists]
    return _hungarian(cost)


def _nearest_shelter_table(rows):
    shelters = [(r, c) for r, row in enumerate(rows) for c, ch in enumerate(row) if ch == "S"]
    dist = {s: 0 for s in shelters}
    q = deque(shelters)
    while q:
        r, c = q.popleft()
        for dr, dc in DELTAS.values():
            nr, nc = r + dr, c + dc
            if _walkable(rows, nr, nc) and (nr, nc) not in dist:
                dist[(nr, nc)] = dist[(r, c)] + 1
                q.append((nr, nc))
    return dist


def _step(rows, state, d):
    dr, dc = DELTAS[d]
    wanted = []
    for (r, c) in state:
        nr, nc = r + dr, c + dc
        wanted.append((nr, nc) if _walkable(rows, nr, nc) else (r, c))
    counts = {}
    for t in wanted:
        counts[t] = counts.get(t, 0) + 1
    out = []
    for pos, t in zip(state, wanted):
        # contest: if >1 robot wants the same other tile, they all stay
        out.append(t if (t == pos or counts[t] == 1) else pos)
    return tuple(sorted(out))


def part2_region(rows) -> int:
    robots = tuple(sorted((r, c) for r, row in enumerate(rows) for c, ch in enumerate(row) if ch == "@"))
    shelters = {(r, c) for r, row in enumerate(rows) for c, ch in enumerate(row) if ch == "S"}
    if not robots:
        return 0
    table = _nearest_shelter_table(rows)

    def h(state):
        return max(table.get(p, BIG) for p in state)

    start = robots
    g_score = {start: 0}
    frontier = [(h(start), 0, start)]
    while frontier:
        f, g, state = heapq.heappop(frontier)
        if g > g_score.get(state, BIG):
            continue
        if all(p in shelters for p in state):
            return g
        for d in DELTAS:
            nxt = _step(rows, state, d)
            ng = g + 1
            if ng < g_score.get(nxt, BIG):
                g_score[nxt] = ng
                heapq.heappush(frontier, (ng + h(nxt), ng, nxt))
    return ValueError("no broadcast solution")


def solve(text: str) -> tuple[int, int]:
    regions = parse(text)
    p1 = 1
    p2 = 1
    for rows in regions:
        p1 *= part1_region(rows)
        p2 *= part2_region(rows)
    return p1, p2


if __name__ == "__main__":
    run(solve)
