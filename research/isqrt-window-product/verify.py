#!/usr/bin/env python3
"""Replay the product projection, exact root boundary, and window shift."""

from fractions import Fraction
from math import ceil, isqrt
from random import Random


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def radicand(width: int, x: int, y: int) -> int:
    return (
        (1 << (24 * width))
        | (x << (19 * width + 1))
        | (y << (17 * width + 1))
        | (1 << (12 * width))
    )


def decode(width: int, x: int, suffix: int) -> int:
    mask = (1 << (2 * width)) - 1
    parity_bit = (x & 1) << (2 * width - 1)
    return ((-suffix) & mask) ^ parity_bit


def check_pair(width: int, x: int, y: int) -> None:
    prefix = 1 << (12 * width)
    base = 1 << (2 * width)
    scale = 1 << (5 * width)
    z = base * x + y
    correction = base * x * x // 2 + x * y
    candidate = prefix + scale * z - correction
    encoded = radicand(width, x, y)
    require(
        encoded == prefix * prefix + 2 * prefix * scale * z + prefix,
        "radicand does not match the polynomial",
    )
    require(encoded.bit_length() == 24 * width + 1, "wrong radicand width")
    require(
        0 < encoded - candidate * candidate < 2 * prefix,
        "root rounding inequalities failed",
    )
    actual = isqrt(encoded)
    require(actual == candidate, "wrong floor square root")
    suffix = actual & (base - 1)
    require(decode(width, x, suffix) == x * y, "wrong product")


def check_window(width: int, length: int, offset: int, end: int) -> None:
    x = (1 << width) - 1
    y = (1 << (width - 1)) + (width > 1)
    require(0 <= offset < end <= (length + 1) // 2, "invalid window bounds")
    size = end - offset
    shifted = radicand(width, x, y) << (2 * offset)
    require(
        shifted.bit_length() <= length and size >= 2 * width,
        "radicand or output window exceeds its field",
    )
    window = (isqrt(shifted) >> offset) & ((1 << size) - 1)
    suffix = window & ((1 << (2 * width)) - 1)
    require(decode(width, x, suffix) == x * y, "wrong shifted product")


def check_windows() -> int:
    cases = 0
    windows = (
        (Fraction(0), Fraction(1, 12)),
        (Fraction(1, 10), Fraction(1, 5)),
        (Fraction(2, 5), Fraction(1, 2)),
        (Fraction(31, 64), Fraction(1, 2)),
    )
    for lower, upper in windows:
        dilation = max(ceil(25 / (1 - 2 * lower)), ceil(3 / (upper - lower)))
        for width in (1, 2, 7):
            for remainder in range(dilation):
                length = dilation * width + remainder
                check_window(width, length, int(lower * length), int(upper * length))
                cases += 1

    # A one-eighth-width window alternates between an interior and top position.
    dilation = 13 * 8
    for width in (1, 2, 7):
        for remainder in range(dilation):
            length = dilation * width + remainder
            size = (length + 7) // 8
            end = (length + 1) // 2 if length % 2 else length // 7 + size
            check_window(width, length, end - size, end)
            cases += 1
    return cases


def check_controls() -> None:
    without_rounding_bit = radicand(1, 0, 1) ^ (1 << 12)
    require(decode(1, 0, isqrt(without_rounding_bit) & 3) != 0,
            "omitting the rounding bit did not fail")
    odd_x_root = isqrt(radicand(1, 1, 0)) & 3
    require((-odd_x_root) & 3 != 0, "omitting the parity correction did not fail")
    odd_shift_root = isqrt(radicand(1, 0, 0) << 3)
    require(decode(1, 0, (odd_shift_root >> 1) & 3) != 0,
            "odd radicand shift did not fail")


def main() -> None:
    exhaustive = 0
    for width in range(1, 9):
        limit = 1 << width
        for x in range(limit):
            for y in range(limit):
                check_pair(width, x, y)
                exhaustive += 1
    random = Random(8100)
    larger = 0
    for width in (32, 257, 1024):
        maximum = (1 << width) - 1
        for x, y in ((0, maximum), (maximum, 0), (maximum, maximum)):
            check_pair(width, x, y)
            larger += 1
        for _ in range(32):
            check_pair(width, random.getrandbits(width), random.getrandbits(width))
            larger += 1
    windows = check_windows()
    check_controls()
    print(f"PASS_ISQRT_WINDOW_PRODUCT exhaustive={exhaustive} larger={larger} "
          f"windows={windows} rejection_controls=3")


if __name__ == "__main__":
    main()
