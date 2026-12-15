"""Finite checks for two Toeplitz maps with an intervening diagonal.

No external data. The dimension argument for unbounded h is in README.md.
"""
from collections import Counter
from itertools import product
from random import Random


def require(test, message):
    if not test:
        raise ValueError(message)


def perm(h):
    b = [0]
    for _ in range(h):
        b = [2*i for i in b] + [2*i+1 for i in b]
    return b


def census(h):
    n, x = 1 << h, 1 << (h//2)
    y = n // x
    b = perm(h)
    u = [b[(b[i]+1) % n] for i in range(n)]
    v = [u[i-1] for i in range(n)]
    failures = {i for i in range(n) if (u[i]+1) % n != u[(i+1) % n]}
    require(all((n-1-i).bit_count() <= 1 for i in failures), "carry overlap")
    exceptional = {i for i in range(n) if (i-1) % n >= n-x}
    good = bytearray(n)
    cycles = short = 0
    for start in range(n):
        if good[start]:
            continue
        i, steps, exceptional_hit = start, 0, False
        while not good[i]:
            good[i] = 1
            if i in exceptional:
                exceptional_hit = True
            else:
                require((i-v[i]) % x == 1 % x, "low digit")
            i = v[i]
            steps += 1
        require(i == start, "not a permutation")
        require(exceptional_hit or steps % x == 0, "cycle with no carry")
        cycles += 1
        short += steps < x
    require(short <= x and cycles <= x+y, "cycle budget")
    return len(failures), cycles


def matrix(rows, cols, f):
    return [[f(i, j) for j in range(cols)] for i in range(rows)]


def shift(n):
    return matrix(n, n, lambda i, j: int((j+1) % n == i))


def eye(n):
    return matrix(n, n, lambda i, j: int(i == j))


def diag(d):
    return matrix(len(d), len(d), lambda i, j: d[i] if i == j else 0)


def toeplitz(m, n, taps):
    return matrix(m, n, lambda i, j: taps[i-j+n-1])


def mul(a, b, p):
    require(len(a[0]) == len(b), "product shape")
    cols = list(zip(*b, strict=True))
    return [[sum(i*j for i, j in zip(x, y, strict=True)) % p
             for y in cols] for x in a]


def eliminate(a, p):
    """Row rank, with an inverse in the nonsingular square case."""
    m, n = len(a), len(a[0])
    rows = [x+y for x, y in zip(a, eye(m), strict=True)]
    r = 0
    for j in range(n):
        i = next((i for i in range(r, m) if rows[i][j] % p), None)
        if i is None:
            continue
        rows[i], rows[r] = rows[r], rows[i]
        scale = pow(rows[r][j], -1, p)
        rows[r] = [x*scale % p for x in rows[r]]
        for i in range(m):
            if i != r and rows[i][j] % p:
                scale = rows[i][j]
                rows[i] = [(x-scale*y) % p
                           for x, y in zip(rows[i], rows[r], strict=True)]
        r += 1
    return r, [x[n:] for x in rows] if m == n == r else None


def gap(a, b, p):
    return eliminate(matrix(len(a), len(a[0]),
                            lambda i, j: (a[i][j]-b[i][j]) % p), p)[0]


def audit(a, d, b, p):
    """Check each step even when A D B is an arbitrary invertible map."""
    m, n = len(d), len(a)
    t = m - n
    s, mid = shift(n), shift(m)
    times = lambda f, g: mul(f, g, p)
    delta = lambda f, g: gap(f, g, p)
    D = diag(d)
    target = times(times(a, D), b)
    rank, inv = eliminate(target, p)
    if rank != n:
        return False
    require(times(inv, target) == eye(n), "inverse")
    u = times(times(inv, s), target)
    v = times(u, [list(row) for row in zip(*s, strict=True)])
    steps = [d[i-1]*pow(z, -1, p) % p if z else 0 for i, z in enumerate(d)]
    r = diag(steps)
    k = d.count(0)
    require(k <= t, "too many zero phases")
    require(delta(times(D, times(r, mid)), times(mid, D)) <= k, "ratio")
    left, right = delta(times(a, mid), times(s, a)), delta(times(mid, b), times(b, s))
    require(max(left, right) <= 2, "Toeplitz boundary")
    e = delta(times(r, b), times(b, v))
    require(e <= t+k+left+right, "rank transfer")
    c = delta(times(s, v), times(v, s))
    changes = delta(times(mid, r), times(r, mid))
    require(changes <= t+2*right+2*e+c, "commutator")
    counts = Counter(steps)
    require(len(counts) <= max(1, changes), "cyclic runs")
    for z, freq in counts.items():
        dim = n-delta(v, diag([z]*n))
        require(freq <= t+e+dim, "eigenspace")
    return True

def small_factors(n, m, p):
    alphabet = range(p)
    taps = list(product(alphabet, repeat=m+n-1))
    phases = list(product(alphabet, repeat=m))
    count = 0
    for x in taps:
        a = toeplitz(n, m, x)
        for y in taps:
            b = toeplitz(m, n, y)
            for d in phases:
                count += audit(a, d, b, p)
    require(count > 0, "missing positive controls")
    return count, len(taps)**2 * len(phases)


def padded(h, p):
    """A wider exact representation. Each active middle coordinate
    connects a single column of B with its required output in A."""
    n = 1 << h
    m = (n-1)*n + 1
    rev = perm(h)
    support = [i*n for i in range(n)]
    d = [int(i in support) for i in range(m)]
    ia = {rev[i]-k for i, k in enumerate(support)}
    ib = {k-i for i, k in enumerate(support)}
    a = matrix(n, m, lambda i, j: int(i-j in ia))
    b = matrix(m, n, lambda i, j: int(i-j in ib))
    obj = matrix(n, n, lambda i, j: int(i == rev[j]))
    target = lambda: mul(mul(a, diag(d), p), b, p)
    require(target() == obj and audit(a, d, b, p), "padded construction")
    d[0] = 0
    require(target() != obj, "corrupted phase accepted")


def main():
    for h in range(1, 19):
        exceptional, cycles = census(h)
        if h in (1, 4, 12, 18):
            print("height, shift exceptions, cycles", h, exceptional, cycles)
    for h in range(12, 513):
        x, y = 1 << (h//2), 1 << ((h+1)//2)
        n = x*y
        require((h+13)*(x+y+4) < n, "square threshold")
        if h >= 18:
            t = x//16 - 1
            require((h+13+5*t)*(x+y+4+3*t) < n, "padding threshold")
    for args in ((2, 2, 2), (2, 3, 2), (3, 3, 2), (2, 2, 3)):
        print("input, middle, prime", args, "invertible, tried", small_factors(*args))
    rng = Random(116620066769)
    successes = zeros = 0
    for _ in range(300):
        n = rng.randrange(2, 8)
        m = n + rng.randrange(5)
        p = rng.choice((2, 3, 5, 7))
        taps = lambda: [rng.randrange(p) for _ in range(n+m-1)]
        a, b = toeplitz(n, m, taps()), toeplitz(m, n, taps())
        d = [rng.randrange(p) for _ in range(m)]
        if audit(a, d, b, p):
            successes += 1
            zeros += 0 in d
    require(0 < zeros < successes, "random phase coverage")
    print("random invertible, with zeros", successes, zeros)
    for h in (1, 2, 3):
        for p in (2, 3, 5):
            padded(h, p)
    print("padded constructions and deleted-tap controls: 9 pairs")


if __name__ == "__main__":
    main()
