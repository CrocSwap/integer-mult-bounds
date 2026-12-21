# Optimal joint covers for four-bit letters

This package proves that the minimum number of binary linear tests for one, two and three positions is 4, 8 and 19 respectively. A test accepts a difference tuple when every coordinate has dot product one with its corresponding mask. Each eligible tuple belongs to its first successful test.

[Proof and witnesses](PROOF.md) | [Replay transcript](REPLAY.log)

For the construction in [Jacob Sussman's contribution](https://github.com/CrocSwap/integer-mult-bounds/pull/8141), at `t=4, L=4, q=16` the changes are as follows.

| Quantity | Previous | Exact cover |
| --- | ---: | ---: |
| Two-position tests | 10 | 8 |
| Three-position tests | 23 | 19 |
| Walsh incidences per label per side | 108 | 92 |
| Oriented triple groups | 184 | 152 |
| Total oriented free groups | 142,848 | 140,800 |

The three-position count falls by 17.39%. The optimality proof uses finite enumeration and a binary linear slice argument. The upper bound, ownership and Walsh identity have kernel proofs. The lower bound uses arithmetic lemmas and two independent exhaustive programs. The tape implementation and its recursive cost remain open.

## Reproduce

Use a Git checkout of the upstream repository containing commit `0b581c4f538423fbe2a9d59beb8d2a21f494905c`. If the commit is missing, obtain it with the following command from that checkout.

```sh
git fetch https://github.com/CrocSwap/integer-mult-bounds.git refs/pull/8141/head
```

With Python 3.10 or later, Bash, GNU coreutils and Lean 4.34.1 available, run from this package directory.

```sh
elan toolchain install leanprover/lean4:v4.34.1
bash replay.sh /path/to/integer-mult-bounds
sha256sum -c SHA256SUMS
```

The script also accepts the checkout through `IMB_REPO`. It checks the four pinned predecessor files, reproduces their results in three Python modes, regenerates the transition table in each mode and compares its hash.

The local checks cover all 256 pair differences, 4,096 triple differences, 65,536 Walsh difference classes and 13,824,000 oriented ordered pairs. The final checks compile both Lean files with warnings treated as errors.

`SHA256SUMS` covers every package file except the manifest itself. The optional `search.cpp` is the witness discovery program. Certification uses the explicit witness and does not require repeating the search.

## Open next questions

Can a mixed-address representation reduce the bulk transfer cost in the carried-label construction? Start with a two-gate factorisation and count all intermediate address contacts, basis changes and restoration. The blocker is an exact movement and rank budget for a representation that mixes labels across addresses. The finite cover result supplies a smaller local table for that experiment.

## Credit

The greedy covers, first-success rectangles and Walsh application originate in Jacob Sussman's submission. This extension was prepared with substantial AI assistance. New contributions are under Apache-2.0.
