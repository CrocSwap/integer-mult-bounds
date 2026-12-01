# One check arm for rational Walsh repair

This scoped construction replaces the paired check rows in Jerry Chen's
adaptive Walsh node with one check arm in each direction. A falling factorial
vanishes on the Newton predictor's agreement window. Applying it before the
check projection and after the lift makes the smaller repair exact on
arbitrary independent rows.

- With the same leading batch divisor and direct leaves, the new pencil
  count replaces \(2\lceil2\sqrt m\rceil+1\) by
  \(2\lceil\sqrt{2m}\rceil\) per ordinary ladder. The predictor contribution
  to the child-volume bound falls by a factor tending to \(1/\sqrt2\).
- With the original check width, each conversion uses \(1/16\) of the
  parent volume instead of \(1/8\). The shorter finite tree brings the
  predictor contribution down by a factor tending to \(6/7\) and keeps
  the direct-leaf bound at most as large.
- Every repair table denominator divides \((m!)^4\). Table construction
  uses \(O(m\log m)\)-bit scalar coefficients and avoids taking inverses
  of the Newton gaps.

[Proof and full child-volume formula](PROOF.md) · [Source pins](SOURCES.json)

The comparisons use the same source count pencil and direct leaf.
They include every finite spatial child. A newly lowered local tape
controller, numerical transition constants and the multiplication endpoint
remain open.

## Reproduction

Use CPython 3.12 with the standard library. Run the commands from the
repository root.

~~~sh
python3.12 -B scripts/research_package.py --package research/one-arm-walsh-repair
python3.12 -B scripts/check_research_commit.py --package research/one-arm-walsh-repair --check-source-history
python3.12 -W error -I -B research/one-arm-walsh-repair/verify.py
python3.12 -W error -I -B -O research/one-arm-walsh-repair/verify.py
~~~

The finite replay checks 3,072 ordinary records, 327,680 matrix entries
on independent basis vectors in each of the rational and composite-modulus
rings, and 6,912 packed row positions. Skipping repair or its output guard
changes the output. The written proof gives the all-size claim.

## Open next questions

- Lower the \(W/8\) one-arm buffer into the numerical controller and
  meter one gather, repair and return at occupied addresses. Count the
  retained Newton accumulator, compiler scans and precise scalar work.
- Use the new node divisor across an actual width chain and reprice the
  local clock with the same external record width. The address pencil's
  routing factor still requires a separate improvement for the endpoint.

## Credit

This package was produced by Nick Petalas. Jerry Chen's
[#8103](https://github.com/CrocSwap/integer-mult-bounds/pull/8103) supplies
the numbered shifts, rational count predictor and predecessor tape schedule.
The upstream November 24 Fourier manuscript supplies the spectral repair
and binary Walsh kernel. [Source publication](https://github.com/openai/math/pull/6)

Apache-2.0. Independent human and formal proof-kernel review are unclaimed.
