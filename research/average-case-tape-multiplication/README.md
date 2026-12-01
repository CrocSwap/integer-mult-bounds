# Lower bound for multiplication on a sparse set of inputs

Assume variable-count Weak ETH. Fix $0<\eta<1$ and a fixed deterministic or
randomized multitape machine $A$. Let $U,V$ be independent uniform unsigned
$m$-bit operands, including leading zeros. If by time $T$ the machine halts
with the exact $2m$-bit product with probability at least
$2^{-\lceil 2^{(\log_2 m)^\eta}\rceil}$ over $U,V$ and its fair coins, then
$T=\Omega_{A,\eta}(m\sqrt{\log m})$ at every sufficiently large $m$.
The bound also holds when the required output consists of the lowest
$\ell$ bits for any prescribed $cm\le\ell\le2m$ and fixed $c>0$. The
threshold and constant are uniform over the deadlines and output widths,
with possible dependence on $c$.
The machine has a fixed finite alphabet and tape count, with at most one
independent fair bit per transition and prescribed input and output regions.
The proof uses the November 24 upper theorem for short exact arithmetic. For
$0<\eta<1/2$ the classical $O(m\log m)$ multiplier suffices instead.

The guarantee allows arbitrary errors and nontermination outside the
success event. In particular it covers success probabilities
$1/2$, $1/m^{100}$, and $2^{-\lceil 2^{\sqrt{\log_2 m}}\rceil}$. Its
conclusion is at the square-root logarithmic scale. With success
guaranteed at all sufficiently large widths, a recursive variant reaches
$2^{-\lceil m^\alpha\rceil}$ for a fixed $\alpha>0$ and rules out
$T_m=o(m\sqrt{\log m})$.

## Proof

Write $R=2^m$. The proof uses the partial-transposition theorem from the
[November 24 tape-multiplication paper][lower]. On a fixed deterministic
multitape machine, a deadline that correctly transposes a
$2^{-\rho N^2}$ fraction of binary $N\times N$ matrices takes
$\Omega(N^2\sqrt{\log N})$ steps, for any fixed
$0<\rho<1-1/\sqrt2$, under variable-count Weak ETH. Its constants are uniform
over auxiliary data fixed independently of the matrix. The new step is to
turn an arbitrary success set for multiplication into such a transposer.

### 1. Three queries with uniform marginals

Suppose $A$ succeeds by its deadline with probability $p\ge 2^{-h}$ on the
uniform pair, where $h$ is a nonnegative integer. Given a target $(a,b)$,
choose independent uniform masks $r,s$ modulo $R$. For any odd positive
integer $t$ form
$$
u_t=(a+tr)\bmod R,\qquad v_t=(b+ts)\bmod R .
$$
Because $t$ is a unit modulo $R$, $(u_t,v_t)$ is uniform on the $R^2$ pairs
for each fixed $t$ and target. Put
$c_t=\lfloor(a+tr)/R\rfloor$ and $d_t=\lfloor(b+ts)/R\rfloor$. Each
is at most $t$. If the query returns the correct full product, the lifted
value is
$$
u_tv_t+R(c_tv_t+d_tu_t)+R^2c_td_t=(a+tr)(b+ts)=F(t).
$$
Choose three nodes independently and uniformly from the $q=2^{h+2}$
positive odd integers below $2q$. Use fresh oracle coins on each query.
After conditioning on the masks, let $w_t\in[0,1]$ be the success
probability of $A$ at node $t$ and set $f=q^{-1}\sum_t w_t$.
For any successful first node, excluding that node removes at most $1/q$
of the success probability of the second. Excluding the first two removes
at most $2/q$ for the third. The probability of three distinct successful
nodes, conditional on the masks, is therefore at least
$$
f(f-1/q)_+(f-2/q)_+\ \ge\ (f-2/q)_+^3,
\qquad x_+=\max(x,0).
$$
Averaging, the uniform marginal gives $\mathbb E f=p$. Jensen's inequality
gives probability at least $(p-2/q)_+^3\ge 2^{-3(h+1)}$ of three distinct
successful returns, for every target. Thus the argument counts correlated
queries through their conditional probabilities. The three input pairs
can share all their masks.

