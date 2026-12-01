# One width-six carryless product recovers the odd product modulo 64

For odd residues `x,y` modulo 64, one binary polynomial product of two
independently encoded polynomials of degree at most five determines
`xy mod 64`. Six coefficients per side are necessary even if the decoder only
returns bits four and five. Thus both variants of the single-product interface
have exact width six.

Clear1nsight's [#7838](https://github.com/CrocSwap/integer-mult-bounds/pull/7838)
gave the width-six lower bound, a width-six two-channel transmission scheme and
a width-seven single-product construction. The
[handoff](https://github.com/CrocSwap/integer-mult-bounds/discussions/1166#discussioncomment-19769396)
asks whether a single width-six product can recover both bits. The new
construction recovers the full residue from the eleven coefficients of that
single product. The decoder receives only those coefficients.

## Construction

Work over `F2[z]`. For a monic polynomial `P` whose irreducible factors have
degree at most four, define `L(P)` as the sum of the following weights, with
multiplicity, modulo 16. Polynomial factorization makes `L` additive under
multiplication.

| Irreducible factor | Weight |
|---|---:|
| `z` | 0 |
| `z+1` | 1 |
| `z²+z+1` | 11 |
| `z³+z+1` | 14 |
| `z³+z²+1` | 9 |
| `z⁴+z+1` | 8 |
| `z⁴+z³+1` | 5 |
| `z⁴+z³+z²+z+1` | 7 |

Every monic quartic has a distinct label. In increasing order of its binary
coefficient mask, with the constant coefficient in the low bit, the labels
are

```text
mask    16  17  18  19  20  21  22  23  24  25  26  27  28  29  30  31
label    0   4  12   8   2   6  14  10   1   5   9  13  11  15   3   7
```

Write an odd residue as `x = (-1)^s 5^t mod 64`, with `s` in `{0,1}` and
`0 <= t < 16`. The powers of five have order 16 and exhaust the units
congruent to one modulo four. Let `Q_t` be the unique monic quartic with
`L(Q_t)=t`. With `a,b,c,d` the four bits of `t` in low-to-high order,
the table is equivalent to the fixed polynomial formula

```text
Q_t = z^4 + a z^3 + b z^2 + (ab + d) z + (c + d + ad)
```

where coefficient addition is XOR. Encode `x` as `z^s Q_t`. For a second
input `y = (-1)^r 5^u mod 64`, the carryless return is
`V = z^(s+r) Q_t Q_u`. Its degree is `8+s+r`, and its label is
`t+u mod 16`. The decoder obtains

```text
xy mod 64 = (-1)^(degree(V)-8) 5^L(V) mod 64.
```

Distinct input pairs can give the same return. For example, pairs
`(1,25)` and `(5,5)` both return `z^8+z^6`. The decoder returns 25
in both cases.

## Width lower bound

Requiring bits four and five gives a separate nonconstant row for each of the
32 odd residues. To see this directly, suppose two rows are equal and put
`k=x'/x mod 64` for their quotient. Then multiplying any unit by `k`
preserves its two high bits. If `k != 1`, some power of `k` is a nonidentity
involution, since the unit group has order 32. The three involutions are 31,
33 and 63, and all have different high bits from 1. Applying this power to
1 contradicts preservation. Every row is nonconstant because multiplication
by an odd residue permutes the odd residues.

Each encoder therefore needs 32 distinct codewords. The all-zero word is
unavailable because it produces a constant row. Five coefficients offer only
31 nonzero codewords, so each encoder needs at least six. A decoder that
returns the full residue can also return its high bits, so the lower bound
applies to both tasks.

## Gate invoice

The [verifier](verify.py) evaluates a fixed circuit of two-input AND and XOR
gates. Constants, wiring and fan-out are free. No lookup table is used by
either encoder or the decoder.

For a sign-normalized input `5^t`, the expansion
`5^t = 1 + 4t + 16 binom(t,2) mod 64` gives bits two through five as
`a, b, c XOR b, d XOR c XOR (b AND (a XOR c))`. Negating an odd unit flips
every bit above bit zero. Bit one supplies the sign, so the encoder can
invert these expressions in order. It then evaluates the quartic above and
shifts it by one coefficient when the sign is set.

The decoder sets the sign bit exactly when the degree is nine. It obtains the multiplicity of
each nonzero-weight factor by repeated fixed polynomial divisions and
zero-remainder tests. Each such factor has constant coefficient one, so the
shift `z^(s+r)` leaves its multiplicity unchanged. At most
`floor(8 / deg(f))` divisibility flags are needed for factor `f`.
Adding the weighted flags modulo 16 yields the exponent. The same power-of-five
bit formulas convert it back to the ordinary residue.

| Circuit stage | AND | XOR |
|---|---:|---:|
| Left encoder | 8 | 19 |
| Right encoder | 8 | 19 |
| Width-six convolution | 36 | 25 |
| Full decoder | 93 | 377 |
| **Total** | **145** | **440** |
| Direct truncated schoolbook control | 26 | 31 |

The direct control expands `(1+2A)(1+2B)` and computes
`A+B+2AB mod 32` by column compression. The result is an exact width
theorem with a finite circuit. The circuit costs more gates than the direct
control. It supplies neither a uniform scheme for growing widths nor an
admitted recursive supplier, and carries zero κ credit.

## Reproduction

From the repository root, with Python 3.12 and the standard library, run

```sh
python3.12 -I -B research/width-six-odd-product/verify.py
python3.12 -B scripts/research_package.py --package research/width-six-odd-product
python3.12 -B scripts/check_research_commit.py --package research/width-six-odd-product --check-source-history
```

The direct replay checks the factor labels, the gate invoice and all 1,024
ordered odd pairs. The full polynomial returns have 309 distinct values and
zero conflicting residues. Dropping coefficient ten makes pairs `(1,31)`
and `(3,39)` collide with different high bits. The direct schoolbook
control is compared with ordinary integer multiplication on the same pairs.

## Open next questions

- Can another width-six construction beat the direct control? The first
  experiment is to replace the weighted divisibility decoder with fewer
  gates on the 309 reachable returns and charge the entire circuit.
- Can the 32 monic quintics be labelled bijectively by additive factor weights
  modulo 32? The first step is to test their factor multiplicity rows for a
  separating linear functional. A solution would extend the same construction
  to width seven and odd residues modulo 128.

## Credit

This construction and replay were produced by Nick Petalas. The exact
single-product question and the preceding width bounds are Clear1nsight's.
See the [predecessor proof](https://github.com/CrocSwap/integer-mult-bounds/blob/cd9ce5a555977b469bd848199bc36025bd82fdcb/research/carryless-middle-bit-rank/ODD-WIDTH.md)
for its predecessor credits. The [source manifest](SOURCES.json) pins that proof.
