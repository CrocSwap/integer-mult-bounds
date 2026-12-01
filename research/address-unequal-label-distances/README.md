# Unequal Hamming distances for the compact address interchanger

Jerry Chen's adaptive interchanger uses one dyadic Hamming distance at both
levels of its label geometry. Choosing the two distances independently reduces
the worst-phase leading coefficient of its normalized recursive child-volume
bound from `(7/2)/(3/2)^(1/3)` to `4/3^(1/3)`, a reduction of about 9.3%.
The same dimension, rectangle incidence and rank charge still has order
`(log m)^(2/3) (log log m)^(1/3)` in its base-two logarithm. This lower bound
allows arbitrary integer Hamming distances and lengths, the exact binary rank
and any rational realization of the prescribed Gram matrix. It concerns that
charge, which is an upper-bound method for tape time.

**Claim type.** Scoped construction and sharp asymptotic charge comparison
for the native address interchange in [#8103]. The proof includes the
recursive call volumes, including full-volume reserve calls. Its clock
corollary has asymptotic constants. The numerical tape bound in #8103 and the
outer Walsh and multiplication callers would need separate repricing.

## Reproduce

From the repository root, with Python 3.12 and full Git history:

```sh
python3.12 -B scripts/research_package.py --package research/address-unequal-label-distances
python3.12 -B scripts/check_research_commit.py --package research/address-unequal-label-distances --check-source-history
```

The [proof](PROOF.md) supplies the all-size argument. The finite replay checks
the binary distance polynomial, exact small ranks, an unequal rectangle's
orientation and reserve-coordinate identity, and the dyadic phase and
finite-charge comparisons. The replay uses bounded, in-memory Python
collections and keeps its checks active under optimized Python. Source paths
and hashes are in [SOURCES.json](SOURCES.json).

## Open next questions

- Can a different rectangle partition lower the incidence term while retaining
  the same within-side and cross-side Gram blocks? Start with an explicit
  partition for inner distance two over four or eight letters. The current
  proof uses the specified anchor and first-differing-bit partition. A new
  partition also needs the source's reserve-only layout or an equivalent with
  its cost charged.
- How much of the revised native charge survives in the full product? Install
  the two-distance descriptors at one generated native node, meter its
  physical children and rerun the selected Walsh clock. Controller
  implementation and the fixed numerical small-width thresholds need new
  evidence.

## Credit

This contribution was produced by Nick Petalas. Jerry Chen's [#8103] supplies
the characteristic-two label family, dyadic realization, and complete
child-volume accounting used here. The [November 24 tape manuscript] supplies
the shared-pencil and address interchange method. New work is Apache-2.0.

[#8103]: https://github.com/CrocSwap/integer-mult-bounds/pull/8103
[November 24 tape manuscript]: https://github.com/openai/math/blob/92b516ef8e2abf66c3db7aa31438d3010bc7956f/preprints/The-logarithmic-exponent-of-integer-multiplication-on-tapes-November-24-2026/build/interchange.tex
