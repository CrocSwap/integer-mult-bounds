# A coding gap from the tape interchanger

**Theorem.** Fix $0<\varepsilon<1/2$ and $0\le\beta<1$. For every sufficiently large integer $M$, there is a connected simple bipartite graph on $M$ vertices with maximum degree three, girth at least $M^\beta$, and unit shared edge capacities. Its unicast sessions have distinct leaf terminals and unit demands. A causal linear code over one finite field, fixed for the chosen $\varepsilon$, achieves common rate one. The common fractional-routing rate is $O_{\varepsilon,\beta}((\log M)^{-1/2+\varepsilon})$.

For fixed $\beta$, choosing successively smaller fixed $\varepsilon$ on sufficiently large size ranges gives a single family with gap $\Omega((\log M)^{1/2-o(1)})$. The field can vary across those ranges. The result concerns common throughput. Edge capacities count one field symbol in total across both directions.

The starting point is Adler, Harvey, Jain, Kleinberg and Lehman's transposition reduction for oblivious I/O (Theorems 6.2 and 6.3). The construction below uses the November tape interchanger to produce a linear code. It retains the tape epochs as a quotient graph after splitting into scalar wires. That quotient is what gives the routing bound with distinct leaf terminals and unit capacities. [I/O reduction](https://people.csail.mit.edu/nickh/Publications/Capacity/Capacity-Soda.pdf) · [Discussion #2838](https://github.com/CrocSwap/integer-mult-bounds/discussions/2838)

## 1. Fix the interchange trace

