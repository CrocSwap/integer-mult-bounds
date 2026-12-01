"""Replay the guarded rotations, exceptional repair and signed field routing."""

from dataclasses import dataclass
from itertools import combinations, permutations, product


def check(condition, message):
    if not condition:
        raise ValueError(message)


@dataclass(frozen=True)
class Batch:
    bank_width: int
    digit_width: int
    guard_width: int
    lanes: tuple[tuple[int, int], ...]

    @property
    def bank_mask(self):
        return (1 << self.bank_width) - 1

    @property
    def digit_mask(self):
        return (1 << self.digit_width) - 1

    @property
    def helper_mask(self):
        return (1 << self.guard_width) - 1


def read(word, start, mask):
    return (word >> start) & mask


def exceptional(batch, target, helper):
    helper_limit = batch.helper_mask + 1
    for p, q in batch.lanes:
        guard = read(target, p + batch.digit_width, helper_limit**2 - 1)
        if guard < helper_limit or guard == helper_limit**2 - 1:
            return True
        if read(helper, q, batch.helper_mask) == batch.helper_mask:
            return True
    return False


def ideal_target(batch, target, offsets):
    result = target
    for (p, _), offset in zip(batch.lanes, offsets, strict=True):
        digit = read(target, p, batch.digit_mask)
        residue = (digit + offset) & batch.digit_mask
        result = (result & ~(batch.digit_mask << p)) | (residue << p)
    return result


def rotations(batch, target, helper, offsets, *, inverse=False):
    first = sum(offset << p for (p, _), offset in zip(batch.lanes, offsets, strict=True))
    steps = (
        ("add", 1),
        ("carry", 1),
        ("guard", -1),
        ("carry", -1),
        ("guard", 1),
    )
    if inverse:
        steps = tuple((operation, -sign) for operation, sign in reversed(steps))
    for operation, sign in steps:
        if operation == "add":
            target = (target + sign * first) & batch.bank_mask
        elif operation == "carry":
            amount = sum(
                1 << q
                for (p, q), offset in zip(batch.lanes, offsets, strict=True)
                if read(target, p, batch.digit_mask) < offset
            )
            helper = (helper + sign * amount) & batch.bank_mask
        else:
            amount = sum(
                read(helper, q, batch.helper_mask) << (p + batch.digit_width)
                for p, q in batch.lanes
            )
            target = (target + sign * amount) & batch.bank_mask
    return target, helper


def radix_sort(tagged, width):
    for bit in range(width):
        mask = 1 << bit
        low = []
        high = []
        for record in tagged:
            (high if record[0] & mask else low).append(record)
        tagged = low + high
    return tagged


def replay_batch(batch, offsets):
    width = batch.bank_width
    bank_size = 1 << width
    size = bank_size**2
    records = [-1] * size
    exceptional_slots = []
    disagreement = 0
    for address in range(size):
        y, z = divmod(address, bank_size)
        bad = exceptional(batch, y, z)
        if bad:
            exceptional_slots.append(address)
        actual_y, actual_z = rotations(batch, y, z, offsets)
        actual = actual_y * bank_size + actual_z
        check(records[actual] == -1, "whole-word rotations must be bijective")
        records[actual] = address
        check(bad == exceptional(batch, actual_y, actual_z), "exception set must be invariant")
        wanted = ideal_target(batch, y, offsets) * bank_size + z
        if actual != wanted:
            check(bad, "a good lane carried into another segment")
            disagreement += 1

    tagged = []
    for address in exceptional_slots:
        y, z = divmod(address, bank_size)
        source_y, source_z = rotations(batch, y, z, offsets, inverse=True)
        source = source_y * bank_size + source_z
        check(source == records[address], "inverse address rank must identify the source")
        tag = ideal_target(batch, source_y, offsets) * bank_size + source_z
        tagged.append((tag, source))

    for address, (tag, source) in zip(exceptional_slots, radix_sort(tagged, 2 * width), strict=True):
        check(address == tag, "sorted repair must fill exactly the exceptional slots")
        records[address] = source
    for address, source in enumerate(records):
        y, z = divmod(source, bank_size)
        check(address == ideal_target(batch, y, offsets) * bank_size + z, "wrong repaired record")

    helper_limit = batch.helper_mask + 1
    check(
        len(exceptional_slots) * helper_limit**2 <= size * len(batch.lanes) * (2 * helper_limit + 1),
        "exception count exceeded the union bound",
    )
    check(len(exceptional_slots) < size, "the fixture must exercise good lanes")
    return size, disagreement