Sort the three nodes as $t_1<t_2<t_3$, and write $Z_i$ for the lifted
returns. Recover the constant coefficient with one exact division:
$$
\begin{aligned}
\Delta &= (t_2-t_1)(t_3-t_1)(t_3-t_2),\\
\Delta F(0) &= t_2t_3(t_3-t_2)Z_1-t_1t_3(t_3-t_1)Z_2
                  +t_1t_2(t_2-t_1)Z_3.
\end{aligned}
$$
This is Lagrange interpolation over the rationals on three distinct
integer nodes. It returns $F(0)=ab$ on the specified event. The wrapper
rejects duplicate nodes, missed deadlines, malformed returns, nonexact
division and answers outside $[0,R^2)$.

### 2. The cost on sequential tapes

Set $k$ to a fixed constant times $h+2$, large enough to hold each node,
wrap count, interpolation weight and $\Delta$. The long words have
$O(m+k)$ bits. Write $M_*(k)$ for the time of a fixed exact multiplier
on $O(k)$-bit words. Take $k=o(m)$. A long word times a short word costs
$O((1+m/k)M_*(k))$ with radix $B=2^k$. Read the long word low block first,
multiply each block by the short word, add the carry in $O(k)$ steps,
emit the low block and retain the high block. The carry stays below the
short factor so it fits in one block. Signs can be handled separately.
A fixed number of full scans put the words in the required order.

For the division, precompute $C=\lfloor B^2/\Delta\rfloor$ by ordinary
bit division in $O(k^2)$ steps. Process the magnitude of the numerator
high block first. With remainder $r'<\Delta$ and next digit $e<B$, set
$X=r'B+e<\Delta B\le B^2$. The digit estimate
$\lfloor XC/B^2\rfloor$ is the exact quotient digit or one less, since
$0\le X/\Delta-XC/B^2<1$. Compute the residual with one short product.
Increment the digit and subtract $\Delta$ if the residual is at least
$\Delta$. The final remainder determines exactness. This uses short
multipliers on at most $O(k)$ bits and an $O(k)$-step scan per digit.
The fixed tapes for the short multiplier can be rewound and cleared
over their visited intervals for at most a constant times the charged
call time. Boundary marks on an extra track locate these intervals.
The long input and output streams keep their head positions
during that call. These steps give
$$
O\!\left(T + m + k^2 + (1+m/k)M_*(k)\right)
$$
for one recovery attempt. Each node needs only $h+2$ random bits to
select its index among the odd integers. The bill covers arbitrary
returns from $A$. Halting times and the claimed answer format are checked by a
sequential clock and one scan of the output region.

Choose $h=\lceil 2^{(\log_2 m)^\eta}\rceil$. Then $k=m^{o(1)}$ and the
quadratic setup is $o(m)$. The [November 24 upper theorem][upper] gives
$M_*(k)=O_\epsilon(k(1+\log k)^{1/2+\epsilon})$ for any fixed
$\epsilon>0$. Pick $\epsilon$ such that
$\eta(1/2+\epsilon)<1/2$. The wrapper cost excluding $O(T)$ is
$o(m\sqrt{\log m})$. For $\eta<1/2$, use the
[classical $O(k\log k)$ upper bound][nlogn] and get the same little-oh
estimate without the November upper theorem.

### 3. From recovery probability to the tape lower bound

Take $N=\lfloor\sqrt m\rfloor$. The [Harvey and van der Hoeven
reduction][hvh], Corollaries 6.2 and 6.3, uses at most a fixed $Q$ calls
to its supplied exact $m$-bit multiplier and
$O(m(1+\log\log(2m)))$ other steps. In its proof, Proposition 5.2 uses up
to two applications of Theorem 4.1. Each application has three
packed convolution stages (Proposition 3.8 and Proposition 3.1).
Their packed products split into a bounded number of $m$-bit products
by Lemma 3.2, including the final padding factor in Corollary 6.2. The
small arithmetic and inner transpositions use the separate fixed
algorithms in Proposition 6.1. The conclusion uses calls at the specified
$m$, with no comparison of the running time at different operand widths.

