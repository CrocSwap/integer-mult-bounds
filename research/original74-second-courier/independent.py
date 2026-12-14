#!/usr/bin/env python3.12
"""Blind exact verification of one p104 accumulated-block word replacement."""

import argparse
from collections import Counter
from decimal import Decimal, ROUND_CEILING, ROUND_FLOOR, localcontext
from difflib import SequenceMatcher
from fractions import Fraction
from functools import cache
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys


@cache
def coefficient(value):
    assert isinstance(value, str), ("coefficient_encoding", value)
    result = Fraction(value)
    assert result, ("zero_coefficient", value)
    return result


def digest(value):
    return sha256(json.dumps(value, separators=(",", ":"), sort_keys=True).encode()).hexdigest()


def load(path):
    data = Path(path).read_bytes()
    return json.loads(gzip.decompress(data) if data[:2] == b"\x1f\x8b" else data), sha256(data).hexdigest()


def binary_basis(generators):
    pivots = {}
    for vector in generators:
        while vector and vector.bit_length() in pivots:
            vector ^= pivots[vector.bit_length()]
        if vector:
            pivots[vector.bit_length()] = vector
    return pivots


def in_span(vector, basis):
    while vector and vector.bit_length() in basis:
        vector ^= basis[vector.bit_length()]
    return vector == 0


def word_metadata(word):
    assert set(word) == {
        "schema", "public", "owned_fields", "frames", "ports", "live",
        "initial", "final", "hosted", "program",
    }
    assert word["schema"] == "p104-accumulated-block-composition/2"
    public, owned = word["public"], word["owned_fields"]
    assert type(public) is int and public > 0
    assert type(owned) is int and owned > 0
    frames = word["frames"]
    assert len({tuple(frame) for frame in frames}) == len(frames)
    for frame in frames:
        assert all(type(mask) is int and 0 < mask < 512 for mask in frame)
    bases = tuple(binary_basis(frame) for frame in frames)
    assert all(len(frame) == len(basis) for frame, basis in zip(frames, bases))
    assert sum(not frame for frame in frames) == 1
    for key in ("initial", "final"):
        assert len(word[key]) == public
        assert all(type(chart) is int and 0 <= chart < len(frames) for chart in word[key])
    ports, live = word["ports"], word["live"]
    assert len(ports) == len(set(ports)) == len(live) == len(set(live)) == 104
    assert all(type(field) is int and 0 <= field < public for field in live)
    assert all(frames[word['initial'][field]] == [port] for port, field in zip(ports, live))
    return bases


def fields(op):
    return op[1:3] if op[0] in ("ADD", "COPY") else op[1:2]


def touches_owned(op, public):
    return op[0] == "COPY" or any(field >= public for field in fields(op))


