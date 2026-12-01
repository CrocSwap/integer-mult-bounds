"""Replay the width-six construction and its literal XOR/AND gate schedule."""

from itertools import product

WIDTH = 6
ODD = tuple(range(1, 1 << WIDTH, 2))
PAIRS = tuple(product(ODD, repeat=2))
ONES = (1 << len(PAIRS)) - 1
# z has weight zero and can be omitted. Other factors are in increasing degree.
WEIGHTS = ((0b11, 1), (0b111, 11), (0b1011, 14), (0b1101, 9),
           (0b10011, 8), (0b11001, 5), (0b11111, 7))


class Gates:
    """Count a literal circuit while evaluating its wires on every input pair."""

    def __init__(self):
        self.ands = 0
        self.xors = 0

    def and_(self, a, b):
        self.ands += 1
        return a & b

    def xor(self, a, b):
        self.xors += 1
        return a ^ b

    def parity(self, wires):
        assert wires
        value = wires[0]
        for wire in wires[1:]:
            value = self.xor(value, wire)
        return value

    def invoice(self):
        return {"AND": self.ands, "XOR": self.xors}


def encode(g, bits):
    """Return the coefficients of z^s times the monic quartic for this unit."""
    sign, bit2, bit3, bit4, bit5 = bits[1:]
    a = g.xor(bit2, sign)
    b = g.xor(bit3, sign)
    c = g.xor(bit4, bit3)
    d = g.parity([bit5, sign, c, g.and_(b, g.xor(a, c))])
    quartic = [g.parity([c, d, g.and_(a, d)]),
               g.xor(g.and_(a, b), d), b, a, ONES]
    shifted = [g.and_(quartic[0], g.xor(ONES, sign))]
    for low, high in zip(quartic, quartic[1:]):
        shifted.append(g.xor(high, g.and_(sign, g.xor(low, high))))
    return shifted + [sign]


def convolve(g, left, right):
    columns = [[] for _ in range(2 * WIDTH - 1)]
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            columns[i + j].append(g.and_(a, b))
    return [g.parity(column) for column in columns]


def divide(g, coefficients, divisor):
    """One fixed polynomial long division on circuit wires."""
    stage = list(coefficients)
    degree = divisor.bit_length() - 1
    assert len(stage) > degree > 0
    taps = [j for j in range(degree) if divisor >> j & 1]
    for i in range(len(stage) - 1, degree - 1, -1):
        for j in taps:
            target = i - degree + j
            stage[target] = g.xor(stage[target], stage[i])
    return stage[degree:], stage[:degree]


