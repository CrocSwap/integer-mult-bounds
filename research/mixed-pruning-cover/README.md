# Direct replacement cannot pay for mixed pruning on the PR6453 word

A previous integer search at κ=0.0034 stopped at its time limit. An
[exact cover](cover.tsv) now rules out positive savings for every subset
of the 770 inputs and every κ in [0.003,0.004]. Forward-zero and
backward-dead tests can be chosen independently at each of 3,458 MOVEs.
The two inputs of a main pair can be replaced separately. Keeping all
labels gives zero gain, so the optimum is exactly zero.

[Policy and proof](PROOF.md) · [Verifier](verify.py) · [Pins](SOURCES.json)
· [Coordination](https://github.com/CrocSwap/integer-mult-bounds/discussions/5600#discussioncomment-20350417)

The policy uses original scalar supports, a public owner requirement and
fixed direct replacement prices. It does not cover new cancellations
after editing the word, cheaper joint replacements, a new basis, or the
removal of a MOVE on a retained public owner. No κ change.

## Verification

Use Python 3.12 and its standard library from the repository root.

```sh
python3.12 -B scripts/research_package.py --package research/mixed-pruning-cover
python3.12 -O -IB research/mixed-pruning-cover/verify.py
```

Expect PASS_MIXED_PRUNING_COVER. The verifier rebuilds all supports over
the rationals, checks 5,925 units of MOVE rank, checks the 41 single
ties, and verifies both 3,230-row covers. It rejects a missing class
and an excessive input charge. Minimum spare capacity at the two
endpoints is 29 and 30 millionths.

To find such a table, use one nonnegative variable per class and
input in the union of its requirements. Impose the two coverage
constraints from the proof with a small surplus and impose the input
capacities with a small reserve. We used a floating linear program
during discovery, then rounded and checked the resulting integers.
No solver or private search log is needed to replay the result.

## Open next questions

Can a changed chronological order create a new zero outside both
original supports? First exhibit one new zero and check all later
scalar outputs. The proof cannot charge such a deletion until its new
eligibility condition is known.

## Credit

New cover, proof and replay by Ali Romman with substantial OpenAI Codex
assistance. Apache-2.0. Erwan L. and the disclosed Claude work supplied
the PR6453 source. The [source notice](../p104-monotone-frame-ceiling/input/NOTICE-6453)
retains the credit for Rohan Arun's merge and composition, the shared
carrier work and the earlier native and caller results. PR6541 supplies
the frozen input and interval arithmetic. Its frame optimization keeps
the scalar events. This result changes the deletion policy and fixes
the frames. No independent human review is claimed.