def scan(word, program, bases, cuts):
    """Check every chart and owner and derive all MOVE quotient ranks."""
    public, owned = word["public"], word["owned_fields"]
    capacity = public + owned
    charts = list(word["initial"]) + [None] * owned
    generations = [0] * capacity
    snapshots = {}
    private = []
    move_ranks = {}
    price = Counter()
    private_moves = Counter()
    lengths = {"ADD": 5, "COPY": 5, "SCALE": 4, "INIT": 3, "CLEAR": 3, "MOVE": 5}

    @cache
    def quotient(source, destination):
        small, large = sorted((source, destination), key=lambda chart: len(bases[chart]))
        assert all(in_span(mask, bases[large]) for mask in word["frames"][small]), (
            "non_nested_move", source, destination,
        )
        rank = len(bases[large]) - len(bases[small])
        assert rank > 0, ("zero_move_rank", source, destination)
        return rank

    for index, op in enumerate(program):
        if index in cuts:
            snapshots[index] = tuple(charts), tuple(generations)
        kind = op[0]
        assert kind in lengths and len(op) == lengths[kind], ("opcode", index, op)
        operands = fields(op)
        assert all(type(field) is int and 0 <= field < capacity for field in operands), (
            "field_range", index, op,
        )
        target = op[1]
        observed = touches_owned(op, public)
        if observed:
            before = tuple((field, charts[field], generations[field]) for field in operands)

        if kind == "MOVE":
            _, _, source, destination, private_flag = op
            assert type(source) is type(destination) is int
            assert 0 <= source < len(bases) and 0 <= destination < len(bases)
            assert charts[target] == source, ("move_source", index, op, charts[target])
            assert type(private_flag) is bool and private_flag == (target >= public), (
                "move_ownership", index, op,
            )
            rank = quotient(source, destination)
            if private_flag:
                private_moves[rank] += 1
            else:
                assert len(bases[source]) < len(bases[destination]), ("public_contraction", index, op)
                price[rank] += 1
            move_ranks[index] = rank
            charts[target] = destination
        else:
            chart = op[-1]
            assert type(chart) is int and 0 <= chart < len(bases), ("chart_range", index, op)
            if kind == "INIT":
                assert target >= public and charts[target] is None, ("init_ownership", index, op)
                generations[target] += 1
                charts[target] = chart
            else:
                assert all(charts[field] == chart for field in operands), (
                    "operand_chart_or_lifetime", index, op,
                )
                if kind == "CLEAR":
                    assert target >= public, ("clear_ownership", index, op)
                    charts[target] = None
                else:
                    if kind in ("ADD", "COPY"):
                        assert target != op[2], ("aliased_operands", index, op)
                    if kind == "COPY":
                        assert target >= public, ("copy_destination", index, op)
                    coefficient(op[-2])

        if observed:
            after = tuple((field, charts[field], generations[field]) for field in operands)
            private.append((op, before, after))

    if len(program) in cuts:
        snapshots[len(program)] = tuple(charts), tuple(generations)
    assert charts[:public] == word["final"], "public_return_charts"
    assert charts[public:] == [None] * owned, "owned_fields_live_at_return"
    assert all(generations[public:]), "unused_owned_field"
    return snapshots, private, price, move_ranks, private_moves


def align(base, candidate):
    start = 0
    while start < min(len(base), len(candidate)) and base[start] == candidate[start]:
        start += 1
    assert start < min(len(base), len(candidate)), "replacement_has_no_common_interior_cut"
    end_a, end_b = len(base), len(candidate)
    while end_a > start and end_b > start and base[end_a - 1] == candidate[end_b - 1]:
        end_a -= 1
        end_b -= 1
    middle_a, middle_b = base[start:end_a], candidate[start:end_b]
    edits = SequenceMatcher(None, middle_a, middle_b, autojunk=False).get_opcodes()
    assert edits
    return start, end_a, end_b, edits


def shifted(row, source, factor):
    result = row.copy()
    for index, value in source.items():
        total = result.get(index, 0) + factor * value
        if total:
            result[index] = total
        else:
            result.pop(index, None)
    return result


def forward(rows, op):
    """Apply a coefficient-space elementary map in chart-normalized coordinates."""
    kind, target = op[:2]
    if kind == "ADD":
        rows[target] = shifted(rows[target], rows[op[2]], coefficient(op[3]))
    elif kind == "SCALE":
        rows[target] = shifted({}, rows[target], coefficient(op[2]))
    elif kind == "COPY":
        rows[target] = shifted({}, rows[op[2]], coefficient(op[3]))
    elif kind == "INIT":
        rows[target] = {}
    elif kind == "CLEAR":
        del rows[target]


def transpose(program, output):
    """Pull one unit output functional back using elementary transposes."""
    weights = {output: Fraction(1)}
    for op in reversed(program):
        kind, target = op[:2]
        weight = weights.get(target)
        if weight is None:
            continue
        if kind == "ADD":
            source = op[2]
            value = weights.get(source, 0) + weight * coefficient(op[3])
            if value:
                weights[source] = value
            else:
                weights.pop(source, None)
        elif kind == "SCALE":
            weights[target] = weight * coefficient(op[2])
        elif kind == "COPY":
            del weights[target]
            source = op[2]
            value = weights.get(source, 0) + weight * coefficient(op[3])
            if value:
                weights[source] = value
            else:
                weights.pop(source, None)
        elif kind in ("INIT", "CLEAR"):
            del weights[target]
    return weights


