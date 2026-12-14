#!/usr/bin/env python3.12
import argparse
from collections import Counter
from pathlib import Path
import runpy
import gzip
import json


def load(path, opener=open):
    with opener(path, "rt", encoding="utf-8") as stream:
        return json.load(stream)


def rank(frame):
    pivots = {}
    for row in frame:
        while row:
            bit = row.bit_length()
            if bit not in pivots:
                pivots[bit] = row
                break
            row ^= pivots[bit]
    return len(pivots)


def bill(histogram, dimension, count=1):
    if dimension < 0:
        raise ValueError("negative tariff dimension")
    if dimension and count:
        histogram[dimension] += count


def native(word):
    if word["schema"] != "p104-accumulated-block-composition/2":
        raise ValueError("unexpected native word schema")
    ranks = [rank(frame) for frame in word["frames"]]
    paid, targets = Counter(), Counter()
    for op, *args in word["program"]:
        if op == "MOVE":
            _, source, destination, _ = args
            bill(paid, abs(ranks[destination] - ranks[source]))
        elif op not in {"ADD", "SCALE", "INIT", "CLEAR", "COPY"}:
            raise ValueError(f"unknown native operation {op!r}")

    hosted = word["hosted"]
    excluded = set(word["live"]) | {field + 112 for field in word["live"]}
    excluded.update(hosted["X2"], hosted["Y2"])
    for field in range(word["public"]):
        if field not in excluded:
            bill(targets, ranks[word["final"][field]] - ranks[word["initial"][field]])
    return paid, targets


def caller_tariffs(caller):
    if caller["schema"] != "mixed-root-caller/1":
        raise ValueError("unexpected caller schema")
    types = caller["types"]
    ports = {kind: len(spec["ports"]) for kind, spec in types.items()}
    paid, targets, invocations = Counter(), Counter(), Counter()
    for kind, spec in types.items():
        for row in spec["diagonal"]:
            bill(targets, 8 * sum(row[2:]) + row[0] % 2, ports[kind])

    for kind, op, *args in caller["events"]:
        if kind == "J":
            _host2, _host = args
            invocations[op] += 1
        elif op == "QUERY":
            bill(paid, 1, ports[kind])
        elif op in {"IDLE_ONE", "IDLE_ODD"}:
            bill(paid, 8 * len(args[1]) + (op == "IDLE_ODD"), ports[kind])
        elif kind not in types or op not in {"ADD", "SCALE", "SWAP", "LAMBDA"}:
            raise ValueError(f"unknown caller operation {(kind, op)!r}")

    expected = Counter(range(1, caller["stages"] + 1))
    if not expected or invocations != expected:
        raise ValueError("missing, repeated, or unexpected J invocation")
    return paid, targets, invocations.total()


def invoice(word, tariffs):
    native_paid, native_targets = native(word)
    caller_paid, caller_targets, copies = tariffs
    paid = caller_paid + Counter({r: n * copies for r, n in native_paid.items()})
    targets = caller_targets + Counter({r: n * copies for r, n in native_targets.items()})
    signed = sum(r * n for r, n in targets.items()) - sum(r * n for r, n in paid.items())
    return {
        "P": {str(r): n for r, n in paid.items()},
        "T": {str(r): n for r, n in targets.items()},
        "S": signed,
        "empty_root_credits": 0,
    }


def certify_crossings(before, after, reference):
    # Feed both independently reconstructed invoices to the directed evaluator
    # in the separate replacement checker. No application code or tariff deltas.
    checker = runpy.run_path(str(Path(__file__).with_name('independent.py')))

    def unpack(record):
        return checker['invoice_bins'](record, 'P'), checker['invoice_bins'](record, 'T'), record['S']

    old, new = unpack(before), unpack(after)
    delta = checker['signed_bins'](new[0], old[0])
    checker['reconcile'](old, new, delta)
    return checker['certify_crossing'](old, new, delta, reference)


def main():
    parser = argparse.ArgumentParser(description="Verify absolute signed invoices")
    for flag in ("--base", "--candidate", "--caller", "--invoice"):
        parser.add_argument(flag, required=True)
    args = parser.parse_args()

    reference = load(args.invoice)
    caller = load(args.caller)
    tariffs = caller_tariffs(caller)
    events = caller["events"].copy()
    index = next(i for i, event in enumerate(events) if event[0] == "J")
    skipped = events.pop(index)
    try:
        caller_tariffs(dict(caller, events=events))
    except ValueError as error:
        if str(error) != "missing, repeated, or unexpected J invocation":
            raise
    else:
        raise AssertionError("missing J invocation accepted")
    before = invoice(load(args.base, gzip.open), tariffs)
    after = invoice(load(args.candidate, gzip.open), tariffs)
    if before != {key: reference[key] for key in before}:
        raise ValueError("reconstructed original invoice differs from the reference")

    intervals = certify_crossings(before, after, reference)
    receipt = {
        "result": "PASS",
        "invocations": tariffs[2],
        "rejected_missing_stage": skipped[1],
        "before": before,
        "after": after,
        "crossing_intervals": intervals,
    }
    print(json.dumps(receipt, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
