# An explicit upper bound for fixed-tape integer multiplication

Max Petersen (@mvp593)

[Lean source and build instructions](https://github.com/mvp593/math/tree/ba93d4e9ebc62a9984986140d0398499a8b3f44d/intmult)

For some absolute constant $C>0$, a single deterministic finite-alphabet multitape machine multiplies two $n$-bit integers in worst-case time

$$
O\!\left(n\sqrt{\log n}\,\exp\!\left(C(\log\log n)^{5/6}(\log\log\log n)^{1/3}\right)\right)
$$

and visits $O(n)$ tape cells. At every positive input width it returns exactly $2n$ bits. The theorem bounds the maximum over actual halting traces.

## Relation to prior work

The proof builds on [OpenAI's November 24 development](https://github.com/openai/math/tree/92b516ef8e2abf66c3db7aa31438d3010bc7956f/lean/OAI/Computability/NearSquareRoot). It gives an explicit rate for the vanishing excess in the uniform $n(1+\log n)^{1/2+o(1)}$ guarantee.

Put $x=\log(1+\log n)$. Dividing the logarithm of the extra factor by $x$ gives $C(\log x)^{1/3}/x^{1/6}$, which tends to zero. In particular, for every fixed $\varepsilon>0$ the ratio to $n(1+\log n)^{1/2+\varepsilon}$ tends to zero. This compares upper bounds only. The result leaves the exact square-root endpoint open.

[PR #8102](https://github.com/CrocSwap/integer-mult-bounds/pull/8102) applies the fixed-exponent guarantee. [CubeJerry's PR #8103](https://github.com/CrocSwap/integer-mult-bounds/pull/8103) gives a stronger written estimate with logarithmic overhead $O(x^{2/3}(\log x)^{1/3})$. Its author describes the full multiplier argument as a written proof. The contribution here is an end-to-end Lean theorem at the weaker $5/6$ rate.

The formalization constructs tape procedures for address interchange and Walsh transforms and accounts for the costs of the recursive calls, rounding and storage. It derives the uniform comparator statement from the explicit theorem. The proof is independent of the selected fixed-$\kappa$ certificate in this repository.

## Reproduction

```sh
git clone --single-branch --branch intmult https://github.com/mvp593/math.git intmult-proof
cd intmult-proof
git checkout --detach 4a5b4b04d91f430e5d9ba3b0be9134bdf5794a5f
lake exe cache get
lake build
lake env lean Submission.lean
```

The package pins Lean 4.34.1. Inspect `intmult/SharpSpec.lean` for the quantifiers and `intmult/SharpRate.lean` for the time envelope. In `Submission.lean`, `Race.bound` and `sharp_bound` state the explicit result, and `uniform_bound` states the comparison theorem. The local axiom reports for all three list only `propext`, `Classical.choice` and `Quot.sound`.

## Open questions

Independent review of the statement and reproduction on the pinned source are welcome. A next mathematical question is whether the overhead can be reduced further. One place to start is the width-dependent cost estimate in `SharpRate.lean` and the bounds on the recursive work that it must absorb.

The research and Lean formalization used substantial AI assistance.
