"""Replay grouped sector products against direct integers and the pinned caller."""

from pathlib import Path
from itertools import product
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "clifford-ternary-product")]

from grouped import fit_groups, multiply_grouped
from multiply import multiply_bits
from operand import recognise_sparse


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def to_bits(value, width):
    return bytes((value >> index) & 1 for index in range(width))


def from_bits(bits):
    return sum(bit << index for index, bit in enumerate(bits))


def ternary_address(address, sites):
    return sum(((address >> index) & 1) * 3**index for index in range(sites))


def make_defect(low_sites, high_sites, low_tables, labels):
    low_words = [
        sum(bit << ternary_address(index, low_sites) for index, bit in enumerate(table))
        for table in low_tables
    ]
    return sum(
        low_words[label] << (3**low_sites * ternary_address(index, high_sites))
        for index, label in enumerate(labels)
    )


def small_products():
    low_tables = ((1, 0, 0, 1), (1, 1, 1, 1))
    selectors = tuple(product(range(2), repeat=4))
    checks = 0
    for labels_a, labels_b in product(selectors, repeat=2):
        a = make_defect(2, 2, low_tables, labels_a)
        b = make_defect(2, 2, low_tables, labels_b)
        evidence = {}
        actual = multiply_grouped(to_bits(a, 81), to_bits(b, 81), high_sites=2, evidence=evidence)
        require(actual is not None and from_bits(actual) == a * b, "small product mismatch")
        require(evidence["type_pairs"] == len(set(labels_a)) * len(set(labels_b)), "pair counts")
        checks += 1
    return checks


def make_large_defects():
    low_tables = (
        (1,) * 16,
        tuple((x & 1) ^ ((x >> 1) & (x >> 2) & 1) for x in range(16)),
    )
    labels_a = [(x & 1) ^ ((x >> 1) & (x >> 2) & 1) for x in range(16)]
    labels_b = [(x >> 3) ^ (x & (x >> 1) & 1) for x in range(16)]
    a = make_defect(4, 4, low_tables, labels_a)
    b = make_defect(4, 4, low_tables, labels_b)
    width = 3**8
    for value in (a, b):
        require(recognise_sparse(to_bits(value, width), 8) is None, "not a single global chart")
    return a, b, width


def compare_large(a, b, width, signs, shift):
    left, right = to_bits(a, width), to_bits(b, width)
    evidence, baseline = {}, {}
    actual = multiply_grouped(left, right, evidence=evidence)
    original = multiply_bits(left, right, evidence=baseline)
    require(actual is not None and from_bits(actual) == a * b, "large product mismatch")
    require(actual == original, "grouped word differs from the pinned output")
    require(baseline["route"] == "clifford-sectors", "pinned caller took a different route")
    require(baseline["delivery"]["pairs"] == evidence["geometric_pairs"] == 256,
            "pinned caller did not use all 256 pairs")
    require(evidence["type_pairs"] == 4, "grouped caller did not reuse the low products")
    require(evidence["negative_shifts"] > 0, "no signed cancellation exercised")
    require(evidence["nonzero_carries"] > 0, "no inter-block carry exercised")
    require(evidence["template_signs"] == signs, "dense template signs")
    require(evidence["template_shifts"] == (shift, shift), "dense template shifts")


def rejected_inputs():
    low_tables = ((1, 1, 1, 1), (1, 0, 1, 0), (1, 1, 0, 0))
    triple = make_defect(2, 2, low_tables, (0, 1, 2, 0))
    non_quadratic = [(x & 1) ^ ((x >> 1) & (x >> 2) & (x >> 3) & 1) for x in range(16)]
    unsuitable = make_defect(4, 4, low_tables, non_quadratic)
    for value, sites, high in ((triple, 4, 2), (unsuitable, 8, 4), (4, 4, 2)):
        bits = to_bits(value, 3**sites)
        require(fit_groups(bits, sites, high_sites=high) is None, "invalid grouping accepted")
        require(multiply_grouped(bits, bits, high_sites=high) is None, "invalid caller admitted")
    evidence = {}
    require(multiply_grouped(b"", b"", evidence=evidence) == b"\0", "empty product")
    require(evidence["type_pairs"] == 0, "empty product used a pair")


def main():
    count = small_products()
    a, b, width = make_large_defects()
    compare_large(a, b, width, (1, 1), 0)
    period = 16
    repetitions = width // period
    geometric = sum(1 << (period * index) for index in range(repetitions))
    dense_a = 0xA16B * geometric + (a << period)
    dense_b = 0xB2D5 * geometric - (b << period)
    compare_large(dense_a, dense_b, width, (1, -1), period)
    rejected_inputs()
    print(f"PASS grouped Clifford sectors: {count} small products, 2 large products, 3 rejection controls")
    print("Both large products: 4 grouped low products versus 256 pinned low products")


if __name__ == "__main__":
    main()
