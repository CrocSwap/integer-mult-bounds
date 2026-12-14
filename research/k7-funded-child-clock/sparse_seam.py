"""Exact compressed integers for the ten dispatch tests in #8101.

Use with assertions enabled. No changes to the production program on disk.
Only powers of two, their sparse sums and the particular divisions at the
dispatch seam are supported. Every constructed division has a checked witness.
"""

from functools import total_ordering
from hashlib import sha256
from inspect import getsource
from pathlib import Path
from runpy import run_path
import sys


def integer(n):
    if isinstance(n, Sparse):
        return n
    assert isinstance(n, int)
    return Sparse((0, n))


@total_ordering
class Sparse:
    """Finite signed sum of c * 2**e, stored by exponent."""

    def __init__(self, *terms):
        coefficients = {}
        for e, c in terms:
            assert isinstance(e, int) and e >= 0 and isinstance(c, int)
            coefficients[e] = coefficients.get(e, 0) + c
        self.terms = {e: c for e, c in coefficients.items() if c}

    def sign(self):
        carry = previous = 0
        sticky = False
        for e, c in sorted(self.terms.items()):
            gap = e - previous
            # Arithmetic right shift is floor division, even on negative carries.
            # Its nonnegative residue is nonzero iff v2(carry) < gap.
            if carry and (carry & -carry).bit_length() <= gap:
                sticky = True
            carry = (carry >> gap) + c
            previous = e
        return -1 if carry < 0 else int(carry > 0 or sticky)

    def __add__(self, other):
        return Sparse(*self.terms.items(), *integer(other).terms.items())

    def __neg__(self):
        return Sparse(*((e, -c) for e, c in self.terms.items()))

    def __sub__(self, other):
        return self + (-integer(other))

    def __mul__(self, other):
        return Sparse(*((e + f, c * d) for e, c in self.terms.items()
                        for f, d in integer(other).terms.items()))

    def __eq__(self, other):
        return (self - other).sign() == 0

    def __lt__(self, other):
        return (self - other).sign() < 0

    def __le__(self, other):
        return (self - other).sign() <= 0

    def exponent(self):
        assert len(self.terms) == 1
        e, = self.terms
        assert self.terms[e] == 1
        return e

    def __lshift__(self, exponent):
        assert self.exponent() == 0
        return Sparse((exponent, 1))

    def __pow__(self, exponent):
        assert isinstance(exponent, int) and exponent >= 0
        return ONE << (self.exponent() * exponent)

    def bit_length(self):
        return self.exponent() + 1

    def bit_count(self):
        self.exponent()
        return 1

    def division(self, divisor, quotient):
        remainder = self - quotient * divisor
        if remainder < 0:
            quotient = quotient - 1
            remainder = remainder + divisor
        assert 0 <= remainder < divisor and quotient * divisor + remainder == self
        return quotient, remainder

    def __divmod__(self, divisor):
        # Layout short and longer. The power case is exact binary shift.
        if len(divisor.terms) == 1:
            shift = divisor.exponent()
            q = Sparse(*((e - shift, c) for e, c in self.terms.items() if e >= shift))
        else:
            # (2**p + 1) / (2**b + 1) by finite alternating expansion.
            p, b = max(self.terms), max(divisor.terms)
            assert p >= b > 0
            assert self == (ONE << p) + 1 and divisor == (ONE << b) + 1
            q = Sparse(*((p - j*b, (-1)**(j-1)) for j in range(1, p//b + 1)))
        return self.division(divisor, q)

    def __floordiv__(self, divisor):
        if len(divisor.terms) == 1:
            return divmod(self, divisor)[0]
        # This quotient is consumed only by the direct-vs-compiled comparison.
        return Floor(self, divisor)


ONE = integer(1)


class Floor:
    def __init__(self, numerator, denominator, negative=False):
        assert denominator > 0
        self.n, self.d, self.negative = numerator, denominator, negative

    def __neg__(self):
        return Floor(self.n, self.d, not self.negative)

    def __le__(self, k):
        if self.negative:
            return self.n >= -(self.d * k)
        return self.n < self.d * (k + 1)


def small_checks():
    for p in range(2, 33):
        for b in range(1, p):
            for delta in (0, 1):
                w, d = (ONE << p) + delta, (ONE << b) + delta
                x, y = (1 << p) + delta, (1 << b) + delta
                q, r = divmod(w, d)
                assert q == x // y and r == x % y
                c = -(-w // (ONE << b))
                assert c == (w + (ONE << b) - 1) // (ONE << b)
                assert c == -(-x // (1 << b))
                for k in (-(-x // y) - 1, -(-x // y)):
                    assert (-(-w // d) <= k) == ((w + d - 1) // d <= k) == (x <= y*k)
    # A corrupted short length must fail the quotient/remainder certificate.
    try:
        integer(17).division(integer(5), integer(2))
    except AssertionError:
        pass
    else:
        raise AssertionError("Accepted an invalid quotient")


def compressed(function, shifts):
    source = getsource(function)
    assert source.count("1 <<") == shifts
    if function.__name__ == "verify_stage":
        assert source.count("DyadicWidth(1 << log_width)") == 1
        source = source.replace("DyadicWidth(1 << log_width)", "(1 << log_width)")
    source = source.replace("1 <<", "_seam_one <<")
    environment = function.__globals__
    environment["_seam_one"] = ONE
    names = {}
    exec(compile(source, function.__code__.co_filename, "exec"), environment, names)
    return names[function.__name__]


def install_sparse(namespace):
    import ordinary_carrier as carrier

    assert __debug__
    assert sha256(Path(carrier.__file__).read_bytes()).hexdigest() == (
        "aa1a64d48daf22f3918922481899a460dfe8e70268388e41f133279bc78f141d"
    )
    small_checks()
    original = namespace["verify_stage"]
    original_body = carrier.stage_body
    sparse = compressed(original, 7)
    sparse_body = compressed(original_body, 2)

    def verify_stage(profile, cuts, number, log_width):
        assert carrier.stage_body is original_body
        try:
            carrier.stage_body = sparse_body
            result = sparse(profile, cuts, number, log_width)
        finally:
            carrier.stage_body = original_body
        if log_width <= 5_000_000:
            assert result == original(profile, cuts, number, log_width)
        return result

    namespace["check"].__globals__["verify_stage"] = verify_stage


if __name__ == "__main__":
    sys.argv = sys.argv[1:]
    seam = run_path(sys.argv[0])
    install_sparse(seam)
    seam["check"]()