Substitute the recovery attempt for each of the at most $Q$ calls,
using independent coins each time. For every fixed matrix, along its
correct execution path, every next product is correct with conditional
probability at least $2^{-3(h+1)}$. Its transpose is therefore returned
correctly by the budgeted deadline with probability at least
$2^{-3Q(h+1)}$. For a failed attempt, the transposer may stop. A global
clock can truncate other incorrect paths at the same deadline.

A fixed deterministic machine can simulate this transposer with a
read-only coin tape and unary clocks supplied as auxiliary data. Provide
a separate segment for the masks and nodes and a separate block of $T$
coin cells per oracle call. Consume a coin cell per simulated step and
skip to the next block at return. Each block costs $O(T)$ steps to read
or skip. The global clock uses one cell per step. The coin bits can be
drawn in advance, independently across the fixed segments. This
implements a single fixed simulator. The tapes holding $m,h,T$ and the
clock delimiters are initialized independently of the matrix.

Average over matrices and over the finite coin tape. Some fixed coin
tape gives at least a $2^{-3Q(h+1)}$ fraction of correct transposes by the
deadline. Its bits and the clocks are auxiliary data for the
partial-transposition theorem. Since $h=o(m)$ and $N^2=\Theta(m)$, that
fraction is at least $2^{-\rho N^2}$ for any fixed admissible $\rho$
once $m$ is large. The theorem forces a deadline
$\Omega(m\sqrt{\log m})$. The simulator's deadline is at most
$C_0 T+o(m\sqrt{\log m})$, including the other transposition steps.
Subtract the smaller term to obtain the claimed lower bound for $T$.

As a consequence, if a fixed randomized machine has eventual correctness
probability bounded below by a positive constant on uniform pairs, its
mean running time on that distribution is $\Omega(m\sqrt{\log m})$.
For finite mean $\mu$ and a correctness lower bound $p_0$, the deadline
$2\mu/p_0$ retains at least $p_0/2$ correct returns by Markov's inequality.

## Returning only the low bits

Suppose $A$ returns the lowest $\ell$ bits with the same success probability,
where $cm\le\ell\le2m$ for a fixed $c>0$. Read its result and perform the lift
and the linear combination for the numerator modulo $2^\ell$. For three
correct oracle residues on distinct nodes the computed numerator residue
is $\Delta ab\bmod 2^\ell$. The odd nodes still create the same uniform
query marginals, with the same distinct-success probability.

Take a target pair of words of at most $w=\lfloor\ell/4\rfloor$ bits, padded
to $m$ bits before masking. The node bound $t<2^{h+3}$ gives
$\Delta<2^{3(h+3)}$. Since $h=o(m)$ and $\ell\ge cm$, for large $m$ we have
$3(h+3)+2w\le\ell$. Thus $0\le\Delta ab<2^\ell$. Its canonical residue
is the integer numerator itself, even when $\Delta$ is even. The same
exact division by $\Delta$ recovers the full product of the two short targets.
Reduction modulo $2^\ell$ only truncates a binary word and costs $O(m)$.

Split each arbitrary $m$-bit target into $w$-bit chunks. Since $c$ is fixed,
there are at most a constant $K_c$ chunk-pair products. Apply the recovery
attempt to each pair with fresh coins, then shift and add their full
returns. The complete recovery succeeds with probability at least
$2^{-3K_c(h+1)}$ for every target. Its time still has the bound in Section 2
with a constant depending on $c$. Section 3 applies with the new success
exponent, which is still $o(m)$ after the bounded number of transpose calls.

## Smaller success probabilities across all widths

There is an absolute $\alpha>0$ with the following consequence under
variable-count Weak ETH. Suppose a fixed machine has deadlines $T_m$ with
success probability at least $2^{-\lceil m^\alpha\rceil}$ on uniform pairs
at every sufficiently large $m$. Then $T_m$ cannot be
$o(m\sqrt{\log m})$. This result uses the classical $O(k\log k)$ multiplier
at the bottom of a recursion. It needs the success guarantee at smaller
widths as well as at the target width, and gives an infinitely-often time
lower bound.

