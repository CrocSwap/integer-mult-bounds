# When an inverse border can be nested

For the five-call inverse variant, two commutators decide whether a
stage-dependent query can be substituted without a pole or a wrong
constant term. At depth d, independent diagonal owner actions require
an innermost exponent at least 2^(d−1) for one uniform schedule.
Powers of two attain it. If all incoming queries commute with the
stage actions, the unit schedule works.

[Proof](PROOF.md) · [Symbolic and literal checks](verify.py) · [Source pins](SOURCES.json)
· [Coordination](https://github.com/CrocSwap/integer-mult-bounds/discussions/5600#discussioncomment-20350417)

This is a formal result about the actual inverse of a matrix series.
The third chronological query changes. The original central involution
specialization is unchanged. The adverse signs are formal choices.
The result makes no physical owner, numerical precision or κ claim.

## Reproduce

Use Python 3.12 and the standard library at the repository root.

```sh
python3.12 -B scripts/research_package.py --package research/inverse-border-owners
python3.12 -O -IB research/inverse-border-owners/verify.py
```

Expect PASS_INVERSE_BORDER_OWNERS. The checker reads the five pairs
from the original source, expands the free noncommuting word and rejects
the unmodified third query as a universal formula. A second calculation
uses literal integer Laurent matrices and constructs inverses in reverse
order. It checks both inverse products, all 16 equal-scale sign choices
and three 64-coordinate nests. The general nesting argument is written.

## Open next questions

Which actual owner maps preserve both commutators to the required
order? First extract the two stage actions on the incoming nonzero error
entries, with a single exact query realization. An ordinary scalar
identity cannot supply that interface or price its recovery.

## Credit

Ali Romman with substantial OpenAI Codex assistance. Apache-2.0.
Our [PR6398 source](../mixed-projector-root-headroom/BOUNDARY-MODULES.md)
supplies the five chronological factors and retains the native and
caller lineage in its [notice](../mixed-projector-root-headroom/NOTICE).
The local equal-scale failure is earlier evidence. Nick Petalas's
[single-cut obstruction](../border-single-correction/README.md) and
[numerical nesting law](../nested-border-precision/README.md) address
different repair and oracle models. The two-full interface of
[JoyboyBrian](../two-full-fresh-d-coherent-pair/README.md) also separates
coherent inversion from a stage endpoint. The ordered commutator test
and the formal all-depth schedule concern the five-call variant here.
No independent human review is claimed.
