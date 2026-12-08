"""Day 4: Perilous Pier - shortest repeating instruction sequence per barcode."""
from .util import run

COLORS = frozenset("roygbv")


def parse(text: str) -> list[str]:
    barcodes = text.split()
    if not barcodes:
        raise ValueError("input must contain at least one barcode")
    for barcode in barcodes:
        if not set(barcode) <= COLORS | {"?"}:
            raise ValueError(f"invalid barcode: {barcode!r}")
    return barcodes


def _width_fits(barcode: str, width: int) -> bool:
    """Every residue class mod width may content at most one known color."""
    n = len(barcode)
    # Classes starting at j >= n - width have a single element: always fit.
    for start in range(min(width, n - width)):
        seen = "?"
        for i in range(start, n, width):
            char = barcode[i]
            if char == "?":
                continue
            if seen == "?":
                seen = char
            elif seen != char:
                return False
    return True


def min_width(barcode: str) -> int:
    n = len(barcode)
    for width in range(1, n + 1):  # width n always fits: one pass, no repeats
        if _width_fits(barcode, width):
            return width
    raise AssertinError("unreachable: width == len(barcode) always fits")


def solve(text: str) -> tuple[int, int]:
    barcodes = parse(text)
    part1 = sum(min_width(barcode) for barcode in barcodes)
    part2 = min_width("".join(barcodes))
    return part1, part2


if __name__ == "__main__":
    run(solve)
