#!/usr/bin/env python3
"""Check the fixed-dividend reduction and its finite controls. Apache-2.0."""

from itertools import product
from random import Random


def require(condition, message):
    if not condition:
        raise ValueError(message)


def divisor_bits(n, gap, x, odd):
    mask = (1 << n) - 1
    high = format(mask ^ x, f"0{n}b")
    low = format(mask ^ (odd - 1), f"0{n}b")
    return "0" * (2 * n + 1) + "1" * n + high + "1" * (n + gap) + low


def check_case(n, gap, x, y):
    size = 1 << n
    reflected = y >= size // 2
    folded = size - 1 - y if reflected else y
    odd = 2 * folded + 1
    width = 6 * n + 1 + gap
    divisor_word = divisor_bits(n, gap, x, odd)
    divisor = int(divisor_word, 2)
    low_base = 1 << (2 * n)
    spacer_base = low_base << gap
    top_base = low_base * spacer_base
    dividend = 1 << (width - 1)
    case = (n, gap, x, y)

    require(len(divisor_word) == width, ("padded width", case))
    require(divisor.bit_length() == 4 * n + gap, ("divisor width", case))
    require(divisor & 1 == 1, ("odd divisor", case))
    require(divisor == top_base - spacer_base * x - odd, ("divisor fields", case))

    quotient, remainder = divmod(dividend, divisor)
    require(quotient == low_base + x, ("known quotient", case))
    require(remainder == spacer_base * x**2 + low_base * odd + x * odd,
            ("remainder identity", case))
    low_word = remainder % low_base
    require(low_word == x * odd, ("reverse multiplication", case))
    require(low_word >= x and (low_word - x) % 2 == 0, ("exact half", case))
    half = (low_word - x) // 2
    recovered = (x << n) - x - half if reflected else half
    require(recovered == x * y, ("full product", case))


def check_products():
    count = 0
    for n in range(1, 8):
        for gap, x, y in product(range(6), range(1 << n), range(1 << n)):
            check_case(n, gap, x, y)
            count += 1

    rng = Random(8100)
    for n in (8, 16, 31, 32, 63, 64, 127, 128, 256, 512):
        size = 1 << n
        edges = (0, 1, size // 2 - 1, size // 2, size - 2, size - 1)
        for gap in range(6):
            for x, y in product(edges, repeat=2):
                check_case(n, gap, x, y)
                count += 1
            for _ in range(64):
                check_case(n, gap, rng.randrange(size), rng.randrange(size))
                count += 1
    return count


def check_attempts():
    for n in (2, 3, 4, 7, 8, 15, 16, 31, 32, 63, 64, 127, 128, 257):
        dense = (1 << n) - 1
        result = 0
        visits = 0
        for index in range(n):
            if dense & (1 << index):
                result += dense << index
                visits += 2 * n
        require(result == dense**2 and visits == 2 * n**2, ("sparse fold", n))

        stride = n.bit_length()
        packed = sum(1 << (stride * index) for index in range(n))
        output = packed**2
        require(output.bit_length() == (2 * n - 2) * stride + 1,
                ("packed width", n))
        mask = (1 << stride) - 1
        for index in range(2 * n - 1):
            coefficient = min(index + 1, 2 * n - 1 - index)
            require((output >> (stride * index)) & mask == coefficient,
                    ("packed coefficient", n, index))

        short_stride = stride - 1
        short_packed = sum(1 << (short_stride * index) for index in range(n))
        short_mask = (1 << short_stride) - 1
        middle = (short_packed**2 >> (short_stride * (n - 1))) & short_mask
        require(middle != n, ("carry control", n))


def check_broken_layouts():
    # Width two, x=y=3. Without reflection the claimed quotient is too low.
    low_base, spacer_base, x, unfolded = 16, 16, 3, 7
    top_base = low_base * spacer_base
    divisor = top_base - spacer_base * x - unfolded
    quotient, _ = divmod(low_base * top_base, divisor)
    require(quotient == 20 and low_base + x == 19, "unreflected guard control")

    # Move the x field one bit down. Its square contaminates the low word.
    low_base, spacer_base, x, odd = 16, 8, 1, 1
    top_base = low_base * spacer_base
    divisor = top_base - spacer_base * x - odd
    quotient, remainder = divmod(low_base * top_base, divisor)
    require(quotient == low_base + x and remainder % low_base == 9,
            "overlapping square control")


def main():
    count = check_products()
    check_attempts()
    check_broken_layouts()
    require(count == 137064, ("case count", count))
    print(f"PASS {count} fixed-dividend cases across all six length classes")
    print("PASS sparse-fold and carry-separated packing costs and guard controls")


if __name__ == "__main__":
    main()
