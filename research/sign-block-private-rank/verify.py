"""Replay the integer rank tradeoff. Python 3.12, standard library only.

Ali Romman with OpenAI Codex assistance. Apache-2.0.
"""
import json
from itertools import product
from pathlib import Path
from runpy import run_path


HERE = Path(__file__).resolve().parent
construction = run_path(str(HERE/'completion.py'))
diagonal = construction['diagonal']
private_cost = construction['private_cost']


def require(condition, message):
    if not condition:
        raise ValueError(message)


def rank(rows, prime):
    basis = {}
    for row in rows:
        x = [a % prime for a in row]
        for j in range(len(x)):
            a = x[j]
            if not a:
                continue
            if j not in basis:
                basis[j] = [b * pow(a, -1, prime) % prime for b in x]
                break
            x = [(b - a*c) % prime for b, c in zip(x, basis[j], strict=True)]
    return len(basis)


def costs(blocks, prime):
    k = len(blocks[0])
    n = k * len(blocks)
    rows = ([blocks[i//k][i%k][j%k] if i//k == j//k
             else ((i > j) - (i < j)) * (i%k == j%k)
             for j in range(n)] for i in range(n))
    return rank(rows, prime), sum(rank(block, prime) for block in blocks)


def check_examples():
    count = 0
    for m, k in product(range(4, 13, 2), range(1, 7)):
        for d in range(m*k//2 + 1):
            blocks = diagonal(m, k, d)
            for prime in (3, 5, 101):
                actual = costs(blocks, prime)
                require(actual == (m*k-d, private_cost(m, k, d)), (m, k, d, prime, actual))
                count += 1
    print("Exact construction checks", count)


def check_scalar():
    count = 0
    for m in (4, 6, 8):
        best = {}
        for entries in product(range(3), repeat=m):
            s, p = costs([[[a]] for a in entries], 3)
            best[s] = min(p, best.get(s, m+1))
            count += 1
        require(best == {m-d: 2*d for d in range(m//2+1)}, best)
    print("Scalar F3 assignments", count)


def check_width_two():
    # This calculation does not use diagonal(), private_cost() or rank().
    table = run_path(str(HERE/'enumerate_ternary.py'))['counts']()
    total = 0
    for d, row in enumerate(table):
        first = next(p for p, count in enumerate(row) if count)
        require(first == private_cost(4, 2, d), row)
        total += sum(row)
        print("drop", d, "counts by private rank", *row)
    require(total == 3**16, total)
    print("Width-two F3 assignments", total)


def check_caller():
    caller = json.loads((HERE.parent/'p104-chain-nested-root'/'CALLER.json').read_text())
    require(caller['sL'] == caller['sR'] == [1]*9 and caller['n'] == 20
            and caller['stages'] == 18 and caller['roles'] == 20, "Wrong caller")
    # Reconstruct the full sites in the order A, f0..f8, h0..h8, E.
    columns, rows = [], []
    for i in range(18):
        left = i < 9
        x, y = [0]*20, [0]*20
        x[0], y[0] = (1 if left else -1), 1
        x[i+1], y[i+1] = 1, (-1 if left else 1)
        for j in (range(i) if left else range(i+1, 18)):
            x[j+1] = 2
        columns.append(x)
        rows.append(y)

    def matches(vectors):
        return all(sum(a*b for a, b in zip(row, col, strict=True)) == (i > j) - (i < j)
                   for i, row in enumerate(vectors) for j, col in enumerate(columns))

    require(matches(rows), "Incorrect ordered Gram")
    masks = [[int(bool(x[j] or y[j])) for x, y in zip(columns, rows, strict=True)]
             for j in range(20)]
    require([[-1, 0] + row for row in masks] == caller['diagonal'], "Stage masks differ")
    shared = sum(sum(row) >= 2 for row in masks)
    private = sum(sum(row) == 1 for row in masks)
    require((shared, private) == (17, 2), "Wrong inventory")
    for s in range(9, shared):
        require(private_cost(18, 1, 18-s) + s > 19, "Missed cheaper support")
    require(private_cost(18, 1, 1) == private, "Wrong private cost")
    rows[0][1] *= -1
    require(not matches(rows), "Accepted the wrong sign despite identical support")
    print("Caller #6833: 324 Gram entries and 20 masks verified, 17 shared + 2 private")


def controls():
    for args in [(2, 1, 1), (5, 2, 2), (4, 0, 0), (4, 2, -1), (4, 2, 5)]:
        try:
            diagonal(*args)
        except ValueError:
            continue
        raise ValueError(("Accepted invalid arguments", args))
    # Outside the characteristic hypothesis the all-ones completion has rank one.
    require(costs([[[1]]] * 4, 2) == (1, 4), "Lost characteristic-two control")
    # The real-valued path estimate alone permits p=3 at m=6,k=1,d=2.
    require(private_cost(6, 1, 2) == 4, "Lost integer correction")
    # A wrong sign preserves private rank but damages the shared rank.
    blocks = diagonal(4, 2, 3)
    blocks[0][0][0] *= -1
    s, p = costs(blocks, 3)
    require(p == 4 and s > 5, "Damaged corner accepted")


if __name__ == "__main__":
    controls()
    check_caller()
    check_examples()
    check_scalar()
    check_width_two()
    print("PASS_SIGN_BLOCK_PRIVATE_RANK")
