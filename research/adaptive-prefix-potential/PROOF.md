# A prefix potential for adaptive helpers

All matrices act on finite binary vector spaces. A row acts on the left of
a column. The prefix A starts at zero. Add each tangent to A in order.
For example the product of the factors I + qR, with q² = 0, is I + qA.
The result below starts from the tangent rules. It makes no assertion
that an arbitrary native word reduces to these rules.

A FULL step chooses a decomposition S ⊕ T that reduces A (both parts
are invariant), with dim S = 3. Add

    R = u v + h p.

Here u is a nonzero column in S. The independent rows v,p vanish on T
and kill u. The column h is arbitrary on the entire space. The splitting
can change at each step. Equivalently, a rank-three source idempotent
commutes with the current prefix and supports u on the left and v,p
on the right. Different source idempotents need not commute.

A local THIN step adds one rank-one matrix supported on both sides in
a reducing summand of dimension at most three. Zero extension to three
is allowed. An unrestricted THIN step adds any rank-one matrix.

**Theorem.** Suppose the final prefix is idempotent of rank g. For f FULL,
t local THIN and w unrestricted THIN steps,

    3g ≤ 5f + 3t + 5w.

The coefficient 5 for FULL is sharp even when t = w = 0. The coefficient
5 for unrestricted THIN is only an upper bound. In particular, FULL calls
alone cannot beat five outputs per three calls by retaining completed
coordinates, by changing bases, or by linking any number of live components.
There is no bound on ambient dimension or on the rank of the prefix.
One can append zero coordinates and retain released diagonal outputs as
untouched summands. Similarity changes are free for this necessary test.

## The invariant

Write r for rank and n for nullity. Define

    Φ(A) = 2r(A) + 2n(I+A) − r(A²) + n(I+A+A²)/2.

The last nullity is even. On the kernel of the quadratic, A gives the
action of a root of the irreducible binary quadratic, so that the kernel
is a vector space over the four-element field. The score is additive
under direct sum and invariant under similarity. On a rank-g idempotent
the value is 3g. The quadratic term matters. On the local prefix with
binary row masks (2,3,1) add the tangent with row masks (2,0,4) and
a fourth output row 4, starting that coordinate at zero. Without the
quadratic term the increase is six.

## Why one outside coordinate suffices for each inequality

In a reducing splitting the prefix before a FULL is diag(A,B), with A
of size three. Write h as (b,c). The result and the local test are

    M = [D   0]       L = [D   0]       D = A + u v + b p.
        [c p B]           [δ p 0]

Set δ to zero for c in im B, and one otherwise. Then

    Φ(M) ≤ Φ(B) + Φ(L).

Here are the four comparisons, including the sign of the square term.

* The rank of M is r(B) plus the rank of x ↦ (Dx, [c]px) after the
  bottom component is taken modulo im B. That extra rank equals r(L).
* For either polynomial I+X or I+X+X², projection of the kernel to S
  lands in the kernel at D. Its own kernel is the kernel at B. Thus the
  nullity at M is at most the sum at D and B. The value at D equals the
  value at L since the last diagonal entry of the polynomial at L is one.
* The bottom left block of M² is c p D + B c p. Its last block is B².
  Quotient first by the image of the last block. Then project the bottom
  space further modulo im B. The remaining map on S has rank r(L²)
  since its components are D² and [c]pD. Projection cannot increase rank.
  Thus r(M²) ≥ r(B²) + r(L²).

The outside coordinate bounds one change in score. It does not replace
the live state or restrict the choice of a later helper.

## Exact finite part

Choose a basis of S starting with u and then dual to v,p on the quotient
by u. Thus u is the first column, v the second row and p the third row
of the identity. In low-bit-first row masks, enumerate as follows.

    for A in {0,...,7}³:
        for h in {0,...,15}:
            L = diag(A,0) XOR (2,0,0,0) XOR outer(h,4)
            record Φ(L) − Φ(A)
        for h in {1,...,7}:
            record Φ(A XOR outer(h,4)) − Φ(A)

The second loop uses a basis in which the THIN row is the third row.
The complete histograms in order of increasing difference are

| Step | First | Counts | Last |
| --- | ---: | --- | ---: |
| FULL | −5 | 16, 76, 406, 854, 1174, 1984, 1488, 1172, 796, 162, 64 | 5 |
| Local THIN | −3 | 232, 450, 672, 876, 672, 450, 232 | 3 |

The [verifier](verify.py) computes each value by elimination and also by
counting images and solutions on all input vectors.

For an unrestricted THIN, write j(A) = r(A) − r(A²). This is the dimension
of im A intersected with ker A. The quantity r(A)+j(A) can increase by at
most two. Indeed, the square changes by rank at most two (its difference
has image in the span of the added column and its image under A). This
suffices if rank does not increase. If rank increases, the new image contains
the old image with codimension one and the new kernel lies in the old
kernel. This follows from equality in the rank sum bound for a rank-one
addition. Thus j increases by at most one in this case. The linear
nullity increases by at most one, and the quadratic nullity by at most two
by the same two-column argument. The score increase is at most 2+2+1.
On row masks (0,4,4,11), adding (2,0,0,0) increases Φ by four. This
refutes a three-unit step argument with this potential for arbitrary THIN.
It does not refute a bound on closed words.

Sum the inequalities from zero. For sharpness, use the three terms of
[PR #5455](../binary-helper-five-thirds/PROOF.md) on supports abc, bcd,
cde. Put X=(b+c)(b*+c*) and Y=(c+d)(c*+d*). The terms are

    aa* + X,   bb* + cc* + dd* + X + Y,   ee* + Y.

They sum to the identity. The verifier checks prefix commutation and
the decomposition of each term as a rank-one nilpotent and a rank-one
projector that annihilate each other on both sides. Factoring these two
terms gives u,v and h,p. In particular p kills u and differs from v
since the projector has nonzero square. Each step increases Φ by five.
