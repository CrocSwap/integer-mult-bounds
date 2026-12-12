"""Count all four-site width-two completions over F3 without matrix elimination.

Ali Romman with OpenAI Codex assistance. Apache-2.0.
"""
from itertools import product


def apply(d, x):
    a, b, c, e = d
    return ((a*x[0] + b*x[1]) % 3, (c*x[0] + e*x[1]) % 3)


def add(*terms):
    return tuple(sum(t) % 3 for t in zip(*terms, strict=True))


def neg(x):
    return (-x[0] % 3, -x[1] % 3)


def counts():
    vectors = list(product(range(3), repeat=2))
    matrices = list(product(range(3), repeat=4))
    dimensions = {1: 0, 3: 1, 9: 2, 27: 3, 81: 4}
    costs = [dimensions[len({apply(d, x) for x in vectors})] for d in matrices]
    solves = {(x, y): [i for i, d in enumerate(matrices) if apply(d, x) == y]
              for x in vectors for y in vectors}
    # Use one representative of each pair (a,b), (-a,-b) except zero.
    pairs = [(a, b) for a in vectors for b in vectors if (a, b) < (neg(a), neg(b))]
    if len(pairs) != 40:
        raise ValueError("Expected forty lines")
    table = [[0]*9 for _ in range(5)]
    for i, u in enumerate(matrices):
        for j, v in enumerate(matrices):
            left, right = [0]*81, [0]*81
            for bit, (a, b) in enumerate(pairs):
                # Rows 0 and 2 determine x1 and x3 from x0=a, x2=b.
                # x1+x3 = u*a-b, x3-x1 = a+v*b. In F3, 1/2 = -1.
                plus = add(apply(u, a), neg(b))
                minus = add(a, apply(v, b))
                x1 = add(minus, neg(plus))
                x3 = neg(add(plus, minus))
                for index in solves[x1, add(neg(a), b, x3)]:
                    left[index] |= 1 << bit
                for index in solves[x3, neg(add(a, x1, b))]:
                    right[index] |= 1 << bit
            # Each bit set in both masks gives two nonzero kernel vectors.
            # The all-zero vector supplies the remaining one.
            base = costs[i] + costs[j]
            for mask, price in zip(left, costs, strict=True):
                subtotal = base + price
                for other, cost in zip(right, costs, strict=True):
                    nullity = dimensions[1 + 2*(mask & other).bit_count()]
                    table[nullity][subtotal + cost] += 1
    return table


if __name__ == "__main__":
    for drop, row in enumerate(counts()):
        print(drop, *row)
