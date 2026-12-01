# One check arm for rational Walsh repair

## The repair identity

Fix a common spectral conversion $U$ on the address space of each row.
In these coordinates the target $F$ acts on all rows by the same scalar
$z$, which can depend on frequency. The predictor $P$ and the guard $G$
each act diagonally on the rows at that frequency, with entries $p_i$
and $g_i$. Let $J=\{i:g_i\ne0\}$. Assume $|J|\le s$, $p_i=z$ off $J$,
and every $g_i$ on $J$ is a unit. The input rows are arbitrary.

Let $H$ have $s$ rows and $W$ columns, with $H_{\ell i}=(i/W)^\ell$.
Assume $W$ and all nonzero node differences are units. For $j=|J|$,
let $V_J$ be the first $j$ rows of $H$ restricted to the columns in $J$,
in one fixed order. Its Vandermonde determinant is a unit. Use the zero
table when $j=0$.

1. Compute $PX$ and $GX$. Convert the $s$ rows of $HGX$ into spectral coordinates.
2. At each frequency take the first $j$ entries $b$ of the converted checks.
   Apply the following map and pad the result to $s$ entries.

   $$
   a=V_J^{-\mathsf T}\operatorname{diag}_{i\in J}
         \left(\frac{z-p_i}{g_i^2}\right)V_J^{-1}b .
   $$

3. Invert the conversion on those $s$ rows and lift by $H^\mathsf T$.
   Call the ordinary lift $Z$. Return $PX+GZ$.

Indeed, $V_J^{-1}b=(g_i\widehat X_i)_{i\in J}$. The lift satisfies
$\widehat Z_i=(z-p_i)\widehat X_i/g_i$ on $J$. Off $J$ the guard kills
the lift. Thus $P\widehat X+G\widehat Z=z\widehat X$ on every row.
The support of $G$ can strictly contain the defects, since $p_i=z$
gives a zero summand even on the support. The identity also holds over
a composite modulus under the same unit conditions.

