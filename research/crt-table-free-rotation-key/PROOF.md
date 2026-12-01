# Table-free switches and the complete exceptional key

Let an address have $P$ bits. At a balanced CRT tree level, each node reads
its left child and adds an offset to each selected right axis. An axis of
width $h$ and modulus $s\le 2^h$ adds the offset modulo $s$ on $[0,s)$ and
fixes $[s,2^h)$. The [retained caller](../unconditional-batched-crt/CRT.md)
supplies disjoint axis fields, a known reservoir placement, the compact
switch macro and access to ordinary equal-field interchange.

For maximum axis width $\ell\ge1$, a common schedule with $12\ell-3$
switch rows implements these rotations. In each row a switch omits its
own target bit and every simultaneous target. The exceptional key of a
replacement row takes $O(P^3)$ fixed-tape transitions with $O(P^2)$ scratch
cells ever visited. The modulus-only cache and transported descriptors
take $O(P^4)$ setup transitions per batch or level. The schedule needs no
switch table indexed by the target-axis value.

## Interval reversal in \(4h-1\) slots

Fix $Q=2^h$, $p=Q/2$ and an interval $[a,b)\subseteq[0,Q)$. Reversing the
interval maps its members to $a+b-1-x$ and fixes the complement. Empty
intervals and singletons can use identity switches in all slots.

Put $t=\lfloor(a+b)/2\rfloor$ and translate $x$ to $y=x-t\bmod Q$. The
full-word reflection underlying the interval reversal becomes
$y\mapsto -1-y\bmod Q$ if $a+b$ is even, or $y\mapsto -y\bmod Q$ if
$a+b$ is odd. The shift and its inverse use $h$ switches each. To add
a constant $v$, visit bits from most to least significant. Toggle bit
$j$ by bit $j$ of $v$ XOR the carry from adding the residues of the
current word and $v$ modulo $2^j$. The lower bits still store the input
at this switch. The control omits bit $j$. The formula includes signed
$v$ reduced modulo $Q$.

Fold the translated word by keeping the high bit and conditionally toggling
the lower bits. For the complement case, toggle every lower bit by the
high bit. For the negation case, toggle lower bit $j$ by the high bit if
some bit below $j$ is one. In the negation case the least set bit of the
lower part is preserved. The bits below it stay zero and higher switches
cannot change it. Therefore each lower switch omits its own target and
the fold is inverted by the same $h-1$ switches in reverse order.

In the complement case the reflection toggles every bit. The two reflected
words have the same lower bits after folding. In the negation case the only
fixed words are $0,p$. Every other word has the form $2^k(2z+1)$ with
$k<h-1$. Its negative keeps bits up to $k$ and complements the bits above
$k$. Folding cancels these flips below the high bit. Each nontrivial
reflection pair therefore differs only at the high bit after folding.

Given the lower folded word $u$, decode both choices of the high bit by
undoing the fold and translation. This gives the original coordinates of
the pair. Toggle the high bit exactly when both decoded coordinates lie
in $[a,b)$. In the negation case suppress the switch when $u=0$, since
both translated candidates are fixed points. This also covers $h=1$.
A point inside the interval has its reflection inside the interval, since
the two original coordinates there sum to $a+b-1$. The pivot neither reads
nor needs the current high bit. Unfold and translate back. The combined
length is $h+(h-1)+1+(h-1)+h=4h-1$.

Every control is total on the complete $h$-bit word. Given aligned
coordinates, one query takes $O(P)$ tape transitions. The translation uses
ordinary carry scans. The fold uses a zero comparison below the target.
The pivot uses a least-set-bit scan, bitwise toggles, translations and
interval comparisons on two candidates.

## The common padded rotation schedule

For $0<c<s$, reverse $[0,s)$, then $[0,c)$, then $[c,s)$. For $x<s$ the first
reversal gives $y=s-1-x$. When $y<c$ the second returns $c-1-y=x+c-s$.
When $y\ge c$ the third returns $c+s-1-y=x+c$. All three reversals fix
$x\ge s$. For $c=0$ disable every slot. For inverse CRT traversal use the
same schedule and offset $-c\bmod s$.

