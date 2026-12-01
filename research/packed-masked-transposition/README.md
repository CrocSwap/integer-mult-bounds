# A tape lower bound for packed regular masks

**Result.** Assume variable-count Weak ETH as in the November 24 preprint.
Fix a deterministic multitape machine and $0\le\rho<1-1/\sqrt2$.
There are constants $C,c>0$ and $N_0$ such that the following holds
for every $N\ge N_0$, every integer $C N/\log_2 N\le d\le N$, and
every simple $d$-regular bipartite mask on $N$ rows and $N$ columns.

Assign one arbitrary bit to each of the $m=Nd$ mask edges. The input
stores these bits consecutively in row order, with increasing column order
inside each row. The output interval on a separate tape stores the same
bits in column order, with increasing row order inside each column.
Other initial tape data, head positions, and interval origins are fixed
independently of the bits. If by a common deadline the machine has halted
with the correct packed output on at least a $2^{-\rho m}$ fraction
of the inputs, the deadline is at least $c m\sqrt{\log_2 N}$. The constants
are uniform over the mask and the fixed auxiliary data.

This is a scoped conditional lower bound. The degree can be
$o(N)$, for example $d=\lceil N/\sqrt{\log_2 N}\rceil$. Dense padding
uses $N^2$ cells and makes the fraction of inputs obeying the padding
$2^{-(N^2-m)}$, outside the dense theorem's success-density premise in
this example. The bound concerns the tape permutation of the actual
$m$ payload bits. It gives no new value of $\kappa$.

## Proof

