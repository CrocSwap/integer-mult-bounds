# Short odd-square axes for cyclic convolution

For every sufficiently large total address width $k$, there is a binary box with pairwise coprime odd-square axis orders, at least $3/4$ occupancy, and at most

$$
\frac{80}{19}\bigl(\log_2 k-\log_2\log_2 k\bigr)+O(1)
$$

bits in any axis field. The construction keeps both of Ali Romman's relative-deficit bands and uses two consecutive widths at most. The corresponding bound in #7849 was $O((\log k)^3)$. Selection and any existing tables of fixed polynomial cost in the padded axis size and the record precision now cost $\operatorname{poly}(k)$ when the precision is $O(k)$. [Odd-square predecessor at `3615fd982`](https://github.com/aliromman/integer-mult-bounds/blob/3615fd982f2f4dc7172bef6f0dc9a4f77d5ab6dd/research/direct-circulant-fourier/COMPOSITE-OUTER.md)

Conversely, at any fixed positive occupancy, pairwise coprime odd-square axes in independent binary fields require a maximum width of at least $4\log_2 k-2\log_2\log_2 k-O(1)$. This holds with arbitrary axis widths. It also holds when factors can be shared and each polynomial-product degree must have one distinct output coordinate, provided the convolution handles $\Omega(2^k)$ degrees. The claims are a constructive packing theorem and a scoped packing obstruction.

## Construction

Set $s=1+\lfloor \log_2 k\rfloor$, $u=\lceil k/s\rceil$, and choose the least integer $w$ with $2^{19w}\ge (128u)^{80}$. Let $d=\lfloor k/w\rfloor$. Eventually $w\ge s$, $d\le u$, and $k-dw<w\le d$. Assign width $w+1$ to the first $k-dw$ axes and $w$ to the others. The widths sum to $k$.

For an axis of width $\ell$ set $X=2^{\ell/2}$ and let $r$ be its root. Use the following intervals for the relative deficit $\delta=1-r^2/X^2$, with indices starting at zero.

| Axis index | Deficit interval |
| --- | --- |
| Even | $[1/(8d),1/(4d)]$ |
| Odd | $[1/(32d),1/(16d)]$ |

For a band $[\delta_-,\delta_+]$, its interval for roots has width

$$
X\bigl(\sqrt{1-\delta_-}-\sqrt{1-\delta_+}\bigr)
\ge \tfrac12 X(\delta_+-\delta_-)
\ge \frac{X}{64d}.
$$

Write $\theta=21/40$. The choice of $w$ gives $X^{1-\theta}\ge 128u$, so even the narrow band has width at least $2X^\theta$. If $U$ is its upper endpoint, take $y=U-X^\theta$. For large $k$, $y\asymp X$, and $[y,y+y^\theta]$ lies in the band. Baker, Harman and Pintz's quantitative lower bound supplies $\gg X^\theta/\ln X$ primes in this subinterval for sufficiently large $X$. For the chosen widths $X=\Theta(u^{40/19})$, so this is $\gg u^{21/19}/\ln u$, eventually larger than $d$. Every axis can therefore take an odd prime root unused by earlier axes. [Baker, Harman and Pintz, p. 561](https://www.cs.umd.edu/~gasarch/BLOGPAPERS/BakerHarmanPintz.pdf#page=30)

There is a deterministic selection algorithm. Compute the endpoints for integer roots by division and integer square root, scan odd candidates in each band, and test primality by trial division. Each scan and trial is bounded by a fixed power of $k$, since $2^{w+1}$ is polynomial in $k$. The selection need only keep $O(k)$ bits for the chosen roots and their widths in addition to arithmetic scratch. A caller can use its finite initial case if the width rule or a scan fails.

For axis orders $a_i=r_i^2$ and $S=\prod_i a_i$, the padding bound is
$$
S/2^k=\prod_i(1-\delta_i)\ge 1-\sum_i\delta_i\ge 3/4.
$$
In particular, every axis order is composite, although the roots selected in this proof are prime.

