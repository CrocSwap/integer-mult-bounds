# Sharp Walsh charge for synchronized short Fourier transforms

**Claim type: scoped obstruction.** For the November 24 padded Fourier
transform on $2^k$ records, a schedule that separately pays for each
mixing call at the square root of its selected width has normalized
charge $\Omega(\sqrt{k\log k})$ under the published cap of
$O(k/\log k)$ bits per call. The published schedule attains that order
under the same charge. The bound allows packed subsets and arbitrary routing between rounds.
It counts workspace only where a call acts on it.

The proof averages the entropy of squared coordinate magnitudes over
the input basis. A call on $v$ records at width $s$ adds at most
$(v/2^k)s$ to that average, including when the schedule uses clean
workspace. The padded Fourier target needs $k-O(\log k)$ average bits of
entropy. A separate dependency argument gives $\Omega(\log k)$
full-volume rounds even with pointwise rounding. [Proof and hypotheses](PROOF.md)

The square-root charge is an accounting model for separately billed
calls. Proving a physical tape-time lower bound would require relating
that charge to actual transitions. The result concerns the arbitrary-input
Fourier layer and carries zero new $\kappa$.

## Reproduce

From the repository root with CPython 3.12:

```sh
python3.12 -B scripts/research_package.py --package research/synchronized-fourier-width
python3.12 -B scripts/check_research_commit.py --package research/synchronized-fourier-width --check-source-history
```

The registered replay checks 145 exact Walsh calls with occupied and clean
coordinates, including a tight packed call whose reduced charge is rejected.
It checks three coprime padded boxes, rejects two invalid shapes and gives a
dyadic witness for the dependency bound. It uses rational arithmetic and
integer comparisons of entropy differences. The proof supplies the
arbitrary-width result.

## Open next questions

- Can a short-axis block apply its DFT and restore arbitrary borrowed values
  using only a constant number of rounds that each select most of the
  block's bits? Start with the padded three- and five-point DFTs and check
  the exact operator, including the identity on the borrowed coordinates.
  The published schedule uses one bit per block at a time.
- Can a tape caller share movement across successive narrower Walsh rounds
  and their intervening phases? Start with two consecutive rounds on the
  same occupied fibers and account for every gather, phase, output and head
  return. The separate-call model gives no credit for such sharing.

## Sources and credit

The November 24 manuscript gives the padded coprime box, transform and
layer alphabet. The bound uses Equation (5.2) and Lemma 5.2 at
`92b516ef8e2abf66c3db7aa31438d3010bc7956f`. The manuscript chapter
has Git blob `30e5519be8f841d3d79fe43535a271a041427e94` and SHA-256
`25d8f600ccc46e38825c4855d18b5084869f9c6cab313ff1b0b84e75c196bc44`.
[Manuscript chapter](https://github.com/openai/math/blob/92b516ef8e2abf66c3db7aa31438d3010bc7956f/preprints/The-logarithmic-exponent-of-integer-multiplication-on-tapes-November-24-2026/build/integers.tex)

Nir Ailon introduced the matrix-entropy potential for normalized Fourier
circuits. Jerry Chen's #8103 prices the adaptive tape construction and
identifies the outer layer count as part of the remaining overhead.
zxv's #8102 states the open endpoint in the repository's $\kappa$ convention.
The new step combines the entropy bound for packed calls with the actual
padded Fourier target and the published cap on selected width.
[Ailon's proof](https://arxiv.org/abs/1305.4745) ·
[#8103](https://github.com/CrocSwap/integer-mult-bounds/pull/8103) ·
[#8102](https://github.com/CrocSwap/integer-mult-bounds/pull/8102)

This package was produced by Nick Petalas. Apache-2.0.
