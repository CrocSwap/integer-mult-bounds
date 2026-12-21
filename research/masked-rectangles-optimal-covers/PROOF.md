# Exact binary joint covers for four-bit letters

## Statement and attribution

Use Jacob Sussman's [CrocSwap #8141](https://github.com/CrocSwap/integer-mult-bounds/pull/8141), head `0b581c4f538423fbe2a9d59beb8d2a21f494905c`, specifically Lemma 1, its first-success rectangles and the odd-support Walsh construction on page 6 of `research/masked-rectangles/note.tex`. The source, greedy baseline and application are due to that submission. This local extension optimizes two finite parameters.

Let V be the four-dimensional binary vector space. Write each nonzero linear form by its four-bit coefficient mask. A test on p positions consists of p such masks.

It accepts a difference tuple when **all** p dot products are one in the binary field. Let f(p) be the least length of a list accepting every tuple in (V minus zero)^p. Repetition is allowed. There is no requirement of disjointness. A first-success mask resolves overlap.

**Theorem.** f(1) = 4, f(2) = 8 and f(3) = 19. For p at least four,
$f(p) \geq \sum_{j=0}^3 \lceil f(p-1)/2^j \rceil$.
In particular f(4), f(5), f(6) are at least 37, 71, 134 respectively.

This is a computer-assisted proof. The upper bound for three positions, first-success rule and scaled Walsh identity are kernel checked in `Joint.lean`. The lower bound combines the written deductions below with two finite enumerations, each implemented twice. `Residual.lean` checks the arithmetic lemmas.

## Witnesses

Use the four coordinate masks for one position. For two positions pair the sequence 8 through 15 with (8,9,10,12,11,14,15,13) in decimal. For three positions read each hexadecimal digit as one coefficient mask in coordinate order.

```
85f 143 261 424 c2b abe 5a7 59d bad b97 312 c74 ff9 47b 98c 6d5 7e6 e3a dc8
```

The optional `search.cpp` uses simulated annealing on the number of uncovered differences. It swaps two entries of one coordinate or changes one entry. Its floating-point choices are immaterial to certification.

`verify.py` checks all 256 and 4096 differences, including zero coordinates. It binds the three-position list to the Lean source and the pinned upstream owner routine. First successes contribute once because the scan closes after a hit.

The identity dot(x XOR y,h) = dot(x,h) XOR dot(y,h) makes this an ordered-pair statement.

## General slice bound

For one position the masks must span V. For any first-coordinate nonzero query x, keep the rows whose first mask pairs to one with x. Their other columns cover the remaining positions. Thus the minimum response weight m of this linear query map is at least f(p-1).

Take a response of minimum positive weight m in an injective linear map of dimension k. Delete its m coordinates and pass to the quotient by its span. In a nonzero quotient class the two representatives agree off the deleted set and are complementary on it. If their common outside weight is w then 2w + m is at least 2m.

The quotient response map is therefore injective of dimension k-1 with minimum at least ceil(m/2). Iteration gives the claimed sum at k = 4. In particular f(2) is at least 4+2+1+1 = 8.

Suppose f(3) is at most 18. Pad by repeated tests to length 18. Call the three columns A, B, C. Every nonzero A query selects at least eight rows. Minimum nine would require 9+5+3+2 = 19. Fix a minimum query x0 with eight-row support S. The B,C columns on S form a pair cover.

## Rigidity on eight rows

In either column of an eight-row pair cover, every nonzero query y has weight at least four, since the corresponding other-column masks must span V. The 15 weights sum to 64 as each row contributes eight times. Write e(y) = weight(y) - 4, of total four.

For each nonzero mask h of multiplicity m(h), summing the weights over y hitting h gives 32 + 4m(h). Indeed among these eight queries a row equal to h contributes eight and every other row contributes four. Thus

$$4m(h) = \sum_{y\cdot h=1} e(y).$$

Every multiplicity is at most one. Any y of positive excess hits all eight occurring masks. Those masks exhaust its affine hyperplane, so one query is constant one and each of the other 14 has weight four. Change bases independently in B,C so both old columns list precisely H = {8,...,15}. Order S by B. Call a mask **high** if its top bit is set, equivalently if it is in H.

The collection of nonzero response supports of an H column consists of the full set and seven complementary pairs of four-subsets. Two columns are a pair cover exactly when each response in one intersects each in the other. Equivalently the families of four-subsets have no member in common, by complement closure.

**Finite fact 1.** On eight indexed rows there are 30 such support systems, eight compatible with any fixed one, and no three pairwise compatible systems.

## The local obstruction

For any split of S into two parts consider appending the **same five** (B,C) rows to both parts. Require that both augmented parts be pair covers. The appended masks can repeat.

**Finite fact 2.** Every appended B and C mask must be low. No simultaneous completion by fewer than five rows exists, since padding one with a high row would contradict this fact.

