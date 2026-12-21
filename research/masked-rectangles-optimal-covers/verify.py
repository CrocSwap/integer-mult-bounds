"""Regenerate the packed joint transitions and verify the finite Walsh identity."""
import ast
from collections import Counter
from fractions import Fraction as Q
from hashlib import sha256
from itertools import product
from math import comb
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
HEAD = "0b581c4f538423fbe2a9d59beb8d2a21f494905c"
CHECK = "b465a75c3e690c39a9e0a56dca2173d1bfbe2bb17a0d2249e9dfc2f98c9efec6"
HEX = "85f 143 261 424 c2b abe 5a7 59d bad b97 312 c74 ff9 47b 98c 6d5 7e6 e3a dc8"
TESTS = tuple(tuple(int(i, 16) for i in h) for h in HEX.split())
D = range(16)
TRIPLES = list(product(D, repeat=3))


def check(test, label):
    if not test:
        raise ValueError(label)


def pinned(repo):
    data = subprocess.check_output(["git", "-C", repo, "show",
                                    HEAD + ":research/masked-rectangles/check.py"])
    check(sha256(data).hexdigest() == CHECK, "upstream SHA")
    env = {"__name__": "original8141"}
    exec(compile(data, "8141/check.py", "exec"), env)
    return env


def inner(x, h):
    return sum(((x >> j) & 1) * ((h >> j) & 1) for j in range(4)) % 2


DOT = [[inner(x, h) for h in D] for x in D]


def index(d):
    x, y, z = d
    return (x << 8) + (y << 4) + z


def masks(H):
    return [sum(1 << i for i, (a, b, c) in enumerate(H)
                if DOT[x][a] and DOT[y][b] and DOT[z][c]) for x, y, z in TRIPLES]


def first(m):
    return (m & -m).bit_length() - 1 if m else 255


def pack(M):
    return b"".join(m.to_bytes(3, "little") + bytes([first(m)]) for m in M)


def verify_table(blob, M, upstream):
    check(len(blob) == 4 * 4096, "length")
    for i, d in enumerate(TRIPLES):
        m = int.from_bytes(blob[i*4:i*4+3], "little")
        owner = blob[i*4+3]
        check(m == M[i] and bool(m) == all(d), "hits")
        expected = upstream["owner"]((0, 0, 0), d, TESTS) if all(d) else 255
        check(owner == expected, "first match")


def rectangles(env, M):
    # Keep upstream cuts and owner code unchanged. Inject only the finite list.
    original = env["cover"]
    env["cover"] = lambda t, p: TESTS if (t, p) == (4, 3) else original(t, p)
    seen = [0] * 4096
    counts = Counter()
    groups = 0
    for i, H, S, T in env["cuts"](16, 3):
        check(H == TESTS and all(len(s) == len(t) == 8 and set(s).isdisjoint(t)
                                 for s, t in zip(S, T)), "orientation")
        right = sum(1 << index(d) for d in product(*T))
        for src in product(*S):
            j = index(src)
            counts[i] += (right & ~seen[j]).bit_count()
            seen[j] |= right
        groups += 1
    env["cover"] = original
    check(groups == 152 and all(row.bit_count() == 3375 for row in seen), "row counts")
    expected = Counter(first(m) for m in M if m)
    check(counts == {i: n * 4096 for i, n in expected.items()}, "owner histogram")
    print("oriented groups", groups, "ordered pairs", sum(counts.values()),
          "first counts per source", [expected[i] for i in range(19)])


def walsh(blob, M):
    # Expand the charged polynomial in common-position binomials.
    poly = [Q(2-d, 2) * Q(4-d, 4) for d in range(5)]
    coeff = []
    for i in range(3):
        coeff.append(poly[4-i] - sum(comb(i, j)*v for j, v in enumerate(coeff)))
    charged = [sum(comb(4-d, j)*v for j, v in enumerate(coeff)) for d in range(5)]
    check(charged == poly, "interpolation")
    errors = 0
    for delta in product(D, repeat=4):
        nz = tuple(v for v in delta if v)
        d = len(nz)
        owned = raw = 0
        if d == 1:
            hits = [k for k in range(4) if DOT[nz[0]][1 << k]]
            owned = raw = int(bool(hits))
        if d == 3:
            j = index(nz)
            k = blob[4*j+3]
            owned = (M[j] >> k) & 1
            raw = M[j].bit_count()
        check(charged[d] - poly[d]*owned == int(d == 0), "Walsh identity")
        errors += charged[d] - poly[d]*raw != int(d == 0)
    check(errors > 0, "duplicate ownership control")
    print("Walsh", [str(c) for c in coeff], "65536 difference classes,",
          "unmasked errors", errors, "classes,", errors*65536, "entries")


def controls(blob, M, env):
    # Exact coverage tests independent of the witness serialization.
    check(all(1 << i in M for i in range(19)), "a row deletion passed")
    wrong = masks((TESTS[1],) + TESTS[1:])
    check(any(all(d) and not m for d, m in zip(TRIPLES, wrong)), "duplicate row passed")
    offset = 4 * next(i for i, m in enumerate(M) if m.bit_count() >= 2)
    for pos, reason in [(0, "hits"), (3, "first match")]:
        bad = bytearray(blob)
        if pos == 0:
            bad[offset] ^= 1
        else:
            bad[offset + 3] = M[offset//4].bit_length() - 1
        try:
            verify_table(bad, M, env)
        except ValueError as e:
            check(str(e) == reason, "unexpected rejection")
        else:
            raise ValueError("table mutation survived")
    print("rejected all 19 deletions, duplicate replacement, hit flip, late valid owner")


def main():
    env = pinned(sys.argv[1])
    lean = (HERE / "Joint.lean").read_text().split("def tests : List Row := ")[1].split("def dot")[0]
    check(tuple(ast.literal_eval(lean.strip())) == TESTS, "Lean mismatch")
    greedy = env["cover"](4, 3)
    check(len(greedy) == 23 and len(env["cover"](4, 1)) == 4, "baseline")
    pairs = tuple(zip(range(8, 16), (8, 9, 10, 12, 11, 14, 15, 13)))
    check(len(env["cover"](4, 2)) == 10, "pair baseline")
    for x, y in product(D, repeat=2):
        ok = [i for i, (u, v) in enumerate(pairs) if DOT[x][u] and DOT[y][v]]
        check(bool(ok) == bool(x and y), "pair cover")
        if ok:
            check(env["owner"]((0, 0), (x, y), pairs) == ok[0], "pair owner")
    print("two positions 10 to 8, verified all 256 deltas")
    M = masks(TESTS)
    table = HERE / "transitions.bin"
    if sys.argv[2:] == ["--emit"]:
        table.write_bytes(pack(M))
    blob = table.read_bytes()
    verify_table(blob, M, env)
    print("tests", len(greedy), "to", len(TESTS), "saving", Q(4, 23),
          "hit multiplicities", sorted(Counter(m.bit_count() for m in M).items()))
    rectangles(env, M)
    walsh(blob, M)
    controls(blob, M, env)
    for n in (len(greedy), len(TESTS)):
        print(n, "tests, Walsh incidences", 4*4 + 4*n, "free groups", 4*16**3*8 + 4*16*8*n)
    print("transitions SHA256", sha256(blob).hexdigest())


if __name__ == "__main__":
    main()
