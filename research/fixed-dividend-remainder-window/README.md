# Multiplication from one fixed-dividend remainder window

On fixed deterministic multitape machines, full multiplication of two unsigned
$n$-bit integers reduces to one low-remainder call at any operand width
$m=6n+1+s$, where $0\le s<6$. The dividend is always $2^{m-1}$. The divisor is
odd and has two variable fields among prescribed bits. The quotient can be read
from one divisor field in linear time. The caller needs only the lowest $2n$
bits of the canonical remainder. Preparation and decoding take $O(m)$ tape
steps and $O(m)$ extra visited cells.

Conversely, the same remainder window on the promised pattern reduces to one
$n$-bit multiplication with linear preparation and decoding. The
$O(m\sqrt{\log m})$ endpoint with linear visited space for this promise is
therefore equivalent to the multiplication endpoint, unconditionally. Under
variable-count Weak ETH, the window requires
$\Omega(m\sqrt{\log m})$ worst-case time on the promise at every sufficiently
large $m$. These are a scoped reduction and a conditional lower bound.
Attaining the endpoint remains open.

## Input promise

For $m\ge7$, put $n=\lfloor(m-1)/6\rfloor$, $s=m-1-6n$,
$A=2^n$, $L=2^{2n}$, $S=2^{2n+s}$, and $B=LS=2^{4n+s}$. The two
inputs each occupy $m$ bits in most-significant-bit-first order. Their values
are the prescribed dividend $N=LB=2^{m-1}$ and a divisor

$$
D=B-Sx-v,\qquad 0\le x<A,\qquad 1\le v<A,\qquad v\text{ odd}.
$$

To see the physical pattern, $D=(B-1)-(Sx+(v-1))$, so its $4n+s$ significant
bits are the bitwise complement of two disjoint fields and their zero
padding. The padding in the full $m$-bit word is shown separately.

| Divisor field, high to low | Width | Contents |
| --- | ---: | --- |
| Input padding | $2n+1$ | Zeros |
| Leading field | $n$ | Ones |
| High variable field | $n$ | Complement of $x$ |
| Interior field | $n+s$ | Ones |
| Low field | $n$ | Complement of $v-1$, ending in one |

Every assignment to the high variable field and the first $n-1$ bits of the
low field is allowed. In particular, the divisor has exactly $4n+s$
significant bits, satisfies $D\ge B(1-2^{-n})$, and is odd.

## Proof

### Euclidean division on the promise

Subtract $(L+x)D$ from $N$. Since $LS=B$, the terms linear in
$Sx$ at the high place cancel and leave

$$
N-(L+x)D=R=Sx^2+Lv+xv.
$$

The right-hand side is nonnegative. To certify the canonical remainder,
write $z=Sx+v$, so $D=B-z$. The upper bounds on $x$ and $v$ give

$$
\begin{aligned}
R+z
&=Sx(x+1)+Lv+(x+1)v\\
&\le S(A^2-A)+A^2(A-1)+A(A-1)\\
&=B-SA+A^3-A\\
&\le B-A < B.
\end{aligned}
$$

The last inequality uses $S\ge A^2$. Thus the quotient is $L+x$ and the
canonical remainder is $R$. Both $S$ and $L$ are divisible by $2^{2n}$.
Because $0\le xv<A^2$, the required low $2n$ bits encode exactly $xv$.

### Recovering the product

Given arbitrary $0\le x,y<A$, reflect the upper half of the second operand.
Put $b=\min(y,A-1-y)$ and $v=2b+1$. Then $1\le v<A$ and $v$ is odd.
From the returned value $r$, compute $p=(r-x)/2=xb$. If the high bit of
$y$ is zero, output $p$. If it is one, output $(x\ll n)-x-p=xy$.
The latter expression uses a shift and two subtractions. The proof also
covers zero operands and $n=1$.

For example, take $n=3$, $s=0$, $x=5$, $y=6$. The call uses $N=262144$ and
$D=3773$. The quotient is $69$ and the remainder is $1807$. The low
six bits give $15$, so $p=5$ and the decoded product is $40-5-5=30$.

### Fixed tapes and every sufficiently large width

For each fixed $s$, build one machine that reads the two $n$-bit
operands, makes the $m=6n+1+s$ call and writes a $2n$-bit product. A
scan of the first operand can make a length-$n$ unary marker. A constant
number of copies of this marker delimit all fields, including the $s$
extra gap cells. The high bit of $y$ determines whether to copy all its
digits or complement them. One drop of the folded word's leading zero
and one appended low one give $v$. Reading and writing each field,
rewinding to its start, and restoring most-significant-bit-first order
each cost $O(n)$ steps. Subtraction uses the ordinary aligned
least-significant-first borrow scan, with a reverse copy to return the
result in the prescribed order. The computation uses a fixed number of
wrapper tapes in addition to those of the promised remainder machine.

In the reverse direction, the promised machine can determine $n,s$ by
grouping the $m-1$ input positions into sixes on a scan, marking one
cell per complete group. Fixed-width scans extract $x$ and $v$ from the
complemented fields. One multiplication returns the exact $2n$-bit
word $xv$. Both directions use $O(m)$ wrapper steps and extra visited
cells. No oracle calls are needed at small widths excluded by the
promise.

