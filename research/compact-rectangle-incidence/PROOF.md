# Incidence floor for compact interchange rectangles

Jerry Chen's adaptive interchanger uses a low-rank scalar transfer matrix, then
subtracts the off-diagonal entries by directed rectangles. For the rectangle
delivery, points on a common side have the same mutual Gram blocks as a point
has with itself. The opposite side uses the swapped orientation. This is the
contract in C2-6–C2-9, B2.1 and UP1–UP4. [Adaptive interchanger](../numerical-tape-overhead/proof/foundations/adaptive-interchange.md)
· [Label geometry](../numerical-tape-overhead/proof/foundations/characteristic-two-label-geometry.md)
· [Reserve preparation](../numerical-tape-overhead/proof/foundations/explicit-dyadic-geometry.md)
· [Shared-pencil delivery](../numerical-tape-overhead/proof/foundations/uniform-payload-shared-pencil.md)

## Statement

Let $q=2^t$ with $t\ge1$. Let $a,b$ be powers of two at least two. The inner
distance is $a$ and the outer distance is $b$. Write $h=2a-1$, $\ell=2b-1$,
$U=[q]^h$, and $N=|U|^\ell$. For $v,w\in U^\ell$, let $k(v,w)$ count coordinates
$i$ with $d_H(v_i,w_i)=a$. Call $(v,w)$ an edge if exactly $b$ outer coordinates
differ and every differing coordinate contributes to $k$. Let $P$ be the binary
matrix with ones on the diagonal and on these edges, and let
$r=\operatorname{rank}_{\mathbb F_2}P$.

Consider a cover of the directed edges by rectangles $L\times K$. On each side
require $k=0$ on all pairs there. Write $\lambda$ for the maximum number of
rectangles incident to any label on either specified side. The lower bound
applies to any such cover. Rectangles may overlap or also cover nonedges.
It therefore applies to the disjoint rectangle partitions used in the
interchanger.

Let $D$ be the dimension of a rational realization of the pairwise Gram
blocks $(1-k(v,w)/b)I_2+(k(v,w)/b)J$, where $J$ exchanges the two
coordinates. For a pencil of $m$ queries set
$F=D(1+\lambda)(1+mr/N)$ and $G=\log_2 F$. The following bounds hold.

$$
\begin{aligned}
B_a&=\sum_{j=0}^{a/2-1}\binom{2a-1}{j},\\
\lambda&\ge \left(\max\left\{q-1,\frac{\binom{2a-1}{a}}{B_a}\right\}\right)^b,\\
r/N&\ge q^{-ab},\qquad
D\ge(q-1)^{2a-1},\\
G&\ge \max\{ab/8,\ at/4,\ bt/4,\ \log_2 m-abt\}.
\end{aligned}
$$

With the source occupancy guard $mr\le N$, this gives
$G\ge ((\log_2 m)^2/128)^{1/3}$. The order $\Omega((\log m)^{2/3})$
also holds without the guard if the expression includes its rank factor.
In particular $F$ is unbounded even when both distances and the cover vary
with $m$. This is a lower bound on the factor in the published charge formula
UP4 and AI3–AI4. It does not give a lower bound on transitions taken by a
physical tape implementation.

A crossed-anchor partition gives an upper bound under the same Gram
contract. It has incidence
$\binom{2b-1}{b}\binom{2a-1}{a}^{b}(q-1)^b t^{b(a-2)}$,
a factor $t^b$ below the directed common-anchor count. The unchanged scalar
matrix means this saving applies to the incidence factor of the same
shared-pencil charge.

## Bound the opposite side of a rectangle

Fix an inner word $x$. Its distance-$a$ sphere has size
$H=\binom{h}{a}(q-1)^a$. Let $S$ be any subset of the sphere with no two
distinct words at distance $a$.

For each fixed support of the change from $x$, identify the $q-1$ alternatives
in each changed coordinate with $\mathbb Z/(q-1)\mathbb Z$. Simultaneous addition
of one in all changed coordinates partitions the choices into cliques of
size $q-1$. Two distinct choices in one clique differ in every changed
coordinate. At most one member of each clique lies in $S$, so
$|S|\le H/(q-1)$.

