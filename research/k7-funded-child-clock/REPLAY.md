# Scope of the finite replay

The live search examined 334 open PRs and 300 recent merges on 2026-12-14 UTC. The archived [#8101 head](https://github.com/CrocSwap/integer-mult-bounds/commit/ee4b27b01287119fc89582f1c36b7dcda678e140) was the strongest comparable installed conditional price found. The selected record remains #7000/#7001. The comparison excludes a different multitape result and uninstalled numerical targets.

## Selection and controls

The search was deterministic. All trials held the 31-bit maximum, installer width, word, Gaussian height, stage count and complete recurring cap fixed unless marked over cap. The optimistic ordering was a larger geometric sum, use of the terminal slack at 3007, then a one-tick improvement of the tail estimate. The source check located the two separate allowances in the entry and terminal inductions. No frame, paid event or retained observation was removed. The rank invoices are unchanged.

| Geometric sum | Change to H₅ | Debit ticks | Change in κ ticks | Change in log₂ C |
|---:|---:|---:|---:|---:|
| 2925 | 0 | 1411814 | 0 | 0 |
| 2925 | −1 | 1411814 | 0 | −320 |
| 2926 | 0 | 1411814 | 0 | 0 |
| 3007 | 0 | 1411800 | +6 | 0 |
| 2²⁴ | 0 | 1411297 | +229 | +78, over cap |
| 2²⁴ | −1 | 1411297 | +229 | −242 |
| 2³² | −1 | 1411297 | +229 | −194 |
| 2⁴⁰ | −1 | 1411297 | +229 | −146 |
| 2⁵² | −1 | 1411297 | +229 | −74 |

Here debit ticks have denominator `2^20` and rate ticks have denominator `10^15`. For the table, take the smallest integer exponents E and T with `(7S/10)² < 2^E` and `S < 376·2^T`, respectively. Use `M S/(S−1)` in the [directed calculation](PROOF.md). The 2926 and 3007 rows charge 23 entry bits. Even a hypothetical one-tick decrease in the old debit leaves the old rate tick unchanged. There is no claim that such a tail edit was built. The combined 2²⁴ row alone was installed. The earlier ceiling on the entry bits in #8101 excluded larger sums even where the maximum of the two full bills had room.

The cost-only edit without H₅ repair fails the signed budget. The height-only edit fails to increase the rate. Reusing the old debit at the new rate, lowering G, removing an outer guard, taking the next rate tick and reducing the new total by one all fail. The dispatch controls also reject a bad signed return and an incorrect quotient witness. At fixed `N≥16` mean even the unattainable limit `S→∞` leaves a strictly positive price gap at debit 1411296. [Directed gaps](INDEPENDENT.json) are outward rounded in units of `10^−18`. This is a bound for this price formula only.

## Independence

The separate arithmetic verifier began with raw inputs and [frozen parameters](CANDIDATE.json). It checks the two selector syntax trees, compares all other image files, reads the two archived caller layers as data, and reconstructs the exact 112-bit cell allocation. It does not import production arithmetic. For rational powers it reduces the logarithm to `y ∈ [1,2]` and sets `z = (y−1)/(y+1)`. The odd series through degree 111 for `log(y)` has positive remainder at most `2z^113/(113(1−z²))`. Reduce the exponential argument by powers of two to [0,1]. After degree 32 the remainder is at most the first omitted term divided by `1−x/34`. Square back with outward rounding on a 160-bit grid. The checker recomputes all six guarded stages, the entry tier, outer margins, activation, premium, geometry bounds and setup accounting. The Gaussian debit itself is inherited and checked by the installed price implementations.

The local frozen replay passed under CPython 3.12.16. The initial independent parser stopped on ADD and SWAP, which are local caller operations outside the paid histogram. Its completed version admits these two operation names explicitly and rejects unknown event tags. An early proposed negative control at `7/3` was false and is reported as a positive limiting case. Both signed gaps are now tested. The packaged checker replaces local paths with package-relative reads, pins the frozen data and compares its entire output with the independent receipt.

## Other repository checks

On unchanged main `80ed882d2a2352529f5be06672459cedf856c1eb`, `scripts/research_selected_baseline.py`, `scripts/verify_frontier7000.py --check-only` and `tests/test_research_current_status.py -v` passed. The historical `make verify` exited 2 at `copied-fixed-reversed-check`. Its manifest expects `81e9af92cdf38243a540cdcff2062778e449467848d444da37a9553c12ca4c34` for `scripts/partial_swap/shared.py`, whose SHA-256 on main is `5a0646a50b9f3e8ea55168620a78e8853b0ab810517cefc8cfb8696aedee278a`. Both files remain untouched. The [CI guide](../../docs/ci-verification.md) exempts routine research packages from the selected-family cold replay. No fresh execution of that separate theorem chain is claimed.
