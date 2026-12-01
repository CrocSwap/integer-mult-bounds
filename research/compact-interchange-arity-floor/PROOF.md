# An accumulated lower bound for the compact interchanger

Write all logarithms in base two and put
`Phi(x) = (x^2 log(x+2))^(1/3)`. Jerry Chen's
[#8103](https://github.com/CrocSwap/integer-mult-bounds/pull/8103) asks whether
tighter accounting can reduce the accumulated excess to a logarithm of the
logarithmic field width. For the retained schedule, the accumulated native
cost has the same order in the log overhead as its upper bound.

**Theorem.** For a positive ternary field width $e$ and incoming bit volume
$V$, every execution using the schedule below takes at least

$$
V\sqrt e\,2^{\Phi(\log e)/64}
$$

transitions. The bound permits a fresh admissible arity and geometry at every
call, different choices in different children, and early leaves using the
same direct routine. It also permits a sequential split into any number of
unequal full-volume subinterchanges. With the retained guarded CRT caller,
the complete multiplication schedule takes at least
$n\sqrt{1+\log n}\,2^{c\Phi(\log(1+\log n))}$ transitions for some
absolute $c>0$ and all
sufficiently large $n$.

## Schedule and scope

The native node uses $m\ge4096$ equal-width main field pairs, $2a$ reserve
pairs with $a\le m$, and $d\ge2$ a power of two. Let $h=2d-1$, $q=2^t$ with
$t\ge1$, and $N=q^{h^2}$. The binary scalar transfer marks the diagonal
and pairs differing at precisely $d$ of the $h$ inner words, by exactly
$d$ letters in each changed word. Its rank $r$ obeys $mr\le N$. Main rows
are padded by a factor at least one, then packed bijectively into scalars.
The finite word uses the order-three reduction, the power-of-two window
predictor, and the two-pass pencil's explicit reserve preparation. The
native port executes the spatial children sequentially at their actual
bit volumes. [Native dispatcher](../numerical-tape-overhead/proof/node-integrated.md#node-dispatcher-and-data-bearing-calls)
· [Child volume](../numerical-tape-overhead/proof/child-volume.md)

Keep the product partition by changed outer words, changed inner letters,
equal values, and both ordered distinct letters at the first changed
position of each affected inner word. For each subsequent changed letter
position, the two side sets of a directed cut are disjoint and their
rectangles partition the ordered distinct letter pairs. Each complete
rectangle uses the Cartesian product of the chosen cuts. The source uses
first differing bits. The proof allows a different directed cut partition
at every unanchored letter position and for every choice of the fixed
positions and letters. [Original rectangle directory](../numerical-tape-overhead/proof/compiler-labels.md#one-canonical-code-per-rectangle)

The lower bound requires the two-pass
schedule's separate full-group preparation and return for each incidence,
with the prescribed occupied early-to-late reserve exchanges. A changed
procedure can share preparations, change the cut structure, trade a
recursive exchange for a different address map, or avoid the guarded CRT
caller. The theorem gives no bound for those procedures. It does not use
the upper charge $D(1+lambda)(1+mr/N)$ as a lower bound.

## 1. The rank guard and the paid incidences

Choose $d$ outer positions and $d$ inner letter positions in each. In a
submatrix of the scalar transfer, set all these $d^2$ coordinates to zero
on the source and one on the destination. Index all other coordinates
identically and let them vary freely on both sides. Each pair in the
submatrix already has its $d^2$ required differences. Any additional
difference invalidates the edge, so the submatrix is an identity with
$q^{h^2-d^2}$ rows. Writing $s=\log m$, the occupancy guard gives

$$
q^{-d^2}\le r/N\le 1/m,\qquad d^2t\ge s.
$$

Every nonempty rectangle has at least one difference coordinate $E$ in
its reserve basis. In the explicit star-and-cross construction the cross
vector has primal $z$ coefficient $-2$ and every star has zero primal $z$
coefficient. The cross vector thus contributes an independent coordinate,
also modulo the native radix. The source preparation moves the entire
$E$ list from early reserves into occupied late reserves. Its inverse
moves the list back. The literal list issues an equal-width child
exchange per moved coordinate. For an incoming pencil volume $U$, each
source or destination incidence therefore issues at least one spatial
child of volume $U/N$. Count the source preparations and only the first
of the two destination returns. Discard all rank conversions, extra
geometry calls and the second destination return. The retained mass
divided by $U$ is at least

$$
M=\frac1N\sum_{L\times K}(|L|+|K|).
$$

The inverse exchange runs for every occupied destination group, including
one that holds zero values. The list is issued by shape, with the
coarse rows grouped into the same argument. [Reserve basis and movement](../numerical-tape-overhead/proof/foundations/explicit-dyadic-geometry.md#5-the-crucial-preparation-is-reserve-only)
· [Elementary list](../numerical-tape-overhead/proof/compiler-geometry.md#three-basis-constructors)
· [Two-pass schedule](../numerical-tape-overhead/proof/foundations/uniform-payload-shared-pencil.md#3-first-pass-negative-deliveries-and-the-entire-rank-gather)
· [Actual group volume](../numerical-tape-overhead/proof/compiler-events.md#weighted-recursive-invoice)

Write $J=\binom{h}{d}^{d+1}$ for the number of choices of the outer and
inner supports. For every source label and each of the $J(q-1)^d$ choices
of supports and opposite anchor letters there is a true neighbor. That
neighbor forces a distinct incidence for that source across the choices.
As $\binom{2d-1}{d}=\prod_{i=1}^{d-1}(d+i)/i\ge2^{d-1}$, this gives

$$
\log M\ge \log\big(J(q-1)^d\big)\ge d^2-1+d(t-1). \tag{1}
$$

For the literal first-differing-bit directory, the stronger exact
weighted contribution from source preparations alone can also be
computed. With a fixed source label, choose its $J(q-1)^d$ support and
opposite-anchor settings. At each of the $d(d-1)$ other changed letters,
the first differing bit can occupy any of $t$ positions. The free
suffix has size in $\{1,2,4,\ldots,2^{t-1}\}$. For an affected inner
word, the two side sets have the same size $S_i$, a product of $d-1$
such sizes. There are $2(S_i-1)$ stars for that word and one cross
coordinate per outer rectangle. Thus the weighted mean for just the
explicit early-to-late exchanges in source preparations is

$$
J(q-1)^d t^{d(d-1)}
 \left(1+2d\left[\left(\frac{q-1}{t}\right)^{d-1}-1\right]\right).
\tag{2}
$$

Equation (2) counts those issued calls only. The more general argument
below uses (1) and also counts destination returns.

## 2. Allow other product cuts

For one unanchored letter position let $\mathcal A_x$ be the cuts that
contain letter $x$ on the source side and $\mathcal B_x$ those that contain
it on the destination side. They are disjoint for each $x$. For distinct
$x,y$, both $\mathcal A_x\cap\mathcal B_y$ and
$\mathcal A_y\cap\mathcal B_x$ are nonempty. In a random permutation of
cut IDs, the events that all of $\mathcal A_x$ precedes all of $\mathcal B_x$ are mutually exclusive. Two crossed IDs
would each have to precede the other. These events have probabilities
$\binom{|\mathcal A_x|+|\mathcal B_x|}{|\mathcal A_x|}^{-1}$.
By Jensen's inequality the mean over letters of the logarithm of the
binomial coefficient is at least $\log q=t$. This is the permutation
proof of the set-pairs inequality in this setting. [Bollobás, *On
generalized graphs*](https://doi.org/10.1007/BF01904851)

For positive $v\le w$,
$\log\binom{v+w}{v}\le v(\log(exp(1))+\log(1+w/v))\le4\sqrt{vw}$.
The first inequality follows from $v! \ge (v/exp(1))^v$. For the
second, $2\sqrt z-\log(1+z)$ is nonnegative and increasing for $z\ge1$.
Cauchy–Schwarz now gives $a_i b_i\ge(t/4)^2$ for the mean source and
destination degrees $a_i,b_i$ of cut family $i$.

Fix the support, equal letters and ordered anchors. There are
$p=d(d-1)$ freely cut positions. The sum of source and destination
incidence counts over all their Cartesian cuts is

$$
q^p\Big(\prod_i a_i+\prod_i b_i\Big)
\ge 2q^p(t/4)^p .
$$

Sum over the $J$ support choices, the $q^{h^2-d^2}$ choices of equal
letters, and the $[q(q-1)]^d$ ordered anchors, then divide by $N$.
This gives $M\ge2J(q-1)^d(t/4)^p$. For small $t$, use (1).

In fact $\log M\ge\Phi(s)/32$ for every $s\ge12$. If $t<16$, then
$d^2>s/16$. Equation (1) gives at least $3s/64$, and $\Phi(s)\le s$.
If $t\ge16$ and $t<s^{1/6}$, (1) is at least $(3/4)s^{5/6}$, while
$\log(s+2)\le4\sqrt s$ gives $\Phi(s)<2s^{5/6}$. In the remaining
case the two bounds give

$$
\log M \ge \max\left\{\frac{s}{2d},\frac{d^2\log s}{24}\right\}.
$$

Here $t-1\ge t/2$, $d^2t\ge s$, and
$p\log(t/4)\ge(d^2/4)\log t$. Cube the maximum by multiplying the
square of its first entry by the second. Since
$\log(s+2)\le2\log s$ for $s\ge12$, it is at least
$\Phi(s)/192^{1/3}>\Phi(s)/6$.

## 3. At least a square root's worth of swap pencils

The prescribed window length is the least power of two
$T\ge10\lceil\sqrt m\rceil+1$, with $D_p=T-1\le m$ and
$u=m-\lfloor D_p/2\rfloor$. The shift family includes the all-zero
shift. Restrict every order-three spectral key $k_j$ to $1$ or $2$,
and put $k_j=1+x_j$ with $x_j\in{0,1}$. Both keys occur on every
positive-width pair, independently between pairs. On a row of the
zero shift, the forward predictor is scalar multiplication by

$$
p(x)=\omega^{u+((m+\sum_j x_j-u)\bmod T)}
$$

over the characteristic-two data field. Use its scalar entry from
any one such module row to itself. Restrict to $D_p$ Boolean
variables by setting the rest to zero. The coefficient of their
full squarefree monomial is the sum of the values on their subcube.
All $\binom{T-1}{j}$ are odd because $(1+X)^{T-1}$ has all coefficients
one in characteristic two. The coefficient is therefore
$\omega^u\sum_{j=0}^{T-1}\omega^j\ne0$, since $T$ is a power of two
and $3$ does not divide it.

At any stage the spectral pencil is of the form
$A_0+\sum_j(A_{j1}C_j+A_{j2}C_j^2)$, possibly with independent
row mixing. On this subcube the coefficient of $x_j$ is
$A_{j1}+A_{j2}$, because $\omega+\omega^2=1$. This is exactly the
coefficient of the spatial swap $Q_j$ in the physical decomposition.
In particular a stage whose spatial coefficients vanish is constant
on this subcube, even if its ordinary comparison maps are nonzero.
The product of the stage matrices has squarefree degree at most the
number of stages with a nonzero spatial coefficient. It must give
the scalar entry of degree $D_p$. This requires at least
$D_p\ge 10\sqrt m$ stages that invoke the shared-swap pencil. This
argument still holds if scalar-only stages are omitted or the
row coefficients are refactored within the same affine-pencil interface.
[Order-three identities and physical decomposition](../numerical-tape-overhead/proof/foundations/characteristic-two-order-three-interchange.md)
· [Predictor window and spectral formula](../numerical-tape-overhead/proof/foundations/compact-spectral-repair-executor.md#2-a-polynomial-scalar-table-from-the-short-spectral-key)
· [Full-rate affine factors](../numerical-tape-overhead/proof/foundations/succinct-factor.md)

The first full-volume forward order-three transform executes a predictor
before it gathers the smaller check batches. The initial packing preserves bit volume
and the padding may only increase it. Therefore at the native node
the total volume of just the counted spatial children is at least

$$
V D_p M \ge V\,10\sqrt m\,2^{\Phi(\log m)/32}. \tag{3}
$$

Every counted child exchanges fields of the common positive width $f$.
The other calls add nonnegative time.

## 4. Accumulate the charge through arbitrary widths

Use $B(e)=\sqrt e\,2^{\Phi(\log e)/64}$ for $e\ge1$. The ratio
$\Phi(y)/y=(\log(y+2)/y)^{1/3}$ decreases for $y>0$ because
$\ln(y+2)>y/(y+2)$. In particular
$\Phi$ is subadditive and $\Phi(cy)\le c\Phi(y)$ for $c\ge1$.
For integer $e\ge2$, $\Phi(\log e)\le2\log e$, so $B(e)\le e$.
Also $B(1)=1$.

Proceed by induction on the requested width. The direct routine runs one
two-sweep pass per trit, each costing at least $8V$, so a direct leaf
satisfies the claim at any width. At an adaptive node put
$w=e-(m+2a)f\ge0$. The $w$ leading and leftover trit pairs are
handled one at a time on the full volume. If $e>6mf$, then
$(m+2a)f\le3mf<e/2$ and these direct passes alone cost at least
$8wV>4eV$. This also covers a rounding choice that gives too little
width to the main word. [Literal direct clock](../numerical-tape-overhead/proof/recount-node.md#a-complete-direct-interchange)
· [Direct remainder passes](../numerical-tape-overhead/proof/node-integrated.md#node-dispatcher-and-data-bearing-calls)

Otherwise $e\le6mf$. The counted children in (3) may choose different
legal parameters at their own homes. Their input volumes and
inductive lower bounds add because the dispatcher runs the children
in sequence. Dividing the result by $V\sqrt e$, their contribution
is at least

$$
\frac{10}{\sqrt6}\,2^{\Phi(\log m)/32+\Phi(\log f)/64}.
$$

Since $\log(e/f)\le\log m+\log6\le(5/4)\log m$, the first exponent
is at least $\Phi(\log(e/f))/64$. Subadditivity supplies
$\Phi(\log e)/64$. This proves the induction for arbitrary choices of arity in the children.

The attempted unequal-width alternative is to split a width into
positive integers $e_1+\cdots+e_j=e$ and execute those complete
subinterchanges on the whole payload. For real $e\ge2$, $B(e)/e$
decreases because $\Phi'(y)\le\Phi(y)/y\le2$ for $y=\log e\ge1$.
The comparison with $e=1$ follows from $B(e)\le e$.
Hence $\sum_i B(e_i)\ge B(e)$, and iterating this sequential
split cannot improve the lower bound. A joint pencil acting on unequal-width fields remains a separate question.

## 5. A forced wide call in the retained CRT caller

Let $k$ be the composite branch's address width,
$w_0=20\lceil\log k\rceil$ its full short-axis width,
$b=\lceil\log(2k)\rceil$, and $G=2048b$ the guard width.
The top CRT merge has at least $\lfloor k/w_0\rfloor/2-1$ full
odd axes in its right child. The block batch cap is
$H=\lfloor k/(64G)\rfloor$. At all sufficiently large $k$,
the first batch of the right child has $H$ full odd axes.
At the valid left address for mixed-radix rank one, every one
of these right axes rotates by a unit modulo its odd length,
so every displayed block permutation is nonidentity at that
external control setting. [Coprime shape](../numerical-tape-overhead/proof/foundations/coprime-axes.md)
· [CRT controls, batching and guarded shifts](../numerical-tape-overhead/proof/routing-outer-permutations.md)

Each block has $2w_0-1$ aligned Beneš stages. Some stage has at least
$H/(2w_0-1)$ nonidentity block switches, since every block needs
at least one. Even if identity controls were omitted from this stage,
its guard chunks would each have width at least
$G H/(2w_0-1)=\Omega(k/\log k)$. The guarded pass alternates rotations
with the two different chunks as targets. It interchanges them on the
full record array to put the later controlling chunk before the other
target. Both target directions have nonzero shifts somewhere because
there is a nonzero control, which is independent of both guarded chunks.
The occupied full box includes all assignments to those chunks.
This call is on complete width-$\Omega(k/\log k)$ binary fields, even
though many control settings can give zero offsets.

The binary-to-ternary wrapper invokes the native port at
$e=\lceil u_b\log_3 2\rceil$ for binary width $u_b$.
The padded volume is at least the input bit volume.
The outer box has $2^k$ records of width $\Omega(k)$ and
$2^k k=\Theta(n)$ with $k=\Theta(1+\log n)$. In the native lower bound,
$\log e\ge(\log k)/2$ eventually and
$\Phi((\log k)/2)\ge\Phi(\log k)/2$. The loss of
$\sqrt{\log k}$ from the slightly shorter field is absorbed by the
exponential because $\log\log k=o(\Phi(\log k))$. This proves the
claimed whole-schedule lower bound. The witnessed CRT call alone suffices for the lower bound. [Binary range wrapper](../numerical-tape-overhead/proof/address-range.md)
· [Caller dimensions](../numerical-tape-overhead/CONSTRUCTION.md)

Together with the archived upper bound this fixes the order of
$\log(T/(n\sqrt{1+\log n}))$ for the retained schedule at
$\Theta(\Phi(\log(1+\log n)))$. The conclusion is specific to the
scheduled actions and the written composition of the physical ports.
It locates a necessary schedule change for the named lower-overhead
target. The square-root endpoint for integer multiplication remains open.
