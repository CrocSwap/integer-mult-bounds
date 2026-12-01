#!/usr/bin/env python3
"""Exact finite checks of the rectangle, predictor and CRT witnesses."""

from collections import Counter
from fractions import Fraction
from itertools import product
from math import comb, isqrt, prod


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def inner_suffix_sizes(distance: int, bits: int) -> tuple[int, ...]:
    """Enumerate neighbors of the zero word and group by rectangle code."""
    alphabet = 1 << bits
    length = 2 * distance - 1
    require(alphabet**length <= 16_384, "inner fixture exceeds its enumeration cap")
    grouped = Counter()
    for destination in product(range(alphabet), repeat=length):
        support = tuple(i for i, letter in enumerate(destination) if letter)
        if len(support) != distance:
            continue
        anchor, *other = support
        prefixes = tuple(destination[i].bit_length() for i in other)
        grouped[support, destination[anchor], prefixes] += 1
    require(
        sum(grouped.values()) == comb(length, distance) * (alphabet - 1)**distance,
        "inner Hamming sphere is incomplete",
    )
    for (_, _, prefixes), size in grouped.items():
        require(size == 1 << sum(prefix - 1 for prefix in prefixes), "incorrect free suffix")
    return tuple(grouped.values())


def check_weighted_rectangles() -> int:
    fixtures = ((2, 1), (2, 2), (2, 3), (4, 1), (4, 2))
    for distance, bits in fixtures:
        alphabet = 1 << bits
        supports = comb(2 * distance - 1, distance)
        sizes = inner_suffix_sizes(distance, bits)
        predicted = (
            supports**(distance + 1)
            * (alphabet - 1)**distance
            * bits**(distance * (distance - 1))
            * (1 + 2 * distance * (Fraction(alphabet - 1, bits)**(distance - 1) - 1))
        )
        # A choice of one inner rectangle in each changed outer position
        # contributes one cross coordinate plus its independent stars.
        total = supports * (
            len(sizes)**distance
            + 2 * distance * sum(size - 1 for size in sizes) * len(sizes)**(distance - 1)
        )
        require(total == predicted, "wrong weighted endpoint count")
        if distance == 2:
            direct = supports * sum(
                1 + 2 * (left - 1) + 2 * (right - 1)
                for left, right in product(sizes, repeat=2)
            )
            require(direct == predicted, "outer product enumeration differs")
            if bits > 1:
                missing_cross = direct - supports * len(sizes)**distance
                require(missing_cross != predicted, "omitted-cross control was not detected")
    return len(fixtures)


def cut_degrees(
    alphabet: int,
    cuts: tuple[tuple[tuple[int, ...], tuple[int, ...]], ...],
) -> tuple[Fraction, Fraction]:
    edges = Counter((x, y) for left, right in cuts for x, y in product(left, right))
    target = Counter((x, y) for x, y in product(range(alphabet), repeat=2) if x != y)
    require(edges == target, "incomplete or duplicated distinct-letter partition")
    source = [sum(x in left for left, _ in cuts) for x in range(alphabet)]
    destination = [sum(x in right for _, right in cuts) for x in range(alphabet)]
    require(
        sum(Fraction(1, comb(a + b, a)) for a, b in zip(source, destination, strict=True)) <= 1,
        "set-pairs inequality failed",
    )
    return Fraction(sum(source), alphabet), Fraction(sum(destination), alphabet)


def check_asymmetric_cuts() -> int:
    alphabet = 8
    letters = tuple(range(alphabet))
    stars = tuple(((x,), tuple(y for y in letters if y != x)) for x in letters)
    inverse = tuple((right, left) for left, right in stars)
    source, destination = cut_degrees(alphabet, stars)
    reverse_source, reverse_destination = cut_degrees(alphabet, inverse)
    require((source, destination) == (1, 7), "source star degrees differ")
    count = source * reverse_source + destination * reverse_destination
    require(count == 14, "asymmetric product loses an endpoint side")
    try:
        cut_degrees(alphabet, stars[:-1])
    except ValueError:
        return 2
    raise ValueError("missing-cut control was not detected")


def check_predictor_degree() -> int:
    cases = (4096, 4097, 8191, 16_384)
    for queries in cases:
        ceil_root = isqrt(queries - 1) + 1
        window = 1 << (10 * ceil_root).bit_length()
        degree = window - 1
        offset = queries - degree // 2
        require(100 * queries <= degree**2 <= queries**2, "invalid degree window")
        for start in range(window):
            coefficient = 0
            for size in range(window):
                # Parity of binom(window-1,size) is one by the binary subset test.
                if size & degree == size:
                    exponent = offset + ((start + size - offset) % window)
                    coefficient ^= (1, 2, 3)[exponent % 3]
            require(coefficient != 0, "vanishing top coefficient")
    # If C and C^2 have identical coefficients, their two affine slopes cancel.
    times_omega = (0, 2, 3, 1)
    times_omega_squared = (0, 3, 1, 2)
    for first, second in product(range(4), repeat=2):
        at_one = times_omega[first] ^ times_omega_squared[second]
        at_two = times_omega_squared[first] ^ times_omega[second]
        require(at_one ^ at_two == first ^ second, "wrong characteristic-two swap slope")
    at_zero = 1 ^ 1
    at_one = times_omega[1] ^ times_omega_squared[1]
    require(at_zero != at_one, "key zero would hide the scalar-only stage control")
    complete_period = 1 ^ 2 ^ 3
    require(complete_period == 0, "period-divisible-by-three control has nonzero sum")
    return len(cases)


def check_crt_widths() -> int:
    axes = (3, 5, 7, 11, 13, 17)
    for i in range(len(axes) // 2, len(axes)):
        axis = axes[i]
        rotation = pow(prod(axes[:i]), -1, axis)
        require(0 < rotation < axis, "mixed-radix rank one gives an identity rotation")
        padded = 1 << (axis - 1).bit_length()
        moved = tuple((x + rotation) % axis if x < axis else x for x in range(padded))
        require(len(set(moved)) == padded and moved[0] != 0, "wrong occupied CRT permutation")
    exponents = (32, 48, 64, 256, 4096)
    for exponent in exponents:
        address_width = 1 << exponent
        short_width = 20 * exponent
        guard = 2048 * (exponent + 1)
        full_axes = address_width // short_width
        batch = address_width // (64 * guard)
        require(full_axes // 2 - 1 >= batch > 0, "no full first right batch")
        stages = 2 * short_width - 1
        active = (batch + stages - 1) // stages
        require(10_240 * exponent * guard * active >= address_width, "no wide guarded call")
    return len(exponents)


def main() -> None:
    rectangles = check_weighted_rectangles()
    cuts = check_asymmetric_cuts()
    degrees = check_predictor_degree()
    crt = check_crt_widths()
    print(f"PASS_COMPACT_INTERCHANGE_ARITY_FLOOR rectangles={rectangles} cuts={cuts} degrees={degrees} crt={crt}")


if __name__ == "__main__":
    main()
