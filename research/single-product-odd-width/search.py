"""Regenerate LABELS.json: additive factor labels that are bijective on monic
binary polynomials of degree d, for d = 1..8 (odd residues modulo 2^(d+2)).

Deterministic depth-first search.  Irreducibles of degree < d are assigned in
increasing (degree, mask) order; each takes the least weight modulo 2^d that
keeps the labels of all completed reducible degree-d polynomials distinct.
Weights are normalized by w(z) = 0 and w(z+1) = 2^j; scaling by an odd unit
and adding c*deg are the symmetries removed.  The degree-d irreducibles then
receive the unused labels in increasing order, matched to increasing masks.

This is the generator only.  verify.py checks the committed table without
importing this file.  Usage: python3 -I -B search.py > LABELS.json
"""
import json
import sys

DMAX = 8


def pmul(a, b):
    r = 0
    while b:
        if b & 1:
            r ^= a
        a <<= 1
        b >>= 1
    return r


def pdivmod(a, b):
    q, db = 0, b.bit_length()
    while a and a.bit_length() >= db:
        s = a.bit_length() - db
        q |= 1 << s
        a ^= b << s
    return q, a


def irreducibles(dmax):
    out = []
    for p in range(2, 1 << (dmax + 1)):
        dp = p.bit_length() - 1
        if all(pdivmod(p, q)[1] for q in out if 2 * (q.bit_length() - 1) <= dp):
            out.append(p)
    return out


def factor(p, irr):
    v = {}
    for q in irr:
        if p == 1:
            break
        while True:
            qq, r = pdivmod(p, q)
            if r:
                break
            v[q] = v.get(q, 0) + 1
            p = qq
    assert p == 1
    return v


def poly_str(p):
    terms = []
    for i in range(p.bit_length() - 1, -1, -1):
        if p >> i & 1:
            terms.append("1" if i == 0 else "z" if i == 1 else f"z^{i}")
    return "+".join(terms)


def solve(d):
    mod = 1 << d
    irr = irreducibles(d)
    deg = {f: f.bit_length() - 1 for f in irr}
    order = [f for f in irr if deg[f] < d]
    pos = {f: k for k, f in enumerate(order)}
    groups = [[] for _ in order]
    for p in range(mod, 2 * mod):
        v = factor(p, irr)
        if sum(v.values()) > 1:
            groups[max(pos[f] for f in v)].append(sorted(v.items()))
    w = {}

    def rec(k, used):
        if k == len(order):
            return True
        f = order[k]
        if k == 0:
            cands = [0]
        elif k == 1:
            cands = [1 << j for j in range(d) if (mod >> j) > d]
        else:
            cands = range(mod)
        for c in cands:
            w[f] = c
            new = set()
            for fs in groups[k]:
                lab = sum(w[g] * m for g, m in fs) % mod
                if lab in used or lab in new:
                    break
                new.add(lab)
            else:
                if rec(k + 1, used | new):
                    return True
        del w[f]
        return False

    assert rec(0, frozenset())
    taken = set()
    for k in range(len(order)):
        for fs in groups[k]:
            taken.add(sum(w[g] * m for g, m in fs) % mod)
    free = sorted(set(range(mod)) - taken)
    tops = [f for f in irr if deg[f] == d]
    assert len(free) == len(tops)
    for f, lab in zip(tops, free):
        w[f] = lab
    return [
        {"mask": f, "poly": poly_str(f), "degree": deg[f], "weight": w[f]}
        for f in irr
    ]


def main():
    tables = {}
    for d in range(1, DMAX + 1):
        tables[str(d + 2)] = {"d": d, "label_modulus": 1 << d, "weights": solve(d)}
    doc = {
        "schema_version": 1,
        "convention": (
            "Binary polynomials are integer masks with the constant coefficient "
            "in bit 0. For odd residues modulo 2^n put d = n - 2. The label of a "
            "monic polynomial is the sum of the weights of its irreducible "
            "factors, with multiplicity, modulo 2^d. Each table lists every monic "
            "irreducible of degree at most d."
        ),
        "tables": tables,
    }
    json.dump(doc, sys.stdout, indent=1)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
