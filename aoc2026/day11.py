"""Day 11: Sprawling Warehouse - run the accumulator program, then invert it."""
import re

from .util import run

LINE = re.compile(
    r"acc = (?:acc \+ (-?\d+)|(-?\d+) - acc)(?: if acc ([<>]) (-?\d+))?\s*$"
)
INF = 10 ** 30
TARGET = 2026


def parse(text: str):
    program = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        m = LINE.match(line)
        if not m:
            raise ValueError(f"unparseable instruction: {line!r}")
        add, sub, cond, y = m.groups()
        if add is not None:
            program.append(("add", int(add), cond, int(y) if y else None))
        else:
            program.append(("sub", int(sub), cond, int(y) if y else None))
    if not program:
        raise ValueError("empty program")
    return program


def run_program(program, acc: int) -> int:
    for op, x, cond, y in program:
        if cond == "<" and not acc < y:
            continue
        if cond == ">" and not acc > y:
            continue
        acc = acc + x if op == "add" else x - acc
    return acc


def _merge(intervals):
    out = []
    for l, h in sorted(intervals):
        if out and l <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], h))
        else:
            out.append((l, h))
    return out


def preimage_count(program, target: int = TARGET) -> int:
    """Count integer inputs whose program output equals target (reverse intervals)."""
    intervals = [(target, target + 1)]
    for op, x, cond, y in reversed(program):
        new = []
        for l, h in intervals:
            if op == "add":
                ml, mh = l - x, h - x
            else:  # out = x - acc  ->  acc = x - out
                ml, mh = x - h + 1, x - l + 1
            if cond == ">":
                dl, dh, el, eh = y + 1, INF, -INF, y + 1
            elif cond == "<":
                dl, dh, el, eh = -INF, y, y, INF
            else:
                dl, dh, el, eh = -INF, INF, 0, 0
            il, ih = max(ml, dl), min(mh, dh)   # instruction applies
            if il < ih:
                new.append((il, ih))
            il, ih = max(l, el), min(h, eh)     # instruction skipped
            if il < ih:
                new.append((il, ih))
        intervals = _merge(new)
    return sum(h - l for l, h in intervals)


def solve(text: str) -> tuple[int, int]:
    program = parse(text)
    return run_program(program, TARGET), preimage_count(program, TARGET)


if __name__ == "__main__":
    run(solve)
