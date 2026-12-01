# Exact projection angles for the two-site Clifford readout

Fix eleven copies of a normalized four-qubit stabilizer matrix unit and let the last two sites vary jointly. The orthogonal projection onto the width-13 Clifford dictionary span has **13 distinct positive squared cosines** on this input space. Their total multiplicity is 32,896. The remaining 32,640 squared cosines are zero.

The smallest positive squared cosine is `1106047/12855115774406164480` with multiplicity 210. The largest is `478566778595/5856573836677349376` with multiplicity one. The squared condition number of the projection on the symmetric sector is `964312058868925/1015351146`. These constants describe the geometry of the observation space. The scope is the algebraic width-13 dictionary and freely supplied two-site inputs. Physical input production, tape costs, and a multiplication exponent improvement remain open.

[BLOCKS.json](BLOCKS.json) records the exact compression of the projector in blocks of size one or two. [PROOF.md](PROOF.md) derives the contraction and gives the multiplicity rule. The calculation uses 16 ordered Pauli mark-pair orbits to sum over symplectic maps. The replay checks all entries against the certificate, substitutes the raw kernel and recovers the different raw normal operator from #7824, then checks the maximum against the five-shell all-frozen inverse from #7821.

## Reproduce

Run from the repository root with CPython 3.12 and its standard library.

```sh
python3.12 -B scripts/research_package.py --package research/clifford-two-site-projection-angle
python3.12 -B scripts/check_research_commit.py --package research/clifford-two-site-projection-angle --check-source-history
python3.12 -W error -IB research/clifford-two-site-projection-angle/verify.py
```

## Open next questions

- Can a charged producer deliver the two-site component supported by the best-observed block? The all-E00 tensor attains the largest squared cosine, which makes it a first calibration case. The supplied stabilizer bases and the locations of the two variable sites need a concrete multiplication caller and a movement bill.
- Does a third variable site retain a tractable projection calculation? Start with the unordered triple characters of the diagonal Clifford subgroup, then count the surviving matchings. The current inverse uses one marked vector and does not supply the multi-mark kernel needed for the third site.

## Credit

This package was produced by Nick Petalas. It answers the open projection-angle question in apoursh's [#7824](https://github.com/CrocSwap/integer-mult-bounds/pull/7824) at `75d29038e8ed28b0ec54617c8d598c5789d86be7). It uses that work's two-site adjoints and their credited #7816, #7821 and #7823 lineage. The five-shell check uses the radial inverse from [#7821](https://github.com/CrocSwap/integer-mult-bounds/pull/7821). Exact source pins and live input roles are in [SOURCES.json](SOURCES.json). Apache-2.0.
