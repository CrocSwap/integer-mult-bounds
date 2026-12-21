# Carrying mixed labels through a swap circuit

[PDF](https://github.com/jacobalansussman/mathslop/blob/a857f3193a7f7cf45590795a78a73e3fabc2ed03/papers/masked-rectangles/carried/Carrying-mixed-labels.pdf) · [Manuscript](note.tex) · [Exact checks](check.py) · [Recorded results](results.json) · [Source revisions](sources.json)

**Research draft, 21 December 2026.** This follows the question about keeping combinations of labels alive across stages in [CrocSwap PR #8141](https://github.com/CrocSwap/integer-mult-bounds/pull/8141). The exact square-root endpoint remains open. The overall asymptotic multiplication estimate has not improved here.

## Main idea

Write a gate as $F=B+H W_F G$. The bulk gate $B$ uses the off-diagonal transfers. The two fixed maps $G$ and $H$ gather and distribute corrections. They use five channels per query and projected label, including a separate channel for equal fields. Carry the data as $X=Y+Hz$ together with $g=GY$. The update in characteristic two is

$$
u=W_Fg,\qquad Y'=BY,\qquad g'=F_Gg+GHu,\qquad z'=F_Hz+u.
$$

The feedback $GHu$ can be computed directly on mixed rows. For two supports, use a single partition with at least $d(d-1)/2$ free letters in each support and at most $d-1$ in any word. Processing one class at a time avoids assembling a full intermediate label array. Pages 5–8 give the layout and volume argument.

Under the stated tape primitives and parameter choices, the extra recursive field-exchange volume for the two small arrays is at most $m^{-2+o(1)}$ per internal pencil, plus $m^{o(1)}$ for entry and exit together. The local polynomial scans and the bulk computations are separate. Nested branches can share this representation while they retain the same geometry. A new field decomposition incurs a new boundary cost.

Pages 9–12 give an obstruction under explicit one-stage assumptions, including a rank test for the formal power-of-two predictor. The proof allows dense mixing at each address and a low-rank channel. It assumes a restricted form of movement between addresses. The phase consequence uses a stacked-rank bound on outgoing contacts and fresh reserve preparations. This is not a lower bound on general tape multiplication.

## Reproduce

From this directory, run the following with Python 3.10 or later and the standard library. The recorded runs used CPython 3.12.16 on Linux x86-64.

~~~sh
python3 -W error -I -B check.py > replay.json
cmp replay.json results.json
python3 -W error -I -B -O check.py > optimized.json
cmp optimized.json results.json
~~~

The nested seven-gate example checks all 3,888 basis columns. It produces zero errors with the full update, 443,248 incorrect entries without feedback and 424,766 without the final correction. The toy address permutations test the algebra separately from the geometry. Other checks include 729 ordered support pairs, 216 representative frames modulo 9, 6,144 sampled-address restrictions and 4,094 predictor offsets. No full tape machine, large predictor module or numerical rounding proof is tested.

Run `tectonic -X compile note.tex` to typeset the paper. The published PDF adds page numbers and running heads. The optional `finish.py` script in the [companion ZIP](https://github.com/jacobalansussman/mathslop/blob/a857f3193a7f7cf45590795a78a73e3fabc2ed03/papers/masked-rectangles/carried/Carrying-mixed-labels-checks.zip) uses PyMuPDF and ReportLab to add them to a 14-page build.

## Open next questions

1. **Can two gates share genuinely mixed addresses?** Mixing labels separately at each address still exposes the sampled rank cut. Start by listing the address support of every intermediate row in a two-gate factorization. The challenge is to pay for both basis changes and final restoration.
2. **Can a small set of physical labels carry the phase rank?** The refined lower bound uses the same coefficient or a shared input factor across each source's contacts. Test unequal contact coefficients on a full-rate predictor slice. A proof has to control the stack of all outputs from each source.

## Credit

Jacob Alan Sussman proposed the research direction. ChatGPT and Codex provided substantial assistance with the arguments, paper, tests and packaging. This builds on the OpenAI tape interchanger, Jerry Chen's [#8103](https://github.com/CrocSwap/integer-mult-bounds/pull/8103), Nick Petalas's [#8120](https://github.com/CrocSwap/integer-mult-bounds/pull/8120) and [#8128](https://github.com/CrocSwap/integer-mult-bounds/pull/8128), and the earlier masked-rectangle note. See the paper and pinned sources for attribution. New contributions to CrocSwap are under Apache-2.0. No independent validation, formal verification or priority claim is implied.
