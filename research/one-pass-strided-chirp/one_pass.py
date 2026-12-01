"""Select bounded-type square axes and compile a certified chirp pass."""

from dataclasses import dataclass
from fractions import Fraction
from math import gcd

from root_gate_plan import padded_matrix
from square_geometry import square_interval


def digits(numerator, denominator):
    """Canonical positive partial quotients of a reduced fraction in (0, 1)."""
    if not 0 < numerator < denominator or gcd(numerator, denominator) != 1:
        raise ValueError("Expected a reduced proper fraction")
    result = []
    for _ in range(2 * denominator.bit_length()):
        digit, remainder = divmod(denominator, numerator)
        result.append(digit)
        if remainder == 0:
            return tuple(result)
        denominator, numerator = numerator, remainder
    raise ArithmeticError("Euclidean division exceeded its iteration bound")


def folded_stride(numerator, base):
    length = len(digits(numerator, base))
    return numerator * base + (-1)**length


def select_axes(widths):
    """Use the source square bands, retaining only bases with a bounded stride."""
    axes = []
    used = 2
    for axis, width in enumerate(widths):
        low, high = square_interval(width, len(widths), axis)
        for base in range(low | 1, high + 1, 2):
            if gcd(used, base) != 1:
                continue
            witness = next((p for p in range(1, base)
                            if gcd(p, base) == 1 and max(digits(p, base)) <= 51), None)
            if witness is not None:
                axes.append((base * base, folded_stride(witness, base)))
                used *= base
                break
        else:
            return None
    return axes


@dataclass(frozen=True)
class ChirpPass:
    entrance: tuple
    exit: tuple
    plan: list
    data_bits: int
    inverse_bound: Fraction
    matrix_error: Fraction
    phase_bits: int


def chirp_matrix(compiler, order, width, stride, precision):
    """Generate the dyadic column and a component-norm error bound."""
    phases = compiler.engine.Phases(precision, compiler.raw[compiler.generator.ORACLE])
    scale, _ = compiler.engine.inverse_sqrt_box(order, precision)
    half = (order + 1) // 2
    chirps = tuple(phases.phase(order, stride * half * j * j) for j in range(order))
    rounded = compiler.exact.rounded
    column = [rounded(scale * value.conjugate(), precision) for value in chirps]
    _, matrix = padded_matrix(compiler, [(z.re, z.im) for z in column], width)
    return matrix, chirps, scale, Fraction(4 * order, 1 << precision)


def leading_bound(compiler, matrix, order):
    """Bound the inverse of every leading section, including the identity tail."""
    full = compiler.full
    bound = Fraction(1)
    for length in range(1, order + 1):
        inverse = full.solve(matrix[:length, :length], full.Matrix(compiler.exact.eye(length)))
        bound = max(bound, full.norm_upper(inverse))
    return bound


def compile_pass(compiler, order, width, stride, bits, radius, incoming=0):
    """Generate one padded core and the diagonals for the strided Fourier mean."""
    if order < 3 or order % 2 == 0 or gcd(stride, order) != 1:
        raise ValueError("Expected an odd order and a unit stride")
    if width < order or width & (width - 1) or bits < 1 or radius < 1 or incoming < 0:
        raise ValueError("Invalid padded width, precision or input radius")

    full = compiler.full
    guard = width.bit_length() + max(1, compiler.exact.ceil_log2(radius)) + 10
    # All units satisfy the crude Vandermonde bound used for the retry cap.
    cap = guard + 8 * (order + 1) * order.bit_length()
    for attempt in range(cap.bit_length() + 1):
        precision = bits + min(cap, guard << attempt)
        matrix, chirps, scale, error = chirp_matrix(compiler, order, width, stride, precision)
        try:
            inverse = leading_bound(compiler, matrix, order)
        except ValueError as exc:
            if str(exc) != "singular leading/Schur section":
                raise
            continue
        if inverse * error <= Fraction(1, 2):
            break
    else:
        raise ArithmeticError("Could not certify the leading sections")

    budget = full.allocation(width, max(Fraction(1), full.norm_upper(matrix)),
                             inverse, 2 * radius, bits + 5, incoming)
    plan = full.Full(budget, compiler.raw).plan(matrix)
    holes = (compiler.exact.C(1),) * (width - order)
    return ChirpPass(chirps + holes, tuple(scale * value for value in chirps) + holes,
                     plan, budget["data_bits"], inverse, error, precision)
