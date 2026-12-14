# Paying for the child sum with one height unit

The comparison is with Clear1nsight's [31-bit K7 construction](https://github.com/CrocSwap/integer-mult-bounds/commit/ee4b27b01287119fc89582f1c36b7dcda678e140) in the same signed, fixed-tape model. The program uses the same two tiers, word, receiver, setup width, reserve and outer admission conditions. The new selector has `H₅ = 2079574938` and `κ = 975216685219/250000000000000`. Only the terminal profile in `installations.py` changes among the 107 installed files. [The inventory](ASSEMBLY.json) records the resulting hashes, including both selector images.

## 1. A change in the inductive constants

At an ordinary stage write `N = 2^H`, `B = N^92` and `F(N) = P(N)/B` for the charged number of elementary calls per productive width. The paid list includes incomplete temporal copies, zeroes, unmatched axes and covers. The K7 word has 18,906 productive and 104,652 paid ports. Both tiers retain the same 24 transport cells at `c_B = 4391986206293/2^50`, ambient 134 and floor 1156. Each nonzero cell has `5r ≤ 4k`. The two complete moment histograms, including the productive credits, are identical across this change. There is no saving at the raw rank level.

Use the [quotient receiver](../retimed-native-multiplier/RECEIVER.md) and its [two-moment proof](../retimed-native-multiplier/ORDINARY-CLOCK.md). For a parent of width `c`, each recursive width is `floor(c/N)`. The direct receiver calls one child. In a quotient receiver each canonical low packet carries the same volume, including the full high coordinates, gap and older data, with padding stripped before the child call. For `x = 3^(N−2)` the one-exchange fraction is at least `4x/(9x−1)` and the five-exchange fraction is at most `(x+3)/(9x−1)`. Thus the volume-weighted mean is at most

`3 − 2·4x/(9x−1) + 2(x+3)/(9x−1) = (21x+3)/(9x−1).`

