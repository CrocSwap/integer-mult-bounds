"""Check the binary prefix bound and the packet examples. Apache-2.0."""

from collections import Counter
from functools import cache
from itertools import product


def require(test, label):
    if not test:
        raise ValueError(label)


def unit(n):
    return tuple(1 << i for i in range(n))


def add(a, b):
    return tuple(x ^ y for x, y in zip(a, b, strict=True))


def act(rows, x):
    return sum(((row & x).bit_count() % 2) << i for i, row in enumerate(rows))


def rank(rows):
    basis = {}
    for v in rows:
        while v:
            j = v.bit_length()
            if j not in basis:
                basis[j] = v
                break
            v ^= basis[j]
    return len(basis)


def mul(a, b):
    cols = [act(b, e) for e in unit(len(b))]
    return tuple(sum(((v & x).bit_count() % 2) << j for j, x in enumerate(cols))
                 for v in a)


def outer(u, v, n):
    return tuple(v if u & e else 0 for e in unit(n))


@cache
def score(a):
    n = len(a)
    square = mul(a, a)
    shift = add(a, unit(n))
    twice = n - rank(add(square, shift))
    require(twice % 2 == 0, "quadratic parity")
    return 2 * (rank(a) + n - rank(shift)) - rank(square) + twice // 2


@cache
def count_score(a):
    # Count solutions directly. Use no row reduction or matrix products.
    vals = [(x, act(a, x), act(a, act(a, x))) for x in range(1 << len(a))]
    sizes = [len({y for _, y, _ in vals}), sum(x == y for x, y, _ in vals),
             len({z for _, _, z in vals}), sum(x ^ y == z for x, y, z in vals)]
    r, f, s, q = [k.bit_length() - 1 for k in sizes]
    return 2 * (r + f) - s + q // 2


def local():
    full, thin = Counter(), Counter()
    for a in product(range(8), repeat=3):
        before = a + (0,)
        require(score(before) == count_score(before), "prefix")
        for h in range(16):
            after = add(add(before, (2, 0, 0, 0)), outer(h, 4, 4))
            delta = score(after) - score(before)
            require(delta == count_score(after) - count_score(before), "FULL")
            full[delta] += 1
        for h in range(1, 8):
            after = add(a, outer(h, 4, 3))
            require(score(after) == count_score(after), "THIN")
            thin[score(after) - score(a)] += 1
    require(full.total() == 8192 and max(full) == 5, "FULL bound")
    require(thin.total() == 3584 and max(thin) == 3, "local THIN bound")
    bad = (0, 4, 4, 11)
    require(score(add(bad, (2, 0, 0, 0))) - score(bad) == 4, "wide THIN")
    # An arbitrary rank-two update lacks the required nilpotent direction.
    require(score((1, 2, 0)) == 6, "unrestricted update")
    print("FULL", sorted(full.items()), "THIN", sorted(thin.items()))


def cross_check():
    ops = set()
    for u, v, p in product(range(1, 8), repeat=3):
        if v == p or (v & u).bit_count() % 2 or (p & u).bit_count() % 2:
            continue
        for h in range(16):
            ops.add(add(outer(u, v, 4), outer(h, p, 4)))
    require(len(ops) == 315, "unnormalized alphabet")
    for a in product(range(8), repeat=3):
        before = a + (0,)
        for op in ops:
            require(count_score(add(before, op)) <= count_score(before) + 5,
                    "unnormalized check")
    # The repeated nilpotent at zero can extend through outside feedback.
    for a in product(range(8), repeat=3):
        for b in product(range(4), repeat=2):
            before = a + tuple(row << 3 for row in b)
            for c in (1, 2, 3):
                delta = int(rank(b) < rank(tuple(row | (((c >> i) & 1) << 2)
                                                for i, row in enumerate(b))))
                d = add(a, (2, 0, 4))
                after = d + tuple(row ^ (((c >> i) & 1) << 2)
                                  for i, row in enumerate(before[3:]))
                require(score(after) <= score(b) + score(d + (4 * delta,)),
                        "outside quotient")
    print("161280 arbitrary-basis steps, 24576 outside tests")


def witness():
    left, right = outer(6, 6, 5), outer(12, 12, 5)
    terms = [add(left, outer(1, 1, 5)), add(add((0, 2, 4, 8, 0), left), right),
             add(right, outer(16, 16, 5))]
    a = (0,) * 5
    for mask, r in zip((7, 14, 28), terms, strict=True):
        e = tuple(i & mask for i in unit(5))
        require(mul(e, a) == mul(a, e), "prefix")
        require(mul(e, r) == mul(r, e) == r, "support")
        proj = mul(r, r)
        nil = add(r, proj)
        require(rank(proj) == rank(nil) == 1 and mul(proj, proj) == proj, "ranks")
        require(mul(nil, nil) == mul(proj, nil) == mul(nil, proj) == (0,) * 5,
                "local form")
        require(score(add(a, r)) - score(a) == 5, "sharp step")
        a = add(a, r)
    require(a == unit(5), "endpoint")


def packets():
    for m in range(3, 20, 2):
        for width in (1, 2, 3):
            n = (m - 1) * width
            all_rows = unit(n)
            blocks = [all_rows[i:i + width] for i in range(0, n, width)]
            last = tuple(sum(t) for t in zip(*blocks))
            cols = blocks + [last]
            rows = [add(block, last) for block in blocks] + [last]
            a = (0,) * n
            for i, (u, v) in enumerate(zip(cols, rows, strict=True)):
                for j, uj in enumerate(cols):
                    require(tuple(act(v, x) for x in uj) ==
                            (unit(width) if i != j else (0,) * width), "Gram")
                if 0 < i < m - 1 and i % 2 == 0:
                    w = u + tuple(act(a, x) for x in u)
                    z = v + mul(v, a)
                    require(rank(w) == rank(z) == 2 * width, "closure ranks")
                    require(all(act(z, x) == 0 for x in w), "closure pairing")
                for x, y in zip(u, v, strict=True):
                    a = add(a, outer(x, y, n))
            require(a == unit(n), "simplex sum")
    print("27 packet examples, including 17 calls")


if __name__ == "__main__":
    local()
    cross_check()
    witness()
    packets()
    print("PASS_ADAPTIVE_PREFIX_POTENTIAL")
