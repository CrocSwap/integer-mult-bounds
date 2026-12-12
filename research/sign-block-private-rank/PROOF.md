# Exact rank cost at fixed width

## Model

Let $F$ be a field of characteristic different from two. Use $m=2r\ge4$
sites and width $k\ge1$. Index from zero. Put
$S_{ij}=\operatorname{sign}(i-j)$ and $M=S\otimes I_k$.
A completion $J$ agrees with $M$ outside the diagonal blocks.
Write $D_i=J_{ii}$. The two costs are

$$
R=\operatorname{rank}J,\qquad P=\sum_i\operatorname{rank}D_i.
$$

For an integer $d$ require $R\le mk-d$. All ranks are over $F$. The blocks
can differ and need not commute. For $0\le d\le rk$ define
$y=\max(0,d-k)$.

**Theorem.** The minimum private cost is

$$
P_{\min}(d)=\max\left\{
 d+\left\lceil\frac d{m-1}\right\rceil,
 2\left(y+\left\lceil\frac y{r-1}\right\rceil\right)
\right\}.
$$

No completion permits $d>rk$. At every feasible integer drop the
construction has rank exactly $mk-d$ at the given width. Each entry
of every constructed diagonal block is $0$, $1$ or $-1$.

## Two lower bounds

**Cut the cycle.** Replace $Jx=z$ by its row differences
$z_{i+1}-z_i$ and the last difference $-z_0-z_{m-1}$.
The map on $z$ is invertible. Its kernel consists of constant tuples
with twice their common value zero. An ordinary edge now has value

$$
(I-D_i)x_i+(I+D_{i+1})x_{i+1}.
$$

The last edge has value $(I-D_{m-1})x_{m-1}-(I+D_0)x_0$.
Thus each column block has just two possible edge positions. Its rank
is $k$ because the kernels of $I-D_i$ and $I+D_i$ have zero intersection.

Let $A=\sum_i\dim\ker(I-D_i)$ and $B=\sum_i\dim\ker(I+D_i)$.
Take $m-1$ consecutive column blocks around the cycle. The first
contributes $k$ dimensions. Each subsequent block has its forward edge
untouched by the preceding blocks. Projection onto that edge shows that
it adds at least $k-\dim\ker(I-D_i)$ dimensions. Sum over all $m$
starting positions. Each loss occurs exactly $m-2$ times. Reversing the
order uses the other edge and gives the second inequality below.

$$
mR\ge m(m-1)k-(m-2)A,\qquad
mR\ge m(m-1)k-(m-2)B.
$$

Both eigenspaces at site $i$ lie in the image of $D_i$ and their sum
is direct. Hence $A+B\le P\le mk$. Adding the bounds gives $R\ge rk$.
At equality every $D_i$ is an involution because the two eigenspaces
span its full domain. For the integer bound keep the estimates separate.
Each of $A,B$ is at least $\lceil r y/(r-1)\rceil$.
This gives the second term of the theorem. At $m=6,k=1,d=2$ rounding
only after adding the estimates would permit $P=3$. The two individual
ceilings force $P\ge4$.

**Use the inverse.** Put $t_i=(-1)^i$ and $T=\operatorname{diag}(t_i)$.
Then $S^{-1}=TST$. Indeed, the diagonal of $STS$ is $t_i$ because
$\sum_i t_i=0$. For $i<j$ its entry is
$t_i+t_j+2\sum_{i<l<j}t_l=0$ by alternation. Symmetry gives the other
entries. Thus $M^{-1}=(TST)\otimes I_k$.

Write $M-J=UV$ with block diagonal factors of inner sizes
$p_i=\operatorname{rank}D_i$. Let $L=I_P-VM^{-1}U$.
The map $x\mapsto Vx$ from $\ker J$ to $\ker L$ has inverse
$z\mapsto M^{-1}Uz$, by direct substitution. Thus

$$
mk-R=P-\operatorname{rank}L.
$$

Each diagonal block of $L$ is $I_{p_i}$. It follows that
$d\le P-\max_i p_i\le (m-1)P/m$. Integrality gives the first term.

## A family of small constructions

Choose $2\le t\le m$ active sites, the first $t$. Put $a=\lceil t/2\rceil$.
Use a width $1\le w\le a$ and put $b=a-w$. We construct a completion
of private cost $t$ and rank drop at least $t-b-1$. In particular,

* $w=a$ permits a drop of $t-1$, including odd $t$.
* $t=2a$ permits a drop of $a+w-1$ for **every** $w$ from 1 to $a$.

Use one private factor at each active site. In the inverse argument set
$U_j=t_j u_j$ and $V_i=-t_i v_i$, with $u_j$ a column and $v_i$ a row
of width $w$. Then $D_i=u_i v_i$ on the active sites and is zero elsewhere.
The reduced matrix $L$ has diagonal one and off-diagonal entries
$S_{ij}v_i u_j$. We must keep its rank small.

