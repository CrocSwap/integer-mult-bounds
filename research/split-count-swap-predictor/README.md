# Polynomial-width binary swap prediction

**Scoped construction and written proof.** The binary swap predictor of the November 24 construction can use $O(m^7D)$ independent rows on $m$ queries, with $D=O(\sqrt{m\log m})$. The complete repair template takes at most $4D$ pencil stages and one spectral table on a $1/m^3$ fraction of the batch. It uses an odd prime $p>D$ of order $D$. A deterministic compiler for this width takes single-exponential time. A second compiler has quasipolynomial time and width at the same depth and correction fraction. [Proof](PROOF.md)

Each irreducible of the central count polynomial gets its own row-block size. At the end of each factor the blocks have become scalar operators. The next factor can repartition the rows, and the known leftover suffix can use the same correction as atypical shifted counts. This eliminates a common splitting field for the predictor. Conditional expectation gives the polynomial shift list. Limited independence gives the faster compiler with a longer list.

## Scope

The proof prices pencil depth, batch width, spectral table width, finite setup, and the single swaps needed by the spectral conversions. It leaves physical delivery of the new pencils through shared label geometry open. At a fixed odd prime, a predictor that sees only the count residue has error rank close to half of the batch somewhere on the sign cube. Choosing a prime above the window width is part of the construction. The result gives a template for the November 24 approach to the multiplication endpoint. A tape-time improvement, endpoint bound, and proof-kernel replay remain open.

## Reproduce

Run from the repository root with CPython 3.12.

```sh
python3.12 -B scripts/research_package.py --package research/split-count-swap-predictor
python3.12 -B scripts/check_research_commit.py --package research/split-count-swap-predictor --check-source-history
python3.12 -W error -I -B research/split-count-swap-predictor/verify.py
python3.12 -W error -I -B -O research/split-count-swap-predictor/verify.py
```

The replay checks 1,792 exact repair columns across all 32 joint frequencies of a five-query fixture. The count polynomial has irreducible factors of degrees one and two. The batch uses eight shifts and seven independent rows per shift, with a separate fixture allowance. The verifier also checks exact binomial budgets, conditional expectation, a four-wise independent shift sampler, and the count-residue obstruction. Omitted conjugates, omitted tails, and a repeated-shift list are discriminating controls. The written proof gives the all-size bounds. The replay operates on finite spectral coordinates. A production batch and tape execution remain open.

## Open next questions

- Can the polynomial shift list be compiled in polynomial time? Start with an explicit shift generator for the translated binomial tail and the inverse-cube exceptional fraction.
- Can the tiled pencils share the original delivery geometry with the growing data prime? Start by tracing the finite-field label rank and paid endpoint maps for one complete repaired batch.

## Sources and credit

This result was produced by Nick Petalas. Apache-2.0. The November 24 Fourier companion supplies the pencil model, integral count interpolation and Hermite repair. The matching tape paper supplies the disjoint swap and spectral conversion interface. Jerry Chen's #8103 independently reduces shift and check costs for a characteristic-two order-three construction with a constant exceptional fraction. This package uses odd characteristic, factor-dependent tiles, and the original inverse-cube allowance. [Fourier repair at `92b516ef`](https://github.com/openai/math/blob/92b516ef8e2abf66c3db7aa31438d3010bc7956f/preprints/The-logarithmic-exponent-of-finite-Fourier-transforms-November-24-2026/build/repair.tex) · [Tape interchange at `92b516ef`](https://github.com/openai/math/blob/92b516ef8e2abf66c3db7aa31438d3010bc7956f/preprints/The-logarithmic-exponent-of-integer-multiplication-on-tapes-November-24-2026/build/interchange.tex) · [#8103](https://github.com/CrocSwap/integer-mult-bounds/pull/8103)

The original repository card and selected record are provenance at `80ed882d2a2352529f5be06672459cedf856c1eb`. The external source files are cited premises. The finite replay uses only the Python standard library. Independent human and formal proof-kernel review are unclaimed. [Source pins](SOURCES.json) · [Task](TASK.json) · [Claim](https://github.com/CrocSwap/integer-mult-bounds/discussions/1166#discussioncomment-20065784)
