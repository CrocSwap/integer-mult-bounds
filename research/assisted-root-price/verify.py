"""Verify the support and price tests with exact integers. Apache-2.0."""

from collections import Counter
from fractions import Fraction
from functools import cache
from itertools import combinations_with_replacement, product
from pathlib import Path
import gzip
import json
import sys

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "p104-monotone-frame-ceiling"
sys.path.insert(0, str(SOURCE))
from exact import UNIT, power

SCALE = 10**9
CAP = 32
WORDS = json.loads((HERE / "words.json").read_text())


def check(ok, label):
    if not ok:
        raise ValueError(label)


def profiles():
    path = HERE.parent / "mixed-root-contact-composition" / "RESULT.json"
    local = json.loads(path.read_text())["local"]
    yield tuple({int(i): c for i, c in local[key].items()} for key in ("paid", "helpers"))
    for name in ("WORD.json.gz", "WORD-6529.json.gz"):
        with gzip.open(SOURCE / "input" / name) as file:
            w = json.load(file)
        r = list(map(len, w["frames"]))
        paid = Counter(abs(r[a[2]] - r[a[3]]) for a in w["program"] if a[0] == "MOVE")
        paid.pop(0, None)
        main = set(w["live"]) | {x + 112 for x in w["live"]}
        check(len(main) == 208, "main roles")
        target = Counter(r[w["final"][i]] - r[w["initial"][i]]
                         for i in range(w["public"]) if i not in main)
        yield paid, target