The upstream Hermite repair and the archived rational division repair
convert $HPX,HX$ and return $a,za$. Here the same guard suppresses the
good rows before projection and after lifting.
[Upstream Hermite repair](https://github.com/openai/math/blob/92b516ef8e2abf66c3db7aa31438d3010bc7956f/preprints/The-logarithmic-exponent-of-finite-Fourier-transforms-November-24-2026/build/repair.tex) · [Archived two-arm repair](../numerical-tape-overhead/proof/foundations/pairwise-newton-division.md)

## Source window and shared Newton calculation

Use Jerry Chen's numbered binary shifts with $W=2^y$, $m=W-1$, $y\ge6$.
Seed $i\in\mathbb F_2^y$ shifts the query bits by $\beta_a(i)=a\cdot i$,
where $a$ runs over the $m$ nonzero labels. At a key $k\in\mathbb F_2^m$,
let $c_i=|k+\beta(i)|$. The source count pencil $C_i$ has spectral
value $c_i$. The target multiplier is $z=(-1)^{|k|}$.

Set $s=W/2^b$ for $b=3$ or $4$, $B=\lceil\sqrt{2^{b-2}m}\rceil$,
$d=2B$ and $u=(m+1)/2-B$. These parameters give $d\le m$,
$1\le u$ and $u+d-1\le m-1$. For example,
$m\ge63$ implies $2\sqrt m\le(m-3)/2$, so $B\le(m-1)/2$.
Use the $d$ counts from $u$ through $u+d-1$. The predictor and guard are

$$
p_i(c)=(-1)^{u-|\beta(i)|}\sum_{h=0}^{d-1}(-2)^h\binom{c-u}{h},
\qquad
g(c)=\prod_{h=0}^{d-1}(c-u-h).
$$

The binomial theorem gives $p_i(c_i)=z$ in the window.
The guard vanishes exactly there among integer counts.
For any fixed $k$ the distinct nonzero labels give pairwise independent
shifted bits over the seeds. The mean count is $m/2$ and the mean squared
deviation is $m/4$. Outside the window $|c_i-m/2|\ge B+1/2$. The fraction
outside is at most $m/[4(B+1/2)^2]<2^{-b}$. Thus at most $s$ rows require
repair at any key, including at the rounded window boundaries.

Compute the ordinary Newton vectors $\binom{C-uI}{h}X$ in increasing $h$.
Each increment takes one count pencil and a scalar division by $h$.
Accumulate the signed sum through $h=d-1$ in one bank, then multiply
the last vector by $d!$ to obtain $GX$. This takes $d$ count pencils on
$W$ rows. After the return, run the same ladder from $Z$ for another $d$
pencils. The fixed projections and lifts have polynomially many coefficients
in $m$ and can be applied by aligned scans with a bounded number of banks.

A direct attempt to replace $HPX,HX$ by $HX$ loses the error.
At key zero, row zero is defective and all other rows agree. Indeed
$c_0=0<u$ and the Newton terms at this negative offset are positive
before the fixed sign, so $|p_0|>1$. All other seeds have count $W/2$.
The $s$ columns numbered 1 through $s$ span the check space. Therefore
an input with row zero equal to one can cancel its raw check with
values in those $s$ good rows. It has the same raw check as zero input
and needs a nonzero correction on row zero.
Another attempt uses $P^2-I$ as the guard. The source's
Newton sum satisfies $p_i\equiv z\bmod 4$, since only its terms of degrees
zero and one contribute modulo four. Thus $P^2-I$ has exactly the defect
support over the rationals. That route needs four old predictor evaluations
to compute $PX$, $P^2X$ and $P^2Z$. The falling factorial shares the source
count ladder with $P$.

## Exact modular coefficients

Put $L=m!$. At a supported count, all $d$ factors in $g(c)$ have the same
sign and their absolute values are distinct integers between 1 and $m$.
Thus $|g(c)|\mid L$. The row of $V_J^{-1}$ indexed by $i$ consists of the
coefficients of $\prod_{a\in J\setminus\{i\}}(WX-a)/(i-a)$.
Its absolute denominator product divides $i!(m-i)!$, which divides $L$.
It follows that $LV_J^{-1}$ is integral and every table denominator
divides $L^4$. In particular the repair specializes to any modulus
congruent to one modulo $2L$. The Newton gaps can be zero and are never
inverted. The source rectangle weights and check powers still need
their alignment divisors for the physical scalar port.

For that port let $t$ be the source free-rectangle degree. One common
divisor for all node scalars is

$$
D'_m=2(2^t t!)(2d!)\,W^s L^4.
$$

The factor $2d!$ covers divisions by $2$ and by $h$ when those are fused
in the count ladder. As in the source, apply a rectangle weight and a
Newton weight as separate scalar instructions. The remaining new scalar
$d!$ is integral. With $t,d\le m$, $s\le W/8$ and $\log_2 L\le my$, the
divisor and every elementary numerator and denominator fit in
$8W(y+2)$ bits. In the table, each coefficient of $V_J^{-1}$ has magnitude
at most $(2W)^{j-1}$. Also $|z-p_i|\le2W(2W)^m$ and $|g_i|\ge1$.
Even the sum of magnitudes of the unreduced numerator terms is at most
$L^4 j(2W)^{2(j-1)}\,2W(2W)^m$. For the other scalars, free weights use
at most $t$ factors bounded in magnitude by $2m$, and their charged
finite differences add at most $2^t$ to that magnitude factor. Check
powers are at most one. The node divisor and elementary scalar widths
are therefore $O(m\log m)$ without a product of all possible gaps.
At each actual key, enumerate the supported seeds, multiply the integer
Lagrange factors $WX-a$, and compute the scaled inverse rows with exact
division. For $L^4$ times the table, the contribution from $i$ is the
outer product of its two scaled inverse rows multiplied by
$(z-p_i)(L/g_i)^2$. This takes polynomial work in $m$, with no need for a
table of all keys. On the unchanged spatial width chain the new divisor
and elementary widths fit the previous $5W^2(y+2)$ and $8W^2(y+2)$
bounds, respectively. The previous residue-width guards still suffice.
[Source divisor and aligned scalar port](../numerical-tape-overhead/proof/walsh-aligned-denominators.md)

## Occupied child volumes

Let $P_{\rm lab}$ be the source routing label count, $R$ the per-row
spatial call-volume bound of one count pencil and $A$ the direct leaf's
axis count. A parent bank has order $[c][\ell][i][\omega]$, with $c<C$
a copy index, $\ell<P_{\rm lab}$, $i<W$ and $\omega$ the unchanged address
and record coordinate. A projected bank has order $[c][\ell][r][\omega]$,
$r<s$. For $C$ divisible by $W/s$, reinterpret the flat index
$(cP_{\rm lab}+\ell)s+r$ as a base-$W$ seed, a base-$P_{\rm lab}$ label
and a copy index less than $Cs/W$. The physical strides agree, including
any outer prefix and all occupied $\omega$ coordinates. The inverse
interpretation returns exactly the checks of each parent. Reinterpreting
the indices takes no extra record movement after the projection scans.

At depth $h$ a sufficient leading batch divisor is
$W P_{\rm lab}(W/s)^h$. The two conversion phases each use $s/W$ of the
parent volume. The full bound on the spatial child mass per incoming
volume is therefore

$$
2dR\sum_{r=0}^{h-1}(2s/W)^r+A(2s/W)^h .
$$

The first term includes both ladders. The second pays every direct leaf
with multiplicity. This uses the predecessor's count-pencil delivery
and direct leaf on independent rows.
[Source spatial child count](../numerical-tape-overhead/proof/walsh-child-clock.md) · [Source physical joins](../numerical-tape-overhead/proof/walsh-joins.md)

- **Keep the same batch divisor.** Set $s=W/8$. The one-arm bank
  has the same volume as the old two-arm bank. Keep $h=\lceil y/4\rceil$.
  The new degree $2\lceil\sqrt{2m}\rceil$ replaces the old
  $2\lceil2\sqrt m\rceil+1$ per direction. The direct-leaf term stays
  the same and the predictor term is strictly smaller. Its ratio to
  the old term tends to $1/\sqrt2$.
- **Halve the conversion volume.** Set $s=W/16$. The sum of the two
  conversion fractions is now $1/8$. Use $h'=\lceil2h/3\rceil$ so that
  $8^{-h'}\le4^{-h}$ and $h'\le h$. The direct-leaf term is at most the
  old term. The predictor term is strictly lower, term by term, and
  its ratio tends to $6/7$. The new leading divisor divides the old one
  whenever $h\ge6$, since $4\lceil2h/3\rceil\le3h$ in that range. This
  covers the source adaptive arities.

Both comparisons cover the complete finite spatial child-volume bound
with the same address pencil. All spatial children keep the same width
$f$, so multiplying by the common $\sqrt{f/a}$ for parent width $a$
preserves the comparisons. Ordinary compiler scans, memory lifetimes and
physical transition counts need a new local implementation and metering.
The routing overhead $R$ remains in the bound. The full multiplication
clock and the exponent-$1/2$ endpoint remain open.
