"""Day 9: Peaceful Parlor - deduce trace shapes and sum weighted print times."""
from .util import run

DIRS = {"U": (-1, 0), "D": (1, 0), "L": (0, -1), "R": (0, 1)}
SHAPES = {"|": {"U", "D"}, "-": {"L", "R"}, "F": {"D", "R"},
          "7": {"D", "L"}, "L": {"U", "R"}, "J": {"U", "L"}}
OPP = {"U": "D", "D": "U", "L": "R", "R": "L"}
BASE = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}
DIRS_OF = {frozenset(v): k for k, v in SHAPES.items()}


class _Contradiction(Exception):
    pass


class _DSU:
    def __init__(self, keys):
        self.p = {k: k for k in keys}
        self.sz = {k: 1 for k in keys}

    def find(self, a):
        while self.p[a] != a:
            self.p[a] = self.p[self.p[a]]
            a = self.p[a]
        return a

    def merge(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return
        if self.sz[ra] < self.sz[rb]:
            ra, rb = rb, ra
        self.p[rb] = ra
        self.sz[ra] += self.sz[rb]

    def connected(self, a, b):
        return self.find(a) == self.find(b)

    def size(self, a):
        return self.sz[self.find(a)]


def parse(text: str) -> list[str]:
    rows = [line for line in text.splitlines() if line.strip()]
    if not rows or len({len(r) for r in rows}) != 1:
        raise ValueError("board must be a non-empty rectangle")
    if set("".join(rows)) - set("#.-|F7LJ"):
        raise ValueError("board contains an unknown tile")
    return rows


def _nb(r, c, d):
    dr, dc = DIRS[d]
    return (r + dr, c + dc)


def _propagate(g, single_loop):
    total_trace = sum(1 for ch in g.values() if ch != "#")
    dsu = None
    if single_loop:
        dsu = _DSU(g.keys())
        for (r, c), ch in g.items():
            if ch in SHAPES:
                for d in SHAPES[ch]:
                    n = _nb(r, c, d)
                    if n in g and g[n] != "#":
                        dsu.merge((r, c), n)
    changed = True
    while changed:
        changed = False
        for (r, c) in list(g):
            if g[(r, c)] != ".":
                continue
            forced, possible = set(), set()
            for d in DIRS:
                n = _nb(r, c, d)
                if n not in g or g[n] == "#":
                    continue
                nch = g[n]
                if nch == ".":
                    if single_loop and dsu.connected((r, c), n) and dsu.size((r, c)) < total_trace:
                        continue
                    possible.add(d)
                elif OPP[d] in SHAPES[nch]:
                    forced.add(d)
                    possible.add(d)
            if len(forced) > 2 or len(possible) < 2:
                raise _Contradiction()
            dirs = forced if len(forced) == 2 else (possible if len(possible) == 2 else None)
            if dirs is not None:
                ch = DIRS_OF[frozenset(dirs)]
                g[(r, c)] = ch
                changed = True
                if single_loop:
                    for d in SHAPES[ch]:
                        n = _nb(r, c, d)
                        if n in g and g[n] != "#":
                            dsu.merge((r, c), n)
    return g


def _single_loop_ok(g):
    traces = [k for k, v in g.items() if v in SHAPES]
    if not traces:
        return False
    for (r, c) in traces:
        for d in SHAPES[g[(r, c)]]:
            n = _nb(r, c, d)
            if n not in g or g[n] not in SHAPES or OPP[d] not in SHAPES[g[n]]:
                return False
    seen = {traces[0]}
    stack = [traces[0]]
    while stack:
        cell = stack.pop()
        for d in SHAPES[g[cell]]:
            n = _nb(*cell, d)
            if n not in seen:
                seen.add(n)
                stack.append(n)
    return len(seen) == len(traces)


def deduce(rows, single_loop=False):
    g = {(r, c): ch for r, row in enumerate(rows) for c, ch in enumerate(row)}
    if not single_loop:
        return _propagate(g, False)

    def search(g):
        try:
            _propagate(g, True)
        except _Contradiction:
            return None
        cell = next((k for k, v in g.items() if v == "."), None)
        if cell is None:
            return g if _single_loop_ok(g) else None
        r, c = cell
        forced, allowed = set(), set()
        for d in DIRS:
            n = _nb(r, c, d)
            if n not in g or g[n] == "#":
                continue
            if g[n] == ".":
                allowed.add(d)
            elif OPP[d] in SHAPES[g[n]]:
                forced.add(d)
                allowed.add(d)
        for ch, ds in SHAPES.items():
            if ds >= forced and ds <= allowed:
                g2 = dict(g)
                g2[cell] = ch
                res = search(g2)
                if res is not None:
                    return res
        return None

    res = search(g)
    if res is None:
        raise ValueError("no valid single-loop completion")
    return res


def print_time(g) -> int:
    return sum(BASE[ch] * (1 + r + 1000 * c) for (r, c), ch in g.items() if ch in BASE)


def solve(text: str) -> tuple[int, int]:
    rows = parse(text)
    part1 = print_time(deduce(rows, single_loop=False))
    part2 = print_time(deduce(rows, single_loop=True))
    return part1, part2


if __name__ == "__main__":
    run(solve)
