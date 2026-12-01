# Exact widths for a sum of sibling products

## The direct-return model

Let $m\ge1$ and $R=\mathbb Z/2^m\mathbb Z$. The parent needs
$B(x,y)+c\in R$, where $c$ is the available incoming carry. The admissible left
and right inputs are independent: $x\in X\le R^k$ and $y\in Y\le R^k$.
Take $B(x,y)=x^{\mathsf T}Wy$ for a fixed matrix $W$ over $R$.
For a weighted sibling sum, $W=\operatorname{diag}(w_1,\ldots,w_k)$.

A product of width $w$, with $1\le w\le m$, multiplies arbitrary separate
functions of $x$ and $y$ in $R_w=\mathbb Z/2^w\mathbb Z$ and adds
$2^{m-w}$ times the result to the parent. This shift puts the return in its
specified high bits. An arbitrary additive map $R_w\to R$ multiplies that
shift by a fixed coefficient, which can be absorbed into one encoder. The
parent may also add arbitrary one-sided functions $U(x)$ and $V(y)$.
The contract uses addition of these shifted residues and the carry. It
requires a single full residue. The receiver has no other joint observation.

Let the columns of $P$ and $Q$ generate $X$ and $Y$ over $R$. They may be
redundant. Set $M=P^{\mathsf T}WQ$, a possibly rectangular matrix over $R$.
By invertible row and column operations, put $M$ in diagonal form with
nonzero entries $2^{e_1},\ldots,2^{e_t}$, where
$0\le e_1\le\cdots\le e_t<m$. Write $d_i=m-e_i$.

**Theorem.** A fixed list of product widths $w_1\ge\cdots\ge w_s$ suffices
exactly when $s\ge t$ and $w_i\ge d_i$ for $1\le i\le t$. Consequently
$(d_1,\ldots,d_t)$ simultaneously minimizes the number of products and the
number of products at or above every positive width. It also minimizes
every additive nonnegative cost that depends monotonically on the width of
a product.

Linear encoders attain the bound. The lower bound applies to arbitrary
separate encoders, including nonlinear ones.

### Construction

Write $M=A D C$ with $A,C$ invertible and $D$ in the stated diagonal form.
Such a form exists because a least-valuation nonzero entry divides every
entry over $R$. Swap it into the pivot position, scale away its odd factor,
and clear its column and row by subtracting multiples. The trailing entries
remain divisible by the pivot, so iteration gives the displayed order.

Choose coordinates $x=Pu$ and $y=Qv$. Then
$B(x,y)=(A^{\mathsf T}u)^{\mathsf T}D(Cv)$. Take the $i$th coordinates of
$A^{\mathsf T}u$ and $Cv$ modulo $2^{d_i}$ as the two encoders. They
depend only on the respective physical inputs. For example, if $P\Delta=0$,
then $\Delta^{\mathsf T}M=0$. Multiplication on the right by $C^{-1}$
gives $2^{e_i}(A^{\mathsf T}\Delta)_i=0$ in $R$, which is precisely
$(A^{\mathsf T}\Delta)_i=0$ modulo $2^{d_i}$. The right side follows
by using $A^{-1}$ and $Q\Delta=0$.

Each diagonal term calls a width-$d_i$ product and shifts it by $e_i$ bits.
To use a larger offered width $w_i$, scale one input by $2^{w_i-d_i}$ before
multiplying, then use the offered shift $m-w_i$. The excess input bits cannot
affect the shifted answer. Set any unused product to zero and add $c$.

### Lower bound

Fix the carry to zero. On a pair of generators $p_i,q_j$, subtract the
outputs at $(p_i,0)$ and $(0,q_j)$ from the output at $(p_i,q_j)$ and add
back the output at $(0,0)$. For the target this mixed difference is $M_{ij}$.
Every one-sided function cancels. For one product the result is the outer
product of its two vectors of encoder differences in $R_w$, lifted by
$2^{m-w}$.

