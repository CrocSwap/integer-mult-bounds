"""Exhaust the two small configurations in PROOF.md. Standard library only."""
from itertools import combinations_with_replacement, permutations
from functools import cache
from collections import Counter


def require(test, info):
    if not test:
        raise ValueError(info)


R = range(1, 16)
H = tuple(range(8, 16))


def cuts(forms):
    """One mask of row indices for each nonzero query."""
    return tuple(sum(1 << i for i, h in enumerate(forms) if (h & x).bit_count() % 2)
                 for x in R)


@cache
def profiles():
    # A query other than the distinguished query has four old hits.
    # Some half has at most two of them. At least two new hits are required.
    pool = {}
    for u in combinations_with_replacement(R, 5):
        sizes = tuple(m.bit_count() for m in cuts(u))
        if min(sizes[:7] + sizes[8:]) >= 2:
            pool[u] = sizes
    return pool


@cache
def options(side, split):
    need = [4 - min((m & split).bit_count(), (m & ~split).bit_count()) for m in side]
    return [u for u, sizes in profiles().items() if
            all(a >= b for a, b in zip(sizes, need))]


@cache
def fillings(v):
    return tuple(set(permutations(v)))


def completions(B, C, split):
    """Sort the appended B forms, then try every matching to appended C forms."""
    U, V = options(B, split), options(C, split)
    if not U or not V:
        return 0, 0
    # Both halves must be pair covers with the same five extra rows.
    holes = [(y, z) for y, Y in enumerate(B, 1) for z, Z in enumerate(C, 1)
             if not (Y & Z & split) or not (Y & Z & ~split)]
    hit = [[sum(1 << k for k, (y, z) in enumerate(holes)
                if (b & y).bit_count() % 2 and (c & z).bit_count() % 2)
            for c in range(16)] for b in range(16)]
    goal = (1 << len(holes)) - 1
    attempts = valid = 0
    for u in U:
        a, b, c, d, e = (hit[i] for i in u)
        for v in V:
            attempts += len(fillings(v))
            for i, j, k, l, m in fillings(v):
                if a[i] | b[j] | c[k] | d[l] | e[m] == goal:
                    require(max(u + v) < 8, (B, C, split, u, v))
                    valid += 1
    return attempts, valid


def disjoint(P, Q):
    return all(x & y for x in P for y in Q)


def prove():
    # Matrices equivalent by a change of query basis have the same set
    # of old row masks. Keep one ordered coordinate realization of each.
    structures = {}
    for p in permutations(H):
        M = cuts(p)
        structures.setdefault(tuple(sorted(M)), M)
    B = cuts(H)
    partners = [C for C in structures.values() if disjoint(B, C)]
    thirds = sum(disjoint(C, D) for C in partners for D in partners)
    require((len(structures), len(partners), thirds) == (30, 8, 0), "affine triples")
    attempted = 0
    counts = Counter()
    for C in partners:
        for s in range(128):  # complementary splits are interchangeable
            n, v = completions(B, C, s)
            attempted += n
            counts[v] += 1
    require(counts == {0: 856, 80: 168}, counts)
    require(attempted == 3850560, "trial count")
    print("plane systems 30, partners 8, compatible triples 0")
    print("five-row trials", attempted, "splits by valid count", sorted(counts.items()),
          "high-bit completions 0")


if __name__ == "__main__":
    prove()
