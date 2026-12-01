# The two-distance label charge

Let `m` be the odd interchange arity, `s = log2 m`,
`F(s) = (s^2 log2(s+2))^(1/3)` and
`w = (s/log2(s+2))^(1/3)`. At the two label levels use inner length
$h_i$ and distance $d_i$, and outer length $h_o$ and distance $d_o$. The
alphabet size is $q=2^t$ with positive integer $t$. Write $U=[q]^{h_i}$,
$n_0=|U|$ and $N=n_0^{h_o}$. The normalized charge we compare is
$D(1+\lambda)(1+mr/N)$, with $r$ the binary rank of the scalar transfer,
$D$ the rational address dimension and $\lambda$ the maximum number of
rectangles incident to one label on either prescribed side. The scalar
transfer marks the diagonal and the pairs with $d_o$ differing outer
coordinates, each at inner distance $d_i$.

## 1. Rank with either distance

For a square matrix $Z$ over $\mathbb F_2$, put
$Z_S=\bigotimes_{j=1}^h Z_j$ with $Z_j=Z$ on $S$ and $Z_j=I$ elsewhere. Define
the tensor operator
$$
 K_{h,d}(Z)=I+\sum_{|T|=d}\prod_{j\in T}(I+Z_{\{j\}}).
$$
At the inner level take $P=K_{h_i,d_i}(J_q)$, with $J_q$ the all-ones matrix.
Here $J_q^2=0$, and $I+J_q$ tests for unequal letters. The outer transfer is
$K_{h_o,d_o}(P)$, because $I+P$ tests for exactly the inner distance and
$I$ fixes the common inner words in the other coordinates. These identities
hold entrywise.

The coefficient of a nonempty $S$ of size $k$ is
$\binom{h-k}{d-k}\bmod 2$ for $k\le d$, and zero for $k>d$. The constant
coefficient is $1+\binom hd\bmod 2$. Put $g=h-d$.
The binomial parity rule follows by expanding
$(1+X)^n=\prod_{j:n_j=1}(1+X^{2^j})$ over $\mathbb F_2$. The constant
vanishes exactly when $d$ and $g$ have disjoint binary support. In this
case set $p=2^{\nu_2(d)}$, the largest power of two dividing $d$. The
least positive degree in the tensor expansion is
$$
 k_0=1+(g\bmod p)\le p.
$$
Indeed the coefficient in degree $k$ is odd exactly when $d-k$ and $g$
have disjoint support. The integers immediately below $d$ lie in
$[d-p,d-1]$, where the bits at and above $p$ are those of $d$ with the
$p$ bit erased. The largest allowed low part is $p-1-(g\bmod p)$, giving
the formula. In particular $h\ge d+k_0-1$.

When $Z^2=0$, the sum of the positive-degree monomials squares to
zero. In this case a constant coefficient of one gives an invertible
operator. If the inner operator
is invertible, $P+I$ squares to zero, so the outer transfer is also
invertible by its defining formula. If the inner constant vanishes and
the outer constant is one, the outer transfer is invertible by the same
argument. The remaining case has positive least degrees $a,b$ at the
inner and outer levels, respectively.

For any such positive degree $k_0$, the rank is at least
$(\operatorname{rank} Z)^{k_0}(\dim Z)^{h-k_0}$, where $\dim Z$ is the
single-coordinate dimension. To see this, select one supported set $S$
of size $k_0$. At each selected coordinate restrict inputs to a section
on which $Z$ maps bijectively onto its image, and project outputs to this
image along the section. A section disjoint from the image exists because
$Z^2=0$. These operations kill terms omitting any coordinate of $S$.
The surviving terms act as the tensor of the selected bijections times
the identity plus a square-zero operator on the unselected coordinates.
The restricted and projected map therefore has full rank. Using the
argument for $J_q$ and then for $P$ gives
$$
 r/N\ge q^{-ab}.                                                   \tag{1}
$$

For dyadic $a,b\ge2$, choose $(h_i,d_i)=(2a-1,a)$ and
$(h_o,d_o)=(2b-1,b)$. The expansions are homogeneous of degrees $a,b$.
For example, in the inner expansion the binomial parity requires
$(a-k)$ to be disjoint from the low ones of $a-1$, so $k=a$ is the only
positive degree. Summing ranks of the tensor monomials yields
$$
 r/N\le \binom{2b-1}{b}\binom{2a-1}{a}^{b}q^{-ab}
       \le 2^{2ab-2}q^{-ab}.                                        \tag{2}
