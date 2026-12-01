# Batched CRT address rotations on fixed tapes

**Scoped proof with finite exact corroboration.** For each fixed
$1/2<\rho<1$, the CRT layout conversion in §5.2 of the November 24
tape multiplier can run in $O_\rho(V k^\rho(1+\log k)^2)$ time and
$O_\rho(V)$ visited cells, where $k$ is the address width and $V$
is the bit volume. This holds in both directions on the full padded box.
The proof uses the paper's bit-position permutation routine.

Applying the published Lemma 3.3 bound at each of the $O(1+\log k)$
tree depths gives $O_\rho(V k^\rho(1+\log k)^4)$. For these particular
short-axis counts, the batching in its proof is already constant, which
gives the sharper comparison $O_\rho(V k^\rho(1+\log k)^3)$.
The new schedule replaces the $O(1+\log k)$ Beneš switch stages per batch
by two packed binary-rotation routines and sparse repair. It keeps the
original tree and uses a tighter prime interval at the same axis width.

The companion Fourier schedule in [FOURIER.md](FOURIER.md) removes the
standalone block-routing permutations in §5.3. It uses four occupied
fibers per short transform and directs the phase table to bit-reversed
frequencies. Combining the two changes gives, for each fixed
$1/2<\rho<1$, a fixed multitape multiplier with time
$O_\rho(n(1+\log n)^\rho(1+\log\log(n+2))^2)$ and $O_\rho(n)$
visited space, using the cited Walsh and rounding routines.
The exponent $1/2$ endpoint remains open.

## 1. Tape operations and repair

Write $N=2^k$ and let each record have $R=\Theta(k)$ bits, so $V=NR$.
Addresses are implicit positions in a lexicographic stream. The
bit-position permutation of Corollary 3.2 costs
$O_\rho(V k^\rho(1+\log k))$ time and linear visited space. Its calls
to the interchange theorem use a fixed number of tapes for fixed $\rho$.
We use that operation to arrange a constant number of layouts per batch.

A contiguous binary field can be rotated modulo its full range, with the
offset calculated from a prefix preceding that field. Each prefix has a
contiguous run with one wrap point. Scan and split at the wrap, then copy
the two pieces in reversed order, moving every suffix record intact.
This uses linear time and space plus the cost of computing one offset per
prefix. If at least $\eta k$ bits follow the controlling prefix for a fixed
$\eta>0$, any fixed polynomial computation per prefix is absorbed by the
scan. The construction below leaves this slack even when some target bits
become controls.

We use the following repair rule. Let $D$ be the desired permutation
and let $S$ be an executed permutation that agrees with $D$ outside an
input set $B$. Bijection gives $S(B)=D(B)$. In the stream after $S$,
mark the slots in $S(B)$. Extract their records and attach to a record at
$y$ the destination $D(S^{-1}(y))$. Sort by destination with $k$ stable
binary radix passes, then reinsert the sorted records in the marked slots
in tape order. A one-bit mask tape records the slots for the merging scan.
For $E=|B|$, the repair takes $O(V+Ek^2)$ steps if identification costs
$O(k)$ per address after amortized prefix setup and forming each
destination key costs $O(k^2)$. The tagged streams occupy
$O(E(R+k))$ cells. Rewind, clear and reuse the two sort tapes, mask and
scan areas for every batch.

## 2. Exact packed binary rotations

Fix a batch of target words $u_i$ of widths $l_i$ and disjoint guard
words $g_i$ of width $G$. Both sets of words may hold arbitrary
values. The controls $X$ are disjoint from these words and determine
offsets $0\le c_i<2^{l_i}$, using one polynomial-time computation
per prefix. The desired map adds each $c_i$ modulo $2^{l_i}$ and
returns each guard and spectator to its original address.

1. Place $X$ first, the packed word $(g_1,u_1,g_2,u_2,\ldots)$ next,
   then all unused bits. Rotate the packed word by the concatenation of
   the $c_i$ in the data positions, with zero in the guard positions.