For a second bound, choose one non-$x_i$ letter independently and uniformly
for each coordinate $i$. A word of the sphere belongs to the resulting binary
cube with probability $(q-1)^{-a}$. Inside the cube every word is its
$a$-element support, and two words are at distance $a$ exactly when the
supports meet in $a/2$ coordinates.

On the supports of the members of $S$ in this cube, use the matrix over
$\mathbb F_2$ with entries
$\sum_{0\le j<a/2}\binom{|A\cap C|}{j}$. This is the indicator that
$|A\cap C|$ is divisible by $a/2$. Indeed the sum of all coefficients of
degrees below a power of two $s$ in $(1+T)^c$ over $\mathbb F_2$ is one
exactly when the low $\log_2 s$ bits of $c$ vanish. In fact $(1+T)^c$
factors as $\prod_{i:\,\operatorname{bit}_i(c)=1}(1+T^{2^i})$.
Each set has size $a$ and
two distinct sets in a $(2a-1)$-element universe meet in between one and
$a-1$ places. The only possible off-diagonal multiple is $a/2$, which
independence excludes. Thus this matrix is the identity. Each term is a
sum of rank-one incidence matrices of $j$-element subsets contained in both
supports. Its total rank is at most $B_a$. Taking the expected intersection
of $S$ with the cube gives $|S|\le (q-1)^a B_a$.

To bound the ratio uniformly, use
$\binom{2a-1}{a}=\binom{2a-1}{a-1}$. At $a=2$ the ratio is three. For $a\ge4$,
binomial coefficients below index $a/2$ drop by a factor at least three at
each preceding index. Hence $B_a\le(3/2)\binom{2a-1}{a/2-1}$. The successive
ratios at indices $j=a/2,\ldots,3a/4-1$ are $(2a-j)/j$. The first is three,
and each of the remaining $a/4-1$ ratios is at least $5/3$. All later ratios
up to index $a-1$ exceed one. Thus
$\binom{2a-1}{a}/B_a\ge (5/3)^{a/4}\ge 2^{a/8}$.

Now fix any label $v$ on a source side of a rectangle and count the true
neighbors of $v$ on the destination side. Split these neighbors by their
$b$ differing outer coordinates. In each part all other coordinates are
fixed. The projection to each differing coordinate is a subset of a
distance-$a$ sphere and contains no pair at distance $a$, by the same-side
condition on $K$. For $M=\max\{q-1,\binom{h}{a}/B_a\}$, each projection
has size at most $H/M$. Hence one rectangle can cover at most
$\binom{\ell}{b}(H/M)^b$ of the $\binom{\ell}{b}H^b$ edges from $v$.
Every label consequently has at least $M^b$ source incidences. The argument
with sides reversed gives the same conclusion for destination incidences.
The same lower bound holds for the mean incidence on either side.
It counts only true edges, so permitting nonedges and cancellation does not
improve this obstruction.

## The rank correction and address dimension

Write $I_q$ and $J_q$ for the identity and all-ones matrices on one letter.
For $s$ a power of two and $2s-1$ coordinates, take the polynomial
$\sum_{j=0}^{s-1}e_j(\delta)$ in the inequality bits $\delta$, as in C2-1.
It marks exactly distances zero and $s$. Substitute $\delta_i=1+z_i$,
where $z_i$ is the equality bit. A monomial in $i$ distinct $z$ variables
has coefficient
$\sum_{j=0}^{s-1-i}\binom{2s-1-i}{j}\equiv\binom{2s-2-i}{s-1-i}\pmod 2$.
The congruence follows by Pascal's identity. Set $c=s-1-i$. At $c=0$ the
coefficient is one. For $0<c<s$, the upper index is $s+(c-1)$ and its low
bits miss the least set bit of $c$. The coefficient is zero by the binary
expansion of $(1+T)^{s+(c-1)}$. Thus the surviving monomials have exactly
$s-1$ equality factors.

For the inner matrix this gives a sum of tensor products with precisely
$a$ copies of $J_q$, one for each unconstrained letter, and $a-1$ copies
of $I_q$. For the outer selector the same argument gives $b$ unrestricted
inner words and $b-1$ equality factors. Entrywise multiplication by the tensor
of inner selectors replaces each unrestricted factor by the inner matrix and
leaves each equality factor an identity. As a result $P$ is a sum of distinct
tensor monomials with $ab$ copies of $J_q$ and identities elsewhere. A monomial
chooses $b$ outer positions and $a$ letters in each of those positions.

