# Near-square-root logarithmic coding gaps from tape transposition

For every fixed $0<\varepsilon<1/2$ and $0\le\beta<1$, there is a connected simple bipartite graph at every sufficiently large order $M$ with maximum degree three, unit edge capacities, distinct unicast leaf terminals and girth at least $M^\beta$. Its linear code has common rate one, and its common fractional-routing rate is $O_{\varepsilon,\beta}((\log M)^{-1/2+\varepsilon})$. Thus an all-size family achieves a coding gap of $\Omega((\log M)^{1/2-o(1)})$. A fixed $\varepsilon$ uses one finite field. In the vanishing-loss family the field can change with size.

The proof extracts scalar wires from the November 24 coordinate-interchange trace. Every wire projects to one edge or one vertex in the graph of tape epochs. Input rows and output columns give all pairs of coarse terminals, so their distances bound the cost of fractional routing after every session has its own leaf. Subdivision supplies the girth guarantee. This is a written construction and routing bound. It uses no Weak ETH assumption and establishes no new multiplication exponent. [Proof](PROOF.md)

## Reproduction

Run from the repository root with CPython 3.12 and no third-party dependencies.

```sh
python3.12 -B scripts/research_package.py --package research/near-square-root-coding-gap
python3.12 -B scripts/check_research_commit.py --package research/near-square-root-coding-gap --check-source-history
```

The finite replay extracts unit-capacity directed circuits from explicit two-tape traces at sides 2, 4, 8 and 16. It checks every input basis vector over $\mathbb F_3$, distinct leaves, degree three, the coarse projection, and the coarse distance price. It rejects a nonlocal head move and an invalid projection created by skipping a forwarding lane. The replay uses small direct transpose traces. The all-size result uses the written linear-trace argument for the cited interchanger. The large interchange templates and a proof-kernel build were outside this replay.

## Open next questions

- Can the same fixed field give a vanishing-loss exponent? Start by tracing which uses of the odd characteristic in the label construction require increasing the prime as $\alpha$ tends to $1/2$. The present deduction chooses the field after fixing $\alpha$.
- Can the lower bound on the gap be tightened to $\Omega(\sqrt{\log M})$? One sufficient tape improvement is an oblivious linear interchanger using $O(N^2\sqrt{\log N})$ steps. The current time bound pays a fixed positive excess exponent. A direct graph construction could also avoid that tape obligation.

This package was produced by Nick Petalas. Discussion #2838 posed the coding-gap comparison, and #8102 supplied the current tape-frontier context. Adler, Harvey, Jain, Kleinberg and Lehman supplied the transposition-to-coding connection. The November 24 tape and finite Fourier papers supplied the interchanger and spectral repair. Zhang, Li and Li supplied the high-girth subdivision precedent. The graph extraction and all-size bound use those results as detailed in the proof. [Claim](https://github.com/CrocSwap/integer-mult-bounds/discussions/1166#discussioncomment-20065789) · [Discussion #2838](https://github.com/CrocSwap/integer-mult-bounds/discussions/2838) · [PR #8102](https://github.com/CrocSwap/integer-mult-bounds/pull/8102)
