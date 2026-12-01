# Guarded rotations for permutations of whole address digits

A fixed-tape construction permutes $N$ consecutive $K$-bit fields in a full $A$-bit address. With $V$ payload bits and records of width $\Theta(A)$, the time is

$$
O_\rho\left(V(NK)^\rho\left(1+\frac{\log_2(A+2)}K\right)\right)
\qquad \text{for every fixed }\rho>1/2.
$$

The space bound is $O_\rho(V)$ distinct visited cells. Every spectator and every borrowed address value returns to its original slot. For $K=\Omega(\log A)$ the generic bit-position schedule's logarithmic number of guarded passes drops to a constant. [Proof and tape bill](PROOF.md)

Five ordered modular rotations add many entire digits in parallel. The first rotation can carry one into a guard. The next four transfer that carry through an occupied auxiliary bank, restore the auxiliary value and cancel the carry. A sparse tagged sort repairs the exact addresses where a guard is too close to its boundary. Signed exchanges and paired sign corrections then give any field permutation.

For the inflated address transpose in Discussion #2009, the September width-$u$ swap can be used in place of the November interchanger. With that swap's exponent $\tau$ and $K=\Omega(\log A)$, the new upper bound is $O(V(NK)^\tau)$, compared with $O(VNK^\tau)$ for the separate-exchange schedule. The construction uses sparse record repair in addition to word rotations. The charge bound for #2009's original alphabet remains applicable there. [McGluut's obstruction](https://github.com/CrocSwap/integer-mult-bounds/discussions/2009) · [September layout](https://github.com/openai/math/blob/1581d4cbdd69a0faf34b2089614fe2a814316a6a/preprints/Integer-multiplication-below-n-log-n-September-23-2026/build/sections/06-transforms.tex)

## Reproduce

Run from the repository root with Python 3.12 and the standard library.

    python3.12 -B scripts/research_package.py --package research/guarded-address-digit-permutations
    python3.12 -B scripts/check_research_commit.py --package research/guarded-address-digit-permutations --check-source-history
    python3.12 -I -B research/guarded-address-digit-permutations/verify.py
    python3.12 -I -O -B research/guarded-address-digit-permutations/verify.py

The replay exhausts 1,327,104 pairs of target and helper word values across its finite offset fixtures. It checks the raw rotations, invariant exceptional set, inverse ranks, radix sort and exact repaired records. The raw rotations disagree with the intended map in 422,400 cases, all within the repair set. It also checks 3,456 lane partitions and 6,033 field permutations, including every permutation of two through seven fields and all transposes with two through twelve rows and columns. The largest replay bank is eight bits. The written proof supplies the asymptotic tape bill. The replay checks finite address maps and the record repair, while a literal multitape controller remains open.

## Open next questions

- Can the five-rotation update be exact without tagged repair? Test a two-lane layout where a helper word wraps. Any replacement must restore its full value and cancel carries into the next lane for every address.
- Can thin fields use fewer guard classes? A first test is to price a batched repair of individual lane overflows when their union covers a large fraction of the stream. The current single sparse-sort argument needs the union to be small.

Produced by Nick Petalas. McGluut posed the word-addition question in Discussion #2009. The November 24 tape paper supplies the interchanger, guarded bit passes and exceptional-record repair. Its bit-position permutation construction also supplies the two-involution layout. [November permutation source](https://github.com/openai/math/blob/92b516ef8e2abf66c3db7aa31438d3010bc7956f/preprints/The-logarithmic-exponent-of-integer-multiplication-on-tapes-November-24-2026/build/permutations.tex)