Fix the set $T$ of $ab$ all-ones positions in one monomial. Restrict input
at each position of $T$ to the basis vector $e_0$ and read the coefficient of
$e_1$ there on output. Then every identity factor on $T$ gives zero and
every $J_q$ factor gives one. Only the chosen monomial survives, since all
monomials have the same degree. The resulting map on the remaining factors
is the identity of rank $q^{h\ell-ab}$. This proves $r/N\ge q^{-ab}$.

To bound $D$, use the Gram matrix of the differences of the two vectors
in each label pair. Restrict to the labels with one free inner word and all
other words fixed. The Gram matrix there is $2J_{|U|}-(4/b)A$, where $A$ is
the rational distance-$a$ adjacency matrix on $U$. On the tensor product of
the mean-zero subspaces in all $h$ letter coordinates, $A$ acts by
$(-1)^a\binom{h}{a}$. Each factor $J_q-I_q$ in its distance expansion acts
as $-1$, and each $I_q$ acts as one. The constant matrix acts as zero on this
subspace. The nonzero eigenvalue yields rank at least $(q-1)^h$, so every
rational realization needs dimension at least that large.

The incidence ratio yields $G\ge ab/8$. At $q\ge4$, $\log_2(q-1)\ge t/2$,
so the dimension and incidence give $G\ge at/2,bt/2$. At $q=2$,
$ab/8\ge\max\{a,b\}/4$. The rank bound also gives $G\ge\log_2 m-abt$.
Under the occupancy guard, $\log_2 m\le abt$. Now
$(abt)^2=(ab)(at)(bt)\le (8G)(4G)(4G)=128G^3$. Without that guard,
$\log_2 m\le abt+G$ and $G\ge1/2$, so
$\log_2 m\le 9\sqrt2\,G^{3/2}$.

## A partition with crossed anchors

For each inner distance-$a$ pair fix the support of its change and the
common letters outside it. Choose the first two coordinates of the support.
In the first, fix the source letter and allow every different destination
letter. In the second, fix the destination letter and allow every different
source letter. Partition distinct letters by their first differing bit in
each of the other $a-2$ positions. A pair of words fixes all the rectangle
descriptors uniquely.

A source varies only in the $a-1$ positions outside its fixed anchor,
and a destination has the same property at the other anchor. Consequently
same-side pairs are never far. On the two sides, each changed letter has
disjoint allowed sets. For a fixed side and word, the opposite anchor has
$q-1$ choices. Each bit-partitioned position gives exactly $t$ choices of the
first differing bit, with the prefix and orientation forced by the word.
This gives inner incidence $\binom{h}{a}(q-1)t^{a-2}$ on each side.

Use this partition independently in the $b$ changing outer coordinates.
The outer support and the common inner words elsewhere are forced by the
edge. The resulting product rectangles have $k=b$ across and $k=0$ within
either side. Each changing outer coordinate has disjoint nonempty inner word
sets on its two sides. These are the product, disjointness and Gram conditions
used in B2's reserve-only construction. In particular its stars still have
disjoint pivots, and the two anchor words at the distinguished outer
coordinate are distinct. The scalar matrix and individual label bases stay
fixed. Apply the same reserve construction to the new rectangle bases and
substitute the new incidence in UP4. The proof does not reprice the complete
numerical Walsh or multiplication controller.

## Finite controls

For $(a,q)=(2,4)$ the crossed-anchor construction covers all 1,728 directed
inner edges exactly once with 192 rectangles and nine incidences on each
side, compared with eighteen incidences in the common-anchor partition.
The largest independent subset of the quaternary inner sphere has size six.
The binary spheres at $a=2,4$ have independence numbers one and five.

For $(a,b,q)=(2,2,2)$ the full outer graph has 512 labels of degree 27 and
the scalar rank is 64. The inner distance-two graph on three binary
positions joins all distinct words of the same parity. Any two labels with
a common true neighbor have equal inner parity in each of their three
coordinates. If the labels are distinct, their mutual $k$ is positive.
Every admissible rectangle contained in the edge set thus has singleton
sides. The optimum incidence of an edge partition in this fixture is 27.
The replay also checks a nonsingleton rectangle with valid cross edges
and a violated same-side condition, and checks that deleting one tensor
monomial changes the scalar matrix.
