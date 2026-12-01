"""Compute the exact two-site compression of the Clifford span projector."""
from collections import Counter
from fractions import Fraction
from functools import cache
import json
from math import isqrt, lcm
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "clifford-two-site-canonical"
sys.path.insert(0, str(SOURCE))

import flag_weights as flags
from canonical import profile
from two_site_spectrum import eigenpolynomials, normal_blocks, pair_types

DIM = 16
MARKS = DIM**2
SPACE_COUNT = 2295


def need(condition, description):
    if not condition:
        raise ValueError(description)


def action(columns):
    return bytes(flags.apply(columns, mark) for mark in range(MARKS))


def pair_orbits(generators):
    """Orbits of the diagonal parabolic action on ordered pairs of marks."""
    labels = bytearray([255]) * MARKS**2
    sizes = []
    for seed in range(len(labels)):
        if labels[seed] != 255:
            continue
        label = len(sizes)
        need(label < 255, "ordered-pair label fits in one byte")
        labels[seed] = label
        queue = [seed]
        for state in queue:
            a, b = divmod(state, MARKS)
            for move in generators:
                target = move[a] * MARKS + move[b]
                if labels[target] == 255:
                    labels[target] = label
                    queue.append(target)
        sizes.append(len(queue))
    need(sum(sizes) == MARKS**2 and len(sizes) == 16, "ordered-pair orbit partition")
    return labels, tuple(sizes)


def inverse_transports():
    """Choose one symplectic transport Z -> X and return its inverse action."""
    _, masks, index = flags.spaces()
    swaps = list(flags.IDENTITY)
    swaps[0], swaps[4] = swaps[4], swaps[0]
    generators = [flags.actions(g) for g in (*flags.parabolic_generators(), tuple(swaps))]
    base = index[flags.BASE]
    transports = {base: action(flags.IDENTITY)}
    queue = [base]
    for move, _ in generators:
        need(all(move[move[mark]] == mark for mark in range(MARKS)),
             "transport generators are involutions")
    for space in queue:
        for move, lagrangians in generators:
            target = lagrangians[space]
            if target not in transports:
                transports[target] = bytes(transports[space][mark] for mark in move)
                queue.append(target)
    need(len(transports) == len(masks) == SPACE_COUNT, "all Lagrangian transports")
    for space, lookup in transports.items():
        need(all((masks[space] >> mark & 1) == (lookup[mark] < DIM)
                 for mark in range(MARKS)), "transport pulls X back to Z")
    return transports


def space_orbits(output_pair, parabolic):
    """Lagrangian orbits under linear basis changes fixing the two row indices."""
    a, b = output_pair
    moves = [flags.actions(columns)[1] for columns, lookup in parabolic
             if all(value < DIM for value in columns[:4])
             and all(value % DIM == 0 for value in columns[4:])
             and lookup[DIM * a] == DIM * a and lookup[DIM * b] == DIM * b]
    labels = bytearray(SPACE_COUNT)
    for seed in range(SPACE_COUNT):
        if labels[seed]:
            continue
        labels[seed] = 1
        queue = [seed]
        for space in queue:
            for move in moves:
                target = move[space]
                if not labels[target]:
                    labels[target] = 1
                    queue.append(target)
        yield seed, len(queue)


@cache
def signed_marks(displacement, character):
    return tuple((DIM * displacement + z, 1 - 2 * ((z & character).bit_count() % 2))
                 for z in range(DIM))


def right_average(first, second, labels, sizes):
    """Signed mass per orbit divided by its cardinality."""
    counts = [0] * len(sizes)
    for v, sign in signed_marks(*first):
        for vp, other_sign in signed_marks(*second):
            counts[labels[v * MARKS + vp]] += sign * other_sign
    ratios = tuple(Fraction(count, size) for count, size in zip(counts, sizes, strict=True))
    denominator = lcm(*(value.denominator for value in ratios))
    return tuple(int(value * denominator) for value in ratios), denominator


