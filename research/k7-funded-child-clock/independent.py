"""Independent frozen-input numeric audit. No production modules are executed."""

import ast
from collections import Counter
from fractions import Fraction as Q
from functools import cache
import gzip
from hashlib import sha256
from io import BytesIO
import json
from math import ceil, isqrt
from pathlib import Path
import sys
import tarfile

HERE = Path(__file__).resolve().parent
C_B = Q(4391986206293, 2**50)
C_G = Q(17166573920, 2**42)
GAUSSIAN_DEBIT = Q(32401, 2**18)
GAP = Q(1, 10**18)
TICK = Q(1, 10**15)
L = 1156
AMBIENT = 134
CELL_GRID = 1 << 112
GRID = 1 << 160
EPS = Q(1, 2**128)


def digest(data):
    return sha256(data).hexdigest()


def read_bound(path, expected):
    data = path.read_bytes()
    assert digest(data) == expected, path
    return data


def inputs(original, candidate):
    frozen = json.loads(read_bound(
        HERE / "CANDIDATE.json",
        "7684fe50033d930c95ebe7119734782cbc7820c5ff6cb4006164debce89520b2",
    ))
    read_bound(HERE / "sparse_seam.py", frozen["seam_sha256"])
    old = read_bound(original / "installations.py", frozen["before_image"])
    new = read_bound(candidate / "installations.py", frozen["after_image"])
    before = ast.parse(old)
    after = ast.parse(new)
    previous = next(
        node for node in before.body if isinstance(node, ast.Assign)
        and isinstance(node.targets[0], ast.Name) and node.targets[0].id == "TERMINAL"
    )
    proposed = next(node for node in after.body
                    if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name)
                    and node.targets[0].id == "TERMINAL")
    index = after.body.index(proposed)
    after.body[index] = previous
    assert ast.dump(before) == ast.dump(after)

    old_files = {path.relative_to(original) for path in original.rglob("*") if path.is_file()}
    new_files = {path.relative_to(candidate) for path in candidate.rglob("*") if path.is_file()}
    assert old_files == new_files, (old_files - new_files, new_files - old_files)
    for relative in sorted(old_files - {Path("installations.py")}):
        assert digest((original / relative).read_bytes()) == digest((candidate / relative).read_bytes()), relative

    def profile(node):
        heights, gaussian, rate, eta = node.value.args
        return ast.literal_eval(heights), ast.literal_eval(gaussian), Q(*map(ast.literal_eval, rate.args)), Q(*map(ast.literal_eval, eta.args))

    baseline_profile, candidate_profile = profile(previous), profile(proposed)
    assert baseline_profile[1:] == (52367, Q("0.003900866740647"), Q(1, 256))
    assert candidate_profile[1:] == (52367, Q(frozen["rate"]), Q(1, 256))
    old_heights, new_heights = baseline_profile[0], candidate_profile[0]
    assert new_heights == (*old_heights[:4], old_heights[4] - 1, old_heights[5])
    prior = HERE.parent / "p104-k7-31bit-wide-datum/RESULT.json"
    prior = json.loads(read_bound(prior, frozen["predecessor_receipt"]))
    return frozen, prior, baseline_profile, candidate_profile, len(old_files) - 1


def member(archive, expected_archive, name, expected_member=None):
    assert digest(archive) == expected_archive
    with tarfile.open(fileobj=BytesIO(archive), mode="r:gz") as packet:
        found = packet.getmember(name)
        assert found.isfile()
        data = packet.extractfile(found).read()
    assert digest(data) == (expected_member or name)
    return data