def divisibility_flags(g, coefficients, factor):
    """Test f, f^2, ... by checking successive f-adic digits for zero."""
    degree = factor.bit_length() - 1
    flags = []
    quotient = coefficients
    for _ in range(8 // degree):
        quotient, remainder = divide(g, quotient, factor)
        zero = [g.xor(wire, ONES) for wire in remainder]
        digit_zero = zero[0]
        for wire in zero[1:]:
            digit_zero = g.and_(digit_zero, wire)
        flags.append(g.and_(flags[-1], digit_zero) if flags else digit_zero)
    return flags


def sum_columns(g, columns):
    """Add bit terms by weight, discarding overflow at the given width."""
    result = []
    for i, terms in enumerate(columns):
        # Each compression consumes at least one term from this finite column.
        for _ in range(len(terms)):
            if len(terms) < 2:
                break
            a, b = terms.pop(), terms.pop()
            parity = g.xor(a, b)
            if i + 1 < len(columns):
                carry = g.and_(a, b)
            if terms:
                c = terms.pop()
                terms.append(g.xor(parity, c))
                if i + 1 < len(columns):
                    carry = g.xor(carry, g.and_(parity, c))
            else:
                terms.append(parity)
            if i + 1 < len(columns):
                columns[i + 1].append(carry)
        result.append(terms[0] if terms else 0)
    return result


def decode(g, coefficients):
    columns = [[] for _ in range(4)]
    for factor, weight in WEIGHTS:
        flags = divisibility_flags(g, coefficients, factor)
        for bit, column in enumerate(columns):
            if weight >> bit & 1:
                column.extend(flags)
    a, b, c, d = sum_columns(g, columns)
    lead9, lead10 = coefficients[9:]
    sign = g.xor(lead9, g.and_(lead9, lead10))
    return [ONES, sign, g.xor(a, sign), g.xor(b, sign),
            g.parity([c, b, sign]),
            g.parity([d, c, g.and_(b, g.xor(a, c)), sign])]


def ordinary(g, left, right):
    """Direct truncated schoolbook control using x=1+2a and y=1+2b."""
    columns = [[a, b] for a, b in zip(left[1:], right[1:])]
    for i in range(4):
        for j in range(4 - i):
            columns[i + j + 1].append(g.and_(left[i + 1], right[j + 1]))
    return [ONES] + sum_columns(g, columns)


def bit_planes(side):
    return [sum(((pair[side] >> i) & 1) << j for j, pair in enumerate(PAIRS))
            for i in range(WIDTH)]


def value(wires, lane):
    return sum(((wire >> lane) & 1) << i for i, wire in enumerate(wires))


def remainder(poly, factor):
    for i in range(poly.bit_length() - factor.bit_length(), -1, -1):
        if poly >> (factor.bit_length() - 1 + i) & 1:
            poly ^= factor << i
    return poly


def check_weights():
    factors = (0b10, *(factor for factor, _ in WEIGHTS))
    # A reducible polynomial of degree at most four has a factor of degree 1 or 2.
    irreducible = tuple(
        p for p in range(2, 32)
        if all(remainder(p, f) for f in range(2, 8)
               if 2 * (f.bit_length() - 1) <= p.bit_length() - 1)
    )
    require(factors == irreducible, "irreducible factor list differs")


def scalar_product(left, right):
    result = 0
    for i in range(WIDTH):
        if right >> i & 1:
            result ^= left << i
    return result


def require(ok, message):
    if not ok:
        raise ValueError(message)


def check_pairs(encoded, returned, decoded, control):
    seen = {}
    codes = ({}, {})
    for lane, (x, y) in enumerate(PAIRS):
        a, b = (value(wires, lane) for wires in encoded)
        out = value(returned, lane)
        expected = x * y % 64
        require(out == scalar_product(a, b), (x, y, "literal convolution"))
        require(value(decoded, lane) == expected, (x, y, "decoder"))
        require(value(control, lane) == expected, (x, y, "ordinary control"))
        require(seen.setdefault(out, expected) == expected, (x, y, "collision"))
        for side, unit, code in zip(codes, (x, y), (a, b)):
            require(side.setdefault(unit, code) == code, (unit, "separate encoding"))
    require(codes[0] == codes[1], "the two encoders differ")
    require(set(codes[0].values()) == set(range(16, 32)) | set(range(32, 64, 2)),
            "monic quartic and shifted sheets")
    require(len(seen) == 309, "return census")
    return codes[0], len(seen)


def check_labels(codes):
    for exponent in range(16):
        unit = pow(5, exponent, 64)
        quartic = codes[unit]
        label = 0
        for factor, weight in WEIGHTS:
            factor_power = factor
            for _ in range(4 // (factor.bit_length() - 1)):
                if remainder(quartic, factor_power):
                    break
                label += weight
                factor_power = scalar_product(factor_power, factor)
        require(label % 16 == exponent, (quartic, exponent, "factor label"))
        require(codes[-unit % 64] == quartic << 1, (unit, "sign shift"))


def check_controls(codes):
    require(scalar_product(codes[1], codes[25]) ==
            scalar_product(codes[5], codes[5]), "nontrivial mixed return")
    a = scalar_product(codes[1], codes[31])
    b = scalar_product(codes[3], codes[39])
    require((a, b) == (608, 1632) and (31 >> 4) != ((3 * 39 % 64) >> 4),
            "omitting the highest coefficient must cause a joint-output collision")
    rows = {tuple((x * y >> 4) & 3 for y in ODD) for x in ODD}
    require(len(rows) == len(ODD) and all(len(set(row)) > 1 for row in rows),
            "joint-output lower bound needs 32 distinct nonconstant rows")


def main():
    gates = [Gates() for _ in range(5)]
    left, right = (bit_planes(i) for i in range(2))
    a, b = encode(gates[0], left), encode(gates[1], right)
    returned = convolve(gates[2], a, b)
    decoded = decode(gates[3], returned)
    control = ordinary(gates[4], left, right)
    check_weights()
    codes, distinct = check_pairs((a, b), returned, decoded, control)
    check_labels(codes)
    check_controls(codes)
    require([(g.ands, g.xors) for g in gates] ==
            [(8, 19), (8, 19), (36, 25), (93, 377), (26, 31)], "gate invoice")
    for stage, stage_gates in zip(("left encoder", "right encoder", "convolution",
                                   "decoder", "ordinary control"), gates):
        print(f"{stage}: {stage_gates.invoice()}")
    print(f"PASS width-six odd product: {len(PAIRS)} pairs, {distinct} distinct returns")


if __name__ == "__main__":
    main()