def flag_kernels():
    """Load the pinned exact canonical kernel and construct the raw control."""
    _, masks, _ = flags.spaces()
    data = {}
    for root in (0, 1, DIM):
        labels, reps = flags.orbits(root)
        raw = tuple(flags.rhs(flags.P.distance(flags.BASE, masks[space])) if mark == root
                    else Fraction(0) for space, mark in reps)
        canonical = flags.solution(root)
        need(flags.apply_gram(root, canonical, False) == raw, "marked Gram normal equation")
        data[root] = labels, raw, canonical
    denominator = lcm(*(x.denominator for _, raw, canonical in data.values()
                        for x in raw + canonical))
    tables = {}
    for root, (labels, raw, canonical) in data.items():
        tables[root] = (labels, tuple(int(x * denominator) for x in raw),
                        tuple(int(x * denominator) for x in canonical))
    moves = {mark: (root, flags.actions(g)) for mark, (root, g) in flags.mark_transports().items()}
    return tables, moves, denominator


def accumulate_space(space, lookup, raw_rows, canonical_rows, weights, labels, tables, moves):
    """Contract signed orbit probabilities and Walsh weights on a single X."""
    pair_rows = [(MARKS * lookup[mark], sign) for mark, sign in signed_marks(*raw_rows)]
    flag_rows = []
    for mark, sign in signed_marks(*canonical_rows):
        root, (vec, lag) = moves[mark]
        orbit_labels, raw, canonical = tables[root]
        flag_rows.append((sign, vec, lag[space] * MARKS, orbit_labels, raw, canonical))
    raw_sum = canonical_sum = 0
    for w, w_preimage in enumerate(lookup):
        average = sum(sign * weights[labels[row + w_preimage]] for row, sign in pair_rows)
        if not average:
            continue
        raw_weight = canonical_weight = 0
        for sign, vec, row, orbit_labels, raw, canonical in flag_rows:
            label = orbit_labels[row + vec[w]]
            raw_weight += sign * raw[label]
            canonical_weight += sign * canonical[label]
        raw_sum += average * raw_weight
        canonical_sum += average * canonical_weight
    return raw_sum, canonical_sum


