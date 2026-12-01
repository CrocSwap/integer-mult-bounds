# Contracting the raw and canonical adjoints

Let $A$ be the width-13 Clifford dictionary matrix from [#7824](../clifford-two-site-canonical/PROOF.md), with columns $(\operatorname{vec} V/4)^{\otimes 13}$. Let $E$ isometrically embed a two-site tensor by placing eleven copies of the frozen matrix unit before it. Independent left and right Clifford basis changes reduce the frozen matrix unit to $E_{00}$. They act unitarily on both spaces and permute the dictionary columns up to unit phases. The eigenvalues of
$$
 H = E^* AA^\dagger E = (A^*E)^* A^\dagger E
$$
are the squared cosines of the principal angles. The Gram of [#7824](../clifford-two-site-canonical/DOUBLE-READOUT.md) is invertible, so $A^\dagger E=(A^*A)^{-1} A^*E$.

## Symmetry blocks and multiplicities

Let $E_{ik}\otimes E_{mn}$ have unordered row pair $\{i,m\}$ and unordered column pair $\{k,n\}$, including repetitions. Left and right diagonal Cliffords fix the frozen unit and preserve the dictionary span. Within each unordered pair, the diagonal $S$ gates determine the coordinate sums in $\{0,1,2\}$. For two differing coordinates the diagonal $CZ$ gate determines whether the two ones belong to the same index. These characters distinguish all unordered row and column pairs. Consequently $H$ couples only terms with the same pair on each side. Every antisymmetric tensor lies in the kernel because all dictionary columns are symmetric under the exchange of the two sites.

Use the orthonormal symmetric monomial basis. A monomial on two distinct units is the sum of its two orderings divided by $\sqrt{2}$, so its raw and canonical adjoints are each $\sqrt{2}$ times the value on one ordering. If both index pairs are distinct there are two basis vectors, the direct pairing $((i,k),(m,n))$ and the crossed pairing $((i,n),(m,k))$. Otherwise the block has dimension one. Independent computational linear basis changes preserve $E_{00}$ and the dictionary span, so the row and column pair types can be evaluated at the following representatives.

| Type | Representative | Number of unordered pairs |
|---|---|---:|
| 00 | $(0,0)$ | 1 |
| xx | $(1,1)$ | 15 |
| 0x | $(0,1)$ | 15 |
| xy | $(1,2)$ | 105 |

The product of the row and column type counts gives the block multiplicity. For entries $(a,b,c)$ of a two-dimensional block, $a,b$ are the diagonal entries and $c$ is the off-diagonal entry. The squared cosines are the roots of $t^2-(a+b)t+ab-c^2$, each with the block multiplicity. The rational one-dimensional values and these roots specify every positive angle. The replay verifies 11 distinct positive rational roots and one irreducible quadratic with two distinct real roots. It checks the extremal ordering using strict principal-minor inequalities for every two-dimensional block.

## A scalar contraction at each symplectic map

Write a Pauli mark as $u=(z_u,x_u)$ with $z_u,x_u\in\mathbb F_2^4$. Let $Z$ be the computational Lagrangian, $X=SZ$, $j=4-\dim(Z\cap X)$ and $h_j=4^{-13}(-1/32)^j$. For the basis pair $e=((i,k),(m,n))$ define
$$
 c_e(S;K)=
 \sum_{x_{u'}=i,\ x_{v'}=k}
 (-1)^{z_{u'}\cdot m+z_{v'}\cdot n}\,K(Z,u';X,Sv').
$$
Here $K$ is the marked-Lagrangian inverse of #7824. Put $K_0(Z,u';X,w)=h_j \mathbf{1}_{u'=w}$. The [two-site Pauli synthesis formula](../clifford-two-site-canonical/DOUBLE-READOUT.md) gives $c_e(S;K)E_{i\oplus m,k\oplus n}$ for the synthesis of the canonical coefficients at $S$. It gives the same formula with $K_0$ for the raw coefficients. This synthesis multiplies each coefficient by its lifted Pauli translate $V_{S,p}$ and sums over $p$. The 256 translates are Hilbert-Schmidt orthogonal, each with squared norm 16. For two monomials in a common block their output matrix units coincide. Their coefficient inner product at $S$ thus equals $c_e(S;K_0)c_f(S;K)/16$. Both scalars are real. If the matrix units differ within a monomial, multiply the inner product by two for the two $\sqrt{2}$ factors.

## Average over ordered mark pairs

Let $P=\operatorname{Stab}(Z)\subset\operatorname{Sp}(8,2)$ and choose any symplectic transport $T_X$ with $T_X Z=X$. Every map $S$ satisfying $SZ=X$ occurs once as $S=T_Xp$ for $p\in P$. For fixed marks $v,v'$, the ordered pair $(pv,pv')$ is uniform on its $P$-orbit $\mathcal O(v,v')$. By orbit-stabilizer,
$$
 \frac{1}{|P|}\sum_{p\in P}
 \mathbf{1}_{T_Xpv=u}\mathbf{1}_{T_Xpv'=w}
 =
 \frac{\mathbf{1}_{(T_X^{-1}u,T_X^{-1}w)\in\mathcal O(v,v')}}
 {|\mathcal O(v,v')|}.
$$
The formula includes zero and repeated marks. For each orbit the replay sums the product of the right-hand signs over $v,v'$ in it and divides by the orbit size. For each $X$, it sums these averages with the raw left-hand signs over $u$ at each $w$, then multiplies by the canonical signed sum over $u'$. Multiply by $h_j |P|/16$, apply the symmetric-basis factor, and sum over $X$ to obtain a block entry.

The parabolic generators are the elementary linear changes of basis and symmetric shears from #7824. On ordered mark pairs they produce 16 orbits in a domain of $256^2$ states. Adding one symplectic basis exchange induced by a Hadamard gate reaches all 2,295 Lagrangians and supplies inverse transports. Within a block, a computational change of basis fixing the two row indices preserves both monomials and permutes $X$. The replay uses the subgroup generated by the linear moves that fix the row indices. The four row types yield 19, 47, 47 and 154 space orbits, respectively. The calculation uses integer sums with shared denominators and converts to rational entries at the end.

## Exact controls

- The calculation recovers the raw normal operator by using $K_0$ in both slots. Each block agrees with #7824's separate support-graph and sign count.
- Applying the central Gram to the canonical marked kernel on all 354 representatives recovers the raw right-hand sides. The calculation also checks both off-diagonal entries of each two-dimensional block.
- For the all-frozen line, the independent radial inverse from #7821 gives the coefficient at every Pauli translate as $a_j\overline{V_{00}}$ for a five-element profile $a$. The raw coefficient is $4^{-13}(-1/64)^j\overline{V_{00}}$. Sum their inner product using $\sum_p |V_{00}|^2=16$ and multiply by the number of symplectic maps in each shell. This gives the same maximum as the ordered-pair contraction.
- Managed Python integers and containers allocate during the calculation. The enumerations are bounded by the 2,295 spaces, $256^2$ mark pairs, and the predecessor's three marked actions. The replay sums over these finite domains in place of the full group of 47,377,612,800 symplectic maps.
