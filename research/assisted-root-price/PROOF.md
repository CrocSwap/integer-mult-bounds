# Cost of a shear with a returned Gaussian

Use the [normalization and fresh stages](../p104-monotone-frame-ceiling/input/ROOT-PROOF.md)
of the P104 mixed root. The arithmetic below is a necessary raw price
test. We grant all ordinary work, implementation, compiler and outer fees
for free. No conclusion needs an assumption about the feasibility of those
services. A negative margin already rejects the stated invoice.

## 1. Assisted words

Use complex coefficients, m positive-size calls and g output fields.
Each call uses one main shear plus one returned Gaussian. On the negative
character its query is

    T_i = I − 2R_i,   R_i = U_i V_i,   V_i U_i = diag(0,1).

The two columns and two rows are independent. The positive character
has query I. Thus locally R_i is the sum of one square-zero rank-one
map and one disjoint rank-one projector. Moving invertible ordinary
basis maps to the boundary permits arbitrary common conjugation and
independent factorizations.

In the output basis let E_i select the fields whose product contains
stage i, with support S_i of size r_i. Require E_i R_i = R_i E_i = R_i.
Each fresh stage is an independent indeterminate z_i and contributes
I + (z_i−1)E_i. The negative character must give minus the same stage
product as the positive one. At all z_i=1 this gives

    T_(m−1) ... T_0 = −I.

