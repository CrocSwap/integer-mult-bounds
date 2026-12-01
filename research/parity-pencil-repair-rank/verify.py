#!/usr/bin/env python3
"""Exact finite controls for the parity predictor's repair-rank bound."""

from itertools import product
from math import comb


def character(mask, word):
    return (-1) ** ((mask & word).bit_count() % 2)


def character_family(width, degree):
    diameter = width - degree - 1
    radius = diameter // 2
    if diameter % 2 == 0:
        return [mask for mask in range(1 << width) if mask.bit_count() <= radius]
    low_bits = (1 << (width - 1)) - 1
    return [
        mask for mask in range(1 << width)
        if (mask & low_bits).bit_count() <= radius
    ]


def centered_counts(width):
    counts = [1]
    for weight in range(width):
        counts.append(counts[-1] * (width - weight) // (weight + 1))
    return sorted(counts, reverse=True)


def check_character_families():
    for width in range(1, 9):
        counts = centered_counts(width - 1)
        for degree in range(width):
            family = character_family(width, degree)
            assert len(family) == sum(counts[degree:]), (width, degree)
            assert all(
                (a ^ b).bit_count() + degree < width
                for a in family for b in family
            ), (width, degree)


def check_scalar_predictors():
    cases = ((3, 0, 3), (3, 1, 5), (3, 2, 3), (4, 1, 5), (4, 2, 3))
    for width, degree, prime in cases:
        words = range(1 << width)
        coefficients = [mask for mask in words if mask.bit_count() <= degree]
        values = [[character(mask, word) for mask in coefficients] for word in words]
        target = [character((1 << width) - 1, word) for word in words]
        floor = len(character_family(width, degree))
        for scalars in product(range(prime), repeat=len(coefficients)):
            errors = sum(
                (sum(a * b for a, b in zip(row, scalars, strict=True)) - sign) % prime != 0
                for row, sign in zip(values, target, strict=True)
            )
            assert errors >= floor, (width, degree, prime, scalars, errors)


def pencil_product(word, width):
    x = [character(1 << bit, word) for bit in range(width)]
    # Product of two affine 2-by-2 pencils. Both have off-diagonal entries.
    a, b, c, d = 1 + x[0], x[1], x[-1], 2
    e, f, g, h = x[width // 2], 1, x[0] - x[-1], 1 + x[1]
    return a * e + b * g, a * f + b * h, c * e + d * g, c * f + d * h


def rank_two_by_two(entries, prime):
    a, b, c, d = entries
    if (a * d - b * c) % prime:
        return 2
    return int(any(entry % prime for entry in entries))


def moment_block(residuals, a, b):
    return tuple(
        sum(character(a ^ b, word) * residual[entry] for word, residual in enumerate(residuals))
        for entry in range(4)
    )


def check_matrix_moments():
    identity = (1, 0, 0, 1)
    degree = 2
    for width in (4, 5, 6):
        words = range(1 << width)
        family = character_family(width, degree)
        residuals = [
            tuple(
                i - character((1 << width) - 1, word) * value
                for i, value in zip(identity, pencil_product(word, width), strict=True)
            ) for word in words
        ]
        for a, b in product(family, repeat=2):
            block = moment_block(residuals, a, b)
            assert block == tuple(len(words) * i * (a == b) for i in identity), (a, b, block)
        for prime in (3, 5, 11):
            total_rank = sum(rank_two_by_two(entries, prime) for entries in residuals)
            assert total_rank >= 2 * len(family), (width, prime, total_rank)
    # A full-degree parity pencil has zero residual. It cannot satisfy the degree-2 bound.
    width = 4
    parity_residuals = []
    for word in range(1 << width):
        parity = character((1 << width) - 1, word)
        parity_pencil = tuple(parity * i for i in identity)
        parity_residuals.append(
            tuple(i - parity * value for i, value in zip(identity, parity_pencil, strict=True))
        )
    assert moment_block(parity_residuals, 0, 0) == (0, 0, 0, 0)
    total_rank = sum(rank_two_by_two(entries, 3) for entries in parity_residuals)
    assert total_rank < 2 * len(character_family(width, degree))


def check_budget_brackets():
    brackets = ((15, 13, 13), (63, 36, 36), (255, 86, 87), (1023, 196, 198), (4095, 432, 438))
    for width, lower, upper in brackets:
        limit = 2 ** width
        divisor = 2 * width ** 3
        counts = centered_counts(width - 1)
        assert divisor * sum(counts[lower - 1:]) > limit >= divisor * sum(counts[lower:])

        # Compute the upper bracket through the actual contiguous window instead.
        for degree in (upper - 1, upper):
            low = (width - degree) // 2
            covered = sum(comb(width, weight) for weight in range(low, low + degree + 1))
            within_budget = divisor * (limit - covered) <= limit
            assert within_budget == (degree == upper), (width, degree)
        print(f"m={width} predictor_degree=[{lower}, {upper}]")


def main():
    check_character_families()
    check_scalar_predictors()
    check_matrix_moments()
    check_budget_brackets()
    print("PASS: parity character families, odd-field predictors, matrix moments and degree brackets")


if __name__ == "__main__":
    main()