Choose a rational $\alpha$ with $1/2<\alpha<1/2+\varepsilon$, and let $N=2^u$. Use the interchange theorem with both address fields of width $u$ and the three spectator ranges of length one. The trace transposes an $N$-by-$N$ input in
$$
T=O_\alpha(N^2(1+\log N)^\alpha)
$$
steps. We use the following properties of the construction in the proof of that theorem. [Interchange on fixed tapes, pinned November 24 source](https://github.com/openai/math/blob/92b516ef8e2abf66c3db7aa31438d3010bc7956f/preprints/The-logarithmic-exponent-of-integer-multiplication-on-tapes-November-24-2026/build/interchange.tex)

- The proof fixes the radix, the finite template and a finite scalar extension $K$ of $\mathbb F_p$ before choosing the input dimensions. The array entries can be represented as single symbols of a fixed data alphabet. Scratch used for control can be kept on separate tracks.
- The head movements and the choice of each data operation depend on the dimensions, address counters and precomputed instructions. The base cases, modular address changes, parameter checks, returns and padding use these same quantities. The spectral cases and the exceptional row sets depend on the *address* sign pattern of the swaps. The scalar operations may therefore use fixed head motions even when a data symbol is zero. Markers for scans, ends and scratch extents can be on control tracks. No extent need be inferred from a payload value.
- At each such operation, the copies, clears, sums, differences, scalings and finite matrices are $K$-linear. In the spectral repair, the check matrices and their inverses are determined by the exceptional positions. The discrepancy and its reconstruction are linear in the array entries. Binary input symbols can be injected into $K$ as $0,1$. The same sequence of linear data operations gives the transpose on every standard basis vector, so it gives the transpose on all of $K^{N^2}$. [Simultaneous spectral repair and its swap specialization](https://github.com/openai/math/blob/92b516ef8e2abf66c3db7aa31438d3010bc7956f/preprints/The-logarithmic-exponent-of-finite-Fourier-transforms-November-24-2026/build/repair.tex)

Use dedicated input and output tapes with row-major input and column-major output each starting at a block boundary. Fixed scans to copy between these tapes and the working intervals, if needed, take $O(N^2)$ extra time. They also make every input and output block occur in the trace. For a fixed $N$, head positions, transition times and coefficients are known to the graph constructor. At a step the data action acts on the scanned cells and a fixed number of finite-field registers. Address arithmetic is part of the fixed control trace. It carries no session data.

## 2. Count distances on the epoch graph

Suppose the trace has $\tau$ tape heads. Partition each tape into blocks of $N$ cells and partition time into $q=\lceil T/N\rceil$ epochs of at most $N$ steps. At the start of an epoch, a head lies in one block. It can reach only that block and its immediate neighbors during the epoch. Call those three blocks its neighborhood.

The coarse graph has one vertex for each epoch, one vertex $A_i$ for each input row, and one vertex $B_j$ for each output column. Put an edge between successive epochs. For each block put an edge between consecutive epochs whose neighborhoods contain the block. Join $A_i$ to the first appearance of its input block and $B_j$ to the last appearance of its output block. An epoch receives and sends at most one bundle per neighborhood block, including the corresponding first or last terminal attachment. It also has at most two epoch neighbors from time order. Hence the degree of the underlying simple coarse graph is at most $D=6\tau+2$. The first and last block attachments are counted in the two bundle directions. This is the tape paper's block history construction with a single predetermined trace. [Epochs and block histories](https://github.com/openai/math/blob/92b516ef8e2abf66c3db7aa31438d3010bc7956f/preprints/The-logarithmic-exponent-of-integer-multiplication-on-tapes-November-24-2026/build/lower.tex)

Let $d_{ij}$ be the coarse distance from $A_i$ to $B_j$. A ball of radius $r$ contains at most $(D+1)^r$ vertices, by counting walks with a stay option. Choose
$$
r=\big\lfloor\log_{D+1}(N/2)\big\rfloor .
$$
For each $i$, at least $N/2$ of the distinct column vertices have distance at least $r+1$. Thus
$$
\sum_{i,j}d_{ij}\;\ge\;\tfrac12 N^2(r+1)\;=\;\Omega_\alpha(N^2\log N).
$$

## 3. Build the scalar graph and code

Expand each epoch to a circuit over $K$. Incoming block bundles have one independent wire per cell. The epoch updates the scanned cells and data registers step by step. Connect each read to the current value of that cell, and connect the final cell value to the outgoing lane. A cell that is untouched within the epoch passes along its lane. This includes a cell in a block that occurs in an epoch neighborhood without any actual visit. The state between adjacent epochs holds only a fixed number of data registers. Control state and head positions are known separately.

Each vertex inside an epoch is assigned to that epoch. Add a distinct input vertex $s_{ij}$ for cell $(i,j)$, assigned to $A_i$, and a distinct output vertex $t_{ij}$ for its destination, assigned to $B_j$. Attach them as leaves to the corresponding first and last block lanes. A zero initial work cell can be supplied locally. There is one edge per scalar wire between successive neighborhoods, including all untouched lanes. Each wire therefore stays in one coarse vertex or joins neighbors in the coarse graph. Joining a cell directly to its next actual read could skip an epoch that carries its block. The untouched lanes are what preserve the projection.

The circuit is acyclic and each step has fixed arity. Replace each multi-input linear update by scalar multiplications and two-input additions. Split outgoing branches with binary copy gates, with the copy vertices assigned to the original producer's coarse vertex. Keep every terminal as a separate leaf. This yields maximum undirected degree three, with unit capacity per wire. Subdividing any parallel wires with separate copy vertices makes the graph simple and keeps the coarse projection. A subdivision vertex can use the producer's assignment. The cost is
$$
O_\alpha(T+qN+N^2)=O_\alpha(T+N^2)
$$
vertices and edges. There are $O_\alpha(1)$ gate and wire operations per tape step and $O_\alpha(N)$ block lanes per epoch. Copy vertices are charged to the wires they split.

Use the circuit orientation on this undirected graph. Send each scalar once in its forward direction, with local linear operations evaluated in topological order. This gives a common coding rate of one for the $N^2$ sessions $(s_{ij},t_{ij})$. The cut at any source leaf also bounds the common rate above by one, since the other messages are independent and its only incident edge has unit capacity. The graph and the code use the shared-capacity model. [Causality and throughput definitions](https://arxiv.org/abs/2610.10108v1)

Any undirected fine-graph path for session $(i,j)$ projects to a coarse walk from $A_i$ to $B_j$. Removing stays leaves a walk no longer than the original path. Therefore each unit of that commodity consumes at least $d_{ij}$ units of total fine-edge capacity, even with fractional splitting. If $E$ is the number of fine edges, the common routing rate $\lambda$ satisfies
$$
\lambda\sum_{i,j}d_{ij}\le E,
\qquad
\lambda=O_\alpha((1+\log N)^{\alpha-1}).
$$
The distance estimate uses no complexity hypothesis.

## 4. Hit every graph size with the claimed girth

Remove isolated nonterminal vertices. Each session has both terminals in one connected component, since its decoded symbol depends on its source. Join the components by bridges in a chain. In each component subdivide an edge twice to provide distinct vertices for its bridge attachments. The attachment vertices then have degree at most three, and the original terminals remain leaves. Known zeros suffice on the bridges. For routing, every path between two vertices in the same original component that uses a bridge must repeat a vertex. Path decomposition allows all such detours to be removed, so adding the bridges does not raise the common routing rate. The extra graph size is $O(E)$.

Replacing each edge by a path of the same even length preserves the routing rate, since path flows can be extended and contracted with the same loads. The code forwards one symbol along each replacement path, so the common coding rate stays one. The graph becomes bipartite and every cycle grows by the path length. This is the same subdivision operation used by Zhang, Li and Li for large girth. [Subdivision construction](https://arxiv.org/abs/2610.09367v1)

Given $M$, choose $N$ as the largest power of two at most $M^{(1-\beta)/3}$ and take the even replacement length $2\lceil M^\beta/2\rceil$. The resulting graph has size
$$
O_{\alpha,\beta}(M^\beta N^2(1+\log N)^\alpha)
=O_{\alpha,\beta}(M^{(2+\beta)/3}(1+\log M)^\alpha)=o(M).
$$
Attach a pendant path to a degree-two subdivision vertex to reach exactly $M$ vertices. This preserves both rate bounds, all leaf terminals and girth at least $M^\beta$. Since $\log N=\Theta_\beta(\log M)$, the routing bound implies the theorem.

For the vanishing loss, take $\varepsilon_j=1/(j+2)$. For each $j$ eventually its gap lower bound exceeds $(\log M)^{1/2-2\varepsilon_j}$, with its fixed positive constant absorbed. Choose increasing size thresholds and use the $j$-th construction between its threshold and the next one.

## Attempts on the main target

1. The multiplication route uses the programmable shift argument of Afshani, Freksen, Kamma and Larsen and the gap calculation in Discussion #2838. Applying it directly requires a payload-independent multiplication trace. The written record-arithmetic bill invokes a general multiplication routine for $O(\log n)$-bit products. Replacing it by fixed-width Toom–3 would put that arithmetic below the logarithmic half-power, since $\log_3 5<3/2$, but this still leaves the obligation to certify the complete fixed trace. Hardwiring a shift at the start of an adaptive trace does not give the common topology needed for their averaging argument. [Programmable shift reduction](https://arxiv.org/abs/1902.10935) · [Integer multiplication trace](https://github.com/openai/math/blob/92b516ef8e2abf66c3db7aa31438d3010bc7956f/preprints/The-logarithmic-exponent-of-integer-multiplication-on-tapes-November-24-2026/build/integers.tex)
2. The direct transpose already has message-independent movement and only linear payload operations. The row and column pairing supplies all $N^2$ demands in one trace. The scalar refinement preserves their coarse distances and settles the claimed coding gap without a multiplication trace.
