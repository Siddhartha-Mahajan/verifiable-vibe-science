# Scoring Metrics (Conway's 99-Graph)

Metric version 1 (frozen 22 Dec 2026) as implemented in [`verifier/verify.py`](verifier/verify.py).

For a 99-vertex simple undirected graph with adjacency matrix $A \in \{0, 1\}^{99 \times 99}$ and $C = A^2$:
- Degree residual on each vertex $i \in \{0, \dots, 98\}$: $d_i = \deg(i) - 14$.
- Pair residual on each unordered pair $i < j$ ($4{,}851$ pairs):
  $$e_{ij} = C_{ij} - t_{ij}, \qquad t_{ij} = \begin{cases} 1 & \text{if } A_{ij} = 1, \\ 2 & \text{if } A_{ij} = 0. \end{cases}$$

Only **14-regular** graphs ($d_i = 0$ for all $i$, i.e. `693` edges) are eligible for the Pareto frontier and leaderboard.

---

## Core Metrics

1. **`CAISc` (higher is better, max `4950`):**
   Number of satisfied constraints out of $99 + \binom{99}{2} = 4{,}950$:
   $$\mathrm{CAISc} = \#\{i : d_i = 0\} + \#\{i < j : e_{ij} = 0\}, \qquad B = 4950 - \mathrm{CAISc}.$$
   Used by our [CAISc 2026 Verifiable Problems benchmark](https://caisc2026.github.io/verifiable-problems/?problem=conways-99-graph) (and Thakkar & Severini, [`arXiv:2608.11211`](https://arxiv.org/abs/2608.11211)). Optimizing `CAISc` alone tends to push large errors onto a few pairs while zeroing out many others.

2. **`L1` (Bouchet distance; lower is better, min `0`):**
   $$L_1 = \sum_{i < j} |e_{ij}| + \sum_i |d_i|.$$
   Linearly penalizes error magnitude across all pairs.

3. **`L2SQ` (exact spectral distance; lower is better, min `0`):**
   $$L_2^2 = \sum_{i < j} e_{ij}^2 + \sum_i d_i^2.$$
   For any 14-regular graph, `verify.py` asserts the exact Frobenius / spectral identity:
   $$2 L_2^2 = \|A^2 + A - 12 I - 2 J\|_F^2 = \sum_{i=2}^{99} \bigl((\lambda_i - 3)(\lambda_i + 4)\bigr)^2,$$
   where $\lambda_2, \dots, \lambda_{99}$ are the 98 eigenvalues orthogonal to $\mathbf{1}$. Thus $L_2^2 = 0$ if and only if $\mathrm{spec}(A) = \{14^1, 3^{54}, (-4)^{44}\}$, i.e. $A$ is an exact $\mathrm{srg}(99, 14, 1, 2)$.

4. **Primary combined objective — `SCORE` (lower is better, min `0`):**
   $$\mathrm{SCORE} = B + L_1 + L_2^2.$$
   Per pair, an error of magnitude $|e| = 0, 1, 2, 3, 4$ costs $0, 3, 7, 13, 21$ respectively. Unlike linear combinations with a small $L_2^2$ weight (such as $B + L_1 + 0.1 L_2^2$, where two $|e|=1$ errors cost `4.2` while one $|e|=2$ error costs `3.4`), `SCORE` is strictly convex in $|e|$ and resists error-piling.

---

## Reported Structural Invariants (Not Scored)

- **`eig_gt3`:** Number of eigenvalues strictly exceeding $3 + 10^{-7}$ (1 in a true Conway 99-graph: only $\lambda_1 = 14$, with 54 eigenvalues sitting exactly at $3$). Reported only, since it is discontinuous at a true solution.
- **`perfect_nbhd` (`pn`):** Number of vertices $v$ whose 14-vertex neighborhood induces exactly $7 K_2$ (7 disjoint edges, matching $\lambda = 1$ locally). Target: `99`.
- **`lam_ok` / `mu_ok`:** Exact count of adjacent pairs with $C_{ij} = 1$ (out of `693`) and non-adjacent pairs with $C_{ij} = 2$ (out of `4158`).
- **`triangles` (`tri`):** $\mathrm{tr}(A^3)/6$. Target: `231`.
- **`max_abs_err` (`max|e|`):** $\max_{i<j} |e_{ij}|$.
- **`iso_hash`:** SHA-256 of the `pynauty` canonical certificate, providing exact graph-isomorphism deduplication.