For the proof, suppose that $T_m=o(m\sqrt{\log m})$. At each recovery
width $u$, set $h=\lceil u^\alpha\rceil$ and choose $k=c_1(h+2)$ as in
Section 2. Route every short product through the same three-query
recovery procedure at width $f=c_2k$, with zero padding to that width.
Use the next width $f$ for every short product of this node. Stop the
recursion once the width is at most $B_0=\lceil(\log_2 m)^2\rceil$,
where $m$ is the root width, and use the classical exact multiplier in
that case. The exact reciprocal in Section 2 is still prepared by bit
division. The number $J(u)$ of short products at a node is at most
$C(1+u/k)$. There is an absolute constant $D>1$ so that $J(u)f\le Du$
for $k\le u$. Except at the base, the local work is
$O(T_u+u+k^2)=O(T_u+u)$ when $\alpha<1/2$ and $u$ is sufficiently large.

Here is a fixed-tape implementation of the recursion. Keep a stack on
each of a fixed number of operand, result and scratch tapes, with frame
delimiters. For a long-by-short multiply or division, make a disposable
copy of the long input once in the order needed for the digit scan.
Read and remove one block at a time at the top of its stack. Build the
output on a separate stack whose head stays at the current end.
Discarding a block and writing an output block cost $O(k)$.
Retain the short operands, remainder and carry in $O(k)$-bit records.
Park the other heads at their frame ends once at the start of the scan.
A short call therefore pushes its frame at the current heads, and after
popping it the parent can continue its scan. A fixed transfer tape
carries the short operands across the push and the answer across the pop.
Empty it before the next call. Every suspended long word that will
be read again has an intact copy on a parked tape. There are only a
fixed number of live words per frame and a fixed number of full scans
per node. Erase each frame's local intervals on return. Its children
already erased theirs. The oracle and the classical multiplier have
dedicated tapes that are cleared after use. The width and deadline
records for the successive levels can be supplied as auxiliary data
on one sequential tape, read one record forward or backward at a push
or pop. Build a unary timer in $O(T_u+\log u)$ time from the binary
deadline. Read its digits most significant first. Double the current
unary length by two copies and append one mark when the digit is one.
The sum of the binary prefix values is at most $2T_u$. The fixed loop
bounds and register widths apply on incorrect paths.
Reject a zero divisor or a short result outside the range required by
the next digit step. One controller runs all frames and charges each
local operation once.

Let $S(u)$ bound the recovery time and let $2^{-H(u)}$ be a lower bound
on success for every target at width $u$, with the root's $B_0$ fixed.
On a successful local three-query event, all short products can be
required to succeed with independent fresh coins. Those products can
be adaptive. Conditional on previous correct returns and the local
coins, each short product starts from a fixed target, so the next
conditional success probability is at least $2^{-H(f)}$. To see
that this argument applies to short products needed before the oracle
calls, first fix the local masks, nodes and oracle coins on a
hypothetical path with exact short products. Then require all short
calls on that path to succeed. The local event on the hypothetical
path has probability at least $2^{-3(h+1)}$. It is independent of the
child coins. Assign the local masks, nodes and three oracle segments
to a frame when it is pushed. Copying and retaining those segments takes $O(u+T_u)$ per
frame. Keep the unread coin segment below its stack head so a child
frame can use that tape without moving or overwriting it.

The time and negative log success therefore satisfy
$$
\begin{aligned}
S(u)/u &\le C(1+T_u/u)+D S(f)/f,\\
H(u)/u &\le 3(h+1)/u+D H(f)/f.
\end{aligned}
$$
At the base, $S(u)/u=O(1+\log u)$ and $H(u)=0$. Choose $\alpha$ so small
that $2\alpha<D^{-4}$. For all sufficiently large $u$,
$\log_2 f\le 2\alpha\log_2 u$.