Use $\ell$ slots in each translation, $\ell-1$ in each fold and unfold,
and one pivot slot per reversal. Short axes omit out-of-range bits and use
their own high bit in the pivot slot. One row reads only the other bits
of its own axis and the left child. No left coordinate is a target at
that level. Hence all switches omit all active targets, even with mixed
widths, transported fragments and shared left children. Color by transported
target position as in the source. The color refinements commute and have
the same ideal row endpoint. A padded left vector disables the offset.
Some constituent switches can move a dirty padding coordinate during a
reversal. The complete rotation fixes every coordinate in the padded tail.

## Obstruction to touching each bit once

In a fixed schedule that targets each bit at most once, let $M$ be the mask
of processed bits. The intermediate word on input $x$ has the bits of the
final value $\pi(x)$ on $M$ and the bits of $x$ elsewhere. Each intermediate
map must be injective. For $h=3$, $s=6$, $c=3$, the images in input order
are $(3,4,5,0,1,2,6,7)$. All three positions change on some input. The masks
$2$ and $4$ collide on input pairs $(1,3)$ and $(0,4)$, respectively. The
first bit must therefore use mask $1$. The only possible second masks are
then $3$ and $5$, which collide on those same respective pairs. This
excludes every single-touch ordering for this instance. The three-reversal
construction revisits bits and implements the instance.

The obstruction also occurs at the odd prime modulus $s=11$ and offset
$c=5$ in four bits. The first-bit masks $2,4,8$ collide on pairs
$(4,6),(3,7),(0,8)$, respectively. The only remaining first mask is
$1$. Its extensions $3,5,9$ collide on pairs $(4,7),(3,6),(1,8)$.
Thus the first two slots already exclude every fixed ordering here.

## The current-state key and its tape cost

