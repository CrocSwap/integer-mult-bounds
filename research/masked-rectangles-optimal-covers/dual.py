"""Second lower-bound replay. Work with spaces of query responses."""
from itertools import combinations, combinations_with_replacement
from functools import cache


def check(p):
    if not p:
        raise ArithmeticError("dual obstruction failed")


def parity(n):
    return (n ^ (n >> 1) ^ (n >> 2) ^ (n >> 3)) & 1


def spaces():
    # Include the constant one. Adjoin independent balanced words,
    # quotienting by complement by insisting on a leading zero.
    halves = [x for x in range(128) if x.bit_count() == 4]
    out = {}
    for a, b, c in combinations(halves, 3):
        U = (0, a, b, a ^ b, c, a ^ c, b ^ c, a ^ b ^ c)
        if all(x.bit_count() == 4 for x in U[1:]):
            code = frozenset(U + tuple(x ^ 255 for x in U))
            out[code] = (a, b, c, 255)
    return out


def extensions():
    # B tables extended by five bits. Require at least one high bit.
    for cols in combinations_with_replacement(range(1, 16), 5):
        if cols[-1] < 8:
            continue
        extra = [sum(parity(y & h) << i for i, h in enumerate(cols))
                 for y in range(16)]
        if all(extra[y].bit_count() >= 2 for y in range(1, 16) if y != 8):
            yield extra


@cache
def choices(required):
    return [v for v in range(32) if all(v & u for u in required)]


def possible(B, C, s, extra):
    # For each old C response z determine all 5-bit extensions hitting
    # every B response which misses z on at least one old half.
    allowed = {}
    for z in C:
        if z == 0:
            continue
        req = frozenset(extra[y] for y in range(1, 16)
                        if not (z & B[y] & s) or not (z & B[y] & ~s))
        allowed[z] = choices(req)
    # Extend a basis greedily by the most constrained new response.
    # Try all possible images. Even zero columns on the C side are allowed.
    order = sorted(allowed, key=lambda z: len(allowed[z]))

    def search(mapping):
        if len(mapping) == 16:
            return True
        z = next(i for i in order if i not in mapping)
        for v in allowed[z]:
            if all((v ^ u) in allowed[z ^ w] for w, u in mapping.items()):
                grown = {z ^ w: v ^ u for w, u in mapping.items()}
                if search(mapping | grown):
                    return True
        return False

    return search({0: 0})


def main():
    codes = spaces()
    B = [sum(parity(y & h) << (h - 8) for h in range(8, 16)) for y in range(16)]
    check(frozenset(B) in codes)
    common = {0, 255}
    graph = {P: [Q for Q in codes if P & Q == common] for P in codes}
    check(len(graph) == 30 and all(len(v) == 8 for v in graph.values()))
    check(all(R not in graph[P] for P in graph for Q in graph[P] for R in graph[Q]))
    trials = 0
    for ext in extensions():
        for s in range(128):
            if any((ext[y].bit_count() + (B[y] & half).bit_count()) < 4
                   for y in range(1, 16) for half in (s, 255 ^ s)):
                continue
            for C in graph[frozenset(B)]:
                trials += 1
                check(not possible(B, C, s, ext))
    print("dual graph 30 vertices, 120 edges, triangle free, extension trials", trials)
    check(trials == 1792)
    # Relax the forbidden high-bit premise. This instance admits completions.
    cols = (1, 2, 4, 6, 7)
    low = [sum(parity(y & h) << i for i, h in enumerate(cols)) for y in range(16)]
    check(sum(possible(B, C, 27, low) for C in graph[frozenset(B)]) == 4)
    print("low-only positive control succeeds for 4 of 8 partners")


if __name__ == "__main__":
    main()