def row_items(row):
    return sorted((field, value.numerator, value.denominator) for field, value in row.items())


def direct_edits(middle_a, middle_b, edits, public):
    affected = set()
    changed = []
    for tag, i, j, k, l in edits:
        if tag == "equal":
            continue
        left, right = middle_a[i:j], middle_b[k:l]
        assert not any(touches_owned(op, public) for op in left + right), "edited_private_or_copy"
        for op in left + right:
            affected.add(op[1])
        changed.append((i, j, k, l))
    return affected, changed


def read_operands(op):
    kind = op[0]
    if kind == "INIT":
        return ()
    if kind == "COPY":
        return op[2:3]
    return fields(op)


def prove_replacement(base, candidate, start, end_a, end_b, edits, entry, exit_state, public):
    middle_a, middle_b = base[start:end_a], candidate[start:end_b]
    affected, changed = direct_edits(middle_a, middle_b, edits, public)
    initial = {field: {field: Fraction(1)} for field, chart in enumerate(entry[0]) if chart is not None}
    rows_a, rows_b = initial.copy(), initial.copy()
    private_observations = []
    exterior = {}
    exterior_after_edit = {}
    transient = []
    last_edit_a, last_edit_b = {}, {}

    for i, j, k, l in changed:
        for index, op in enumerate(middle_a[i:j], start + i):
            last_edit_a[op[1]] = index
        for index, op in enumerate(middle_b[k:l], start + k):
            last_edit_b[op[1]] = index
    last_edit = {field: (last_edit_a.get(field, -1), last_edit_b.get(field, -1)) for field in affected}

    for tag, i, j, k, l in edits:
        if tag != "equal":
            for op in middle_a[i:j]:
                forward(rows_a, op)
            for op in middle_b[k:l]:
                forward(rows_b, op)
            continue
        assert middle_a[i:j] == middle_b[k:l], "alignment_mismatch"
        for offset, op in enumerate(middle_a[i:j]):
            at_a, at_b = start + i + offset, start + k + offset
            observed = touches_owned(op, public)
            operands = fields(op)
            if observed:
                before = [row_items(rows_a[field]) if field in rows_a else None for field in operands]
                assert all(rows_a.get(f) == rows_b.get(f) for f in operands), (
                    "private_observation_before", at_a, at_b, op,
                )
            for field in read_operands(op):
                equal = rows_a[field] == rows_b[field]
                if field in affected and op[1] not in affected:
                    assert equal, ("exterior_read", at_a, at_b, field, op)
                    exterior.setdefault(field, [at_a, at_b, op])
                    last_a, last_b = last_edit[field]
                    if at_a > last_a and at_b > last_b:
                        exterior_after_edit.setdefault(field, [at_a, at_b, op])
                if not equal:
                    assert not observed and op[1] in affected, ("uncontained_difference", at_a, op)
                    transient.append([at_a, at_b, field, op[1]])
            forward(rows_a, op)
            forward(rows_b, op)
            if observed:
                assert all(rows_a.get(f) == rows_b.get(f) for f in operands), (
                    "private_observation_after", at_a, at_b, op,
                )
                after = [row_items(rows_a[field]) if field in rows_a else None for field in operands]
                private_observations.append([op, before, after])

    assert rows_a.keys() == rows_b.keys() == {
        field for field, chart in enumerate(exit_state[0]) if chart is not None
    }, "live_rows_at_exit"
    unequal = [field for field in rows_a if rows_a[field] != rows_b[field]]
    assert not unequal, ("boundary_rows", unequal)

    written = {op[1] for op in middle_a + middle_b}
    reverse_outputs = sorted(written & rows_a.keys())
    for field in reverse_outputs:
        back_a = transpose(middle_a, field)
        back_b = transpose(middle_b, field)
        assert back_a == back_b == rows_a[field], ("transpose", field)

    assert base[end_a:] == candidate[end_b:]
    first_suffix_reads = {}
    first_suffix_operand_reads = {}
    for offset, op in enumerate(base[end_a:]):
        a_index, b_index = end_a + offset, end_b + offset
        record = [a_index, b_index, op]
        for field in read_operands(op):
            if field not in affected:
                continue
            first_suffix_reads.setdefault(field, record)
            if op[0] != "MOVE":
                first_suffix_operand_reads.setdefault(field, record)
            if op[1] not in affected:
                exterior.setdefault(field, record)
                exterior_after_edit.setdefault(field, record)

    return {
        "edit_blocks": [[start + i, start + j, start + k, start + l] for i, j, k, l in changed],
        "edited_destination_fields": sorted(affected),
        "cut_input_rows": len(initial),
        "cut_output_rows": len(rows_a),
        "cut_rows_sha256": digest([(field, row_items(rows_a[field])) for field in sorted(rows_a)]),
        "all_public_return_rows": public,
        "adjoint_nonidentity_rows_checked": len(reverse_outputs),
        "adjoint_identity_rows_by_no_write": len(rows_a) - len(reverse_outputs),
        "transient_shared_reads": transient,
        "first_suffix_reads_or_public_return": {
            field: first_suffix_reads.get(field, ["PUBLIC_RETURN", field]) for field in sorted(affected)
        },
        "first_suffix_operand_reads_or_public_return": {
            field: first_suffix_operand_reads.get(field, ["PUBLIC_RETURN", field])
            for field in sorted(affected)
        },
        "first_read_by_unchanged_destination_or_public_return": {
            field: exterior.get(field, ["PUBLIC_RETURN", field]) for field in sorted(affected)
        },
        "first_exterior_read_after_last_edit_or_public_return": {
            field: exterior_after_edit.get(field, ["PUBLIC_RETURN", field]) for field in sorted(affected)
        },
        "edited_field_exit_rows": {
            field: {"chart": exit_state[0][field], "row": row_items(rows_a[field])}
            for field in sorted(affected)
        },
        "private_cut_observations": dict(Counter(entry[0][0] for entry in private_observations)),
        "private_cut_values_sha256": digest(private_observations),
    }