def prices(k):
    @cache
    def lo(r):
        return power(r, k)[0] * SCALE // UNIT

    @cache
    def hi(r):
        return -(-power(r, k)[1] * SCALE // UNIT)

    costs = [(sum(n * lo(i) for i, n in paid.items()) -
              sum(n * hi(i) for i, n in target.items())) // 104
             for paid, target in profiles()]
    leaf = min(costs)
    check(2 * (hi(8 * (CAP + 1)) - lo(8 * CAP)) + SCALE < leaf, "pruning")
    node = [0, 0]
    for x in range(2, CAP + 1):
        node.append(min(node[a] + node[x-a] for a in range(1, x))
                    + SCALE + 2 * (lo(8*x) - hi(8*x+1)))
    bill = [x * leaf + node[x] for x in range(CAP+1)]
    print("native lower", costs)
    return lo, hi, bill


def rank_three(lo, hi, bill):
    # Prices per incidence, in billionths.
    rate = {2: 184000000, 3: -68000000}
    check(3 * lo(33) - 2 * hi(49) >= 2 * 556000000, "large mask")
    for a, b in ((2, 2), (2, 3), (3, 3)):
        for x, y in product(range(2, CAP + 1), repeat=2):
            i, j = 8*x+1, 8*y+1
            loss = lo(i) + lo(j) - hi(i+j-1)
            lhs = b * (2*hi(i)-bill[x]) + a * (2*hi(j)-bill[y])
            check(lhs <= a*b*(loss + rate[a] + rate[b]), "edge")
    check(2*rate[2] + 6*rate[3] < 0 and 6*rate[2] < 2*556000000, "endpoints")


def returned_four(lo, hi, bill):
    # Grant any stage supports with six outputs.
    cost = [0] + [bill[i] + lo(1+8*i) for i in range(1, CAP+1)]
    best = max(6 * hi(1+4*sum(xs)) - sum(cost[x] for x in xs)
               for xs in combinations_with_replacement(range(2, CAP+1), 4))
    check(best < -SCALE // 2, "four sites")
    return best


@cache
def intersections(s):
    if s <= 1:
        return 0
    return s // 2 + intersections(s // 2) + intersections(s - s // 2)


def arbitrary_arity(lo, hi, bill):
    fixed = 3*hi(8) - lo(9) - bill[1]
    check(4*hi(27) - 13*lo(8) + 2*fixed < 0, "large arity")
    loss = [SCALE + d*lo(8) - hi(1+8*d) for d in range(200)]
    bounds = []
    for m in range(3, 200, 2):
        total = 4*m - 3 + sum(intersections((m+2-i)//3) for i in range(3))
        # Underestimate every loss by a quadratic on integer degrees.
        candidates = []
        for j in range(1, min(m, 6)):
            diff = loss[j] - loss[j-1]
            gamma = (loss[m]-loss[j]-(m-j)*diff) // ((m-j)*(m-j+1))
            beta = diff - 2*gamma*(j-1)
            alpha = min(loss[d] - beta*d - gamma*d*(d-1) for d in range(m+1))
            if beta >= 0 and gamma >= 0:
                candidates.append(alpha*(2*m-1) + beta*total + gamma*m*(m-1))
        bound = (2*m-1)*SCALE + m*fixed - max(candidates)
        check(bound < 0, f"arity {m}")
        bounds.append((bound, m))
    return max(bounds)


def fixed_masks(word, lo, hi, bill):
    masks = word["masks"]
    f = len(word["full"])
    thin = len(word["queries"]) - f
    incidence = [[i for i in range(f) if mask >> i & 1] for mask in masks]
    uses = [[j for j, row in enumerate(incidence) if i in row] for i in range(f)]
    check(all(len(row) >= 2 for row in uses), "stage rank")

    def bound(box):
        sizes = [sum(box[i][0] for i in row) for row in incidence]
        value = sum(hi(1+8*s) for s in sizes) - thin*SCALE
        for (a, b), row in zip(box, uses, strict=True):
            value += max(sum(hi(1+8*(sizes[j]+x-a))-lo(1+8*sizes[j]) for j in row)
                         - (len(row)-2)*lo(8*x) - bill[x] for x in range(a, b+1))
        return value

    def cover(box):
        value = bound(box)
        if value < -1000000:
            return value, 1
        i = max(range(f), key=lambda j: box[j][1] - box[j][0])
        a, b = box[i]
        check(a < b, "fixed price")
        mid = (a+b)//2
        left, right = [cover(box[:i]+[interval]+box[i+1:])
                       for interval in ((a, mid), (mid+1, b))]
        return max(left[0], right[0]), left[1]+right[1]

    return cover([(1, CAP)]*f)


def mod_rank(rows):
    basis = {}
    for row in rows:
        v = [x % 101 for x in row]
        for j in range(len(v)):
            x = v[j]
            if x:
                if j not in basis:
                    basis[j] = [y*pow(x, -1, 101) % 101 for y in v]
                    break
                v = [(y-x*z) % 101 for y, z in zip(v, basis[j])]
    return len(basis)


def geometry():
    for m in range(3, 40, 2):
        sign = [[(i > j)-(i < j) for j in range(m)] for i in range(m)]
        for start in range(3):
            indices = range(start, m, 3)
            columns = []
            for i in indices:
                x = [int(j == i) for j in range(m)]
                tail = x.copy()
                for j in range(i+1, m):
                    tail[j] -= 2*sum(a*b for a, b in zip(sign[j], tail))
                columns.extend((x, tail))
            images = [[sum(a*b for a, b in zip(row, v)) for row in sign]
                      for v in columns]
            gram = [[sum(a*b for a, b in zip(w, v)) for w in columns]
                    for v in images]
            check(mod_rank(images) == 2*len(indices)-sum(i in indices for i in (0, m-1)),
                  "tail span")
            check(mod_rank(gram) == 2*sum(i % 2 for i in indices), "tail pairing")
    for m, d in ((8, 2), (15, 3)):
        check(3*(2*m-d) > 5*m, "optimistic field count")


def endpoints(words):
    for name, word in words.items():
        masks, full = word["masks"], word["full"]
        n = len(masks)
        eye = [[Fraction(i == j) for j in range(n)] for i in range(n)]
        a = eye
        for i, (left, right) in enumerate(word["queries"]):
            u, v = list(map(Fraction, left)), list(map(Fraction, right))
            check(len(u) == len(v) == n and any(u) and any(v), "query rank")
            pairing = sum(x*y for x, y in zip(u, v))
            if i in full:
                selected = [mask >> full.index(i) & 1 for mask in masks]
                check(pairing == 0 and all(selected[j] or not (u[j] or v[j])
                                           for j in range(n)), "shear support")
                check(all(selected[j] == selected[k] or not a[j][k]
                          for j in range(n) for k in range(n)), "prefix")
            else:
                check(pairing in (0, 1), "paid query")
            row = [sum(x*y for x, y in zip(col, v)) for col in zip(*a)]
            a = [[x-2*t*y for x, y in zip(r, row)] for t, r in zip(u, a)]
        check(a == [[-x for x in row] for row in eye], name)


if __name__ == "__main__":
    geometry()
    endpoints(WORDS)
    for name, word in WORDS.items():
        damaged = dict(word, masks=[0] + word["masks"][1:])
        try:
            endpoints({name: damaged})
        except ValueError:
            continue
        raise ValueError("accepted missing stage support")
    for target in ("0.003287014", "0.00331971749", "0.00331988414",
                   "0.00332118199", "0.0033268794", "0.00363005817"):
        print("kappa", target)
        data = prices(Fraction(target))
        print("four", returned_four(*data))
        if target == "0.003287014":
            continue
        rank_three(*data)
        print("one leaf", arbitrary_arity(*data))
        for label, word in WORDS.items():
            print(label, fixed_masks(word, *data))
    print("PASS_ASSISTED_ROOT_PRICE")
