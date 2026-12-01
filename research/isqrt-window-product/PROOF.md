# One-call product reduction and exact-length transfer

## Extracting the product

Let $n\ge1$, $0\le x,y<2^n$, and define $B=2^{2n}$, $C=2^{5n}$,
$A=BC^2=2^{12n}$, $z=Bx+y$, and $L=Cz$. The radicand is

$$
R=A^2+2AL+A=2^{24n}+2^{19n+1}x+2^{17n+1}y+2^{12n}.
$$

These four fields are disjoint for every $n\ge1$. In particular the
nonpadded radicand has exactly $24n+1$ bits. Only the two operand fields
of $n$ bits each vary.

To identify the floor square root, put $Q=Bx^2/2+xy$ and $W=A+L-Q$.
These two quantities are used in the proof. The encoder only writes $R$.
Since $z<B2^n$ and $0\le Q\le z^2/(2B)$, we have $0\le Q\le L$.
In particular $W\ge A$. Expanding the square gives

$$
R-W^2=A-C^2y^2+2LQ-Q^2.
$$

Here $C^2y^2<A$ because $y^2<B$, and $2LQ-Q^2\ge0$ because $Q\le L$.
Also $2LQ\le Cz^3/B<A$, since $z<B2^n$ and $C=B2^{3n}$.
Consequently

$$
0<R-W^2<2A\le2W<(W+1)^2-W^2.
$$

It follows that $W=\lfloor\sqrt R\rfloor$. Both $A$ and $C$ are multiples of
$B$, hence $W\equiv-Q\pmod B$. Also $x^2\equiv x\pmod2$, so from
$u=W\bmod B$ the decoder returns the least nonnegative residue

$$
xy=\left(-u-(x\bmod2)B/2\right)\bmod B.
$$

Indeed $xy<B$. Subtracting $B/2$ modulo $B$ flips the highest bit of the
fixed-width word, so the decoder needs a word negation and one controlled
bit flip. It never needs $x^2$.

## Prescribed windows and tape costs

Index output bits starting at zero at the least significant end. For an
$m$-bit radicand the floor root fits in $\lceil m/2\rceil$ bits. Let
$[a_m,b_m)$ be a window within those bits, determined only by $m$. Assume
that its endpoints can be computed from the binary encoding of $m$ in
$O(m)$ fixed-tape steps, and that $b_m-a_m\ge\delta m$ for some fixed
$\delta>0$ and all sufficiently large $m$. The output has exactly
$b_m-a_m$ bits, with leading zeros when needed.

Choose a fixed positive integer $K$ with $K\delta\ge13$. At each sufficiently
large $m$, let $m=Kn+r$ with $0\le r<K$. Since $b_m\le\lceil m/2\rceil$,

$$
m-2a_m\ge2(b_m-a_m)-1\ge26n-1\ge24n+1.
$$

The window width also satisfies $b_m-a_m\ge13n\ge2n$. For the common
special case $a_m=\lfloor\alpha m\rfloor$ and $b_m=\lfloor\beta m\rfloor$
with fixed rationals $0\le\alpha<\beta\le1/2$, it suffices to choose $K$
with $K(1-2\alpha)\ge25$ and $K(\beta-\alpha)\ge3$. The first condition
leaves at least $25n$ radicand bits before the shift, and the second
leaves at least $3n-1\ge2n$ output bits.

Give the window machine the radicand $R2^{2a_m}$ padded on the left to
exactly $m$ bits. The inequalities

$$
2^{a_m}W\le\sqrt{R2^{2a_m}}<2^{a_m}(W+1)
$$

imply that dropping the low $a_m$ bits of its floor square root returns
$W$. Thus the lowest $2n$ bits of the window are exactly $u$. The two
varying input fields remain disjoint, with their positions determined by
$m$ alone.

