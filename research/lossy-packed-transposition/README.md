# A tape lower bound for lossy packed transposition

**Scoped conditional lower bound.** Assume variable-count Weak ETH. Fix a
deterministic multitape machine and a constant $0<\gamma\le 1/2$. There are
constants $c,C>0$ and $N_0$ such that the following holds for every $N\ge
N_0$ and every simple $d$-regular bipartite mask on $N$ rows and $N$ columns,
where $C N/\log_2 N\le d\le N$.

Pack the $m=Nd$ independent fair input bits in row order, in increasing
column order within each row. The target output on a separate tape packs
the same bits in column order, in increasing row order within each column.
Suppose the machine halts with a binary string of length $m$ by a common
deadline $T$ on every input. The expected Hamming distance of its output
from the target, divided by $m$, is at most $1/2-\gamma$. Then
$T\ge c m\sqrt{\log_2 N}$. The constants are uniform over the mask and fixed
auxiliary data, including the initial head positions and interval origins.
The dense square case takes $d=N$.

The proof extracts positions where the machine has a fixed advantage.
Input XOR masks make that advantage available for every value of those
positions, even when the other inputs are fixed. A fixed number of calls
amplifies the reliable outputs. The price comparison then uses only those
positions, at their original packed addresses. It allows dependent errors
and gives zero new $\kappa$ credit.

## Proof