2. Place $X$ first, the current data words $w_i$ next, the current guards
   $h_i$ together after those, and unused bits last. Rotate the packed
   guard field by the negative of the concatenated bits
   $[w_i<c_i]$, one bit in the low position of each guard word.

On inputs with every $g_i<2^G-1$, step 1 never carries across a whole
guard. Thus $w_i=(u_i+c_i)\bmod 2^{l_i}$ and $h_i=g_i+[w_i<c_i]$.
Step 2 subtracts each increment without borrowing across guard words.
With both layouts interpreted in the original coordinates, the composed
permutation $S$ agrees with $D$ on these inputs.

Take $B=\{g_i=2^G-1\text{ for some }i\}$ in input coordinates.
The desired map preserves guard values, so $D(B)=B$ and $S(B)=B$.
Mark bad slots in the second layout by reading their current guard words.
Cache the offsets once per $X$ row during this scan.
Invert step 2 by adding the packed flag word, then invert step 1 by
subtracting its packed offset. Apply the desired independent binary
rotations to the recovered source address. These rank computations use
scans of the $k$-bit address and offset words. In the rank computation,
the change between the two packed word layouts is an order-preserving
split or merge of the two lists. It uses linear bit work on a constant
number of tapes. The external controls stay in the prefix throughout.

A union bound gives $E/N\le s2^{-G}$ for $s$ target words. Set
$G=4\lceil\log_2(2k)\rceil$, so $E/N=O(k^{-3})$ even for $s\le k$.
The tagged repair contributes $O(V)$. Undo the last physical layout
after repairing it. Each batch uses at most three bit-position
permutations, two packed field rotations and one sparse repair.

## 3. Padded rotations for nearly full axes

For target $i$, put $M_i=2^{l_i}$, $a_i=M_i-\Delta_i$ and
assume $0\le\Delta_i\le M_i k^{-6}$.
The desired rotation by $0\le c_i<a_i$ sends $t<a_i$ to
$(t+c_i)\bmod a_i$ and fixes $t\ge a_i$.
For $\Delta_i>0$, let $Q_i$ be the largest power of two at most
$M_i k^{-3}$. Then $M_i/(2k^3)<Q_i\le M_i/k^3$, and for large $k$,
$\Delta_i<Q_i$. For $\Delta_i=0$, the binary rotation suffices.

First use §2 for the exact binary rotations by $c_i$, producing
$w_i=(t_i+c_i)\bmod M_i$. Split each $w_i$ at $Q_i$ into high and
low bits. Use §2 again on just the low words. Add $\Delta_i\bmod Q_i$
to the low word if the entire corresponding interval
$[h_iQ_i,(h_i+1)Q_i)$ lies below $c_i$. The high words join $X$ as
controls in this second binary routine. All high words, borrowed guards
and spectators keep their values in this routine.

To compare this composed map $S$ to the desired $D$, drop subscript
$i$. When $t<a$ and $w<a$, the desired value is $w+\Delta[w<c]$.
If the ordinary sum is below $a$, its binary residue is at least $c$.
If the sum is at least $M$, its residue is below $c$ and needs
$\Delta$ added. The intervening sums $[a,M)$ have $w\ge a$.
The approximation is correct outside the union of these sets:

| Condition | Fraction in one target word |
| --- | ---: |
| $t\ge a$ | $\Delta/M$ |
| $w\ge a$ | $\Delta/M$ |
| The $Q$-interval straddles $c$ | at most $Q/M$ |
| The conditional low-word addition wraps | at most $\Delta/Q$ |

For $\Delta>0$, the total is at most $2k^{-6}+3k^{-3}$.
Any boundary at a multiple of $Q$ contributes no straddling interval.
These bounds hold for every setting of $X$. Over the batch they give
$E/N=O(k^{-2})$, using $s\le k$.

