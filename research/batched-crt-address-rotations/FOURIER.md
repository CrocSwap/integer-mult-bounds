# Short Fourier transforms with no standalone routing permutations

The transformed CRT layout is followed by the short Fourier stage in
§5.3 of the November 24 tape multiplier. That stage expresses the tensor
of padded short transforms as permutations, phase diagonals and
selected-bit Walsh layers. The permutations route borrowed positions
and pairs. Both kinds of routing can be built into the choice of
working coordinates. The new schedule needs only phase diagonals and
selected-bit Walsh layers. It still uses the internal layout changes
charged by the selected-bit Walsh routine of Lemma 4.1.

## Four occupied fibers

Let $a\ge2$ be a short axis and $M=2^{\lceil\log_2 a\rceil}$ its
padded length. The source's chirp circuit has an auxiliary Fourier
length $r$, the least power of two at least $2a-1$.
Since $M/2<a\le M$ and $a$ is integral, $r=2M$.
The circuit needs $2r=4M$ positions and promises
$U_a\oplus I_{4M-a}$ on them, where $U_a$ is the normalized
Fourier matrix with positive sign.

Choose two fixed bit positions from the other axes in the block.
There are enough bits in the source's four-to-seven-axis groups.
For each fixed assignment of all remaining block bits, the two
chosen bits identify four length-$M$ fibers. Process four batches,
indexed by a two-bit constant $\beta$. In batch $\beta$ use the
virtual work index
$$
       z=(b\mathbin{\mathrm{xor}}\beta)M+t,\qquad 0\le t<M ,
$$
where $b$ is the two-bit fiber label and $t$ is the logical index
on the axis. The active space consists of $0\le z<a$, exactly the
valid positions in fiber $b=\beta$. The invalid part of the active
fiber and the other three complete fibers supply the occupied work
coordinates. Each batch acts on all choices of the unused bits.
The end map is the desired transform on one fiber and the identity
on the three others, so the four batches compose to the padded axis
transform on every fiber even when auxiliary positions contain data
from an earlier axis.

This work index is used to select phase entries and pair operations.
No record is moved to its work index. Toggling one bit of $z$
toggles a fixed physical address bit independently of $\beta$
and independently of the unchosen spectator bits.

## Bit-reversed Fourier order

Write $e(x)=\exp(2\pi i x)$. At size $2m$, split the normalized
radix-two transform into pairs $(j,j+m)$. Apply a Hadamard to the
pair and multiply the second entry by $e(j/(2m))$. The two
size-$m$ transforms now give the even and odd frequency lists.
Repeat on all halves in parallel. Induction identifies the output
at index $\xi$ with frequency $\operatorname{rev}(\xi)$, where
$\operatorname{rev}$ reverses exactly $\log_2 r$ bits. Each
round uses one fixed pairing bit and one phase diagonal. Reversing
the rounds and conjugating the phases gives the adjoint.
Let $P$ be the corresponding bit reversal, so this network
implements $P U_r$ on the first half of the $4M$ work positions.

The chirp unitary of §5.3 multiplies across two equal halves, with
a pair gate
$$
L(z)=
\begin{pmatrix}
 z & \sqrt{1-|z|^2}\\
 \sqrt{1-|z|^2} & -\overline z
\end{pmatrix}
$$
at frequency $\xi$, where $z=\lambda_\xi\sin\phi$ is the
source's scaled chirp multiplier. Use the transform
$A=(P U_r)\oplus I_r$ and index each cross-half gate at virtual
coordinate pair $(\xi,r+\xi)$ by
$z=\lambda_{\operatorname{rev}(\xi)}\sin\phi$.
If $L_{\mathrm{all}}$ denotes this direct sum of pair gates,
the compression of $A^*L_{\mathrm{all}}A$ to the first half is
$$
       U_r^*\operatorname{diag}(\lambda_\xi\sin\phi)U_r .
$$
This follows by conjugating the diagonal by $P$. The cross-half
gate uses one pairing bit. The second half can use this frequency
convention because its coordinates serve as occupied auxiliary
values, restored by the final conjugation.

The pre- and post-chirp phases in the source now give an exact
unitary $V$ with compression $\sin\phi\,U_a$ to the first $a$
positions. The source's amplification consists of $V,V^*$ and
diagonal sign reflections on those positions. Its proof uses only
this compression and the unitarity of $V$. Hence it again gives
$B=U_a\oplus B'$ for a unitary $B'$ on the auxiliary positions.
The source's three chirp diagonals, with the middle one conjugated
by $B^*$ and $B$, implement $U_a\oplus I$ and return the
auxiliary values exactly. Every conjugation, reflection and phase
here has the same virtual work-index convention. This also proves
the inverse by taking the adjoint.

## Fixed-tape layer count

In a radix-two round the first half has Hadamard pairs along the
chosen bit. All pairs in the second half are identities on that
same bit. Every cross-half round has its own single chosen bit.
There is no arbitrary matching left to route. The three-Walsh
pair formulas in §5.3 apply directly to these fixed matchings.
They handle $H,L(z),L(z)^*,I$ with pair-dependent phases.
The source's bound on $|z|$ and its lower bounds on phase
denominators are unchanged by reindexing.

There are at most seven axes per block, four batches per axis and
a constant number of chirp and amplification calls. Each call
uses $O(\log a)$ unitary layers. Synchronize the blocks across the
two types of layer, inserting identity phases or empty local
selections in idle slots. Thus there are $O(1+\log k)$ global
layers, each selecting at most one bit per block. The number of
blocks is $O(k/(1+\log k))$, so the selected-bit width satisfies
Lemma 4.1. The construction still uses full Walsh rounds of that
lemma. It does not improve their width or move cost.

One block contains $O(1+\log k)$ bits, so generating its phase
table is polynomial in $k$. The virtual index, the reversed
frequency and the active-half test all use only block bits.
The full phase stream can therefore use the source's prefix-table
procedure. The exact layers are unitary at their boundaries.
The source's fixed-point analysis applies with the same
$O(k)$-bit precision order. Error budgets for each block phase
and each selected-bit Walsh layer are unchanged in form.

## Explicit complete time bound at fixed exponent

Use the parameter $\rho$ in both Corollary 3.2 and Lemma 4.1.
A selected-bit Walsh layer costs
$O_\rho(V k^\rho(1+\log k))$, and a full phase layer costs
$O_\rho(V(1+\log k))$ including phase generation and application.
All three forward or inverse tensor applications thus fit
$O_\rho(V k^\rho(1+\log k)^2)$. The three CRT conversions fit the
same bound by the packed rotation construction. Their bit
permutations operate on whole records and have no arithmetic error.

The source's pointwise record products, final scaling and rounding,
carry scans and polynomial-time setup fit this bound as well.
Every stage reuses a fixed number of full-volume stream areas and
$O_\rho(V)$ visited cells. With $k=\Theta(\log n)$ and $V=\Theta(n)$,
for each fixed $1/2<\rho<1$ this gives a deterministic fixed multitape
machine with worst-case time
$$
O_\rho\!\left(n(1+\log n)^\rho(1+\log\log(n+2))^2\right)
$$
and $O_\rho(n)$ visited space for the exact product. This is a
bound for the modified fixed-exponent construction. The dependence
on $\rho$ prevents specialization at $1/2$, and the proof makes
no new claim about the rate of the single uniform machine as
$\rho$ decreases.
