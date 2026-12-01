# Two-Walsh obstructions for occupied Fourier axes

**Claim type.** Scoped mathematical obstructions with exact finite checks.

A circuit with two selected-bit Walsh layers cannot implement an odd Fourier
axis while restoring every occupied spectator. This holds for arbitrary
Walsh widths, coordinate permutations and unit phases, including between the
two layers. For an odd axis length $a$ in an $M$-record block, the
operator-norm gap is greater than $1/(64a^2M^4)$.

A separate obstruction applies when the intermediate chirp circuit may leak
into borrowed coordinates before repair. If a single XOR-circulant
contains a phased, scaled copy of the prime-length Fourier matrix, with
independently chosen rows and columns, the ambient array needs
$\Omega(p^{4/3})$ records. If the circulant is a contraction, the compression
amplitude is $O(p^{-1/6})$ even with more space. Both bounds allow relative
entrywise error at most $1/(10p)$. The proof uses the fact that each translated
intersection of the two address sets has distinct XOR sums of unordered
pairs. [Proof](PROOF.md)

## Scope and source

The two arguments concern the occupied-fibre interface of Lemma 5.2 in
the November 24 tape manuscript. The first covers a single odd axis and any
number of parallel copies on occupied fibres. The second covers one
Walsh-diagonal-Walsh core in common Walsh coordinates, also allowing an
affine intermediate reindexing. Non-affine reindexing in a compression,
fusion across distinct axes, and circuits of three or more Walsh layers
remain open. The bounds concern these linear maps. Tape time, the
square-root endpoint, and an improved $\kappa$ remain open.

The source is the short Fourier transform and reflection repair in the
November 24 manuscript at revision
`92b516ef8e2abf66c3db7aa31438d3010bc7956f`. The
`build/integers.tex` Git blob is
`30e5519be8f841d3d79fe43535a271a041427e94`, with SHA-256
`25d8f600ccc46e38825c4855d18b5084869f9c6cab313ff1b0b84e75c196bc44`.
The replay is self-contained. [Manuscript source](https://github.com/openai/math/blob/92b516ef8e2abf66c3db7aa31438d3010bc7956f/preprints/The-logarithmic-exponent-of-integer-multiplication-on-tapes-November-24-2026/build/integers.tex#L154)

The `formal-interface-lemma` card is redirected from the older selected
caller to the short Fourier schedule considered by [zxv's #8102](https://github.com/CrocSwap/integer-mult-bounds/pull/8102)
at `a739963c682d47b07e949861da58d2a1bcdbc4c6`. Jerry Chen's archived
[#8103](https://github.com/CrocSwap/integer-mult-bounds/pull/8103) at
`fcbfcb217386bacf6831845a8d9d13b534050528` identifies the cost of the
occupied Walsh controller in the complete multiplier. The canonical base
and retained adaptive accounting note are in [SOURCES.json](SOURCES.json).
[Discussion claim](https://github.com/CrocSwap/integer-mult-bounds/discussions/1166#discussioncomment-20065751)

## Reproduce

Run from the repository root with Python 3.12 and its standard library.

~~~sh
python3.12 -B scripts/research_package.py --package research/occupied-fourier-walsh-depth
python3.12 -B scripts/check_research_commit.py --package research/occupied-fourier-walsh-depth --check-source-history
python3.12 -W error -I -B research/occupied-fourier-walsh-depth/verify.py
python3.12 -W error -I -B -O research/occupied-fourier-walsh-depth/verify.py
~~~

The replay checks 416 exact fibre-mass layouts, 22,077 modulus cases,
5,166 affine matchings, and 7,341 four-label tests. It accepts a
reordered five-point chirp compression over a finite field. It rejects
an altered fibre mass, a non-affine matching, and a repeated XOR pair sum.
The vectors and matrices have fixed fixture sizes. The largest Walsh
matrix has 16 rows, and the matching census stops at $7!$ permutations.
The all-size bounds follow from the written proofs.

## Open next questions

- Can a non-affine permutation between two full Walsh layers give a
  constant-amplitude compression in linear space? At $p=5$, write the
  resulting matrix as the character sum of the graph of that permutation
  and test which relations survive exterior phases.
- Can three or more wide Walsh layers implement the occupied transform
  with a bounded total number of layers and linear space? A first case is
  to construct or exclude a three-layer operator for a single odd axis
  with one block of occupied padding.

## Credit

The November 24 manuscript supplies the occupied-fibre chirp and repair
construction. The endpoint question comes from zxv, and the adaptive Walsh
accounting comes from Jerry Chen. These obstructions were produced by Nick Petalas. Apache-2.0.