Varying just z_i gives commutation of E_i with the preceding prefix
and the following tail, by cancellation of the invertible queries.
Conversely these equations suffice by moving the stages out in order.
There are no extra root fields or thin sites in this section. The
[fixed witnesses](#6-fixed-witnesses) use a different contract.

### Defect and the forced Gram

Concatenate the columns U and stack the rows V. Put G=VU and let L
be its strictly lower **block** part. Expansion by increasing query
indices gives I−2U(I+2L)⁻¹V for the negative endpoint. Indeed the
finite inverse series lists exactly the intermediate transitions.
Thus U(I+2L)⁻¹V=I. The product in reverse order (I+2L)⁻¹VU is a
rank-g idempotent, so

    rank(I+2L−G) = d = 2m−g.

The diagonal blocks of this difference are diag(1,0). In particular
d≥1. At d=1 the difference is a column times a row. All helper
entries of both vanish. At each main index the entries are reciprocals.
Rescale the main columns and rows inversely to make these entries one.
Hence the helper Gram is I, both cross Grams vanish, and the main Gram
is sign(i−j), with indices from zero. This extends the rank-one
[shortest-word argument](../five-call-projector-rigidity/PROOF.md).
Since U is onto and V injective, G has rank g. Consecutive row
differences show the only possible main kernel is the alternating
vector. It is in the kernel exactly for odd m. Thus defect one forces
odd m. One call alone cannot have the specified two independent
columns and g=1.

## 2. Rank-three support forces at most five outputs per three calls

Suppose every r_i=3. Join sites when their supports meet. Work first
inside one connected component of c sites. Its union has size g' and
the endpoint on that union is minus the identity. No field can have
empty support. The defect argument applies to each component.

Every site shares at least two coordinates with some other single site.
To see this, let the prefix just before a call be A. Both A and T_i A
commute with E_i. For two distinct coordinates in S_i that never occur
together elsewhere, the corresponding off-diagonal entries of A vanish.
Indeed, before the last earlier call touching either coordinate they
are zero by the cut at that call. They remain zero just after it by the
same cut and remain unchanged until i. If no earlier call touches
either one, use the initial identity. The reverse argument from the
final diagonal endpoint gives zero just after i. If all pairs in S_i
were unique, the before and after blocks on S_i would both be invertible
diagonal matrices. Then T_i on S_i would be diagonal. This is impossible
because of its nonzero nilpotent Jordan part.

Now keep only links sharing at least two coordinates. Each resulting
component of size b has union size at most b+2 by a spanning tree.
There are k≤floor(c/2) such components. Joining them back needs at
least k−1 further identifications. Consequently

    g' ≤ c + k + 1 ≤ c + floor(c/2) + 1.

For c≥5 this is at most 5c/3. For c=2,3 use defect at least one.
For c=4 use defect at least two by the oddness condition. A singleton
is impossible. Summing gives g≤5m/3.

In particular the old relaxed prices at (m,d)=(8,2) and (15,3) require
14 and 27 fields respectively. They can use at most 13 and 25. This
argument allows every support multiplicity, including triple overlaps.

## 3. The bill and the finite reduction

Let H(x)=x^(1−κ). A native leaf has net cost L per port, equal to
the paid rank moment minus the productive helper moment, divided by
104. Here L denotes a price, unrelated to the triangular matrix above.
Use the smallest of the three pinned profiles at the specified κ.
The verifier reads the local invoice of PR6398 and rebuilds the
PR6453 and PR6529 profiles from the MOVE ranks and public nonmain
endpoints. The proof applies to any mixture with this lower bound.
We do not transfer the price to other native programs by analogy.

For n leaves, the minimum internal cost is

    C(1) = 0
    C(n) = min_{1≤a<n} [C(a)+C(n−a)] + 2H(8n)+1−2H(8n+1).
    B(n) = nL + C(n).

This charges the two whole idles, thin call and both productive outputs
at every binary node. A site of size n_i contributes x_i=8n_i to each
selected field. Let M_j be the set of sites for field j. The assisted
margin per port is at most

    sum_j H(1+sum_{i in M_j} x_i)
    − sum_i [B(n_i) + H(1+x_i) + (r_i−3)H(x_i)].

Exposing the returned Gaussian costs its productive credit H(1+x_i).
For n_i=1 this is a rank-nine helper debit. The algebra grants access
even if the physical source cannot deliver it. The four-site and general
rank-three returned-child tests take n_i≥2. They use the top binary node.

Use the [pruning argument](../p104-monotone-frame-ceiling/PROOF.md).
Deleting one leaf of an optimal tree and suppressing its parent removes
a node costing at least −1 and cannot increase other node charges by
concavity. Thus C(n+1)−C(n)≥−1. The r_i field increments when n grows
to n+1 are each at most H(8n+9)−H(8n+1). The returned debit cancels
one such upper bound. Each of the r_i−3 extra idles cancels at least
one more. The net increment including the child bill is at most

    2[H(8n+8)−H(8n)] + 1 − L.

It is strictly negative at n=32 for each price checked and decreases
thereafter. It suffices to maximize the relaxed bill through 32,
independently of the other sizes. This argument requires no construction
at the smaller sizes.

For four sites and six fields, even r_i>3 cannot help. Removing one
extra incidence loses at most H(x_i) and saves that much idle cost.
At rank three Jensen bounds the output sum by 6H(1+4 sum_i n_i).
The verifier checks every sorted size quadruple with the returned debit.
The bound is below −0.5 even at the earlier κ=0.003287014.

## 4. Every rank-three returned-child word

For n in [2,32] set b(n)=2H(1+8n)−B(n). Begin with a separate target
for each incidence and subtract the loss for each merge. Each site has
three incidences, of which one target credit is debited. Thus its
starting contribution is b(n). At most one field can be private to
that site. Indeed on each such coordinate all other queries are
identity, so the endpoint forces it into the minus-one eigenspace
of T_i. This space has dimension one.

If a site has a=2 or 3 nonprivate incidences, allocate b(n)/a to each
of them. For a shared pair of sizes n,t let

    loss(n,t) = H(1+8n)+H(1+8t)−H(1+8n+8t).

For every ordered size pair the verifier gives

    b(n)/a + b(t)/b − loss(n,t) ≤ p_a + p_b,
    p_2 = 0.184,   p_3 = −0.068,

where the subscript b denotes the second site's nonprivate count.
These bounds use the five prices in the README from 0.00331971749 on.

For a field shared by s≥2 sites, sum the pair inequalities over all
pairs and divide by s−1. Each endpoint share occurs once. The actual
merge loss exceeds the resulting average loss by

    sum_{i<j} H(1+x_i+x_j)/(s−1) − H(1+sum_i x_i).

Each partial derivative is nonnegative by concavity. Set every x_i
to 16 for a lower bound. The result s H(33)/2 − H(1+16s) is convex
in s, zero at two and at least 0.556 at three. Thus the extra loss
is at least 0.556(s−2).

Let p be the number of private fields and e the sum of s−2 on shared
fields. Counting gives p=2g−3m+e≤m/3+e by Section 2. The margin is at most

    0.368p − 0.204(m−p) − 0.556 max(0,p−m/3).

This piecewise linear function is increasing on [0,m]. At m it equals
−m/375. This proves a strict shortfall for every arity, every legal
support pattern and arbitrary unequal child sizes. The argument does
not assume equal sizes at any stage.

## 5. Defect one with arbitrary whole idles at one leaf per site

Here g=2m−1 and each call consumes one native helper. Allow arbitrary
r_i≥3. Use the forced Gram in Section 1. The m helper directions form
a direct summand, dual to the helper rows. The remaining m−1 dimensions
carry the main columns u_i and rows v_i. The unique relation on each
side has alternating coefficients, by the Gram rank. Only odd m≥3
can occur.

### A lower bound on total incidence

Put z_i=sum_{j>i} (−1)^j u_j and w_i=sum_{j>i} (−1)^j v_j.
The stage supports u_i and z_i on the left, v_i and w_i on the right.
Indeed applying the following query tail to u_i adds
2(−1)^i z_i. The coefficients start at −2 and alternate by the sign
Gram. Multiplying v_i by the tail on its right adds 2w_i, by the same
recursion in reverse order starting at the last index. Commutation
with the tail gives the claim.

Partition the indices by residue modulo three. For one class of size s
let h count its endpoints (0 and m−1) and o its odd indices. The span of
all its u_i,z_i has dimension 2s−h. Omit z_0=−u_0 and z_(m−1)=0 if present.
In a relation the coefficients of the u_j must be a multiple of the
alternating vector. Compare the unselected indices immediately before
and after each selected interior i, dividing by their alternating signs.
The jump is the coefficient of z_i, so all such coefficients vanish.
An unselected index then forces the multiple to vanish. The same proof
applies to the rows.

The pairing of these two spans has rank 2o. Here are details so this
step can be checked without a numerical rank test. Retain even the
redundant endpoint vectors. Write a_i=1 for odd i and zero otherwise.
The matrix on each pair is skew, with diagonal block and off-diagonal
block for i<j respectively

    [ 0   −a_i ]         [  −1  ] [1  a_j].
    [ a_i   0  ]         [1−a_i ]

These formulas follow by summing alternating signs in the main Gram.
A diagonal odd block is invertible. Eliminate it. The Schur correction
vanishes between indices on the same side, since both couplings use
the same line of the alternating two-dimensional form. Across the two
sides it equals the entire previous block: the scalar factor is

    [1  1] [[0,1], [−1,0]] [−1,0]^T = 1.

The two sides therefore separate. Repeating within each side leaves
only isolated even indices since the parities alternate in a residue
class. Their diagonal blocks vanish. This proves the pairing rank.

A coordinate union containing column and row spans of dimensions l,r
and pairing rank t needs at least l+r−t coordinates. The kernel of
the row constraints within the column span has dimension l−t. The s
independent helper pairs add s to this floor. Thus the union size
is at least 2(2s−h)−2o+s. Over the three classes these bounds sum to
4m−3 since there are two endpoints and (m−1)/2 odd sites.

Split each ordered class into its alternating subsequences and recurse.
For a split of s indices the two child unions overlap on at least
floor(s/2) coordinates. The Gram between the interleaved main rows
and columns factors through that intersection. Its leading square
of side floor(s/2) has one sign above and on the diagonal and the
opposite below. Subtract successive rows to see full rank. If D is
the total incidence and s_i are the three class sizes, this gives

    D ≥ 4m−3 + sum_i J(s_i),
    J(0)=J(1)=0,  J(s)=floor(s/2)+J(floor(s/2))+J(ceil(s/2)) for s≥2.

At each split the sum of child union sizes is the parent union size
plus the intersection. No disjointness between residue classes is needed.
Also, every pair of sites shares a coordinate by its nonzero Gram.
For the field degrees d_j this gives sum_j d_j(d_j−1) ≥ m(m−1).

### Price at all arities

Put F=3H(8)−H(9)−L and c(d)=1+dH(8)−H(1+8d). Section 3 gives margin

    (2m−1) + mF − sum_j c(d_j).

For each odd 3≤m<200 the verifier constructs quadratic minorants
α+βd+γd(d−1) on the integers 0 through m. It sets α to the smallest
residual against a lower enclosure, so interpolation accuracy is
irrelevant. It requires β,γ≥0. Substitute the two incidence lower
bounds to get a strictly negative upper bound. This prices all
coordinate bases at once.

For m≥200 use six levels of the recurrence. At level j the sum of
floors is at least (s−2^j)/2, even with empty children. Thus
J(s)≥3s−63/2 and D≥7m−97.5≥6.5m. Pad by one empty field with zero
loss. The function c is convex on the nonnegative reals. It is increasing
from one onward since H(8)/8 > H'(9). The padded mean is at least
13/4, so Jensen gives sum_j c(d_j)≥2m c(13/4).
The verifier checks 2H(27)−6.5H(8)+F<0. This settles the tail.

## 6. Fixed witnesses

[Three rational words](words.json) preserve the two old overwrite
examples and the extra split query. Each list specifies the two
factors of each outer product in the output basis. Full positions
and mask bits start at zero. Bit j selects the j-th full position,
skipping the thin positions. The verifier checks the product at the
negative character, the full support and prefix equations and every
rank-one pairing. A thin term has pairing zero or one. A full term
has pairing zero. The positive product with stages set to one is
automatically the identity. The argument in Section 1 gives the
formal stage endpoint. This is an algebraic test and grants the
reported prices even if physical delivery fails.

Here only two incidences per full site are included. Replace r_i−3
by r_i−2 in Section 3, omit the returned debit and subtract one for
each thin site. The same cap applies. For a box of child sizes begin
at the lower corner. By concavity, the increase of the output sum
from changing several sizes is at most the sum of the increases
from changing each alone from that corner. Subtract each site's
actual lower cost at its new size. Maximize these independent terms
and add the original output sum less the thin charges. A strictly
negative box bound rejects the entire box. Otherwise the verifier
bisects a longest side, rejecting the run if a singleton cannot be
certified. Thus every size vector is covered. This does not exclude
other masks or longer words.

## Numerical contract

The [integer enclosure engine](../p104-monotone-frame-ceiling/exact.py)
uses the positive series for log with argument at most 1/3 after
binary scaling, a geometric remainder, and the exponential series
through order 48 with twice the next upper term for the remainder.
The latter routine checks its argument is in [0,1]. Integer division
rounds outward. The verifier coarsens the intervals outward again
to billionths. It uses lower costs and upper credits throughout.
The conclusions are for the listed rational prices. No interpolation
in κ, asymptotic acceptance or numerical speedup is claimed.
