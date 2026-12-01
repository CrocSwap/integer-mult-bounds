"""Finite checks for masked product recovery and its tape arithmetic."""

from itertools import combinations, permutations, product


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def split_operand(value, mask, node, modulus):
    return divmod(value + node * mask, modulus)


def lift_correction(left, right, modulus):
    left_wrap, left_residue = left
    right_wrap, right_residue = right
    cross_terms = left_wrap * right_residue + right_wrap * left_residue
    return modulus * (cross_terms + modulus * left_wrap * right_wrap)


def interpolate(samples, output_modulus=None):
    (t1, z1), (t2, z2), (t3, z3) = sorted(samples)
    if not t1 < t2 < t3:
        raise ValueError("duplicate evaluation node")
    denominator = (t2 - t1) * (t3 - t1) * (t3 - t2)
    numerator = t2 * t3 * (t3 - t2) * z1 - t1 * t3 * (t3 - t1) * z2
    numerator += t1 * t2 * (t2 - t1) * z3
    if output_modulus is not None:
        numerator %= output_modulus
    quotient, remainder = divmod(numerator, denominator)
    if remainder:
        raise ValueError("nonexact interpolation quotient")
    return quotient


def check_masked_products():
    nodes = (1, 3, 5, 7)
    cases = 0
    for width in range(1, 4):
        modulus = 1 << width
        residues = range(modulus)
        for value, node in product(residues, nodes):
            image = {split_operand(value, mask, node, modulus)[1] for mask in residues}
            require(image == set(residues), "odd node must permute the residues")
        for a, b, r, s in product(residues, repeat=4):
            samples = []
            for node in nodes:
                left = split_operand(a, r, node, modulus)
                right = split_operand(b, s, node, modulus)
                require(left[0] <= node and right[0] <= node, "wrap count out of range")
                lifted = left[1] * right[1] + lift_correction(left, right, modulus)
                require(lifted == (a + node * r) * (b + node * s), "lift mismatch")
                samples.append((node, lifted))
            for triple in combinations(samples, 3):
                require(interpolate(triple[::-1]) == a * b, "wrong constant term")
                cases += 1
    return cases


def check_truncated_products():
    modulus = 1 << 12
    masks = (0, 1, 13, modulus // 2, modulus - 2, modulus - 1)
    nodes = (1, 3, 5, 7)
    cases = 0
    for output_width in (10, 16):
        output_modulus = 1 << output_width
        for a, b, r, s in product(range(4), range(4), masks, masks):
            samples = []
            for node in nodes:
                left = split_operand(a, r, node, modulus)
                right = split_operand(b, s, node, modulus)
                oracle_word = left[1] * right[1] % output_modulus
                lifted = (oracle_word + lift_correction(left, right, modulus)) % output_modulus
                samples.append((node, lifted))
            for triple in combinations(samples, 3):
                require(interpolate(triple, output_modulus) == a * b, "wrong short target")
                cases += 1
    return cases


def check_distinct_success():
    # Weights are expressed in half-units so no rounding enters this check.
    denominator = 2
    cases = 0
    for node_count in (4, 8):
        triples = tuple(permutations(range(node_count), 3))
        for weights in product(range(denominator + 1), repeat=node_count):
            ordered_mass = sum(weights[i] * weights[j] * weights[k] for i, j, k in triples)
            expected_floor = max(sum(weights) - 2 * denominator, 0) ** 3
            require(ordered_mass >= expected_floor, "distinct success bound failed")
            cases += 1
    return cases


def reciprocal_digit(combined, divisor, radix, reciprocal):
    estimate = combined * reciprocal // (radix * radix)
    residual = combined - estimate * divisor
    if residual >= divisor:
        return estimate + 1, residual - divisor
    return estimate, residual


def check_reciprocal_digits():
    cases = 0
    for width in range(1, 7):
        radix = 1 << width
        for divisor in range(1, radix):
            reciprocal = radix * radix // divisor
            for combined in range(divisor * radix):
                actual = reciprocal_digit(combined, divisor, radix, reciprocal)
                require(actual == divmod(combined, divisor), "incorrect digit or remainder")
                cases += 1
    return cases


def check_controls():
    modulus = 8
    even_image = {split_operand(0, mask, 2, modulus)[1] for mask in range(modulus)}
    require(len(even_image) == modulus // 2, "even node control failed")

    nodes = (1, 3, 5)
    samples = []
    for node in nodes:
        _, left = split_operand(1, 1, node, 4)
        _, right = split_operand(1, 1, node, 4)
        samples.append((node, left * right))
    require(interpolate(samples) == 9, "omitted-wrap control did not change the product")

    for bad_samples in (((1, 1), (1, 1), (5, 1)), ((1, 0), (3, 0), (5, 1))):
        try:
            interpolate(bad_samples)
        except ValueError:
            continue
        raise RuntimeError("bad interpolation data accepted")

    combined, divisor, radix = 6, 3, 4
    reciprocal = radix * radix // divisor
    estimate = combined * reciprocal // (radix * radix)
    require(estimate == 1, "digit correction control did not underestimate")
    require(reciprocal_digit(combined, divisor, radix, reciprocal) == (2, 0), "digit not repaired")


def main():
    products = check_masked_products()
    truncated = check_truncated_products()
    success = check_distinct_success()
    reciprocal = check_reciprocal_digits()
    check_controls()
    print(
        f"PASS_AVERAGE_CASE_TAPE_MULTIPLICATION products={products} "
        f"truncated_products={truncated} success_vectors={success} "
        f"reciprocal_states={reciprocal} controls=5"
    )


if __name__ == "__main__":
    main()
