"""Replay finite axis packing and coefficient recovery over the integers."""

from itertools import permutations, product
from math import gcd, isqrt, lcm, prod


def require(condition, message):
    if not condition:
        raise ValueError(message)


def balanced_widths(address_bits):
    log_width = address_bits.bit_length()
    scale = (address_bits + log_width - 1) // log_width
    threshold = (128 * scale) ** 80
    minimum = ((threshold - 1).bit_length() + 18) // 19
    count = address_bits // minimum
    require(count > 0, "address too short for the width rule")
    width, wide = divmod(address_bits, count)
    return (width + 1,) * wide + (width,) * (count - wide)


def root_band(width, count, second_band):
    """Inclusive integer roots in the given squared relative-deficit band."""
    side = 1 << width
    denominator = (32 if second_band else 8) * count
    lower = isqrt(((denominator - 2) * side - 1) // denominator) + 1
    upper = isqrt((denominator - 1) * side // denominator)
    return range(upper if upper % 2 else upper - 1, max(3, lower) - 1, -2)


def is_odd_prime(candidate):
    assert candidate >= 3 and candidate % 2
    return all(candidate % divisor for divisor in range(3, isqrt(candidate) + 1, 2))


def select_roots(widths):
    used = set()
    roots = []
    for index, width in enumerate(widths):
        for candidate in root_band(width, len(widths), index % 2):
            if candidate not in used and is_odd_prime(candidate):
                roots.append(candidate)
                used.add(candidate)
                break
        else:
            raise ValueError("prime roots exhausted within the prescribed band")
    return tuple(roots)


def check_packing(address_bits, widths, roots):
    count = len(widths)
    require(sum(widths) == address_bits, "wrong total address width")
    require(widths[0] == max(widths) <= min(widths) + 1, "unbalanced width")
    volume = 1
    for index, (width, root) in enumerate(zip(widths, roots, strict=True)):
        side = 1 << width
        order = root * root
        require(root >= 3 and root % 2, "root is not odd and nontrivial")
        require(gcd(volume, order) == 1, "axes share a prime factor")
        volume *= order
        multiplier = (32 if index % 2 else 8) * count
        require(side <= multiplier * (side - order) <= 2 * side, "wrong deficit band")
    require(4 * volume >= 3 * (1 << address_bits), "padding exceeds the limit")
    return volume


def crt_parameters(orders):
    prefix = 1
    parameters = []
    for order in orders:
        parameters.append((order, prefix, pow(prefix, -1, order)))
        prefix *= order
    return parameters


def encode(index, parameters):
    return tuple(index * inverse % order for order, _, inverse in parameters)


def decode(address, parameters):
    index = 0
    for digit, (order, prefix, inverse) in zip(address, parameters, strict=True):
        index += prefix * ((digit - index * inverse) % order)
    return index


def add_addresses(first, second, orders):
    return tuple((a + b) % order for a, b, order in zip(first, second, orders, strict=True))


def check_band_endpoints():
    cases = 0
    for width, count, second_band in product(range(4, 13), range(1, 8), (False, True)):
        side = 1 << width
        denominator = (32 if second_band else 8) * count
        expected = [
            root
            for root in range(3, isqrt(side) + 1, 2)
            if side <= denominator * (side - root * root) <= 2 * side
        ]
        require(sorted(root_band(width, count, second_band)) == expected, "wrong band endpoint")
        cases += 1
    return cases


def polynomial_value(coefficients, radix):
    value = 0
    for coefficient in reversed(coefficients):
        value = radix * value + coefficient
    return value


def check_exact_convolution():
    orders = (121, 225)
    require(4 * prod(orders) >= 3 * (1 << 15), "toy padding exceeds the limit")
    parameters = crt_parameters(orders)
    left = (1, 0, 9, 1, 7)
    right = (0, 6, 3, 2, 8)
    ordinary = [0] * (len(left) + len(right) - 1)
    cyclic = {}
    for i, x in enumerate(left):
        for j, y in enumerate(right):
            ordinary[i + j] += x * y
            address = add_addresses(encode(i, parameters), encode(j, parameters), orders)
            cyclic[address] = cyclic.get(address, 0) + x * y
    recovered = {decode(address, parameters): coefficient for address, coefficient in cyclic.items()}
    require(recovered == dict(enumerate(ordinary)), "wrong recovered coefficient")
    radix = 16
    require(
        polynomial_value(ordinary, radix)
        == polynomial_value(left, radix) * polynomial_value(right, radix),
        "wrong integer product",
    )
    return len(left) * len(right)


def recoverable_placements(orders):
    zero = (0,) * len(orders)
    nonzero = list(product(*(range(order) for order in orders)))[1:]
    pairs = list(permutations(nonzero, 2))
    count = 0
    for left_tail, right_tail in product(pairs, repeat=2):
        left = (zero, *left_tail)
        right = (zero, *right_tail)
        sums = [set() for _ in range(5)]
        for i, j in product(range(3), repeat=2):
            sums[i + j].add(add_addresses(left[i], right[j], orders))
        if all(len(coordinates) == 1 for coordinates in sums) and len(set.union(*sums)) == 5:
            count += 1
            require(left == right, "two different increments gave one output per degree")
            require(left[2] == add_addresses(left[1], left[1], orders), "nonlinear placement")
    return count, len(pairs) ** 2


def check_shared_factor_control():
    orders = (9, 9, 25)
    period = lcm(*orders)
    # Both inputs have 114 coefficients. Degrees 0 and 225 collide in every cyclic placement.
    require(period == 113 + 112 < prod(orders), "bad alias control")
    for increment in ((1, 1, 1), (2, 3, 4), (8, 7, 24)):
        aliased = tuple(period * step % order for step, order in zip(increment, orders, strict=True))
        require(aliased == (0, 0, 0), "shared factors unexpectedly preserved all degrees")

    valid_cyclic, cyclic_trials = recoverable_placements((5,))
    valid_noncyclic, noncyclic_trials = recoverable_placements((3, 3))
    require(valid_cyclic == 4 and valid_noncyclic == 0, "wrong placement counts")
    return cyclic_trials + noncyclic_trials


def main():
    total_axes = 0
    endpoint_checks = 0
    for address_bits in (96, 128, 257, 512, 1024, 2049, 4096):
        widths = balanced_widths(address_bits)
        roots = select_roots(widths)
        volume = check_packing(address_bits, widths, roots)
        orders = tuple(root * root for root in roots)
        parameters = crt_parameters(orders)
        for i in (0, 1, volume // 2, volume - 3, volume - 1):
            for j in (0, 1, 2, volume // 2, volume - 1):
                actual = add_addresses(encode(i, parameters), encode(j, parameters), orders)
                require(decode(actual, parameters) == (i + j) % volume, "wrong CRT endpoint")
                endpoint_checks += 1

        if len(roots) > 1:
            bad_roots = (roots[0], roots[0], *roots[2:])
            try:
                check_packing(address_bits, widths, bad_roots)
            except ValueError as error:
                require(str(error) == "axes share a prime factor", "wrong geometry rejection")
            else:
                raise ValueError("accepted axes sharing a prime factor")

        total_axes += len(roots)
        print(f"k={address_bits} axes={len(roots)} widths={min(widths)}..{max(widths)}")
    products = check_exact_convolution()
    bands = check_band_endpoints()
    placements = check_shared_factor_control()
    print(
        f"PASS_SHORT_ODD_SQUARE_AXES axes={total_axes} crt_endpoints={endpoint_checks} "
        f"coefficient_pairs={products} band_cases={bands} placements={placements}"
    )


if __name__ == "__main__":
    main()