def moves_in_edits(program, ranks, start, changed_ranges):
    result = []
    for begin, end in changed_ranges:
        for index in range(start + begin, start + end):
            if index in ranks:
                result.append([index, program[index], ranks[index]])
    return result


def normalized_bins(bins):
    return {rank: count for rank, count in sorted(bins.items()) if count}


def signed_bins(left, right):
    result = Counter(left)
    result.subtract(right)
    return normalized_bins(result)


def word_delta(price_a, price_b, removed, added):
    derived = signed_bins(
        Counter(record[2] for record in added), Counter(record[2] for record in removed),
    )
    assert derived == signed_bins(price_b, price_a), "move_delta_disagrees_with_full_scan"
    assert derived, "empty_rank_delta"
    return derived


def target_contract(word, caller, bases):
    assert set(caller) == {"schema", "stages", "ambient_rank", "roles", "types", "events", "ops_note"}
    assert caller["schema"] == "mixed-root-caller/1"
    stages, roles = caller["stages"], caller["roles"]
    assert type(stages) is int and stages > 0
    assert type(roles) is int and roles > 0 and caller["ambient_rank"] == 2 * roles + 1
    assert set(caller["types"]) == {"A", "B"}
    a, b = (caller["types"][name] for name in ("A", "B"))
    assert a["form"] == "two-chain-HOST2" and b["form"] == "hosted-HOST"
    assert a["offset"] == 0 and b["offset"] == a["roles"]
    assert a["roles"] + b["roles"] == roles
    assert len(a["ports"]) + len(b["ports"]) == len(word["ports"])
    assert sorted(a["ports"] + b["ports"]) == list(range(len(word["ports"])))
    for target_type in (a, b):
        diagonal = target_type["diagonal"]
        assert len(diagonal) == target_type["roles"]
        assert all(len(row) == stages + 2 and set(row) <= {-1, 0, 1} for row in diagonal)
    joints = [event for event in caller["events"] if event[0] == "J"]
    assert [event[1] for event in joints] == list(range(1, stages + 1))
    for _, stage, a_roles, b_roles in joints:
        assert all(a["offset"] <= role < b["offset"] for role in a_roles)
        assert all(b["offset"] <= role < roles for role in b_roles[:2])
        assert len(a_roles) == 4 and len(b_roles) == 4
    hosted = word["hosted"]
    assert a["ports"] == hosted["Dports"]
    assert (a["alpha2"], a["beta2"]) == (hosted["alpha2"], hosted["beta2"])
    for key in ("X2", "Y2"):
        assert len(hosted[key]) == len(a["ports"])
        assert len(set(hosted[key])) == len(hosted[key])
        assert all(type(field) is int and 0 <= field < word["public"] for field in hosted[key])
    return {
        "caller_schema": caller["schema"],
        "caller_target_types_sha256": digest(caller["types"]),
        "caller_event_stream_sha256": digest(caller["events"]),
        "hosted_and_ports_sha256": digest([word[key] for key in ("hosted", "ports", "live")]),
        "word_initial_charts_sha256": digest(word["initial"]),
        "word_final_charts_sha256": digest(word["final"]),
        "word_final_chart_ranks": normalized_bins(Counter(len(bases[chart]) for chart in word["final"])),
        "stages": stages,
        "joints": len(joints),
    }


