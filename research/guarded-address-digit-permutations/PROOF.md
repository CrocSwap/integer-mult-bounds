# Permuting whole address digits with guarded rotations

## Statement

Let a lexicographic stream contain one record of $R$ bits at every binary address of width $A$. Assume $R=\Theta(A)$ with fixed comparison constants. The address contains $N\ge 2$ consecutive fields of $K\ge 1$ bits each. The other address bits and all within-record positions must keep their order. Put $V=2^A R$ and $M=NK$.

Suppose interchanging any two equal-width binary address fields of width $u$, with arbitrary prefix, intervening and suffix ranges, takes $O(VJ(u))$ steps and $O(V)$ visited cells on fixed tapes. Here $J\ge 1$ is nondecreasing. Then an explicitly specified permutation of the $N$ fields takes

$$
O\left(VJ(M)\left(1+\frac{\log_2(A+2)}K\right)\right)
$$

steps and $O(V)$ visited cells on fixed tapes. The machine works on every payload and uses all borrowed address values as supplied. The asymptotic constants may depend on the interchanger, record-width comparisons and finite alphabet. The permutation description is a list of $N$ field indices.

The November 24 tape paper supplies $J(u)=u^\rho$ for every fixed $\rho>1/2$. When $K=\Omega(\log A)$ the bound is $O_\rho(VM^\rho)$. The paper's generic bit-position schedule uses a logarithmic number of passes. The September chunk interchanger can also be used with its own exponent $\tau$. [November interchange theorem](https://github.com/openai/math/blob/92b516ef8e2abf66c3db7aa31438d3010bc7956f/preprints/The-logarithmic-exponent-of-integer-multiplication-on-tapes-November-24-2026/build/interchange.tex) · [November position permutations](https://github.com/openai/math/blob/92b516ef8e2abf66c3db7aa31438d3010bc7956f/preprints/The-logarithmic-exponent-of-integer-multiplication-on-tapes-November-24-2026/build/permutations.tex) · [September chunk swap](https://github.com/openai/math/blob/1581d4cbdd69a0faf34b2089614fe2a814316a6a/preprints/Integer-multiplication-below-n-log-n-September-23-2026/build/sections/04-swap.tex)

## Five rotations for disjoint digit additions

Use three complete binary banks $X,Y,Z$ of the same width $L$. Number their bit positions from the least significant end. Write $B=2^K$ and $H=2^r$, where $r\ge 1$ will be chosen below. A batch has $s$ disjoint segments of $K+2r$ bits in $Y$, and $s$ disjoint $r$-bit segments in $Z$. For a segment starting at bit $p$ in $Y$, write its value as $u+Bg$, where $0\le u<B$ is the target digit and $0\le g<H^2$ is its guard. Write $0\le w<H$ for its assigned segment in $Z$, starting at bit $q$. The wanted map $D$ adds $a\in[0,B)$ to $u$ modulo $B$ and preserves everything else. The offset is the value of a named source digit of $X$ or its negative modulo $B$. Each segment can have its own source and sign.

Execute these five rotations on the complete words. Each sum is over all segments. A rotation reads the current values in the other banks, then takes its result modulo $2^L$.

| Rotation | Update |
| --- | --- |
| 1 | $Y\gets Y+\sum a2^p$ |
| 2 | $Z\gets Z+\sum [u<a]2^q$ |
| 3 | $Y\gets Y-\sum B w2^p$ |
| 4 | $Z\gets Z-\sum [u<a]2^q$ |
| 5 | $Y\gets Y+\sum B w2^p$ |

Call the resulting permutation $S$. Each row is invertible by reversing its sign because its offset depends only on banks it leaves intact. This holds for every address, including addresses where a carry reaches another segment.

Call an address good if every $Y$ guard satisfies $H\le g\le H^2-2$, and every $Z$ segment satisfies $w\le H-2$. On a good address the first row replaces $u$ by $u'=(u+a)\bmod B$ and $g$ by $g+c$, where $c=[u'<a]$. The second row replaces $w$ by $w+c\le H-1$. The third row changes the guard to $g+c-(w+c)=g-w$, which lies in $[0,H^2)$, and leaves $u'$ fixed. The fourth row reads the same carry indicator and restores $w$. The fifth restores $g$.