Thus $M$ factors as $R^{\#Q}\to E\to R^{\#P}$, where
$E=\bigoplus_{j=1}^s R_{w_j}$, the first map takes right encoder
differences, and the second map takes their shifted products with the left
encoder differences. Both maps are linear in this factorization because
their coefficients are now fixed values at generator pairs. Therefore
$\operatorname{im}M$ is a quotient of a submodule of $E$.

For any finite $R$-module $L$, define
$\mu(L)=\dim_{\mathbb F_2}(L/2L)$. This also equals
$\dim_{\mathbb F_2} L[2]$, where $L[2]=\{x:2x=0\}$. The kernel and
cokernel of doubling on a finite set have equal cardinalities, and here
both are binary vector spaces. For a submodule, $\mu$ cannot increase by
the $L[2]$ description. For a quotient, $\mu$ cannot increase by the
$L/2L$ description. The same monotonicity holds for $\mu(2^{j-1}L)$,
because multiplication by $2^{j-1}$ respects inclusions and surjections.

The diagonal form identifies $\operatorname{im}M$ with
$\bigoplus_{i=1}^t R_{d_i}$. A cyclic summand of width $d$ contributes
one to $\mu(2^{j-1}L)$ exactly when $d\ge j$. Hence for every $1\le j\le m$,
the supplied list has at least as many widths $\ge j$ as the diagonal
list. This is equivalent to the claimed sorted inequalities. It also shows
that the width list does not depend on the choice of generators.

The proof applies to separate affine promises $x_0+X$ and $y_0+Y$ after
subtracting the offsets. The extra bilinear terms each depend on one side
or are constant. For the lower bound, take the mixed differences at the
offsets.

## Common low bits on all siblings

Suppose $k\ge2$, all left siblings share their low $a$ bits, and all right
siblings share their low $b$ bits, with $0\le a,b\le m$. Use the unweighted
sum. A generator list on each side consists of the all-ones vector and
the last $k-1$ standard basis vectors scaled by $2^a$ on the left and
$2^b$ on the right. The resulting matrix is the reduction of

$$
H=
\begin{pmatrix}
 k & 2^b\mathbf1^{\mathsf T}\\
 2^a\mathbf1 & 2^{a+b} I_{k-1}
\end{pmatrix}.
$$

Put $h=\min(a,b,v_2(k))$. The nonzero-width profile is obtained by
subtracting each of these valuations from $m$ and dropping nonpositive
widths:

$$
h,\quad a+b-h,\quad
\underbrace{a+b,\ldots,a+b}_{k-2}.
$$

To see this, compute the valuations of the integer determinantal divisors
before reducing modulo $2^m$. For minors of size one the minimum valuation
is $h$. For size $j\ge2$, factoring $2^a$ from each selected tail row and
$2^b$ from each selected tail column gives a lower bound of
$(j-1)(a+b)$. This is attained. If $j<k$, take the first row and
column, $j-2$ identical tail indices and one unmatched tail index on
each side. The unscaled minor is $\pm1$ by expanding along the
unmatched row and column. The full unscaled determinant for $j=k$
is $1$, since subtracting the sum of the tail rows from the first row
gives $(1,0,\ldots,0)$.

Run the same pivot elimination over rationals with odd denominator.
The least-valuation pivot still divides every entry. In each elementary
operation, the new minors are linear combinations of the old minors with
odd-denominator coefficients, by multilinearity. The inverse operation
gives the converse, so the minimum valuation of the minors of each size
is invariant. On the ordered diagonal this minimum is the sum of its first
$j$ valuations. Taking successive differences gives the stated list. The
operations and their inverses reduce modulo $2^m$ because odd denominators
are invertible there.

For $k=2$ and $a,b\ge1$, the two exponents are $1$ and $a+b-1$.
This recovers the one-product threshold in
[Clear1nsight's #7839](https://github.com/CrocSwap/integer-mult-bounds/pull/7839).
For $k=4, m=8, a=b=4$, the widths are $(6,2)$. To see the construction
directly, write $x_i=x+16u_i$ and $y_i=y+16v_i$. Let
$S=\sum_i u_i$ and $T=\sum_i v_i$. The result, before adding the carry, is

$$
4(x+4S)(y+4T)-64ST\pmod{256}.
$$

Both products use only their indicated low bits. Applying the two-sibling
construction twice would instead consume widths $(7,7,1,1)$.
One full-width product cannot replace $(6,2)$ in this model.

## Partial agreement and crossing groups

For pairwise promises $x_i\equiv x_j\pmod{2^{a_{ij}}}$ on one side,
form a partition at each bit $b=0,\ldots,m-1$ by joining pairs with
$a_{ij}>b$ and taking connected components. For each component $S$
at bit $b$, take $2^b\mathbf1_S$ as a generator. It satisfies all the
promises. Every admissible input is a sum of such generators, one for
each component with bit value one. Apply the same construction on the
other side. The diagonal rule then covers different thresholds and
different partitions on the two sides.

There is a short test for full-width calls. Let $L_i$ and $R_j$ be the
two partitions at bit zero. For a diagonal weight matrix, form the
binary matrix with entry $\sum_{\ell\in L_i\cap R_j} w_\ell\bmod2$.
Its binary rank is the number of required width-$m$ products. Indeed,
all higher-bit generators disappear modulo two and the remaining
matrix is exactly $M$ modulo two. This test uses only the least
significant bit promises. Narrower calls cannot replace even one of
these full-width terms by increasing their number.

For an eight-bit unweighted sum, assume agreement through four bits
within each of the two left groups $\{1,2\},\{3,4\}$. If the right side
uses the same groups, the exact widths are $(7,7,1,1)$ by the two direct
blocks. If it uses $\{1,3\},\{2,4\}$, the intersection matrix has
binary rank one. The full profile is $(8,4,4)$. In detail, write
$x=(u,u+16d,v,v+16e)$ and $y=(s,t,s+16f,t+16g)$. Then

$$
B(x,y)=(u+v)(s+t)+16\big((d+e)t+v(f+g)\big)\pmod{256}.
$$

The changes of coordinates $(u,v)\mapsto(u+v,v)$,
$(d,e)\mapsto(d+e,e)$ and the corresponding right changes to
$(s+t,t)$ and $(f+g,g)$ are invertible on their coefficient modules.
In those coordinates the mixed-difference table has pivots $1,16,16$
on three disjoint row and column pairs, which forces the three stated
widths.

## Scope for recursive callers

The width count covers ordinary direct residues and fixed shifts.
A recursive caller that observes individual returns, applies individual
rounding before adding, or demands a wider centered integer output has a
different contract. A joint decoder that receives extra nonlinear
information also changes the lower-bound model. No tape, scratch, or
production costs for the encoders are included in the widths.

The pinned [#7839 caller analysis](../recursive-dot-carry/CALLERS.md)
identifies physical Gaussian sum sites and also identifies mixed-rank
sites with independently observed returns. The theorem supplies a test
once a particular parent has the full sum-only residue contract and the
producer establishes its admissible modules. Those two caller obligations
and the signed invoice remain open.
