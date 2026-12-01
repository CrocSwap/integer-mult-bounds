# A bounded three-H shear and a ten-H gate

Let $H=\begin{pmatrix}1&1\\1&-1\end{pmatrix}$. All words act on column vectors and multiply from right to left. Their diagonals may have Gaussian-rational entries. The argument for prefix norms uses the complex Euclidean operator norm.

## A three-H shear at every point of the unit disk

For $|t|\le 1$, set

$$
u=\tfrac12+\tfrac{t}{8},\qquad v=i\bigl(\tfrac12-\tfrac{t}{8}\bigr).
$$

Then $u^2+v^2=t/4$ and $u^2-v^2=1/2+t^2/32$. Write $D(a,b)=\operatorname{diag}(a,b)$. The middle three-H product is

$$
\begin{aligned}
H D\bigl((u+v)/2,(u-v)/2\bigr) H D(1,-v/u) H
&=\begin{pmatrix}u&v\\v&u\end{pmatrix}D(1,-v/u)H\\
&=\begin{pmatrix}(u^2-v^2)/u&(u^2+v^2)/u\\0&2v\end{pmatrix}.
\end{aligned}
$$

Multiplying on the left by $D(4u,1/(2v))$ and on the right by $D(1/(4(u^2-v^2)),1)$ gives $U(t)=\begin{pmatrix}1&t\\0&1\end{pmatrix}$. Reversing the word gives $U(t)^T$ because each factor is symmetric under transpose. This does not conjugate the coefficients. Taking $t=0$ gives the identity in the same three-H length.

All four diagonals and their inverses have norm at most four. Indeed, $|u|$ and $|v|$ lie in $[3/8,5/8]$ and $|v/u|\in[3/5,5/3]$. The two numbers $u\pm v$ have modulus between $3\sqrt{2}/8$ and $5\sqrt{2}/8$ by the triangle and reverse triangle inequalities applied to $(1\pm i)/2+(1\mp i)t/8$. Finally $4(u^2-v^2)=2+t^2/8$ has modulus in $[15/8,17/8]$. These estimates apply to the word and its reversal.

For $t\ne0$, fewer than three H gates cannot give $U(t)$. With zero H gates the product is diagonal. With one H and invertible diagonals all four entries are nonzero. With two H gates the product, up to invertible outer diagonals, is $H D(p,q)H$. Its two off-diagonal entries are both $p-q$, so the zero pattern of the two off-diagonal positions agrees. Invertibility of the target requires every factor to be invertible.

## Pair factorization and all prefixes

Choose a maximum-modulus entry of the target $G$, breaking ties in row-major order. Move it to the top left with an optional row and column swap. With the permuted matrix written as $A=\begin{pmatrix}a&b\\c&d\end{pmatrix}$, put $\delta=d-cb/a$. The exact factorization is

$$
A=U(c/a)^T D(a,\delta) U(b/a).
$$

Both ratios have modulus at most one. Put $L=\max(1,\|G\|_2,\|G^{-1}\|_2)$. The maximum entry satisfies $1/(2L)\le |a|\le L$, since $\|A\|_2\le 2|a|$ and $\|A\|_2\ge 1/\|A^{-1}\|_2$. Also $|\delta|\le 2L$ and $|1/\delta|\le L$, since the bottom right entry of $A^{-1}$ is $1/\delta$. Thus $D(a,\delta)$ and its inverse have norm at most $2L$.

Each optional swap uses the same two-H word $D(1/2,1/2) H D(1,\pm 1) H$, with minus for active and plus for inactive. Execute the column switch, the upper shear, the pivot diagonal, the lower shear, and the row switch. This restores the original coordinates and equals $G$. The word uses $2+3+3+2=10$ H factors. Merge neighboring diagonals at each boundary to give eleven diagonals. Only a fixed number of rational operations is required, so the generated coefficient bit heights are at most a constant times the maximum input bit height plus a constant.

Before merging, the word has fifteen diagonals, of which fourteen and their inverses have norm at most four. The pivot has bound $2L$. Each H and its inverse has norm at most two. For any prefix, submultiplicativity gives $4^{14}2^{10}(2L)=2^{39}L$ for the prefix and its inverse. A prefix of the merged word ends at a cut of this unmerged product, so the same bound applies, including cuts just after H. A contiguous factor interval is one prefix times the inverse of an earlier prefix and is bounded by $2^{78}L^2$.

## Consequence for a routed matching

Every original pair, completed scalar pair, and idle pair uses the same length. The direct sum of their partial prefixes has operator norm equal to the maximum pair prefix norm. The unchanged forward and reverse Beneš routes use $2(2\ell-1)$ H factors each for $2^\ell$ wires. The matching therefore uses $2\cdot 2(2\ell-1)+10=8\ell+6$ H layers. The original count was $8\ell+12$. The one-wire case uses its scalar directly. Because the exact pair endpoint equals the original matrix on the full pair, this substitution introduces no new ideal operator error at completed matchings. Actual diagonal rounding, packing and tape costs remain a separate calculation. [Original pair lowering and rounding analysis](../direct-circulant-fourier/COMPOSITE-OUTER.md)
