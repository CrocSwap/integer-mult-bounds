# Two-Walsh obstructions for short Fourier axes

## 1. Model and results

Let $F_a$ be the normalized Fourier matrix of the cyclic group of size $a$.
Its $(i,j)$ entry is $a^{-1/2}\exp(2\pi\mathrm{i}ij/a)$.
A selected-bit Walsh layer acts by the normalized real Walsh matrix on
each fibre obtained by fixing the unselected bits. Monomial unitaries
permute coordinates and multiply them by unit complex scalars.

The target in the first result is

$$
  T=F_a^{\oplus b}\oplus I_{M-ab},
  \qquad a\ge3\text{ odd},\quad b\ge1,\quad M=2^k\ge ab.
$$

It acts on the complete array of $M$ records, including every occupied
spectator. This is the single-axis operation needed inside the occupied-fibre
schedule of [Lemma 5.2](https://github.com/openai/math/blob/92b516ef8e2abf66c3db7aa31438d3010bc7956f/preprints/The-logarithmic-exponent-of-integer-multiplication-on-tapes-November-24-2026/build/integers.tex#L154).

**Theorem 1.** A circuit of at most two selected-bit Walsh layers with
arbitrary monomial unitaries before, between and after the layers has
operator-norm distance greater than $1/(64a^2M^4)$ from $T$.
The assertion also covers circuits using independently chosen real flat
orthogonal blocks of power-of-two sizes within a layer.

**Theorem 2.** Let $p$ be an odd prime and let $G=\mathbb F_2^k$.
Try to obtain a nonzero scalar multiple $\alpha F_p$ by selecting
$p$ rows and $p$ columns independently from a single XOR-circulant,
with arbitrary external unit phases. Allow relative entrywise error at
most $1/(10p)$ with respect to the common target entry magnitude.
If $A,B\subseteq G$ are the selected index sets, then, for $D=|A+B|$,

$$
    p^2\le D\,\frac{1+\sqrt{8D-7}}{2},
    \qquad D\ge (p^2/2)^{2/3}.
$$

In particular the ambient array must accommodate at least
$(p^2/2)^{2/3}$ records. If the circulant has operator norm at most one,
then $|\alpha|\le 2^{1/3}p^{-1/6}/(1-1/(10p))$.
If $A=B$, then $D\ge1+\binom p2$ and the corresponding amplitude bound
is $\sqrt{p/D}/(1-1/(10p))$. The size bounds allow arbitrary kernel
entries and never use the contraction hypothesis.

The second result covers a common-coordinate Walsh, diagonal, Walsh
core with free row and column reindexing at its two ends. It permits
leakage outside the compression. The first result allows any
intermediate permutation and requires the whole target operator.

## 2. Whole-array restoration

Absorb the first and last permutations into the input and output
partitions. Let $C$ be an input fibre of size $s$ and $R$ an output
fibre of size $t$. The middle monomial unitary sends $r$ of the
intermediate coordinates from $C$ to $R$. The $(R,C)$ submatrix has
the form $H_R E H_C$, up to outer phases, where $E$ is a phased
partial permutation with $r$ entries. Left multiplication by $H_R$
preserves column squared norms. The $r$ selected rows of $H_C$
each have entry squared modulus $1/s$. Thus every column of the
submatrix has squared norm $r/s$. Reversing the argument gives squared
norm $r/t$ for every row. This calculation includes identity
layers by taking singleton fibres.

Suppose the circuit operator $U$ is within
$\epsilon=1/(64a^2M^4)$ of $T$ in operator norm. Project any column
of each operator to $R$. The squared norm changes by at most
$2\epsilon$, since both projected columns have norm at most one.
Apply the same reasoning to rows using the adjoints.

For any active input column, its target squared norm in $R$ is
$j/a$, where $j$ counts the rows of its Fourier block in $R$.
For $0<j<a$, this fraction cannot equal $r/s$, since $a$ is odd
and $s$ is a power of two. The gap is at least $1/(as)>2\epsilon$.
Therefore the entire active output support is inside one output fibre.
Applying the row argument puts each complete active input support
inside one input fibre. Spectator columns and rows already have
single-coordinate support.

For a fixed $C$, the target squared norm of each column projected to
any $R$ is now either zero or one. Because all the circuit column norms
in that block are the same, and $4\epsilon<1$, all columns of $C$
must be supported in one common $R$. The squared norm $r/s$ is within
$2\epsilon<1/M$ of one, so $r=s$. The row argument gives $r=t$
and binds $R$ back to $C$. This pairs the fibres and makes the middle
map on each paired fibre a full permutation.

Choose a paired fibre containing an active block. Its columns consist
of whole active blocks of size $a$ and spectator columns. Since
$a$ does not divide the power of two $s$, at least one of these columns
is a spectator. Its target entry of modulus one gives a circuit entry
of modulus at least $1-\epsilon$. Drop the outer unit phases and
write that circuit entry as $s^{-1}\sum_{j=1}^s \sigma_j z_j$,
where $z_j$ are the middle phases and $\sigma_j\in\{1,-1\}$.
This form holds for every entry in the paired fibre with possibly
different signs. Rotate the anchor average to the positive real axis
by a unit scalar $\bar\gamma$. Then

$$
  \frac1s\sum_j |\bar\gamma\sigma_j z_j-1|^2
     =2\left(1-\left|\frac1s\sum_j\sigma_j z_j\right|\right)
     \le 2\epsilon.
$$

Cauchy–Schwarz bounds the change in every circuit entry, after replacing
$z_j$ by $\gamma\sigma_j$, by $\sqrt{2\epsilon}$. Every resulting
entry has modulus $u/s$ for an integer $0\le u\le s$.
On the active block, the target modulus is $1/\sqrt a$. Its gap to
any such value is at least $1/(2aM^2)$, since

$$
 \left|\frac1{\sqrt a}-\frac{u}{s}\right|
  =\frac{|s^2-au^2|}{as^2(1/\sqrt a+u/s)}
  \ge\frac1{2aM^2}.
$$

The numerator is a nonzero integer because $a$ cannot divide $s^2$.
But $\epsilon+\sqrt{2\epsilon}<1/(2aM^2)$, a contradiction.

## 3. XOR-circulant compression before restoration

An XOR-circulant has entries $c_{x+y}$ for $x,y\in G$. A normalized
Walsh conjugate of a diagonal is of this form, since the product of
two Walsh characters at $z$ is the character of $x+y$ at $z$.
An affine permutation between the two full Walsh transforms can be
absorbed into the exterior reindexing and phases using the action of
an invertible linear map on characters.

Let $f,g:\mathbb F_p\longrightarrow G$ be the two index injections,
with images $A,B$. Write $\zeta=\exp(2\pi\mathrm{i}/p)$ and
$\beta=\alpha/\sqrt p\ne0$. The compressed matrix is
$K_{ij}=r_i s_j c_{f(i)+g(j)}$, with unit phases $r_i,s_j$, and is
assumed to satisfy $|K_{ij}-\beta\zeta^{ij}|\le\delta|\beta|$ for
$\delta\le1/(10p)$.

We use products of three or four entries that agree identically for
$K$. They must also agree for the target. Indeed, each product of
$h\le4$ entries differs from its target by at most
$|\beta|^h((1+\delta)^h-1)\le5\delta|\beta|^h$.
Two distinct target products differ by at least
$2\sin(\pi/p)|\beta|^h\ge (4/p)|\beta|^h$, which exceeds the
combined product error. The factor of $5$ follows by bounding the
derivative of $(1+z)^4$ on $[0,1/30]$.

Fix $t\in A+B$ and set $S_t=A\cap(B+t)$. Each point of $S_t$
pairs one row index $i$ with the column index $j=\sigma(i)$
satisfying $g(j)=f(i)+t$. For matched indices the core is symmetric,
since the kernel argument is $f(i)+f(i')+t$. Each product of three
entries along a directed triangle of matched indices equals the
product along its reversal. Outer phases appear once for each row
and column on either side. Applying the preceding separation to the
target gives

$$
  i\sigma(j)+j\sigma(l)+l\sigma(i)
  =j\sigma(i)+l\sigma(j)+i\sigma(l)\quad\text{in }\mathbb F_p
$$

for any three distinct matched row labels $i,j,l$. Hence the points
$(i,\sigma(i))$ lie on one affine line. When there are at least two
matched indices that line has nonzero slope $v$, since neither
index repeats. Overlaps of size less than two need no line.

For two unordered pairs of distinct matched row labels
$(i,j),(l,m)$ having equal XOR sums, the following equality holds:

$$
  K_{i,\sigma(j)} K_{j,\sigma(i)} K_{l,\sigma(l)} K_{m,\sigma(m)}
  =K_{l,\sigma(m)} K_{m,\sigma(l)} K_{i,\sigma(i)} K_{j,\sigma(j)} .
$$

The kernel products agree because the off-diagonal XOR sums agree
and all diagonal kernel terms have argument $t$. The outer phases
cancel again. Substitute $\sigma(i)=vi+w$ into the resulting equation
for the target. The constant terms cancel and $v\ne0$ gives
$(i-j)^2=(l-m)^2$ in $\mathbb F_p$.

A repeated unordered pair sum of distinct points in $S_t$ would give
four distinct points whose sum is zero. All three opposite pairings
then have equal sums. Their four row labels consequently satisfy the
three squared-difference equalities. Orient the first pairing so
$i-j=l-m$, giving $i+m=j+l$. The pairing $(i,m),(j,l)$
has equal squared differences as well as equal sums. In odd
characteristic these determine the unordered pair, contradicting
distinctness. Thus every $S_t$ is Sidon in the sense that its sums
of unordered pairs of distinct points are all different.

The $\binom{|S_t|}{2}$ distinct sums, shifted by $t$, belong to
$A+B$ and differ from $t$. Hence $\binom{|S_t|}{2}+1\le D$.
There are $p^2$ row-column pairs, so
$p^2=\sum_{t\in A+B}|S_t|$.
The quadratic formula gives the stated inequality, and
$|S_t|\le 2\sqrt D$ gives the power bound. When $A=B$, take
$t=0$ and $|S_0|=p$.
If the circulant is a contraction, one column gives
$\sum_x |c_x|^2\le1$. Each of the $D$ positions in $A+B$
has at least one observed entry and thus modulus at least
$(1-\delta)|\alpha|/\sqrt p$. This proves the amplitude bounds.

## 4. Consequences for the caller

The whole-array obstruction applies even to wider Walsh calls than
Lemma 5.2 uses. For local blocks of polynomial size in the address width
$k$, its inverse-polynomial operator gap exceeds the exponentially
small accuracy required in the published caller for all sufficiently
large $k$. It therefore survives replacing an exact two-layer
identity with a uniformly accurate unitary approximation in that model.

The compression obstruction rules out constant space inflation for a
single XOR-circulant core as the prime axis grows. Its amplitude bound
also rules out the constant-amplitude promise used in the source's
fixed-number reflection repair, even with larger space. With an exact
compression, its rotation angle is $\arcsin|\alpha|$. The stated reflection
sequence requires $(2J+1)\arcsin|\alpha|\ge\pi/2$ to reach the active
space, so it needs $\Omega(p^{1/6})$ iterations in this model. The result
allows different active sets and arbitrary external phases. It gives
no depth bound for a repaired circuit with a different core, three or
more layers, or a compression using a non-affine intermediate
permutation. It gives no tape-time lower bound or new multiplication
saving.
