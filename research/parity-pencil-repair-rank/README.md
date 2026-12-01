# A repair-rank lower bound for binary swap pencils

**Claim type. Scoped proof.** A degree-$d$ matrix predictor for the product of
$m$ binary swap queries needs repair rank at least a binomial tail fraction of
its batch width at some joint frequency. The bound allows arbitrary row
mixing and applies in odd characteristic. At the exceptional-row allowance
$1/(2m^3)$ in the November 24 construction, it forces predictor degree
$(\sqrt{6}-o(1))\sqrt{m\ln m}$. A central-window predictor achieves the same
leading degree. This gives a limit on lowering pencil depth by changing the
predictor while keeping that repair allowance.

## The rank bound

Let $K$ be a field of characteristic different from two, let $W\geq 1$, and
let $x$ range over $\{-1,1\}^m$. Write $\chi_A(x)=\prod_{i\in A}x_i$ and
$\chi(x)=\chi_{[m]}(x)$. Suppose $P(x)$ is a $W\times W$ matrix whose entries
are polynomials of total degree at most $d<m$. Define
$R(x)=I_W-\chi(x)P(x)$ and $r(x)=\operatorname{rank}_K R(x)$. Multiplication
by $\chi(x)$ leaves the rank of the prediction error unchanged.

Take a family $\mathcal A$ of subsets of $[m]$ with
$|A\mathbin{\triangle}B|<m-d$ for all $A,B\in\mathcal A$. Let $v_x$ be the
column with entries $\chi_A(x)$ for $A\in\mathcal A$. Then

$$
2^{-m}\sum_x (v_x v_x^{\mathsf T})\otimes R(x)=I_{W|\mathcal A|}.
$$

In block $(A,B)$ the identity part has average
$\mathbb E_x[\chi_{A\mathbin{\triangle}B}(x)]I_W=\mathbf 1_{A=B}I_W$.
The other part averages to zero. It pairs $P(x)$ with
$\chi_{[m]\setminus(A\mathbin{\triangle}B)}(x)$, whose weight exceeds $d$.
Reducing powers with $x_i^2=1$ preserves the degree bound, and distinct cube
characters are orthogonal over $K$. Each summand has rank $r(x)$ since $v_x$
is nonzero. Rank subadditivity gives $\sum_x r(x)\geq W|\mathcal A|$.

If $m-d-1=2t$, use all subsets of size at most $t$. If $m-d-1=2t+1$, use
all subsets of size at most $t$ on the first $m-1$ positions, with the
last position free. Let $C_{m-1}(d)$ be the sum of the $d$ largest entries
of binomial row $m-1$. Counting the two families gives

$$
b_{m,d} := \frac{|\mathcal A|}{2^m}
 = 2^{-m}\big(2^{m-1}-C_{m-1}(d)\big).
$$

