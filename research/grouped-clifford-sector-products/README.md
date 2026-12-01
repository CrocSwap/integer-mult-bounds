# Reuse low Clifford products across high sectors

**Scoped construction.** Two ternary-addressed operands can each use up to two distinct nonzero low Clifford charts. If the high-sector selector for each chart is an affine-quadratic Boolean indicator, the complete grouped branch multiplies the operands on fixed sequential tapes in O(n) time and O(n) space. Each distinct ordered pair of low charts is contracted once. This also covers the repeated-word inputs with signed defects in Ali Romman's [PR #7851](https://github.com/CrocSwap/integer-mult-bounds/pull/7851).

The pinned sector consumer runs 4^h low products for h high sites. The grouped consumer runs at most four. Both the sparse and dense 6,561-bit fixtures take four low products instead of 256 and agree with the original caller and direct integer multiplication. These are exact call counts.

## Admission

Keep the geometry of #7851. For n declared bits, take N = 3^m with n ≤ N < 3n when n > 1. Split m = k + h with 0 ≤ h ≤ k, and let S = 3^k and B = 2^S. The site x of the high binary cube occupies the block starting at S d(x), where d(x) = Σ xᵢ3ⁱ. A raw defect A is

$$
 A=\sum_{x\in\{0,1\}^h} A_x B^{d(x)}.
$$

The pinned sector recognizer reads the literal bits, rejects any occupied ternary hole and certifies each low block Aₓ. Its fit is deterministic on the low table, so equal tables give equal labels. Group equal nonzero labels, up to two per operand. For each group i, let Uᵢ be its low integer and aᵢ(x) the Boolean indicator that x belongs to that group. Fit each aᵢ on the high cube using the same recognizer on its complete ternary-padded bit stream. Empty low blocks contribute zero. The fit fails if either recognizer rejects or more than two low types occur.

Thus the admitted defect is exactly Σᵢ Uᵢ Σₓ aᵢ(x)B^d(x). The producer takes O(N) using the pinned sector recognizer and at most two additional high-table fits. A grouped lookup compares at most two polynomial-size low chart labels per high prefix. The costs O(2^h poly(m)) and O(3^h + 2^h poly(h)) are O(N) for h ≤ k. The branch also uses #7851's existing exact admission for a literal repeated word plus or minus a shifted defect.

## Grouped multiplication and carry

For left group i and right group j, compute P = UᵢVⱼ once by the pinned four-pass low contraction. Their contribution to the defect product has coefficient P cₜ at high address t, where

$$
 c_t=\sum_{d(x)+d(y)=t} a_i(x)b_j(y).
$$

High trits 0, 1 and 2 select 00, either mixed orientation, and 11 respectively. Fix t. By the affine-quadratic fit, 2aᵢ is an unsigned affine indicator minus its signed quadratic character, and likewise for 2bⱼ. Applying the high trit constraints to each of the four products of characters gives either zero or a signed power of two. The same substitution as in #7851 proves this: a determined variable substitutes into the affine equations and phase. Summation over a free variable doubles the result on the kernel of the phase derivative and cancels elsewhere. Each of the h substitutions contributes at most one doubling.

The sum of the four signed weights, with the signs of the expansion included, is exactly 4cₜ. To obtain P cₜ, add or subtract at most four shifts of P and divide the exact numerator by four. This divides a nonnegative multiple of four even when a partial sum is negative. It uses a bounded number of long additions per high address. Multiplication of the long word P by a general h-bit count would require a separate cost argument.

Carry in increasing t. Add P cₜ to the incoming carry, emit the low S bits and pass the quotient by B to the next block. Because each Uᵢ and Vⱼ has highest possible occupied bit (S−1)/2, P < 2B. Because each high trit admits at most two choices, cₜ ≤ 2^h. The carry stays below 4·2^h by induction, using B ≥ 2. Every partial signed sum has O(S+h+1) bits. The last carry completes the pair's ordinary integer. Sum completed pair products by ordinary bit scans, then apply the pinned dense assembly formula with both defect signs and shifts.

