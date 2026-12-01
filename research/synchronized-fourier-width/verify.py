#!/usr/bin/env python3
"""Exact finite controls for the packed Walsh entropy and dependency bounds."""

from fractions import Fraction
from itertools import combinations, product
from math import factorial, gcd, lcm, prod


def require(condition, message):
    if not condition:
        raise ValueError(message)


def entropy_gain_within(before, after, budget):
    """Compare H(after) - H(before) to a rational budget without logarithms."""
    denominator = lcm(budget.denominator, *(p.denominator for p in before + after))
    old_counts = [int(p * denominator) for p in before if p]
    new_counts = [int(p * denominator) for p in after if p]
    require(sum(old_counts) == sum(new_counts) == denominator, "probability mass changed")
    old_product = prod(count**count for count in old_counts)
    new_product = prod(count**count for count in new_counts)
    exponent = int(budget * denominator)
    if exponent < 0:
        return (old_product << -exponent) <= new_product
    return old_product <= (new_product << exponent)


def basis_columns(size, inputs):
    return tuple(tuple(Fraction(i == j) for i in range(size)) for j in range(inputs))


def walsh_four(column, active):
    output = list(column)
    for i, target in enumerate(active):
        output[target] = sum(
            (-1 if (i & j).bit_count() % 2 else 1) * column[source]
            for j, source in enumerate(active)
        ) / 2
    return tuple(output)


def mean_entropy_gain_within(before, after, budget):
    column_count = len(before)
    old_distribution = tuple(x**2 / column_count for column in before for x in column)
    new_distribution = tuple(x**2 / column_count for column in after for x in column)
    # Flattening adds the same log2(column_count) to both average entropies.
    return entropy_gain_within(old_distribution, new_distribution, budget)


def check_packed_call(before, active):
    after = tuple(walsh_four(column, active) for column in before)
    for i, column in enumerate(after):
        for j, other in enumerate(after[: i + 1]):
            require(sum(x * y for x, y in zip(column, other, strict=True)) == (i == j),
                    "Walsh call failed to preserve column orthonormality")

    total_group_mass = Fraction(0)
    for column, new_column in zip(before, after, strict=True):
        old_mass = tuple(x**2 for x in column)
        new_mass = tuple(x**2 for x in new_column)
        mass = sum(old_mass[i] for i in active)
        require(sum(new_mass[i] for i in active) == mass, "group mass changed")
        require(entropy_gain_within(old_mass, new_mass, 2 * mass), "column entropy bound failed")
        total_group_mass += mass
    require(total_group_mass <= len(active), "active volume omitted projection mass")

    budget = Fraction(2 * len(active), len(before))
    require(mean_entropy_gain_within(before, after, budget), "packed-call bound failed")
    return after


def check_schedules():
    identity = basis_columns(8, 8)
    first = check_packed_call(identity, (0, 1, 2, 3))
    require(mean_entropy_gain_within(first, identity, Fraction(-1)), "tight case lost equality")
    require(not mean_entropy_gain_within(identity, first, Fraction(15, 16)),
            "undercounted charge survived a tight case")
    restored = check_packed_call(first, (0, 1, 2, 3))
    require(restored == identity, "two identical Walsh calls did not cancel")

    second = check_packed_call(first, (4, 5, 6, 7))
    require(mean_entropy_gain_within(second, identity, Fraction(-2)), "packed calls lost entropy")
    reversed_signed = tuple(tuple((-1)**i * x for i, x in enumerate(reversed(column)))
                            for column in second)
    require(mean_entropy_gain_within(second, reversed_signed, Fraction(0))
            and mean_entropy_gain_within(reversed_signed, second, Fraction(0)),
            "signed permutation changed entropy")

    # Four live inputs and four clean workspace coordinates. Calls can span both.
    live = basis_columns(8, 4)
    scratch_first = check_packed_call(live, (0, 1, 4, 5))
    scratch_second = check_packed_call(scratch_first, (2, 3, 6, 7))
    require(mean_entropy_gain_within(scratch_second, live, Fraction(-2)),
            "workspace fixture lost entropy")
    coarsened = tuple(tuple(x**2 for x in column[:4]) + (sum(x**2 for x in column[4:]),)
                      for column in scratch_second)
    for complete, coarse in zip(scratch_second, coarsened, strict=True):
        fine = tuple(x**2 for x in complete)
        require(entropy_gain_within(fine, coarse, Fraction(-1, 2))
                and entropy_gain_within(coarse, fine, Fraction(1, 2)),
                "coarsening did not remove exactly half a bit")

    overlaps = tuple(combinations(range(8), 4))
    for group in overlaps:
        check_packed_call(first, group)
        check_packed_call(scratch_second, group)
    return 5 + 2 * len(overlaps)


def check_axes(lengths, widths):
    require(len(lengths) == len(widths) and all(width > 0 for width in widths), "invalid axes")
    padded = tuple(1 << width for width in widths)
    require(all(1 < a <= n for a, n in zip(lengths, padded, strict=True)), "invalid occupied size")
    require(all(gcd(a, b) == 1 for a, b in combinations(lengths, 2)), "axis coprimality failed")
    volume, occupied = prod(padded), prod(lengths)
    require(2 * occupied >= volume, "axis density below one half")
    require(factorial(len(lengths) + 1) <= occupied, "coprime volume floor failed")

    # Each column is flat on the product of its occupied-axis support sizes.
    # Multiplying those supports is equivalent to summing exact log entropies.
    column_products = prod(
        prod(a if index < a else 1 for index, a in zip(address, lengths, strict=True))
        for address in product(*(range(n) for n in padded))
    )
    axis_products = prod(a ** (a * volume // n) for a, n in zip(lengths, padded, strict=True))
    require(column_products == axis_products, "padded tensor entropy disagrees with axis formula")
    width = sum(widths)
    require(column_products >= 1 << (volume * max(0, width - 1 - max(widths))),
            "padded tensor missed the density bound")


def check_rounded_dependency_control():
    # The first output of a width-one round on four records cannot see slots 2 and 3.
    # These dyadic inputs are unit-ball inputs with equal accessible coordinates.
    x = (Fraction(0), Fraction(0), Fraction(1, 2), Fraction(1, 2))
    opposite = tuple(-v for v in x)
    require(x[:2] == opposite[:2] and sum(v**2 for v in x) <= 1,
            "dependency witness violates the input contract")
    first_target = walsh_four(x, (0, 1, 2, 3))[0]
    opposite_target = walsh_four(opposite, (0, 1, 2, 3))[0]
    require(abs(first_target - opposite_target) / 2 == Fraction(1, 2),
            "omitted coordinates did not force half-unit error")


def main():
    calls = check_schedules()
    check_axes((3, 7, 4), (2, 3, 2))
    check_axes((13, 7, 4), (4, 3, 2))
    check_axes((2, 3, 7, 13), (1, 2, 3, 4))
    for lengths, widths, diagnostic in [
        ((3, 5, 4), (2, 3, 2), "axis density below one half"),
        ((3, 3), (2, 2), "axis coprimality failed"),
    ]:
        try:
            check_axes(lengths, widths)
        except ValueError as exc:
            require(str(exc) == diagnostic, "axis control failed for the wrong reason")
        else:
            raise ValueError("invalid axis shape accepted")
    check_rounded_dependency_control()
    print(f"PASS_SYNCHRONIZED_FOURIER_WIDTH calls={calls} axes=3 axis_rejections=2 "
          "rounding_witness=1 no_new_kappa")


if __name__ == "__main__":
    main()
