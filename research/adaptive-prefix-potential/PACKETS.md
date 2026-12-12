# The minimum-defect packet

Work over the binary field. This argument does not use the potential or
a bound on the number of live coordinates. It covers several simultaneous
main directions per call.

Take m calls. Each has a ≥ 1 main directions and b ≥ 0 helper directions.
Use the tangent and local equations

    R_i = U_i V_i + H_i P_i,       V_i U_i = 0,   P_i U_i = 0.

The column matrices U_i,H_i have a,b columns and the row matrices V_i,P_i
have a,b rows. Allow arbitrary H_i. At the call there is an idempotent E_i
that fixes U_i on the left and V_i,P_i on the right. It commutes with
the prefix sum of earlier tangents. The sum Z of all tangents is idempotent
on an arbitrary ambient space. Write N=m(a+b) and d=N−rank Z.
The stage and prefix equations are explicit hypotheses.

**Theorem.** Necessarily d ≥ a. If d=a then m is odd. At every call
with a positive even number of predecessors and at least one successor,

    rank E_i ≥ 4a+b.

Thus for odd m ≥ 5, including 17 calls, rank 2a+b per stage cannot
implement the minimum-defect packet. The theorem permits inactive
output directions and does not assume a minimal ambient factorization.

## Reduction of an arbitrary frame

Concatenate all column blocks into C and stack the corresponding rows
into D, so Z=CD. Put G=DC. The map D sends the image of Z injectively
into the fixed space of G, with inverse C there. Conversely C sends any
fixed vector into the image of Z and D recovers that vector. Thus
rank(I+G)=d. The main diagonal block of I+G at each call is the identity
of size a, which proves the first bound.

For equality factor I+G=XY through a dimensions. Denote the row groups
of X by X_i (main) and X'_i (helper), and the column groups of Y by
Y_i and Y'_i. The equations give X_i Y_i=I and X'_i Y_i=0. Hence
X_i,Y_i are mutual inverses and X'_i=0. Change the main coordinates
within each call by the block basis X_i, leaving the helpers alone.
This replaces U_i by U_i X_i and V_i by its inverse basis acting on
V_i. Both main factors of I+G are now identities. For each call use
the triangular basis with diagonal identities and top right block Y'_i.
Its inverse is itself. It leaves the main column and helper row unchanged,
adds a combination of helper rows to the main rows, and makes the helper
columns of Y zero. These changes preserve R_i and all required supports.
In particular they do not require E_i to support H_i.

In this basis the Gram on main labels has zero diagonal blocks and
identity blocks everywhere else. The Gram on helpers is the identity.
The two cross Grams vanish. If m is even, the main Gram is invertible
since its square is the identity. Thus G is invertible. But G³=G² by
idempotence of CD. This would give G=I, contrary to d=a>0.

## The interior stage

Use the new bases. Write A for the prefix at i, with t earlier calls.
The image of E_i contains the columns of

    U_i,   A U_i = sum_{j<i} U_j.

Its row space contains

    V_i,   V_i A = sum_{j<i} V_j,   P_i.

For even positive t and a later call, each displayed main pair has
rank 2a. In the column pair, application of a later main row gives
the two blocks I,0. An earlier main row gives I,I. This proves
independence. Transposition of the Gram gives the same row argument.
The helper rows are independent of both by pairing with H_i.
All these 2a+b rows kill all 2a columns. The four main products are
zero, tI, tI and t(t−1)I. Restriction of the row space of an idempotent
to its image is injective since each such row equals its product with
that idempotent. Hence the image has dimension at least 2a+(2a+b).

The verifier constructs main columns on m−1 blocks as the coordinate
inclusions and their sum. Its rows are the projections plus the sum
of all projections, with just the sum for the last site. It checks the
identity endpoint and the paired subspaces for 27 examples. The
universal reduction above supplies the proof.

## A common idle at a fixed cut

Consider two or more stages each selecting the same root plane and
one parent plane, with two distinct parents. All planes are coordinate
summands. Suppose a single idle projector J is to carry the product
of these stage variables. At the cut, write the proposed local
factorization for each variable z, with all other variables set to one,

    I + (z−1)E_i = (I + (z−1)P_i)(I + (z−1)J).

Comparing coefficients in z−1 gives E_i=P_i+J and P_i J=0. Idempotence
of E_i gives J P_i=0. The reverse order gives the same conclusion.
Thus E_i J=J E_i=J. Intersection forces im J into the root plane.
Also J kills every nonroot summand since each is absent at some stage.
For rank two, J is exactly the root projector, even without orthogonality.

A bypass of a rank-one query I+q u_i v_i must see unchanged data there,
so J(I+q u_i v_i)=J as a polynomial in q. If u_i has nonzero root
component and v_i is nonzero, J u_i v_i is nonzero, a contradiction.
This excludes the literal common idle at this cut. It permits no inference
about a moving idle or a basis that changes between the factorizations.
