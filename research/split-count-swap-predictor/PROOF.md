# Factoring the binary swap count predictor

Let $Q_1,\ldots,Q_m$, $m\ge2$, be commuting involutions with a
common eigenbasis over the field specified below. Write $F=\prod_jQ_j$.
The target is $F$ on an entire batch of independent input rows. A pencil
stage has form $A_0\otimes I+\sum_j A_j\otimes Q_j$, with the matrices
acting on batch rows.

**Theorem.** For an odd prime $p$ chosen in $D<p\le2D$, where
$D=O(\sqrt{m\log m})$ is defined below, there is an exact batch over
$\mathbb F_p$ with $O(m^7D)$ independent rows, at most $4D$ pencil
stages, and a single spectral table on at most $1/m^3$ of the batch.
The row descriptor has polynomial size. One deterministic compiler takes
$2^{O(m)}$ bit operations. A second compiler takes $m^{O(\log m)}$
bit operations and gives $m^{O(\log m)}$ independent rows, with the
same depth and repair fraction. Both compute the spectral table at a
given sign pattern in time polynomial in the batch width and $m$.

The bounded-width change is to factor the one-variable count polynomial
over the base field and execute each irreducible on row blocks sized to
its own degree. Each completed factor is scalar on its full blocks
and the identity on its remainder. The known remainder enters the
same spectral correction as the atypical shift rows.

## 1. A count window and its factored pencils

Let $r=\lceil\log_2m\rceil$, $a=\lceil\sqrt{4m(r+1)}\rceil$,
$u=\max(0,\lfloor m/2\rfloor-a)$, $v=m-u$, and $D=v-u$.
Then $2\le D\le m$ and $D=O(\sqrt{m\log m})$. Bertrand's postulate
gives a prime $D<p<2D$. Choose it by trial division. A joint
frequency has signs $(-1)^{x_j}$, with $x\in\{0,1\}^m$.
For a fixed shift $\beta$, define the affine query
$$
 C_\beta=\left(\frac m2-u\right)I
             -\frac12\sum_{j=1}^m(-1)^{\beta_j}Q_j .
$$
Its eigenvalue at $x$ is $k=|x\mathbin{\oplus}\beta|-u$ reduced
modulo $p$. In $\mathbb F_p[t]$ let
$$
 P_D(t)=\sum_{h=0}^D(-2)^h\binom{t}{h}.
$$
The denominator $h!$ is invertible, and the coefficient of $t^D$
is nonzero. For integers $0\le k\le D$ the sum equals $(-1)^k$
by the binomial theorem. Thus on $u\le|x\oplus\beta|\le v$,
the eigenvalue of $(-1)^{u+|\beta|}P_D(C_\beta)$ is
$(-1)^{|x|}$.

Factor $P_D=\lambda\prod_i f_i$, monic irreducibles with multiplicity,
with $d_i=\deg f_i$ and $\sum_i d_i=D$.
Construct $K_i=\mathbb F_p[t]/(f_i)$ and let $\alpha_i$ be the class
of $t$. For one block of $d_i$ independent rows let
$M_{i,j}$ denote the base-field matrix of multiplication by
$\alpha_i^{p^j}$, $0\le j<d_i$.
On this block perform the $d_i$ pencils
$$
 I_{d_i}\otimes C_\beta-M_{i,j}\otimes I .
$$
At any frequency these commute and their product is
$f_i(k)I_{d_i}$. Indeed, over $K_i$ the conjugates
$\alpha_i^{p^j}$ factor $f_i$, and multiplication by a base
scalar on $K_i$ is scalar on every coefficient. This identity also
holds after extending the base field or applying the affine operator
in place of $k$.

Take $L=4m^3D$ rows for each shift. For factor $f_i$ tile the first
$d_i\lfloor L/d_i\rfloor$ rows with these blocks and leave the suffix
alone for all $d_i$ stages. The completed factor preserves each
individual row, even when the next factor uses a different partition.
In particular, all rows except at most the final $D-1$ receive the
full factor product. Apply the leading coefficient and shift sign by
a pointwise row scaling. Use the same factor order across all shifts
so the whole batch takes $D$ pencil stages. There are no promised
zeros and no splitting-field degree appears in $L$.

