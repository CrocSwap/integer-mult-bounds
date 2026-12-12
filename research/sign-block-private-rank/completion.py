"""Exact block diagonal completion for the ordered sign matrix.

Ali Romman with OpenAI Codex assistance. Apache-2.0.
"""
from itertools import repeat


def ceil_div(n, d):
    return -(-n // d)


def private_cost(m, k, drop):
    """Return the least private rank for shared rank at most m*k-drop."""
    if m < 4 or m % 2 or k < 1 or not 0 <= drop <= m*k//2:
        raise ValueError("Need even m >= 4, k >= 1 and 0 <= drop <= m*k/2")
    r = m // 2
    y = max(0, drop - k)
    return max(drop + ceil_div(drop, m-1), 2 * (y + ceil_div(y, r-1)))


def pieces(m, k, drop):
    """Yield pairs (active sites, width) for direct summands."""
    private_cost(m, k, drop)
    r = m // 2
    q = ceil_div(drop, m-1)
    if not q:
        yield 0, k
    elif drop + q <= 2*k:
        yield from repeat((m, r), q-1)
        last = drop - (q-1)*(m-1) + 1
        width = ceil_div(last, 2)
        yield last, width
        unused = k - r*(q-1) - width
        if unused:
            yield 0, unused
    else:
        y = drop - k
        h = ceil_div(y, r-1)
        extra = k - h
        for _ in range(h):
            a = 1 + min(y, r-1)
            width = 1 + min(extra, a-1)
            yield 2*a, width
            y -= a-1
            extra -= width-1


def factors(t, w):
    """Yield (column, unit row index) pairs for the t active diagonal blocks."""
    if not t:
        return
    a = ceil_div(t, 2)
    pivot = a - w
    for j in range(t):
        f = j // 2

        def sign(i):
            if i == f:
                return (-1)**j
            return 1 if i > f else -1

        # Each signed column is constant from pivot onward.
        # The group at f must have value one.
        scale = sign(min(f, pivot))
        column = [scale * sign(i) * sign(pivot) for i in range(pivot, a)]
        yield column, max(f, pivot) - pivot


def diagonal(m, k, drop):
    """Return the m diagonal blocks of J. The private part is their negative."""
    blocks = [[[0]*k for _ in range(k)] for _ in range(m)]
    offset = 0
    for t, w in pieces(m, k, drop):
        for site, (column, row) in enumerate(factors(t, w)):
            j = offset + row
            for i, entry in enumerate(column):
                blocks[site][offset+i][j] = entry
        offset += w
    return blocks