def invoice_bins(invoice, key):
    entries = invoice[key]
    assert all(str(int(rank)) == rank and int(rank) > 0 for rank in entries)
    assert all(type(count) is int and count > 0 for count in entries.values())
    return {int(rank): count for rank, count in entries.items()}


def rank_mass(bins):
    return sum(rank * count for rank, count in bins.items())


def candidate_invoice(original_p, original_t, original_s, delta_p):
    p = Counter(original_p)
    p.update(delta_p)
    assert all(count >= 0 for count in p.values()), "negative_price_count"
    return normalized_bins(p), original_t.copy(), original_s - rank_mass(delta_p)


def reconcile(original, proposed, full_word_delta):
    p, t, slack = original
    new_p, new_t, new_slack = proposed
    rank_delta = signed_bins(new_p, p)
    assert rank_delta == full_word_delta, ("signed_price_delta", rank_delta, full_word_delta)
    assert new_t == t, "changed_target_bins"
    assert new_slack - slack == -rank_mass(rank_delta), "incorrect_signed_slack_delta"
    assert rank_mass(new_t) - rank_mass(new_p) == new_slack, "incorrect_signed_rank_mass"


def log_interval(rank):
    if rank == 1:
        return Decimal(0), Decimal(0)
    x = Decimal(rank).ln()
    return x.next_minus(), x.next_plus()


def bill_interval(signed, k_low, k_high, logs, derivative=False):
    """Enclose a rank bill or its derivative using directed Decimal operations.

    Decimal ln and exp are correctly rounded to nearest. Adjacent representable
    values enclose them. Directed rounding encloses the other operations.
    """
    lower, upper = Decimal(0), Decimal(0)
    with localcontext() as ctx:
        ctx.prec = 56
        for rank, count in sorted(signed.items()):
            log_low, log_high = logs[rank]
            if rank == 1:
                if derivative:
                    continue
                low, high = Decimal(1), Decimal(1)
            else:
                ctx.rounding = ROUND_FLOOR
                product_low = k_low * log_low
                ctx.rounding = ROUND_CEILING
                product_high = k_high * log_high
                low = product_high.copy_negate().exp().next_minus()
                high = product_low.copy_negate().exp().next_plus()
            if derivative:
                count = -count
                ctx.rounding = ROUND_FLOOR
                low *= log_low
                ctx.rounding = ROUND_CEILING
                high *= log_high
            weight = Decimal(rank * count)
            if count < 0:
                low, high = high, low
            ctx.rounding = ROUND_FLOOR
            lower += weight * low
            ctx.rounding = ROUND_CEILING
            upper += weight * high
    return lower, upper


