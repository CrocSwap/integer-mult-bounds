"""Group low Clifford products by affine-quadratic high selectors."""

from dataclasses import dataclass
from functools import partial

from contraction import joint, product_passes, project
from delivery import deliver
from multiply import geometry
from operand import Operand, cantor_flags, recognise_sparse
from sectors import control_sites, recognise_sectors
from templates import admit, assemble, pack, plus, trim, unpack

MAX_TYPES = 2


@dataclass(frozen=True)
class Group:
    low: Operand
    selector: Operand


def fit_groups(raw, sites, *, high_sites):
    """Certify the low supports and a high selector for each nonzero type."""
    sectors = recognise_sectors(raw, sites, high_sites)
    if sectors is None:
        return None
    distinct = []
    labels = []
    for low in sectors.charts:
        if low.zero:
            labels.append(-1)
            continue
        if low not in distinct:
            if len(distinct) == MAX_TYPES:
                return None
            distinct.append(low)
        labels.append(distinct.index(low))

    groups = []
    for index, low in enumerate(distinct):
        remaining = iter(labels)
        selector_bits = bytes(
            next(remaining) == index if valid else 0
            for valid in cantor_flags(high_sites)
        )
        selector = recognise_sparse(selector_bits, high_sites)
        if selector is None:
            return None
        groups.append(Group(low, selector))
    return tuple(groups)


def signed_weight(chart, digits, sign):
    """Return the signed shift at one high address, or zero by returning None."""
    exponent = 0
    for remaining, digit in zip(range(len(digits), 0, -1), digits, strict=True):
        chart, extra = project(chart, remaining, digit)
        exponent += extra
    if chart is None:
        return None
    if 0 in chart.phase:
        sign = -sign
    return sign, exponent


def grouped_pair(left, right, stats):
    """Carry one type-pair contribution in base 2**block_width."""
    low_bits = deliver(product_passes(left.low, right.low))
    low_product = pack(low_bits)
    high_sites = left.selector.m
    block_width = 3 ** left.low.m
    radix_mask = (1 << block_width) - 1
    signed_charts = tuple(
        (joint(left.selector, right.selector, a, b), -1 if a != b else 1)
        for a, b in ((False, False), (True, False), (False, True), (True, True))
    )
    output = bytearray()
    carry = 0
    for address in range(3**high_sites):
        digits = [0] * high_sites
        suffix = address
        for index in range(high_sites - 1, -1, -1):
            suffix, digits[index] = divmod(suffix, 3)
        numerator = 0
        for chart, sign in signed_charts:
            weight = signed_weight(chart, digits, sign)
            if weight is not None:
                direction, exponent = weight
                numerator += direction * (low_product << exponent)
                stats["negative_shifts"] += int(direction < 0)
        coefficient, remainder = divmod(numerator, 4)
        if coefficient < 0 or remainder:
            raise ArithmeticError("High-selector numerator must be nonnegative and divisible by four")
        carry += coefficient
        output.extend(unpack(carry & radix_mask, block_width))
        carry >>= block_width
        stats["nonzero_carries"] += int(carry != 0)
    output.extend(unpack(carry, carry.bit_length()))
    return trim(output)


def multiply_grouped(left, right, *, high_sites=None, evidence=None):
    """Return canonical literal product bits, or None if the grouping fails."""
    if any(bit not in (0, 1) for bits in (left, right) for bit in bits):
        raise ValueError("Use bytes containing literal zero and one bits")
    sites, width, count = geometry(max(1, len(left), len(right)))
    if high_sites is None:
        high_sites = control_sites(sites)
    fit = partial(fit_groups, high_sites=high_sites)
    a = admit(left, sites, width, count, fit)
    b = admit(right, sites, width, count, fit) if a is not None else None
    if a is None or b is None:
        return None

    stats = dict(geometric_pairs=4**high_sites, type_pairs=0,
                 negative_shifts=0, nonzero_carries=0,
                 template_signs=(a.sign, b.sign), template_shifts=(a.shift, b.shift))
    sparse = b"\0"
    for group_a in a.chart:
        for group_b in b.chart:
            sparse = plus(sparse, grouped_pair(group_a, group_b, stats))
            stats["type_pairs"] += 1
    result = assemble(sparse, a, b, width, count)
    if evidence is not None:
        evidence.update(stats)
    return result