## Coefficient map and use with the short-transform construction

Let $P_i=\prod_{j<i}a_j$. The scaled residue $z_i=P_i^{-1}t\bmod a_i$ gives an additive isomorphism from the degree index modulo $S$ to the product group. The inverse can reconstruct the mixed-radix digits in increasing order. Given the lower prefix $v=\sum_{j<i}P_jt_j$, the next digit is $t_i=z_i-P_i^{-1}v\bmod a_i$. This is the same triangular rotation and inverse as in §5 of the November 24 construction.

For operands of at most $h$ digits with $2h-1\le S$, place degree $t$ at the corresponding residue address and use zero at the other valid positions. The group sum of two placements is the placement of their sum of degrees. Degrees $0,\ldots,2h-2$ stay distinct, so inverse CRT returns the exact ordinary convolution. The valid residues occupy their original slots in the binary box, with each coordinate $<a_i$. The Fourier service on that box must still implement the identity extensions and the handling of occupied fibers required by its caller.

For the November 24 choice $k=\lceil\log_2(4h)\rceil$, this geometry has $S\ge 3\cdot 2^k/4>2h-1$, $\max_i\ell_i=O(\log k)$, and $d=O(k/\log k)$. At any CRT tree level at most half the axes supply controls. Their address bits are at most $k/2+O(\log k)$, since only $k-dw<w$ axes have width $w+1$. The local modular arithmetic uses $O(k)$-bit prefixes. The synchronized short-transform lemma uses the box conditions and gives its layers for these axis lengths. Thus the short-transform argument can use these square orders in place of its prime orders with the same fixed-exponent cost bounds. The substitution uses the November 24 caller. [November 24 construction, §5](https://github.com/openai/math/blob/92b516ef8e2abf66c3db7aa31438d3010bc7956f/preprints/The-logarithmic-exponent-of-integer-multiplication-on-tapes-November-24-2026/build/integers.tex) · [Proposed repository specialization, #8102](https://github.com/CrocSwap/integer-mult-bounds/pull/8102)

## Lower bound for arbitrary widths

Suppose that the nontrivial odd-square orders are pairwise coprime, the maximum field width is $L$, and $S/2^k\ge \beta>0$. Thus
$$
\sum_i\delta_i \le -\ln\left(\prod_i(1-\delta_i)\right)\le -\ln\beta.
$$
Within a fixed width $\ell$, put $X=2^{\ell/2}$ and $H=\sqrt{X\ln X}$. Any root below $X-H$ has $\delta_i\ge H/X$, since $1-(r/X)^2\ge 1-r/X$. There are $O_\beta(X/H)$ such roots under the deficit budget. Prime roots in $[X-H,X]$ number $O(H/\ln H)$ by the interval form of Brun–Titchmarsh. Every composite root has a prime divisor $\le\sqrt X$, and these prime divisors are distinct across the composite roots because the orders are pairwise coprime. Their number is consequently $O(\sqrt X/\ln X)$, also by Brun–Titchmarsh, or by a prime-counting upper bound. Widening an interval by one for endpoints and treating bounded $\ell$ separately changes only the constants. [Montgomery and Vaughan, Theorem 2](https://doi.org/10.1112/S0025579300004708)

Together the width-$\ell$ class has $O_\beta(\sqrt{X/\ln X})=O_\beta(2^{\ell/4}/\sqrt{\ell})$ axes. Summing over $\ell\le L$ gives $d=O_\beta(2^{L/4}/\sqrt L)$. To see the sum bound, widths at most $L/2$ contribute $O(2^{L/8})$ and for widths above $L/2$ the reciprocal square root is $O(1/\sqrt L)$, leaving a geometric sum. As $k\le Ld$, $4\log_2 k\le L+2\log_2 L+O_\beta(1)$. If $L\le 4\log_2 k$, substitute this upper bound in the logarithm on the right. For $L>4\log_2 k$ the claimed lower bound already holds.

The lower bound identifies a prime-supply requirement at the smallest plausible widths. If $L\le 4\log_2 k-2\log_2\log_2 k+O(1)$, then $d=\Theta_\beta(k/\log k)$, where the constants can also depend on the additive width allowance. The width-class sum bounds the number with $\ell\le L-B$ by less than $d/4$ for some fixed $B$ large enough. At most $d/4$ of all axes have deficit greater than $4(-\ln\beta)/d$. The total number of composite roots is at most $\pi(2^{L/4})=O(k/(\log k)^{3/2})=o(d)$ by the distinct-divisor argument across the entire box. Hence one of the $B$ widest classes has $\Omega(k/\log k)$ prime roots within $O(X/d)=O(k)$ of its dyadic square-root endpoint. This implication uses the upper bound on prime counts.

### Allowing shared factors

Consider the weaker design contract in which the two input layouts can differ. On monomials, let their addresses be $A_i$ and $B_j$, and the one output address per degree be $C_{i+j}$. The coordinates must satisfy $A_i+B_j=C_{i+j}$ in $G=\prod_i\mathbb Z/a_i\mathbb Z$, with the $C_t$ distinct. For each $i,j<h-1$, $A_{i+1}-A_i=B_{j+1}-B_j$. Hence both input sequences are translates of consecutive multiples of one $g\in G$, and $\operatorname{ord}(g)\ge 2h-1$. This bound covers an arbitrary placement in the single-coordinate contract. The largest possible order is $Q=\operatorname{lcm}(a_1,\ldots,a_d)$.

If $2h-1\ge\beta\,2^k$ for fixed $\beta>0$, then $Q\ge\beta\,2^k$, $S\ge Q$, and $S/Q\le 1/\beta$. If prime $p$ appears in $m_p$ roots, the valuation of $S/Q$ at $p$ is at least $2(m_p-1)$. Keep one occurrence of each repeated prime and mark every other root containing it. Deleting the union of marked roots leaves pairwise coprime axes, after at most $\sum_p(m_p-1)\le \frac12\log_3(1/\beta)$ deletions. The remaining occupancy can only grow. The remaining total width is at least $k-O_\beta(L)$, which is at least $k/2$ in the only range needing the estimate, $L\le 4\log_2 k$ for large $k$. Applying the same bound to the remaining axes proves the shared-factor version. An output decoder that combines several group coordinates per degree is outside this argument.

## Reproduce

From the repository root, using CPython 3.12 and the standard library:

```sh
python3.12 -B scripts/research_package.py --package research/short-odd-square-axes
python3.12 -B scripts/check_research_commit.py --package research/short-odd-square-axes --check-source-history
```

The registered check runs in normal and optimized mode. It constructs 131 axes across seven widths $k$, verifies the exact bands and a shared-prime rejection, checks 126 band endpoints and 175 CRT addition endpoints, and recovers a 25-pair integer convolution. It also enumerates 3,280 normalized pairs of small-group monomial placements, including the control where nine coordinates and exponent three cannot hold five distinct output degrees. The packing theorem uses the cited asymptotic prime estimates. A literal tape execution, transfer to the shortened #7849 native fields, an endpoint running time, and independent human and formal proof-kernel review remain open.

## Open next questions

- Can either dyadic square-root sequence supply the required primes in the $O(k)$-length windows at the lower width bound? First count candidate roots at successive dyadic widths and compare their supply with the deficit budget. A finite count gives calibration. The necessary all-large-width prime estimate is still missing.
- Can recovery combine several coordinates per output degree while preserving constant padding and a competitive tape bill? Start with two block degrees and count the extra copy and carry work in both directions. The single-coordinate obstruction gives no bound for that decoder.
- Can the native Hadamard window of #7849 run on these narrower fields? Price the required physical groups and borrowed values using the width of the actual window. The current caller assumes a larger window than this packing supplies.

## Credit

This result was produced by Nick Petalas. Ali Romman supplied the odd-square packing bands and composite Fourier caller in #7849. The November 24 construction supplies the short-transform caller. New work is Apache-2.0.
