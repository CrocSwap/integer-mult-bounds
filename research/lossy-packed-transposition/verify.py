#!/usr/bin/env python3
"""Exact finite controls for the lossy packed transposition argument."""
from fractions import Fraction
from itertools import combinations
from math import comb


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def transpose(bits: int, column_order: tuple[int, ...]) -> int:
    return sum(
        ((bits >> source_position) & 1) << target_position
        for target_position, source_position in enumerate(column_order)
    )


def approximate(bits: int, column_order: tuple[int, ...]) -> int:
    error = (
        1
        | (2 if (bits & 3) == 0 else 0)
        | (8 if (bits & 7) == 7 else 0)
        | (16 if (bits & 1) else 0)
        | (32 if (bits & 3) == 3 else 0)
    )
    return transpose(bits, column_order) ^ error


def verify_masks() -> int:
    edges = ((0, 0), (0, 1), (1, 1), (1, 2), (2, 0), (2, 2))
    column_order = tuple(sorted(range(len(edges)), key=lambda i: (edges[i][1], edges[i][0])))
    require(column_order == (0, 4, 1, 2, 3, 5), "wrong packed column order")
    expected_counts = (64, 16, 0, 8, 32, 16)
    advantage = Fraction(1, 8)
    cutoff = (1 - advantage) / 2
    reliable_mask = sum(
        1 << position
        for position, count in enumerate(expected_counts)
        if Fraction(count, 64) <= cutoff
    )
    require(reliable_mask == 0b101110, "wrong reliable positions")
    wrong_order_rejected = False
    for bits in range(64):
        expected = transpose(bits, column_order)
        counts = [0] * 6
        for mask in range(64):
            shifted = approximate(bits ^ mask, column_order)
            error = shifted ^ transpose(mask, column_order) ^ expected
            for position in range(6):
                counts[position] += (error >> position) & 1
            wrong_order_error = shifted ^ mask ^ expected
            wrong_order_rejected |= wrong_order_error != error
        require(tuple(counts) == expected_counts, "XOR error law depends on the fixed input")

        first, second, third = (
            approximate(bits ^ mask, column_order) ^ transpose(mask, column_order)
            for mask in (0, 1, 2)
        )
        majority = (first & second) | (first & third) | (second & third)
        require((majority ^ expected) & reliable_mask == 0, "majority missed a reliable bit")
        require((majority ^ expected) & 1 == 1, "always-wrong bit was silently counted")
        require((majority ^ expected ^ 1) & 1 == 0, "fixed output correction failed")

    require(wrong_order_rejected, "fixture did not distinguish the mask packing orders")
    error = Fraction(sum(expected_counts), 64 * len(edges))
    require(error <= Fraction(1, 2) - advantage, "fixture lacks its claimed advantage")
    return 64 * 64


def verify_binomial_bounds() -> int:
    checked = 0
    for advantage in (Fraction(1, 16), Fraction(1, 8), Fraction(1, 4), Fraction(1, 2)):
        error = (1 - advantage) / 2
        for repeats in (1, 3, 9, 17, 33, 65):
            tail = sum(
                comb(repeats, j) * error**j * (1 - error) ** (repeats - j)
                for j in range(repeats // 2 + 1, repeats + 1)
            )
            require(tail <= 1 / (repeats * advantage**2), "majority tail exceeds Chebyshev")
            checked += 1

    for size in range(19, 513):
        volume = sum(comb(size, j) for j in range(size // 128 + 1))
        require(volume**128 <= 1 << (9 * size), "Hamming ball exceeds its entropy bound")
        require((2 * volume)**8 <= 1 << size, "correction misses the exact-success density")
        checked += 1
    return checked


def variance(values: tuple[Fraction, ...]) -> Fraction:
    mean = sum(values, Fraction(0)) / len(values)
    return sum((value - mean) ** 2 for value in values) / len(values)


def verify_geometry() -> int:
    edges = tuple((row, (row + offset) % 4) for row in range(4) for offset in range(2))
    checked = 0
    for points in ((0, 0, 0, 8, 0, 0, 0, 0), (0, 2, 4, 6, 9, 1, 1, 3)):
        distances = tuple(
            tuple(Fraction(abs(source - target)) for source in points)
            for target in points
        )
        means = tuple(sum(column) / len(points) for column in distances)
        mean = sum(means) / len(points)
        point_variance = max(variance(distances[column + 4]) for column in range(4))
        mean_variance = variance(means)
        first = {(r, c): (distances[c + 4][r] - means[c + 4]) ** 2 for r, c in edges}
        second = {(r, c): (means[c + 4] - mean) ** 2 for r, c in edges}
        for size in range(1, len(edges) + 1):
            for subset in combinations(edges, size):
                first_mass = sum(first[edge] for edge in subset)
                second_mass = sum(second[edge] for edge in subset)
                require(first_mass <= 4 * len(points) * point_variance, "row variance overcharge")
                require(second_mass <= 2 * len(points) * mean_variance, "column multiplicity overcharge")
                checked += 1

        if points[3] == 8:
            concentrated = sum(first[edge] for edge in edges if edge[0] == 3) / 2
            full_edge_average = sum(first.values()) / len(edges)
            require(
                concentrated == 49 and full_edge_average == 13 and point_variance == 7,
                "fixture did not expose the density loss on selected edges",
            )
    return checked


if __name__ == "__main__":
    xor_cases = verify_masks()
    bounds = verify_binomial_bounds()
    subsets = verify_geometry()
    print(f"PASS_LOSSY_PACKED_TRANSPOSITION xor_cases={xor_cases} bounds={bounds} subsets={subsets}")