Polynomial factoring here has polynomial cost in $D,p$. For instance,
apply square-free decomposition via derivatives and gcds. The degree
bound $D<p$ excludes nonconstant factors with zero derivative.
On a square-free part $g$, the base-field nullspace of
$h\mapsto h^p-h\pmod g$ consists of the independent base-field scalars
on the irreducible components. Use every basis vector $h$ and all
$b\in\mathbb F_p$ to split by gcd with $h-b$. The basis distinguishes
each pair of components and hence this collection of splits resolves
all factors. Modular powering and multiplication give the conjugate
matrices of each factor in polynomial time.

## 2. Two shift compilers

For an independent uniform shift, the count is binomial with parameters
$m,1/2$ at every $x$. Write $q$ for the probability of missing
$[u,v]$. If the window is the whole range, $q=0$. Otherwise a miss
implies deviation greater than $a$. The standard Hoeffding bound
gives $q\le2\exp(-2a^2/m)\le1/(16m^4)$.

**Polynomial width.** Take $B=4m^4$ shifts with repetitions allowed.
For each frequency $x$ let $N_x$ count the shifts missing the
window. For an independent uniform list,
$$
 \mathbb E\sum_x\binom{N_x}{m}
       =2^m\binom Bm q^m
       \le 2^m(Bq)^m\le2^{-m}<1.
$$
The potential is a nonnegative integer on a complete list. To choose
the list deterministically, start with an empty prefix and choose
each shift to minimize the conditional expectation. For a tentative
prefix with current count $n_x$ and $R$ shifts left, its contribution is
exactly
$$
 \sum_{j=0}^m\binom{n_x}{m-j}\binom Rj q^j .
$$
The expression counts $m$-subsets of exceptional shifts by the
number lying in the suffix. Compute $q$ by summing binomial
coefficients with denominator $2^m$. For each of the $B$ choices
scan the $2^m$ candidates and evaluate the potential by a $2^m$
frequency scan. Every number used has polynomial bit length in
$m$, and the counts can be recomputed from the kept prefix.
Averaging guarantees a candidate with conditional expectation no
larger than the current one. The completed list has $N_x<m$ for
every $x$, hence exceptional shift fraction at most $1/(4m^3)$.
The setup uses $2^{O(m)}$ bit operations and polynomial workspace.

**Quasipolynomial setup.** Let $b=\lceil\log_2(4m^3)\rceil$.
Then $b\le4(r+1)$, so $a^2\ge mb$. Take the full seed list of
$2b$-wise independent shifts by evaluating every polynomial of
degree less than $2b$ at $m$ distinct points in
$\mathbb F_{2^{\lceil\log_2m\rceil}}$, then taking one fixed nonzero
linear bit of each evaluation. For any set of at most $2b$ points,
interpolation makes the evaluations jointly uniform, including
when $2b>m$. At fixed $x$, the signs of $x\oplus\beta$ retain
this independence. If $S$ is their sum, the moment satisfies
$$
 \mathbb E S^{2b}\le (2b-1)!!\,m^b\le(2bm)^b.
$$
Indeed each nonzero moment term uses each index an even number of
times, so its positions admit a pairing of equal indices.
A miss has $|S|>2a$, giving fraction at most
$2^{-b}\le1/(4m^3)$. The seed list has
$B\le(2m)^{2b}$ shifts and can be enumerated in time polynomial in
that list length and $m$. The field itself has at most $2m$
elements, so direct irreducible search suffices.

## 3. Correction and charged boundary

Before any extension packing, put $W=BL$ and
$s=W/(2m^3)=2BD$. At every frequency the containing exception set
$J$ is the union of all rows of the bad shifts and the last
$D-1$ rows of every shift. Its size is at most
$$
 \frac{BL}{4m^3}+B(D-1)<2BD=s .
$$
The completed predictor is diagonal at every frequency. This holds
on $J$ as well, since every tile finishes scalar and every suffix
finishes untouched by that factor.

