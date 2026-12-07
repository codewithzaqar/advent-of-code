"""Day 1: Dusty Shed - product of the 3 most / 3 least common IDs."""
from collections import Counter
from math import prod

from .util import run


def parse(text: str) -> list[int]:
    return [int(token) for token in text.split()]


def solve(text: str) -> tuple[int, int]:
    ranked = Counter(parse(text)).most_common()  # most -> least common
    if len(ranked) < 3:
        raise ValueError("input must contain at least 3 distinct IDs")
    part1 = prod(id_ for id_, _ in ranked[:3])
    part2 = prod(id_ for id_, _ in ranked[-3:])
    return part1, part2


if __name__ == "__main__":
    main(solve)
