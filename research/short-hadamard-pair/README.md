# Ten Hadamards for an invertible two-wire gate

**Scoped construction and proof.** Every invertible two-wire gate over the Gaussian rationals factors as a fixed word of **ten unnormalized Hadamards and eleven diagonals**. Ali Romman's direct Fourier compiler used sixteen Hadamards and seventeen diagonals. The replacement keeps the two fixed pivot switches and uses three Hadamards for each triangular shear, including the zero shear. Three is minimal for a nonidentity shear in this diagonal/H model. [Predecessor and open question](https://github.com/CrocSwap/integer-mult-bounds/pull/7849)

If the gate and its inverse have operator norm at most $L$, where $L\ge 1$, every prefix and its inverse has norm at most $2^{39}L$. The formulas use exact rational arithmetic. They keep the divisors of the shear word away from zero even when a shear coefficient tends to zero. The same word applies to arbitrary data, including a pair of dirty idle wires that must return unchanged. [Proof]$PROOF.md$

With the predecessor's forward and reverse Beneš routes, a matching at width $2^\ell$, for $\ell\ge 1$, requires $8\ell+6$ H layers instead of $8\ell+12$, before division into native packs. This is a reduction of six H layers per matching. The package does not install the replacement in the complete caller or price the rounded tape program.

## Reproduction

Run from the repository root with CPython 3.12. The package has no third-party dependencies.

```sh
python3.12 -IB -W error research/short-hadamard-pair/verify.py
python3.12 -IOB -W error research/short-hadamard-pair/verify.py
python3.12 -B scripts/research_package.py --package research/short-hadamard-pair
python3.12 -B scripts/check_research_commit.py --package research/short-hadamard-pair --check-source-history
```

Both direct runs report `PASS_SHORT_HADAMARD_PAIR synthetic=303 issued=101 layers=378 H=10`. The replay checks both basis columns and every intermediate cut on synthetic inputs and on all distinct pairs emitted by the pinned compiler for a three-coordinate root on four wires and a four-coordinate root on eight wires. The controls include unit-modulus and zero shear parameters, tiny pivots, all four pivot positions, a tied pivot, idle pairs, singular gates and a corrupted diagonal. The compiler and the predecessor word are pinned in [SOURCES.json](SOURCES.json).

The formulas prove the all-gate result. The finite replay checks the implementation and its use on these two pinned compiler fixtures. It does not check the complete rounded multiplier. The scope moves the connector-alphabet card to a local Fourier gate replacement prompted by #7849. It earns no new κ.

The verifier allocates Python objects during replay. Fixture widths are fixed at four and eight. It rejects plans above 1,024 layers before scanning them, keeps at most four pairs per layer, and applies eleven diagonals and ten H stages per word. The retained pair keys are bounded by the number of scanned pairs. The registered timeout also bounds the external plan generation. This is the managed-allocation deviation for the verifier. Both replay modes treat Python warnings as errors.

## Open next questions

- Can a shorter fixed word for the full two-wire gate absorb the pivot switches? Start with the chart boundaries at matrices with zero entries and require a bound on every inverse prefix. The three-H lower bound covers an isolated nontrivial shear only.
- What does the shorter word save on the rounded caller? Substitute it at one width class, recheck the diagonal-grid error and count the remaining native packs, coefficient generation and movement. The exact layer reduction does not determine those prices.

## Credit

Produced by Nick Petalas. Ali Romman posed the shortening question and connected the original pair compiler to the direct Fourier multiplier in #7849. The retained exact arithmetic and compiler come from Jose Manuel and the displacement and routing work from Vlado Vojdanovski. The predecessor records the other source credits. [Predecessor notice](https://github.com/CrocSwap/integer-mult-bounds/blob/3615fd982f2f4dc7172bef6f0dc9a4f77d5ab6dd/research/direct-circulant-fourier/NOTICE.md)

Apache-2.0.
