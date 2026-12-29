# Master Review Model — Review 1: Technical Assessment & Attack Angles on Conway's 99-Graph

Date: 2026-12-22  
Response to: `HANDOFF_CONWAY99_ATTACK_IDEAS.md` (earlier 22 Dec handoff)

---

Here is a technical assessment of all four directions in your handoff, with exact calculations where they sharpen the picture and a brutal prioritization at the end.

---

## 1. Unimodular Lattices & Modular Forms: Can We Break $r \in \{38, 40, 42\}$ Uniformly?

### Why $r \le 36$ fell and why scalar theta series hit a brick wall at $r \in \{38, 40, 42\}$

In the rank-44 $(-4)$-eigenlattice $M$, $\det(M) = 9 \cdot 7^a$ with $a = 44 - r$. Under the Fricke involution $W_7$, $\Theta_M$ couples to $\Theta_{M^*}$ with a scaling factor of $7^{a/2}$.

* For $r \le 36$ ($a \ge 8$), $7^{a/2} \ge 2{,}401$ is large enough that the forced lower bounds on short dual vectors ($K_2, \dots, K_5$ in $M^*$) amplify into negative coefficients in the norm-16/18 shells of $M$.
* For $r \in \{38, 40, 42\}$ ($a \in \{6, 4, 2\}$), $7^{a/2}$ collapses to $\{343, 49, 7\}$. At $r = 42$, $\det(M) = 441 = 21^2$ is tiny for rank 44. By Minkowski–Siegel mass estimates, astronomical numbers of generic even rank-44 lattices with $\det = 441$ and $\min(M^*) \ge 2$ exist.

**Conclusion:** Any *scalar* theta-series test on $M$ alone is mathematically doomed at $r = 42$ (and likely $r = 40$). Scalar theta series treat $M$ as an anonymous lattice and forget the rigid 99-vector frame inside it.

### Exact analysis of `harrisonpedrero`'s rank-32 even unimodular embedding

For any even unimodular rank-32 lattice $\Lambda$, $M_{16}(\mathrm{SL}_2(\mathbb{Z})) = \langle E_4^4, E_4 \Delta \rangle$ is 2-dimensional, giving exact shell counts:

$$N_4(\Lambda) = 146{,}880 + 216\, N_2(\Lambda), \qquad N_6(\Lambda) = 64{,}757{,}760 - 3{,}348\, N_2(\Lambda).$$

* **Why scalar $\Theta_\Lambda$ and Akiyama's rank-12 $\to$ 24 trick do NOT directly port:** Akiyama's `srg(266, 45, 0, 9)` proof succeeded because rank 24 has only **24 Niemeier lattices**, allowing exhaustive elimination against 24 explicit root systems. In rank 32, King (2003) proved there are $> 1.16 \times 10^9$ *rootless* even unimodular lattices alone. Furthermore, in the $\det = 6{,}174$ embedding $H \perp K_3 \subset \Lambda$ (where $K_3 = A_2(7) \perp \langle 42 \rangle$), the 84 lifted exterior vertices sit at squared norms $[6..22]$ — a negligible drop inside $N_6(\Lambda) \approx 6.47 \times 10^7$. In the $\det = 126$ maximal-isotropic extension, you lose integrality of the 84 lifted points altogether.
* **Where the genuine rank-independent leverage in rank 32 DOES live:**
Unlike $\Gamma_0(7)$ at weight 22 ($\dim M_{22} = 15$), the cusp-form spaces for $\mathrm{SL}_2(\mathbb{Z})$ at weights $18, 20, 22$ are all **1-dimensional**:

$$\dim S_{18}(\mathrm{SL}_2(\mathbb{Z})) = \dim S_{20}(\mathrm{SL}_2(\mathbb{Z})) = \dim S_{22}(\mathrm{SL}_2(\mathbb{Z})) = 1.$$

By Venkov's theorem, for *every* spherical harmonic $P_k$ of degree $k \in \{2, 4, 6\}$, the shell moments of $\Lambda$ are linearly locked to the root system $\Lambda_2$ alone:

$$\sum_{x \in \Lambda_{2m}} P_k(x) = c_{k,m} \sum_{r \in \Lambda_2} P_k(r),$$

