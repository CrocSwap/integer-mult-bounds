#!/usr/bin/env python3
"""Check the packed address maps and finite sparse-repair witnesses."""

from itertools import product
from math import prod


def require(condition, context):
    if not condition:
        raise ValueError(context)


def pack(words, widths):
    packed = 0
    for word, width in zip(words, widths, strict=True):
        packed = (packed << width) | word
    return packed


def unpack(packed, widths):
    words = []
    for width in reversed(widths):
        words.append(packed & ((1 << width) - 1))
        packed >>= width
    return tuple(reversed(words))


def adjust_guards(pairs, offsets, width, direction):
    data = pairs[1::2]
    guards = pairs[::2]
    word = pack(guards, width)
    flags = pack(tuple(int(w < c) for w, c in zip(data, offsets, strict=True)), width)
    changed = unpack((word + direction * flags) % (1 << sum(width)), width)
    return tuple(value for pair in zip(changed, data, strict=True) for value in pair)


def packed_body(address, widths, guard_widths, offsets, inverse=False):
    offset_word = pack(tuple(value for c in offsets for value in (0, c)), widths)
    modulus = 1 << sum(widths)
    if inverse:
        address = adjust_guards(address, offsets, guard_widths, +1)
        return unpack((pack(address, widths) - offset_word) % modulus, widths)
    added = unpack((pack(address, widths) + offset_word) % modulus, widths)
    return adjust_guards(added, offsets, guard_widths, -1)


def padded_direct(t, modulus, offset):
    return (t + offset) % modulus if t < modulus else t


def padded_body(t, moduli, offset, low_range, inverse=False):
    modulus, padded = moduli
    if modulus == padded:
        direction = -1 if inverse else 1
        return (t + direction * offset) % padded
    w = t if inverse else (t + offset) % padded
    high, low = divmod(w, low_range)
    delta = padded - modulus if (high + 1) * low_range <= offset else 0
    if inverse:
        w = high * low_range + (low - delta) % low_range
        return (w - offset) % padded
    return high * low_range + (low + delta) % low_range


def repair_records(raw, ideal, inverse, marked, width):
    """Use addresses as unique record tokens, and check the tagged merge."""
    size = len(raw)
    require(sorted(raw) == list(range(size)), "raw is not a permutation")
    require(sorted(ideal) == list(range(size)), "ideal is not a permutation")
    stream = [-1] * size
    for source, destination in enumerate(raw):
        stream[destination] = source

    slots = []
    tagged = []
    for destination, token in enumerate(stream):
        source = inverse[destination]
        require(token == source, ("inverse", destination, token, source))
        target = ideal[source]
        if marked[destination]:
            slots.append(destination)
            tagged.append((target, token))
        else:
            require(target == destination, ("missed repair slot", destination, target))

    for bit in range(width):
        zeros = [entry for entry in tagged if not (entry[0] >> bit) & 1]
        ones = [entry for entry in tagged if (entry[0] >> bit) & 1]
        tagged = zeros + ones
    for slot, (key, token) in zip(slots, tagged, strict=True):
        require(slot == key, ("repair key outside marked slots", slot, key))
        stream[slot] = token
    require(all(stream[y] == x for x, y in enumerate(ideal)), "incorrect tagged merge")
    return len(slots)


def check_guarded():
    checked = 0
    repaired = 0
    for guard_width in (1, 2, 3):
        guard = (guard_width,) * 2
        widths = (guard_width, 2, guard_width, 3)
        width = sum(widths)
        addresses = tuple(unpack(y, widths) for y in range(1 << width))
        marked = tuple((1 << guard_width) - 1 in address[::2] for address in addresses)
        for offsets in product(range(4), range(8)):
            raw = [
                pack(packed_body(address, widths, guard, offsets), widths)
                for address in addresses
            ]
            inverse = [
                pack(packed_body(address, widths, guard, offsets, inverse=True), widths)
                for address in addresses
            ]
            ideal = [
                pack((g0, (u0 + offsets[0]) % 4, g1, (u1 + offsets[1]) % 8), widths)
                for g0, u0, g1, u1 in addresses
            ]
            checked += len(raw)
            repaired += repair_records(raw, ideal, inverse, marked, width)
    address = (0, 1, 1, 7)
    body = packed_body(address, (1, 2, 1, 3), (1, 1), (0, 1))
    require(body[1] == 2, "carry did not reach the neighboring payload")
    try:
        repair_records([1, 0], [0, 1], [1, 0], [False, True], 1)
    except ValueError as error:
        require(error.args[0][0] == "missed repair slot", "wrong repair rejection")
    else:
        raise ValueError("omitted repair slot was accepted")
    return checked, repaired


