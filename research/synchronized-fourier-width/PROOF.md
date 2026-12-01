# A width bound for synchronized short Fourier transforms

Let $N=2^k$ and let the padded axis sizes be $n_i=2^{\ell_i}$, with
$\sum_i \ell_i=k$. Axis $i$ has $a_i$ occupied values, with
$1\le a_i\le n_i$. Write $r_i=a_i/n_i$, $S=\prod_i a_i$, and
$$
U=\bigotimes_i \left(F_{a_i}\oplus I_{n_i-a_i}\right),
$$
where $F_a$ is the normalized complex DFT. The bound also holds for $U^*$.

A fixed unitary schedule can use coordinate permutations, diagonal phases and
mixing calls. Each call $j$ acts unitarily within disjoint groups of at most
$2^{s_j}$ coordinates and fixes the rest. Its active set $A_j$ is the union
of these groups. One selected-bit Walsh call on $s_j$ bits has this form.
A call on a packed subset may have $|A_j|<N$. Clean workspace is allowed and
its coordinates count in $|A_j|$ when touched. Idle coordinates can be
omitted from $A_j$. The schedule starts with the $N$ input coordinates
and zeros in any workspace, and reads the result on $N$ designated output
coordinates.

Define the normalized charge $Q=\sum_j (|A_j|/N)\sqrt{s_j}$. The bit charge
at record width $w$ is $NwQ$. For $1\le s_j\le B$, an exact schedule
satisfies
$$
\sum_j \frac{|A_j|}{N}s_j
    \ \ge\ E:=\sum_i r_i\log_2 a_i,
\qquad Q\ \ge\ \frac{E}{\sqrt B}. \tag{1}
$$
If the schedule's designated transfer is within $\epsilon$ of $U$ in
operator norm, the same bounds hold with $E$ replaced by
$E-1-2\epsilon k$. This perturbation statement concerns the unitary
schedule's transfer. A separate dependence bound below applies to pointwise
rounding of a fixed full-volume schedule.

## Proof of the packed-call bound