Let $T$ be the ideal switch row of one color and $S$ the retained compact
two-pass macro with these controls. Use the literal [inverse of
#4169](../crt-arbitrary-source-repair/PROOF.md). Given the raw output
address $z$, the key evaluator runs these steps in order.

1. Recompute the controls on the current middle word $y$ and add the
   packed control digits to $u$ modulo $2^H$.
2. Execute the four inverse translations of $F^{-1}$.
3. Recompute the controls on the new $y$ and subtract the packed digits
   from $u$ modulo $2^H$.
4. Execute $F^{-1}$ again, recompute the controls on the last $y$, and
   apply $T$.

This is $T(S^{-1}(z))$ with the three live queries identified in
[#4716](../crt-repair-query-budget/PROOF.md). The inverse works on the
complete cyclic fields, including inactive high digits and carries across
guard boundaries. The raw source shuttles conjugate a translation and
restore the entire back field. The key evaluator can therefore compute
the conjugated translation directly on the address. Every spectator is
copied through the key. The retained proof of good-set invariance uses
disjoint guards and omission of all active targets. It applies here, so
the correction maps the raw output holes to their ideal positions.

Borrow the input address and prepared descriptors read-only. Keep a working
copy of the address, owned blank scratch and a separate result region.
Encode each needed physical bit with one length-$P$ mark, in the logical
order used by the query. A paired sequential scan of this mark and the
address copy extracts the specified bit in $O(P)$ transitions including
rewinds. There are at most $P$ needed logical bits. The total gather cost
is $O(P^2)$ per epoch and the marks take $O(P^2)$ cells. Construct the marks
from the known reservoir exchanges and axis intervals. Encode physical
targets and compact digit offsets in the same way.

For left moduli $s_i$, let $S_A=\prod_i s_i$ and let $P_i$ be the left prefix
product preceding $i$. Prepare weights
$$
w_i=P_i (S_A/s_i)\bigl((S_A/s_i)^{-1}\bmod s_i\bigr)\bmod S_A.
$$
After the validity check, accumulate $k_A=\sum_i a_iw_i\bmod S_A$ once
per left child, using the current coordinates $a_i$. Use zero for an
invalid left vector. A right axis of modulus $s$ receives
$k_A(S_AQ_B)^{-1}\bmod s$, where $Q_B$ is its full right prefix product.
Inactive right axes still contribute to the fixed prefix. The weighted
CRT identity of #4716 proves this offset for all valid current vectors.
The cache holds only modulus-dependent quantities. Each epoch reconstructs
its own current value.

A level has disjoint left groups and at most $P$ active right targets.
There are $O(P)$ arithmetic terms across one epoch, including all current
left reconstructions counted once per node. Each schoolbook product or
long division on $O(P)$-bit operands takes $O(P^2)$ fixed-tape transitions.
Use $O(P)$ rounds of bounded-length scans with normal carry and remainder
tracks. For setup, extended Euclid with coefficients reduced modulo the
target modulus keeps products at $O(P)$ bits. After two remainder steps
the larger argument at least halves. Thus each inverse uses $O(P)$
divisions. Setting up $O(P)$ coefficients and the descriptors costs
$O(P^4)$ transitions and $O(P^2)$ visited cells. The coefficients are
stored in node order. One epoch scans them, evaluates the switches and
assembles the controls in $O(P^3)$ transitions.

Each of the ten modular inverse updates sums at most $P$ shifted digit
terms. Form and add each signed term in $O(P)$ transitions using its
position mark. These updates, apart from the control queries, take
$O(P^2)$ transitions. The final controlled XOR, spectator copy, scratch
clearing and head returns also fit that bound. At batch end erase the
private cache and descriptor regions by bounded scans. The same fixed
collection of regions is reused for each query and key. This accounts
for $O(P^3)$ transitions per key and $O(P^2)$ total scratch cells with a
fixed alphabet and a fixed number of tapes.

## Logarithmic guards for the retained compact caller

For the source large family with $P=\Theta(p)$, keep the source reservoir
width $H$, locations, constant batch count and cap $r_{\max}$. Use
$G=16\lceil\log_2(P+2)\rceil$ active digit bits, $B=2^G$ and $K=64G$.
Eventually the original $G_{\mathrm{old}}$ is at least $G$. Thus
$H=r_{\max}G_{\mathrm{old}}$ still holds all active digits and $H\ge G$.
The complete-word contract allows the unused high bits of $u,t$. Recolor
for the new $K$ and use the retained elementary procedure for the last
$K$ positions.

Let $N$ be the number of complete addresses and $V=\Theta(NP)$ the bit
volume. The bad density is $r(2/B+O(B/2^K))=O(P2^{-G})$. Computing keys and
doing $P$ stable radix passes on marked records costs
$O(NP2^{-G}P^3)=O(V)$. The dense guard scan costs $O(V)$ since the tested
intervals are disjoint. Dense offset preparation is charged once per
complete target fiber of at least $2^H$ addresses as in the source.
Its total is at most $O(N2^{-H}P^3)=O(V)$ for each such rotation. An
elementary tail call uses the omitted back field as its complete
$2^H$-sized suffix and meets the same preparation budget. Polynomial setup
fits the complete address volume. Scratch is reused across colors and
layers.

Suppose an ordinary equal-field interchange of width $H$ costs $O(VJ(H))$
with linear visited space, as in the retained interface. Including dense
scans, sparse repair, reservoir moves, and reverse traversal, the CRT
conversion costs
$$
O\bigl(V(1+J(H))(1+\ell)(1+\log P)(1+\log d)\bigr)
$$
transitions with linear visited space, where $d$ is the axis count. The
bound counts the common rows, $O(\log P)$ colors and elementary tail
calls per row, the constant number of batches and the balanced tree.
With $J(H)=H^{1-a}$ for $0<a<1$, this replaces the source's quadratic
factor in $\ell$ by a linear factor up to logarithms. The corollary uses
the ordinary interchanger and the complete retained CRT layout. The
square-root multiplication endpoint still depends on the other stages.
