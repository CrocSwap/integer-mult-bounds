#!/usr/bin/env python3
"""Replay folding, two-sign convolution and the retained padded gate compiler."""

from fractions import Fraction
from math import gcd, prod
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(Path(__file__).resolve().parent),
                str(ROOT / "research/direct-circulant-fourier")]

from one_pass import compile_pass, digits, folded_stride, leading_bound, select_axes
from root_gate_plan import load_compiler, padded_matrix
from spectral import fourier_axis
from square_geometry import square_interval


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_folding():
    count = 0
    for base in range(3, 128, 2):
        for p in range(1, base):
            if gcd(p, base) != 1:
                continue
            original = digits(p, base)
            stride = folded_stride(p, base)
            expected = original[:-1] + (original[-1] + 1, original[-1] - 1) + original[-2::-1]
            if expected[-1] == 1:
                expected = expected[:-2] + (expected[-2] + 1,)
            require(digits(stride, base * base) == expected, "folded expansion")
            count += 1
    axes = select_axes([19, 19, 20, 20])
    require(axes is not None and select_axes([3, 3]) is None, "square selector success/failure")
    for axis, ((order, stride), width) in enumerate(zip(axes, (19, 19, 20, 20), strict=True)):
        low, high = square_interval(width, len(axes), axis)
        require(any(x * x == order for x in range(low, high + 1)), "changed source band")
        require(order % 2 == 1 and max(digits(stride, order)) <= 52, "unsupported folded axis")
        require(all(gcd(order, previous) == 1 for previous, _ in axes[:axis]), "CRT collision")
    return count, axes


def exact_mean(values, stride, prime, root):
    order = len(values)
    chirps = [pow(root, (stride * ((order + 1) // 2) * j * j) % order, prime)
              for j in range(order)]
    scaled = [value * chirp for value, chirp in zip(values, chirps, strict=True)]
    return [chirps[i] * pow(order, -1, prime) *
            sum(scaled[j] * pow(chirps[(i-j) % order], -1, prime) for j in range(order)) % prime
            for i in range(order)]


def check_convolution():
    for order, stride, prime in [(9, 2, 109), (25, 14, 101)]:
        root = next(z for z in range(2, prime) if pow(z, order, prime) == 1
                    and all(pow(z, k, prime) != 1 for k in range(1, order)))
        left = [int(i == 1) for i in range(order)]
        right = [(j * j + j + 9) % prime for j in range(order)]
        x = exact_mean(left, stride, prime, root)
        y = exact_mean(right, stride, prime, root)
        pairs = [a * b % prime for a, b in zip(x, y, strict=True)]
        target = [right[(i-1) % order] for i in range(order)]
        inverse = pow(order, -2, prime)
        require(exact_mean(pairs, -stride, prime, root) ==
                [v * inverse % prime for v in target], "incorrect convolution or normalization")
        require(exact_mean(pairs, -1, prime, root) !=
                [v * inverse % prime for v in target], "wrong inverse stride survived")


def check_q_binomial():
    order, prime, root = 9, 109, 16
    require(pow(root, order, prime) == 1 and pow(root, 3, prime) != 1, "fixture root order")
    stride = pow(root, 2, prime)
    polynomial = [1]
    for k in range(1, order):
        node = pow(stride, k-1, prime)
        old = polynomial + [0]
        polynomial = [(a - node * b) % prime for a, b in zip(old, [0, *polynomial], strict=True)]
        factors = [1 - pow(stride, j, prime) for j in range(1, k + 1)]
        for ell, value in enumerate(polynomial):
            denominator = prod(factors[:ell]) * prod(factors[:k-ell])
            target = (-1)**ell * pow(stride, ell*(ell-1)//2, prime)
            target *= prod(factors) * pow(denominator, -1, prime)
            require(value == target % prime, "Gaussian binomial coefficient")


def apply_mean(compiler, axis, original, order):
    rounded = compiler.exact.rounded
    entered = [rounded(a*b, axis.data_bits) for a, b in zip(axis.entrance, original, strict=True)]
    transformed, _ = compiler.exact.apply(axis.plan, entered, axis.data_bits)
    result = [rounded(a*b, axis.data_bits) for a, b in zip(axis.exit, transformed, strict=True)]
    return result[:order] + list(original[order:])


def check_pass(compiler, stride):
    r, width, bits = 9, 16, 30
    C = compiler.exact.C
    axis = compile_pass(compiler, r, width, stride, bits, radius=8, incoming=5)
    require(axis.inverse_bound * axis.matrix_error <= Fraction(1, 2), "perturbation margin")
    phases = compiler.engine.Phases(bits + 20, compiler.raw[compiler.generator.ORACLE])
    original = [C(Fraction((i + 1) % 7 - 3, 32), Fraction((i * i) % 5 - 2, 32))
                for i in range(width)]
    result = apply_mean(compiler, axis, original, r)
    oracle = [sum((phases.phase(r, stride*i*j) * original[j] for j in range(r)), C()) / r
              for i in range(r)]
    # The phase oracle costs less than 2^(-bits-20) per unit amplitude here.
    oracle.extend(original[r:])
    for actual, reference in zip(result, oracle, strict=True):
        require((actual-reference).norm2() < Fraction(1, 1 << (2*bits+2)),
                "issued circuit exceeds the half-grid comparison allowance")
    require(len(axis.plan.atoms) == 3 * width - 2, "expected one complete root plan")
    return axis


def check_issued_convolution(compiler, forward, backward):
    order, width = 9, 16
    C, rounded = compiler.exact.C, compiler.exact.rounded
    left = [C(int(i == 2)) for i in range(width)]
    right = [C(Fraction(i - 4, 16)) for i in range(width)]
    x = apply_mean(compiler, forward, left, order)
    y = apply_mean(compiler, forward, right, order)
    products = [rounded(a*b, backward.data_bits) for a, b in zip(x, y, strict=True)]
    recovered = apply_mean(compiler, backward, products, order)
    limit = Fraction(1, 1 << 54)
    for k in range(order):
        reference = right[(k-2) % order] / (order * order)
        require((recovered[k] - reference).norm2() <= limit, "rounded convolution mismatch")
    require(recovered[order:] == products[order:], "dirty suffix was not recovered")


def main():
    folds, axes = check_folding()
    check_convolution()
    check_q_binomial()
    compiler = load_compiler(ROOT)
    forward, backward = [check_pass(compiler, stride) for stride in (2, -2)]
    check_issued_convolution(compiler, forward, backward)
    baseline = fourier_axis(compiler, 9, 16, 1, 35)
    require(len(baseline.layers.atoms) == len(forward.plan.atoms), "wrong baseline root count")
    for axis in (forward, backward):
        require(len(axis.plan) == len(baseline.layers), "changed plan-layer count")
        require(sum(map(len, axis.plan)) == sum(map(len, baseline.layers)), "changed plan-gate count")
    print(f"single pass layers={len(forward.plan)} gates={sum(map(len, forward.plan))} "
          f"phase_bits={forward.phase_bits}")
    _, shifted = padded_matrix(compiler, [(0, 0), (1, 0), (0, 0)], 4)
    try:
        leading_bound(compiler, shifted, 3)
    except ValueError as exc:
        require(str(exc) == "singular leading/Schur section", "wrong singularity failure")
    else:
        raise ValueError("a singular leading section was admitted")
    print(f"PASS_ONE_PASS_STRIDED_CHIRP folds={folds} axes={axes} convolution_controls=2")


if __name__ == "__main__":
    main()