Use the placement and paired-terminal entropy lemmas from
[The logarithmic exponent of integer multiplication on tapes, lower-bound section](https://github.com/openai/math/blob/92b516ef8e2abf66c3db7aa31438d3010bc7956f/preprints/The-logarithmic-exponent-of-integer-multiplication-on-tapes-November-24-2026/build/lower.tex).
The placement uses the [spectral consequence of variable-count Weak ETH](https://github.com/openai/math/blob/92b516ef8e2abf66c3db7aa31438d3010bc7956f/preprints/The-logarithmic-exponent-of-integer-multiplication-on-tapes-November-24-2026/build/graphs.tex).
Write $L=\log_2 N$ and $\Delta=1-\rho-1/\sqrt2>0$.

### Freeze trajectories on wider blocks

Suppose the deadline is $T\le \varepsilon m\sqrt L$ for a positive
constant $\varepsilon\le1$ to be fixed. Set
$k=\lfloor\varepsilon\sqrt L\rfloor$ and $b=kd$.
For all sufficiently large $N$, $1\le k\le N$ and
$k\ge\varepsilon\sqrt L/2$. Use tape blocks of $b$ cells and
at most $1+T/b\le1+2N$ epochs of at most $b$ steps, with one
epoch even for a zero deadline. Align the block grids on the two
designated tapes with the starts of the packed intervals. A full
interface block contains $k$ whole rows or columns. The final
interface block can contain fewer.

Record each head's block at epoch boundaries. A head can change its
recorded block by at most one in either direction. If the machine
has $h$ heads, at most $3^{h(1+2N)}$ records occur. Freeze halted
configurations as needed and retain the most frequent record among
the successful inputs. If $W$ is uniform on these retained inputs,
then
$$
H(W)\ge (1-\rho)m-h(1+2N)\log_2 3.
$$

For this record, make one rational tensor per epoch. It is the
indicator of a legal run over that epoch, with the prescribed start
and end blocks, the specified boundary head offsets and control
states, and the specified incoming and outgoing block contents.
Each head can visit only its starting block and its two neighbors.
Chain the contents of each block through successive epochs whose
neighborhoods include the block, and chain the state and head
offsets between successive epochs. Impose the original deadline
at the final boundary. Supply initial block contents at first use
and read final contents at last use. An untouched input block is
discarded after its row inputs have been supplied. An untouched output
block has its fixed initial contents.

Use a distinct row or column terminal for each of the $2N$ packed
strings. Concatenate the row terminals of an input block in a binary
tree before first use. Split a final output block into its column
terminals by a binary tree in the opposite direction. These trees
partition the occupied part of each block. Supply fixed auxiliary
cells in the unused suffix of the last input block and discard the
unused suffix of the last output block. An epoch has a bounded
number of incident bundles per head. A tree has degree at most three
and at most one internal vertex per leaf. Fixed initialization and
finalization add at most a bounded number of vertices per touched
block and per interface block. Thus the maximum bundle degree is
a machine constant $D$, there are $P_0=O_{\mathcal M}(N)$ vertices,
and every bundle uses at most $Db$ bits after increasing $D$ if
needed. The constant in the vertex bound is independent of
$\varepsilon$. Using one epoch vertex per $b$ steps while keeping
individual row and column terminals is what permits a smaller
degree threshold.

On every retained input, matching wire indices concatenate to a
legal run of the deterministic machine. There is at least one such
assignment, and all such assignments have the same correct packed
output. Hence each retained input produces a nonzero scalar multiple
of the basis vector for that output. All local indicator entries are
rational. Each row terminal can use its pinned $d$-bit row both as
the input and as an external copy. The matching external copy of each
edge bit is in its column terminal.

### Price the edges of the mask

Let $P$ be the least power of two at least $P_0$. Then
$2N\le P=O_{\mathcal M}(N)$. Apply the preprint's placement to
the graph with block parameter $b$. Write $\operatorname{dist}$
for its normalized metric and $U,V$ for independent uniform graph
vertices after padding. In this placement the supply price satisfies
$S=O_{\mathcal M}(bP/\sqrt{\log_2 P})$, the second moment of
$\operatorname{dist}(U,V)$ is one, and every real $1$-Lipschitz
function has variance $O_{\mathcal M}(1/\log_2 P)$ under $U$.

Define $g(t)=\mathbb E_U\operatorname{dist}(U,t)$ and
$\mu=\mathbb E_V g(V)$. The function $g$ is $1$-Lipschitz.
The conditional variance formula gives
$\operatorname{Var}(\operatorname{dist}(U,V))=O_{\mathcal M}(1/\log_2 P)$.
Since its second moment is one and its mean is nonnegative,
$|\mu-1|=O_{\mathcal M}(1/\log_2 P)$.

Draw a uniform mask edge $(a,t)$ between a row and a column terminal.
Conditional on $t$, its row is uniform over $d$ distinct vertices,
so the mean squared deviation of $\operatorname{dist}(a,t)$ from
$g(t)$ is at most $P/d$ times the variance for a uniform graph vertex.
The column marginal is uniform over $N$ terminals, so the mean squared
deviation of $g(t)$ from $\mu$ is at most $P/N$ times the variance
of $g(V)$. Cauchy–Schwarz and the triangle inequality give
$$
\mathbb E_{(a,t)}|\operatorname{dist}(a,t)-1|
\ \le\ O_{\mathcal M}\!\left(\sqrt{\frac{N}{d L}}+\frac1{\sqrt L}\right).
\tag{1}
$$
This step samples the actual mask edges. The product distribution over
all row–column pairs can give very different weight to those edges.

Order the $m$ edge bits of $W$ and assign each its conditional
entropy given the earlier bits. All weights belong to $[0,1]$ and
their sum is $H(W)$. The left side of the paired-terminal entropy
inequality is therefore at least $H(W)$ minus $m$ times (1).

For the right side, the only pins are the row strings. Their
entropies sum to at most $m$ and their squared entropies sum to at
most $Nd^2$. The central-cost estimate of the placement lemma
bounds their total price by
$$
m/\sqrt2+O_{\mathcal M}\bigl(d\sqrt{PN/\log_2 P}\bigr)
=m/\sqrt2+O_{\mathcal M}(m/\sqrt L).
$$
Finally $S\le C_1\varepsilon m$, where $C_1$ depends only on
the machine, by the vertex bound and $b\le\varepsilon d\sqrt L$.

Choose $\varepsilon$ so that $C_1\varepsilon\le\Delta/4$.
Choose $C$ so that the $\sqrt{N/(dL)}$ term of (1), including
its constant, is at most $\Delta/4$. For large enough $N$,
the remaining terms of order $m/\sqrt L$ and the record loss
of order $N$ together cost at most $\Delta m/4$, since
$d\ge C N/L$. The entropy inequality would imply
$\Delta m\le3\Delta m/4$. This proves the bound with
$c=\varepsilon$.

## Replay

Run from the repository root with CPython 3.12 and the standard library.

```sh
python3.12 -IB scripts/research_package.py --package research/packed-masked-transposition
python3.12 -IB scripts/check_research_commit.py --package research/packed-masked-transposition --check-source-history
python3.12 -W error -IB research/packed-masked-transposition/verify.py
```

The finite replay enumerates regular masks through side four and checks
block gather/split order, degree, and width, including partial final
blocks. It checks coarse head displacements and both masked variance
inequalities with exact arithmetic. A concentration fixture rejects
the estimate obtained by dropping the $P/d$ factor. The written
argument supplies the all-size conclusion. The replay does not
reprove Weak ETH's spectral consequence or the paired-terminal
entropy lemma.

## Open next questions

- Can degrees $d=o(N/\log N)$ retain the same bound on any broad
  class of masks? Check whether joint row and column neighborhoods
  permit a smaller distance error than the one-sided density estimate
  (1). The present $P/d$ estimate only uses the number of neighbors.
- Can the fixed-degree threshold be expressed through an ordered
  mask invariant? Test grouping consecutive row and column terminals
  and computing the resulting demand multiplicities. A proof would
  have to charge the wider endpoint bundles and control correlations
  between those groups.

## Sources and credit

The two cited preprint files are pinned at commit
`92b516ef8e2abf66c3db7aa31438d3010bc7956f`. Their SHA-256 digests
are `d15df31d1f91eaca9b00539b5a5fc33cb26563bd98aa9f3737791c8593269c20`
(`lower.tex`) and
`b196c7bdbf3d7e552b6fd800f8e5cb7b74d3ca9a7ad4e9e212626ffa01d22ef4`
(`graphs.tex`). The replay has no external file dependency.
The preprint supplies the placement, entropy lemma, and adaptive
blocking for dense transposition. [PR #8102](https://github.com/CrocSwap/integer-mult-bounds/pull/8102)
by zxv covers the preprint's full-product consequence.
[Discussion #2009](https://github.com/CrocSwap/integer-mult-bounds/discussions/2009)
by McGluut motivates the distinction between a macro charge and a
tape-time lower bound. The packed-mask extension was produced by
Nick Petalas. Apache-2.0.