def block_entry(first, second, spaces, transports, pair_labels, sizes, tables, moves, den):
    """Return matching entries from the raw and projected normal operators."""
    rows, columns = first
    other_rows, other_columns = second
    weights, weight_den = right_average(columns, other_columns, pair_labels, sizes)
    _, masks, _ = flags.spaces()
    totals = [0] * 5
    controls = [0] * 5
    for space, multiplicity in spaces:
        raw, canonical = accumulate_space(space, transports[space], rows, other_rows,
                                          weights, pair_labels, tables, moves)
        shell = flags.P.distance(flags.BASE, masks[space])
        totals[shell] += multiplicity * canonical
        controls[shell] += multiplicity * raw

    # The symmetrized monomial has coefficient sqrt(2) for each matching of
    # distinct matrix units. The basis V_{S,p} has squared Hilbert-Schmidt norm DIM.
    normalization = 1 if rows[0] == rows[1] and columns[0] == columns[1] else 2
    normalizer = Fraction(normalization * (flags.P.ORDER // SPACE_COUNT), DIM * weight_den * den)
    shell_weights = [flags.rhs(shell) for shell in range(5)]
    return tuple(normalizer * sum(value * h for value, h in zip(xs, shell_weights, strict=True))
                 for xs in (controls, totals))


def projection_blocks():
    parabolic = tuple((columns, action(columns)) for columns in flags.parabolic_generators())
    pair_labels, sizes = pair_orbits(tuple(move for _, move in parabolic))
    transports = inverse_transports()
    tables, moves, den = flag_kernels()
    types = pair_types(4)
    blocks = {}
    controls = {}
    partitions = {}
    for row_name, (rows, _) in types.items():
        spaces = tuple(space_orbits(rows, parabolic))
        need(sum(size for _, size in spaces) == SPACE_COUNT, "row stabilizer orbit partition")
        partitions[row_name] = len(spaces)
        for column_name, (columns, _) in types.items():
            direct = rows, columns
            crossed = rows, columns[::-1]
            entry_pairs = [(direct, direct)]
            if rows[0] != rows[1] and columns[0] != columns[1]:
                entry_pairs.extend(((crossed, crossed), (direct, crossed), (crossed, direct)))
            entries = tuple(block_entry(first, second, spaces, transports, pair_labels, sizes,
                                        tables, moves, den) for first, second in entry_pairs)
            raw, projected = zip(*entries, strict=True)
            if len(entries) == 4:
                need(raw[2] == raw[3] and projected[2] == projected[3], "symmetric block")
            key = row_name, column_name
            blocks[key] = projected[:3]
            controls[key] = raw[:3]
    need(controls == normal_blocks(), "independent raw normal operator comparison")
    need(tuple(partitions.values()) == (19, 47, 47, 154), "row stabilizer census")
    return blocks


def all_frozen_check():
    """Contract the separate five-shell inverse on the all-E00 observation."""
    counts = Counter(flags.P.quotient()[2])
    group_fiber, remainder = divmod(flags.P.ORDER, SPACE_COUNT)
    need(remainder == 0, "Lagrangian stabilizer order")
    weighted = (counts[j] * value * Fraction(1, 4**13) * Fraction(-1, 64)**j
                for j, value in enumerate(profile()))
    return DIM * group_fiber * sum(weighted)


def check_extrema(blocks, low, high):
    """Bound every block by the extremal scalar entries using principal minors."""
    for key, entries in blocks.items():
        if len(entries) == 1:
            value, = entries
            need(low <= value <= high, "scalar spectrum bounds")
            need((value == low) == (key in {("00", "xy"), ("xy", "00")}),
                 "minimum occurs on both transposed scalar types")
            need((value == high) == (key == ("00", "00")), "maximum occurs on the all-E00 line")
        else:
            a, b, c = entries
            need(low < a < high and low < b < high, "two-dimensional diagonal bounds")
            need((a - low) * (b - low) > c*c, "strict lower determinant bound")
            need((high - a) * (high - b) > c*c, "strict upper determinant bound")


def main():
    blocks = projection_blocks()
    expected = json.loads((HERE / "BLOCKS.json").read_text())
    found = {",".join(key): list(map(str, entries)) for key, entries in blocks.items()}
    need(found == expected, "exact block certificate")

    low, = blocks["00", "xy"]
    high, = blocks["00", "00"]
    need(0 < low < high < 1, "positive squared cosines strictly below one")
    need(high == all_frozen_check(), "independent unmarked all-frozen projection")
    check_extrema(blocks, low, high)
    factors = eigenpolynomials(4, blocks)
    degrees = Counter(len(poly) - 1 for poly in factors)
    need(degrees == {1: 11, 2: 1}, "spectrum characteristic factor degrees")
    (leading, linear, constant), = (poly for poly in factors if len(poly) == 3)
    need(leading == 1, "monic quadratic")
    discriminant = linear*linear - 4*constant
    need(discriminant > 0, "quadratic has distinct real roots")
    numerator, denominator = discriminant.as_integer_ratio()
    need(isqrt(numerator)**2 != numerator or isqrt(denominator)**2 != denominator,
         "quadratic roots are irrational")
    rank = sum((len(poly) - 1) * count for poly, count in factors.items())
    need(rank == 32896, "positive multiplicity agrees with symmetric sector")

    print(f"PASS: 13 distinct positive squared cosines, rank {rank}, nullity {DIM**4 - rank}")
    print(f"Minimum {low} (multiplicity {factors[1, -low]})")
    print(f"Maximum {high} (multiplicity {factors[1, -high]})")
    print(f"Squared condition number on the symmetric sector: {high/low}")


if __name__ == "__main__":
    main()