Let $T(m)$ be the worst-case time of any fixed deterministic machine on
the promised inputs of width $m$. Each of the six fixed-$s$ wrappers is
a full multiplier with worst-case time
$O(T(6n+1+s)+n)$. The November 24 multiplication lower bound under
variable-count Weak ETH applies to each wrapper at all sufficiently large
$n$. The additive $O(n)$ term is smaller than the ensuing bound. A
minimum over the six constants and a maximum over their thresholds give
the claimed lower bound at every sufficiently large $m$.

## Attempts on the main target

1. **Sparse folding.** Reducing $LB$ first to $L(Sx+v)$ and folding
   $LSx$ again gives $Lv+Sx^2+xv$. The first two terms vanish in the
   requested window. A direct implementation accumulates a shifted
   copy of $v$ for every set bit of $x$, using one full $2n$-cell
   destination scan per copy. With $x=A-1$ this schedule visits
   $2n^2$ destination cells. It can help on sparse fields, but misses
   the bound on the whole promise. The quotient is available before any
   of these scans.
2. **Carry-separated binary convolution.** Put the binary digits of $x$ and
   $v$ in radix-$2^w$ slots and try to read the coefficients independently
   before doing one binary carry scan. The promised input $x=v=A-1$
   attains a coefficient of $n$ on the middle diagonal. Independent
   digit extraction requires $2^w>n$. The product of the two packed
   inputs then spans at least $(2n-2)w+1$ bit positions from
   its low end to its highest nonzero bit. Materializing that word
   alone takes $\Omega(n\log n)$ tape steps and visited cells. Packing
   fewer, wider source words avoids this specific inflation but leaves
   a convolution of nontrivial word products.

## Reproduce

Run from the repository root with Python 3.12 and no added dependencies.

~~~sh
python3.12 -B scripts/research_package.py --package research/fixed-dividend-remainder-window
python3.12 -B scripts/check_research_commit.py --package research/fixed-dividend-remainder-window --check-source-history
python3.12 -B research/fixed-dividend-remainder-window/verify.py
python3.12 -OB research/fixed-dividend-remainder-window/verify.py
~~~

The replay builds the divisor from its physical bit fields and calls
Python's `divmod`. It checks the supplied quotient, the canonical
remainder, the low-word return and the decoded product. It covers all
operand pairs through width seven in all six length classes, plus seeded
and boundary cases up to 512 bits. It also checks the two attempted
algorithms' cost witnesses and two broken guard/layout controls. The
replay is a finite arithmetic check. The all-width and tape-step claims
use the written proof. The replay does not build the preprint's Lean proof
or execute a multitape multiplier.

## Open next questions

- Can a direct wide-word convolution for this promise reach the square-root
  tape budget? A first step is to fix a block width of order $\log n$ and
  count both the block return scans and the carry recovery on dense fields.
  The packed inputs still contain two independent operands, so a bound
  for sparse inputs alone cannot establish the endpoint.
- Can a one-call reduction keep the prescribed dividend and odd separated
  divisor fields with slope below six, or a shorter remainder window?
  A first step is to vary the two shifts under $R<D$ and check whether
  one of the high terms can overlap the returned window with a linear-time
  correction. The present decoding places both terms outside the low word.

## Sources and credit

HansBrende's #8100 identified the November 24 exact-arithmetic corollary.
zxv's #8102 explains its fixed-tape multiplication claim in the
repository's convention. The preprint proves the quotient lower bound
using a dividend that depends on one operand. The present proof uses
the multiplication lower bound from that preprint and gives a
fixed-dividend, remainder-only reduction. [#8100](https://github.com/CrocSwap/integer-mult-bounds/issues/8100) · [#8102](https://github.com/CrocSwap/integer-mult-bounds/pull/8102) · [November 24 proof source](https://github.com/openai/math/blob/92b516ef8e2abf66c3db7aa31438d3010bc7956f/preprints/The-logarithmic-exponent-of-integer-multiplication-on-tapes-November-24-2026/build/uniformity.tex)

The corollary source `uniformity.tex` has SHA-256
`01abe9c06b665cc3dab92ed7c26851eac9695e7cabe7ff6c3a39757b4d3a871b`.
The multiplication lower-bound proof is in `lower.tex` at the same revision,
with SHA-256
`d15df31d1f91eaca9b00539b5a5fc33cb26563bd98aa9f3737791c8593269c20`.
[Lower-bound proof](https://github.com/openai/math/blob/92b516ef8e2abf66c3db7aa31438d3010bc7956f/preprints/The-logarithmic-exponent-of-integer-multiplication-on-tapes-November-24-2026/build/lower.tex#L344-L363)

The offline replay reads no external source bytes.
The selected record and
historical card are pinned in [SOURCES.json](SOURCES.json). [TASK.json](TASK.json)
records the scope change.

This package was produced by Nick Petalas. Apache-2.0.
