"""Lower exact two-wire gates and replay every cut of the resulting word."""

from fractions import Fraction
from itertools import product
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "research/direct-circulant-fourier"))
from root_gate_plan import chain, compile_padded_root, load_compiler, paired_layer, swap_word


def upper_three(t, imaginary_unit):
    """Execution order for a three-H unit upper shear on |t| <= 1."""
    if t.norm2() > 1:
        raise ValueError("Shear coefficient exceeds the unit disk")
    u = Fraction(1, 2) + t / 8
    v = imaginary_unit * (Fraction(1, 2) - t / 8)
    return [
        (1 / (4 * (u * u - v * v)), 1),
        (1, -v / u),
        ((u + v) / 2, (u - v) / 2),
        (4 * u, 1 / (2 * v)),
    ]


def lower_pair(gate, exact):
    """Return eleven diagonals with one unnormalized H between neighbors."""
    if gate.shape != (2, 2):
        raise ValueError("Expected a two-wire gate")
    i, j = max(product(range(2), repeat=2), key=lambda ij: gate[ij].norm2())
    a, b = gate[i][j], gate[i][1 - j]
    c, d = gate[1 - i][j], gate[1 - i][1 - j]
    if a * d == b * c:
        raise ValueError("Singular two-wire gate")
    imaginary_unit = exact.C(0, 1)
    upper_ratio = b / a
    result = chain(swap_word(j != 0), upper_three(upper_ratio, imaginary_unit))
    result = chain(result, [(a, d - c * upper_ratio)])
    result = chain(result, upper_three(c / a, imaginary_unit)[::-1])
    return chain(result, swap_word(i != 0))


def squared_bounds(rows):
    """Return squared Frobenius norms of a two-by-two map and its inverse."""
    (a, b), (c, d) = rows
    scale = a.norm2() + b.norm2() + c.norm2() + d.norm2()
    determinant = (a * d - b * c).norm2()
    if determinant == 0:
        raise ValueError("Singular intermediate prefix")
    return scale, scale / determinant


def check_word(gate, word, exact):
    """Apply the emitted word on both basis vectors and check every physical cut."""
    if len(word) != 11:
        raise ValueError("Expected ten H factors")
    # Frobenius-squared bounds can exceed the operator-squared bounds by two.
    limit = 2 * (2**39)**2 * max(1, *squared_bounds(gate))
    row_a, row_b = (exact.C(1), exact.C()), (exact.C(), exact.C(1))
    for cut, (u, v) in enumerate(word):
        if cut:
            paired = tuple(zip(row_a, row_b, strict=True))
            row_a = tuple(x + y for x, y in paired)
            row_b = tuple(x - y for x, y in paired)
            if max(squared_bounds((row_a, row_b))) > limit:
                raise ValueError("Prefix after H exceeds the proof bound")
        row_a = tuple(u * x for x in row_a)
        row_b = tuple(v * x for x in row_b)
        if max(squared_bounds((row_a, row_b))) > limit:
            raise ValueError("Prefix after diagonal exceeds the proof bound")
    if (row_a, row_b) != tuple(map(tuple, gate)):
        raise ValueError("Pair word differs from its exact target")


def check_synthetic(exact):
    C, Mat = exact.C, exact.Mat
    tiny = Fraction(1, 1 << 100)
    slopes = (C(), C(1), C(-1), C(0, 1), C(0, -1), C(tiny, -tiny))
    count = 0
    for u, v, pivot, row, col in product(
        slopes, slopes, (tiny, Fraction(3, 2)), range(2), range(2)
    ):
        # The unique largest entry moves through each of the four pivot routes.
        a = C(4, 3)
        b, c = u * a / 4, v * a / 4
        d = c * b / a + pivot
        rows = [[a, b], [c, d]]
        if row:
            rows.reverse()
        if col:
            rows = [r[::-1] for r in rows]
        gate = Mat(rows)
        check_word(gate, lower_pair(gate, exact), exact)
        count += 1
    for t in slopes:
        for gate in (Mat([[1, t], [0, 1]]), Mat([[1, 0], [t, 1]])):
            check_word(gate, lower_pair(gate, exact), exact)
            count += 1
    for gate in (exact.eye(2), Mat([[0, 1], [1, 0]]), Mat([[1, 1], [1, -1]])):
        check_word(gate, lower_pair(gate, exact), exact)
        count += 1
    for bad in (Mat([[1, 2], [2, 4]]), Mat([[0, 0], [0, 0]]), Mat([[1]])):
        try:
            lower_pair(bad, exact)
        except ValueError as exc:
            if str(exc) not in ("Singular two-wire gate", "Expected a two-wire gate"):
                raise
        else:
            raise ValueError("Invalid gate accepted")
    wrong = lower_pair(exact.eye(2), exact)
    wrong[2] = (-wrong[2][0], wrong[2][1])
    try:
        check_word(exact.eye(2), wrong, exact)
    except ValueError as exc:
        if str(exc) != "Pair word differs from its exact target":
            raise
    else:
        raise ValueError("Incorrect diagonal sign went undetected")
    return count


def check_plans(compiler):
    # Dyadic circulant columns with a strict accretivity margin.
    f = Fraction
    fixtures = (
        (4, [(1, 0), (f(1, 8), f(1, 16)), (f(-1, 16), f(1, 8))]),
        (8, [(f(23, 16), 0), (f(-1, 4), f(1, 16)),
             (f(17, 16), 0), (f(-1, 4), f(-1, 16))]),
    )
    checked = set()
    layers = 0
    for width, column in fixtures:
        plan, _ = compile_padded_root(compiler, column, width, 36, margin=f(1, 8))
        layers += len(plan)
        if len(plan) > 1024:
            raise ValueError("Fixture exceeded its declared layer budget")
        for layer in plan:
            pairs = paired_layer(layer, width, compiler.exact)
            if sorted(i for wires, _ in pairs for i in wires) != list(range(width)):
                raise ValueError("Lowered matching does not partition the field")
            for _, gate in pairs:
                key = tuple((v.re, v.im) for row in gate for v in row)
                if key not in checked:
                    check_word(gate, lower_pair(gate, compiler.exact), compiler.exact)
                    checked.add(key)
    if not checked or not layers:
        raise ValueError("Compiler coverage is empty")
    return len(checked), layers


if __name__ == "__main__":
    compiler = load_compiler(ROOT)
    synthetic = check_synthetic(compiler.exact)
    issued, layers = check_plans(compiler)
    print(f"PASS_SHORT_HADAMARD_PAIR synthetic={synthetic} issued={issued} layers={layers} H=10")
