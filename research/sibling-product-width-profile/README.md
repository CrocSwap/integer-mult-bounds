# Sharp product widths for sum-only sibling returns

For a parent that needs one low-word sum of sibling products, the
valuations of one diagonalized matrix give the exact list of ordinary
product widths required. A list of available calls suffices if its
sorted widths dominate that list term by term. Separate linear encoders
attain it. Separate nonlinear encoders with one-sided additive
corrections obey the same lower bound. The [proof](PROOF.md) uses mixed
differences over the residue ring, including at its zero divisors.

For eight-bit returns and four-bit agreement, the exact lists depend on
which siblings agree. All examples use unweighted sums.

| Left groups | Right groups | Required widths |
| --- | --- | --- |
| 1234 | 1234 | 6, 2 |
| 12 and 34 | 12 and 34 | 7, 7, 1, 1 |
| 12 and 34 | 13 and 24 | 8, 4, 4 |

In the first row, grouping all four siblings uses two products. Pairing
them off uses four. One eight-bit product cannot serve both required
terms. In the last row, changing the right pairing makes a full-width
product necessary. The rank of the binary matrix of left/right group
intersection parities already detects that requirement. [Closed form
and explicit encoders](PROOF.md)

## Scope

This is a scoped proof for direct residues with fixed shifts and final
addition. The parent needs only the sum and supplies its own incoming
carry. It excludes joint nonlinear decoding, separate reads of child
outputs, and rounding before addition. The width list prices the
products alone. The parent and producers still need to establish the
same contract on their physical fields and price encoders, movement
and restoration before any change to a recursive invoice.

## Reproduction

From the repository root with CPython 3.12 and the standard library, run

```sh
python3.12 -I -B research/sibling-product-width-profile/verify.py
python3.12 -B scripts/research_package.py --package research/sibling-product-width-profile
python3.12 -B scripts/check_research_commit.py --package research/sibling-product-width-profile --check-source-history
```

The replay checks 2,556 common-agreement profiles against pivot
elimination and 324 small matrices against independently enumerated
images. It also checks redundant generator relations, all 256
single-product outer factors in a two-bit obstruction, and 20,480
physical operand pairs with incoming carries. The written argument
establishes the general result, and the replay checks finite instances.

## Open next questions

Find a sum-only Gaussian join where a source-level promise forces
agreement across three or more products on each side. Start with the
first rounding or extraction after the [pointwise and packed joins in
#7839's caller analysis](../recursive-dot-carry/CALLERS.md). Record every
intermediate read and derive the congruence groups from the actual
operand producer. Any extra output obligation or encoder cost belongs
in the comparison before assigning a saving to the recursive invoice.

## Credit

This package was produced by Nick Petalas. Clear1nsight's
[#7839](https://github.com/CrocSwap/integer-mult-bounds/pull/7839) at
`ad132678053ebfb9682cc87be3df17e132b2efe8` supplies the two-sibling
threshold, the mixed-difference starting point and the caller analysis.
Ali Romman's [#7834](https://github.com/CrocSwap/integer-mult-bounds/pull/7834)
supplies the Gaussian join implementations discussed there.
[SOURCES.json](SOURCES.json) pins the predecessor notes at their
identical retained copies on main. Apache-2.0.