def certify_crossing(original, proposed, delta_p, invoice):
    original_p, t, _ = original
    proposed_p, _, _ = proposed
    old_bill = signed_bins(original_p, t)
    new_bill = signed_bins(proposed_p, t)
    with localcontext() as ctx:
        ctx.prec = 56
        logs = {rank: log_interval(rank) for rank in old_bill.keys() | new_bill.keys() | delta_p.keys()}
        claimed = Decimal(invoice["raw_crossing"])
        assert claimed == Decimal(invoice["no_E_credit_crossing"]) and invoice["empty_root_credits"] == 0
        radius = Decimal("1e-32")
        old_low, old_high = claimed - radius, claimed + radius
        new_low, new_high = old_high, old_high + Decimal("0.0001")

        def at(bill, kappa):
            return bill_interval(bill, kappa, kappa, logs)

        assert 0 < old_low < old_high < new_high
        assert at(old_bill, old_low)[1] < 0 < at(old_bill, old_high)[0], "supplied_crossing_not_bracketed"
        old_derivative = bill_interval(old_bill, Decimal(0), new_high, logs, derivative=True)
        new_derivative = bill_interval(new_bill, Decimal(0), new_high, logs, derivative=True)
        assert min(old_derivative[0], new_derivative[0]) > 0, "non_monotone_crossing_interval"
        delta_at_old = bill_interval(delta_p, old_low, old_high, logs)
        assert delta_at_old[1] < 0, "no_strict_price_improvement"
        assert at(new_bill, new_low)[1] < 0 < at(new_bill, new_high)[0], "candidate_crossing_not_bracketed"

        while new_high - new_low > Decimal("1e-24"):
            middle = (new_low + new_high) / 2
            lower, upper = at(new_bill, middle)
            if upper < 0:
                new_low = middle
            elif lower > 0:
                new_high = middle
            else:
                break
        assert old_high < new_low
        ctx.rounding = ROUND_FLOOR
        gain_lower = new_low - old_high
        ctx.rounding = ROUND_CEILING
        gain_upper = new_high - old_low
        return {
            "reference": "#7848",
            "price_function": "sum_r (P[r] - T[r]) * r**(1-kappa)",
            "direction": "strictly higher kappa",
            "empty_root_credits": 0,
            "original_crossing_interval": [str(old_low), str(old_high)],
            "candidate_crossing_interval": [str(new_low), str(new_high)],
            "delta_kappa_interval": [str(gain_lower), str(gain_upper)],
            "delta_price_at_original_crossing_interval": list(map(str, delta_at_old)),
            "derivative_lower_bounds": [str(old_derivative[0]), str(new_derivative[0])],
            "enclosure_precision_digits": ctx.prec,
        }


def action_mutation(word, base, candidate, bases, start, end_a, end_b, edits, entry, exit_state, price):
    middle_a, middle_b = base[start:end_a], candidate[start:end_b]
    _, changed = direct_edits(middle_a, middle_b, edits, word["public"])
    position = next(
        start + index
        for _, _, k, l in changed
        for index in range(k, l)
        if middle_b[index][0] == "ADD"
    )
    mutated = candidate.copy()
    op = mutated[position]
    mutated[position] = (*op[:3], str(-coefficient(op[3])), op[4])
    cuts, _, mutant_price, _, _ = scan(word, mutated, bases, {start, end_b})
    assert mutant_price == price and cuts[start] == entry and cuts[end_b] == exit_state
    try:
        prove_replacement(base, mutated, start, end_a, end_b, edits, entry, exit_state, word["public"])
    except AssertionError as error:
        reason = error.args[0]
        assert isinstance(reason, tuple) and reason[0] in ("boundary_rows", "exterior_read"), (
            "action_mutation_wrong_rejection", reason,
        )
        return {
            "index": position,
            "original_opcode": op,
            "mutated_opcode": mutated[position],
            "price_histogram_equal": True,
            "rejection": reason,
        }
    raise AssertionError("price_preserving_action_mutation_accepted")


