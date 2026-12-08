"""Day 3: Foggy Forest - count squares whose four corners are trees."""
from itertools import combinations

from .util import run

Point = tuple[int, int]


def parse(text: str) -> frozenset[Point]:
    rows = text.split()
    if not rows or len({len(row) for row in rows}) != 1:
        raise ValueError("map must be a non-empty rectangle")
    if set("".join(rows)) - {"#", "."}:
        raise ValueError("map may only contain '#' and '.'")
    return frozenset(
        (x, y)
        for y, row in enumerate(rows)
        for x, char in enumerate(row)
        if char == '#'
    )


def count_squares(trees: frozenset[Point], *, allow_rotation: bool = False) -> int:
    """Count each square once, via its unique bottom / down-right edge."""
    points = sorted(trees, key=lambda p: (p[1], p[0]))  # row-major order
    total = 0
    for (ax, ay), (bx, by) in combinations(points, 2):
        # Candidate edge: horizontal (a left of b), or down-right if rotated.
        if ay != by and not (allow_rotation and ax < bx):
            continue
        dx, dy = bx - ax, by - ay
        # Rotate the edge vector 90 degress: (dx, dy) -> (dy, -dx).
        # The other two corners must sit exactly there.
        if (ax + dy, ay - dx) in trees and (bx + dy, by - dx) in trees:
            total += 1
    return total


def solve(text: str) -> tuple[int, int]:
    trees = parse(text)
    return count_squares(trees), count_squares(trees, allow_rotation=True)


if __name__ == "__main__":
    run(solve)
