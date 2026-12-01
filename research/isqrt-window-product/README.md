# Multiplication from one window of an integer square root

**Scoped proof.** One floor-square-root call on a `24n+1`-bit radicand
recovers the exact product of two unsigned `n`-bit integers, with linear
additional tape work and space. The decoder uses just the lowest `2n` bits
of the root. The radicand copies the operands into disjoint fields and fixes
every other bit. The decoder negates the returned word modulo `2^(2n)` and
flips its top bit if the first operand is odd.

An even shift of the radicand moves those `2n` bits into any prescribed
contiguous window of the root with width at least a fixed fraction of the
input length. The window positions can vary with length if the adapter
can compute them in linear tape time.

Under variable-count Weak ETH, every fixed deterministic multitape machine
computing such a window takes $\Omega(m\sqrt{\log m})$ in the worst case at
each sufficiently large length. This holds even if the machine is required
to work only on the described radicand family. For each window, attaining
$O(m\sqrt{\log m})$ time with linear visited space is equivalent to attaining
the multiplication endpoint with linear visited space. [Proof](PROOF.md)

The November 24 tape paper transfers its multiplication lower bound to the
full integer square root using three calls. This package gives the one-call
encoding and transfers the bound to a partial output. The endpoint equivalence
leaves attainment open. The multiplication lower bound and Newton reduction
are cited dependencies. [November 24 source, Quotients and square roots](https://github.com/openai/math/blob/92b516ef8e2abf66c3db7aa31438d3010bc7956f/preprints/The-logarithmic-exponent-of-integer-multiplication-on-tapes-November-24-2026/build/uniformity.tex)

## Reproduce

Run from the repository root with Python 3.12.

```sh
python3.12 -B scripts/research_package.py --package research/isqrt-window-product
python3.12 -B scripts/check_research_commit.py --package research/isqrt-window-product --check-source-history
python3.12 -I -W error -B -O research/isqrt-window-product/verify.py
```

The replay compares the derived root with `math.isqrt` for every operand
pair through eight bits and selected larger inputs. It checks all residue
classes for four fixed fractional windows and one length-dependent placement.
It rejects omissions of the radicand rounding bit, decoder parity correction,
and even-shift requirement. The
all-length and tape bounds follow from the written proof. The replay uses
Python integers and does not measure tape transitions. Its loops and operand
widths are fixed by the fixtures. Temporary integer allocations are bounded
by those widths and the fixed test ranges.

## Open next questions

- **Shorter radicands.** The dilation of 24 comes from bounding the cubic
  error before decoding. Try a placement where higher-order terms land
  outside the requested window. The blocker is controlling the carries into
  that window for every operand pair with linear preprocessing.
- **Scattered output.** The shift moves a contiguous word. Test whether an
  alternating-bit selector admits a comparable transfer. A spacing map
  would need to handle the carries of ordinary multiplication without
  increasing the input length by a growing factor.

## Credit

Result produced by Nick Petalas. Hans Brende pointed to the November tape theorem
and its application bounds in [#8100](https://github.com/CrocSwap/integer-mult-bounds/issues/8100).
The proof links the exact predecessor sources and credits the earlier
square-root reductions. New material is Apache-2.0.