def census(runtime):
    graph = json.loads(gzip.decompress(read_bound(
        runtime / "strong-bit.json.gz",
        "9e7392c52bcf29c0cc58c54c619f95c28f476394c33e8e0a5aa30c9557d31362",
    )))
    path = runtime / "inputs/triangular/inputs"
    pins = json.loads((path / "retained.json").read_bytes())
    outer_archive = (path / "retained.tar.gz").read_bytes()
    outer_pin = "77742c09b088f27e8742c3fad7b7148d3397e4d51b95312106f39a8970165903"
    inner_archive = member(outer_archive, outer_pin, pins["members"]["inputs/runtime.tar.gz"]["sha256"])
    inner_pin = "305d410c1868be970d30cf0700e5e036001bf60fa8ba59510ef763ff957dd983"
    caller_pin = "757b3523798f840bdb02028b23708c3416627a99ea09e7a3c4bcdc5cd0c7ce4b"
    caller = json.loads(gzip.decompress(member(inner_archive, inner_pin, caller_pin)))
    ports, rank = caller["ports"], caller["body_rank"]
    assert (ports, rank, 1 + rank * (1 + caller["stages"])) == (111, 7, AMBIENT)

    def grade_change(first, last):
        return abs(graph["frames"][str(first)]["dim"] - graph["frames"][str(last)]["dim"])

    productive = Counter()
    paid = Counter()
    local_uses = 0
    for event in caller["events"]:
        if event[0] == "LOCAL":
            local_uses += 1
        elif event[0] == "IDLE_ONE":
            paid[rank * len(event[2])] += ports
        elif event[0] == "QUERY":
            paid[1] += ports
        elif event[0] not in ("ADD", "SWAP"):
            raise ValueError(event[0])
    for root in caller["diagonal"]:
        productive[1 + rank * len(root["stages"])] += ports
    for first, last in zip(graph["start"][2 * ports:], graph["final"][2 * ports:], strict=True):
        productive[grade_change(first, last)] += local_uses
    for operation in graph["program"]:
        if operation[0] == "MOVE":
            paid[grade_change(operation[2], operation[3])] += local_uses
    assert (local_uses, productive.total(), paid.total()) == (36, 18906, 104652)
    assert (sum(k*n for k, n in productive.items()), sum(r*n for r, n in paid.items())) == (286098, 284592)
    return productive, paid


