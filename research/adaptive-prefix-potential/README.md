# Adaptive helper bound without a live dimension limit

**Five outputs per three FULL calls is sharp** for the binary prefix model
of the [proof](PROOF.md). Each call has a reducing source of dimension
three. Its helper can write anywhere. There can be any number of retained
outputs and active components, with arbitrary dimensions. The new proof
compresses one score inequality to four coordinates. It puts no such
limit on the state. This closes the FULL-only question behind the earlier
two-component, depth-seven search.

[Packet proof](PACKETS.md) · [Exact checks](verify.py) · [Source pins](SOURCES.json)
· [Coordination](https://github.com/CrocSwap/integer-mult-bounds/discussions/8132)

The global argument in [PR #5455](https://github.com/CrocSwap/integer-mult-bounds/pull/5455)
requires two-sided support and commuting stages, without a prefix restriction.
Its adaptive graph permits outside feedback but limits the state. A
[follow-up](https://github.com/CrocSwap/integer-mult-bounds/discussions/4930#discussioncomment-19156336)
allowed one retained catalyst. The new argument uses prefix commutation.
It charges a rank-one THIN step three score units on a reducing space of
dimension at most three, and five units in general. It does not replace
the earlier graph's THIN guarantee. A four-dimensional example explains
why the distinction matters.

Two further tests settle the earlier controller designs.

* An arbitrary minimum-defect binary packet reduces to the odd simplex
  with independent helpers. At 17 calls, two main directions and one
  helper, an interior stage needs at least nine support dimensions.
  It has only five in the proposed design. This argument also covers
  other widths. It does not reject packets with greater defect.
* A common idle cannot bypass the root at the stated fixed cut, even
  without an orthogonality assumption. The proof derives the projector
  identities from the proposed product.

These are necessary tests. They give no complex lift, native service,
new price, change to the selected record or improvement in κ.

## Replay

Use Python 3.12 and its standard library from the repository root.

```sh
python3.12 -B scripts/research_package.py --package research/adaptive-prefix-potential
python3.12 -O -IB research/adaptive-prefix-potential/verify.py
```

Expect PASS_ADAPTIVE_PREFIX_POTENTIAL. The verifier checks the normalized
tables by two methods and all 315 original FULL updates on 512 prefixes
by direct counting. It tests 24,576 examples with two outside coordinates,
the sharp word, the failure of a stronger THIN step inequality and 27
packet examples. The finite tables are part of the prefix proof. The
packet examples only test the written proof. No historical runs are inputs.

## Open next questions

Can unrestricted THIN steps cost three units on average in closed words?
First check if the four-coordinate jump in the proof can occur on a tight
return path. A step alone gives no closed word. A wider packet with extra
defect would also need its own support proof and full source invoice.

## Credit

Ali Romman with substantial OpenAI Codex assistance, Apache-2.0.
The [earlier proof](../binary-helper-five-thirds/PROOF.md) supplies the
binary alphabet and sharp example. Its [credits](../binary-helper-five-thirds/README.md)
cover Cinna Davis's stage reduction and Dillon's early helper interface.
The packet and idle questions came from our unpublished controller
notes. All arguments and replay inputs needed here are public in this
package and its base. No independent human review is claimed.