where $c_{k,m}$ is the $q^m$-coefficient of the unique normalized cusp form in $S_{16+k}$. (If $N_2(\Lambda) = 0$, every shell $\Lambda_{2m}$ is an exact **spherical 7-design** in $\mathbb{R}^{32}$.)
Evaluating $P_k$ as zonal harmonics along explicit vectors $u \in K_3 = A_2(7) \perp \langle 42 \rangle$ constrains the distribution of projections of $\Lambda_4$ and $\Lambda_6$ onto $K_3$ **independently of $r$**. The right target is not the 84 vectors in $\Lambda_6..\Lambda_{22}$, but the **norm-2 and norm-4 vectors of $\Lambda$ with nonzero $K_3$-projection**, which correspond to short vectors in $H^*$ paired with glue cosets in $K_3^*/K_3 \cong \mathbb{Z}/2 \oplus (\mathbb{Z}/3)^2 \oplus (\mathbb{Z}/7)^3$.

### Graph-directed harmonic theta series in rank 44 and the neglected rank-54 lattice $M_3$

1. **Harmonic theta series along graph-structured directions in $M$:** The scaled projector onto the $(-4)$-eigenspace is $63 P_{-4} = 27I - 9A + J$ (diagonal $28$, edge $-8$, non-edge $+1$). Its 99 vectors form an exact **spherical 2-design** in $\mathbb{R}^{44}$ ($\sum_j \langle x_i, x_j \rangle = 0$, $\sum_j \langle x_i, x_j \rangle^2 = 1{,}764 = \frac{99}{44} \cdot 28^2$), though not a 3-design ($\sum_j \langle x_i, x_j \rangle^3 = 14{,}868$). Taking a degree-2 or degree-4 zonal harmonic $P_k(v)$ along a vertex $x_i$, a triangle sum $t_T = x_a + x_b + x_c$, or a 15-coclique sum $s_C$ produces a cusp form $\Theta_{M, P_k} \in S_{22+k}(\Gamma_0(7))$. This directly couples the combinatorial graph to the theta series — breaking the "anonymous lattice" blindness that killed scalar tests at $r \ge 38$.
2. **Coupling $M_{-4}$ with the rank-54 $3$-eigenlattice $M_3$:** The $3$-eigenspace projector is $77 P_3 = 44I + 11A - 2J$ (diagonal $42$, edge $+9$, non-edge $-2$). Notice the primes:
* Mod $11$: $77 P_3 \equiv 9J \pmod{11}$ (rank 1).
* Mod $7$: $77 P_3 \equiv 2(I + 2A - J) = -2S \pmod 7$ — the **exact same $\mathbb{F}_7$-rank $r$** as $M_{-4}$!
Because $M_{-4} \perp M_3 \subset \mathbb{Z}^{99} \cap \mathbf{1}^\perp$ are glued across $7$, a coupled (shadow/genus-2) constraint on the pair $(M_{-4}, M_3)$ accesses arithmetic at both $p = 7$ and $p = 11$ that single-lattice scalar tests miss.

---

## 2. Breaking the "Floor-Only / Maximal Torsion" Barrier (Killing $P = 0$ or Forcing $P > 0$)

### Why local/SDP/flag methods are structurally blind to $P = 0$

The profile $(P = 0, G = 0, r = 42)$ is the **pseudorandom ideal** for a locally linear 14-regular graph with $\mu = 2$:

* Avoiding prisms ($K_3 \square K_2$) and rook grids ($K_3 \square K_3$) makes local neighborhoods *more* tree-like, so local subgraph LPs and 3/4-point SDPs effortlessly admit fractional count witnesses at $P = 0$.
* Over $\mathbb{F}_7$, the Seidel matrix $S = J - I - 2A$ satisfies $S^2 = 49(I + J) \equiv 0 \pmod 7$, so $\mathrm{im}_{\mathbb{F}_7}(S)$ is a self-orthogonal code. A generic self-orthogonal matrix has *maximal* rank ($r = 42$); lower rank is a degeneracy.

To kill $P = 0$, you need a **global integrality or rigidity obstruction** that tightens *specifically* when $P = 0$.

### Three genuinely new mechanisms that tighten at $P = 0$

#### A. The exact two-eigenvalue signed graph $Z = A_2 - A_\emptyset$ on 231 triangles (Sharpest New Angle)

Let $N$ be the $99 \times 231$ point–triangle incidence matrix ($NN^\top = 7I + A$). Consider the $231 \times 231$ matrix

$$Z = N^\top A N - 3 N^\top N + 4I - J = (N^\top N)^2 - 10 N^\top N + 4I - J.$$