def check_padded_words():
    checked = 0
    mismatches = 0
    saw_kept_padding = False
    saw_boundary = False
    for width in range(2, 7):
        padded = 1 << width
        for low_width in range(1, width):
            low_range = 1 << low_width
            for delta in range(min(low_range, 5)):
                modulus = padded - delta
                for offset in range(modulus):
                    bad = 0
                    for t in range(padded):
                        word = padded_body(t, (modulus, padded), offset, low_range)
                        source = padded_body(word, (modulus, padded), offset, low_range, True)
                        require(source == t, ("inverse padded approximation", t, word, source))
                        ideal = padded_direct(t, modulus, offset)
                        if word != ideal:
                            bad += 1
                            saw_kept_padding |= t >= modulus
                            w = (t + offset) % padded
                            if t < modulus and w < modulus:
                                straddles = w < offset and w // low_range == offset // low_range
                                saw_boundary |= straddles and w % low_range < low_range - delta
                    bound = 2 * delta + low_range + (padded // low_range) * delta
                    require(bad <= bound, ("padded mismatch count", padded, modulus, offset))
                    mismatches += bad
                    checked += padded
    require(saw_kept_padding and saw_boundary, "missing padding or partial-interval control")
    return checked, mismatches


def crt_offsets(address, level, moduli, weights, inverses, reverse):
    offsets = [0] * len(moduli)
    for start, split, end in level:
        if any(address[j] >= moduli[j] for j in range(start, split)):
            continue
        contribution = 0
        for j in range(start, split):
            digit = (address[j] - inverses[j] * contribution) % moduli[j]
            contribution += weights[j] * digit
        for i in range(split, end):
            direction = -1 if reverse else 1
            offsets[i] = (direction * inverses[i] * contribution) % moduli[i]
    return offsets


def crt_stage(address, offsets, geometry, mode):
    output = []
    for t, offset, (modulus, padded, low) in zip(address, offsets, geometry, strict=True):
        if mode == "ideal":
            output.append(padded_direct(t, modulus, offset))
        else:
            output.append(padded_body(t, (modulus, padded), offset, low, mode == "inverse"))
    return tuple(output)


def balanced_levels(count):
    intervals = [(0, count)]
    levels = []
    for _ in range((count - 1).bit_length()):
        level = [(lo, (lo + hi) // 2, hi) for lo, hi in intervals if hi > lo + 1]
        levels.append(level)
        intervals = [(left, right) for lo, mid, hi in level for left, right in ((lo, mid), (mid, hi))]
    return levels


def check_crt(moduli):
    widths = tuple((modulus - 1).bit_length() for modulus in moduli) + (1,)
    geometry = tuple((a, 1 << w, 1 << (w - 1)) for a, w in zip(moduli, widths))
    weights = tuple(prod(moduli[:i]) for i in range(len(moduli)))
    inverses = tuple(pow(w, -1, a) for w, a in zip(weights, moduli, strict=True))
    levels = balanced_levels(len(moduli))
    width = sum(widths)
    addresses = tuple(unpack(y, widths) for y in range(1 << width))
    layout = list(range(len(addresses)))
    checked = 0
    repaired = 0
    for reverse in (False, True):
        schedule = levels if reverse else reversed(levels)
        for level in schedule:
            destinations = {mode: [] for mode in ("ideal", "raw", "inverse")}
            for address in addresses:
                offsets = crt_offsets(address[:-1], level, moduli, weights, inverses, reverse)
                for mode, targets in destinations.items():
                    result = crt_stage(address[:-1], offsets, geometry, mode)
                    targets.append(pack(result + address[-1:], widths))
            ideal_by_source = destinations["ideal"]
            raw = destinations["raw"]
            inverse = destinations["inverse"]
            marked = [ideal_by_source[source] != slot for slot, source in enumerate(inverse)]
            repaired += repair_records(raw, ideal_by_source, inverse, marked, width)
            checked += len(addresses)
            layout = [ideal_by_source[y] for y in layout]
        for source, packed in zip(addresses, layout, strict=True):
            result = unpack(packed, widths)
            require(result[-1] == source[-1], "spectator changed")
            valid = tuple(t < a for t, a in zip(source, moduli))
            require(valid == tuple(t < a for t, a in zip(result, moduli)), "padding moved")
            if reverse:
                require(source == result, ("CRT round trip", source, result))
            elif all(valid):
                value = sum(w * t for w, t in zip(weights, source))
                expected = tuple(value * mu % a for mu, a in zip(inverses, moduli, strict=True))
                require(result[:-1] == expected, ("direct CRT", source, result, expected))
    require(repaired > 0, "missing nontrivial CRT repair")
    return checked, repaired


def main():
    guarded, guard_repairs = check_guarded()
    padded, padded_misses = check_padded_words()
    crt = [check_crt(moduli) for moduli in ((3, 5, 7, 8), (5, 7, 8, 9))]
    print(f"Guarded rotations: {guarded} endpoints, {guard_repairs} marked slots")
    print(f"Padded words: {padded} endpoints, {padded_misses} exact mismatches")
    print(f"CRT: {sum(rows for rows, _ in crt)} endpoints, {sum(repaired for _, repaired in crt)} repairs")
    print("PASS_BATCHED_CRT_ADDRESS_ROTATIONS")


if __name__ == "__main__":
    main()