Indeed the omitted entries from the center of row $m-1$ leave $t+1$ entries
on each end in the odd-diameter case, and $t+1$ and $t$ in the even-diameter
case. Pascal's identity sums the latter two tails to
$\sum_{j=0}^{t}\binom mj$. Thus
$\max_x r(x)\geq \lceil Wb_{m,d}\rceil$. The scalar case gives the same
lower bound on the exact disagreement fraction. The character-moment
argument is a matrix version of the scalar low-degree agreement method
of [Roman Smolensky](https://doi.org/10.1109/SFCS.1993.366874).

## Matching the leading degree

Let $B_m\sim\operatorname{Bin}(m,1/2)$. At degree $d$, choose
$a=\lfloor(m-d)/2\rfloor$ and interpolate parity on $a,\dots,a+d$.
The exceptional fraction over equally repeated shifts is bounded by
$\Pr[B_m\notin[a,a+d]]$. This construction works over every $K$ above.
With $w$ the number of minus signs, use the Newton sum
$(-1)^a\sum_{j=0}^{d}(-2)^j\binom{w-a}{j}$. Read each binomial as a coefficient
of $T^j$ in $(1+T)^{-a}\prod_i(1+((1-x_i)/2)T)$. This gives a field-valued
polynomial of degree at most $j$ without dividing by $j!$. On the window
the sum is exactly $(-1)^w$. For a row with shift $\beta\in\{-1,1\}^m$,
substitute $\beta_i x_i$ and multiply by $\chi(\beta)$. Using all shifts as
diagonal rows makes the window exception bound hold at each frequency.
This is the binary interpolation of Lemma 4.2 in the
[Fourier paper](https://raw.githubusercontent.com/openai/math/92b516ef8e2abf66c3db7aa31438d3010bc7956f/preprints/The-logarithmic-exponent-of-finite-Fourier-transforms-November-24-2026/paper.pdf).

For $d/\sqrt{m\ln m}\to c>0$, the lower bound $b_{m,d}$ and the window
exception bound both have the form $m^{-c^2/2+o(1)}$. The tails start at a
distance $d/2+O(1)$ from the mean. For the upper estimate, the exponential
moment of a centered fair bit is $\cosh(t/2)\leq e^{t^2/8}$, so the
one-sided probability at distance $h$ is at most $e^{-2h^2/m}$. For the
lower estimate, sum the first $\lfloor\sqrt{m/\ln m}\rfloor$ terms of one
tail. Stirling's formula gives log mass
$-\tfrac12\ln m-2h^2/m+O(1+h^4/m^3)$ for each of those terms, with
$h=d/2+O(\sqrt{m/\ln m})$. The number of terms cancels the
$-\tfrac12\ln m$ contribution to leading order. Replacing $m$ by $m-1$
or multiplying by $1/2$ preserves the exponent.

Consequently, for any fixed $\alpha>0$ and fixed $C>0$, the least predictor
degree allowing worst-frequency repair rank at most $CWm^{-\alpha}$,
with freely chosen batch width $W$, is
$(\sqrt{2\alpha}+o(1))\sqrt{m\ln m}$. Here the upper bound concerns the
prediction error rank. It uses the displayed diagonal construction, which
can be followed by the source's finite spectral repair under its own
coefficient and batch assumptions.

For the source allowance $W/(2m^3)$, the replay computes exact integer
brackets on the minimum degree in this predictor model.

| Queries $m$ | Necessary degree | Sufficient central-window degree |
| ---: | ---: | ---: |
| 15 | 13 | 13 |
| 63 | 36 | 36 |
| 255 | 86 | 87 |
| 1,023 | 196 | 198 |
| 4,095 | 432 | 438 |

## Application to the tape interchange

Section 2.4 of the [tape paper](https://raw.githubusercontent.com/openai/math/92b516ef8e2abf66c3db7aa31438d3010bc7956f/preprints/The-logarithmic-exponent-of-integer-multiplication-on-tapes-November-24-2026/paper.pdf)
uses disjoint swaps of positive-width address fields. Every sign word
occurs. Choose an orbit with distinct addresses for each swap, and in each
orbit choose its sum or difference coordinate independently. In these
coordinates each ordinary pencil is affine in $x_1,\dots,x_m$. Composing
$d$ pencils and frequency-independent row maps yields a degree-at-most-$d$
predictor. A diagonal predictor repaired on at most $s$ rows at each
frequency has $r(x)\leq s$. Allowing the predictor to mix rows and the
repair to act on any rank-$s$ subspace retains the same lower bound.

The bound also applies to a word with several frequency-preserving repair
steps. At each step, replace the exceptional map by zero on the converted
rows and keep the ordinary part. If the removed transfer factors through
$h$ field coordinates at that frequency, its rank is at most $h$. The
difference between the full and stripped words telescopes into one term
per removal. Each term still factors through those $h$ coordinates.
For an exact full word, the stripped predictor therefore has error rank
at most the sum of the removed widths. In particular the source's single
spectral table on $2s$ rows still forces the same leading
$\sqrt{6m\ln m}$ degree in the stripped word. Coefficient extensions
leave the field argument valid.

Even if the correction fraction $\rho=\max_x r(x)/W$ is adjustable, the
normalized invoice $d+m\rho$ has minimum $(1+o(1))\sqrt{m\ln m}$ in this
predictor model. For fixed $0<\eta<1$, a degree at most
$(1-\eta)\sqrt{m\ln m}$ forces $m\rho\geq
m^{1-(1-\eta)^2/2+o(1)}$, which dominates $\sqrt{m\ln m}$. A central window
of degree $\lceil(1+\eta)\sqrt{m\ln m}\rceil$ makes its contribution
$m\rho=o(\sqrt{m\ln m})$. Letting $\eta$ decrease proves the invoice
estimate. This invoice prices a predictor stage as one unit and a full
direct correction per repaired dimension as $m$ units. It is a scope
condition for using the estimate as a cost obstruction.

The result concerns a frequency-preserving word in the given swap queries
with a bounded cumulative correction rank. It leaves the time and space
of other correction layouts and other multiplication algorithms open.
In particular, #8103's recursive Walsh repair allows a constant fraction
at each node and charges the resulting subcalls by their width and volume.
That accounting falls outside the single direct correction invoice here.
[Jerry Chen's Walsh child clock](../numerical-tape-overhead/proof/walsh-child-clock.md).

## Reproduce

Run from the repository root with Python 3.12. The replay enumerates
small scalar predictors over odd prime fields, checks the matrix moment
identity on non-diagonal pencils, and verifies both sides of each
finite degree bracket. The all-size argument is the proof above.

```sh
python3.12 -B scripts/research_package.py --package research/parity-pencil-repair-rank
python3.12 -B scripts/check_research_commit.py --package research/parity-pencil-repair-rank --check-source-history
python3.12 -W error -B research/parity-pencil-repair-rank/verify.py
```

## Open next questions

- What is the minimum worst-frequency rank at each intermediate degree
  when non-diagonal predictors are allowed? Start with a small instance
  where the two bounds differ. Equality in the moment identity
  requires the individual image spaces after lifting by $v_x$ to span
  without redundant dimension. A finite-field witness or obstruction
  at $m=255,d=86$ would resolve the first gap in the displayed brackets.
- Can a physically charged repair schedule avoid the direct invoice?
  Start with the actual constant-fraction subcalls in #8103's Walsh child
  clock and track the occupied volumes and widths to the first terminal
  repair. The rank bound gives a receiver budget. It leaves the cost of
  delivering that budget unresolved.

## Credit and source pins

This package was produced by Nick Petalas. The simultaneous spectral repair
and binary swap model come from the November 24 Fourier and tape papers.
[#8102](https://github.com/CrocSwap/integer-mult-bounds/pull/8102) by zxv
connects that construction to this repository's multiplication bound.
[#8103](https://github.com/CrocSwap/integer-mult-bounds/pull/8103) by
Jerry Chen supplies the adaptive overhead and recursive Walsh comparison.
[SOURCES.json](SOURCES.json) pins the checked-out predecessor files. The two
published PDFs were read at revision
`92b516ef8e2abf66c3db7aa31438d3010bc7956f`. Their SHA-256 digests, in
Fourier and tape order, are

```text
275bf75a814d5dcffb57ee906e5b7b90d817fbfb0eef66dfd89940b118047523
238c2cb21352a0fa6aeb2d694fa9a8cae5fae8f0186897222f1c6b911f69daff
```

New work is licensed under Apache-2.0.