Write $L=\log_2 m$ and let $d$ be the number of nonbase levels. If the
last nonbase level exists then $(2\alpha)^{d-1}L>\log_2 B_0$.
Thus $D^d=O(L^\beta)$ with
$\beta=\log D/\log(1/(2\alpha))<1/4$. The sum of the normalized baseline
costs is $O(D^d)$ and the normalized base cost is
$O(D^d(1+\log B_0))$. Both are $o(\sqrt L)$. For the oracle costs,
let $\varepsilon_m=\sup_{u>B_0}T_u/(u\sqrt{\log_2 u})$, which tends to
zero. Their sum is at most a constant times
$$
\varepsilon_m\sqrt L\sum_{i=0}^{d-1}(D\sqrt{2\alpha})^i
   =o(\sqrt L).
$$
Hence $S(m)=o(m\sqrt{\log m})$. The normalized log success loss is
$O(D^d B_0^{\alpha-1})=o(1)$, so $H(m)=o(m)$. Using this recovery in the
same transposition reduction now gives a transposer with time
$o(m\sqrt{\log m})$ and success probability at least $2^{-QH(m)}$ on
each matrix. Fixing its bounded coin tape contradicts the
partial-transposition theorem as before. Each nonbase width is above
$B_0$, so all the oracle calls fall in the assumed success range once
$m$ is large.

For an oracle returning $\ell_u\ge cu$ low bits at width $u$, each
recovery at a nonbase width uses the chunk-pair procedure above. This
multiplies the local call count and the local success exponent by at
most $K_c$, and replaces $D$ by a larger constant depending on $c$.
Choose $\alpha$ smaller using that constant. The same recurrences
give the all-large-width result for truncated outputs.

## Replay and limits

From the repository root:

```sh
python3.12 -B scripts/research_package.py --package research/average-case-tape-multiplication
python3.12 -B scripts/check_research_commit.py --package research/average-case-tape-multiplication --check-source-history
python3.12 -I -B research/average-case-tape-multiplication/verify.py
python3.12 -I -O -B research/average-case-tape-multiplication/verify.py
```

The verifier checks 17,472 full-product and 4,608 truncated-product
recoveries, odd-node permutations, 6,642 weighted success vectors and
147,066 reciprocal-divider states. Its controls cover even nodes, omitted
wraps, duplicate nodes, nonexact division and a missing quotient-digit
correction. This is a finite arithmetic replay. The asymptotic time and
probability bounds are written proofs under Weak ETH. They allow arbitrary
successful subsets of the uniform input pairs.

## Open next questions

- Can the one-width theorem reach $2^{-m^\alpha}$ for a fixed
  $\alpha>0$? The recursive proof needs success at its shorter widths.
  A first step is to price a different interpolation scheme with
  polynomial-length nodes and no shorter oracle calls.
- Can a comparable uniform-input bound use $o(m)$ output bits? The
  current proof needs a constant number of chunk pairs. A first step is
  to replace the split into chunks by a direct reduction to a partial
  transposition of a matching bit volume.

## Sources

This contribution was produced by Nick Petalas. zxv's [PR #8102][pr]
identified the open endpoint and described the published worst-case
theorems in the repository's convention. Harvey and van der Hoeven
supply the exact-width transposition reduction. The partial-transposition
argument is the version at `92b516ef8e2abf66c3db7aa31438d3010bc7956f`,
with `build/lower.tex` Git blob `9c47838756d3b21e370a1ebc5de816c9de6cf6d6`.
[PR #8109][mask] studies a different lower-bound extension to packed regular
masks. It keeps the transposition problem as the output task.

[lower]: https://github.com/openai/math/blob/92b516ef8e2abf66c3db7aa31438d3010bc7956f/preprints/The-logarithmic-exponent-of-integer-multiplication-on-tapes-November-24-2026/build/lower.tex
[upper]: https://github.com/openai/math/blob/92b516ef8e2abf66c3db7aa31438d3010bc7956f/preprints/The-logarithmic-exponent-of-integer-multiplication-on-tapes-November-24-2026/build/intro.tex
[hvh]: https://www.texmacs.org/joris/transpose/transpose.pdf
[nlogn]: https://doi.org/10.4007/annals.2021.193.2.4
[pr]: https://github.com/CrocSwap/integer-mult-bounds/pull/8102
[mask]: https://github.com/CrocSwap/integer-mult-bounds/pull/8109
