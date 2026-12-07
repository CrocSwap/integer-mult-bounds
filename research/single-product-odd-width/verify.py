"""Replay for research/single-product-odd-width (standard library only).

For n = 3..10, one carryless product of two independently encoded binary
polynomials with n coefficients each determines the odd product modulo 2^n.
Width n is necessary, even for bits n-2 and n-1 only.

Checks, all exact:
  1. LABELS.json lists exactly the monic irreducibles of degree <= d = n-2,
     with w(z) = 0, and its additive labels are bijective from the monic
     degree-d polynomials onto Z/2^d.
  2. Every odd residue modulo 2^n is (-1)^s 5^t for exactly one s in {0,1}
     and 0 <= t < 2^d.
  3. For every ordered pair of odd residues modulo 2^n (4^(n-1) pairs), the
     encoder z^s Q_t has at most n coefficients and the decoder, which reads
     only the carryless product V, returns the ordinary product mod 2^n.
  4. Anchor: PR #8107's published quartic weights pass the same code at n=6.
  5. Lower-bound premise: the 2^(n-1) rows of bits n-2, n-1 are distinct
     and nonconstant (the general proof is in README.md).
  6. Controls: a perturbed weight breaks bijectivity; dropping the top
     coefficient of V gives two pairs with one return and different high
     bits; an independently written schoolbook product mod 2^n agrees.

This file does not import search.py; it re-derives every object it uses.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
N_MIN, N_MAX = 3, 10


def clmul(a, b):
    """Carryless product of two binary polynomials (integer masks)."""
    r = 0
    while b:
        if b & 1:
            r ^= a
        a <<= 1
        b >>= 1
    return r


def deg(p):
    return p.bit_length() - 1


def irreducibles_by_sieve(dmax):
    """Monic irreducibles of degree 1..dmax: masks never hit as a product of
    two polynomials of degree >= 1 (a sieve, unlike search.py's trial division)."""
    hit = bytearray(1 << (dmax + 1))
    for a in range(2, 1 << dmax):
        da = deg(a)
        for b in range(a, 1 << (dmax - da + 1)):
            if deg(b) >= 1:
                hit[clmul(a, b)] = 1
    return [p for p in range(2, 1 << (dmax + 1)) if not hit[p]]


def exact_div(v, f):
    """Return v / f if f divides v, else None."""
    q, df = 0, f.bit_length()
    while v and v.bit_length() >= df:
        s = v.bit_length() - df
        q |= 1 << s
        v ^= f << s
    return None if v else q


def make_label(weights, mod):
    """Label of a polynomial all of whose factors appear in `weights`,
    by repeated exact division; None if another factor remains."""
    irr = sorted(weights)
    memo = {}

    def label(v):
        if v in memo:
            return memo[v]
        orig, total = v, 0
        for f in irr:
            if v == 1:
                break
            while True:
                q = exact_div(v, f)
                if q is None:
                    break
                total += weights[f]
                v = q
        out = total % mod if v == 1 else None
        memo[orig] = out
        return out

    return label


def check_table(n, weights, irr_all):
    """Checks 1-3 for one modulus 2^n; returns a summary dict."""
    d = n - 2
    mod = 1 << d
    irr = [f for f in irr_all if deg(f) <= d]
    assert sorted(weights) == irr, f"n={n}: table is not the irreducible list"
    assert all(0 <= weights[f] < mod for f in irr), f"n={n}: weight range"
    assert weights[0b10] == 0, f"n={n}: decoder convention needs w(z)=0"
    label = make_label(weights, mod)
    # Check 1: bijection on the monic degree-d slice.
    inv = {}
    for p in range(1 << d, 1 << (d + 1)):
        lab = label(p)
        assert lab is not None
        assert lab not in inv, f"n={n}: label {lab} repeats"
        inv[lab] = p
    assert sorted(inv) == list(range(mod)), f"n={n}: not onto Z/2^d"
    # Check 2: (-1)^s 5^t parametrizes the odd residues.
    big = 1 << n
    rep = {}
    for s in (0, 1):
        for t in range(mod):
            x = (-1) ** s * pow(5, t, big) % big
            assert x not in rep
            rep[x] = (s, t)
    assert sorted(rep) == list(range(1, big, 2)), f"n={n}: odd units"
    # Check 3: every ordered pair, decoding from the product alone.
    enc = {}
    for x, (s, t) in rep.items():
        e = inv[t] << s  # z^s Q_t
        assert deg(e) <= n - 1, f"n={n}: encoding exceeds n coefficients"
        enc[x] = e
    assert len(set(enc.values())) == len(enc)

    def decode(v):
        sign = deg(v) - 2 * d  # = s + r in {0, 1, 2}
        assert sign in (0, 1, 2)
        lab = label(v)
        assert lab is not None, "return has a factor of degree > d"
        return (-1) ** sign * pow(5, lab, big) % big

    returns = {}
    for x in enc:
        for y in enc:
            v = clmul(enc[x], enc[y])
            assert decode(v) == x * y % big, f"n={n}: wrong product {x}*{y}"
            returns.setdefault(v, set()).add(x * y % big)
    assert all(len(r) == 1 for r in returns.values())
    return {"n": n, "pairs": len(enc) ** 2, "distinct_returns": len(returns),
            "max_return_degree": max(deg(v) for v in returns)}


def high_rows_distinct(n):
    """Check 5: bits n-2 and n-1 of x*y separate all odd x, rows nonconstant."""
    big = 1 << n
    odd = range(1, big, 2)
    rows = set()
    for x in odd:
        row = tuple((x * y % big) >> (n - 2) for y in odd)
        assert len(set(row)) > 1, f"n={n}: constant row"
        rows.add(row)
    assert len(rows) == big // 2, f"n={n}: repeated row"
    # Hence 2^(n-1) distinct nonzero codewords per side: 2^w - 1 >= 2^(n-1).
    w_min = next(w for w in range(1, 64) if (1 << w) - 1 >= big // 2)
    assert w_min == n
    return w_min


def schoolbook_mod(x, y, n):
    """Independent control: shift-and-add product truncated to n bits."""
    acc = 0
    for i in range(n):
        if y >> i & 1:
            acc = (acc + (x << i)) & ((1 << n) - 1)
    return acc


def main():
    with open(os.path.join(HERE, "LABELS.json"), encoding="utf-8") as fh:
        doc = json.load(fh)
    tables = doc["tables"]
    assert sorted(int(k) for k in tables) == list(range(N_MIN, N_MAX + 1))
    irr_all = irreducibles_by_sieve(N_MAX - 2)
    # Known irreducible counts by degree (OEIS A001037): 2,1,2,3,6,9,18,30.
    counts = [sum(1 for f in irr_all if deg(f) == k) for k in range(1, 9)]
    assert counts == [2, 1, 2, 3, 6, 9, 18, 30], counts

    summary = []
    for n in range(N_MIN, N_MAX + 1):
        t = tables[str(n)]
        assert t["d"] == n - 2 and t["label_modulus"] == 1 << (n - 2)
        weights = {}
        for row in t["weights"]:
            assert row["degree"] == deg(row["mask"])
            weights[row["mask"]] = row["weight"]
        res = check_table(n, weights, irr_all)
        res["width_lower_bound"] = high_rows_distinct(n)
        summary.append(res)

    # Check 4: PR #8107's published quartic weights (its README table).
    w8107 = {0b10: 0, 0b11: 1, 0b111: 11, 0b1011: 14, 0b1101: 9,
             0b10011: 8, 0b11001: 5, 0b11111: 7}
    anchor = check_table(6, w8107, irr_all)
    lab4 = make_label(w8107, 16)
    assert [lab4(m) for m in range(16, 32)] == [
        0, 4, 12, 8, 2, 6, 14, 10, 1, 5, 9, 13, 11, 15, 3, 7]
    assert anchor["distinct_returns"] == 309  # the count #8107 reports

    # Control: perturbing one weight in the n=7 table breaks bijectivity.
    w7 = {r["mask"]: r["weight"] for r in tables["7"]["weights"]}
    for f in (0b11, 0b111, 0b1011):
        bad = dict(w7)
        bad[f] = (bad[f] + 1) % 32
        lab = make_label(bad, 32)
        assert len({lab(p) for p in range(32, 64)}) < 32, f"perturb {f}"

    # Control: drop the top coefficient (z^12) of the n=7 return.
    inv7 = {}
    lab7 = make_label(w7, 32)
    for p in range(32, 64):
        inv7[lab7(p)] = p
    big = 128
    enc7 = {}
    for s in (0, 1):
        for t in range(32):
            enc7[(-1) ** s * pow(5, t, big) % big] = inv7[t] << s
    seen, witness = {}, None
    for x in sorted(enc7):
        for y in sorted(enc7):
            v = clmul(enc7[x], enc7[y]) & ((1 << 12) - 1)
            hb = (x * y % big) >> 5
            if v in seen and seen[v][2] != hb:
                witness = (seen[v][:2], (x, y))
                break
            seen.setdefault(v, (x, y, hb))
        if witness:
            break
    assert witness is not None, "truncated return should collide"

    # Control: independent schoolbook product on all n=7 pairs.
    for x in range(1, 128, 2):
        for y in range(1, 128, 2):
            assert schoolbook_mod(x, y, 7) == x * y % 128

    print(json.dumps({
        "result": "PASS_SINGLE_PRODUCT_ODD_WIDTH",
        "tables": summary,
        "anchor_pr8107_n6": anchor,
        "truncation_witness_n7": witness,
    }, indent=1))


if __name__ == "__main__":
    main()
    sys.exit(0)
