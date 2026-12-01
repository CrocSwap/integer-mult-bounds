#!/usr/bin/env python3
"""Check the sibling width formula and separate product encoders."""

from itertools import product
from random import Random


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def dot(left, right):
    return sum(x * y for x, y in zip(left, right, strict=True))


def sibling_matrix(left, right, weights):
    """Each input generator is a vector of sibling operands."""
    weighted_left = [tuple(w * x for w, x in zip(weights, row, strict=True))
                     for row in left]
    return [[dot(row, column) for column in right] for row in weighted_left]


def common_generators(siblings, shared):
    return [(1,) * siblings] + [
        tuple((1 << shared) if i == j else 0 for j in range(siblings))
        for i in range(1, siblings)
    ]


def product_factors(matrix, bits):
    """Eliminate least-valuation pivots and keep each separate encoder."""
    modulus = 1 << bits
    residual = [[x % modulus for x in row] for row in matrix]
    factors = []
    for _ in range(min(len(matrix), len(matrix[0]))):
        candidates = [(x & -x, i, j) for i, row in enumerate(residual)
                      for j, x in enumerate(row) if x]
        if not candidates:
            break
        scale, i, j = min(candidates)
        width = bits - (scale.bit_length() - 1)
        word_modulus = 1 << width
        inverse = pow(residual[i][j] // scale, -1, word_modulus)
        left = tuple((row[j] // scale * inverse) % word_modulus for row in residual)
        right = tuple(x // scale for x in residual[i])
        factors.append((width, left, right))
        residual = [[(x - scale * left[r] * right[c]) % modulus
                     for c, x in enumerate(row)] for r, row in enumerate(residual)]
        require(not any(residual[i]) and not any(row[j] for row in residual),
                "pivot row and column must clear")
    require(not any(any(row) for row in residual), "elimination must finish")
    return factors


def run_products(factors, left, right, bits, carry=0):
    total = carry
    for width, encode_left, encode_right in factors:
        mask = (1 << width) - 1
        low_product = (dot(encode_left, left) * dot(encode_right, right)) & mask
        total += low_product << (bits - width)
    return total % (1 << bits)


def widths(factors):
    return tuple(width for width, _, _ in factors)


def image_widths(matrix, bits):
    """Independent oracle using cardinalities of successive doubled images."""
    modulus = 1 << bits
    image = {tuple(0 for _ in matrix)}
    for column in zip(*matrix, strict=True):
        image = {tuple((x + t * y) % modulus
                       for x, y in zip(value, column, strict=True))
                 for value in image for t in range(modulus)}
    counts = []
    for _ in range(bits):
        doubled = {tuple(2 * x % modulus for x in value) for value in image}
        ratio, remainder = divmod(len(image), len(doubled))
        require(not remainder and ratio & (ratio - 1) == 0, "nonbinary image quotient")
        counts.append(ratio.bit_length() - 1)
        image = doubled
    return tuple(sum(count > slot for count in counts) for slot in range(counts[0]))


def check_common():
    cases = 0
    for bits in range(1, 9):
        for siblings in range(2, 11):
            for a, b in product(range(bits + 1), repeat=2):
                matrix = sibling_matrix(common_generators(siblings, a),
                                        common_generators(siblings, b),
                                        (1,) * siblings)
                first = min(a, b, (siblings & -siblings).bit_length() - 1)
                valuations = (first, a + b - first) + (a + b,) * (siblings - 2)
                expected = tuple(bits - e for e in valuations if e < bits)
                require(widths(product_factors(matrix, bits)) == expected,
                        ("common profile", bits, siblings, a, b, expected))
                cases += 1
    return cases


def check_small_images(random):
    cases = 0
    for bits, rows, columns in product(range(1, 4), repeat=3):
        for _ in range(12):
            # Scaling some complete columns exercises nonunit pivots as well.
            scales = [1 << random.randrange(bits + 1) for _ in range(columns)]
            bound = 1 << bits
            matrix = [[scale * random.randrange(-bound, bound) for scale in scales]
                      for _ in range(rows)]
            recovered = widths(product_factors(matrix, bits))
            require(recovered == image_widths(matrix, bits), ("image profile", bits, matrix))
            cases += 1
    return cases


def check_width_obstruction():
    bits = 2
    matrix = [[2, 0], [0, 2]]
    require(image_widths(matrix, bits) == (1, 1), "nonunit obstruction profile")
    vectors = tuple(product(range(4), repeat=2))
    for left, right in product(vectors, repeat=2):
        outer = [[x * y % 4 for y in right] for x in left]
        require(outer != matrix, "one full-width product served two narrow factors")
    factors = product_factors(matrix, bits)
    for left, right in product(vectors, repeat=2):
        require(run_products(factors, left, right, bits, 1)
                == (dot(left, (2 * right[0], 2 * right[1])) + 1) % 4,
                "two narrow products must attain the profile")
    require(image_widths([[1, 0], [0, 0]], bits) == (2,),
            "two narrow widths must also fail to provide a full-width factor")
    return len(vectors) ** 2


def physical_input(generators, coefficients):
    return tuple(dot(column, coefficients) for column in zip(*generators, strict=True))


def check_redundant_generators():
    left = [(1, 1), (0, 2), (1, 3)]
    right = [(1, 0), (0, 1), (1, 1)]
    factors = product_factors(sibling_matrix(left, right, (1, -1)), 3)
    require(widths(factors) == (3, 2), "redundant generators changed the profile")
    for generators, encoder_index in ((left, 1), (right, 2)):
        for coefficients in product(range(8), repeat=3):
            image = physical_input(generators, coefficients)
            if any(x % 8 for x in image):
                continue
            for factor in factors:
                require(dot(factor[encoder_index], coefficients) % (1 << factor[0]) == 0,
                        "encoder must vanish on all presentations of zero")


def check_fixture(left, right, weights, expected, sample_pairs, bits):
    matrix = sibling_matrix(left, right, weights)
    factors = product_factors(matrix, bits)
    require(widths(factors) == expected, ("fixture profile", matrix, expected))
    for u, v, carry in sample_pairs:
        x = physical_input(left, u)
        y = physical_input(right, v)
        answer = (dot(tuple(w * value for w, value in zip(weights, x, strict=True)), y)
                  + carry) % (1 << bits)
        require(run_products(factors, u, v, bits, carry) == answer,
                ("actual dot product", u, v, carry))


def check_input_fixtures(random):
    common = common_generators(3, 1)
    coefficients = tuple(product(range(8), range(4), range(4)))
    small_pairs = ((u, v, u[0] - v[0]) for u, v in product(coefficients, repeat=2))
    check_fixture(common, common, (1, 1, 1), (3, 1, 1), small_pairs, 3)

    common = common_generators(4, 4)
    aligned = [(1, 1, 0, 0), (0, 16, 0, 0), (0, 0, 1, 1), (0, 0, 0, 16)]
    crossed = [(1, 0, 1, 0), (0, 0, 16, 0), (0, 1, 0, 1), (0, 0, 0, 16)]
    cases = [(common, common, (1, 1, 1, 1), (6, 2)),
             (aligned, aligned, (1, 1, 1, 1), (7, 7, 1, 1)),
             (aligned, crossed, (1, 1, 1, 1), (8, 4, 4)),
             (common, common, (1, -1, -1, 1), (4, 4))]
    samples = [(tuple(random.randrange(-256, 256) for _ in range(4)),
                tuple(random.randrange(-256, 256) for _ in range(4)),
                random.randrange(-256, 256)) for _ in range(1024)]
    for left, right, weights, expected in cases:
        check_fixture(left, right, weights, expected, samples, 8)
    return len(coefficients) ** 2 + len(cases) * len(samples)


def main():
    random = Random(7839)
    common = check_common()
    images = check_small_images(random)
    obstruction = check_width_obstruction()
    check_redundant_generators()
    inputs = check_input_fixtures(random)
    print(f"PASS profiles={common} image_oracles={images} outer_products={obstruction} "
          f"input_pairs={inputs}")


if __name__ == "__main__":
    main()
