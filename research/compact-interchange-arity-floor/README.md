# Arity tuning cannot remove the compact interchanger's log overhead

**Scoped lower bound.** For Jerry Chen's [#8103](https://github.com/CrocSwap/integer-mult-bounds/pull/8103) native ternary schedule on $V$ bits and paired fields of width $e\ge1$, the transition count is at least $V\sqrt e\,2^{\Phi(\log_2 e)/64}$, where $\Phi(y)=(y^2\log_2(y+2))^{1/3}$. The proof allows per-child arities, early direct leaves, unequal full-volume splits, and different directed letter partitions inside the retained product geometry.

The retained guarded CRT makes a full-volume native call with width $\Omega(k/\log k)$ for $k=\Theta(\log n)$. Its lower bound matches the order of the archived upper log overhead. Thus for this schedule $\log_2(T/(n\sqrt{1+\log_2 n}))=\Theta(\Phi(\log_2(1+\log_2 n)))$. This answers the archived question about reducing the accumulated overhead through width choices and tighter pricing alone. The proof uses the literal separately issued reserve exchanges and the retained CRT route. The general multiplication endpoint remains open. [Proof](PROOF.md) · [Archived question](../numerical-tape-overhead/README.md#open-next-questions)

## Reproduce

From the repository root with Python 3.12.

~~~sh
python3.12 -B scripts/research_package.py --package research/compact-interchange-arity-floor
python3.12 -B scripts/check_research_commit.py --package research/compact-interchange-arity-floor --check-source-history
python3.12 -W error -I -B research/compact-interchange-arity-floor/verify.py
python3.12 -W error -I -B -O research/compact-interchange-arity-floor/verify.py
~~~

The replay checks five weighted rectangle fixtures, two asymmetric directed cut partitions, four actual predictor window sizes and five CRT width fixtures. The omitted cross coordinate and omitted directed cut are failure controls. The written proof gives the all-width result. Independent human and formal proof-kernel review are unclaimed. [Source pins](SOURCES.json)

## Open next questions

- Can incident rectangles borrow one already prepared reserve basis? Start with two adjacent letter cuts, keep the same occupied early and late reserves, and count the field exchanges of one joint preparation and return. The current proof counts one occupied exchange per separately prepared incidence.
- Can the CRT consumer keep the guard directions in one physical order or replace the two-chunk rotation with a narrower route? Start with the top merge's first full batch and keep all padding occupied. The full-product consequence uses that guarded call.
- Can a new pencil treat unequal main field widths jointly? Start with two widths and an exact mixed-modulus endpoint across one rectangle. The proof covers only sequential full-volume splits and common-width calls inside each compact pencil.

## Credit

Produced by Nick Petalas. Jerry Chen supplied the compact interchanger, the guarded CRT controller and the accumulated-overhead question. The November 24 tape and Fourier papers supply the underlying interchange and predictor mechanisms. [Archived sources and attribution](../numerical-tape-overhead/SOURCES.md) · [Advance claim](https://github.com/CrocSwap/integer-mult-bounds/discussions/1166#discussioncomment-20066355)