def missing_debit_mutation(original, proposed, word_rank_delta, added):
    p, t, slack = proposed
    position, op, rank = next(move for move in added if word_rank_delta.get(move[2], 0) > 0)
    mutant_p = Counter(p)
    mutant_p[rank] -= 1
    assert mutant_p[rank] >= 0
    mutant = normalized_bins(mutant_p), t, slack + rank
    assert rank_mass(t) - rank_mass(mutant[0]) == mutant[2]
    try:
        reconcile(original, mutant, word_rank_delta)
    except AssertionError as error:
        reason = error.args[0]
        assert isinstance(reason, tuple) and reason[0] == "signed_price_delta", (
            "missing_debit_wrong_rejection", reason,
        )
        return {
            "omitted_candidate_opcode_index": position,
            "omitted_opcode": op,
            "rank": rank,
            "candidate_action_unchanged": True,
            "mutant_rank_mass_still_balances": True,
            "rejection": reason,
        }
    raise AssertionError("missing_debit_mutation_accepted")


FROZEN_SHA256 = {
    "base": "96e394fedf730f79098ab9cd083bdbe7ac773797adc32dd2032bf7c8d2a8cafd",
    "candidate": "c3e3f5b7731e32970517065d335fb5060f49491d179c2f2de0d843c17b1bf383",
    "caller": "255d89f38cd45e38e5770f559bc43dc217e989032359768cdc7e8cdfd64b47bc",
    "invoice": "3fc5b527e90852925d61439b3db8f5f05807c35b95ebf09a995adff6a4bb6766",
}
OUTSTANDING = [
    "Absolute signed caller accounting and any registered application multiplicities",
    "Physical forward and adjoint columns including phase",
    "Precision certification",
    "Fixed tape",
    "Compiler",
]


