# Exact owner test for the five-call inverse word

## Local identity

Use the [five factors and supports](../mixed-projector-root-headroom/BOUNDARY-MODULES.md)
from Section 2. Let t be central and e=t^s for an integer s>0.
Each field is now a block of arbitrary positive finite dimension over
a field of characteristic other than two. Use an invertible matrix
series Q with invertible constant Q₀. At sites 0,1,3,4 use Q. At
site 2 use the actual inverse of that same Q. A,B,C are invertible
constant matrices that act on the two indicated blocks at each stage.
They need not commute with one another or with Q.

With the source columns u_i and rows v_i write R_i=u_i v_i.
In execution order, apply I+R_i ⊗ (Q_i−I), then the stage if present.
The supports of A,B,C are respectively 01,02,03. In particular A
multiplies the first query on the left. Set

    X = AQ−QA,     Y = B−QBQ⁻¹.

The product W has diagonal

    CBQ⁻¹A,  QA,  BQ,  CQ.

Its only possibly nonzero off-diagonal blocks are

    01   e⁻¹ CBQ⁻¹ X
    20   e⁻¹ Y A
    21   e⁻² Y X
    03   e C(Q−I)
    12   e²(I−Q).

To check this identity first set e=1. For each site left multiply
the current four rows by the stated update. That is, form the row
combination with v_i, apply Q_i−I to it and add the u_i multiples
to the four rows. Apply the stage to its two rows before continuing.
The [checker](verify.py) performs these five expansions in the free
word algebra, cancelling only adjacent inverse pairs. The resulting
16 signed terms are precisely those above. For example the numerator
in block 21 is BAQ−BQA+QBA−QBQ⁻¹AQ. At general e conjugate by
diag(e,1,e²,e²), with its inverse on the left. The source table gives
exactly these powers for every nonzero entry. The stages commute with
the scalar conjugation. This is a symbolic identity, without a choice
of matrix size or a test set of scalar stages.

For a series M write ord M for its least nonzero exponent, with
ord 0 infinite. Success means no negative powers and the diagonal
above evaluated at Q₀ as the entire constant term. Then

    success  iff  ord(AQ−QA)>s  and  ord(BQ−QB)>s.

Indeed multiplication on either side by a series with invertible
constant preserves order. Use blocks 01 and 20 and Y=(BQ−QB)Q⁻¹
for necessity. Their two inequalities also make block 21 strictly
positive in order. The other blocks need no test. In particular
the last owner C creates no commutator condition. For commuting
owners the diagonal starts with CBAQ⁻¹ when A also commutes with Q.
There is no need to assume Q²=I.

Every factor has an explicit inverse. For a full site R²=0, subtract
the original update. For a paid site R²=R, replace Q_i by its inverse.
Undo the stages on the correct side and reverse the order. These rules
give the literal Laurent inverse even before the order test. When W
succeeds, the inverse is regular with inverse constant term by formal
series inversion. This statement concerns exact algebra. It does not
validate two separately rounded black boxes as mutual inverses.

## Sharp nesting law

Start at Q=−I of size one. Use d≥1 wrappers from the inside out with
positive integer exponents s₁,...,s_d. Each time use the preceding
product and its actual inverse. At each level allow **every** choice
of three invertible diagonal matrices on the preceding coordinates.
Use one schedule for all choices and require success at every level.
The target constants are obtained by the diagonal rule recursively.

**Theorem.** A schedule succeeds uniformly if and only if

    s_i > sum_{j>i} s_j    for every i.

The least possible innermost exponent is 2^(d−1). The least sum is
2^d−1. The schedule s_i=2^(d−i) attains both.

**Proof.** After one wrapper the error from the constant target has
order at least s₁. Equality occurs at the off-diagonal block 03
because −2 is nonzero. The target is invertible and diagonal.
Suppose the previous uniform error order is at least r. Its actual
inverse also has error order at least r by the inverse difference
identity. Both commutators have order at least r since the constant
is diagonal. If r>s, the new uniform error order is at least

    min(s, r−s).

Indeed the diagonal errors have order at least r. The errors at 03
and 12 have order at least s and 2s. The other three have orders at
least r−s, r−s and 2(r−s). This proves sufficiency by iteration.

For sharpness, keep a nonzero off-diagonal leading error entry and
a diagonal constant different from I. Both properties hold initially
after the first wrapper with identity stages. Given a leading error
entry at two distinct indices, set B=C=I. Take A diagonal with opposite
signs at those indices. The commutator X now has order exactly r.
Block 01 has order r−s. Block 03 has order exactly s since the
previous constant differs from I. These blocks cannot cancel each
other. If r≤s the test fails. Otherwise the smaller order is again
attained off the diagonal, and block 33 preserves the previous
constant within the new constant. This supplies the inductive adversary
using signs alone.

Thus until failure the worst order after level k is

    min_{1≤i≤k} (s_i − sum_{i<j≤k} s_j).

All these orders are positive precisely under the claimed inequalities.
For positive integers, choosing each exponent one greater than the
remaining sum gives the componentwise minimum, by backward induction.

## Interpretation

At depth two with equal exponents one, take identity inner stages
and outer B=C=I. The inner errors are −2t in block 03 and 2t² in
block 12. Of the 16 outer sign diagonals A, exactly the eight with
different signs at 0 and 3 fail. The first commutator detects them.
If all owners commute with the incoming series at every level, both
commutators vanish and unit exponents suffice at all depths.

The exponents measure formal scales. At t=2^(−p) the largest required
inner exponent under the uniform contract gives e=2^(−p 2^(d−1)).
This is not a bit-complexity or tape lower bound. Separate exponents
can be encoded compactly. Actual matchers may prohibit the adverse
diagonal assignments. Conversely nominal inverse calls may fail the
same-realization requirement. No rounded provider, efficient recovery
or κ gain follows here.