Evaluating $Z$ entrywise on pairs of triangles $(T, T')$ gives:

* $Z_{T,T} = 0$ and $Z_{T,T'} = 0$ if $\vert{}T \cap T'\vert{} = 1$,
* $Z_{T,T'} = e(T, T') - 1$ if $T \cap T' = \emptyset$, so **$Z = 2A_3 + A_2 - A_\emptyset$**.

Because $N^\top N$ has spectrum $(21^1, 10^{54}, 3^{44}, 0^{132})$, **$Z$ always has exactly TWO eigenvalues**:

$$\mathrm{spec}(Z) = \bigl((+4)^{187},\ (-17)^{44}\bigr), \qquad Z^2 + 13Z - 68I = 0.$$

Furthermore, counting 4-cycles across the 3 edges of any fixed triangle $T$ gives the **pointwise** identities for every triangle $T$:

$$N_2(T) + 3P(T) = 36, \qquad N_1(T) = 144 + 3P(T), \qquad N_0(T) = 32 - P(T).$$

Now set **$P = 0$** ($A_3 = 0$). Everything snaps into extreme rigidity:

1. **$Z = A_2 - A_\emptyset$ is a strictly $\{0, +1, -1\}$ regular signed graph** (every triangle has exactly $36$ positive edges and $32$ negative edges) satisfying $(Z^2)_{T,T'} = -13 Z_{T,T'}$ for all $T \ne T'$, and $\mathrm{tr}(Z^3)/6 = -34{,}034$ (an enormous excess of negative triangles `(-,-,-)` and `(+,+,-)` over positive ones).
2. **A strict 3-distance spherical 2-design in $\mathbb{R}^{44}$:** The matrix $4I - Z = 21 P_{44}$ is the Gram matrix of the 231 triangle vectors $t_T \in \mathbb{R}^{44}$ of squared norm $4$, with inner products $\langle t_T, t_{T'} \rangle \in \{-1, 0, +1\}$ ($\cos\theta \in \{0, \pm 1/4\}$). When $P > 0$, prisms introduce $-2$ inner products ($120^\circ$ pairs, $\Vert{}t_T + t_{T'}\Vert{}^2 = 4$). When $P = 0$, **all $120^\circ$ pairs vanish**, jumping the minimum pairwise sum/difference norm $\Vert{}t_T \pm t_{T'}\Vert{}^2$ from $4$ to $6$.
3. **$\mathbb{F}_2$-idempotent projection:** Reducing $Z^2 + 13Z - 68I = 0$ mod 2 gives $B^2 = B$ over $\mathbb{F}_2$ for $B = A_2 + A_\emptyset \pmod 2$ (a 68-regular symmetric hollow idempotent of $\mathbb{F}_2$-rank $\le 44$).

**Attack:** Run a **3-point spherical/Terwilliger SDP** directly on the 231-point spherical 2-design $\{t_T / 2\} \subset S^{43}$ with forbidden angle $-1/2$ (i.e., inner products strictly in $\{0, \pm 1/4\}$, exact valencies $(36, 32, 162)$, and the exact $\mathrm{tr}(Z^3) = -204{,}204$ constraint). Because `Wu & Peng`'s 4-point SDP operated on the 99 vertices (where $P$ is a free parameter), tightening the 231-vector triangle code specifically at $P = 0$ is an untested constraint space.

#### B. Self-orthogonal $[99, r]_7$ code weight enumerators

Because $S = J - I - 2A$ satisfies $S^2 = 49(I + J) \equiv 0 \pmod 7$ and $S\mathbf{1} \equiv 0 \pmod 7$, the column space $C = \mathrm{im}_{\mathbb{F}_7}(S)$ is a **self-orthogonal $[99, r]_7$ code** inside $\mathbf{1}^\perp$ generated by 99 weight-98 vectors with entries in $\{\pm 1\}$ whose pairwise inner products are fixed by $S^2 \equiv 0$. At $r = 42$, $C^\perp / C$ has dimension only $15$ ($14$ inside $\mathbf{1}^\perp$). Applying MacWilliams / shadow weight-enumerator LPs to $C$ (coupled with the 231 weight-3 triangle relations in $\mathbb{F}_7^{99}$) tests $r = 42$ directly from the coding side rather than the lattice side.

#### C. $\mathbb{F}_2$-cohomology / frustration of the 4-cycle complex

`harrisonpedrero` Ch. 04 proved no 4-cycle-consistent edge orientation exists — i.e., a specific $\mathbb{F}_2$-cocycle on the 2-complex (99 vertices, 693 edges, 231 triangles + 2,079 4-cycles) is non-trivial. Because a triangular prism is a 3-cycle of 4-cycles (a $C_4$-holonomy loop of length 3), bounding the minimum cocycle weight (frustration index) under the constraint that no 3-cycle of 4-cycles exists ($P = 0$) is a genuinely topological test distinct from local counting.

---

## 3. If Conway 99 Exists: Non-Local Asymmetric Construction Mechanisms

First, two sharp mathematical corrections/clarifications to avoid wasted effort:

1. **Equiangular lines in $\mathbb{R}^{45}$ are NOT a tight frame:** For $S = J - I - 2A$, $G = 7I + S$ has eigenvalues $(77^1, 14^{44}, 0^{54})$ — rank 45, angle $1/7$, two nonzero eigenvalues (an ETF of 99 lines in $\mathbb{R}^{45}$ would have angle $\sqrt{3/245} \ne 1/7$). However, this is **still a goldmine**: any symmetric hollow $\{\pm 1\}$ matrix $S$ with $\mathrm{spec}(S) = (70^1, 7^{44}, (-7)^{54})$ whose $70$-eigenvector is in $\{\pm 1\}^{99}$ switches directly into a `srg(99, 14, 1, 2)`.
2. **No non-regular cospectral mates exist:** Since $\sum \lambda_i^2 = 14^2 + 54(9) + 44(16) = 1{,}386 = 99 \cdot 14$, Hoffman's bound forces *every* graph with spectrum $(14^1, 3^{54}, (-4)^{44})$ to be 14-regular and hence already a `srg(99, 14, 1, 2)`. So Godsil–McKay switching cannot bridge from a non-regular cospectral mate to a solution; it only moves *between* solutions.

### Evaluating the candidate construction approaches

* **Best bet — Elser's RRR (Reflect–Reflect–Relax) on the `99 × 99` Seidel matrix $S$ (and `84 × 84` rooted $B$):**
Standard alternating projections, ADMM, and nuclear-norm minimization will stall in local minima (just like Petrescu's rank-32 graph). **Elser's RRR** ($x \leftarrow x + \beta \bigl(P_B(2 P_A(x) - x) - P_A(x)\bigr)$) is specifically designed to escape non-convex combinatorial traps and has a real track record on Hadamard/conference matrices and asymmetric SRGs.
  * **Formulation 1 (Best): `99 × 99` Seidel matrix $S$.**
    * $P_A$: round/project onto symmetric hollow $\{\pm 1\}$ matrices (optionally intersecting with the affine subspace $S\mathbf{1} = 70\mathbf{1}$).
    * $P_B$: exact spectral projection onto $\mathrm{spec}(S) = (70^1, 7^{44}, (-7)^{54})$ — one $99 \times 99$ symmetric eigendecomposition takes **< 0.2 ms** via Apple Accelerate (`dsyevd`).
  * **Formulation 2 (Runner-up): `84 × 84` rooted matrix $B$.**
    * $P_A$: symmetric hollow $\{0,1\}$ (or exact projection onto the affine subspace $BN = 2J - N(I+P)$ combined with $\{0,1\}$ rounding).
    * $P_B$: exact spectral projection onto $(12^1, 3^{40}, 0^7, (-2)^6, (-4)^{30})$.
  * **Skip:** The `231 × 231` CP-factorization $L + 3I = W^\top W$ is too high-dimensional and lacks a fast exact projection onto the completely positive cone.
* **Low expected value — Global SAT/LNS repair of `trade202` or `48 + 51` gluing:**
Because any 14-regular perturbation inside $\le 10$ vertices breaks $\ge 88$ pairs, `trade202` is almost certainly in a dead basin; reaching 231 triangles would require dismantling a large fraction of the 202 triangles, negating the value of the seed. Likewise, `v = 99 = 9 \cdot 11` lacks an ambient prime-power geometry like `AG(5, 3)` (which is why Djematene's trade deformations worked at `v = 243` and don't translate here).

---

## 4. Honest Strategic Ranking & 48-Hour Laptop Falsification Tests

**Brutal honesty check:** A complete resolution of Conway 99 is likely out of reach of incremental tightenings of 2026 methods. Both the nonexistence side ($r = 42$, $P = 0$) and the construction side ($\vert{}\mathrm{Aut}\vert{} = 1$, 88-pair rigidity) are sitting in the "genuinely hard" regime where standard relaxations are satisfied by pseudorandom ghosts. The smartest play is to run **fast, cheap falsification tests** on the few *qualitatively new* invariants above before investing heavy compute, while targeting **publishable intermediate theorems** (especially $P \ge 1$ or killing $r = 38$).

| Rank | Concrete Proposal | Novelty vs. 2026 Repos | Realistic Payoff | 48-Hour Falsification Test (16 GB Apple Silicon) |
| --- | --- | --- | --- | --- |
| **1** | **Kill $P = 0$ via the 231-vector signed graph $Z = A_2 - A_\emptyset$ & 3-distance spherical code** (`spec = (4^187, -17^44)`, angles strictly $\{0, \pm 1/4\}$) | **High** — shifts from 99-vertex local counts to the rigid 231-vector triangle code where $P=0$ forbids $-1/2$ inner products | **Medium-High** for a breakthrough intermediate theorem (**$P \ge 1$**, breaking the floor-only barrier) | Build a 3-point harmonic/Terwilliger SDP in Python (`cvxpy` + `CLARABEL` / `SCS` / `SDPA`) for a 231-point spherical 2-design in $\mathbb{R}^{44}$ with inner products $\{0, \pm 1/4\}$, valencies $(36, 32, 162)$, and $\mathrm{tr}(Z^3) = -204{,}204$. Check if the SDP is infeasible or forces a contradiction with $B^2 = B \pmod 2$. |
| **2** | **Graph-directed harmonic theta series in rank 44 ($S_{24}(\Gamma_0(7))$) + Venkov 7-design moments in rank 32 ($S_{18}, S_{20}, S_{22}$)** | **High** — breaks the anonymous-lattice barrier of scalar theta series | **Medium** for killing $r = 38$ (and possibly $40$); **Low-Medium** for $r = 42$ | In `SageMath`/Python, compute the cusp-form basis of $S_{24}(\Gamma_0(7))$ and evaluate zonal harmonics along $x_i$ and $t_T$ to see if they cut the feasible polytope at $r = 38, 40, 42$. In parallel, test the Venkov degree-2/4/6 equations on $\Lambda_4$ projected onto $K_3 = A_2(7) \perp \langle 42 \rangle$ for small $N_2(\Lambda)$. |
| **3** | **Elser's RRR on `99 × 99` Seidel matrix $S$ & `84 × 84` rooted $B$** | **Medium-High** — non-local spectral-combinatorial feasibility, avoids 2-switch traps | **Low** (lottery ticket for existence), **High** upside if Conway 99 exists | Write a ~150-line C++/Accelerate RRR solver. **Hard Gate (Hours 1–6):** Calibrate on Hoffman–Singleton (`srg(50,7,0,1)`) and asymmetric `srg(35,16,6,8)`. **Only if** it reliably solves both from random starts, run 10,000+ restarts on `99 × 99` Seidel and `84 × 84` rooted $B$ (Hours 6–48). |
| **4** | **Self-orthogonal $[99, r]_7$ code $C = \mathrm{im}_{\mathbb{F}_7}(S)$ MacWilliams/shadow LP + $(M_{-4}, M_3)$ coupling** | **Medium** — coding-theoretic dual of the lattice attack, brings in $p = 11$ | **Low-Medium** for eliminating $r = 42$ or $40$ | Set up the exact MacWilliams weight-enumerator LP for a self-orthogonal $[99, 42]_7$ code inside $\mathbf{1}^\perp$ with weight-98 $\{\pm 1\}$ generators and the 231 triangle weight-3 constraints; test feasibility in Python (`scipy.optimize.linprog` / `HiGHS`). |
| **5** | **Formal DRAT/LRAT + Lean 4 certification of $C_2$ nonexistence** (finishing `mizopl`'s remaining `2,381 / 3,580` `B_6` orbits) | **Low** (already computationally excluded by 4 teams) | **Guaranteed** publishable theorem (`|Aut(Γ)| = 1`) | — *(row truncated in pasted review)* |

### Recommended Immediate Move

Run **Rank 1 (the $P = 0$ two-eigenvalue 231-vector SDP)** and **Rank 3 Gate 1 (the 6-hour RRR calibration on Hoffman–Singleton and asymmetric `srg(35, 16, 6, 8)`)** in parallel over the next 48 hours. Both have crisp pass/fail signals: if Rank 1 returns infeasible, you have a genuine breakthrough theorem ($P \ge 1$); if Rank 3 Gate 1 fails to find asymmetric `srg(35, 16, 6, 8)`, you cleanly kill the spectral-projection construction lane without burning compute.