A fixed multitape machine counts the common operand width with amortized
binary increments and reads the two operand fields in sequential scans.
It uses the counters for $m$, $a_m$, and the fixed field lengths to write the
leading padding, the four fields, and the trailing zeros sequentially.
The endpoints take $O(m)$ time by hypothesis. For rational fractional
windows, these calculations use a fixed number of operations on
$O(\log m)$-bit lengths. Writing a run uses an amortized binary countdown.
Decoding uses a scan to copy the suffix, a scan from low bits to high bits
for the negation, and a return scan to write the answer high bits first.
These adapters take $O(m)$ transitions and visit $O(m)$ cells. To compose
with an arbitrary halting window machine, its output head can return to the
marked output origin inside the interval it visited. This adds at most its
running time in general, or $O(m)$ when it uses linear visited space. The
finite control can track which side of the origin the head is on using a
marked track. The return does not increase the visited interval.

## Exact-length lower bound and endpoint equivalence

Fix a window machine and write $D(m)$ for its worst-case time at length $m$,
even if measured only on the described family. For each fixed $r$, the
construction gives one fixed multiplier with worst-case time at most
$c_r(D(Kn+r)+n)$ and exactly one window call for all sufficiently large $n$.
The bounded smaller lengths use direct multiplication. The lower bound
in the November 24 tape paper gives a constant $d_r>0$ such that this
multiplier needs at least $d_r n\sqrt{\log n}$ at every sufficiently large
$n$, assuming variable-count Weak ETH. Subtracting the linear term and
using $m=Kn+r$ gives $D(m)=\Omega(m\sqrt{\log m})$ on that residue class.
Taking the minimum constant and maximum threshold over the $K$ classes
covers every sufficiently large $m$. This argument needs no monotonicity
assumption on $D$. [Multiplication lower bound](https://github.com/openai/math/blob/92b516ef8e2abf66c3db7aa31438d3010bc7956f/preprints/The-logarithmic-exponent-of-integer-multiplication-on-tapes-November-24-2026/build/intro.tex)

The upper bound transfer is unconditional. A window machine with the endpoint
time and linear visited space gives a full multiplier of the same order
by taking any fixed $r$. Conversely, use an endpoint multiplier in the
November 24 exact square-root construction. The root stages and their inner
reciprocal stages increase precision geometrically, with a constant number
of products of width $O(t)$ per precision $t$. The sum of $t\sqrt{1+\log t}$
over each such schedule is $O(P\sqrt{1+\log P})$ at final precision $P$,
since $\sqrt{1+\log t}$ is nondecreasing and the precisions sum to $O(P)$.
Apply this first to each reciprocal and then to the root schedule. The exact
final square tests have width $O(m)$, the final precision is $O(m)$, and the
algorithm reuses scratch at bounded call depth. The computed root supplies
the requested window by a scan. [Newton schedule and exact correction](https://github.com/openai/math/blob/92b516ef8e2abf66c3db7aa31438d3010bc7956f/preprints/The-logarithmic-exponent-of-integer-multiplication-on-tapes-November-24-2026/build/uniformity.tex)

## Source scope

The exact-length lower-bound argument follows the residue-class method of
the November 24 tape paper. Its three-call square-root reduction analyzes a
perturbation of a square and uses polarization to recover the product. Here
the shifted operands put the mixed term directly into one returned window.
Classical multiplication and full-root equivalences are due to Brent and
Alt. [Brent, §3](https://maths-people.anu.edu.au/~brent/pub/pub032.html) ·
[Alt (1979)](https://link.springer.com/article/10.1007/BF02253055)

The external proof references use commit
`92b516ef8e2abf66c3db7aa31438d3010bc7956f`. The Git blobs for `build/intro.tex`
and `build/uniformity.tex` are `af239caa41d4c1ac8cf47dfde3a31b6e8c17f274`
and `5ea562044e8830c8402f2a61caf8729dd2feb086`, respectively. The replay
has no external runtime inputs. The proof applies to a contiguous window
with width at least a fixed positive fraction of the radicand length.
Endpoint attainment, a minimum dilation
constant and sublinear or scattered output remain open in this package.
