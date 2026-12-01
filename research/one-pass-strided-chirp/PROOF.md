# Conditioning of one unrooted chirp

## The Fourier character and the padded core

Let $r\ge3$ be odd, $a$ a unit modulo $r$, $\zeta=e^{2\pi i/r}$ and
$b=(r+1)/2$. On the true coordinates define
$$
  D_j=\zeta^{abj^2},\qquad C_{ij}=r^{-1/2}\zeta^{-ab(i-j)^2}.
$$
Because $2b=1\bmod r$, $(DCD)_{ij}=r^{-1/2}\zeta^{aij}$.
Thus $C$ is unitary and one application of $C$, with the two endpoint
diagonals, gives the unitary Fourier transform with character $a$. Scale the
true exit diagonal by $r^{-1/2}$ for the mean $M_a$. Extend the core and
both diagonals by identity on $[r,t)$ for a power of two $t\ge r$.
The commutator with the truncated shift has rank at most two for both the
ideal core and the stored dyadic circulant. [Predecessor's padded identity](../direct-circulant-fourier/ROOT-CIRCUIT.md)

For a standalone Fourier mean with prescribed character 1, supply $x_{aj}$
at slot $j$. The convolution caller omits this permutation. Use $M_a$ on
both inputs and $M_{-a}$ on the pointwise product. Orthogonality for the
unit $a$ gives
$$
 (M_{-a}((M_a x)\cdot(M_a y)))_k
   =r^{-2}\sum_{i+j\equiv k\bmod r}x_i y_j .
$$
The calculation factors over a product of cyclic axes. It preserves the
original mixed-radix coefficient order and squared product-size factor.
A frequency mask specified in unstrided coordinates would have to be
evaluated at the strided frequency labels.

## Leading-section criterion

Write $z=\zeta^a$, $S_0=1$, and $S_j=\prod_{u=1}^j |1-z^u|$ for $j<r$.
Let $L=\min_{0\le j<r}S_j$ and $U=\max_{0\le j<r}S_j$. For $1\le k<r$
the leading $k$-section $C_k$ is equivalent by unit diagonal matrices to
$r^{-1/2}V$, where $V_{ij}=z^{ij}$ for $0\le i,j<k$.

The columns of $V^{-1}$ are Lagrange coefficient vectors at nodes
$z^0,\ldots,z^{k-1}$. The absolute denominator at node $z^i$ is
$S_i S_{k-1-i}$. At node 1 the coefficient of $X^{k-1}$ has absolute
value $1/S_{k-1}$.

For the upper bound, let $P_k(X)=\prod_{j=0}^{k-1}(X-z^j)$.
The coefficient of $X^{k-h}$ has absolute value
$$
  \frac{S_k}{S_h S_{k-h}}\le U/L^2.
$$
To verify the identity, factor $(-1)^h z^{h(h-1)/2}$ from the coefficient.
Multiplication of $P_{k-1}$ by $X-z^{k-1}$ yields the recurrence
$G(k,h)=G(k-1,h)+z^{k-h}G(k-1,h-1)$ for the factors remaining. The product
formula
$\prod_{u=1}^k(1-z^u)/(\prod_{u=1}^h(1-z^u)\prod_{u=1}^{k-h}(1-z^u))$
satisfies the same recurrence and boundary conditions, with no zero
denominators for $k<r$.

Synthetic division by $X-z^i$ sums at most $k$ coefficients with unit
weights. Division by the Lagrange denominator then bounds every entry of
$V^{-1}$ by $kU/L^4$. Consequently
$$
  \frac{\sqrt r}{S_{k-1}}\le \|C_k^{-1}\|_2
  \le \sqrt r\,k^2 U/L^4 .
$$
The section at $k=r$ is unitary. Larger sections append identity.
Differentiating $X^r-1$ at 1 gives $S_{r-1}=r$, and
$|1-z^{r-u}|=|1-z^u|$ gives $S_j S_{r-1-j}=r$.
Polynomially bounded leading inverses are therefore equivalent to an
inverse-polynomial lower bound on $L$. For necessity, the entry bound
covers $S_0,\ldots,S_{r-2}$ and the last product is $r$.

For stride one, take $m=\lfloor r/12\rfloor$.
Then $|1-\zeta^u|\le 2\pi u/r\le2/3$ for $1\le u\le m$, so the inverse
norm of $C_{m+1}$ is at least $\sqrt r(3/2)^m$. The full matrix remains
unitary.

## Bounded continued fractions give polynomial pivots

Fix a bound $B\ge2$ on the canonical partial quotients of the reduced
fraction $a/r$ in $(0,1)$. Extend its finite continued fraction by an
infinite tail of 2's. The resulting irrational $\alpha$ has digits at most
$B$ and $|\alpha-a/r|\le 1/(2r^2)$ by the convergent determinant formula.
Lubinsky's Theorem 1.3(II) and its quantitative proof via Proposition 5.1
bound the absolute logarithm of the first $j$ sine factors by
$O_B(\log(j+2))$, uniformly for bounded digits. In that proof each nonzero
Ostrowski digit is at most $B$, each $q_h\|q_h\alpha\|$ is between
positive constants depending on $B$, and the number of digits is
$O(\log(j+2))$. For $\alpha>1/2$ the same products occur at
$1-\alpha$, whose digits are at most $B+1$.
[Lubinsky, The size of $(q;q)_n$ for $q$ on the unit circle](https://lubinsky.math.gatech.edu/Research%20papers/SizeofqqnPaper145.pdf)

For $1\le u<r$, let $d_u=r\|ua/r\|$ with distance to the nearest integer.
The segment joining $ua/r$ and $u\alpha$ has length at most $1/(2r)$,
so every point of it has distance at least $d_u/(2r)$ from the integers.
The absolute derivative of $\log|2\sin\pi x|$ is at most the reciprocal
of the distance to the nearest integer. The logarithmic change of factor
$u$ is thus at most $1/d_u$. Each distance
$1,\ldots,\lfloor r/2\rfloor$ occurs at most twice. Summing bounds the
change for any initial product by $2\sum_{d\le r/2}1/d=O(\log r)$.
This yields polynomial bounds on $L^{-1}$ and $U$ with degrees depending
only on $B$. Conjugation gives the same bounds for the opposite sign.

## Rational admission and the gate word

At private precision $s$ the certified phase oracle gives a rational unit
within $2^{-s}$ of each target in the sum of component absolute values.
Use a dyadic lower approximation to $r^{-1/2}$ within $2^{-s}$, and round
each component of the product to the nearest dyadic. The stored column
differs by at most $4\cdot 2^{-s}$ per entry in that component norm.
The maximum of the row and column sums gives a padded matrix error bound
$\delta=4r\,2^{-s}$. This norm is submultiplicative and bounds spectral
norm.

The adapter inverts each rounded leading section exactly and accepts when
$Q\delta\le1/2$, with $Q$ the largest component-norm inverse bound
including the identity. If the ideal leading inverse budget is $Q_0$,
then $Q_0\delta\le1/4$ implies $Q\le4Q_0/3$ by inverse perturbation.
Conversely an accepted precision gives $Q\le(1+Q\delta)Q_0$. The component
norm of a $t$-by-$t$ matrix is at most $\sqrt{2t}$ times spectral norm,
so $Q_0=t^{O_B(1)}$. Starting at target plus a width and input-radius
guard, double the guard as needed. On bounded-type axes this takes
$O_B(\log t)$ extra fractional bits beyond the target and radius
allowances. An explicit finite cap works for any unit stride. Nodes have
separation at least $4/r$, and the coefficients of each Lagrange numerator
have absolute value at most $2^{r-1}$. Including normalization and the
component conversion on true leading sections gives
$Q_0\le(2r)^{2r+3}$. Padding by identity leaves that bound valid.

The retained compiler uses the exact component bound of the rounded root
and $Q$ at its allocation boundary. The rank-two commutator and the
leading-section bounds give its Schur hypotheses. Its allocation gives
polynomially bounded prefixes and inverse prefixes, $O(1+\log^4 t)$
matching layers and $O(t(1+\log^4 t))$ gates. For target $2^{-P}$
and input radius $R\ge1$, generate the column and phases at precision at
least $P+\log_2(tR)+10$. Then the ideal-to-rounded core bias on radius
$R$ is at most $2^{-P-8}$. The squared-root scaling and two phase
diagonals introduce at most $4R2^{-s}$ in norm, since their norms are
at most 1 and the ideal core has norm 1. The core compiler at radius $2R$
and target $P+5$ charges its internal rounding. Entry and exit
rounding cost at most $t2^{-s_{\mathrm{data}}}$ each, with
$s_{\mathrm{data}}\ge P+5+\log_2(2t)$ from the allocation. The entry
rounding is carried through a core of norm at most $1+\delta$. These
terms fit within $2^{-P}$. To return dirty suffix words exactly after
approximate execution, save them at entry and restore them at exit.
[Retained component bounds and error propagation](../rational-unitary-fft/FULL-PROOF.md)

Exact prefix solves and Schur synthesis use polynomial-size rational data
in private setup. As in the predecessor, inverses, Schur entries and
orthogonalization factors are ratios of minors or Gram minors. The gate
constructor and the phase oracle run in polynomial time and space in
$t,P,\log_2(R+1)$, with the bounded retry count included. No exact
matrix inverse acts on an online data vector.

## Choosing strides within the original square bands

Let $c/q=[0;a_1,\ldots,a_h]$ be reduced, with $q\ge3$ odd and $a_h\ge2$.
Write $u$ for the previous denominator and append the complete quotient
$1-u/q$. The convergent determinant gives the new fraction
$(cq+(-1)^h)/q^2$. By reversal $u/q=[0;a_h,\ldots,a_1]$, and
$1-[0;a_h,\ldots,a_1]=[0;1,a_h-1,a_{h-1},\ldots,a_1]$.
Removing the internal zero gives
$$
  [0;a_1,\ldots,a_{h-1},a_h+1,a_h-1,a_{h-1},\ldots,a_1].
$$
For $h=1$, stop at $a_h-1$. If the last digit is 1, merge it into the
preceding digit. When the original digits are at most $B$, the new canonical
digits are at most $B+1$. The case $h=1,\ a_h=2$ would merge two modified
digits but is excluded by odd $q\ge3$. The numerator is a unit modulo
$q^2$. [Mendès France's folding lemma, in van der Poorten](https://jtnb.centre-mersenne.org/articles/10.5802/jtnb.377/)

For alphabet $1,\ldots,50$, Bourgain and Kontorovich give an exceptional
denominator count $O(Xe^{-c_0\sqrt{\log X}})$ in $[X/2,X]$.
Canonicalizing can increase the last digit to 51. The fold therefore
needs at most 52. [Bourgain and Kontorovich, Theorems 1.2 and 1.8, equation (1.9) and Remarks 1.17 and 1.20](https://annals.math.princeton.edu/2014/180-1/p03)

Use #7849's precision parameter $p$ and set $s=\lceil\log_2(p+2)\rceil$.
For an axis of width $\ell=\Theta(s^3)$ let
$X=\lceil\sqrt{2^\ell}\rceil$. Either source deficit band gives a base
interval within $[X/2,X]$ of integer length $Y=\Omega(X/d)$, where
$d=\Theta(p/s^3)$ is the number of axes. Let $m$ count the distinct
primes dividing twice the product of previous bases. The source Bonferroni
count leaves at least
$$
  \frac{Y}{2(m+1)}-(m+1)^{8s+1}
$$
coprime integers in that interval, uniformly over the earlier choices.
Since $m\le p+1$, the first term is $X2^{-O(s)}$ and the second is
$2^{O(s^2)}$. The exceptional count for bounded partial quotients is
$X2^{-\Omega(s^{3/2})}$. Subtracting it still leaves a candidate in
each band for all sufficiently large $s$.
[Original square bands and coprime count](../direct-circulant-fourier/COMPOSITE-OUTER.md)

The selector scans the prescribed finite intervals, tests coprimality and
tries all reduced numerators at a candidate base. It returns failure if a
band has no witness, so the caller can use the original finite fallback
without knowing the threshold. At most $O(X^2)$ Euclidean trials per
axis add $2^{O(s^3)}$ private setup work, which fits the source budget.
The unchanged intervals preserve the dyadic geometry, deficits and coprime
condition. This proves availability of the square catalogue for the one-pass
construction. The complete native multiplier has yet to run with these
new tables.
