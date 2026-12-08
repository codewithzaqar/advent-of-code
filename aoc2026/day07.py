"""Day 7: Lava Flows - locate SHOVEL and X by solving a linear system."""
import re
from fractions import Fraction

from .util import run

AT = re.compile(r"^([A-Z]+) is at (-?\d+),(-?\d+)$")
FROM = re.compile(r"^([A-Z]+) is ([+-]\d+),([+-]\d+) from ([A-Z]+)$")
BETWEEN = re.compile(r"^([A-Z]+) is between ([A-Z]+) and ([A-Z]+)$")


def parse(text: str):
    """Each line becomes one linear equation; x and y share coefficients."""
    index: dict[str, int] = {}
    rows: list[tuple[dict[int, Fraction], Fraction, Fraction]] = []

    def vid(name: str) -> int:
        if name not in index:
            index[name] = len(index)
        return index[name]

    def row(terms, rx, ry):
        merged: dict[int, Fraction] = {}
        for name, k in terms:
            i = vid(name)
            merged[i] = merged.get(i, Fraction(0)) + k
        merged = {i: v for i, v in merged.items() if v != 0}
        rows.append((merged, Fraction(rx), Fraction(ry)))

    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        if m := AT.match(line):
            row([(m[1], 1)], int(m[2]), int(m[3]))
        elif m := FROM.match(line):
            row([(m[1], 1), (m[4], -1)], int(m[2]), int(m[3]))
        elif m := BETWEEN.match(line):
            row([(m[1], 2), (m[2], -1), (m[3], -1)], 0, 0)
        else:
            raise ValueError(f"unparseable instruction: {line!r}")
    return index, rows


def solve_system(rows, n_vars):
    """Exact sparse Gauss-Jordan over Fractions; shortest-row-first pivots."""
    rows = [(dict(t), x, y) for t, x, y in rows]
    rows_with = [set() for _ in range(n_vars)]
    for i, (t, _, _) in enumerate(rows):
        for j in t:
            rows_with[j].add(i)
    used = [False] * len(rows)
    pivot_of = [-1] * n_vars

    while True:
        best, best_size = -1, None
        for i, (t, _, _) in enumerate(rows):
            if used[i] or not t:
                continue
            s = len(t)
            if best_size is None or s < best_size:
                best, best_size = i, s
                if s == 1:
                    break
        if best == -1:
            break
        p = best
        t, rx, ry = rows[p]
        col = min(t, key=lambda j: len(rows_with[j]))
        used[p] = True
        pivot_of[col] = p
        k = t[col]
        rows[p] = ({j: v / k for j, v in t.items()}, rx / k, ry / k)
        pt, px, py = rows[p]
        for i in list(rows_with[col]):
            if i == p:
                continue
            ti, xi, yi = rows[i]
            f = ti[col]
            new = dict(ti)
            for j, v in pt.items():
                s = new.get(j, Fraction(0)) - f * v
                if s == 0:
                    new.pop(j, None)
                    rows_with[j].discard(i)
                else:
                    new[j] = s
                    rows_with[j].add(i)
            rows[i] = (new, xi - f * px, yi - f * py)

    for i, (t, x, y) in enumerate(rows):
        if not used[i] and not t and (x != 0 or y != 0):
            raise ValueError("the instructions contradict each other")

    known = {}
    for col, p in enumerate(pivot_of):
        if p != -1 and len(rows[p][0]) == 1:
            known[col] = (rows[p][1], rows[p][2])
    return known


def locations(text: str) -> dict[str, tuple[Fraction, Fraction]]:
    index, rows = parse(text)
    known = solve_system(rows, len(index))
    return {name: known[i] for name, i in index.items() if i in known}


def fmt(point) -> str:
    def one(v: Fraction) -> str:
        return str(v.numerator) if v.denominator == 1 else str(v)
    return f"{one(point[0])},{one(point[1])}"


def solve(text: str) -> tuple[str, str]:
    known = locations(text)
    for target in ("SHOVEL", "X"):
        if target not in known:
            raise ValueError(f"{target} cannot be located from the instructions")
    return fmt(known["SHOVEL"]), fmt(known["X"])


if __name__ == "__main__":
    run(solve)
