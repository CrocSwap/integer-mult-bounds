# Masked rectangles for recursive integer multiplication

[Paper (PDF)](https://github.com/jacobalansussman/mathslop/blob/0f4c302427f472e14586e3206f51c4422bf19218/papers/masked-rectangles/Masked-rectangles.pdf) · [Manuscript source](note.tex) · [Exact checks](check.py) · [Recorded output](results.json) · [Source pins](sources.json)

**Follow-up on carrying mixed labels** · [Paper](https://github.com/jacobalansussman/mathslop/blob/a857f3193a7f7cf45590795a78a73e3fabc2ed03/papers/masked-rectangles/carried/Carrying-mixed-labels.pdf) · [Argument and replay](carried/README.md)

The follow-up propagates the low-rank correction across gates in a common address geometry and gives a separate rank bound for the remaining transfers under one-stage assumptions. The overall time estimate is unchanged.

This research draft takes up the joint-cover question in [#8120](https://github.com/CrocSwap/integer-mult-bounds/pull/8120). A single family of binary tests covers all unanchored positions. Each pair contributes at its first successful test. The proposed saving comes from sharing the address preparation for a whole rectangle while computing a different sum for each target inside it.

**Review status.** The finite identities have reproducible checks. The proposed time bound depends on the implementation hypotheses on page 2 of the paper. The lower bounds apply only to the specified layout models. The exact square-root bound remains open. This package does not change the selected construction or its certificates.

## Joint tests and the cost to audit

For $p$ differing positions over $t$-bit letters, a test chooses a nonzero binary linear functional for each position. It passes when every functional separates the corresponding two letters. Each nonzero difference tuple passes a random test with probability at least $2^{-p}$. Greedy choice on the remaining tuples therefore covers them in at most $2^p(1+pt)$ tests. For each test, an endpoint fixes the orientation on its side. At $p=3,t=4$ the deterministic list contains 23 tests, compared with 64 independent prefix choices. These are incidence counts per label, not measured times.

The rectangles certify compatible layouts. Only a subset of the pairs inside a rectangle may be used. The resulting mask can have rank greater than one. Pages 4–5 use crossed anchors and retain the prepared sources while gathering the masked sums separately for each target. Only the selected basis rows and columns go through fixed-order conversions. For dimension $D$, incidence $\lambda$, rank $r$, $N$ labels and $m$ queries, the proposed normalized recursive volume is

$$
R=O\left(D(1+\lambda)(1+mr/N)\right).
$$

The key issue is whether target-dependent scans can always be performed after the shared preparations without another recursive rearrangement. The numerical counterpart uses the same ownership rule for the odd-distance Walsh groups. Pages 6–9 give the parameter choices, width recurrences and remaining uniformity requirements.

## Scope of the estimates

Write $L=1+\log_2 n$ and $x=\log_2 L$. Relative to the written construction of [#8103](https://github.com/CrocSwap/integer-mult-bounds/pull/8103), the draft proposes replacing the $O((x^2\log_2(x+2))^{1/3})$ upper estimate for the log overhead by $O(x^{2/3})$. This comparison is asymptotic. It supplies no replacement for the all-input constant in that work.

Pages 10–14 examine reserve-only preparations in the retained rational address geometry. Even with a bounded average number of prearranged full copies per label, the argument counts exchanges using the rank of a restricted tensor of neighbor pairings. It requires separately stored source labels. The accumulated time argument has further assumptions about fresh preparations, full-volume pencils and the guarded route. Coded mixtures across stages are outside that model.

## Reproduce

Run from the repository root with Python 3.10 or later. The checks use only the standard library. The recorded replay used CPython 3.12.16 on Linux x86-64.

~~~sh
(
  set -eu
  cd research/masked-rectangles
  temp=$(mktemp -d)
  trap 'rm -f "$temp/plain.json" "$temp/optimized.json" && rmdir "$temp"' EXIT
  python3 -W error -I -B check.py > "$temp/plain.json"
  cmp "$temp/plain.json" results.json
  python3 -W error -I -B -O check.py > "$temp/optimized.json"
  cmp "$temp/optimized.json" results.json
)
~~~

The tests include all 3,136 eligible pairs in one two-position example, a 64-label two-pass identity, toy address permutations, a rational Walsh matrix, 1,048,576 split-kernel entries and all 512 principal sections of a nine-element tensor. Suppressing the ownership rule deliberately corrupts 576 entries in the small spatial example. That example uses one common anchor to expose overlap. It does not exercise the full two-level tape layout.

To typeset the paper, run `tectonic -X compile note.tex` from this directory. The linked PDF adds running heads and page numbers. The checks need neither the PDF nor a TeX installation. The tests omit the full fixed-tape controller, numerical roundoff and formal verification. No historical frontier replay is claimed.

## Open next questions

1. **Do the destination-specific scans preserve the interchange charge?** Start with one overlapping group containing two different target masks. Trace both sums, the unscaled basis gather and the inverse return in the packed stream. The blocker is demonstrating the scan and head bounds without an extra exchange for each destination and query.
2. **Does the modified Walsh schedule fit the precision budget?** Follow one masked odd-distance group through the two partial transforms and a rounding fault. Track live volumes and norm growth along the actual widths. Uniform control of the full sequence of monomial moves and rounding errors remains to be audited.
3. **Can two successive pencils keep coded rows between them?** Work out a two-stage map on independent input rows and charge every conversion and final restoration. This would test the separate-label premise of the lower bound. Intermediate combinations must remain readable in a compatible address order.

## Provenance and credit

The eight implementation notes in [sources.json](sources.json) are pinned at [80ed882d2a23](https://github.com/CrocSwap/integer-mult-bounds/tree/80ed882d2a2352529f5be06672459cedf856c1eb/research/numerical-tape-overhead). The tests are self-contained and do not fetch these notes. The related PR revisions used for comparison are

- Jerry Chen (CubeJerry), [#8103 at fcbfcb217386](https://github.com/CrocSwap/integer-mult-bounds/pull/8103/commits/fcbfcb217386bacf6831845a8d9d13b534050528), numerical tape overhead and the two-pass construction.
- Nick Petalas, [#8120 at 4c718d66a436](https://github.com/CrocSwap/integer-mult-bounds/pull/8120/commits/4c718d66a436b811c1b24bb72f6cc6edcd7348e0), crossed anchors, sphere bounds and the joint-cover question.
- Nick Petalas, [#8128 at eab951f2bbc3](https://github.com/CrocSwap/integer-mult-bounds/pull/8128/commits/eab951f2bbc3acaf231990b4ff6df77c47378452), the predictor slice and the accumulated lower bound under product cuts. Here a joint mask can couple positions, so that partition hypothesis needs separate treatment.

Page 16 cites the OpenAI tape and Fourier constructions and the symmetry background of Lea Herrmann and Andreas Karrenbauer. Jacob Alan Sussman proposed this direction. ChatGPT and Codex provided substantial assistance with the arguments, writing, tests and packaging. New contributions are under Apache-2.0. No independent review or priority claim is implied.
