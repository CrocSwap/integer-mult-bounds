"""Check the ordered five-call product. Apache-2.0."""

from collections import Counter
from itertools import product
from pathlib import Path
import re

SOURCE = Path(__file__).resolve().parent.parent / "mixed-projector-root-headroom"
WEIGHT = (1, 0, 2, 2)


def check(condition, message):
    if not condition:
        raise ValueError(message)


def source():
    texts = (SOURCE / "BOUNDARY-MODULES.md").read_text().split("## 2.")[1].split("## 3.")[0]
    monomials = {"1": 0, "e": 1, "e^2": 2, "1/e": -1}
    sites = []
    for index, col, row in re.findall(r"^\| (\d) \| \((.*?)\) \| \((.*?)\) \|", texts, re.M):
        def parse(s):
            return [(0, 0) if x == "0" else (-1 if x.startswith("-") else 1,
                    monomials[x.lstrip("-")]) for x in s.split(",")]
        u, v = parse(col), parse(row)
        check(int(index) == len(sites) and len(u) == len(v) == 4, "source order")
        for i, (a, x) in enumerate(u):
            for j, (b, y) in enumerate(v):
                if a*b:
                    check(x+y == WEIGHT[j]-WEIGHT[i], "wrapper")
        u, v = [c for c, _ in u], [c for c, _ in v]
        check(sum(x*y for x, y in zip(u, v)) == len(sites) % 2, "site type")
        sites.append((u, v))
    check(len(sites) == 5, "length")
    return sites


def free_product(sites, inverse_middle):
    cells = {(i, i, ""): 1 for i in range(4)}
    for t, (u, v) in enumerate(sites):
        nxt = Counter()
        for (i, j, word), coeff in cells.items():
            for l in range(4):
                r = u[l]*v[i]
                q = "q" if inverse_middle and t == 2 else "Q"
                stage = "ABC"[t//2] if t % 2 == 0 and l in (0, 1+t//2) else ""
                # The old word is reduced. Only its first letter can cancel.
                w = word[1:] if q+word[:1] in ("qQ", "Qq") else q+word
                nxt[l, j, stage+word] += coeff*((i == l)-r)
                nxt[l, j, stage+w] += coeff*r
        cells = {k: x for k, x in nxt.items() if x}
    return cells


def compose(a, b):
    via = {}
    for (i, j, e), x in b.items():
        via.setdefault(i, []).append((j, e, x))
    out = Counter()
    for (i, k, e), x in a.items():
        for j, d, y in via.get(k, ()):
            out[i, j, e+d] += x*y
    return {k: v for k, v in out.items() if v}


def eye(n):
    return {(i, i, 0): 1 for i in range(n)}


def direct(sites, pair, signs, s):
    # Multiply the literal Laurent factors and their inverses separately.
    n = len(signs)
    forward = backward = eye(4*n)
    for t, (u, v) in enumerate(sites):
        def factor(reverse):
            q = pair[int((t == 2) ^ (reverse and t % 2 == 1))]
            scale = -1 if reverse and t % 2 == 0 else 1
            diff = Counter(q)
            diff.subtract(eye(n))
            out = Counter(eye(4*n))
            for i, j in product(range(4), repeat=2):
                if u[i]*v[j]:
                    shift = s*(WEIGHT[j]-WEIGHT[i])
                    for (a, b, e), x in diff.items():
                        out[i*n+a, j*n+b, shift+e] += x*scale*u[i]*v[j]
            for key in out:
                r = key[int(reverse)]
                if t == 0 and r < 2*n:
                    out[key] *= signs[r % n]
            return {key: x for key, x in out.items() if x}
        forward = compose(factor(False), forward)
        backward = compose(backward, factor(True))
    check(compose(forward, backward) == compose(backward, forward) == eye(4*n),
          "actual inverse")
    return forward, backward


def target_diagonal(pair, signs):
    q = pair[0]
    n = len(signs)
    diag = {(i, i, 0): q[i % n, i % n, 0]*(-1 if i < 2*n and signs[i % n] < 0 else 1)
            for i in range(4*n)}
    return diag


def replay(sites):
    base = ({(0, 0, 0): -1},)*2
    failures = 0
    child = direct(sites, base, [1], 1)
    for a in product((-1, 1), repeat=4):
        f, _ = direct(sites, child, a, 1)
        check(all(e >= 0 for _, _, e in f), "unexpected pole")
        wrong = {k: x for k, x in f.items() if k[2] == 0} != target_diagonal(child, a)
        check(wrong == (a[0] != a[3]), "owner criterion")
        failures += wrong
    check(failures == 8, "equal scales")
    for scales, expected in [([4, 2, 1], 1), ([3, 2, 1], 0), ([2, 1, 2], -1)]:
        pair = base
        for s in scales:
            n = max(i for i, j, e in pair[0])+1
            a = [-1]+[1]*(n-1) if n > 1 else [1]
            target = target_diagonal(pair, a)
            pair = direct(sites, pair, a, s)
            diff = Counter(pair[0])
            diff.subtract(target)
            order = min(k[2] for k, x in diff.items() if x)
        check(order == expected, "nested order")
    print("16 equal-scale choices, 8 failures, depth-three orders 1, 0, -1")


if __name__ == "__main__":
    sites = source()
    expected = {(0, 0, "CBqA"): 1, (1, 1, "QA"): 1, (2, 2, "BQ"): 1,
                (3, 3, "CQ"): 1, (0, 3, "CQ"): 1, (0, 3, "C"): -1,
                (1, 2, ""): 1, (1, 2, "Q"): -1, (0, 1, "CBA"): -1,
                (0, 1, "CBqAQ"): 1, (2, 0, "BA"): 1, (2, 0, "QBqA"): -1,
                (2, 1, "BAQ"): 1, (2, 1, "BQA"): -1, (2, 1, "QBA"): 1,
                (2, 1, "QBqAQ"): -1}
    check(free_product(sites, True) == expected, "noncommutative expansion")
    check(free_product(sites, False) != expected, "wrong middle query")
    replay(sites)
    print("PASS_INVERSE_BORDER_OWNERS")