## Sequential tape cost

Per type pair, the low contraction costs O(S). At each of 3^h high addresses, start at the four stored high charts and apply at most h projections to each. This costs poly(h+1) on the short chart tapes. On the long tapes, copy, shift, add and rewind P at most four times, using O(S+h+1) moves. Signed addition and exact division use fixed-length sequential scans. Emit the block once to a forward output head and keep the carry on a separate short track. Each arena can be cleared in the same bound. There is no scan of earlier output blocks during an address. Since h ≤ k, poly(h+1) = O(S), and the cost per pair is O(3^h S) = O(N). There are at most four pairs. Summing their answers, signed dense assembly, and removing high zeroes cost O(N) on the pinned tape model. Live backing is O(N), including the raw input, chart catalogues and completed pair contributions.

The Python replay uses exact integers for individual signed shift sums and carries. The tape bound follows from the scans above and the pinned analysis of admission, low contraction and dense assembly. The replay exercises the arithmetic and caller behavior.

## Same-input separation

For k ≥ 3 and h ≥ 4, use the same two low tables on each side: 1 and q(x) = x₀ XOR x₁x₂. On the left choose the second table when f(c) = c₀ XOR c₁c₂, and on the right when f(c) = c₃ XOR c₀c₁. Each operand has full affine hull. Any high prefix selecting the constant table gives the full low cube, and every high prefix has some nonzero low entry. The combined Boolean indicator is 1 XOR f(c)(1 XOR q(x)), which has degree four. A single global affine-quadratic fit therefore fails.

For the pinned controller's growing h, these inputs go through its sector path. Each of the 4^h source pairs visits all S low leaves even on zero subbranches. The original sector path thus takes Θ(N(4/3)^h) on these inputs in its stated tape schedule. The grouped branch takes O(N). The restriction to two chart types and fittable high selectors is part of the result. Arbitrary independent sectors and the general multiplication bound keep their existing status.

## Reproduce

From the repository root with CPython 3.12 and the standard library:

~~~sh
python3.12 -I -W error -B research/grouped-clifford-sector-products/verify.py
python3.12 -I -O -W error -B research/grouped-clifford-sector-products/verify.py
python3.12 -B scripts/research_package.py --package research/grouped-clifford-sector-products
python3.12 -B scripts/check_research_commit.py --package research/grouped-clifford-sector-products --check-source-history
~~~

The replay covers 256 small products and two 6,561-bit fixtures. The larger fixtures pass through the pinned sector caller, exercise negative shifts and nonzero inter-block carries, and compare the exact output with ordinary integer multiplication. The dense fixture uses opposite defect signs. Rejection controls cover a third low chart type, a high selector of degree three with full affine hull, and an occupied ternary hole. The empty-input control requires zero low product calls. Local replay used CPython 3.12.15 on Darwin arm64.

## Open next questions

- Find a sequential schedule for arbitrary high assignments with two low chart types. First compute a literal count table on one rejected cubic selector and compare the cost of its signed shift decomposition to the repeated low contractions. A general count can require many shifts, and their full-width additions must be charged.
- If there are many low types, reuse low contractions only when their high selectors have enough repeated addresses to pay for the passes. Start with a three-type fit and compare the complete block movement against the source's pair-by-pair schedule.

## Credit

This work was produced by Nick Petalas. Ali Romman's #7851 supplies the exact Clifford contraction, low sector caller, dense assembly and open question. The seven predecessor files used here match #7851 at commit `878218b6efa7ed1373171c26c3a5a67dc012db48`. Their hashes and the canonical base are in [SOURCES.json](SOURCES.json). The predecessor contribution retains its [source and attribution](../clifford-ternary-product/CREDITS.md). New work is Apache-2.0.