def verify(args, receipt):
    receipt["stage"] = "frozen_inputs"
    supplied, hashes = {}, {}
    for key in FROZEN_SHA256:
        supplied[key], hashes[key] = load(getattr(args, key))
    assert hashes == FROZEN_SHA256, ("frozen_input_hash", hashes)
    receipt["input_sha256"] = hashes
    word_a, word_b, caller, invoice = (supplied[key] for key in FROZEN_SHA256)
    receipt["stage"] = "normalized_word_proof"
    bases = word_metadata(word_a)
    metadata = {key: value for key, value in word_a.items() if key != "program"}
    assert metadata == {key: value for key, value in word_b.items() if key != "program"}, "changed_word_metadata"
    targets = target_contract(word_a, caller, bases)
    public = word_a["public"]
    base = list(map(tuple, word_a["program"]))
    candidate = list(map(tuple, word_b["program"]))
    start, end_a, end_b, edits = align(base, candidate)
    cuts_a, private_a, price_a, ranks_a, private_ranks_a = scan(word_a, base, bases, {start, end_a})
    cuts_b, private_b, price_b, ranks_b, private_ranks_b = scan(word_b, candidate, bases, {start, end_b})
    assert cuts_a[start] == cuts_b[start], "entry_chart_or_owner"
    assert cuts_a[end_a] == cuts_b[end_b], "exit_chart_or_owner"
    assert private_a == private_b and private_ranks_a == private_ranks_b, "private_chart_or_owner_trace"
    proof = prove_replacement(
        base, candidate, start, end_a, end_b, edits, cuts_a[start], cuts_a[end_a], public,
    )

    _, changed = direct_edits(base[start:end_a], candidate[start:end_b], edits, public)
    removed = moves_in_edits(base, ranks_a, start, [(i, j) for i, j, _, _ in changed])
    added = moves_in_edits(candidate, ranks_b, start, [(k, l) for _, _, k, l in changed])
    delta_p = word_delta(price_a, price_b, removed, added)
    receipt.update({
        "model": "Exact rational chart-normalized coefficient maps and GF(2) quotient ranks",
        "assumptions": [
            "A normalized MOVE transports the coefficient row unchanged between nested charts",
            "Each edited public MOVE contributes one debit at its quotient rank",
            "Candidate invoice substitutes the single frozen word once, holding residual charges and targets fixed",
        ],
        "charts": {
            "ambient_dimension": 9,
            "frame_count": len(bases),
            "rank_counts": normalized_bins(Counter(map(len, bases))),
            "all_opcode_chart_constraints_checked": [len(base), len(candidate)],
        },
        "targets": targets,
        "replacement": {
            "common_prefix_length": start,
            "common_suffix_length": len(base) - end_a,
            "base_interval": [start, end_a],
            "candidate_interval": [start, end_b],
            "proof": proof,
        },
        "private_and_copy": {
            "observations_by_opcode": dict(Counter(entry[0][0] for entry in private_a)),
            "ownership_and_opcode_trace_sha256": digest(private_a),
            "prefix_observation_count": sum(touches_owned(op, public) for op in base[:start]),
            "suffix_observation_count": sum(touches_owned(op, public) for op in base[end_a:]),
            "private_move_quotient_ranks": normalized_bins(private_ranks_a),
            "owned_fields": word_a["owned_fields"],
            "all_ownership_generations_closed": True,
            "shared_prefix_values_equal_by_identical_map": True,
            "shared_suffix_values_equal_from_proved_exit_rows": True,
            "clear_compares_erased_value": True,
        },
        "rank_accounting": {
            "removed_moves": removed,
            "added_moves": added,
            "base_word_public_move_bins": normalized_bins(price_a),
            "candidate_word_public_move_bins": normalized_bins(price_b),
            "independent_one_word_delta": {"P": delta_p, "T": {}, "S": -rank_mass(delta_p)},
        },
    })

    receipt["stage"] = "price_preserving_action_mutation"
    receipt["negative_mutations"] = {
        "price_preserving_action": action_mutation(
            word_b, base, candidate, bases, start, end_a, end_b, edits, cuts_a[start], cuts_a[end_a], price_b,
        )
    }

    receipt["stage"] = "original_invoice_reconciliation"
    original_p, original_t = (invoice_bins(invoice, key) for key in ("P", "T"))
    original_s = invoice["S"]
    assert type(original_s) is int and rank_mass(original_t) - rank_mass(original_p) == original_s
    original = original_p, original_t, original_s
    proposed = candidate_invoice(*original, delta_p)
    reconcile(original, proposed, signed_bins(price_b, price_a))
    residual = signed_bins(original_p, price_a)
    assert all(count > 0 for count in residual.values()), "negative_residual_caller_charge"
    assert signed_bins(proposed[0], price_b) == residual, "changed_residual_caller_charge"
    receipt["rank_accounting"].update(
        invoice_derived_residual_P=residual,
        invoice_derived_unchanged_T=original_t,
        invoice_derived_original_S=original_s,
    )
    receipt["negative_mutations"]["missing_debit"] = missing_debit_mutation(original, proposed, delta_p, added)

    receipt["stage"] = "conditional_crossing"
    receipt["crossing_conditional_on_invoice"] = certify_crossing(original, proposed, delta_p, invoice)
    del receipt["stage"]
    receipt["result"] = "PASS"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in FROZEN_SHA256:
        parser.add_argument("--" + key, required=True)
    args = parser.parse_args()
    receipt = {
        "schema": "crocswap-frozen-word-independent/1",
        "outstanding_registered_application_checks": OUTSTANDING,
    }
    try:
        if sys.implementation.name != "cpython" or sys.version_info[:2] != (3, 12) or not __debug__:
            raise RuntimeError("requires CPython 3.12 with assertions enabled")
        verify(args, receipt)
    except (AssertionError, ArithmeticError, KeyError, StopIteration, TypeError, ValueError, OSError, RuntimeError) as error:
        receipt.update(
            result="FAIL",
            error_type=type(error).__name__,
            error=str(error),
        )
    print(json.dumps(receipt, sort_keys=True, separators=(",", ":")))
    return 0 if receipt["result"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
