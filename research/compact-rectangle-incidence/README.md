# Incidence floor for compact interchange rectangles

**Scoped obstruction and cover construction.** The nonconstant delivery
factor in Jerry Chen's adaptive interchanger cannot be removed by choosing
a different rectangle partition of its two-level Hamming labels. For $m$
queries, its base-two logarithm is $\Omega((\log m)^{2/3})$ even when the
rectangles need not be products and the two label distances vary independently.
The proof bounds the number of true neighbors that any one same-side Gram
class can cover. It then uses a compression of the binary rank correction
and a lower bound on rational address dimension. [Proof](PROOF.md)

Crossed anchors save a factor $t^b$ in the incidence count, where $q=2^t$
is the letter alphabet size and $b$ is the outer distance. The new partition
keeps the product structure needed for reserve-only preparation. The lower
bound concerns the factor in the published child-volume formula. It does not
price an alternative physical preparation or settle the square-root endpoint
for integer multiplication.

## Reproduce

Run from the repository root with Python 3.12 and its standard library.

```sh
python3.12 -B scripts/research_package.py --package research/compact-rectangle-incidence
python3.12 -B scripts/check_research_commit.py --package research/compact-rectangle-incidence --check-source-history
```

The registered normal and optimized commands check 1,728 directed inner edges
and 192 crossed-anchor rectangles, including nine incidences per label on each
side. The common-anchor count for the same fixture is eighteen. The finite
checks also cover three exact sphere independence numbers, the 512-label
outer matrix and its rank 64, and a rational distance eigenvector. Dropping
the same-side condition admits a nonsingleton rectangle in the binary outer
fixture, where the condition forces 27 singleton incidences per label.
Omitting one monomial changes the scalar transfer. The written proof supplies
the all-size bounds.

The replay uses immutable synthetic fixtures. Its largest matrix has 512
bit-packed rows. The iterative independence search has at most 35 vertices,
a stack of at most 36 states, and a node bound enforced in the code. Python
allocates the bounded containers at runtime.

## Open next questions

- Can a cover reach the $2^{O((\log m)^{2/3})}$ scale within this geometry?
  The crossed-anchor partition still spends a $\log t$ factor per unanchored
  coordinate in the logarithm of its incidence bound. Start with two or three
  unanchored positions and compare their joint distinctness covers with the
  product of one-letter partitions. Preserve the same-side Gram premise and
  check reserve-only realizability before pricing a new recursion.
- Can a shared layout prepare several incidences of a label in one charged
  operation? Search for a common reserve basis for two crossed-anchor
  rectangles at $(a,b,q)=(2,2,4)$ and count the remaining upper-target
  shears. The incidence bound alone does not determine the price of such a
  joint preparation.

## Sources and credit

This package was produced by Nick Petalas. Jerry Chen's [#8103](https://github.com/CrocSwap/integer-mult-bounds/pull/8103)
at `fcbfcb217386bacf6831845a8d9d13b534050528` supplies the compact
characteristic-two labels, the reserve-only layout and the adaptive charge.
The four cited foundation notes match the archived blobs at the package base.
[SOURCES.json](SOURCES.json) records the pins. The [November 24 tape
manuscript](https://github.com/openai/math/blob/92b516ef8e2abf66c3db7aa31438d3010bc7956f/preprints/The-logarithmic-exponent-of-integer-multiplication-on-tapes-November-24-2026/build/interchange.tex)
supplies the shared pencil and two-level arrangement. [#8114](https://github.com/CrocSwap/integer-mult-bounds/pull/8114)
bounds the specific common-anchor partition with unequal label distances.
The obstruction here permits every same-side Gram class.

Apache-2.0.