Its derivative is `−48/(9x−1)²`. At all eight installed heights `H ≥ 3000`, so the [#8098 bound](../p104-10shortcut-child-tariff/PROOF.md) at `N = 16` is valid. Denote it by `M = 6277647/2690420`. It also covers the direct case.

Set `S = 2^24`, `ρ = (S−1)/S` and `τ = M/ρ = 8776786640896/3761479565025`. The full periodic price below yields `τ F(N) < N^t` for `t = 1 − (c_B − d/H)`, `d = 1411297/2^20`. At both exponents `s = t, 1`, the normalized child factor is bounded by

`M F(N) N^(−s) < ρ N^(t−s) ≤ ρ`.

The geometric series bounds each finite same-stage tree by `S`. This multiplies the nonchild work, including earlier exchanges, routing, restoration and stopped residuals. The tariff and its proof constants add no runtime fields or new transitions. The saved parent banks remain parked through each child invocation.

## 2. Where the larger sum is paid

The [entry induction](../retimed-native-multiplier/ORDINARY-CLOCK.md) uses `7S/10` once at each of its two stages. The [terminal induction](../tiered-native-multiplier/CLOCK.md) already pays for a sum of 376 per stage in its `N^320 (1+B_prev)` bound. Replacing 376 by S costs at most a multiplier `S/376` at that stage. In detail, if earlier costs grew by at most a factor `q ≥ 1` then `1+qB_prev ≤ q(1+B_prev)`. Nonrecursive terms and the cold base also fit this bound. Induction therefore allows the product of the relative factors, even when every stage uses its full allowance. This pays for both moments with their common contraction. It does not alter the serial sweep or digit bounds.

| Charge | Exact check | Complete log₂ bound |
|---|---|---:|
| Entry | `2^46 ≤ (7S/10)² < 2^47` | `40 + 47 + 16384(3000+3080) + 25818582 = 125433389` |
| Terminal | `376·2^15 ≤ S < 376·2^16` | `128 + 6·16 + 320ΣH = 1374389409824` |

The predecessor had 22 bits at entry and 3 per terminal stage. The 25 extra entry bits are charged even though entry does not bind. At terminal the surcharge is `6(16−3) = 78` bits. Decreasing H₅ by one recovers 320 bits. This changes a bound on the recurring coefficient, with no claim about measured wall time.

## 3. Directed price and guarded crossing

Apply the unchanged [periodic-integral ordinary argument](../p104-10shortcut-3type-28bit-6stage/PROOF.md) and [the full 31-bit price](../p104-k7-31bit-wide-datum/PROOF.md). To specify the exact numerical test, write `c = c_B`, `u = 1−c`, `L = 1156`, `δ = 2^−128`, and `a(r,k)` for the paid multiplicity at r times the literal cell share.

```text
ψ = Σ a(r,k) r ((k/r)^c − 1)/c
D = Σ a(r,k) ((9k−8r)(r/k)^u − r(Lr/(Lk+4r))^u + rδ)
f = (256/255)(4097/4096)(1028/1024)(1024·134·L)^c
    · (1 + D/(uψL) + δ)/(1−δ)^4
```

The 112-bit calculation encloses individual powers before division. The 192-bit calculation encloses ratio powers. Each checks the strict inequalities `2^(1411296/2^20) < τ f < 2^(1411297/2^20)` by comparing opposite endpoints. Both recheck the older tariffs, in particular the minimum debit `1411814/2^20` for #8101. The independent verifier reconstructs the graph and caller from the bound inputs and evaluates the price using log and exponential series. The [receipt](RESULT.json) also includes the retained Gaussian transport at `c_G = 17166573920/2^42`, its 71 grade cells, 125 typed cells, scales 1, 2, 3, weights 1, 45, 2025 and debit `32401/262144`.

With `b₀ = 0` form `Uᵢ = min(η, (249(c_B−d/Hᵢ)+bᵢ₋₁)/250)`. At every intermediate stage book `bᵢ = (floor(10^21 Uᵢ)−1)/10^21`. At the last stage require the chosen ordinary rate `κ + 5·10^−18` strictly below both `U_last` and `c_G−(32401/262144)/G`. Entry uses `κ = .00345`, `η = .0039` and `G = 1024`. Terminal uses `η = 1/256` and `G = 52367`.

| Profile | Guarded ordinary ceiling, rounded for display | Booked κ | Complete log₂ C |
|---|---:|---:|---:|
| Predecessor | 0.003900866740647089167338 | 0.003900866740647 | 1374400932409 |
| Height only | 0.003900866740647089166098 | 0.003900866740647 | 1374400932089 |
| Tariff only | 0.003900866740876841335567 | 0.003900866740876 | 1374400932487 |
| Both | 0.003900866740876841334327 | 0.003900866740876 | 1374400932167 |

The new point beats the predecessor's **guarded upper endpoint**. The next `10^−15` rate tick fails. An extra debit tick still funds this point, the second extra tick fails. The debit immediately below the chosen one fails the price inequality. These are different controls.

## 4. Signed composition, storage and setup

The heights are `(16096,254464,4023296,63614464,2079574938,2147483647)`. The installed cuts are `(16225,270753,4294113,67908641,2147483643,4294967354)`. Each preceding cut plus two is strictly smaller than the next height. Restoring H₅ alone would violate the old total cost cap. Increasing H₅ by two also fails the prefix rule. The neighbor check optimizes H₅ against both constraints after each single ±16 prefix perturbation. It makes no global optimality claim. The [dispatch proof](SEAM.md) covers all ten selected widths. The literal signed tape controls cover both nontrivial bank fixtures with a deliberately wrong signed return rejected in each.

The new activation is `A = 4295020053`. The controller compares the public width at `2^A+4` and the preceding multiple of six. Only one bank runs. The entry surcharge is `ceil((κ−.00345)A) = 1936482`. Each tier pays `max(84500001,1602 + 220G + log₂ B)`, hence the total is `1 + max(125660271 + 1936482,1374400932166) = 1374400932167`. Both tiers meet the 54 strict and four functional outer inequalities. The conversion guard, precision services and signed positive stop are unchanged.

The working storage bound `6.2pT < 297.6n` and retained stripe argument apply with terminal margins 2147507913 and 2080398355. Private control exponent `1024·H₆ + 3 = 2199023254531` fits `2^41`. Under the [same fixed setup hypothesis](../p104-k7-31bit-wide-datum/WIDE-SETUP.md), all ten lazy recipes fit, with `137606729728 < 2^40` added structural actions. The expanded serial formula uses `2^68 + 2^40` actions and stays below `2^231`. The indexed-action census is inherited. This does not certify a portable WASI fuel trace.

The ordinary and Gaussian words, frames, receivers, loan order, adjoints, return phases and signed outer caller are retained by byte equality. The finite signed tests cover the registered instances. The conclusion for all sizes still assumes native action and phases at all positive multiplicities, owned erasure, uniform chronological compiler closure, fixed-tape movement and precision, and the analytic decomposition, avoidance and exact recovery steps. There is no new all-column proof or formal proof of the multiplication theorem here.