def dyadic_format(rank, exponent):
    """Reconstruct the installed 112-bit mass encoding used to allocate cells."""
    assert 0 < exponent < 1 and exponent.denominator.bit_count() == 1
    lower = upper = rank * CELL_GRID
    left = right = CELL_GRID
    bits = f"{exponent.numerator:0{exponent.denominator.bit_length()-1}b}"
    for bit in bits:
        lower, upper = isqrt(lower * CELL_GRID), ceil_sqrt(upper * CELL_GRID)
        if bit == "1":
            left = (left * lower) // CELL_GRID
            right = -(-(right * upper) // CELL_GRID)
    return Q(left, CELL_GRID), Q(right, CELL_GRID)


def ceil_sqrt(number):
    root = isqrt(number)
    return root + (root * root != number)


def couple(productive, paid):
    t = 1 - C_B
    requested = {r: n * dyadic_format(r, t)[1] for r, n in paid.items()}
    capacity = {k: n * dyadic_format(k, t)[0] for k, n in productive.items()}
    request = sum(requested.values())
    supply = sum(capacity.values())
    assert Q(99, 100) < request / supply < 1
    scaled = {k: mass * request / supply for k, mass in capacity.items()}
    remaining = scaled.copy()
    cells = {}
    ranks = sorted(remaining, reverse=True)
    for r in sorted(requested, reverse=True):
        balance = requested[r]
        for k in ranks:
            if 4*k < 5*r or balance == 0:
                break
            volume = min(balance, remaining[k])
            if volume:
                cells[r, k] = volume / requested[r]
                remaining[k] -= volume
                balance -= volume
        assert balance == 0
    assert len(cells) == 24 and not any(remaining.values())
    for r in paid:
        assert sum(share for (loan, _), share in cells.items() if loan == r) == 1
    for k in productive:
        volume = sum(requested[r] * share for (r, target), share in cells.items() if target == k)
        assert volume == scaled[k] < capacity[k]
    return cells


def grid(lower, upper):
    return Q(lower * GRID // 1, GRID), Q(ceil(upper * GRID), GRID)


@cache
def logarithm(x):
    """Positive atanh series with rigorous geometric tail."""
    x = Q(x)
    if x < 1:
        lo, hi = logarithm(1 / x)
        return -hi, -lo
    shift = x.numerator.bit_length() - x.denominator.bit_length()
    if 2**shift > x:
        shift -= 1
    reduced = x / 2**shift
    assert 1 <= reduced < 2
    lo, hi = log_1_to_2(reduced)
    log2_lo, log2_hi = log_1_to_2(Q(2))
    return grid(lo + shift * log2_lo, hi + shift * log2_hi)


@cache
def log_1_to_2(x):
    z = (x - 1) / (x + 1)
    current = z
    partial = Q(0)
    for order in range(1, 112, 2):
        partial += current / order
        current *= z*z
    tail = current / (113 * (1 - z*z))
    return grid(2 * partial, 2 * (partial + tail))


def exp_small(x):
    assert 0 <= x <= 1
    term = partial = Q(1)
    for order in range(1, 33):
        term = term * x / order
        partial += term
    first_omitted = term * x / 33
    return grid(partial, partial + first_omitted / (1 - x / 34))


@cache
def power(base, exponent):
    """Enclose using log and exp series, independent of dyadic square-root pricing."""
    assert base > 0 and exponent >= 0
    if base < 1:
        low, high = power(1 / base, exponent)
        return 1 / high, 1 / low
    lo, hi = logarithm(base)
    divisor = 1
    while hi * exponent > divisor:
        divisor *= 2
    low = exp_small(lo * exponent / divisor)[0]
    high = exp_small(hi * exponent / divisor)[1]
    while divisor > 1:
        low, high = grid(low * low, high * high)
        divisor //= 2
    return low, high


def periodic_factor(productive, paid, cells):
    t = 1 - C_B
    productive_lower = sum(n * power(k, t)[0] for k, n in productive.items())
    productive_upper = sum(n * power(k, t)[1] for k, n in productive.items())
    paid_lower = sum(n * power(r, t)[0] for r, n in paid.items())
    paid_upper = sum(n * power(r, t)[1] for r, n in paid.items())
    assert Q(99, 100) * productive_upper < paid_lower < paid_upper < productive_lower
    numerator_lo = numerator_hi = psi_lo = psi_hi = Q(0)
    for (r, k), share in cells.items():
        assert 0 < share <= 1 and 5*r <= 4*k
        weight = paid[r] * share
        ratio_lo, ratio_hi = power(Q(k, r), C_B)
        psi_lo += weight * r * (ratio_lo - 1) / C_B
        psi_hi += weight * r * (ratio_hi - 1) / C_B
        head_lo, head_hi = power(Q(r, k), t)
        suffix_lo, suffix_hi = power(Q(L*r, L*k + 4*r), t)
        numerator_lo += weight * ((9*k - 8*r)*head_lo - r*suffix_hi + r*EPS)
        numerator_hi += weight * ((9*k - 8*r)*head_hi - r*suffix_lo + r*EPS)
    assert 0 < numerator_lo < numerator_hi and 1 < psi_lo < psi_hi
    other = Q(256, 255) * Q(4097, 4096) * Q(1028, 1024) / (1 - EPS)**4
    base_lo, base_hi = power(1024 * AMBIENT * L, C_B)
    fringe_lo, fringe_hi = numerator_lo / (t * psi_hi), numerator_hi / (t * psi_lo)
    assert 0 < fringe_lo < fringe_hi < Q("4.53")
    N = 1 << 1024
    U = 2 * (N // (2048 * AMBIENT))
    assert 1270 < EPS * U and U * (1024 * AMBIENT) > (1 - EPS) * N
    assert max(Q(k, r) for r, k in cells) * (U + 2) < N
    assert max(Q(k, r) for r, k in cells) * L < U
    # Avoid computing a giant rational logarithm for this distant endpoint.
    # t > 1/2 and L/U < EPS² imply (L/U)^t < EPS.
    assert t > Q(1, 2) and Q(L, U) < EPS**2
    return (other * base_lo * (1 + fringe_lo / L + EPS),
            other * base_hi * (1 + fringe_hi / L + EPS))


def cuts_at(heights):
    cuts = []
    for height in heights:
        if cuts:
            assert height > cuts[-1] + 2
        opening = ceil(Q(250 * (height + 64), 249))
        cuts.append(max(opening, height + 64 + cuts[-1]) if cuts else opening)
    return cuts


def activation(cut, gauss):
    target = cut + gauss + 102
    # Within a fixed ceil(log2 s) window, the test increases by one per s.
    # Require it again immediately after the right endpoint; later jump minima
    # increase by 2**j - 7.
    for j in range(9, (target + 1024).bit_length() + 2):
        s = max(512, 1 + (1 << (j-1)), target + 7*j)
        if s <= 1 << j and (1 << j) + 1 - 7*(j+1) >= target:
            assert j == (s-1).bit_length()
            assert s - 7*j >= target
            assert s - 1 - 7*(s-2).bit_length() < target
            A = s - 1
            return s, A, (-pow(2, A, 6)) % 6
    raise ArithmeticError("Missing connected activation")


def outer(rate, ordinary, positive):
    """Transcribe the inherited 54 strict and four functional inequalities."""
    g = GAP
    a, b, q = rate + 4*g, rate + 5*g, rate + 3*g
    e, beta = 1-g, 1-3*g
    r = g / 10
    sigma, tau = 1-b, 1-a
    internal = tau + (1-g)*max(sigma-tau, 0)
    leaf = sigma + g*(1-sigma)
    lam = 1 - (q+a)/2
    x = e*(1+q) - Q(3, 32) + g
    key = beta + 1 - e
    powers = (
        e*q, a, 1-e+q*beta, 1-e+a*beta, 1-e+beta, Q(3, 32)+x-e,
        x+Q(1, 2)-e, e, 79-e-beta,
    )
    strict = (
        ordinary-a, b-a, q, b-q, a-q, g, 1-g, (1-g)*b-a, 1-internal-q, 1-leaf-q,
        lam-tau, lam-sigma, lam-internal, 1-q-lam, 1-q-leaf, e, 1-e, x-Q(1, 2), e-x,
        beta, e-beta, 1-beta, 3-2*x-r-beta, 3-2*x-beta, 1-e-r, 1-e, r, 1-key,
        1-beta-2*(1-e), 80-beta, g, e-a, Q(1, 32)-b, 2**45-7**16, 2, 2-x,
        5, 1-beta, 1-beta, 1-e, powers[2]-powers[0], g, rate-Q(".001730970419199163702738"),
        1-e, Q(11, 2), *(term-rate for term in powers),
    )
    functional = (1-beta, beta*Q(997, 1000), 79-e-beta, beta*Q(249, 250))
    assert len(strict) == 54 and len(functional) == 4
    assert min(*strict, *functional, positive-b) > 0
    return min(*strict, *functional, positive-b)


def rate_ceiling(heights, eta, debit):
    lower = Q(0)
    for H in heights:
        ceiling = min(eta, (249 * (C_B - debit / H) + lower) / 250)
        lower = Q(ceiling * 10**21 // 1 - 1, 10**21)
    return ceiling - 5*GAP


def bank(heights, gaussian, rate, eta, debit, entry_bits, terminal_bits):
    cuts = cuts_at(heights)
    s, A, offset = activation(cuts[-1], gaussian)
    stock_width_log = 1024*max((*heights, gaussian)) + (len(heights)+1).bit_length()
    assert 6000 <= s and offset in (2, 4) and s - 100 - 7*(s-1).bit_length() >= gaussian+cuts[-1]+2
    assert all(1024 <= H and (872*(4*H+1)).bit_length() <= H for H in (*heights, gaussian))
    assert all(68+83*H < 92*H < 105*H and (700*H).bit_length() <= H for H in (*heights, gaussian))
    assert eta < Q(1, 250)
    assert (12000 * (34*s+9)).bit_length() <= s-2
    local = 25*32 + 32*32 + 4*(len(heights)+1) + 128
    assert 64*(local+1028) <= 31*s
    assert s//2-2-local-4*(s+128).bit_length() > 1024
    assert 31*s//64-3-local > 1024
    assert 64 + 8*(stock_width_log+1) + 64*s + 8*((1<<21)*(s+1)+1) < (s+1)**8
    assert (12*(128*(s+130)*(s+1)**8+64)).bit_length() <= s-2
    assert (1200*(64*(128*s*s+s)+2*s+128)).bit_length() <= s-2
    assert (2000*(34*s+108)).bit_length() <= s-2
    assert 33**9 < 2*32**9

    previous = Q(0)
    rates = []
    for i, height in enumerate(heights, start=1):
        stage_saving = C_B - debit / height
        assert 0 < stage_saving < 1
        upper = min(eta, (249*stage_saving + previous) / 250)
        current = rate + 5*GAP if i == len(heights) else Q(upper*10**21 // 1 - 1, 10**21)
        assert previous < current < upper
        rates.append(str(current))
        previous = current
    positive = C_G - GAUSSIAN_DEBIT / gaussian
    smallest_margin = outer(rate, previous, positive)

    surcharges = []
    if heights == (3000, 3080):
        degree = 20 * 253
        small, large = 2 * degree, 258 * degree
        exponents = (
            480 + 4*degree + 2 + small*(small-1).bit_length(),
            480 + 259*degree + 2 + large*(large-1).bit_length(),
        )
        surcharges = [max(0, extra-944*H) for extra, H in zip(exponents, heights, strict=True)]
        assert surcharges == [0, 25818582]
        log_B = 40 + entry_bits + 16384*sum(heights) + sum(surcharges)
    else:
        assert 1 <= len(heights) <= 7 and min(heights) >= 8192
        log_B = 128 + terminal_bits*len(heights) + 320*sum(heights)
    log_C = max(84_500_001, 1602 + 220*gaussian + log_B)
    return {
        "ordinary_H": list(heights), "numerical_H": gaussian, "ordinary_rates": rates,
        "gaussian_rate": str(positive), "kappa": str(rate), "A": A, "public_offset": offset,
        "cuts": cuts, "binary_surcharges": surcharges, "log2_B": log_B, "log2_C": log_C,
        "min_outer_margin": str(smallest_margin),
    }


def setup(heights, G):
    w = 2**41
    n = 2**68 + 2**40
    extent = 2*w + 2
    scalar = 2**16*((extent + 4)*(7*extent+9) + 8*(extent+4)**2)
    bound = (n+1) * (8*4*w*n*512*128 + scalar + 2**120) * 2**32
    assert scalar < 2**110 and 2**230 < bound < 2**231
    top = max(heights)
    assert top == 2**31-1 and G < 2**16
    assert 92*top + 1 < w and 1024*top+3 < w <= 1024*(top+1)+3
    assert 2*2048*(2**25+1) + 10*2**24 < 2**40
    return bound


def main(original, candidate, result=None):
    frozen, prior, old, new, retained_bytes = inputs(original, candidate)
    productive, paid = census(original)
    cells = couple(productive, paid)
    factor_lo, factor_hi = periodic_factor(productive, paid, cells)
    entry = (3000, 3080), 1024, Q("0.00345"), Q("0.0039")
    n_min = 16
    x = 3**(n_min-2)
    # Pr(one)=4x/D and Pr(five)<=(x+3)/D, including the two special flags.
    mean = 3 - 2*Q(4*x, 9*x-1) + 2*Q(x+3, 9*x-1)
    assert mean == Q(6277647, 2690420) and 1 < mean < 3
    assert Q(21*(x-1)+3, 9*(x-1)-1) > mean
    assert all(H >= 4 for H in (*entry[0], *old[0], *new[0]))
    limiting_tariff = Q(7, 3)
    limiting_debit = Q(1411296, 2**20)
    allowance_lo, allowance_hi = power(2, limiting_debit)
    limit_gap_lo = limiting_tariff * factor_lo - allowance_hi
    limit_gap_hi = limiting_tariff * factor_hi - allowance_lo
    assert limiting_tariff < mean and limit_gap_lo <= limit_gap_hi
    summary = {
        "limit_tariff": str(limiting_tariff),
        "limit_tariff_tested_debit": str(limiting_debit),
        "limit_tariff_gap_1e18_interval": [limit_gap_lo * 10**18 // 1, ceil(limit_gap_hi * 10**18)],
        "limit_tariff_funds_tested_debit": True if limit_gap_hi < 0 else False if limit_gap_lo > 0 else None,
        "fixed_domain_infimum_gap_1e18_interval": [
            (mean * factor_lo - allowance_hi) * 10**18 // 1,
            ceil((mean * factor_hi - allowance_lo) * 10**18),
        ],
    }
    for label, prof, S, entry_bits, terminal_bits, debit in (
        ("predecessor", old, 2925, 22, 3, Q(1411814, 2**20)),
        ("candidate", new, 1 << 24, 47, 16, Q(1411297, 2**20)),
    ):
        rho = Q(S-1, S)
        tariff = mean / rho
        assert mean / tariff == rho and 1 / (1-rho) == S
        assert (Q(7, 10)*S)**2 < 2**entry_bits
        assert S < 376 * 2**terminal_bits
        assert (Q(7, 10)*S)**2 >= 2**(entry_bits-1) and S >= 376*2**(terminal_bits-1)
        failed = power(2, debit - Q(1, 2**20))[1]
        funded = power(2, debit)[0]
        assert failed < tariff*factor_lo <= tariff*factor_hi < funded
        heights, G, rate, eta = prof
        lo_entry = bank(*entry, debit, entry_bits, terminal_bits)
        high = bank(*prof, debit, entry_bits, terminal_bits)
        ceiling = rate_ceiling(heights, eta, debit)
        gaussian_ceiling = C_G - GAUSSIAN_DEBIT / G - 5*GAP
        premium = ceil((rate - entry[2]) * high["A"])
        total = 1 + max(lo_entry["log2_C"] + premium, high["log2_C"])
        assert rate < ceiling < rate+TICK < gaussian_ceiling
        assert C_G - GAUSSIAN_DEBIT / (G - 1) - 5*GAP < rate
        # Minimality of the funded debit and the rate grid are separate
        # properties. Calculate this one-tick perturbation as a diagnostic.
        one_debit_more = rate_ceiling(heights, eta, debit + Q(1, 2**20))
        assert one_debit_more < ceiling
        floors = [ceil(debit/(C_B-rate-5*GAP)), ceil(GAUSSIAN_DEBIT/(C_G-rate-5*GAP))]
        summary[label] = {
            "entry": lo_entry, "terminal": high, "entry_price_surcharge": premium, "complete_log2_C": total,
            "ordinary_child_geometric_sum": S, "ordinary_child_contraction": str(rho),
            "ordinary_child_tariff": str(tariff), "ordinary_finite_debit": str(debit),
            "ordinary_ceiling": str(ceiling), "gaussian_ceiling": str(gaussian_ceiling),
            "one_debit_tick_higher_ceiling": str(one_debit_more),
            "fixed_funding_height_floors": floors, "native_setup_transition_upper": setup(heights, G),
            "price_fail_gap_1e18_floor": (tariff*factor_lo-failed)*10**18 // 1,
            "price_funded_gap_1e18_floor": (funded-tariff*factor_hi)*10**18 // 1,
        }

    old_status, new_status = summary["predecessor"], summary["candidate"]
    assert old_status["terminal"]["A"] == 4295020054
    assert new_status["terminal"]["A"] == old_status["terminal"]["A"] - 1
    assert old[2] < Q(old_status["ordinary_ceiling"]) < new[2]
    assert rate_ceiling(new[0], new[3], Q(old_status["ordinary_finite_debit"])) < new[2]
    assert new[2] - old[2] == Q(229, 10**15)
    assert summary["candidate"]["ordinary_child_tariff"] == frozen["tariff"]
    assert summary["candidate"]["complete_log2_C"] == frozen["total"]
    assert summary["candidate"]["complete_log2_C"] - old_status["complete_log2_C"] == -242
    assert summary["candidate"]["ordinary_child_geometric_sum"] == frozen["ordinary_S"]
    assert summary["candidate"]["ordinary_finite_debit"] == frozen["debit"]

    def compare(derived, recorded):
        for kind in ("entry", "terminal"):
            computed = derived[kind]
            for key in ("ordinary_H", "numerical_H", "ordinary_rates", "gaussian_rate",
                        "kappa", "binary_surcharges", "log2_B", "log2_C"):
                assert computed[key] == recorded[kind][key], (kind, key)
            assert computed["A"] == recorded[kind]["stock"]["public_exponent_A"]
            assert computed["cuts"] == recorded[kind]["stock"]["binary_cuts"]
            assert computed["public_offset"] == recorded[kind]["stock"]["first_public_offset"]
            assert computed["min_outer_margin"] == recorded[kind]["signed"]["smallest_margin"]
        for key in ("entry_price_surcharge", "complete_log2_C", "ordinary_child_geometric_sum",
                    "ordinary_child_contraction", "ordinary_child_tariff", "ordinary_finite_debit",
                    "fixed_funding_height_floors", "native_setup_transition_upper"):
            assert derived[key] == recorded[key], key

    compare(old_status, prior)
    if result is not None:
        compare(new_status, json.loads(result.read_bytes()))
    summary["raw_census"] = {"paid": paid.total(), "productive": productive.total(), "cells": len(cells)}
    summary["retained_runtime_files"] = retained_bytes
    summary["booked_gain"] = str(new[2] - old[2])
    summary["recurring_log2_C_change"] = -242
    summary["status"] = "PASS_INDEPENDENT_FROZEN_INVOICE"
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    arguments = [Path(name) for name in sys.argv[1:]]
    assert len(arguments) in (2, 3) and all(path.is_absolute() for path in arguments)
    main(*arguments)