def check_lane_partitions():
    cases = 0
    for fields, width, guard in product(range(1, 49), range(1, 13), range(1, 7)):
        bank_width = fields * width
        lane_width = width + 2 * guard
        stride = (lane_width + width - 1) // width
        groups = [[] for _ in range(stride)]
        direct = []
        for digit in range(fields):
            start = digit * width
            if start + lane_width <= bank_width:
                groups[digit % stride].append(start)
            else:
                direct.append(digit)
        check(len(direct) <= stride - 1, "too many individual top digits")
        covered = list(direct)
        for starts in groups:
            check(len(starts) * guard <= bank_width, "borrowed words exceed auxiliary bank")
            check(
                all(a + lane_width <= b for a, b in zip(starts, starts[1:])),
                "guard lanes overlap",
            )
            covered.extend(start // width for start in starts)
        check(sorted(covered) == list(range(fields)), "digit missing or added twice")
        cases += 1
    return cases


def check_signed_additions():
    for width in range(1, 7):
        size = 1 << width
        for u, v in product(range(size), repeat=2):
            left = (u + v) % size
            right = (v - left) % size
            left = (left + right) % size
            check((left, right) == (v, -u % size), "three additions gave a wrong sign")


def reflection_matchings(route):
    visited = set()
    matchings = ([], [])
    for start in range(len(route)):
        if start in visited:
            continue
        cycle = [start]
        cursor = route[start]
        for _ in range(len(route) - 1):
            if cursor == start:
                break
            cycle.append(cursor)
            cursor = route[cursor]
        check(cursor == start, "route must consist of cycles")
        visited.update(cycle)
        for offset, matching in enumerate(matchings):
            for index, field in enumerate(cycle):
                mate = cycle[(offset - index) % len(cycle)]
                if field < mate:
                    matching.append((field, mate))
    return matchings


def signed_exchange(state, first, second, *, inverse=False):
    left, left_sign = state[first]
    right, right_sign = state[second]
    if inverse:
        state[first], state[second] = (right, -right_sign), (left, left_sign)
    else:
        state[first], state[second] = (right, right_sign), (left, -left_sign)


def run_matching(state, matching):
    bank_size = len(state) // 3
    bank_end = 3 * bank_size
    same_bank = [[] for _ in range(3)]
    cross_bank = []
    for first, second in matching:
        if second >= bank_end:
            state[first], state[second] = state[second], state[first]
        elif first // bank_size == second // bank_size:
            same_bank[first // bank_size].append((first, second))
        else:
            cross_bank.append((first, second))
    for first_bank, second_bank in combinations(range(3), 2):
        for first, second in cross_bank:
            if first // bank_size == first_bank and second // bank_size == second_bank:
                signed_exchange(state, first, second)
    for bank, pairs in enumerate(same_bank):
        base = ((bank + 1) % 3) * bank_size
        check(len(pairs) <= bank_size // 2, "temporary digit capacity exceeded")
        for index, (first, second) in enumerate(pairs):
            temporary = base + index
            saved = state[temporary]
            signed_exchange(state, first, temporary)
            signed_exchange(state, second, temporary)
            signed_exchange(state, first, temporary, inverse=True)
            check(state[temporary] == saved, "borrowed field did not return")


def check_route(route):
    state = [(field, 1) for field in range(len(route))]
    for matching in reflection_matchings(route):
        run_matching(state, matching)
    negative = []
    for position, (source, sign) in enumerate(state):
        if sign == -1:
            if position >= 3 * (len(route) // 3):
                state[position] = (source, 1)
            else:
                negative.append(position)
    if len(negative) % 2:
        final = negative.pop()
        state[final] = (state[final][0], 1)
    correction = list(zip(negative[::2], negative[1::2], strict=True))
    run_matching(state, correction)
    run_matching(state, correction)
    for source, destination in enumerate(route):
        check(state[destination] == (source, 1), "signed routing failed to realize the permutation")


def check_routes():
    count = 0
    for fields in range(2, 8):
        for route in permutations(range(fields)):
            check_route(route)
            count += 1
    for rows, columns in product(range(2, 13), repeat=2):
        route = tuple(j * rows + i for i in range(rows) for j in range(columns))
        check_route(route)
        count += 1
    return count


def main():
    cases = (
        Batch(6, 1, 1, ((0, 4), (3, 0))),
        Batch(8, 2, 1, ((0, 1), (4, 0))),
        Batch(8, 2, 2, ((2, 3),)),
    )
    records = 0
    disagreements = 0
    for batch in cases:
        for offsets in product(range(batch.digit_mask + 1), repeat=len(batch.lanes)):
            tested, repaired = replay_batch(batch, offsets)
            records += tested
            disagreements += repaired
    check(disagreements > 0, "the fixtures must require nontrivial carry repair")
    check_signed_additions()
    partitions = check_lane_partitions()
    routes = check_routes()
    print(
        f"PASS_GUARDED_ADDRESS_DIGITS records={records} raw_disagreements={disagreements} "
        f"partitions={partitions} permutations={routes}"
    )


if __name__ == "__main__":
    main()
