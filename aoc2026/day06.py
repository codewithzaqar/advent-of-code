"""Day 6: Obscured Airfield - rebuild a scrambled square grid of lights."""
from collections import deque
from math import isqrt

from .util import run

Graph = dict[str, set[str]]
Position = tuple[int, int]  # (x, y) = (column, row)

# Part 2 pins come from the puzzle text (same for every user).
PINS: dict[str, Position] = {"1": (47, 30), "2": (29, 59), "3": (56, 35)}
TARGET = "2026"

ORIENTATIONS = (
    lambda x, y: (x, y),   lambda x, y: (x, -y),
    lambda x, y: (-x, y),  lambda x, y: (-x, -y),
    lambda x, y: (y, x),   lambda x, y: (y, -x),
    lambda x, y: (-y, x),  lambda x, y: (-y, -x),
)


def parse(text: str) -> Graph:
    graph: Graph = {}
    for line in text.split():
        source, _, targets = line.partition("-")
        if not source or not targets:
            raise ValueError(f"invalid wiring line: {line!r}")
        for target in targets.split(","):
            if not target or target == source:
                raise ValueError(f"invalid wiring line: {line!r}")
            graph.setdefault(source, set()).add(target)
            graph.setdefault(target, set()).add(source)
    if not graph:
        raise ValueError("input contains no wiring")
    return graph


def bfs(graph: Graph, start: str) -> dict[str, int]:
    dist = {start: 0}
    queue = deque([start])
    while queue:
        node = queue.popleft()
        for neighbor in graph[node]:
            if neighbor not in dist:
                dist[neighbor] = dist[node] + 1
                queue.append(neighbor)
    return dist


def layout(graph: Graph) -> dict[str, Position]:
    """Two BFS distance fields pin down every light's (x, y), up to symmetry."""
    count = len(graph)
    n = isqrt(count)
    if n * n != count:
        raise ValueError(f"{count} lights do not form a square")
    corners = sorted(node for node, nbrs in graph.items() if len(nbrs) == 2)
    if len(corners) != 4:
        raise ValueError(f"expected 4 corners, found {len(corners)}")
    d0 = bfs(graph, corners[0])
    if len(d0) != count:
        raise ValueError("wiring is not connected")
    side = next(c for c in corners[1:] if d0[c] == n - 1)
    d1 = bfs(graph, side)
    # d0 = x + y, d1 = (n - 1 - x) + y -> solve the two equations.
    pos = {
        node: ((d0[node] - d1[node] + n - 1) // 2,
               (d0[node] + d1[node] - n + 1) // 2)
        for node in graph
    }
    if len(set(pos.values())) != count:
        raise ValueError("lights collide in the reconstructed layout")
    for a, nbrs in graph.items():
        ax, ay = pos[a]
        for b in nbrs:
            bx, by = pos[b]
            if abs(ax - bx) + abs(ay - by) != 1:
                raise ValueError(f"wire {a}-{b} does not fit a grid")
    return pos


def center(pos: dict[str, Position]) -> str:
    n = isqrt(len(pos))
    if n % 2 == 0:
        raise ValueError(f"a {n}x{n} grid has no middle light")
    half = (n - 1) // 2
    return next(node for node, xy in pos.items() if xy == (half, half))


def locate(pos: dict[str, Position], pins: dict[str, Position], target: str) -> str:
    """Fit the one rotation/reflection + shift that places all pinned lights."""
    anchor = next(iter(pins))
    ax, ay = pos[anchor]
    tx, ty = pins[anchor]
    fits = []
    for orient in ORIENTATIONS:
        ox, oy = orient(ax, ay)
        dx, dy = tx - ox, ty - oy
        if all(orient(*pos[p]) == (qx - dx, qy - dy) for p, (qx, qy) in pins.items()):
            fits.append((orient, dx, dy))
    if len(fits) != 1:
        raise ValueError("pins do not derermine a unique orientation")
    orient, dx, dy = fits[0]
    x, y = orient(*pos[target])
    return f"{x + dx},{y + dy}"


def solve(text: str) -> tuple[str, str]:
    pos = layout(parse(text))
    return center(pos), locate(pos, PINS, TARGET)


if __name__ == "__main__":
    run(solve)