1. `obstruction.py` runs through all 8! orders of H and deduplicates by the sorted list of response supports. This loses no extensions.

   If two orderings have identical support systems their injective response maps have the same image after adjoining zero.

   The isomorphism of their query spaces preserves the constant-one query, so the dual change of coordinates sends all possible appended forms bijectively to forms with the same high status.

   Keep B in increasing order and all eight compatible C representatives. Test all ordered pairs of compatible partners for a third system.

2. For each partner test the 128 splits up to exchanging parts. In each column enumerate all size-five multisets from the 15 nonzero masks. For a query with old support Y the appended weight must be at least 4 minus the smaller of its two part counts.

   In particular all queries except the constant-one query require at least two. These are necessary span conditions.

   Sort the appended B masks and permute every admissible C multiset in every distinct order. This covers all joint matchings.

   For each (y,z) missed on either part, the appended rows must supply a hit. Bitwise union tests exactly those holes.

   The code checks 3,850,560 matchings. Of 1,024 partner/split cases, 856 have zero completions and 168 have 80 each under this counting convention. No survivor contains a high mask.

3. Independently `dual.py` generates response spaces from the all-ones word and three balanced generators with first bit zero. Every such space has this basis by taking the kernel of evaluation on the first bit.

   Require weight four for all seven nonzero sums of the three. The resulting compatibility graph has 30 vertices, degree eight and no triangles.

4. In the second search suppose B has a high appended mask, exchanging columns if needed. Enumerate sorted B extensions and splits with the necessary weight conditions.

   For each compatible C space and each old nonzero C response z, compute the allowed five-bit words meeting every appended B response required by a hole at z.

   Extend a basis one vector at a time by trying all allowed words and enforcing the induced XOR sums. This covers every linear extension of the C responses, even permitting zero appended C masks.

   All 1,792 cases fail. A positive control without the high requirement succeeds for four of eight partners.

## Closing the contradiction

Normalize x0 to the high-bit query in column A. At most ten outside rows have nonzero three-bit A masks. Under the stated convention all ten do. A zero A mask would contribute no hits to any query.

For each nonzero low query x, the A queries x and x+x0 split S into complementary parts and select exactly the same outside rows. Their B,C columns must give two pair covers. By finite fact 2 each such outside weight is at least five and a weight-five selection contains only low B,C masks.

If any outside row had a high B or C mask, send its three-bit A mask to 1 by a change of basis. Queries 1,3,5,7 would each have outside weight at least six.

The seven outside weights sum to at most 40. Their odd weights are either absent or number exactly four, since parity is a linear functional of the query.

Four odd weights require at least one among those four queries, giving a minimum total of 7+3 × 6+3 × 5 = 40. In this equality case the three other queries 2,4,6 would all be odd, impossible since 2 XOR 4 = 6.

With no odd weight the sum is at least 42. The same integer contradiction is checked directly by `Residual.noHigh`.

Thus the constant-one queries on B and C over S both vanish off S. Each of these two queries selects exactly S. Slicing on each in turn shows that (A,C) and (A,B) on S are also pair covers. Eight-row rigidity now applies to all three columns. This contradicts finite fact 1. Therefore 18 tests are impossible.

## Table and Walsh application

`transitions.bin` has 4096 records in lexicographic delta order. At byte offset 4 × (256 × x + 16 × y + z) the first three bytes encode a little-endian hit bitset, indexed from zero in witness order. The last byte is the first successful index or 255 for no hit. This is the complete local difference table for p=3,t=4.

For a source label, the three source dot products under the selected test supply its orientation. The target orientation is their complement.

All 152 oriented rectangles are obtained from the upstream `cuts` function with only the test list supplied. Integer row masks verify 4096 × 3375 = 13,824,000 directed edges.

Take four positions over 16 letters. The charged polynomial P(r) = (2-r)(4-r)/8 expands in binomial coefficients of 4-r with coefficients 0, -1/8, 1/4. At distances one and three the owned corrections are -3/8 and +1/8. They give identity entrywise.

`verify.py` checks the 65,536 difference classes with exact fractions. Every class represents 65,536 ordered pairs by translation.

Removing first ownership on triples breaks 11,900 classes. The Lean proof handles the distance-one correction as a single indicator and verifies the four possible triple supports.

The free incidence per label per side is 4 × 4 + 4 × 19 = 92 instead of 4 × 4 + 4 × 23 = 108. Counting all oriented free groups gives 4 × 16^3 × 8 + 4 × 16 × 8 × 19 = 140800 instead of 142848. These optima concern the rule using a separate linear test list for each odd support and all orientations. The charged contribution is unchanged.

## Open next questions

Can the pair-slice obstruction sharpen the 37 lower bound at p=4? A first check would classify compatible 19-row minimum slices. Arbitrary nonlinear cuts and sharing across supports remain open. The recursive tape implementation and square-root endpoint require further proof.
