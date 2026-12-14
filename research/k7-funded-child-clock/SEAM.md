# Exact compressed dispatch checks for K7

The predecessor's `check_stage_seam.py` supplies two scanned widths per
stage from 2 through 6. It runs the ordinary carrier with test doubles for
the exact dyadic root, receiver constructor and root operation. Its
checks cover the selected stage, rank, complete layout, predecessor
function and keywords, direct flag, scanned width, prefix, gap, suffix
and body invocation. The separate signed tape tests remain in place.
Literal materialization of every scanned width requires more memory than
the available host.

[The adapter](sparse_seam.py) uses the installed
`ordinary_carrier.py` (SHA-256
`aa1a64d48daf22f3918922481899a460dfe8e70268388e41f133279bc78f141d`).
It retains `ternary`, `stage_for_width_log`, the entire test driver and
all assertions. For the seven expressions `1 << e` in `verify_stage` and
the two in `stage_body`, use the same shift with a sparse integer one.
The `DyadicWidth` constructor is redundant in that representation. Its
dyadic exponentiation rule is built in. The transformation compiles
those two functions in memory with their original globals. The carrier
body is restored after each call. The installed sources on disk stay
unchanged.

## Why arithmetic agrees

Represent an integer by finitely many pairs `(e, c)` for the sum of
`c · 2^e`, with nonnegative exponents and signed integer coefficients.
Addition combines terms. Multiplication convolves them. All requests for
bit counts, bit lengths or powers require a single positive unit
coefficient at an exponent `e`. The results are then 1, `e + 1` and the
power of two with the multiplied exponent.

For comparisons, process the difference in increasing exponent order.
At position `e`, the processed sum is `C · 2^e + R` with
`0 ≤ R < 2^e`. Record `C` and whether `R` is nonzero. A gap of `g`
replaces `C` by its arithmetic right shift, then adds the new
coefficient. The discarded nonnegative remainder is nonzero exactly
when `C ≠ 0` and `v₂(C) < g`. This is also true for negative `C`,
since a right shift rounds toward minus infinity. Earlier discarded
bits occupy disjoint positions. Their nonzero flag can therefore be
combined by OR. At the last exponent the sign is the sign of the carry
if nonzero, otherwise the flag distinguishes positive from zero.

For a dyadic divisor the proposed quotient shifts terms at or above the
divisor exponent. For the remaining layout division the dividend and
positive divisor have forms `2^p + 1` and `2^b + 1`, with `p ≥ b > 0`.
Use the finite alternating sum of `(-1)^(j-1) · 2^(p-jb)` for
`1 ≤ j ≤ floor(p/b)`. Multiplication by the divisor telescopes, leaving
remainder `1 + (-1)^floor(p/b) · 2^(p mod b)`. If a proposed remainder
is negative, reduce the quotient by one and add the divisor. **Every
materialized quotient and remainder must reconstruct its dividend and
satisfy `0 ≤ remainder < divisor`.** These conditions uniquely determine
both values, regardless of the proposal rule.

For the large nondyadic direct-branch division, the only consumers are
comparisons. For integer `k` and positive `d`, the exact predicates
`floor(n/d) ≤ k` and `-floor(n/d) ≤ k` are respectively `n < d(k+1)`
and `n ≥ -dk`. Thus neither the quotient nor the scanned width needs a
dense binary expansion. No rounding approximation is used.

## Controls and scope

The adapter checks both divisor shapes for every `1 ≤ b < p ≤ 32`
(992 cases) with native integers. It checks both sides of the direct
threshold, both formulas for count and an intentionally invalid
quotient. It also calls the unmodified literal pair for every tested
scan with `log_width ≤ 5,000,000` and compares returned records. At the
31-bit profile this covers stage 2 in both modes and stage 3 direct.

This establishes equivalence of the bounded dispatch arithmetic. The
large cases use compressed exact integers. The receiver and root
operation retain the predecessor's test-double scope. All-column
admission and asymptotic tape hypotheses remain separate obligations.
