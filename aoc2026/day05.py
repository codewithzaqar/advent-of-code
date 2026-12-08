"""Day 5: Rhythemic Factory - reachable values on a fancy microwave display."""
from collections.abc import Callable

from .util import run

Button = Callable[[int], int]


def parse_button(token: str) -> Button:
    if not (token.startswith("[") and token.endswith("]")):
        raise ValueError(f"invalid button: {token!r}")
    label = token[1:-1]
    if label == "bksp":
        return lambda v: v // 10
    if label == "oct":
        return lambda v: int(oct(v)[2:])
    if label.startswith("*"):
        factor = int(label[1:])  # multi-digit allowed, e.g. [*11]
        return lambda v: v * factor
    if label.startswith("/"):
        divisor = int(label[1:])
        if divisor == 0:
            raise ValueError(f"division by zero button: {token!r}")
        return lambda v: v // divisor
    if "->" in label:
        a, b = label.split("->")
        if not (a.isdigit() and b.isdigit()):
            raise ValueError(f"invalid replacement button: {token!r}")
        return lambda v: int(str(v).replace(a, b))
    if label.isdigit():
        shift, addend = 10 ** len(label), int(label)
        return lambda v: v * shift + addend  # append; on 0 this replaces
    raise ValueError(f"unknown button: {token!r}")


def parse(text: str) -> list[Button]:
    tokens = text.split()
    if not tokens:
        raise ValueError("input must contain at least one button")
    return [parse_button(token) for token in tokens]


def reachable_within(buttons: list[Button], presses: int) -> set[int]:
    """Layer-synchronous BFS: expand only values new in the previous layer."""
    seen = {0}
    frontier = {0}
    for _ in range(presses):
        frontier = {press(v) for v in frontier for press in buttons} - seen
        seen |= frontier
    return seen


def reachable_bounded(buttons: list[Button], limit: int = 10_000) -> set[int]:
    """Unlimited presses; a press whose result needs >4 digits does nothing."""
    seen = {0}
    stack = [0]
    while stack:
        v = stack.pop()
        for press in buttons:
            nxt = press(v)
            if nxt < limit and nxt not in seen:
                seen.add(nxt)
                stack.append(nxt)
    return seen


def solve(text: str) -> tuple[int, int]:
    buttons = parse(text)
    part1 = sum(reachable_within(buttons, 3))
    part2 = sum(reachable_bounded(buttons))
    return part1, part2


if __name__ == "__main__":
    run(solve)
