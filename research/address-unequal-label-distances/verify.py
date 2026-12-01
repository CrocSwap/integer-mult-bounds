"""Check finite examples of the unequal-distance label proof."""

from collections import Counter
from collections.abc import Iterator
from fractions import Fraction
from itertools import combinations, product
from math import comb


Word = tuple[int, ...]
Rectangle = tuple[tuple[Word, ...], tuple[Word, ...]]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(message)


def tensor_coefficients(width: int, distance: int) -> tuple[int, ...]:
    return tuple(
        (comb(width - degree, distance - degree) + (degree == 0)) % 2
        for degree in range(distance + 1)
    )


def verify_distance_polynomial() -> int:
    count = 0
    for width in range(1, 33):
        for distance in range(1, width + 1):
            coeffs = tensor_coefficients(width, distance)
            gap = width - distance
            power = distance & -distance
            degree = 0 if distance & gap else 1 + gap % power
            require(coeffs.index(1) == degree, "wrong least tensor degree")
            for differing in range(width + 1):
                value = sum(
                    coeffs[k] * comb(width - differing, k - differing)
                    for k in range(differing, distance + 1)
                ) % 2
                require(value == (differing in (0, distance)), "wrong distance support")
                count += 1
    return count


def hamming(left: Word, right: Word) -> int:
    return sum(x != y for x, y in zip(left, right, strict=True))


def rank_binary(rows: tuple[int, ...]) -> int:
    pivots = [0] * len(rows)
    for row in rows:
        for _ in pivots:
            if row == 0:
                break
            lead = row.bit_length() - 1
            if pivots[lead] == 0:
                pivots[lead] = row
                break
            row ^= pivots[lead]
    return sum(pivot != 0 for pivot in pivots)


def jordan_rank(active: int, coeffs: tuple[int, ...]) -> int:
    """Rank on a tensor of active two-element chains; other sites are zero."""
    size = 1 << active
    support = {k for k, coefficient in enumerate(coeffs) if coefficient}
    rows = tuple(
        sum(1 << y for y in range(size) if x & y == x and (y ^ x).bit_count() in support)
        for x in range(size)
    )
    return rank_binary(rows)


def direct_outer_rank(words: tuple[Word, ...], ho: int, di: int, do: int) -> int:
    labels = tuple(product(words, repeat=ho))
    rows = []
    for x in labels:
        row = 0
        for j, y in enumerate(labels):
            distances = tuple(hamming(u, v) for u, v in zip(x, y, strict=True))
            if x == y or (distances.count(di) == do and distances.count(0) == ho - do):
                row |= 1 << j
        rows.append(row)
    return rank_binary(tuple(rows))


def verify_ranks() -> tuple[int, ...]:
    results = []
    for q, hi, di, ho, do in ((2, 3, 2, 7, 4), (4, 3, 2, 7, 4),
                              (2, 7, 4, 3, 2), (2, 7, 6, 5, 4),
                              (2, 6, 4, 5, 4), (2, 3, 2, 3, 2),
                              (2, 2, 2, 4, 4)):
        words = tuple(product(range(q), repeat=hi))
        rows = tuple(
            sum(1 << j for j, y in enumerate(words) if hamming(x, y) in (0, di))
            for x in words
        )
        for row in rows:
            square_row = 0
            for j, source in enumerate(rows):
                if row >> j & 1:
                    square_row ^= source
            require(square_row == 0, "inner transfer must square to zero")
        inner_rank = rank_binary(rows)
        inner_degree = tensor_coefficients(hi, di).index(1)
        require(inner_rank >= q ** (hi - inner_degree), "inner rank below projection bound")

        n0 = len(words)
        outer_coeffs = tensor_coefficients(ho, do)
        outer_degree = outer_coeffs.index(1)
        rank = sum(
            comb(ho, k) * inner_rank**k * (n0 - 2 * inner_rank)**(ho - k)
            * jordan_rank(k, outer_coeffs)
            for k in range(ho + 1)
        )
        require(rank >= q ** (hi * ho - inner_degree * outer_degree),
                "outer rank below projection bound")
        if hi == 2 * di - 1 and ho == 2 * do - 1:
            require(rank <= comb(hi, di)**do * comb(ho, do) * q ** (hi * ho - di * do),
                    "dyadic rank above monomial bound")
        if n0**ho <= 512:
            require(rank == direct_outer_rank(words, ho, di, do),
                    "Jordan-block rank disagrees with explicit outer transfer")
        results.append(rank)
    return tuple(results)


def inner_rectangles() -> Iterator[Rectangle]:
    """Enumerate directed rectangles for distance two on three four-letter sites."""
    letters = range(4)
    splits = (
        ((0, 1), (2, 3)), ((2, 3), (0, 1)),
        ((0,), (1,)), ((1,), (0,)), ((2,), (3,)), ((3,), (2,)),
    )
    for (anchor, split), common, x, y, (left, right) in product(
        combinations(range(3), 2), letters, letters, letters, splits
    ):
        if x == y:
            continue
        source, destination = [(common,)] * 3, [(common,)] * 3
        source[anchor], destination[anchor] = (x,), (y,)
        source[split], destination[split] = left, right
        yield tuple(product(*source)), tuple(product(*destination))