Those range bounds prove inductively that each row stays inside every segment's own interval. The proposed new segment values all lie in their declared ranges. Assembling those values with the untouched slots gives the whole-word result of the signed sum. Thus neither a carry nor a borrow propagates into another segment on good addresses. We have $S=D$ there, and $D$ preserves the good set.

## Ordering controls and repairing exceptional addresses

The ordered-shift scan splits each target fibre at its wrap point and concatenates the two pieces in rotated order. All controls for each row of the table can be placed before the target bank. Put the banks in order $X,Z,Y$, exchange $Y,Z$ after each of the first four rotations, then undo the initial ordering. This takes at most eight width-$L$ interchanges for the batch, including the initial and final reordering. Other ranges stay in their own slots. [Ordered-shift scan](https://github.com/openai/math/blob/1581d4cbdd69a0faf34b2089614fe2a814316a6a/preprints/Integer-multiplication-below-n-log-n-September-23-2026/build/sections/02-streams.tex)

A table of segment bounds and source positions has polynomial size in $A$. A fixed tape program can compute each row's offset in $O(A^c)$ steps for an absolute integer $c$, by scanning that table, locating each named subword by sequential scans, comparing digits where required and summing the shifted integers. The same bound, after enlarging $c$, covers inverse simulation of all five rotations, evaluation of $D$, and address-rank computation. These computations use a constant number of marked work regions of polynomial length. Set $r=(c+5)\lceil\log_2(A+2)\rceil$. A nonempty batch has $L\ge K+2r$, so each prefix preceding the target owns at least $2^L$ records. That pays for offset preparation at the prefix. Splitting, copying, rewinding and merging the two runs then cost $O(V)$ per rotation apart from the interchanges.

Let $\mathcal E$ be the exceptional set, the complement of the good addresses. Both $S$ and $D$ carry $\mathcal E$ to itself because they agree on the good set and are bijections. Its fraction among all addresses is bounded by

$$
\frac{|\mathcal E|}{2^A} \le s\bigl(2/H+1/H^2\bigr).
$$

A target guard fails at $H+1$ of its $H^2$ values, and a helper segment fails at one of its $H$ values. The bound uses a union bound over the full independent address ranges and holds for every assignment of $X$.

After the fifth rotation and return to the original bank order, scan the address counter and an aligned mask to recognize exceptional slots. Testing whether a guard is too low or maximal amounts to testing whether its upper $r$ bits are all zero or all its $2r$ bits are one. The helper test uses the all-ones test on $r$ bits. Scanning a mask and an address, then returning both heads, costs $O(A)$ per record and is absorbed by $R=\Theta(A)$. Extract exceptional payloads. Tag the payload currently at address $x$ with $D(S^{-1}(x))$, sort by tag with $A$ stable binary radix passes and merge the results into the exceptional slots in order. All other records pass through. This gives the exact permutation $D$.

The tag computations and sorter cost $O(|\mathcal E|(A^c+A(R+A)))$, apart from linear-volume scanning and merging. Since $s\le A$ and $H\ge(A+2)^{c+5}$, that sum is $O(V)$. This uses the exceptional-record repair of the November bulk XOR construction. The five rotations and complete-digit carry correction above replace the bit flip inside its guarded pass. [November guarded pass and repair](https://github.com/openai/math/blob/92b516ef8e2abf66c3db7aa31438d3010bc7956f/preprints/The-logarithmic-exponent-of-integer-multiplication-on-tapes-November-24-2026/build/permutations.tex)

The binary-rotation batch in [#8118](https://github.com/CrocSwap/integer-mult-bounds/pull/8118) uses two rotations and separates the data and guard bits with the generic bit-position permutation. In this construction each guard stays next to its data digit. The five rotations only require exchanges of entire banks, which avoids the generic bit-position cost for this layout.

## Using a fixed number of banks

Split the $N$ fields into three consecutive banks of $m=\lfloor N/3\rfloor$ fields and at most two leftover fields. The case $m=0$ costs at most one ordinary exchange. Inside a bank, $L=mK$. Suppose each of a selected set of target digits in one bank must add or subtract a named digit in a different bank. The third bank is available as $Z$.

For a target digit at offset $jK$, the segment fits if $(j+1)K+2r\le L$. Partition the fitting indices $j$ by their residues modulo $h=1+\lceil2r/K\rceil$. Segments in a class are disjoint, so $s(K+2r)\le L$ and the $s$ helper segments fit in $Z$. Apply the guarded and repaired pass to each nonempty class. The other target digits are among the highest $\min(m,h-1)$ fields. Put the donor bank before the target bank, apply an individual ordered addition to each such digit and restore the bank order. Each individual addition reads only its $K$-bit donor and costs $O(V)$. The number of classes and individual additions is $O(1+\log(A+2)/K)$. One complete directed batch therefore costs $O(VJ(M)(1+\log(A+2)/K))$.

## From additions to arbitrary field permutations

For one ordered matched pair of digit values $u,v$, the three additions modulo $B$,

$$
u\gets u+v,\qquad v\gets v-u,\qquad u\gets u+v,
$$

give the signed exchange $T(u,v)=(v,-u)$. Its inverse uses the inverse additions in reverse order. The cross-bank pairs of a matching are split by bank pair, with one directed batch for each step of the three-addition word. For pairs $i,j$ inside one bank, borrow distinct temporary digits $t$ in a different bank, one per pair. Perform $T_{i,t}$, then $T_{j,t}$, then $T_{i,t}^{-1}$, simultaneously for the assigned pairs at each step. On a triple $(u,v,z)$ the endpoint is $(v,-u,z)$. The bank of $t$ has enough digits because at most $\lfloor m/2\rfloor$ pairs are internal to one bank. Each temporary digit returns its arbitrary initial value. At most three cross-bank bundles and three bundles of this three-crossing construction suffice for a matching. Pairs touching leftover fields can use individual pure interchanges, at most two per matching.

On a permutation cycle, number the fields modulo its length and use the involutions $i\mapsto-i$ and $i\mapsto1-i$ in chronological order. Their product is the required cycle. Each involution is a disjoint matching with any fixed points omitted. Implementing their signed exchanges yields the intended permutation with a known set of output signs. Negate any signed leftover fields individually. Pair the remaining negative positions and apply their signed matching twice. The identity $T^2(u,v)=(-u,-v)$ fixes both signs, including for pairs within one bank under the construction above. If one unpaired negative digit remains, negate it individually. These individual negations take $O(V)$ each by the fixed unit scaling $-1\bmod B$ in the September ordered-shift lemma. [Ordered shifts and scalings](https://github.com/openai/math/blob/1581d4cbdd69a0faf34b2089614fe2a814316a6a/preprints/Integer-multiplication-below-n-log-n-September-23-2026/build/sections/02-streams.tex)

The description of the cycles, matchings, signs and guards takes only polynomial $A$ work, absorbed by $V$. The number of directed batches is bounded by an absolute constant. Each batch uses a fixed number of stream tapes and calls the interchanger sequentially. All ordinary scanners, sort buffers, tags and small descriptors fit in a fixed number of marked $O(V)$ regions. The interchanger's work tapes can use an origin track and a touched-cell track to clear their used intervals and rehome after each call in $O(V)$ steps. Reusing these origins bounds distinct visited cells over the entire calculation. This proves the statement.

## The inflated address transpose

Use the theorem after the prefix extraction of the September transform layout. If there are $D$ axes and $q$ surviving fields per axis, take $N=Dq$ and send field $iq+j$ to $jD+i$ for $0\le i<D$, $0\le j<q$. This applies whatever payload the polynomial suffix carries. The prefix and the internal order of each field are preserved. In the regime $K=\Omega(\log A)$, the new procedure with the September interchanger uses $O(V(NK)^\tau)$ steps. The original separate-exchange schedule pays $O(VNK^\tau)$. The ratio of these upper-bound expressions is $N^{\tau-1}$. Discussion #2009 proves a charged lower bound for its own alphabet. The new procedure adds ordered rotations and sparse tagged record repair, so the charge theorem still applies to its original alphabet. [September layout](https://github.com/openai/math/blob/1581d4cbdd69a0faf34b2089614fe2a814316a6a/preprints/Integer-multiplication-below-n-log-n-September-23-2026/build/sections/06-transforms.tex) · [McGluut's layout obstruction and open question](https://github.com/CrocSwap/integer-mult-bounds/discussions/2009)
