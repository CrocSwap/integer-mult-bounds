"""Check both endpoints of the pruning cover. Apache-2.0."""

from collections import Counter
from fractions import Fraction
from functools import cache
from pathlib import Path
import csv
import gzip
import json
import sys

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "p104-monotone-frame-ceiling"
sys.path.insert(0, str(SOURCE))
from exact import UNIT, power

SCALE = 10**6


def require(test, label):
    if not test:
        raise ValueError(label)


def rank(frame):
    basis = {}
    for x in frame:
        while x:
            i = x.bit_length()
            if i not in basis:
                basis[i] = x
                break
            x ^= basis[i]
    return len(basis)


def propagate(w, backward):
    public = w["public"]
    rows = [{i: 1} if i < public else {} for i in range(public + w["owned_fields"])]
    events = list(enumerate(w["program"]))
    supports = {}
    for index, event in reversed(events) if backward else events:
        op, dest = event[:2]
        if op == "MOVE":
            supports[index] = set(rows[dest])
        elif op in ("INIT", "CLEAR"):
            rows[dest] = {}
        else:
            require(op in ("ADD", "SCALE"), "event")
            factor = Fraction(event[-2])
            if op == "SCALE":
                require(factor, "scale")
                rows[dest] = {i: v*factor for i, v in rows[dest].items()}
            else:
                src = event[2]
                if backward:
                    src, dest = dest, src
                require(src != dest, "ADD")
                row = rows[dest]
                for j, x in rows[src].items():
                    y = row.get(j, 0) + factor*x
                    if y:
                        row[j] = y
                    else:
                        row.pop(j, None)
    for i in range(public):
        expected = {i: 1}
        if backward and i in w["live"]:
            expected[i+112] = 1
        if not backward and i-112 in w["live"]:
            expected[i-112] = 1
        require(rows[i] == expected, "public scalar boundary")
    return supports


def instance():
    with gzip.open(SOURCE / "input" / "WORD.json.gz") as f:
        w = json.load(f)
    a, b = propagate(w, False), propagate(w, True)
    require(len(a) == 3458 and w["public"] == 770, "word")
    frames = w["frames"]
    require(all(rank(f) == len(f) <= 9 for f in frames), "frame dimension")

    def distance(i, j):
        x, y = frames[i], frames[j]
        require(rank(x+y) == max(len(x), len(y)), "nested")
        return abs(len(y)-len(x))

    first = set(w["live"])
    second = {j+112 for j in first}
    require(len(first | second) == 208, "ports")
    costs = [(8, 1) if i in first else (8,) if i in second else
             (distance(w["initial"][i], w["final"][i]),) for i in range(770)]
    owners = Counter(w["program"][j][1] for j in a)
    single = {i for i in range(770) if owners[i] == 1}
    require(len(single) == 41, "single moves")
    classes = Counter()
    mass = 0
    for j in a:
        _, d, start, end, _ = w["program"][j]
        r = distance(start, end)
        mass += r
        if d in single:
            require(costs[d] == (r,), "singleton tie")
            continue
        x = a[j] - single
        y = (b[j] | {i-112 for i in b[j] if i in second}) - single
        if x <= y or y <= x:
            x = y = x & y
        owner = {d} if d < 770 else set()
        classes[frozenset(x | owner), frozenset(y | owner), r] += 1
    require(mass == 5925 and len(classes) == 3230, "rank mass and classes")
    return classes, costs, single


@cache
def bounds(r, endpoint):
    lo, hi = power(r, Fraction(endpoint, 1000))
    return lo*SCALE//UNIT, -(-hi*SCALE//UNIT)


def verify(data, rows, col):
    classes, costs, single = data
    endpoint = col+1
    charges = [Counter() for _ in classes]
    used = Counter()
    for row in rows:
        j, i = row[:2]
        amount = row[col]
        require(0 <= i < 770 and i not in single and 0 <= j < len(classes)
                and amount >= 0, "allocation")
        charges[j][i] += amount
        used[i] += amount
    for j, ((x, y, r), count) in enumerate(classes.items()):
        required = count * bounds(r, endpoint)[1]
        for support in (x, y):
            require(sum(amount for i, amount in charges[j].items() if i in support)
                    >= required, "uncovered move class")
    slack = min(sum(bounds(r, endpoint)[0] for r in group) - used[i]
                for i, group in enumerate(costs) if i not in single)
    require(slack >= 29, "replacement capacity")
    print(endpoint, "per thousand: minimum spare millionths", slack)


if __name__ == "__main__":
    data = instance()
    with (HERE / "cover.tsv").open() as f:
        reader = csv.reader(f, delimiter="\t")
        require(next(reader) == ["class", "input", "at_003", "at_004"], "header")
        rows = [tuple(map(int, row)) for row in reader]
    for col in (2, 3):
        verify(data, rows, col)
    for mutation, reason in (([r for r in rows if r[0] != 0], "uncovered move class"),
                             (rows + [(0, rows[0][1], 20*SCALE, 0)], "replacement capacity")):
        try:
            verify(data, mutation, 2)
        except ValueError as e:
            require(str(e) == reason, "wrong rejection")
        else:
            raise ValueError("accepted damaged certificate")
    print("PASS_MIXED_PRUNING_COVER")