Here take $B$ to be the actual mismatch set. After the two binary
routines have returned to the same layout, place $X$ first, then the
target words in batch order, then all other fields. This uses one layout
change. In this order, compute the $c_i$ once per $X$ row. At each
current address $y$, recover $w_i$ by subtracting the conditional
low offset. Its condition depends only on high bits, which that offset
fixes. Subtract $c_i\bmod M_i$ to recover $t_i$, then apply the
desired padded rotation directly. A scan across the target words and
their per-row constants does all these comparisons and additions in
$O(k)$ bit steps, including rewinds. The address counter and the key
for a marked slot also fit in $O(k)$ bits. This identifies $S(B)$
and gives the repair keys. Apply the repair rule and undo this last
layout. The resulting permutation is exact on every occupied padded
address. The inverse uses the same method with offsets $(-c_i)\bmod a_i$.

## 4. Batches, the CRT tree and the final bill

Consider at most $O(k/(1+\log k))$ target words of width
$O(1+\log k)$ with a shared external control set $X$ of at most
$(1-\delta)k$ bits for fixed $\delta>0$. Choose the batches so the
total target width plus guard width in a batch is at most $\delta k/2$.
For large $k$ each nonfinal greedily filled batch uses $\Omega_\delta(k)$
such bits, because the next word plus its guard has width $O(\log k)$.
The total sum of these widths over all targets is $O(k)$, so there are
$O(1)$ batches. Choose the guards from outside $X$ and the active
targets. Other targets may serve as guards since the exact batch
returns their values unchanged. At least $\delta k/2$ unused bits
can follow the rotating word, even when the high halves of active words
join the prefix. Thus the polynomial computations per prefix are absorbed
by volume. Use direct bit routing on a bounded initial range of $k$.

Each batch uses at most eight general bit-position permutations,
four packed field rotations and three sparse repairs. Each repair is
$O(V)$ since $E/N=O(k^{-2})$ or smaller. The per-depth time is
$O_\rho(V k^\rho(1+\log k))$, including polynomial preparation.
The stream areas and interchange workspace are reused serially.
Prefix arithmetic and all descriptors occupy only $\operatorname{poly}(k)$
cells, which is $O(V)$, so the bound is on visited space.

Use the prime selection of §5.1 with its axis width
$l=20\lceil\log_2 k\rceil$, but choose the odd primes from
$[x(1-k^{-6}),x]$ with $x=2^l$. The same prime-gap bound used
there supplies at least $k$ primes in this interval for all sufficiently
large $k$. In fact $k x^{0.6}=o(x/k^6)$, so the interval contains
$k$ disjoint windows, each containing one guaranteed prime.
Enumeration and trial division are still polynomial in $k$.
Take $\lfloor k/l\rfloor$ of these primes and append the power-of-two
axis of width $k\bmod l$ when needed. The moduli are pairwise
coprime and the product remains at least
$2^k(1-k^{-6})^{\lfloor k/l\rfloor}\ge 2^{k-1}$.

For the CRT tree, let $P_i=\prod_{j<i}a_j$ and
$\mu_i=P_i^{-1}\bmod a_i$. At a depth of the tree from §5.2,
each right-child axis $i$ receives the rotation
$\mu_i\sum_{j\text{ in its left child}}P_j t_j\bmod a_i$.
The current left-child digits determine their original digits
$t_j$ by triangular decoding. If that left address is invalid,
use zero rotation as in the source. The target rotation fixes its
own invalid values. The source's arithmetic takes polynomial time
for a given control assignment. The union of left-child fields
has width at most $k/2+O(\log k)$ since all but at most one axis
have equal width. The number of right-child targets is
$O(k/(1+\log k))$, and every modulus meets the hypothesis of §3.
Use the batch at each of the $O(1+\log k)$ depths. Inverting the
depth order and the offsets gives the inverse exact address map.
This proves the stated time and space bounds.

## Reproduce

From the repository root using Python 3.12, standard library only:

~~~sh
python3.12 -B scripts/research_package.py --package research/batched-crt-address-rotations
python3.12 -B scripts/check_research_commit.py --package research/batched-crt-address-rotations --check-source-history
python3.12 -I -B -W error research/batched-crt-address-rotations/verify.py
python3.12 -I -B -O -W error research/batched-crt-address-rotations/verify.py
python3.12 -I -B -W error research/batched-crt-address-rotations/verify_fourier.py
python3.12 -I -B -O -W error research/batched-crt-address-rotations/verify_fourier.py
~~~

The checker enumerates small packed rotations, computes exact
disagreement and checks the repairs on every address in its finite
domains. The replay checks 86,016 guarded endpoints, 102,068 single
padded-word endpoints and 81,920 CRT stage endpoints in both directions.
It checks carry spill into a neighboring data word, a coarse partition
cut, preservation of occupied invalid slots and rejection of an omitted
repair slot. The Fourier replay checks all 5,460 bit-reversed Fourier
entries through size 64 in exact cyclotomic arithmetic. Its numerical
four-fiber replay checks the forward circuit on 232 positions across
eight axis lengths and rejects a frequency-table indexing fault.
The time and visited-space claims use the written tape argument.
A literal transition-table execution, fixed-point multiplier replay
and independent human or formal proof-kernel review remain open.

## Open next questions

- Reduce the bit-position permutations between adjacent depths. Try
  a shared guard placement across two depths and count each transfer.
  The general position-permutation call accounts for the logarithmic
  factor in the new per-depth bound.
- Reduce the internal gathering cost of the selected-bit Walsh layers.
  Start with an equal-width four-axis group and arrange several
  consecutive sets of selected bits in contiguous slots. A cost proof
  must still generate the phase streams in that layout and price all
  movement in Lemma 4.1.

## Sources and credit

This contribution was produced by Nick Petalas. Tekalign's earlier
encoded CRT converter supplies the related physical-layout question.
Its router handles a different layout. The November 24 paper supplies
the current tree, the interchange and position-permutation primitives,
the chirp and amplification proof, and the prime-gap input. The packed
rotations, repairs and fixed-pair Fourier layout are the
contribution here. New work is Apache-2.0.
[PR #4024](https://github.com/CrocSwap/integer-mult-bounds/pull/4024) ·
[PR #8102](https://github.com/CrocSwap/integer-mult-bounds/pull/8102) ·
[Advance claim](https://github.com/CrocSwap/integer-mult-bounds/discussions/1166#discussioncomment-20063153).

The mathematical reference is *The logarithmic exponent of integer
multiplication on tapes*, November 24, 2026, release
`92b516ef8e2abf66c3db7aa31438d3010bc7956f`, §§2–5.
The PDF SHA-256 is
`238c2cb21352a0fa6aeb2d694fa9a8cae5fae8f0186897222f1c6b911f69daff`.
The finite replay has no external inputs or downloads. The pinned
TeX sections make the signs and conjugations explicit.
[Pinned paper](https://raw.githubusercontent.com/openai/math/92b516ef8e2abf66c3db7aa31438d3010bc7956f/preprints/The-logarithmic-exponent-of-integer-multiplication-on-tapes-November-24-2026/paper.pdf) ·
[Maintainer checkpoint](https://github.com/CrocSwap/integer-mult-bounds/blob/80ed882d2a2352529f5be06672459cedf856c1eb/docs/research/pr-intake-checkpoint.json).
[Address-permutation source](https://github.com/openai/math/blob/92b516ef8e2abf66c3db7aa31438d3010bc7956f/preprints/The-logarithmic-exponent-of-integer-multiplication-on-tapes-November-24-2026/build/permutations.tex) ·
[CRT and short-Fourier source](https://github.com/openai/math/blob/92b516ef8e2abf66c3db7aa31438d3010bc7956f/preprints/The-logarithmic-exponent-of-integer-multiplication-on-tapes-November-24-2026/build/integers.tex) ·
[Scope update](https://github.com/CrocSwap/integer-mult-bounds/discussions/1166#discussioncomment-20063332).