Use the November 24 Fourier companion's full-rate Hermite repair
with $\ell=2$. For clarity, in a field with $W$ distinct check
nodes let $H$ be the $s$-row Vandermonde on those nodes. Convert
the checks $HPX,HX$ into spectral coordinates. For target sign
$z$, subtract $zH\widehat X$ from $H\widehat{PX}$ to recover
the checks of the supported error $e=(P-z)\widehat X$.
Invert the first $|J|$ Vandermonde rows on $J$ to obtain $e_J$.
Let $g(y)=(3y-y^3)/2$. Its identity
$$
 g(y)-z=(y-z)^2(-y-2z)/2
$$
gives the table's output $a,za$, where
$(H^\mathsf{T}a)_i=(-p_i-2z)e_i/2$ on $J$ and $p_i$
is the predictor multiplier. A transpose solve supplies $a$,
with its final $s-|J|$ entries zero. Convert back and lift by
$H^\mathsf{T}$ to get $Z,FZ$. The ordinary output is
$g(P)X-PZ+FZ$. Its spectral error vanishes on $J$ by the solve
and off $J$ by $p_i=z$. The already available $PX$ reduces
the count to four applications of $P$, hence $4D$ pencil stages.

Compute $J,p_i$ from the shifts and factors at the given frequency.
Both Vandermonde solves and all local matrix arithmetic are polynomial
in $W,m$ and the field representation size. Use an extension of
degree $e=\lceil\log_p W\rceil$ for the check nodes. Construct it
by bounded monic enumeration and trial division, polynomial in
$p^e\le pW$. The predictors use base-field matrices on extension-valued
rows, so their identities still hold. Expanding every extension row
into its $e$ coefficients applies the target separately to each
base-field component and multiplies both batch and table widths by
$e$. Since $p>D$ and $D\ge\min(m,2\lfloor\sqrt m\rfloor)$,
$e=O(1)$ for the polynomial list and $e=O(\log m)$ for the
quasipolynomial list. The resulting base-field widths and setup bounds
are those of the theorem. Store formulas and the shift list, or
generate the individual pencil slices. A full table over the joint
sign patterns is unnecessary.

The spectral table width is $2s=W/m^3$ before component expansion.
For the original disjoint address swaps, each converted row needs at
most $m$ single swaps in either direction, so $4s$ conversions
cost at most $2W/m^2$ swaps in this accounting. The cost of delivering
the new pencil slices through the physical shared label geometry is
a separate requirement.

## 4. Why the affine count does not give a fixed-prime compiler

For a fixed odd $p$, a block predictor that depends only on its
shifted count modulo $p$ has a large average rank error on the
full binary sign cube. This restriction permits arbitrary square
matrices within each shift block. Absorb the shift sign in the
predictor and let $A_j,B_j$ be the probabilities of residue $j$
with even and odd counts, respectively. If the block has width
$L$, then
$$
 \operatorname{rank}(M_j-I)+\operatorname{rank}(M_j+I)\ge L
$$
because the difference is $2I$. The average deficit per row is
at least $\sum_j\min(A_j,B_j)$. This conclusion holds for every
shift list because a uniform frequency makes the count binomial for
each shift individually.

Let $\omega=\exp(2\pi i/p)$. The discrete Fourier coefficients of
$\Delta_j=A_j-B_j$ are
$((1-\omega^k)/2)^m$, by the binomial theorem. Parseval and
Cauchy–Schwarz therefore give
$$
 \sum_j|\Delta_j|
     \le\sqrt{p-1}\,\cos(\pi/(2p))^m .
$$
In particular some frequency has rank deficit at least the fraction
$(1-\sqrt{p-1}\cos(\pi/(2p))^m)/2$ of the whole batch. This
approaches $1/2$ for fixed $p$, so such predictors cannot meet
the inverse-cube exception allowance for all $m$. This calculation
uses the full binary sign cube, which the paper realizes using
a two-element orbit in each disjoint swap. It is specific to the
residue-only block predictor. Integral count formulas over small
characteristic can depend on more of the sign pattern.