def verify_rectangles() -> Rectangle:
    """Check partition and incidence independently against Hamming distances."""
    rectangles = tuple(inner_rectangles())
    words = tuple(product(range(4), repeat=3))
    actual = Counter((x, y) for left, right in rectangles for x in left for y in right)
    expected = {(x, y): 1 for x in words for y in words if hamming(x, y) == 2}
    require(actual == expected, "directed rectangles must partition the far support")
    for side in range(2):
        incidence = Counter(word for rectangle in rectangles for word in rectangle[side])
        require(incidence == dict.fromkeys(words, 18), "wrong first-bit incidence")
    return rectangles[0]


def verify_geometry(rectangle: Rectangle) -> int:
    left, right = rectangle
    common = ((0, 0, 0),)
    source_slots = (left, right, common, left, common, right, common)
    dest_slots = (right, left, common, right, common, left, common)
    source, dest = tuple(product(*source_slots)), tuple(product(*dest_slots))
    endpoints = tuple((v, 1) for v in source) + tuple((v, -1) for v in dest)
    crossings = 0
    for (v, sign_v), (w, sign_w) in product(endpoints, repeat=2):
        far = sum(hamming(x, y) == 2 for x, y in zip(v, w, strict=True))
        require(sign_v * sign_w * (2 - Fraction(4, 4) * far) == 2,
                "unequal distance gives the wrong oriented Gram block")
        if sign_v != sign_w:
            require(sign_v * sign_w * (2 - Fraction(4, 2) * far) != 2,
                    "inner-distance denominator mutation escaped")
            crossings += 1

    a, b = tuple(enumerate(source[0])), tuple(enumerate(dest[0]))
    anchor_difference = Counter(a)
    anchor_difference.subtract(b)
    for word, sign in endpoints:
        features = tuple(enumerate(word))
        direct = Counter(features + features)
        direct.subtract(a + b)
        reserve = Counter({key: sign * value for key, value in anchor_difference.items()})
        reserve.update(features + features)
        anchors = a if sign == 1 else b
        reserve.subtract(anchors + anchors)
        require(direct == reserve, "reserve-only cross column has the wrong orientation")
    return crossings


def verify_phases() -> None:
    scales = tuple(Fraction(2) ** exponent for exponent in range(-4, 5))
    for numerator in range(3, 25):
        cube = Fraction(numerator, 4)
        best = min(1 / a + 2 / b + a * b * cube / 3 for a, b in product(scales, repeat=2))
        expected = 2 + 2 * cube / 3 if cube <= 3 else 3 + cube / 3
        require(best == expected, "wrong phase minimum over independent scales")
        symmetric = min(3 / a + a * a * cube / 3 for a in scales)
        require(symmetric == min(3 + cube / 3, Fraction(3, 2) + 4 * cube / 3),
                "wrong symmetric phase minimum")
    require(Fraction(64, 3) > Fraction(125, 6), "wrong worst mixed phase")
    require(Fraction(64, 3) < Fraction(343, 12), "no strict worst-phase improvement")


def invoice(width: int, a: int, b: int) -> tuple[int, int, int, int]:
    ab = a * b
    numerator = width + 2 * ab - 2
    t = (numerator + ab - 1) // ab
    require(ab * (t - 1) < numerator <= ab * t, "rank guard is off by one")
    q = 1 << t
    dimension = 4 + 2 * (2 * b - 1) * q ** (2 * a - 1)
    incidence = comb(2 * b - 1, b) * (comb(2 * a - 1, a) * (q - 1) * t**(a - 1))**b
    return dimension * (1 + incidence), a, b, t


def verify_invoice() -> None:
    degrees = tuple(1 << exponent for exponent in range(1, 8))
    symmetric = min(invoice(65536, d, d) for d in degrees)
    mixed = min(symmetric, *(invoice(65536, d, 2 * d) for d in degrees[:-1]))
    same_charge, *same_choice = symmetric
    mixed_charge, *mixed_choice = mixed
    require(same_choice == [32, 32, 66], "wrong finite symmetric optimum")
    require(mixed_choice == [16, 32, 130], "wrong finite mixed optimum")
    require((mixed_charge << 1713) <= same_charge < (mixed_charge << 1714),
            "wrong exact finite charge comparison")


def main() -> None:
    evaluations = verify_distance_polynomial()
    ranks = verify_ranks()
    crossings = verify_geometry(verify_rectangles())
    verify_phases()
    verify_invoice()
    print(f"PASS_UNEQUAL_LABEL_DISTANCES distance_evaluations={evaluations} "
          f"outer_ranks={ranks} oriented_crossings={crossings} "
          "finite_majorant_ratio=[2^1713,2^1714)")


if __name__ == "__main__":
    main()
