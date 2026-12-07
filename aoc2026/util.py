"""Shared CLI helper: read input from a file argument or stdin."""
import sys
from collections.abc import Callable
from pathlib import Path


def run(solve: Callable[[str], tuple[int, int]]) -> None:
    if len(sys.argv) > 2:
        raise SystemExit(f"usage: {sys.argv[0]} [input-file]")
    if len(sys.argv) == 2:
        text = Path(sys.argv[1]).read_text(encoding="utf-8")
    else:
        text = sys.stdin.read()
    part1, part2 = solve(text)
    print(f"Part 1: {part1}")
    print(f"Part 2: {part2}")
