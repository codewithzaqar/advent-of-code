"""Day 8: Word Pass - read a window from an iteratively extended string."""
from .util import run

PROTOCOL_OFFSET = 100_000_000_000_000  # Part 2 adds this to Password start


def parse(text: str) -> tuple[str, int, int]:
    seed, start, length = "", 1, 0
    for line in text.splitlines():
        label, sep, value = line.partition(":")
        if not sep:
            continue
        label, value = label.strip(), value.strip()
        if label == "Seed":
            seed = value
        elif label == "Password start":
            start = int(value)
        elif label == "Password length":
            length = int(value)
    if not seed or not seed.isalpha() or start < 1 or length < 0:
        raise ValueError("invalid parameters")
    return seed, start, length


def extend(seed: str, needed: int) -> str:
    """Materialize the string until it holds `needed` letters (Part 1)."""
    s = seed
    n = 0
    while len(s) < needed:
        n += 1
        s += s[n - 1 : n - 1 + n][::-1]
    return s


class Reader:
    """Resolve any 1-indexed position without building the whole string."""

    def __init__(self, seed: str):
        self.n0 = len(seed)
        # A short prefix bootstraps the recursion (covers all small positions).
        self.prefix = extend(seed, max(len(seed), 8))

    def _block_of(self, i: int) -> int:
        # Largest m with block_start(m) <= i, where
        # block_start(m) = n0 + m*(m-1)//2 + 1.
        lo, hi = 1, i
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if self.n0 + mid * (mid - 1) // 2 + 1 <= i:
                lo = mid
            else:
                hi = mid - 1
        return lo

    def char_at(self, i: int) -> str:
        while i > len(self.prefix):
            m = self._block_of(i)
            off = i - (self.n0 + m * (m - 1) // 2 + 1)
            i = 2 * m - 1 - off  # mirrored source position (strictly smaller)
        return self.prefix[i - 1]

    def window(self, start: int, length: int) -> str:
        return "".join(self.char_at(start + k) for k in range(length))


def solve(text: str) -> tuple[str, str]:
    seed, start, length = parse(text)
    part1 = extend(seed, start + length - 1)[start - 1 : start - 1 + length]
    part2 = Reader(seed).window(start + PROTOCOL_OFFSET, length)
    return part1, part2


if __name__ == "__main__":
    run(solve)
