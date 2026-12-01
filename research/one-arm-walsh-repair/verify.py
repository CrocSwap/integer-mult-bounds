#!/usr/bin/env python3
"""Finite exact replay of the one-arm Walsh repair."""

from dataclasses import dataclass
from fractions import Fraction
from math import comb, factorial, gcd, isqrt, prod
from random import Random


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


@dataclass(frozen=True)
class Profile:
    width: int
    checks: int
    degree: int
    low: int


@dataclass(frozen=True)
class Spectrum:
    counts: list[int]
    predictors: list[int]
    guards: list[int]
    support: list[int]
    target: int


def profile(y: int, check_bits: int) -> Profile:
    width = 1 << y
    radius = isqrt(((width - 1) << (check_bits - 2)) - 1) + 1
    return Profile(width, width >> check_bits, 2 * radius, width // 2 - radius)


def sign(n: int) -> int:
    return 1 - 2 * (n & 1)


def mask_for_seed(seed: int, width: int) -> int:
    return sum(((seed & label).bit_count() & 1) << (label - 1)
               for label in range(1, width))


def generalized_binomial(n: int, h: int) -> int:
    if n < 0:
        return sign(h) * comb(h - n - 1, h)
    return comb(n, h)


def spectral_data(shape: Profile, keys: list[int], masks: list[int]) -> list[Spectrum]:
    m = shape.width - 1
    alignment = factorial(m)
    spectra = []
    for key in keys:
        counts = [(key ^ mask).bit_count() for mask in masks]
        require(sum((2 * count - m) ** 2 for count in counts) == shape.width * m,
                "numbered shift second moment")
        offsets = [count - shape.low for count in counts]
        guards = [prod(offset - h for h in range(shape.degree)) for offset in offsets]
        predicts = [
            sign(shape.low - mask.bit_count()) * sum(
                (-2) ** h * generalized_binomial(offset, h) for h in range(shape.degree)
            )
            for mask, offset in zip(masks, offsets, strict=True)
        ]
        z = sign(key.bit_count())
        support = [i for i, guard in enumerate(guards) if guard]
        require(len(support) <= shape.checks, "guard exceeds check width")
        require(all(p == z for p, g in zip(predicts, guards, strict=True) if not g),
                "predictor failed on the agreement window")
        require(all((p - z) % 4 == 0 for p in predicts), "Newton sign congruence")
        require(all((p * p == 1) == (p == z) for p in predicts), "squared guard support")
        require(all(alignment % abs(guards[i]) == 0 for i in support), "guard divisor")
        spectra.append(Spectrum(counts, predicts, guards, support, z))
    return spectra


def scaled_lagrange_row(width: int, support: list[int], index: int) -> list[int]:
    coefficients = [1]
    divisor = 1
    for other in support:
        if other == index:
            continue
        next_coefficients = [-other * coefficient for coefficient in coefficients] + [0]
        for power, coefficient in enumerate(coefficients, 1):
            next_coefficients[power] += width * coefficient
        coefficients = next_coefficients
        divisor *= index - other
    multiplier, remainder = divmod(factorial(width - 1), divisor)
    require(remainder == 0, "Vandermonde alignment")
    return [multiplier * coefficient for coefficient in coefficients]


def repair_table(width: int, predicts: list[int], guards: list[int],
                 support: list[int], target: int) -> list[list[Fraction]]:
    alignment = factorial(width - 1)
    size = len(support)
    numerators = [[0] * size for _ in support]
    for index in support:
        coefficients = scaled_lagrange_row(width, support, index)
        multiplier = (target - predicts[index]) * (alignment // guards[index]) ** 2
        for row in range(size):
            for column in range(size):
                numerators[row][column] += multiplier * coefficients[row] * coefficients[column]
    denominator = alignment ** 4
    return [[Fraction(value, denominator) for value in row] for row in numerators]


def dot(left, right):
    return sum(a * b for a, b in zip(left, right, strict=True))


def matvec(matrix, vector):
    return [dot(row, vector) for row in matrix]


def check_matrix(shape: Profile) -> list[list[Fraction]]:
    return [[Fraction(index, shape.width) ** h for index in range(shape.width)]
            for h in range(shape.checks)]


def convert(rows: list[list[Fraction]], inverse: bool = False) -> list[list[Fraction]]:
    converted = []
    for row in rows:
        length = len(row)
        scale = length if inverse else 1
        converted.append([
            sum(sign((i & j).bit_count()) * row[j] for j in range(length)) / scale
            for i in range(length)
        ])
    return converted


def count_matrices(counts_by_frequency):
    size = len(counts_by_frequency)
    return [
        [[Fraction(sum(sign(((i ^ j) & f).bit_count()) * counts[f] for f in range(size)), size)
          for j in range(size)] for i in range(size)]
        for counts in zip(*counts_by_frequency, strict=True)
    ]


def ladder(rows, matrices, shape: Profile, masks=None):
    guard_rows = []
    predictor_rows = []
    stages = 0
    for i, (row, matrix) in enumerate(zip(rows, matrices, strict=True)):
        newton = row
        predictor = row.copy() if masks is not None else []
        for h in range(1, shape.degree + 1):
            count_applied = matvec(matrix, newton)
            newton = [
                (a - (shape.low + h - 1) * b) / h
                for a, b in zip(count_applied, newton, strict=True)
            ]
            stages += 1
            if masks is not None and h < shape.degree:
                predictor = [a + (-2) ** h * b
                             for a, b in zip(predictor, newton, strict=True)]
        guard_rows.append([factorial(shape.degree) * value for value in newton])
        if masks is not None:
            predictor_rows.append(
                [sign(shape.low - masks[i].bit_count()) * value for value in predictor]
            )
    require(stages == shape.width * shape.degree, "count-pencil row applications")
    return predictor_rows, guard_rows


def modular(value, modulus: int) -> int:
    value = Fraction(value)
    return value.numerator * pow(value.denominator, -1, modulus) % modulus


def check_table_columns(checks, table, spectrum: Spectrum, modulus: int) -> None:
    """Compare the spectral endpoint on every independent seed basis vector."""
    size = len(spectrum.support)
    lift = list(zip(*checks[:size], strict=True)) if size else [()] * len(spectrum.guards)
    alignment = factorial(len(spectrum.guards) - 1) ** 4
    require(all(alignment % coefficient.denominator == 0
                for row in table for coefficient in row), "table denominator")
    modular_table = [[modular(value, modulus) for value in row] for row in table]
    modular_lift = [[modular(value, modulus) for value in row] for row in lift]
    for i, (prediction, guard) in enumerate(zip(spectrum.predictors, spectrum.guards,
                                                strict=True)):
        column = [value * guard for value in lift[i]]
        a = matvec(table, column)
        modular_a = matvec(modular_table, [value * guard for value in modular_lift[i]])
        for j, g in enumerate(spectrum.guards):
            desired = spectrum.target - prediction if i == j else 0
            require(g * dot(lift[j], a) == desired, "independent rational basis endpoint")
            corrected = g * dot(modular_lift[j], modular_a)
            require(corrected % modulus == desired % modulus, "composite modulus basis endpoint")


def fixture_keys(y: int) -> list[int]:
    m = (1 << y) - 1
    quadratic = sum(((label & 1) & ((label >> 1) & 1)) << (label - 1)
                    for label in range(1, m + 1))
    flat = sum((sum(((label >> j) & (label >> (j + 1))) & 1
                    for j in range(0, y - 1, 2)) & 1) << (label - 1)
               for label in range(1, m + 1))
    rng = Random(143 + y)
    return [0, (1 << m) - 1, quadratic, quadratic ^ ((1 << m) - 1),
            flat, *(rng.getrandbits(m) for _ in range(3))]


def check_ordinary_node(y: int, check_bits: int) -> tuple[int, int, int]:
    shape = profile(y, check_bits)
    keys = fixture_keys(y)
    masks = [mask_for_seed(seed, shape.width) for seed in range(shape.width)]
    spectra = spectral_data(shape, keys, masks)
    require(any(not item.support for item in spectra), "fixture needs an empty repair")
    if y > 6 or check_bits == 3:
        require(any(len(item.support) > 1 for item in spectra), "fixture needs a multi-row repair")
    checks = check_matrix(shape)
    # The s-th finite difference annihilates each raw check of degree < s.
    collision = [sign(i) * comb(shape.checks, i) for i in range(shape.checks + 1)]
    collision += [0] * (shape.width - len(collision))
    require(matvec(checks, collision) == [0] * shape.checks, "raw checks must collide")
    require(spectra[0].support == [0] and spectra[0].predictors[0] != spectra[0].target,
            "the raw-check collision must lose a needed correction")
    lift = list(zip(*checks, strict=True))
    count_ops = count_matrices([item.counts for item in spectra])
    rng = Random(91 + y)
    ordinary = [[Fraction(rng.randint(-20, 20), 16) for _ in keys]
                for _ in range(shape.width)]
    prediction, guarded = ladder(ordinary, count_ops, shape, masks)
    inputs = convert(ordinary)
    require(convert(prediction) == [
        [spectra[f].predictors[i] * x for f, x in enumerate(row)] for i, row in enumerate(inputs)
    ], "ordinary prediction")
    require(convert(guarded) == [
        [spectra[f].guards[i] * x for f, x in enumerate(row)] for i, row in enumerate(inputs)
    ], "ordinary guard")

    projected = [matvec(checks, column) for column in zip(*guarded, strict=True)]
    returned = [[Fraction(0)] * len(keys) for _ in checks]
    converted = convert(list(map(list, zip(*projected, strict=True))))
    alignment = factorial(shape.width - 1)
    modulus = (1 + 2 * alignment) * (1 + 4 * alignment)
    require(gcd(modulus, shape.width) == 1, "dyadic nodes must be units")
    for frequency, spectrum in enumerate(spectra):
        table = repair_table(shape.width, spectrum.predictors, spectrum.guards,
                             spectrum.support, spectrum.target)
        check_table_columns(checks, table, spectrum, modulus)
        a = matvec(table, [row[frequency] for row in converted[:len(spectrum.support)]])
        for row, value in enumerate(a):
            returned[row][frequency] = value

    inverse = convert(returned, inverse=True)
    lifted = [matvec(lift, column) for column in zip(*inverse, strict=True)]
    lift_rows = list(map(list, zip(*lifted, strict=True)))
    _, correction = ladder(lift_rows, count_ops, shape)
    expected = convert([
        [value * spectra[f].target for f, value in enumerate(row)] for row in inputs
    ], inverse=True)
    output = [[p + c for p, c in zip(a, b, strict=True)]
              for a, b in zip(prediction, correction, strict=True)]
    require(output == expected, "ordinary end-to-end result")
    require(prediction != expected, "omitted repair must fail")
    require(any(p + raw != answer for pred, row, out in zip(prediction, lift_rows, expected,
                                                             strict=True)
                for p, raw, answer in zip(pred, row, out, strict=True)),
            "omitted output guard must fail")
    return shape.width * len(keys), len(keys) * shape.width ** 2, shape.checks


def check_schedules() -> int:
    rows_checked = 0
    for seeds in (64, 128):
        for contraction in (8, 16):
            checks = seeds // contraction
            copies = 2 * contraction
            for labels in (1, 3, 5):
                for copy in range(copies):
                    for label in range(labels):
                        for check in range(checks):
                            flat = (copy * labels + label) * checks + check
                            quotient, child_seed = divmod(flat, seeds)
                            child_copy, child_label = divmod(quotient, labels)
                            require(child_copy < copies // contraction, "bad child copy")
                            restored = (child_copy * labels + child_label) * seeds + child_seed
                            require(restored == flat, "changed physical stride")
                            old_pair, old_check = divmod(restored, checks)
                            old_copy, old_label = divmod(old_pair, labels)
                            require((old_copy, old_label, old_check) == (copy, label, check),
                                    "wrong returned check")
                            rows_checked += 1

    for y in range(6, 129):
        m = (1 << y) - 1
        old_degree = 2 * (isqrt(4 * m - 1) + 1) + 1
        old_depth = (y + 3) // 4
        small_depth = (2 * old_depth + 2) // 3
        keep = profile(y, 3)
        half = profile(y, 4)
        require(keep.degree < half.degree < old_degree, "pencil degree comparison")
        require(8 ** small_depth >= 4 ** old_depth, "terminal volume comparison")
        require(small_depth <= old_depth, "predictor level count")
        if old_depth >= 6:
            require(4 * small_depth <= 3 * old_depth, "spectator divisor comparison")
        for shape in (keep, half):
            require(0 < shape.low < shape.low + shape.degree - 1 < m,
                    "window outside source range")
    return rows_checked


def main() -> None:
    results = [check_ordinary_node(y, b) for y in (6, 7) for b in (3, 4)]
    rows = check_schedules()
    print("PASS_ONE_ARM_WALSH_REPAIR",
          f"ordinary_records={sum(result[0] for result in results)}",
          f"basis_entries_per_ring={sum(result[1] for result in results)}",
          f"layouts={rows}", f"check_widths={[result[2] for result in results]}")


if __name__ == "__main__":
    main()