$$
For the last inequality use
$\binom{2j-1}{j}\le 2^{2j-2}$ by symmetry of the binomial row.
This proves that the same numerical rank guard works with $ab$ in place
of the square of one degree. See the [source label geometry][label].

## 2. Rectangles and address layouts

Use the source directed partition. Choose the $d_o$ differing outer
coordinates. At each, choose the $d_i$ differing inner coordinates and
fix the common letters in the other positions. Fix the ordered unequal
letters at the first differing coordinate. At each other differing
coordinate use the directed partition by the first unequal bit. For a
fixed label on a prescribed side, each such coordinate has exactly $t$
possible rectangles, because the common prefix and the bit orientation
are determined once that bit position is chosen. The anchor has exactly
$q-1$ choices. The exact prescribed-side incidence is consequently
$$
 \lambda=\binom{h_o}{d_o}
        \left[\binom{h_i}{d_i}(q-1)t^{d_i-1}\right]^{d_o}.            \tag{3}
$$
An ordered off-diagonal transfer belongs to exactly one rectangle. The
inner sides at each differing outer position are disjoint. Within a side,
the fixed anchor prevents inner distance $d_i$. Across a rectangle, all
$d_o$ prescribed inner pairs are at distance $d_i$.

Let $k(v,v')$ count the outer positions with inner distance $d_i$. The
Gram block is $(1-k/d_o)I_2+(k/d_o)\begin{pmatrix}0&1\\1&0\end{pmatrix}$.
The source [explicit dyadic realization][geometry] works in
$D_g=4+2h_o q^{h_i}$ dimensions for the dyadic construction above. In its
primal part, use $e,z$, and one feature $f_{j,u}$ for every outer
coordinate $j$ and inner word $u$. Set the feature pairing to $-4/d_o$
times the inner-distance indicator at a common outer coordinate. The
hyperbolic completion leaves the individual projection bases, the
rectangle stars, and the reserve-only change of basis as in the source.
In particular the cross vector has primal $z$ coefficient $-2$, the
distinguished anchor gives the same unit pivot, and the oriented
differences span the same kind of totally isotropic space. The
denominator $d_o$ is dyadic. The only substitutions in those lists are
the number $h_o$ of outer sites, the inner alphabet $U$, and $d_o$ in
the Gram pairing. The lists still have $O(D_g)$ elementary operations,
all diagonal pivots remain units modulo powers of three, and the
query-independent list acts on reserves alone. This uses the
[source layout audit][geometry-review] for the elementary tape costs.

An arbitrary rational realization of these Gram blocks must have
$D\ge h_o(q-1)^{h_i}$. In fact, the inner distance matrix acts by the
nonzero scalar $(-1)^{d_i}\binom{h_i}{d_i}$ on the tensor of the
zero-sum subspace at every letter coordinate. On this space $J_q-I$
acts as $-I$ at each differing position and the equal-letter matrix is
$I$. At the outer level take one such inner tensor subspace at one
position and the constant subspace at all others. The kernel $k$
acts on it by the inner eigenvalue times $n_0^{h_o-1}$. All the other
terms of $k$ vanish there. These spaces for the $h_o$ choices of
position are independent and have total dimension $h_o(q-1)^{h_i}$.
The Gram matrix of the pair differences has entries $2-4k/d_o$. The
constant term vanishes on every displayed space, which proves the rank
bound.

## 3. The sharp leading phase

Let $A=a/w$ and $B=b/w$. For $a,b=\Theta(w)$ choose the smallest integer
$t$ with $ab t\ge\lceil s\rceil+2ab-2$. Equation (2) gives $mr/N\le1$.
Also $t=s/(ab)+O(1)$ and
$\log_2 t=\tfrac13\log_2(s+2)+O(\log\log(s+2))$. By (3) and the
explicit dimension, the log charge divided by $F(s)$ is, uniformly on
compact positive ranges of $A,B$,
$$
 H(A,B)+o(1),\qquad H(A,B)=2/B+1/A+AB/3.                              \tag{4}
$$
The $q$ term in the dimension contributes $2/B$, the $q-1$ term in
the incidence contributes $1/A$, and the powers of $t$ contribute
$AB/3$. The binomial terms are $O(ab)$ in the logarithm.

For a lower bound allow every $h_i,h_o,d_i,d_o$ with
$1\le d_i\le h_i$, $1\le d_o\le h_o$, every $t\ge1$, exact $r$, and
every rational dimension satisfying the Gram requirement. Consider
charges with logarithm $O(F(s))$, since the dyadic construction already
attains this order. The two constant-coefficient cases with $r=N$ are
too expensive. Otherwise (1) and the rank charge give
$ab t\ge s-O(F(s))$. The inner binomial in (3) is at least $2^{a-1}$,
and the outer binomial is at least $2^{b-1}$. For the inner estimate,
$h_i-d_i\ge a-1$ and $d_i\ge a$ allow $a-1$ disjoint pairs with one
choice from each, followed by a fixed set completing the $d_i$-subset.
The outer argument is identical with $b$. Therefore
$\log_2\lambda\ge (a-1)d_o+(b-1)\ge ab-1$. It follows that
$ab=O(F(s))$, so $t\ge\Omega(s/F(s))$ and
$\log_2 t\ge(1/3-o(1))\log_2(s+2)$.

The combined dimension and incidence already charge
$(h_i+d_o)\log_2(q-1)\ge(a+b)(t-1)$. With the rank constraint this
forces $a,b=\Omega(w)$. Now the term $d_o(d_i-1)\log_2 t$ in the incidence
gives $ab=O(w^2)$. We obtain $a,b=\Theta(w)$ and $h_i,d_o=O(w)$ from the
same combined charge. In particular $d_i,d_o=\Theta(w)$,
$t=\Theta(s/w^2)$ and the error terms below are uniform. The lower bound
on the normalized log charge is
$$
 \frac{w(d_i+a+d_o)}{ab}+\frac{d_i d_o}{3w^2}-o(1).                    \tag{5}
$$
Here $h_i\ge d_i+a-1$. In the dimension and $q-1$ terms, the lower
bound $t\ge (s-O(F(s)))/(ab)$ loses only $o(F(s))$ compared with
using $s/(ab)$. The omitted $-1$ terms in the dimension and incidence also
cost $o(F(s))$.

Set $p_i=2^{\nu_2(d_i)}$ and $p_o=2^{\nu_2(d_o)}$. The first term
of (5) decreases when $a,b$ increase up to $p_i,p_o$. With these
in place it decreases when $d_i,d_o$ decrease to $p_i,p_o$, as does
the second term. The result is $H(p_i/w,p_o/w)$. Thus additional
Hamming lengths, non-dyadic distances and smaller alphabets paid for
by the exact rank factor cannot improve the leading optimum in (4).

For a fixed product $ab$, the first two terms of $H$ are minimized
near ratio $b/a=2$. Since $a,b$ are dyadic, ratios at a fixed product
differ by factors of four. At even summed dyadic exponent the best ratios
are 1 and 4, tied. At odd summed exponent the best ratio is 2. Hence it
suffices to minimize `S(x) = 3/x + x^2/3` and
`M(x) = 2/x + 2x^2/3` over the dyadic scales $x=a/w$.

For the symmetric choice $S$, pick the scale $x$ in
$[(3/2)^{1/3},2(3/2)^{1/3})$. Comparison with the adjacent scales
shows $S(x)$ is minimal. Its maximum over this band is at its two
endpoints and equals $(7/2)/(3/2)^{1/3}$. For the mixed choice pick
$c\le x<2c$ where $c=(3/4)^{1/3}$. The only relevant candidates
are $M(x)$ and $S(x)$. Indeed $S(2x)\ge M(x)$ since $x^3\ge3/4$,
and $M(x/2)\ge S(x)$ since $x^3\le6$. Also $S(x/2)>S(x)$
and $M(2x)>M(x)$ throughout this band. More distant scales are
more expensive by monotonicity away from each function's minimum. The
two relevant candidates cross at $x^3=3$. The minimum is $M(x)$
below the crossing and $S(x)$ above it. Both are convex on their
respective intervals. The maximum of their lower envelope is
$4/3^{1/3}$ at the crossing, since its cube $64/3$ exceeds the
endpoint cube $125/6$. These phases are approached along odd arities.
The quantity $w$ grows without bound, and the ratio of its values
on consecutive odd arities tends to one.

For a finite comparison, use $\lceil s\rceil=65536$ and minimize
the integer majorant $D_g(1+\lambda)$ over the dyadic distances
from 2 through 128. The equal-distance minimum uses $(32,32,t=66)$.
Allowing $b=2a$ yields $(16,32,t=130)$. The ratio of the two majorants
is between $2^{1713}$ and $2^{1714}$. This comparison charges the same
rank guard and the same constant multiplier on both sides.

## 4. Native recursion

The parameter choice can use integer arithmetic. Enumerate dyadic
$(a,a)$ and $(a,2a)$ up to $\lceil s\rceil$, compute $t$ by the
rank guard, and minimize $D_g(1+\lambda)$. The finite descriptions have
polynomial bit length in $\lceil s\rceil$. The compactness proof
above shows the chosen $a,b$ are $\Theta(w)$. In particular
$\log_2 N=(2a-1)(2b-1)t\le(4+o(1))s$,
$D_g,\lambda=m^{o(1)}$ and $N\ge512$ for all sufficiently large
$m$. The source's polynomial description bounds and leading padding
therefore apply with some absolute degrees.

With incoming bit volume $V$, let $\Lambda$ denote the bound on
the sum of child volumes divided by $V$. The [source child-volume
calculation][child] charges the padded pencil and contracted repair
phases, direct leaves, and $2(D_g-2)$ full-volume reserve calls.
Its inequality
$$
 \Lambda/\sqrt m\le C D_g(1+\lambda)
$$
uses only the absolute elementary layout constant, the rank guard,
the degree of the scalar predictor and the packing/repair counts.
The two-distance change preserves these inputs. The padding is
still below two, and the contracted children and reserve calls
satisfy the same ownership and linear-space argument. In particular
$\log_2(\Lambda/\sqrt m)\le(4/3^{1/3}+o(1))F(s)$.

For the [source adaptive descent][adaptive], take a fixed integer $R$
large enough for the ordinary work at a node to be $O(e^{1/8})$ per
incoming bit, where $e$ is its field width and $m$ is the largest odd
integer at most $e^{1/R}$. The width of each child is
$f=\lfloor(e-\ell)/(m+2(D_g-2))\rfloor$, with $\ell=o(e)$.
Thus $f\le e/m$ and $\log_2 f=(1-1/R)\log_2 e+O(1)$.
After normalizing the time per bit by $\sqrt e$, the logarithm of
the recursive multiplier is bounded by $\log_2(\Lambda/\sqrt m)$.
The local normalized toll is $O(e^{-3/8})$ and has bounded sum along
the decreasing width chain. For any fixed slack in the descent
ratio, sum the log charges geometrically above a fixed threshold and
absorb the finite-width part into an absolute factor. Taking the slack
to zero gives the spatial bound for worst-case transitions per incoming
bit $P(e)$, taken over all input volumes and spectator ranges at width $e$
$$
 \limsup_{e\to\infty}
 \frac{\log_2(P(e)/\sqrt e)}{F(\log_2 e)}
 \le
 \frac{4}{3^{1/3}}\,
 \frac{R^{-2/3}}{1-(1-1/R)^{2/3}}.
$$
This is a charge-based upper bound under the same descent. The corresponding
calculation with the best uniform equal-distance coefficient
substitutes $(7/2)/(3/2)^{1/3}$ in the numerator. The lower bound in
Section 3 is for the dimension/incidence/rank expression only. A
new call accounting argument or a different rectangle or Gram
construction is outside it.

[label]: ../numerical-tape-overhead/proof/foundations/characteristic-two-label-geometry.md
[geometry]: ../numerical-tape-overhead/proof/foundations/explicit-dyadic-geometry.md
[geometry-review]: ../numerical-tape-overhead/proof/foundations/review-explicit-dyadic-geometry.md
[child]: ../numerical-tape-overhead/proof/child-volume.md
[adaptive]: ../numerical-tape-overhead/proof/foundations/adaptive-interchange.md