For each input basis vector $e_x$, keep the distribution of squared
coordinate moduli of its current unitary image. Use the Shannon entropy
of this distribution, averaged over the $N$ input basis vectors, as a
potential. It starts at zero. A permutation or a phase diagonal preserves
it. This is matrix entropy in the sense of Nir Ailon's Fourier lower bound,
normalized per input column. [Ailon, 2013](https://arxiv.org/abs/1305.4745)

Consider a group $G$ in one mixing call. In any column, the total mass
$m_G$ on $G$ is preserved. The entropy contribution of $G$ is the
sum of $-m_G\log_2 m_G$ and $m_G$ times the entropy of the normalized
distribution on $G$, with contribution zero if $m_G=0$. Its increase
is at most $m_G\log_2 |G|$, since the normalized entropy lies between
zero and $\log_2|G|$.

The $N$ live columns form an orthonormal set, including when they live
in a larger workspace. Therefore the sum of their masses at any one
coordinate is at most one. This follows by projecting that coordinate's
unit vector onto their span. Averaging over columns, the increase on $G$
is at most $|G|\log_2|G|/N$. Summing on disjoint groups bounds the call's
increase by $(|A_j|/N)s_j$. This argument uses the actual active volume
and places no restriction on how the groups are routed between calls.

At an exact return, each output column of $U$ has unit norm in the
designated outputs, so the other coordinates have zero mass. On axis $i$,
an occupied input has $a_i$ equal squared moduli and an unoccupied input
has one nonzero entry. Tensoring the columns adds their entropies.
Exactly $r_i$ of the input indices are occupied on axis $i$, even
when other axes are unoccupied. Thus the final average potential is $E$.
The second bound in (1) follows from $s_j\le\sqrt B\sqrt{s_j}$.

For the perturbation bound, let $u$ be one column of $U$ and $v$
the corresponding output column restricted to the designated outputs.
Here $\|u-v\|_2\le\epsilon$, $\|u\|_2=1$ and $\|v\|_2\le1$.
Coarsen the distribution of the complete output column by putting all
workspace mass in a single extra category. Its total variation distance
from the distribution $(|u|^2,0)$ is at most $2\epsilon$. Indeed, the
sum of absolute differences on the $N$ output coordinates is at most
$\|u-v\|_2(\|u\|_2+\|v\|_2)\le2\epsilon$. The workspace mass is at most
the same sum. A coupling of the two distributions can put matching mass
on the diagonal and has probability of disagreement equal to their total
variation distance $\delta$. Given one outcome and the indicator of
disagreement, there are at most $N$ possible other outcomes on
disagreement. The entropy chain rule bounds the difference by
$h_2(\delta)+\delta\log_2 N\le 1+2\epsilon k$, where $h_2$ is binary
entropy. Coarsening can only decrease entropy. Applying this argument
to every column gives the claimed bound.

## Application to the November 24 schedule

In the box of Equation (5.2), $S\ge N/2$, and
$\ell_{\max}:=\max_i\ell_i=O(\log k)$. Since
$1-r_i\le-\log_2 r_i$ and $\prod_i r_i\ge1/2$,
$$
E = \log_2 S-\sum_i(1-r_i)\log_2 a_i
  \ \ge\ k-1-\ell_{\max}. \tag{2}
$$
The argument uses the occupied padding contract, including every column
with any mixture of occupied and unoccupied axes.
[Equation (5.2) and Lemma 5.2, pinned manuscript](https://github.com/openai/math/blob/92b516ef8e2abf66c3db7aa31438d3010bc7956f/preprints/The-logarithmic-exponent-of-integer-multiplication-on-tapes-November-24-2026/build/integers.tex)

Lemma 5.2 designates at most one Walsh bit per block of axes. The number
of such blocks is at most the number $d$ of axes, and
$d=O(k/\log k)$. The same bound follows directly for any set of pairwise
coprime $a_i>1$ in this volume. Each has a different prime divisor, and
the $i$-th smallest of those divisors is at least $i+1$. Thus
$2^k\ge S\ge(d+1)!$. Keeping only the largest half of the factors gives
$k\ge(d/2)\log_2(d/2)$ for $d\ge2$. If $d>\sqrt{k}$, then
$\log_2(d/2)\ge \tfrac14\log_2 k$ for $k\ge16$, giving
$d\le 8k/\log_2 k$. The case $d\le\sqrt{k}$ also gives the asymptotic
bound.

Putting $B=O(k/\log k)$ into (1) and (2) gives
$$
Q=\Omega(\sqrt{k\log k}).
$$
The published exact schedule uses $O(\log k)$ full-volume rounds, each
with width $O(k/\log k)$. Its charge is $O(\sqrt{k\log k})$ in the same
model, so the order is sharp for these shapes and a cap admitting that
schedule. The upper bound counts the Walsh rounds alone.

At the multiplier's $k=\Theta(\log n)$ and $Nw=\Theta(n)$, the
declared charge of **one** padded transform is therefore
$\Omega(n\sqrt{\log n\,\log\log n})$. The bound gives permutations and
phases zero charge. It prices each mixing invocation separately and
grants it a square-root rate on its own active volume. The paper and
Jerry Chen's adaptive analysis supply upper bounds on actual calls.
A physical lower bound would require a separate argument.
[Adaptive composition and the outer layer count, #8103](https://github.com/CrocSwap/integer-mult-bounds/pull/8103)

More generally, if $Q\le C\sqrt k$ for a fixed $C\ge1$, the calls with
$s_j\le k/(16C^2)$ supply at most $k/4$ of the required weighted width
in (1). This follows by multiplying their square-root charge by
$\sqrt{k/(16C^2)}$. By (2), the remaining calls must supply
$\Omega(k)$ weighted width. Thus an endpoint schedule in this charge
model needs calls of width proportional to $k$, even when it packs
the calls on subsets. An implementation that shares work across
multiple logical calls would need a different charge.

## Full-volume round count with pointwise rounding

There is also a direct bound on the number of rounds in a fixed
permutation, pointwise and selected-bit schedule. A permutation or
pointwise operation gives each output at most one immediate input
coordinate. A Walsh round of width $s_j$ gives each output at most
$2^{s_j}$ immediate predecessors. This is a dependency statement even
when the individual computations are rounded or otherwise nonlinear.
The set $D$ of original input coordinates on which one fixed output
can depend therefore has size at most $2^{\sum_j s_j}$. Clean workspace
coordinates are independent of the inputs.

An output at a fully occupied address has $S$ nonzero target entries,
all of absolute value $1/\sqrt S$. For an exact schedule,
$\sum_j s_j\ge\log_2 S$. For the rounded case, take a unit vector $z$
supported on the missing occupied inputs and proportional to the
conjugate target row there. If there are $m>0$ such inputs, its target
output is $\sqrt{m/S}$. Suppose the allowed input format can round
$(1-\eta)z$ on that support to a vector $x$ within $\eta<1$ in
Euclidean norm. For uniform Euclidean output error at most $\epsilon$
on unit-ball inputs, test $x$ and $-x$, which agree on $D$. The
computed output coordinate is the same, so
$$
(1-\eta)\sqrt{m/S}-\eta\le |(Ux)_y|\le\epsilon.
$$
It follows that
$$
2^{\sum_j s_j}\ \ge\ S\left(1-\left(\frac{\epsilon+\eta}{1-\eta}\right)^2\right).
$$
The source's fixed-point format admits both signs of these unit-ball
inputs. If it has $b$ fractional bits per real component, rounding
coordinates independently gives $\eta\le 2^{k/2-b}$. With the source's
linear-in-$k$ precision chosen for exponentially small error, the
right-hand side is a constant fraction of $S$. Hence full-volume
rounds with $s_j=O(k/\log k)$ require $\Omega(\log k)$ rounds even
with pointwise rounding. This statement assumes the address and mixing
schedule is fixed independently of the data. It uses independence of
the full Fourier input, so a producer that passes only a restricted
family of inputs needs a different argument.
