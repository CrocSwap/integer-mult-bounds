# One circulant pass for a strided Fourier mean

Ali Romman's composite-axis Fourier construction applies a padded circulant
square root twice. A unit stride $a$ modulo the cyclic order $r$ lets the
same displacement-rank compiler apply one unrooted chirp circulant. If the
continued fraction of $a/r$ has bounded partial quotients, all leading
sections have inverse norms bounded by a fixed power of $r$. For stride
$a=1$, a leading inverse norm grows exponentially in $r$.

**Claim type.** Scoped construction and conditioning proof. Use the same
stride on both forward calls and its negative on the return. The composition
gives the original cyclic convolution without an extra address permutation.
A bounded-type axis selector fits the original coprime square bands at all
sufficiently large lengths. Complete tape time and a new $\kappa$ are outside
the claim.

The [proof](PROOF.md) gives the leading-section criterion, dyadic admission,
square selection and convolution identity. The replay runs the actual padded
Schur compiler on $r=9,\ t=16$ in both directions. Each new pass uses
1,261 matching layers and 5,120 gates. The #7849 control uses the same counts
per pass and applies that plan twice. These are local compiler counts.

## Reproduce

Run from the repository root with Python 3.12 and full Git history.

```sh
python3.12 -B scripts/research_package.py --package research/one-pass-strided-chirp
python3.12 -B scripts/check_research_commit.py --package research/one-pass-strided-chirp --check-source-history
python3.12 -W error -I -B research/one-pass-strided-chirp/verify.py
python3.12 -W error -I -B -O research/one-pass-strided-chirp/verify.py
```

The replay checks 3,326 continued-fraction folds, an exact Gaussian binomial
identity, two odd-square convolutions over finite fields and one convolution
through the issued gate words. It checks a dirty suffix and rejects a wrong
inverse stride and a padded circulant with a singular leading section.
The local replay ran on Darwin arm64 with CPython 3.12.15.
[Source pins](SOURCES.json) · [Replay manifest](VERIFY.json)

## Open next questions

- Compare the single chirp and two-root alternatives at the same physical
  matching, precision and restoration cuts. Start by lowering the emitted
  $r=9,\ t=16$ matching layers with the source pairing and routing code.
  The time comparison needs the bits-per-record and fixed-tape tariffs.
- Check whether the edited selector fits the shorter axes of the November 24
  near-square-root multiplier. Start with one actual short transform and its
  padding reserve. The coprime square bands here use widths of order
  $(\log\log n)^3$, which the other caller does not promise.

## Credit

This package was produced by Nick Petalas. Ali Romman's
[#7849](https://github.com/CrocSwap/integer-mult-bounds/pull/7849) at
`3615fd982f2f4dc7172bef6f0dc9a4f77d5ab6dd` supplies the original two-root
transform, square bands, padded commutator and compiler adapter. The compiler
retains the work of José Manuel, Vlado Vojdanovski and Chafik Boukhalfa.
The proof uses results of Doron Lubinsky, Michel Mendès France, Jean Bourgain
and Alex Kontorovich. Apache-2.0.