Group sites by $g(i)=\lfloor i/2\rfloor$. The last group can have one site.
Label the $w$ coordinates by $b,\ldots,a-1$. Choose
$v_i=e_{\max(g(i),b)}^{\mathsf T}$. Thus for any column $u_j$,
the values $v_i u_j$ are constant on groups 0 through $b$ taken together,
and constant within each later group.

Fix a column $j$ and let $f=g(j)$. Define group signs $c_l$ by

$$
c_l =
\begin{cases}
 -1 & l<f,\\
 (-1)^j & l=f,\\
 1 & l>f .
\end{cases}
$$

For every $i\ne j$, $S_{ij}=c_{g(i)}$. In particular, within a pair
the other index is larger for even $j$ and smaller for odd $j$.
Put $\lambda=c_{\min(f,b)}$ and choose

$$
(u_j)_l=\lambda c_l c_b\quad (b\le l<a).
$$

On group $l$, the signed value $c_l v_i u_j$ is $\lambda c_l$ for
$l\le b$ and $\lambda c_b$ for $l\ge b$. At $l=f$ this is one.
Thus this rule also gives the actual diagonal of $L$. Every column of
$L$ is constant within groups and takes one common value from group
$b$ to the end. Hence $\operatorname{rank}L\le b+1$. Each active
$u_i v_i$ has rank one. The kernel identity gives the stated drop.
The construction uses no division or choice of generic coefficients.

## Assemble the exact width

Take direct sums **within each site**, with the same order of the
summands at all sites. The off-diagonal blocks remain signed identities.
A simultaneous permutation groups the full matrix by summand, so
width, drop and private cost add. An unused width has zero diagonal
blocks and zero drop. This covers $d=0$.

For $d>0$ put $q=\lceil d/(m-1)\rceil$.

**Case 1.** If $d+q\le2k$, take $q-1$ copies with $(t,w)=(m,r)$.
Use one more with

$$
t=d-(q-1)(m-1)+1,\qquad w=\lceil t/2\rceil .
$$

Here $2\le t\le m$. The total width is $\lceil(d+q)/2\rceil\le k$.
Fill unused width with zero diagonal blocks. This attains a drop at
least $d$ with cost $d+q$.

**Case 2.** If $d+q>2k$, then $d>k$ and $y=d-k>0$.
Put $h=\lceil y/(r-1)\rceil$. We have $h\le k$ since $d\le rk$.
Also $d+q=\lceil md/(m-1)\rceil>2k$ implies
$rd>(2r-1)k$, so $ry>(r-1)k$. Thus $y+h\ge k$.

Split $y$ into $h$ positive parts $y_j\le r-1$, filling each to
capacity before starting the next. Let $a_j=1+y_j$. Start each width
$w_j$ at one. Distribute $k-h$ more units, up to $a_j$ per width.
This is possible since $\sum_j a_j=y+h\ge k$.
Use $(t_j',w_j)=(2a_j,w_j)$ for each summand. The total drop is at
least $\sum_j(a_j+w_j-1)=y+k=d$ and the total cost is $2(y+h)$.

In each case the cost equals one of the two universal lower bounds.
It must therefore equal their maximum. This maximum increases strictly
with $d$ on the feasible interval. Up to $d=k$ the first bound governs,
and after that both increase strictly. Thus no construction above can
overshoot its intended drop. This proves the theorem.

## Two readings of the costs

**Linear communication.** A sender knows arbitrary blocks $x_i\in F^k$.
Receiver $i$ wants $\sum_{j<i}x_j-\sum_{j>i}x_j$.
All receivers see the same $s$ linear measurements. Receiver $i$
also sees $p_i$ linear measurements of $x_i$ alone. It has no other
data. For linear decoding, the common contribution factors through
$s$ dimensions. The private contribution is block diagonal and has
rank at most $\sum_i p_i$. Conversely choose a rank factorization
of $J$ and of each $-D_i$. Send the right factors applied to the data
and use the left factors to decode. The theorem therefore gives the
exact least total private length for common budget $s=mk-d$.
This counts field symbols. It gives no arithmetic or tape-time estimate.

**A necessary test for query supports.** Select any even $m\ge4$ sites
with ordered cross Gram $V_iU_j=S_{ij}I_k$ and $V_iU_i=0$.
Suppose the commuting stage idempotents support $U_i,V_i$ on both
sides. In a joint eigenbasis count $s$ coordinates active at two or
more selected sites and $p$ active at exactly one. Such a basis exists
by successive invariant image and kernel decompositions. Each coordinate
contributes one outer product to the stacked Gram. A private coordinate
changes only one diagonal block. Thus $s\ge rk$, and for $s\le mk$ one
must have $p\ge P_{\min}(mk-s)$. If the active union has dimension
at most $mk+c$, the first bound also gives $mk-s\le(m-1)c$.
In particular a union of dimension $mk$ permits no private coordinates.

Apply this test to subsets separately. A coordinate shared globally may
be private on a subset. The construction does not put different subsets
in one simultaneous basis, assign prescribed stage incidences, realize
chronological prefixes, or price a recursive algorithm.
