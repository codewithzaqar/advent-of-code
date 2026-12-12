"""Day 12: Unfathomable Workshop - fractal maze shortest path via hierarchy."""
import heapq
import re
from collections import deque

from .util import run

INF = float("inf")
EXPANSIONS = 8
# sides: N=0, E=1, S=2, W=3


def parse(text: str):
    rooms = {}
    blocks = re.split(r"\n\s*\n", text.strip())
    i = 0
    while i < len(blocks):
        header = blocks[i].strip()
        m = re.match(r'Room "(.)":', header)
        if not m:
            raise ValueError(f"expected room header, got {header!r}")
        name = m.group(1)
        rec = blocks[i + 1].splitlines()
        mund = blocks[i + 2].splitlines()
        n = len(rec)
        if any(len(r) != n for r in rec) or len(mund) != n or any(len(r) != n for r in mund):
            raise ValueError(f"room {name!r} grids must be square and equal size")
        rooms[name] = (rec, mund)
        i += 3
    if "T" not in rooms:
        raise ValueError("no room T")
    return rooms


def _portals(n):
    return [(0, n // 2), (n // 2, n - 1), (n - 1, n // 2), (n // 2, 0)]


def _mundane_matrix(grid):
    n = len(grid)
    P = _portals(n)
    M = [[INF] * 4 for _ in range(4)]
    for si, (sr, sc) in enumerate(P):
        dist = {(sr, sc): 0}
        q = deque([(sr, sc)])
        while q:
            r, c = q.popleft()
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < n and 0 <= nc < n and grid[nr][nc] == "." and (nr, nc) not in dist:
                    dist[(nr, nc)] = dist[(r, c)] + 1
                    q.append((nr, nc))
            for ti, (tr, tc) in enumerate(P):
                M[si][ti] = dist.get((tr, tc), INF)
    return M


def _compose(rec_grid, subM):
    n = len(rec_grid)
    base = n * n * 4
    parent = [base + s for s in range(4)]
    adj = [[] for _ in range(base + 4)]

    def cn(i, j, s):
        return (i * n + j) * 4 + s

    for i in range(n):
        for j in range(n):
            t = rec_grid[i][j]
            for p in range(4):
                for q in range(4):
                    w = subM[t][p][q]
                    if w < INF:
                        adj[cn(i, j, p)].append((cn(i, j, q), w))
            if j + 1 < n:
                adj[cn(i, j, 1)].append((cn(i, j + 1, 3), 1))
                adj[cn(i, j + 1, 3)].append((cn(i, j, 1), 1))
            if i + 1 < n:
                adj[cn(i, j, 2)].append((cn(i + 1, j, 0), 1))
                adj[cn(i + 1, j, 0)].append((cn(i, j, 2), 1))
    for i in range(n):
        adj[parent[3]].append((cn(i, 0, 3), 0)); adj[cn(i, 0, 3)].append((parent[3], 0))
        adj[parent[1]].append((cn(i, n - 1, 1), 0)); adj[cn(i, n - 1, 1)].append((parent[1], 0))
    for j in range(n):
        adj[parent[0]].append((cn(0, j, 0), 0)); adj[cn(0, j, 0)].append((parent[0], 0))
        adj[parent[2]].append((cn(n - 1, j, 2), 0)); adj[cn(n - 1, j, 2)].append((parent[2], 0))
    M = [[INF] * 4 for _ in range(4)]
    for si in range(4):
        dist = {parent[si]: 0}
        pq = [(0, parent[si])]
        while pq:
            d, u = heapq.heappop(pq)
            if d > dist.get(u, INF):
                continue
            for v, w in adj[u]:
                nd = d + w
                if nd < dist.get(v, INF):
                    dist[v] = nd
                    heapq.heappush(pq, (nd, v))
        for ti in range(4):
            M[si][ti] = dist.get(parent[ti], INF)
    return M


def shortest_steps(text: str, expansions: int = EXPANSIONS) -> int:
    rooms = parse(text)
    M = {t: _mundane_matrix(g[1]) for t, g in rooms.items()}
    for _ in range(expansions + 1):
        M = {t: _compose(rooms[t][0], M) for t in rooms}
    return int(M["T"][3][1])  # W -> E


def solve(text: str):
    # Part 2 unlocks after Part 1; not yet public for Day 12.
    return shortest_steps(text), None


if __name__ == "__main__":
    run(solve)
