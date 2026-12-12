# A price test for assisted P104 roots

**The two favorable field counts cannot occur.** An assisted call uses
a shear and one returned Gaussian. With exactly three stage coordinates
per call, eight calls can return at most 13 fields and fifteen can return
at most 25. The proposed counts were 14 and 27. The support argument
permits arbitrary complex bases. It needs no reduction modulo two.

[Proof](PROOF.md) · [Verifier](verify.py) · [Rational words](words.json)
· [Source pins](SOURCES.json) · [Scope](https://github.com/CrocSwap/integer-mult-bounds/discussions/5600#discussioncomment-20350192)

The raw price is negative even with free ordinary work. The following
checks use each of the exact decimal values 0.00331971749, 0.00331988414,
0.00332118199, 0.0033268794 and 0.00363005817 for κ. The last value
comes from the selected record on the pinned base. All margins are
per port. The proof uses 104 ports.

| Scope | Result |
| --- | --- |
| Three stage coordinates per site, arbitrary arity m, any binary children of at least two leaves | Margin at most −m/375. No mask or equal-size restriction. |
| One native leaf per site, 2m−1 fields, arbitrary whole idles | Negative for all arities. This includes the nine- and eleven-site helper tests. |
| Four returned children, six fields, arbitrary whole idles | Below −0.5. Also checked at 0.003287014. |
| Two fixed overwrite words and one split word | Negative for every choice of positive child sizes and every binary tree on each child. |

The tests use the same three historical native profiles. They charge
each consumed helper or returned Gaussian once. The bound does not cover
fragmented idles, arbitrary native revisions, an unrestricted mixture of
one-leaf and larger assisted sites, or general longer query words. No
complete multiplication bound changes. No implementation or scientific
acceptance of the archived profiles is assumed.

## Replay

Use Python 3.12 and its standard library at the repository root.

```sh
python3.12 -B scripts/research_package.py --package research/assisted-root-price
python3.12 -O -IB research/assisted-root-price/verify.py
```

Expect PASS_ASSISTED_ROOT_PRICE. All printed costs and margins are
integer billionths of raw moment per port. Each one-leaf pair reports
the largest finite upper bound and its arity. Each fixed-word pair gives
the largest box bound and the number of boxes. The two analytic tails
are in Sections 3 and 5. Direct finite field checks of the residue classes
through 39 sites support the written proof. The exact inequalities use
integer enclosures, without a floating solver.

## Open next questions

A larger-defect word with paid additional coordinates can evade the
three-coordinate argument. Before searching for a complete word,
test whether the support unions and the cost of every added coordinate
still leave a positive margin. The current exact Gram reduction requires
defect one. A different word must justify its own Gram and prefix cuts.

## Credit

Ali Romman with substantial OpenAI Codex assistance, Apache-2.0.
The [shortest query argument](../five-call-projector-rigidity/PROOF.md)
is from PR6168. The [binary node and stages](../p104-monotone-frame-ceiling/input/ROOT-PROOF.md)
are from PR6398. The [integer engine](../p104-monotone-frame-ceiling/exact.py)
and [pruning method](../p104-monotone-frame-ceiling/PROOF.md) are from
PR6541. Erwan L. and the disclosed Claude work supplied PR6453.
Rohan Arun supplied PR6399 and PR6417. DreamingOfClouds supplied the
shared-carrier lifts. The input notices for
[PR6398](../p104-monotone-frame-ceiling/input/NOTICE-6398),
[PR6453](../p104-monotone-frame-ceiling/input/NOTICE-6453)
and [PR6529](../p104-monotone-frame-ceiling/input/NOTICE-6529)
retain the native, query, helper, compiler and outer credits.
The three words come from our earlier unpublished split and overwrite
searches. The support arguments and all-size tests here are new to that
work. There has been no independent human review.
