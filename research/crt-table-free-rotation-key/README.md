# Table-free CRT repair keys

The padded rotation of an \(h\)-bit axis can be carried out in \(12h-3\)
target-independent switch slots. Three interval reversals implement modular
addition on the valid prefix. Their composition fixes every occupied padded
coordinate. Each row omits every simultaneous target bit, so it can use
the retained compact switch word and sparse repair. The construction
answers the exceptional-key question in [Discussion #4709](https://github.com/CrocSwap/integer-mult-bounds/discussions/4709).

[PROOF.md](PROOF.md) gives a fixed-tape bound of \(O(P^3)\) transitions
per full repair key on \(P\)-bit addresses and \(O(P^2)\) scratch cells,
with \(O(P^4)\) setup. It includes the literal inverse on dirty addresses,
all three current-state query epochs, descriptor reads, erasure and head
returns. It retains only modulus-dependent arithmetic coefficients. The
complete padded rotation is preserved, and its individual logical rows
differ from the Beneš rows.

Under the ordinary interchange premise of the retained CRT caller, the
guard width drops from order \(\ell+\log P\) to order \(\log P\), where
\(\ell\) is the maximum axis width. For an ordinary interchange of width
\(H\) with per-bit tariff \(J(H)\), the resulting CRT conversion in
either direction costs
\(O(V(1+J(H))(1+\ell)(1+\log P)(1+\log d))\) transitions and linear visited
space for volume \(V\) and \(d\) axes. The multiplication endpoint remains
open.

## Reproduce

Run from the repository root with Python 3.12 and the standard library.

~~~sh
python3.12 -B scripts/research_package.py --package research/crt-table-free-rotation-key
python3.12 -B scripts/check_research_commit.py --package research/crt-table-free-rotation-key --check-source-history
~~~

The registered replay checks 19,344 small padded rotations, 180 wide
cases through width 129 with inverse checks, and 4,682 full rotations
in the retained transported layout. It checks all 131,072 compact
addresses for one replacement row in that layout, of which 114,688
are exceptional. Freezing the first control vector gives 4,576 wrong
keys. A second fixture checks 512 mixed-width endpoints, all 8,192
middle words for simultaneous-target independence at its pivot row,
and 2,048 compact addresses for that row with both controls active.
The rotations modulo 6 by 3 and modulo 11 by 5 reject every fixed
order that touches each bit once, including at an odd prime modulus. The Python replay checks address semantics. Local replay used CPython
3.12.15 on macOS arm64. The transition and visited-space bounds are written proofs.

## Open next questions

- Lower one complete color into the fixed bit executor used for the
  retained repair consumer. Start with a mixed-width row whose third
  current-state control changes. The present code runs the word
  algebra on bounded fixtures.
- Compare the complete scan and interchange bills with the bulk rotations
  of [#8118](https://github.com/CrocSwap/integer-mult-bounds/pull/8118).
  Start with a family on which both layout contracts apply and count
  end-to-end moves, dense controls and exceptional sorts.

## Credit

Produced by Nick Petalas. Cinna Davis supplied the balanced CRT caller
in [#4100](https://github.com/CrocSwap/integer-mult-bounds/pull/4100).
Hiroki Kumazaki supplied the current-state CRT analysis in
[#4716](https://github.com/CrocSwap/integer-mult-bounds/pull/4716)
and the retained transported descriptors. The compact inverse and
placement build on #4169 and #4174. John-Michael Smith and Douglas
Colkitt supplied the compact repair lineage retained in #763.
Apache-2.0.
