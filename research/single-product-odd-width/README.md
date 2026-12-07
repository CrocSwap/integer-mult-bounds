# One width-n carryless product recovers the odd product modulo 2^n for n ≤ 10

For odd residues `x, y` modulo `2^n`, encode each operand separately as a
binary polynomial with `n` coefficients (degree at most `n-1`). For every
`3 <= n <= 10`, one carryless product of the two encodings determines
`xy mod 2^n`. Width `n` is necessary even if the decoder returns only bits
`n-2` and `n-1`. The exact single-product width is therefore `n` on this
range.

This answers the second open question of Nick Petalas's
[#8107](https://github.com/CrocSwap/integer-mult-bounds/pull/8107) (head
`aadc90c4fff08962fa90d1408b4ffdae592eb9bb`, open when this package was written).
It asked whether the 32 monic quintics admit distinct additive factor labels
modulo 32, which would give width seven modulo 128. They do, and the same
construction works through `n = 10`. Before #8107, Clear1nsight's
[#7838 proof](https://github.com/CrocSwap/integer-mult-bounds/blob/80ed882d2a2352529f5be06672459cedf856c1eb/research/carryless-middle-bit-rank/ODD-WIDTH.md)
placed the single-product width between `n` and `n+1` for all `n >= 3`.
#8107 settled `n = 6`.

No κ credit is claimed. The construction gives the minimum interface width
only. Its decoder factors the return, so it carries no gate or κ saving.

## Construction

Put `d = n - 2`. Work over `F2[z]` and let `M_d` be the `2^d` monic
polynomials of degree `d`. Assign a weight `w(f)` in `Z/2^d` to every monic
irreducible `f` of degree at most `d`, with `w(z) = 0`. Let `L(P)` be the sum
of the weights of the irreducible factors of `P`, counted with multiplicity,
modulo `2^d`. Unique factorization makes `L` additive: `L(PQ) = L(P) + L(Q)`.

**Requirement.** `L` is a bijection from `M_d` onto `Z/2^d`.

Given such weights, let `Q_t` be the unique member of `M_d` with `L(Q_t) = t`.
Every odd residue is `x = (-1)^s 5^t mod 2^n` for exactly one `s` in `{0,1}`
and `0 <= t < 2^d`, because `5` has order `2^(n-2)` and `-1` is not one of its
powers. Encode `x` as `E(x) = z^s Q_t`. It has degree `d + s <= n - 1`, so it
has `n` coefficients. For `y = (-1)^r 5^u`, the carryless return is

```text
V = E(x) E(y) = z^(s+r) Q_t Q_u,   deg V = 2d + s + r,   L(V) = t + u mod 2^d,
```

using `w(z) = 0`. The decoder reads only `V` and returns

```text
xy mod 2^n = (-1)^(deg V - 2d) 5^L(V) mod 2^n.
```

The sign is the parity of `s + r`, which is in `{0,1,2}`. The exponent is
`t + u` modulo the order of `5`. Distinct input pairs can share a return,
but they then share the product.

## Labellings for n = 3..10

[`LABELS.json`](LABELS.json) lists one weight table for each `n` from 3 to 10.
Each table covers every monic irreducible of degree at most `d`, including the
degree-`d` irreducibles, whose weights are not determined by the lower ones.
[`search.py`](search.py) regenerates the file with a deterministic depth-first search.
Irreducibles of degree below `d` are assigned in increasing degree and take the
least weight that keeps the completed reducible labels distinct. The degree-`d`
irreducibles then receive the unused labels. For `d <= 8` the search needs no
backtracking.

The `n = 7` table answers the #8107 question. Masks have the constant
coefficient in bit 0.

| Irreducible | Weight mod 32 |
|---|---:|
| `z` | 0 |
| `z+1` | 1 |
| `z²+z+1` | 6 |
| `z³+z+1` | 14 |
| `z³+z²+1` | 17 |
| `z⁴+z+1` | 10 |
| `z⁴+z³+1` | 21 |
| `z⁴+z³+z²+z+1` | 24 |
| `z⁵+z²+1` | 26 |
| `z⁵+z³+1` | 27 |
| `z⁵+z³+z²+z+1` | 28 |
| `z⁵+z⁴+z²+z+1` | 29 |
| `z⁵+z⁴+z³+z+1` | 30 |
| `z⁵+z⁴+z³+z²+1` | 31 |

The resulting labels of the 32 monic quintics are distinct:

```text
mask    32  33  34  35  36  37  38  39  40  41  42  43  44  45  46  47
label    0  25   4  23   7  26  10  16   2  27  12  22  14   9  18  28
mask    48  49  50  51  52  53  54  55  56  57  58  59  60  61  62  63
label    1  20  21   5  17  11   8  29   6  19  15  30   3  31  24  13
```

For example `z⁵+1 = (z+1)(z⁴+z³+z²+z+1)` has label `1 + 24 = 25`.

## Width lower bound for every n ≥ 3

#7838's ODD-WIDTH note proves this bound for all `n` through the kernel and
period of the top-bit statistic. The involution form below generalizes
#8107's `n = 6` argument. Fix the left encoder. The decoder output on
`(x, y)` depends on `x` only through `E(x)`. Consider the rows
`R_x(y) = (bit_{n-2}, bit_{n-1}) of xy mod 2^n`, for odd `y`.

* **Rows are distinct.** If `R_x = R_x'` with `x != x'`, put `k = x'/x`. Then
  multiplication by `k` preserves the two high bits of every odd residue.
  The unit group has 2-power order, so some power of `k` is an involution
  `j != 1`. Multiplication by `j` also preserves the high bits. The
  involutions modulo `2^n` are `2^(n-1) - 1`, `2^(n-1) + 1` and `2^n - 1`.
  Their high-bit pairs are `(1,0)`, `(0,1)` and `(1,1)`, while `1` has `(0,0)`.
  Applying `j` to `y = 1` gives a contradiction.
* **Rows are nonconstant.** `y -> xy` permutes the odd residues, and the high
  bits of `1` and `2^(n-1) + 1` differ.

So `E` takes `2^(n-1)` distinct values. The zero polynomial is excluded,
because it makes every return zero and its row constant. Width `w` therefore
needs `2^w - 1 >= 2^(n-1)`, that is `w >= n`. The same holds on the right.
A decoder that returns the full residue also returns its high bits, so the
bound covers both tasks.

## Verification

From the repository root, with CPython 3.12 and the standard library:

```sh
python3.12 -I -B research/single-product-odd-width/verify.py
python3.12 -B scripts/research_package.py --package research/single-product-odd-width
```

`verify.py` does not import `search.py`. It checks the following, all with
exact integer arithmetic.

1. **Irreducibles.** A product sieve re-derives the monic irreducibles of
   degree at most 8, with counts `2, 1, 2, 3, 6, 9, 18, 30` (OEIS A001037).
   Each table must list exactly those of degree at most `d`, with `w(z) = 0`.
2. **Bijection.** Labels are computed by repeated exact division. On `M_d`
   they must be distinct and exhaust `Z/2^d`.
3. **Parametrization.** `(-1)^s 5^t` hits every odd residue modulo `2^n`
   exactly once.
4. **All pairs.** For every `n` from 3 to 10, every ordered pair of odd
   residues is checked, `4^(n-1)` pairs (262,144 at `n = 10`). Each encoding
   has at most `n` coefficients. The decoder factors the return `V` alone and
   must return `xy mod 2^n`. Distinct returns number 9, 27, 90, 309, 1,134,
   4,158, 15,813 and 60,168.
5. **Anchor.** #8107's published quartic weights (`0, 1, 11, 14, 9, 8, 5, 7`)
   pass the same code at `n = 6`. They reproduce its mask/label row and its
   309 distinct returns.
6. **Lower-bound premise.** For each `n`, the `2^(n-1)` high-bit rows are
   pairwise distinct and nonconstant, and the least `w` with
   `2^w - 1 >= 2^(n-1)` is `n`.
7. **Controls.** Adding one to the weight of `z+1`, `z²+z+1` or `z³+z+1` in
   the `n = 7` table breaks bijectivity. Dropping the top coefficient `z^12` of
   the `n = 7` return makes pairs `(1, 81)` and `(3, 3)` collide with different
   high bits. An independent shift-and-add product agrees with `xy mod 128` on
   all 4,096 odd pairs.

The replay takes about 3 s of CPU and under 50 MB.

**Not checked.** No gate invoice is given. Neither the decoder (factorization
by trial division) nor the weight tables are a uniform circuit. Their size is
exponential in `n`. Independent human and formal-kernel review are not claimed.

## Status beyond n = 10 (local-only evidence)

`n = 11` (`d = 9`, labels modulo 512) is open here. These exploratory runs are
not part of the registered replay:

* The same deterministic search did not finish within a 15-minute wall-clock
  cap at `d = 9` (about 2 CPU minutes, niced, on a loaded shared machine).
* With the weights of degree at most 4 fixed first, the higher irreducibles
  must place disjoint translates `x + L(M_(9-e))` of the lower label sets.
  A SAT encoding of that packing (kissat) was unsatisfiable within 0.1 s for every
  sampled low assignment. The samples were the greedy one and 21 random
  valid ones, with `w(z+1)` in `{1, 2, 4, 8, 16, 32}`. In the one sample
  tested layer by layer, even the 6 degree-5 irreducibles alone could not be
  placed. With the greedy low weights, each of them had only 8 admissible
  offsets.
* Simulated annealing on all weights left 16 colliding pairs at `d = 9`. It
  also failed at `d = 8`, where the deterministic search succeeds.

These runs do not show that no labelling exists at `d = 9`.

## Open next questions

* **All n.** Does every `d >= 9` admit additive labels that are bijective on
  `M_d` modulo `2^d`? A positive answer gives exact single-product width `n`
  for every `n`. First step: search the weights of degree at most `d/2`
  jointly with the packing of the higher-degree translates, not one after the
  other. Blocker: the separated search above fails at `d = 9`. A negative
  answer would need a character-sum or packing obstruction, and would leave
  the gap between `n` and `n+1` from #7838 open for that `n`.
* **Decoder cost.** Can a width-`n` encoder and decoder beat truncated
  schoolbook? First step: price #8107's divisibility-flag decoder on the
  committed quintic table at `n = 7`. Blocker: at `n = 6`, #8107's
  priced decoder already costs more than the direct control.

## Credit

The single-product question and the `n`/`n+1` width bounds are Clear1nsight's
([#7838](https://github.com/CrocSwap/integer-mult-bounds/pull/7838) and the
[handoff](https://github.com/CrocSwap/integer-mult-bounds/discussions/1166#discussioncomment-19769396)).
The additive factor-label construction, the width-six instance, the
involution form of the lower bound and the quintic question are Nick
Petalas's (#8107). This package contributes the
labellings for `n = 7..10`, the self-contained replay and the search status
beyond them. It was prepared by DreamingOfClouds with substantial assistance
from Claude Opus 5.5 (Anthropic) via Claude Code. Apache-2.0.
