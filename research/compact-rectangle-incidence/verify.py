#!/usr/bin/env python3
"""Exact finite controls for the compact rectangle incidence proof."""

from collections import Counter
from itertools import combinations, product
from math import comb


def require(condition, message):
    if not condition:
        raise ValueError(message)


def distance(left, right):
    return sum(x != y for x, y in zip(left, right, strict=True))


def binary_rank(rows, width):
    pivots = [0] * width
    rank = 0
    for row in rows:
        require(0 <= row < (1 << width), "row exceeds matrix width")
        for _ in range(width):
            if row == 0:
                break
            column = row.bit_length() - 1
            if pivots[column] == 0:
                pivots[column] = row
                rank += 1
                break
            row ^= pivots[column]
    return rank


def maximum_independent_size(words, forbidden_distance):
    size = len(words)
    require(size <= 35, "fixture exceeds the search domain")
    compatible = [
        sum(
            1 << j
            for j, other in enumerate(words)
            if i != j and distance(word, other) != forbidden_distance
        )
        for i, word in enumerate(words)
    ]
    best = 0
    stack = [((1 << size) - 1, 0)]
    # Each branch removes a candidate. Depth-first traversal parks at most size + 1 states.
    for _ in range(1 << (size + 1)):
        if not stack:
            return best
        candidates, taken = stack.pop()
        best = max(best, taken)
        if taken + candidates.bit_count() <= best:
            continue
        first = candidates & -candidates
        index = first.bit_length() - 1
        others = candidates ^ first
        stack.append((others, taken))
        stack.append((others & compatible[index], taken + 1))
    raise ValueError("independence search exhausted its node bound")


def check_sphere_masks():
    cases = ((2, 1, 1), (4, 7, 5))
    for radius, expected_rank, expected_independence in cases:
        width = 2 * radius - 1
        masks = [
            sum(1 << i for i in indices)
            for indices in combinations(range(width), radius)
        ]
        rows = []
        for left in masks:
            row = 0
            for column, right in enumerate(masks):
                meet = (left & right).bit_count()
                parity = sum(comb(meet, j) for j in range(radius // 2)) % 2
                expected = left == right or (left ^ right).bit_count() == radius
                require(parity == expected, "incorrect modular intersection selector")
                row |= parity << column
            rows.append(row)
        require(binary_rank(rows, len(masks)) == expected_rank, "sphere rank changed")

        words = [tuple((mask >> j) & 1 for j in range(width)) for mask in masks]
        require(maximum_independent_size(words, radius) == expected_independence,
                "binary sphere optimum changed")

    for radius in (2, 4, 8, 16, 32, 64, 128):
        width = 2 * radius - 1
        tail = sum(comb(width, j) for j in range(radius // 2))
        require(comb(width, radius) ** 8 >= (1 << radius) * tail**8,
                "binomial ratio missed the exponential bound")

    alphabet = range(4)
    sphere = [word for word in product(alphabet, repeat=3) if distance(word, (0, 0, 0)) == 2]
    require(maximum_independent_size(sphere, 2) == 6, "quaternary sphere optimum changed")


def cross_anchor_rectangles(words, alphabet):
    for first, second in combinations(range(3), 2):
        common = 3 - first - second
        for common_letter, left_anchor, right_anchor in product(alphabet, repeat=3):
            left = [
                word for word in words
                if word[common] == common_letter
                and word[first] == left_anchor and word[second] != right_anchor
            ]
            right = [
                word for word in words
                if word[common] == common_letter
                and word[first] != left_anchor and word[second] == right_anchor
            ]
            yield left, right


def check_cross_anchor_cover():
    alphabet = range(4)
    words = tuple(product(alphabet, repeat=3))
    edges = {(x, y) for x in words for y in words if distance(x, y) == 2}
    covered = Counter()
    left_counts = Counter()
    right_counts = Counter()
    rectangles = 0
    for left, right in cross_anchor_rectangles(words, alphabet):
        rectangles += 1
        require(bool(left and right), "empty rectangle")
        for side in (left, right):
            require(all(distance(x, y) < 2 for x, y in combinations(side, 2)),
                    "same-side Gram premise failed")
        covered.update(product(left, right))
        left_counts.update(left)
        right_counts.update(right)
    require(covered == Counter(edges), "cross anchors missed or duplicated an edge")
    require(len(edges) == 1728 and rectangles == 192, "unexpected cover size")
    require(set(left_counts.values()) == {9} and set(right_counts.values()) == {9},
            "cross-anchor incidence changed")


def binary_outer_far(difference):
    widths = [(difference >> (3 * axis) & 7).bit_count() for axis in range(3)]
    return widths.count(0) == 1 and widths.count(2) == 2


def check_outer_matrix():
    size = 1 << 9
    neighbors = [difference for difference in range(size) if binary_outer_far(difference)]
    require(len(neighbors) == 27, "incorrect number of outer neighbors")
    for x, y in combinations(neighbors, 2):
        # Every pair with a shared neighbor is an XOR translate of these pairs.
        require(any(((x ^ y) >> (3 * axis) & 7).bit_count() == 2 for axis in range(3)),
                "a nonsingleton same-side set survived")
    # Without the same-side premise, this 2-by-2 rectangle is allowed.
    left = (0, 6)
    right = (5 | (6 << 3), 3 | (6 << 3))
    require(all(binary_outer_far(x ^ y) for x, y in product(left, right)),
            "same-side premise control has a forbidden cross edge")
    require((left[0] ^ left[1]).bit_count() == 2, "premise control lost its same-side violation")

    inner_masks = (3, 5, 6)
    monomials = tuple(
        (low << (3 * first)) | (high << (3 * second))
        for first, second in combinations(range(3), 2)
        for low, high in product(inner_masks, repeat=2)
    )
    supported = {0, *neighbors}
    for difference in range(size):
        full_selector = sum(difference & mask == difference for mask in monomials) % 2
        require(full_selector == (difference in supported), "tensor expansion changed the label matrix")
    removed = monomials[0]
    mutant_selector = sum(removed & mask == removed for mask in monomials[1:]) % 2
    require(removed in supported and mutant_selector == 0, "omitted monomial control failed")

    rows = (sum(1 << (x ^ difference) for difference in supported) for x in range(size))
    require(binary_rank(rows, size) == 64, "outer label rank changed")


def check_rational_far_eigenvector():
    alphabet = range(4)
    support = tuple(product(range(2), repeat=3))
    signs = {x: (-1) ** sum(x) for x in support}
    for word in product(alphabet, repeat=3):
        image = sum(sign for x, sign in signs.items() if distance(word, x) == 2)
        require(image == 3 * signs.get(word, 0), "mean-zero Far eigenvector changed")


def main():
    check_sphere_masks()
    check_cross_anchor_cover()
    check_outer_matrix()
    check_rational_far_eigenvector()
    print(
        "PASS_COMPACT_RECTANGLE_INCIDENCE inner_edges=1728 cross_anchor_rectangles=192 "
        "inner_incidence=9 quaternary_independence=6 binary_outer_incidence=27 "
        "binary_outer_rank=64"
    )


if __name__ == "__main__":
    main()
