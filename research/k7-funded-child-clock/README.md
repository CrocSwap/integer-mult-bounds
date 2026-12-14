# K7 at the 31-bit cap with a larger paid child sum

**Conditional integer-multiplication κ = 975216685219/250000000000000 = 0.003900866740876.** Reducing the fifth ordinary height by one pays for a larger recursive allowance at every stage. The installed K7 word, signed caller, Gaussian producer and `2^41` fixed-installer datum width stay the same.

| Quantity | [#8101](https://github.com/CrocSwap/integer-mult-bounds/pull/8101) | Here |
|---|---:|---:|
| Terminal H₅ | 2079574939 | 2079574938 |
| Geometric child sum | 2925 | 16777216 |
| Ordinary debit in units of `2^−20` | 1411814 | 1411297 |
| κ | 0.003900866740647 | 0.003900866740876 |
| Complete recurring log₂ C | 1374400932409 | 1374400932167 |

The gain is `229/10^15`, or `100·229/3900866740647 ≈ 0.000000005870490207%`. The new point exceeds even the predecessor's guarded ordinary ceiling. [Proof and single-edit controls](PROOF.md) · [Exact dispatch arithmetic](SEAM.md) · [Search and replay scope](REPLAY.md) · [Installed receipt](RESULT.json) · [Independent reconstruction](INDEPENDENT.json)

## Scope and evidence

This is a candidate for the conditional signed fixed-tape construction under the existing five assumptions. They cover all-column native action and phase, ownership and erasure, uniform compiler closure, fixed-tape movement and precision, and analytic recovery. The fixed setup is below `2^231` under the same expanded action and width bounds. The finite evidence does not prove the full asymptotic theorem, measure a speedup or update the [maintainer-selected result](../../certificates/selected-result.json). Separate multitape and Fourier claims are outside this comparison.

The base is [80ed882d](https://github.com/CrocSwap/integer-mult-bounds/commit/80ed882d2a2352529f5be06672459cedf856c1eb). All 42 predecessor files there matched [ee4b27b0](https://github.com/CrocSwap/integer-mult-bounds/commit/ee4b27b01287119fc89582f1c36b7dcda678e140). [Git and SHA-256 pins](SOURCES.json) · [Frozen parameters](CANDIDATE.json) · [Exact overlay inventory](ASSEMBLY.json)

The predecessor's [registered run](https://github.com/CrocSwap/integer-mult-bounds/actions/runs/45596596469/job/139146638444) failed at manifest validation. Its calendar requested 700 seconds against a 600-second limit. Local reproduction ran the other eight modes directly and all five calendar components, substituting exact sparse integers for the large dispatch fixtures. The ten dispatch cases include three literal overlaps. See [SEAM.md](SEAM.md) for the arithmetic and test-double boundary. The reference command below repeats the original price and dispatch checks. The other seven commands check the changed installation.

## Reproduce

From the repository root, use Git, CPython 3.12 with assertions enabled and at least 8 GiB free disk on the checkout and scratch volumes. Only the standard library is required.

```sh
python3.12 -IB scripts/research_package.py --package research/k7-funded-child-clock
```

[VERIFY.json](VERIFY.json) lists the eight bounded commands. For a deterministic regeneration check in an isolated checkout, run

```sh
p=research/k7-funded-child-clock
python3.12 -IB "$p/verify.py" generate
git diff --exit-code -- "$p/ASSEMBLY.json" "$p/RESULT.json"
python3.12 -IB "$p/verify.py" price
```

The generator starts from the authenticated archived chain on each invocation. Only disposable copies receive the [profile edits](profile.py) and [price edits](price_edits.py). The two directed prices enclose the ratio with 112-bit and 192-bit arithmetic. [independent.py](independent.py) reads the frozen selector and raw graph, reconstructs the ordered caller from its two nested archives and uses a separate log/exp enclosure for the price. It compares both invoices and the recorded [independent receipt](INDEPENDENT.json). The physical checks exercise nonzero signed scales, exterior births, nested returns, product coefficients and the ten-recipe setup census.

## Open next questions

- **Can a tighter installed domain fund debit 1411296?** At the current `N≥16` mean even an infinite geometric allowance misses that tick. At the formal limiting tariff `7/3` it passes. The limiting tariff is inadmissible. Try the finite `N≥20` bound and `S=2^29`, reprice both clock terms and verify a new signed selector before claiming a gain.
- **Can the matched tail improve the fixed factor?** Reconstruct the joint residue correction on the 24 cells at floor 1156 and test the guarded rate before rebuilding the caller.

## Credit and license

Clear1nsight supplied [#8101](https://github.com/CrocSwap/integer-mult-bounds/pull/8101) and the earlier setup expansion. The profile builds on josephbebel's [#8099](https://github.com/CrocSwap/integer-mult-bounds/commit/dc475d6a16e6d0d2f863a562725843c95fb14c5c), ToikY's [#8098](https://github.com/CrocSwap/integer-mult-bounds/commit/fae237c8aee774bb2256d4e394fed9f3934147c2) and [#8076](https://github.com/CrocSwap/integer-mult-bounds/commit/d502eb21637717fe22fc16d4c4e3ede6ec59a106), SYLforge's [#8097](https://github.com/CrocSwap/integer-mult-bounds/commit/e1c251401fe254909ac7e7bf2c773b921a1b6b57) and #8052, Ali Romman's #8042/#8055/#8057 receiver, setup and signed machinery, and floration's #8088/#8090/#8094 words and profiles. The [full inherited notices and credits](../p104-k7-31bit-wide-datum/NOTICE.md) and all embedded source licenses remain in place.

New work by ToikY under [Apache-2.0](LICENSE). OpenAI Codex materially assisted the research, software, mathematics and presentation. A fresh GPT-6.2 Sol context developed the independent verifier from original inputs and frozen parameters before seeing builder reasoning. This is machine-assisted evidence awaiting review.
