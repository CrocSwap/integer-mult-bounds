#!/usr/bin/env python3
"""Exact finite checks for factor-dependent tiles and spectral repair."""

from itertools import combinations, product
from math import comb, isqrt


def require(condition, message):
    if not condition:
        raise ValueError(message)


def choose(n, k):
    return comb(n, k) if 0 <= k <= n else 0


def budget_checks():
    for m in (2, 3, 5, 31, 63, 127, 257, 512, 1024):
        log_bound = (m - 1).bit_length()
        radius = 1 + isqrt(4 * m * (log_bound + 1) - 1)
        low = max(0, m // 2 - radius)
        degree = m - 2 * low
        misses = 2 * sum(comb(m, weight) for weight in range(low))
        require(16 * m**4 * misses <= 2**m, "uniform shift tail")
        moment = (4 * m**3 - 1).bit_length()
        require(radius**2 >= m * moment, "limited independence moment")
        width = 4 * m**3 * degree
        shifts = 4 * m**4
        allowance = 2 * shifts * degree
        require(
            (m - 1) * width + shifts * (degree - 1) < allowance,
            "exceptional shifts and tails exceed the allowance",
        )
        require(2 * allowance * m**3 == shifts * width, "spectral width")


def shift_fixture():
    """Greedy conditional expectation with small enough parameters to enumerate."""
    domain = range(32)
    batch, threshold = 8, 3
    counts = [0] * len(domain)
    # Only shifted counts 0 and 5 miss [1, 4].
    misses = tuple(tuple((x ^ shift) in (0, 31) for x in domain) for shift in domain)

    def potential(prefix, remaining):
        # Exact common denominator 16**threshold.
        return sum(
            choose(count, threshold - j)
            * choose(remaining, j)
            * 16 ** (threshold - j)
            for count in prefix
            for j in range(threshold + 1)
        )

    bound = potential(counts, batch)
    require(bound < 16**threshold, "fixture starts outside the potential bound")
    shifts = []
    for i in range(batch):
        remaining = batch - i - 1
        shift = min(
            domain,
            key=lambda s: potential(
                (count + miss for count, miss in zip(counts, misses[s], strict=True)),
                remaining,
            ),
        )
        counts = [count + miss for count, miss in zip(counts, misses[shift], strict=True)]
        new_bound = potential(counts, remaining)
        require(new_bound <= bound, "conditional expectation increased")
        bound = new_bound
        shifts.append(shift)

    require(max(counts) == 2 and bound == 0, "greedy covering fixture")
    require(potential([8] + [0] * 31, 0) > 0, "repeated-shift fault escaped")
    return shifts


def gf8_multiply(x, y):
    result = 0
    for _ in range(3):
        if y & 1:
            result ^= x
        y >>= 1
        x <<= 1
        if x & 8:
            x ^= 0b1011
    return result


def independence_fixture():
    positions = tuple(combinations(range(5), 4))
    counts = [[0] * 16 for _ in positions]
    for coefficients in product(range(8), repeat=4):
        bits = []
        for point in range(5):
            value = 0
            for coefficient in coefficients:
                value = gf8_multiply(value, point) ^ coefficient
            bits.append(value & 1)
        for chosen, histogram in zip(positions, counts, strict=True):
            pattern = sum(bits[index] << i for i, index in enumerate(chosen))
            histogram[pattern] += 1
    require(all(histogram == [256] * 16 for histogram in counts), "four-wise fixture")


def quadratic_multiply(x, y, p):
    # The fixture's irreducible relation is A^2 = 3A + 30.
    a, b = x
    c, d = y
    return ((a * c + 30 * b * d) % p, (a * d + b * c + 3 * b * d) % p)


def quadratic_factors(p):
    require(all((t * t - 3 * t - 30) % p for t in range(p)), "reducible fixture")
    conjugate = (1, 0)
    for _ in range(p):
        conjugate = quadratic_multiply(conjugate, (0, 1), p)
    require(conjugate == (3, p - 1), "wrong Frobenius conjugate")
    return conjugate


def predict_count(count, p, conjugate):
    k = count - 1
    # P_3(t) = 19(t+29)(t^2-3t-30) in F_61.
    linear = 19 * (k + 29) % p
    norm = (k * k - 3 * k - 30) % p
    for basis in ((1, 0), (0, 1)):
        first = quadratic_multiply((k, p - 1), basis, p)
        second = quadratic_multiply((k - conjugate[0], -conjugate[1]), first, p)
        require(second == tuple(norm * entry % p for entry in basis), "tile norm")
        if norm and norm != 1:
            require(first != second, "missing conjugate escaped")
    # Three degree-two tiles occupy six rows. The seventh remains independent.
    full = linear * norm % p
    newton_sum, binomial = 1, 1
    for h in range(1, 4):
        binomial = binomial * (k - h + 1) * pow(h, -1, p) % p
        newton_sum = (newton_sum + (-2) ** h * binomial) % p
    require(full == newton_sum, "factored and Newton polynomials differ")
    if 0 <= k <= 3:
        require(full == (-1) ** k % p, "count interpolation")
    return [full] * 6 + [linear]


def inverse(matrix, p):
    size = len(matrix)
    rows = [
        list(row) + [int(i == j) for j in range(size)]
        for i, row in enumerate(matrix)
    ]
    for column in range(size):
        pivot = next((r for r in range(column, size) if rows[r][column] % p), None)
        require(pivot is not None, "singular check submatrix")
        rows[column], rows[pivot] = rows[pivot], rows[column]
        scale = pow(rows[column][column], -1, p)
        rows[column] = [value * scale % p for value in rows[column]]
        for r, row in enumerate(rows):
            if r != column:
                factor = row[column]
                rows[r] = [
                    (value - factor * value_pivot) % p
                    for value, value_pivot in zip(row, rows[column], strict=True)
                ]
    return [row[size:] for row in rows]


def repaired_basis(prediction, z, containing, column, inv, checks, p):
    """Return the exact repair output for one unit input at one sign pattern."""
    gap = (prediction[column] - z) % p
    half = pow(2, -1, p)
    width = len(prediction)
    syndrome = [gap * row[column] % p for row in checks]
    errors = [
        sum(entry * check for entry, check in zip(row, syndrome, strict=True)) % p
        for row in inv
    ]
    target = [
        -(prediction[i] + 2 * z) * half * error % p
        for i, error in zip(containing, errors, strict=True)
    ]
    lift = [
        sum(row[j] * value for row, value in zip(inv, target, strict=True)) % p
        for j in range(len(inv))
    ]
    output = [0] * width
    multiplier = prediction[column]
    output[column] = (3 * multiplier - multiplier**3) * half % p
    for i, predicted in enumerate(prediction):
        zi = sum(a * row[i] for a, row in zip(lift, checks, strict=True)) % p
        output[i] = (output[i] + (z - predicted) * zi) % p
    return output


def repair_fixture(shifts):
    p = 61
    conjugate = quadratic_factors(p)
    width = 7 * len(shifts)
    largest = 2 * 7 + len(shifts)
    require(width < p, "too few distinct check nodes")
    all_checks = [[pow(node, power, p) for node in range(width)] for power in range(largest)]
    tail_faults = 0
    for frequency in range(32):
        prediction = []
        containing = []
        for shift in shifts:
            count = (frequency ^ shift).bit_count()
            sign = (-1) ** (1 + shift.bit_count())
            offset = len(prediction)
            prediction.extend(sign * row % p for row in predict_count(count, p, conjugate))
            if 1 <= count <= 4:
                containing.append(offset + 6)
            else:
                containing.extend(range(offset, offset + 7))
        z = (-1) ** frequency.bit_count() % p
        checks = all_checks[:len(containing)]
        require(len(checks) == len(containing), "fixture exceeds its check budget")
        inv = inverse([[row[i] for i in containing] for row in checks], p)
        for i in range(width):
            expected = [0] * width
            expected[i] = z
            result = repaired_basis(prediction, z, containing, i, inv, checks, p)
            require(result == expected, "repair changed an independent basis input")
        for i in containing:
            if i % 7 == 6 and prediction[i] != z:
                omitted = [j for j in containing if j != i]
                short = all_checks[:len(omitted)]
                inv = inverse([[row[j] for j in omitted] for row in short], p)
                result = repaired_basis(prediction, z, omitted, i, inv, short, p)
                tail_faults += result[i] != z
                break
    require(tail_faults > 0, "omitted tail fault escaped")
    return 32 * width


def collision_fixture():
    m, p = 96, 3
    masses = [[0, 0] for _ in range(p)]
    for i in range(m + 1):
        masses[i % p][i % 2] += comb(m, i)
    errors = sum(min(pair) for pair in masses)
    require(49 * 2**m < 100 * errors < 50 * 2**m, "fixed-prime residue error")


def main():
    budget_checks()
    shifts = shift_fixture()
    independence_fixture()
    columns = repair_fixture(shifts)
    collision_fixture()
    print(f"PASS_SPLIT_COUNT_SWAP_PREDICTOR {columns} exact repair columns")


if __name__ == "__main__":
    main()
