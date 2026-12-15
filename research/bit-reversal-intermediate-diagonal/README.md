# Padding for bit reversal with a diagonal between two convolutions

Can a different phase on each intermediate coefficient get around the shift-rank barrier? This is the second question in [Nick Petalas's handoff](https://github.com/CrocSwap/integer-mult-bounds/discussions/1166#discussioncomment-20066769) and its [source note](https://github.com/CrocSwap/integer-mult-bounds/blob/ca21a18851aae1a3df7b4af608ffa575c7ae463f/research/bit-reversal-convolution-bounds/README.md). The diagonal can have full shift displacement. We instead bound the changes in the **ratio of consecutive phases** and bound how often any one ratio occurs.

## Result

Let $N=2^h$, $x=2^{\lfloor h/2\rfloor}$ and $y=N/x$. The ordinary bit reversal $P$ sends $e_i$ to $e_{b_h(i)}$, reversing the $h$ bits of the index. Work over **any field**. Suppose

$$P=A D B,$$

where $B$ is $M$ by $N$, $A$ is $N$ by $M$, both are Toeplitz, and $D$ is any $M$ by $M$ diagonal. This includes two fixed convolutions with contiguous coefficient windows and arbitrary pointwise scaling in between, even with zero entries. Full rank forces $M=N+t$ for $t\ge0$. Then

$$
N+t\le (h+13+5t)(x+y+4+3t).
$$

Consequently equal widths are impossible for $h\ge12$. For $h\ge18$ at least $x/16$ extra intermediate coordinates are necessary. The result leaves open a constant-factor expansion, nonuniform endpoint masks and longer networks. It gives no change to the multiplication exponent.

## Rank argument

Write $S,T$ for the one-place cyclic shifts on the input and intermediate windows, with $Se_i=e_{i+1\bmod N}$. Use $\rho$ for rank. A shifted Toeplitz matrix agrees with its other shift except on one row and one column. Thus $\rho(AT-SA),\rho(TB-BS)\le2$ including for rectangular windows. Set

$$U=P^{-1}SP,\qquad V=US^{-1}.$$

### Two facts about the target

1. $\rho(SV-VS)\le h+1$. Indeed $(SV-VS)S=SU-US$. On indices $S$ increments from the low end, $U$ from the high end. If an index has at least two zero bits, the two increments have disjoint carry intervals, each ending at its first zero. They commute there. Only the all-ones index and the $h$ one-zero indices can give nonzero columns.
2. Every eigenspace of $V$ has dimension at most $x+y$. In each cycle a vector satisfying $Vv=\lambda v$ is determined by at most one coordinate. This includes $\lambda=0$ and requires no diagonalizability. To count cycles, $V$ first subtracts one and then increments from the high end. There are $x$ exceptional starting indices where the subtraction leaves all upper $\lceil h/2\rceil$ bits equal to one. At most $x$ cycles meet these indices. In every other cycle the low part decreases by one modulo $x$ at each step, so its length is a multiple of $x$. There are at most $N/x=y$ such cycles. This coarse bound avoids needing the sharper cycle census in the source note.

### Transfer to the phase ratios

Put $d_i=D_{ii}$. Define diagonal $R$ with $r_i=d_{i-1}/d_i$ when $d_i\ne0$ and zero otherwise, with indices cyclic. At most $t$ entries of $D$ vanish since $\rho(D)\ge N$. Hence $\rho(DRT-TD)\le t$ by counting possible nonzero rows.

The following calculation is the key to allowing singular diagonals. It uses $SP=PU$, while $AD$ has a kernel of dimension $t$.

$$
\begin{aligned}
AD(RTB-BU)&=A(DRT-TD)B+(AT-SA)DB,\\
\rho(RTB-BU)&\le t+2+t,\\
e:=\rho(RB-BV)&=\rho(RBS-BU)\le 4+2t.
\end{aligned}
$$

The last line also uses $\rho(TB-BS)\le 2$. Let $E=RB-BV$ and $F=TB-BS$. Commuting the shifts through $B$ in both orders gives

$$
(TR-RT)B=TE+FV+B(SV-VS)-ES-RF.
$$

Since $B$ has rank $N$, restriction to its image loses at most $t$ in rank. This proves

$$
\rho(TR-RT)\le t+2e+4+(h+1)\le h+13+5t.
$$

The left side counts the changes in the cyclic list of $r_i$ exactly, since multiplying the commutator by the inverse shift leaves a diagonal of differences. In a nonconstant cyclic list every distinct value occurs immediately after some change. The same upper bound on the number of distinct values includes the constant case.

For each scalar $\lambda$, let $f_\lambda$ count positions with ratio $\lambda$. By injectivity of $B$,

$$
N-(x+y)\le\rho(V-\lambda I)
=\rho(B(V-\lambda I))\le e+M-f_\lambda .
$$

Thus each value appears at most $x+y+4+3t$ times. Multiplying the two bounds gives the result.

### Constants

For $h\ge12$, $16(h+13)\le7x$ and $4\le y/16$. The first inequality holds at 12 and 13 and persists on adding two since $x$ doubles. At $t=0$ the right side is at most $(7x/16)(33y/16)<N$.

For $h\ge18$, $16(h+13)\le x$, again by starting with the two parities. If $16t<x$, the two factors are at most $3x/8$ and $9y/4$ respectively. Their product is at most $27N/32$, a contradiction.

## Reproduction and scope

From the repository root with full Git history and CPython 3.12, run

~~~sh
python3.12 -B scripts/research_package.py --package research/bit-reversal-intermediate-diagonal
python3.12 -B scripts/check_research_commit.py --package research/bit-reversal-intermediate-diagonal --check-source-history
python3.12 -I -W error -O -B research/bit-reversal-intermediate-diagonal/verify.py
~~~

The generic replay uses only the Python standard library. It constructs the permutation explicitly up to height 18 and checks the carry and cycle budgets. It tests the numerical thresholds up to height 512. Over small prime fields it enumerates 17,057 factor triples across four dimension and field choices, checking every invertible product (1,818) using exact elimination. These products may be arbitrary invertible matrices. This checks the transfer inequalities on actual data with their measured commutator ranks. An additional 300 seeded draws include singular diagonals.

There is a positive control with $M=N(N-1)+1$. Select just the middle coordinates $iN$ for $0\le i<N$ using $D$. Place ones on the diagonals $iN-i$ of $B$ and $b_h(i)-iN$ of $A$ (row minus column). Each selected row of $B$ and column of $A$ has only its intended entry, since the corresponding windows of length $N$ are disjoint. This realizes the permutation. Nine small checks over three fields also remove a selected coefficient and require failure.

[PhaseBound.lean](PhaseBound.lean) is a separate proof of the rank and counting argument. It takes the two target-specific bounds, the shift identities, full rank and the two Toeplitz boundary bounds as explicit hypotheses. It proves the phase-ratio estimate, commutator transfer, fiber and cyclic run counts, product inequality and large-height padding inequality. The bit-index arguments and the square corollary above are written proofs. The finite tests provide controls for those arguments.

The optional Lean proof uses Lean 4.36.0 and Mathlib at `fc4f59e577feb1a4956671bc04ac18aaaf8cd842`. In a separate project with that snapshot, put the file at the project root and run the following in a POSIX shell

~~~sh
lake env lean -o PhaseBound.olean PhaseBound.lean
lake env sh -c 'LEAN_PATH=".:$LEAN_PATH" leanchecker --verbose PhaseBound'
~~~

The file prints the theorem type and the axioms it uses. The existing formal project and the generic Python replay have no dependency on this separate check.

## Open next questions

1. Can a constant-factor middle expansion realize the permutation? It would still have linear volume. Try the first structured case $M=2N$ with independently chosen phases. The rank lost on restricting to the input image can now be linear.
2. Can the argument tolerate arbitrary nonzero weights on the target entries? This would also cover free endpoint rescalings. Start with weights for which the two increment orders agree outside a sparse exceptional set. Arbitrary weights can break that agreement even when the underlying indices coincide.

## Credit

Nick Petalas posed the intermediate-diagonal question and developed the preceding shift-rank obstruction, building on the bit-reversal question of David Harvey and Joris van der Hoeven. The argument here uses separate elementary carry and cycle bounds. OpenAI Codex (GPT-6) developed this extension, its Lean component and the finite checks. Apache-2.0.