Write $E$ for the packed regular mask and $L=\log_2 N$. All logarithms in the
entropy calculations are base two. The proof uses the placement and
paired-terminal entropy lemmas from the
[November 24 lower-bound section](https://github.com/openai/math/blob/92b516ef8e2abf66c3db7aa31438d3010bc7956f/preprints/The-logarithmic-exponent-of-integer-multiplication-on-tapes-November-24-2026/build/lower.tex)
and the packed input and output blocking from
[#8109](https://github.com/CrocSwap/integer-mult-bounds/pull/8109).

### Exact lower bound on a subset of positions

Fix $0<\alpha\le1$ and any subset $F\subseteq E$ of size $s\ge\alpha m$.
Keep every input bit outside $F$ fixed. Keep the full packed input and
output intervals of length $m$. A successful run by deadline $U$ needs
to reproduce just the $s$ output bits on $F$. If success holds on at least
a $2^{-s/8}$ fraction of the $2^s$ inputs in this slice, then
$U=\Omega(m\sqrt L)$, uniformly over $F$ and the fixed bits, for
$d\ge C_\alpha N/L$ with $C_\alpha$ sufficiently large.

To prove this, assume $U\le\epsilon m\sqrt L$ for a constant
$\epsilon>0$. Take blocks of $b=d\lfloor\epsilon\sqrt L\rfloor$ cells
and epochs of at most $b$ steps. Eventually $b\ge
\epsilon d\sqrt L/2$, so there are at most $1+2N$ epochs. In the
most frequent coarse head record on the successful inputs, the uniform
law $W$ of the retained $s$-bit strings has entropy at least
$7s/8-O_{\mathcal M}(N)$. Each head changes its block index by at most
one in an epoch, so the number of records is at most
$3^{h(1+2N)}$ for $h$ heads.

Use the fixed record to build the rational epoch network. Each epoch
vertex connects to the prior and next visits to each block in reach,
and to the adjacent epochs for the control state and head offsets. Its
table checks a legal local run, including the block indices at its
boundaries. The block grids align with the packed interval starts.
Binary gather and split trees attach distinct row and column terminals,
with each leaf representing one full $d$-bit segment. The final partial
block carries only its actual segments plus fixed or discarded cells.
Each epoch touches at most three blocks per head, and the trees have
linear size in their number of leaves. The graph therefore has bounded
degree, $O_{\mathcal M}(N)$ vertices and bundle widths
$O_{\mathcal M}(b)$, as in #8109. Its output for each retained input has
nonzero weight on the deterministic run's output. Row pins encode
only the bits on $F$ and insert the fixed bits when populating the
input segments. They also expose the pinned bits at the row terminals.
Each column terminal exposes the matching output bits and contracts
the other output indices against the all-ones functional. Thus the
paired-terminal entropy lemma applies to exactly $s$ pairs.

Pad the graph to $P$ vertices as in the placement lemma. Then
$2N\le P=O_{\mathcal M}(N)$, and the supply price $S$ is
$O_{\mathcal M}(bP/\sqrt{\log_2 P})=O_{\mathcal M}(\epsilon m)$.
Let $g(t)$ be the average distance from a uniform vertex to terminal
$t$, and $\mu$ the average of $g$ over the graph. The placement gives
$|\mu-1|=O_{\mathcal M}(1/\log_2 P)$ and variance
$O_{\mathcal M}(1/\log_2 P)$ for each distance-to-a-point function and
for $g$. For each column terminal $t$, the rows of its selected edges
are distinct, so their summed squared deviations from $g(t)$ are at
most the sum over all $P$ vertices. Summing over the $N$ columns and
dividing by $s$ costs at most $O_{\mathcal M}(NP/(s\log_2 P))$.
For the deviations of $g(t)$ from $\mu$, each column has multiplicity
at most $d$. Its squared term, summed over the selected edges and
divided by $s$, is at most $O_{\mathcal M}(dP/(s\log_2 P))$.
It follows that
```math
\mathbb E_{(a,t)\in F}|\operatorname{dist}(a,t)-1|
\le O_{\mathcal M}\left(\sqrt{\frac{N}{\alpha d L}}
                         +\frac{1}{\sqrt{\alpha L}}\right).
```
This estimate uses the actual selected edges, with no regularity
requirement on $F$.

The conditional entropy weights of the $s$ pairs sum to $H(W)$ and
each is at most one. The left side of the price inequality is therefore
at least $H(W)$ minus $s$ times the mean distance error. The entropy
$h_i$ of each row pin is at most its number of selected positions, so
$\sum_i h_i\le s$ and $\sum_i h_i^2\le ds$. The pin price is at most
$s/\sqrt{2}+O_{\mathcal M}(\sqrt{Pds/\log_2 P})$ by the central-cost
estimate. The error term divided by $s$ is
$O_{\mathcal M}(1/\sqrt{\alpha L})$. Combining the prices gives
```math
\frac78-\frac1{\sqrt2}
\le O_{\mathcal M}\left(\frac{\epsilon}{\alpha}
          +\sqrt{\frac{N}{\alpha d L}}+
           \frac{1}{\sqrt{\alpha L}}+\frac Ns\right).
```
Choose $\epsilon$ small enough for the first term and $C_\alpha$ large
enough for the second. The remaining terms tend to zero uniformly.
The left side is positive, which proves the exact lower bound on $F$.

### From average bit accuracy to exact success on the subset

Let $p_e$ be the error probability at edge $e$ for independent fair input
bits. Set $F=\{e:p_e\le 1/2-\gamma/2\}$. If $r=|F|/m$, the mean
advantage is at most $r/2+(1-r)\gamma/2$. Since it is at least $\gamma$,
$r\ge\gamma/(1-\gamma)\ge\gamma$. Use $\alpha=\gamma$ in the subset lower
bound.

Fix any input $x$ in the slice with all other bits zero. For a uniformly
random $m$-bit mask $q$, call the approximate machine on $x\oplus q$.
Undo the mask at the output using $q$ in column order. At each edge the
result now errs against the corresponding bit of $x$ with probability
exactly $p_e$, since $x\oplus q$ is uniform on the full input cube.
Take $k$ independent masks, for a fixed odd $k\ge256/\gamma^2$, and
return the bitwise majority. For an edge in $F$, an error count of
at least $k/2$ exceeds its mean by at least $k\gamma/2$. Its variance is
at most $k/4$ by independence across calls. Chebyshev's inequality
bounds the majority error by $1/(k\gamma^2)\le1/256$ at each such edge.
The expected number of errors on $F$ is at most $s/256$. By Markov's
inequality, with probability at least $1/2$ it is at most $s/128$.
This step needs no independence across edges.

Average over uniform $x$ in the slice. One fixed tuple of masks gives
at most $s/128$ errors on $F$ for at least half of that slice. For this
tuple, the possible error patterns on those inputs number at most
$2^{s H_2(1/128)}$, where $H_2$ is binary entropy. Indeed, each string
in that Hamming ball has probability at least $2^{-s H_2(1/128)}$
under independent Bernoulli-$1/128$ bits. The estimate
$-\ln(1-u)\le u/(1-u)$ gives $H_2(1/128)\le9/128$.
One fixed correction pattern on $F$ therefore succeeds exactly on
at least a $2^{-1-9s/128}$ fraction of the slice. This is at least
$2^{-s/8}$ for $s\ge19$. Store the pattern in the output order with
zeros in its other positions.

### Tape cost of the reduction

For fixed $\gamma$ the wrapper is one fixed deterministic machine.
It has a separate set of tapes for each of the $k$ calls and runs
them serially. Fixed auxiliary tapes hold the chosen masks in both
packing orders and the correction in output order. A sequential scan
writes each masked input. Another scan reads each output and undoes
its mask. A synchronized scan takes the majority and applies the
correction. The row-to-column permutation of a mask is never computed
on the clock. Both orders are fixed auxiliary data, which the subset
lower bound permits. Their contents are independent of the varying $x$.

For general original head starts, each input or output left boundary
lies within $T+m$ cells of the corresponding initial head. If the
input head starts more than $T$ cells from its interval, the output
is independent of the input. If the separate output head starts more
than $T$ cells from its interval, the output stays fixed. Either case
gives mean error $1/2$. Fixed direction and length instructions move
a simulated head between its origin and the interval boundary in
$O(T+m)$ steps. Input setup rewinds the write scan and follows the
reverse instructions before the call. During the call a fresh tape
logs the output head's moves, one symbol per step. After it halts,
reverse that head's moves in $O(T)$ steps and follow the fixed
instructions to read the output. All streams can use end markers and
a constant alphabet. The wrapper thus has deadline $O_\gamma(T+m)$.
Since the subset lower bound is uniform over fixed auxiliary data,
it applies to this wrapper. Absorbing the linear term yields
$T=\Omega_\gamma(m\sqrt L)$ as claimed, with the machine held fixed.

The result also holds with the same common deadline for a machine
using independent random bits, if the mean error averages over the bits
as well as the uniform input. One complete random tape has at most
the joint mean error. It becomes fixed auxiliary data for the
deterministic machine that reads one fresh bit whenever requested.

With input and output heads initially at their respective interval starts,
the same lower bound applies to the mean running time, averaged over uniform
inputs and any coins. If that mean is $\overline T$, stop each simulation
after $\lceil2\overline T/\gamma\rceil$ steps using a unary clock on a fixed
auxiliary tape. A timeout returns the all-zero packed output. By Markov's
inequality the clipped machine loses at most $\gamma/2$ in mean advantage.
It copies a completed output or writes zeros in time
$O(\overline T/\gamma+m)$, including the return to the output interval start.
Apply the deadline result with advantage $\gamma/2$.

## Reproduction

Run from the repository root with CPython 3.12 and the standard library.

```sh
python3.12 -IB scripts/research_package.py --package research/lossy-packed-transposition
python3.12 -B scripts/check_research_commit.py --package research/lossy-packed-transposition --check-source-history
python3.12 -W error -IB research/lossy-packed-transposition/verify.py
python3.12 -W error -IOB research/lossy-packed-transposition/verify.py
```

The finite replay checks exact XOR error laws on a sparse fixture with
correlated and systematically wrong positions, majority and correction
controls, Hamming-volume inequalities, and the irregular-subset distance
estimates. The all-size claim is the written proof. Independent human
and formal proof-kernel review are unclaimed. The result concerns
transposition on uniform inputs. It leaves open smaller degrees, vanishing
advantage, and a reduction from lossy integer multiplication.

## Open next questions

- Can the same bound hold for $d=o(N/\log N)$ on a family of regular masks?
  Test whether joint neighborhood structure improves the selected-edge
  distance estimate. The current proof pays the full density loss in the
  one-sided variance bound.
- Does a comparable bound hold for mean Hamming error in a full integer
  product? Trace error propagation through the extraction and carry
  stages in the Harvey and van der Hoeven transposition reduction. The
  present proof amplifies an XOR-equivariant target, so it does not give
  that transfer.

## Sources and credit

The November 24 source at `92b516ef8e2abf66c3db7aa31438d3010bc7956f`
supplies the placement and entropy lemmas. The SHA-256 of
`lower.tex` is `d15df31d1f91eaca9b00539b5a5fc33cb26563bd98aa9f3737791c8593269c20`.
The exact predecessor [packed-mask proof](https://github.com/CrocSwap/integer-mult-bounds/blob/dbe9a67f709e36734886ed1ba15a226ec096a22c/research/packed-masked-transposition/README.md)
is at `dbe9a67f709e36734886ed1ba15a226ec096a22c`, with README SHA-256
`81dff72b0c837f5e29e8ceb98f0b4a74cf83bd3c7853f60190ba3412a387fb10`.
McGluut's [Discussion #2009](https://github.com/CrocSwap/integer-mult-bounds/discussions/2009)
distinguishes the earlier charged address-layout obstruction from
a tape-time lower bound. The lossy extension was produced by Nick Petalas.
Apache-2.0.
