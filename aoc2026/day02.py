"""Day 2: Fulminating Farmland - robot distance on a 6-color waypoint cycle."""
from collections import Counter

from .util import run

CYCLE = "roygbv"
INDEX = {color: i for i, color in enumerate(CYCLE)}
N = len(CYCLE)

def parse(text: str) -> str:
    program = "".join(text.split())
    if not program or not set(program) <= set(CYCLE):
        raise ValueError("program must be non-empty and only contain r/o/y/g/b/v")
    return program



def step_distance(current: int, target: int) -> int:
    """Forward distance to the NEXT waypoint of the target color (1..6)."""
    return (target - current) % N or N


def part1(program: str) -> int:
    current, total = INDEX["r"], 0
    for char in program:
        target = INDEX[char]
        total += step_distance(current, target)
        current = target  # after the move the robot stands on this color
    return total


def part2(program: str) -> int:
    """Greedy: always spend the remaining instruction that travels farthest."""
    remaining = Counter(program)
    current, total = INDEX["r"], 0
    for _ in program:
        for k in range(N):  # distance 6,5,4,3,2,1 in that order
            target = (current - k) % N
            color = CYCLE[target]
            if remaining[color]:
                remaining[color] -= 1
                total += N - k
                current = target
                break
    return total


def part2_via_grouping(program: str) -> int:
    """Cross-check: identical-color runs visited in 'rvbgyo' order, than part1."""
    counts = Counter(program)
    rearranged = "".join(color * counts[color] for color in "rvbgyo")
    return part1(rearranged)


def solve(text: str) -> tuple[int, int]:
    program = parse(text)
    return part1(program), part2(program)


if __name__ == "__main__":
    run(solve)
