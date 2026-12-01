#!/usr/bin/env python3
"""Exact finite controls for the two Walsh obstructions."""

from fractions import Fraction
from itertools import combinations, permutations
from random import Random


def require(condition, label):
    if not condition:
        raise SystemExit(f"FAIL_OCCUPIED_FOURIER_WALSH_DEPTH: {label}")


def walsh_sign(row, column, mask):
    if (row ^ column) & ~mask:
        return 0
    return 1 - 2 * ((row & column & mask).bit_count() % 2)


def squared_numerators(size, input_mask, output_mask, routing, phases):
    """The common denominator is the product of the two fibre sizes."""
    squares = [[0] * size for _ in range(size)]
    for row in range(size):
        for column in range(size):
            real = imaginary = 0
            for source, destination in enumerate(routing):
                sign = walsh_sign(row, destination, output_mask)
                sign *= walsh_sign(source, column, input_mask)
                phase_real, phase_imaginary = phases[source]
                real += sign * phase_real
                imaginary += sign * phase_imaginary
            squares[row][column] = real * real + imaginary * imaginary
    return squares


def fibre_mass_matches(squares, input_mask, output_mask, routing):
    size = len(routing)
    input_width = 1 << input_mask.bit_count()
    output_width = 1 << output_mask.bit_count()
    column_fibres = {index & ~input_mask for index in range(size)}
    row_fibres = {index & ~output_mask for index in range(size)}
    for incoming in column_fibres:
        columns = [index for index in range(size) if index & ~input_mask == incoming]
        for outgoing in row_fibres:
            rows = [index for index in range(size) if index & ~output_mask == outgoing]
            matches = sum(routing[column] in rows for column in columns)
            for column in columns:
                if sum(squares[row][column] for row in rows) != matches * output_width:
                    return False
            for row in rows:
                if sum(squares[row][column] for column in columns) != matches * input_width:
                    return False
    return True


def check_fibre_mass():
    phase_cycle = ((1, 0), (0, 1), (-1, 0), (0, -1))
    checked = 0
    for routing in permutations(range(4)):
        for input_mask in range(4):
            for output_mask in range(4):
                squares = squared_numerators(4, input_mask, output_mask, routing, phase_cycle)
                require(
                    fibre_mass_matches(squares, input_mask, output_mask, routing),
                    "four-record block mass",
                )
                checked += 1

    rng = Random(154)
    for size in (8, 16):
        for _ in range(16):
            routing = list(range(size))
            rng.shuffle(routing)
            phases = tuple(rng.choice(phase_cycle) for _ in range(size))
            input_mask, output_mask = rng.randrange(size), rng.randrange(size)
            squares = squared_numerators(size, input_mask, output_mask, routing, phases)
            require(fibre_mass_matches(squares, input_mask, output_mask, routing), "block mass")
            squares[0][0] += 1
            require(not fibre_mass_matches(squares, input_mask, output_mask, routing), "mass fault")
            checked += 1
    return checked


def check_modulus_gaps():
    checked = 0
    for ambient in (4, 8, 16, 32, 64, 128):
        for axis in range(3, ambient, 2):
            epsilon = Fraction(1, 64 * axis**2 * ambient**4)
            gap = Fraction(1, 2 * axis * ambient**2)
            require(gap > epsilon and (gap - epsilon)**2 > 2 * epsilon, "anchor error")
            for bits in range(ambient.bit_length()):
                width = 1 << bits
                require(2 * epsilon < Fraction(1, axis * width), "split mass gap")
                for numerator in range(width + 1):
                    require(width**2 != axis * numerator**2, "dyadic modulus collision")
                    checked += 1
    return checked


def triangle_defect(points, prime):
    (first, row), (second, column), (third, spare) = points
    return ((second - first) * (spare - row) - (third - first) * (column - row)) % prime


def pairing_exponent(pair, prime):
    (first, row), (second, column) = pair
    return ((first - second) * (column - row)) % prime


def check_prime_identities():
    affine_checks = 0
    for prime in (3, 5, 7):
        delta = Fraction(1, 10 * prime)
        require(2 * ((1 + delta)**4 - 1) < Fraction(4, prime), "four-product error")
        for image in permutations(range(prime)):
            points = tuple(enumerate(image))
            passes_triangles = not any(
                triangle_defect(triple, prime) for triple in combinations(points, 3)
            )
            affine = all(value == (image[0] + index * (image[1] - image[0])) % prime
                         for index, value in points)
            require(passes_triangles == affine, "affine matching")
            affine_checks += 1

    quadruples = 0
    for prime in (5, 7, 11, 13, 17, 19):
        for a, b, c, d in combinations(range(prime), 4):
            pairings = (((a, b), (c, d)), ((a, c), (b, d)), ((a, d), (b, c)))
            require(
                any(((left - right)**2 - (other_left - other_right)**2) % prime
                    for (left, right), (other_left, other_right) in pairings),
                "four-label parallelogram",
            )
            quadruples += 1
    return affine_checks, quadruples


def compression_defects(rows, columns):
    prime = len(rows)
    defects = set()
    for shift in {row ^ column for row in rows for column in columns}:
        overlap = {row: (i, j) for i, row in enumerate(rows)
                   for j, column in enumerate(columns) if row ^ column == shift}
        if any(triangle_defect(triple, prime) for triple in combinations(overlap.values(), 3)):
            defects.add("triangle")
        pair_exponents = {}
        for first, second in combinations(overlap, 2):
            pair_sum = first ^ second
            exponent = pairing_exponent((overlap[first], overlap[second]), prime)
            if pair_exponents.setdefault(pair_sum, exponent) != exponent:
                defects.add("pair")
    return defects


def check_embeddings():
    # The powers of two and zero have distinct XOR sums for distinct pairs.
    rows = (0, 1, 2, 4, 8)
    columns = tuple(rows[(3 * index + 1) % 5] ^ 3 for index in range(5))
    require(not compression_defects(rows, columns), "reindexed Sidon control")
    changed = (columns[1], columns[0], *columns[2:])
    require("triangle" in compression_defects(rows, changed), "non-affine reindexing")
    four_cube_points = (0, 1, 2, 3, 4)
    require("pair" in compression_defects(four_cube_points, four_cube_points), "XOR collision")

    # Exact chirp compression over F_11, which has a primitive fifth root 3.
    modulus, root = 11, 3
    shift = 3
    inverse_two = pow(2, -1, 5)
    kernel = {shift: 1}
    for left, right in combinations(range(5), 2):
        key = rows[left] ^ rows[right] ^ shift
        require(key not in kernel, "positive kernel representation")
        kernel[key] = pow(root, (-inverse_two * (left - right)**2) % 5, modulus)
    for i, row in enumerate(rows):
        for j, column in enumerate(columns):
            matched = (3 * j + 1) % 5
            chirp = pow(root, (inverse_two * (i**2 + matched**2) - i) % 5, modulus)
            obtained = chirp * kernel[row ^ column] % modulus
            require(obtained == pow(root, 3 * i * j, modulus), "chirp compression")


def main():
    mass_checks = check_fibre_mass()
    gaps = check_modulus_gaps()
    matchings, quadruples = check_prime_identities()
    check_embeddings()
    print("PASS_OCCUPIED_FOURIER_WALSH_DEPTH")
    print(f"fibre mass layouts {mass_checks}, modulus controls {gaps}, "
          f"affine matchings {matchings}, label quadruples {quadruples}")


if __name__ == "__main__":
    main()
