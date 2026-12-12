# Exact shared and private ranks for the ordered sign Gram

At 18 full sites of width one, the caller of
[PR #6833](https://github.com/CrocSwap/integer-mult-bounds/pull/6833)
uses 17 shared coordinates. **No realization of its ordered Gram can use
fewer shared coordinates if at most 19 coordinates are active.**
The result concerns coordinate support. It gives no new multiplication
exponent or tape cost.

[Proof](PROOF.md) · [Construction](completion.py) · [Exhaustive check](enumerate_ternary.py) · [Source pins](SOURCES.json)

## Result

For even $m=2r\ge4$ and any width $k\ge1$, take the block matrix with
blocks $\operatorname{sign}(i-j)I_k$ over any field of characteristic
other than two. A shared coordinate supplies one unrestricted outer
product. A private coordinate supplies one outer product confined to one
diagonal block. To keep shared rank at most $mk-d$, the least total
private rank is exactly

$$
\max\left\{d+\left\lceil\frac d{m-1}\right\rceil,
 2\left(y+\left\lceil\frac y{r-1}\right\rceil\right)\right\},
\qquad y=\max(0,d-k).
$$

The feasible drops are all integers from 0 through $rk$. The construction
works at the requested width. No tensor scaling is necessary. An equivalent
communication problem asks how many linear measurements of their own blocks
receivers need when they share a fixed linear broadcast and each wants
the sum of earlier blocks minus the sum of later blocks.

| Four sites, width two | Shared budget | Least private rank |
| --- | ---: | ---: |
| Full rank | 8 | 0 |
| Drop one | 7 | 2 |
| Drop two | 6 | 3 |
| Drop three | 5 | 4 |
| Drop four | 4 | 8 |

A fifth shared coordinate can save four private ones in this model.
A nine-coordinate factorization does not establish a nine-field recursive
caller. Prefix commutation, the stage masks and delivery costs can rule
out a factorization.

## The 18-site application

Use the [source formulas](../p104-chain-nested-root/PROOF.md) and the
[actual caller](../p104-chain-nested-root/CALLER.json). For the nine left
and nine right full sites, the ordered cross products are the sign matrix.
The common coordinate A occurs at all sites. Each left coordinate occurs
on a suffix of the left group. Each right coordinate occurs on a prefix
of the right group. Thus only the last left and first right coordinates
are private. The last field E is inactive on the full sites. This gives
17 shared, two private and one inactive.

At width one the theorem reduces to $P_{\min}(d)=2d$ for positive
feasible drops. A realization using $s\le18$ shared coordinates therefore
needs at least $s+2(18-s)=36-s$ active coordinates. For an active union
of at most 19, this forces $s\ge17$. With 17 shared coordinates it
forces at least two private ones. The source attains both limits.
The same argument applies to two nonempty nested chains with an even
total of at least four sites and the displayed sign Gram.

This test counts distinct coordinates in the full-site supports only.
It does not minimize the sum of stage ranks, count work on thin sites
or prove that the 20th field can be removed.

## Reproduce

Run from the repository root with Python 3.12 and the standard library.

~~~sh
python3.12 -B scripts/research_package.py --package research/sign-block-private-rank
~~~

Expect `PASS_SIGN_BLOCK_PRIVATE_RANK` and `PASS_REGISTERED_RESEARCH_PACKAGE`.
[verify.py](verify.py) reconstructs the 18 full sites and checks 324 Gram
entries and the 20 caller masks. It tests 1,350 constructed cases over
the prime fields of orders 3, 5 and 101. It also checks all 7,371 scalar
assignments over the field of order three for 4, 6 and 8 sites.

The separate four-site enumeration covers all $81^4=43,046,721$
assignments of two-by-two diagonal blocks over that field. It solves
the even block rows for the odd variables. For each choice of even
blocks, it represents the surviving nonzero lines of the two even
variables by a 40-bit mask per odd equation. A pair of masks with
intersection size $c$ gives $1+2c$ kernel vectors. This count uses
neither the rank routine nor the construction. It recovers the table
above. Controls include damaged signs, invalid parameters, a rounding
gap and a characteristic-two counterexample. The general result rests
on the written proof. No Lean replay, independent human review or
complete multiplier replay is claimed.

## Related work and credit

Ali Romman with substantial OpenAI Codex assistance. Apache-2.0.
An earlier local four-site Schur complement proof by Ali Romman with
Codex established involutions at minimum shared rank. The present proof
gives both cost bounds and constructions at each integer width.

* The [mixed root](https://github.com/CrocSwap/integer-mult-bounds/pull/6398)
  is Ali Romman's earlier application. The coupled normal form and
  compatible-stage work include Cinna Davis, thu-nmrc, ToikY and Jerry Chen.
  [PR #6717](https://github.com/CrocSwap/integer-mult-bounds/pull/6717),
  [PR #6773](https://github.com/CrocSwap/integer-mult-bounds/pull/6773)
  and [PR #7173](https://github.com/CrocSwap/integer-mult-bounds/pull/7173)
  bound aggregate stage ranks with additional compatibility conditions.
  Jerry Chen's [PR #6774](https://github.com/CrocSwap/integer-mult-bounds/pull/6774)
  excludes a direct four-site invoice. Those restrictions still apply.
* DreamingOfClouds with Claude supplied the chain root of PR #6833.
  Its [notice](../p104-chain-nested-root/NOTICE) credits the native and
  idle-fusion predecessors. Only the caller data is a live input.
* Grossmann and Woerdeman's [Fractional Minimal Rank](https://arxiv.org/abs/1710.07343)
  studies identity-block extensions of partial matrices and normalized
  completion rank. Here the cost of the missing diagonal blocks is a
  second objective at fixed width. In [coded side information](https://arxiv.org/abs/1501.00077),
  Lee, Dimakis and Heath give a related broadcast model with given
  receiver information. Here we choose and charge the private maps.
* The [coordination thread](https://github.com/CrocSwap/integer-mult-bounds/discussions/8130)
  records the scope. The search covered open PRs, Discussions, selected
  earlier PRs and related literature. It included the terms "sign Gram",
  "diagonal completion", "private rank" and "fractional minimal rank".
  The sparse checkout limits local search coverage. No identical formula
  was found. Literature priority remains open.

## Open next questions

Which optimal decompositions extend to simultaneous commuting prefix
projectors? Start with the 48 optimal ternary completions at drop three.
Check the prefix equations before pricing a caller. A completion alone
does not specify a common basis for all stages.
