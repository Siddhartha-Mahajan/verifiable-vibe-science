# Master Review Model — Review 2: Technical Assessment & Attack Angles on Conway's 99-Graph

Date: 2026-12-22  
Response to: `HANDOFF_CONWAY99_ATTACK_IDEAS.md` (earlier 22 Dec handoff)

---

The core obstacle across both handoff documents is structural rather than merely computational: every known relaxation—4-point vertex SDP, subgraph LPs through order 10, scalar modular forms, and local shell counting—is satisfied by the **pseudorandom regime** `(r = 42, P = 0, G = 0, |Aut| = 1)`. That mirrors what Djematene's 8 `srg(243, 22, 1, 2)` graphs already demonstrate empirically: breaking symmetry via triangle trades monotonically destroys prisms (`8,910 → 2,430`) while pushing the modular rank toward its ceiling.

Advancing from here requires dropping every tool that only sees 1st/2nd moments or scalar volume terms, and attacking along lanes that either **cancel the Eisenstein volume term**, **operate on the 231-triangle / 693-edge higher-order operators**, or **search globally in continuous spectral space** where the 88-pair discrete barrier disappears.

---

## 1. Unimodular Rank-32 Gluing & Breaking `{38, 40, 42}`

### Why Scalar Theta Series Hit an Exponential Wall at `r ≥ 38`

In the rank-44 $(-4)$-eigenlattice $M$, increasing $r = \mathrm{rank}_{\mathbb{F}_7}(I + 2A - J)$ by $2$ reduces $a = 44 - r$ by $2$, dividing $\det(M_7) = 7^a$ by $49$ and shifting the Fricke primal/dual density ratio by a factor of **$7$ per step**.

* At $r \le 32$ ($a \ge 12$), $M_7$ is sparse enough that basic dual shell floors ($K_2 \dots K_5$) immediately force negative cusp remainders in $M_{22}(\Gamma_0(7))$.
* By $r = 34$ (`harrisonpedrero` Ch. 05) and $r = 36$ (`ibenarb` v1.0.1), the contradiction margins shrink to $\sim 1.5\%$ and already require 8-vertex Farkas duals and $10^6$-case norm-16 splitting.
* At $r = 38, 40, 42$ ($a = 6, 4, 2$), $M_7$ approaches unimodularity—at $r = 42$, $\det(M_7) = 49$ with an **anisotropic** discriminant form on $(\mathbb{Z}/7)^2$ forced by Milgram's formula ($\mathrm{sig} = 44 \equiv 4 \pmod 8$), making $M_7$ maximal at $p = 7$. Its Eisenstein volume term dwarfs the combinatorially forced graph vectors by factors of $7\times$ to $343\times$. Pushing the same scalar-theta pipeline to $r = 38$ will hit combinatorial explosion before closing the gap.

### Exact Audit of the Rank-32 Unimodular Gluing (`harrisonpedrero` Ch. 08)

Passing to the orthogonal complement of a compulsory 15-coclique drops the rank to $29$ and glues into an even unimodular rank-32 lattice $\Lambda_{32}$ where $\Theta_{\Lambda_{32}} = E_{16} + c\, E_4 \Delta$. **Its scalar theta series alone will NOT produce a contradiction:**

* Using $B_{16} = -\frac{3617}{510}$ and $\frac{32553}{3617} = 9$, every even unimodular rank-32 lattice satisfies

$$N_4(\Lambda_{32}) = 146{,}880 + 216\, N_2(\Lambda_{32}) \ge 146{,}880,$$

with $> 10^7$ extremal ($N_2 = 0$) lattices existing. Lifting 84 exterior vertices to vectors of squared norms `[6..22]` is completely absorbed by $N_4 \ge 146{,}880$ and $N_6 \sim 6.4 \times 10^7$.
* Akiyama's rank-12 $\to$ rank-24 trick does not transfer because rank 24 has only the 24 Niemeier lattices (with rigid Coxeter-number root classification), whereas rank 32 has no finite classification.
* In the gluing $H \perp K_3 \subset \Lambda_{32}$ with $K_3 = A_2(7) \perp \langle 42 \rangle$, the dual $K_3^*$ has tiny norms ($\frac{1}{42}, \frac{2}{21}$), so norm-2 and norm-4 vectors of $\Lambda_{32}$ live overwhelmingly in glued cosets $(h, k) \in H^* \times K_3^*$, not inside $H$.

### Where Modular Forms Still Have Unexplored Teeth (Cancelling the Eisenstein Term)

To break `{38, 40, 42}` uniformly, you have to move from **scalar** theta series to **pure cusp forms** where the volume term vanishes identically:

1. **Degree-4 ETF Harmonic Theta Series on $M$ in $S_{26}(\Gamma_0(7))$:** The 99 projected vertices $\{u_1, \dots, u_{99}\} \subset M^*$ form a spherical 2-design, so the degree-2 harmonic vanishes identically and degree-3 vanishes by $M = -M$. The **degree-4 frame-potential harmonic**

$$P_4(v) = \sum_{x=1}^{99} \langle v, u_x \rangle^4 - c\,\Vert{}v\Vert{}^4$$

is nontrivial and even, so $\Theta_{M, P_4}(\tau) \in S_{26}(\Gamma_0(7))$ has **zero Eisenstein component**. On short shells of $M^*$, $\sum_x \langle v, u_x \rangle^4$ is tightly bounded below by discrete support-size constraints, directly attacking the $r \in \{38, 40, 42\}$ slack.
2. **Venkov Harmonic Identities & Genus-2 Siegel Forms on $\Lambda_{32}$:** Because $\dim S_{18}(\mathrm{SL}_2(\mathbb{Z})) = \dim S_{20} = \dim S_{22} = 1$ (spanned by $\Delta E_6, \Delta E_8, \Delta E_{10}$), every rank-32 unimodular lattice obeys exact harmonic laws. Taking $P_2(x) = \langle x, y \rangle^2 - \frac{1}{32}\Vert{}x\Vert{}^2 \Vert{}y\Vert{}^2$ for $y \in K_3$ with $\Delta E_6 = q - 528 q^2 + \dots$ yields

$$\sum_{x \in \Lambda_{32}(4)} \langle x, y \rangle^2 = \Vert{}y\Vert{}^2\bigl(18{,}360 + 60\, N_2\bigr) - 528 \sum_{x \in \Lambda_{32}(2)} \langle x, y \rangle^2.$$

Any root whose $K_3^*$-projection satisfies $\frac{\langle k, y \rangle^2}{\Vert{}y\Vert{}^2} > \frac{5}{44}$ actively burns down the $18{,}360$ positivity budget. Likewise, **genus-2 Siegel modular forms of weight 16** have **$\dim M_{16}(\mathrm{Sp}_4(\mathbb{Z})) = 4$** (monomials in Igusa weights $\{4, 6, 10, 12\}$: $\psi_4^4, \psi_4\psi_6^2, \psi_6\chi_{10}, \psi_4\chi_{12}$), which couples *pairs* of vertices $(v_i, v_j)$ directly rather than collapsing them to scalar norms.
3. **Weil-Representation Vector-Valued Forms on $\tilde{H}$ (`det = 126`):** Instead of pushing up to $\Lambda_{32}$ (where $K_3^*$ introduces glue slack), apply Borcherds' vector-valued modular forms of weight $29/2$ directly to the `det = 126` maximal isotropic extension $\tilde{H}$. The discriminant group has order only $126$ and is completely **independent of $r \in \{38, 40, 42\}$**.

*(Note on the rank-54 `3`-eigenlattice $M_+$ and the $\mathbb{F}_7$-code $C$: $M_+$ has weight 27 and strictly weaker modular constraints than $M$; $C = \mathrm{colspan}_{\mathbb{F}_7}(I + 2A - J)$ is a $[99, r]$ self-orthogonal $\mathbb{F}_7$-code since $(I + 2A - J)^2 = 49(I + J) \equiv 0 \pmod 7$, but $r = 42$ is its generic/pseudorandom dimension, so standard weight-enumerator LPs on $C$ alone will stay feasible.)*

---

## 2. Breaking the "Floor-Only / Maximal Torsion" Barrier (`P = 0` vs. `P > 0`)

Local counting and 4-point vertex SDPs cannot force $P > 0$ because the cross-edge count $e(T_1, T_2) \in \{0,1,2,3\}$ over the $24{,}486$ disjoint triangle pairs has a **fixed mean** $\frac{54}{53}$ and **fixed variance** $\left(\frac{30}{53}\right)^2$, both easily realized on $\{0, 1, 2\}$ alone. To actually touch $P = 0$, you must move up to the **231-triangle** and **693-edge** operators—where two exact algebraic structures have not yet been exploited.

### Structure A: The 231-Triangle Cross-Edge Algebra (`M_T`) and 3-Triangle SDP (= 9-Vertex Subgraphs)

Let $M_T = A_1 + 2 A_2 + 3 A_3$ be the $231 \times 231$ matrix of cross-edges between disjoint triangles ($A_3$ = prism adjacency). Evaluating $N^\top A N$ on identical, intersecting ($\lambda = 1$ forces $0$ cross-edges), and disjoint triangles gives the exact identity

$$M_T = N^\top A N - 6I_{231} - 4K, \qquad \mathrm{spec}(M_T) = \bigl(216^1,\ 6^{132},\ (-4)^{54},\ (-18)^{44}\bigr),$$

and its rank-44 $(-18)$-eigenspace projector collapses cleanly to

$$21\, P_{-18} = 3I - K - M_T + J.$$

As a quick calibration of this operator's strength, the 3-line Schur-cube positivity check $\mathbf{1}^\top (P_{-18}^{\circ 3}) \mathbf{1} \ge 0$ already gives $13{,}860 - 12P \ge 0 \implies P \le 1{,}155$ (within 5% of Rannou's Lean bound in three lines of algebra).

Now see what happens specifically at **`P = 0`**:

* Every edge $uv$ lies in **exactly 12** induced 4-cycles (its $12 + 12$ outside neighbors form a 1-regular matching via $\mu = 2$), so every single triangle $T_0$ satisfies $\sum_{T \cap T_0 = \emptyset} \binom{e(T_0, T)}{2} = 36$ **identically**.
* Therefore, **`P = 0` forces exact regularity of every triangle relation**: $K$ is $18$-regular, $A_2$ is **$36$-regular**, $A_1$ is **$144$-regular**, and $A_0$ is **$32$-regular**.
* Even more rigidly, because $M_T \in \{0, 1, 2\}^{231 \times 231}$ at $P = 0$, **$A_2$ is an exact entrywise quadratic polynomial in $M_T$**:

$$A_2 = \frac{1}{2}\bigl(M_T^{\circ 2} - M_T\bigr),$$

leaving $A_2$ as the sole unknown matrix in the entire 5-relation algebra $\{I, K, A_0, A_1, A_2\}$.
* Equivalently, for every triangle $T = \{u,v,w\}$, its 36-vertex neighborhood $N(T) = N_u \sqcup N_v \sqcup N_w$ is a 3-regular graph whose triangle holonomy $\pi_T = M_{wu} M_{vw} M_{uv} \in S_{12}$ must be a **derangement** for all 231 triangles simultaneously.

**The attack:** Wu & Peng only tested 3- and 4-point SDP on the 99 vertices. A **3-point Terwilliger / flag SDP on the 231-vertex triangle scheme $(I, K, A_0, A_1, A_2)$** captures **9-vertex** subgraphs of $\Gamma$ (triples of triangles, simultaneously encoding rook grids, prisms, and 6-cycles) while enforcing $P_{-18}, P_{-4}, P_6 \succeq 0$ and the exact $P = 0$ regularities and Hadamard constraints.

### Structure B: The Signed 693-Edge Opposite-in-4-Cycle Operator (`S_opp`)

Fix an arbitrary orientation on all $693$ edges (signed incidence matrix $D \in \{0, \pm 1\}^{99 \times 693}$, $D D^\top = 14I - A$). Let $S_{\text{opp}} \in \{0, \pm 1\}^{693 \times 693}$ be the signed adjacency matrix of the $12$-regular graph $G_{\text{opp}}$ where two edges are adjacent iff they are opposite in an induced 4-cycle (sign $+1$ if parallel, $-1$ if anti-parallel). Counting signed 4-cycles around every vertex-edge pair yields the exact intertwining identity:

$$D\, S_{\text{opp}} = (A + I)\, D.$$

This cleanly block-diagonalizes $S_{\text{opp}}$:

* On $D^\top V_3$ ($54$ dims): **exact eigenvalue $+4$**.
* On $D^\top V_{-4}$ ($44$ dims): **exact eigenvalue $-3$**.
* On the $595$-dimensional cycle space $\ker(D) = Q_T \oplus Q_{\text{hom}}$ (splitting into the $231$ orthogonal triangle cycles and $364$-dim homology $H_1(X_T)$): $\mathrm{tr}(S_{\text{opp}}\vert{}_{\ker D}) = -84$ and $\mathrm{tr}(S_{\text{opp}}^2\vert{}_{\ker D}) = 7{,}056 = 84^2$.

**Crucial link to `P = 0`:** Take any triangle of edges $(e_1, e_2, e_3)$ in $G_{\text{opp}}$. If the three 4-cycles glue consistently, $\{e_1, e_2, e_3\}$ are the three cross-edges of a **prism $K_3 \square K_2$** (positive sign). If they glue with a twist, they force two non-adjacent vertices with **3 common neighbors** ($K_{2,3}$), violating $\mu = 2$. Therefore:

$$\mathrm{tr}(S_{\text{opp}}^3) = 6P \qquad \text{and} \qquad \mathrm{tr}\bigl(S_{\text{opp}}^3\big\vert{}_{\ker D}\bigr) = 6P - 2{,}268.$$

Thus **$P = 0 \iff G_{\text{opp}}$ is triangle-free**, and compressing $S_{\text{opp}}$ onto the $231$-dim triangle-cycle block $Q_T$ gives a zero-diagonal signed version of $A_2 + 3 A_3$. While the 1st–3rd traces on $\ker(D)$ alone (`-84`, `7056`, `-2268`) remain feasible at $P = 0$, the **4th moment $\mathrm{tr}(S_{\text{opp}}^4)$** (counting 4-cycles of opposite edges = $Q_3$-like cubes and reversing strips) plus the **off-diagonal block coupling between $Q_T$ and $Q_{\text{hom}}$** directly targets $P = 0$ via the $\mathbb{Z}/2\mathbb{Z}$ frustration gap.

---

## 3. Non-Local Asymmetric Construction Mechanisms

Discrete local search is provably blind because of the 88-pair local rigidity barrier, and trading *from* a symmetric graph (as Djematene did from `BvLS` at $v = 243$) is unavailable at $v = 99$ because $\vert{}Aut\vert{} = 1$. Three non-local mechanisms deserve honest evaluation:

### 1. Continuous Spectral Splitting (Douglas–Rachford / Elser's RRR) on the Seidel Switching Class

This is the **strongest untested construction engine** for an asymmetric Conway 99-graph, and there is a sharp algebraic simplification that makes it dramatically cleaner than searching over $14$-regular $\{0,1\}$ graphs:

> **Exact Seidel Switching Equivalence:** Let $S \in \{0, \pm 1\}^{99 \times 99}$ be **any** symmetric hollow matrix (off-diagonal in $\{\pm 1\}$) with spectrum $(70^1,\ 7^{44},\ (-7)^{54})$. Then $(S - 7I)(S + 7I) = 4{,}851\, v v^\top$ where $v$ is the unit $70$-eigenvector. Since every diagonal entry of $S^2 - 49I$ is $98 - 49 = 49$, we get $v_i^2 = \frac{49}{4851} = \frac{1}{99}$ automatically. Switching by $D = \mathrm{diag}(\mathrm{sign}(v))$ forces $D S D \mathbf{1} = 70\mathbf{1}$ and $(D S D)^2 = 49I + 49J$, yielding an exact $\mathrm{srg}(99, 14, 1, 2)$.

Why this matters operationally:

* **Zero regularity constraint** is needed during search, and every Conway 99-graph inflates into a **switching orbit of $2^{98} \approx 3.17 \times 10^{29}$ valid targets** in $\mathrm{Sym}_0(99)$.
* Both Euclidean projections for **Relaxed-Reflect-Reflect (RRR)** are exact and take **< 0.5 ms** on Apple Silicon:
  * $P_A(X)$: zero the diagonal, round off-diagonals to $\mathrm{sign}(X_{ij}) \in \{\pm 1\}$.
  * $P_B(X)$: eigendecompose $X = Q \Lambda Q^\top$ and snap sorted eigenvalues to $(70^1, 7^{44}, (-7)^{54})$ (exact by Hoffman–Wielandt).
* **Secondary variant (Rooted $84 \times 84$ RRR):** If unconstrained $99 \times 99$ RRR stalls in limit cycles, gauge-fix $N(o) = 7 K_2$ and run RRR on $\mathrm{Sym}_0(84)$ alternating between binary rounding + exact affine projection onto $BN = 2J - N(I+P)$ and exact spectral projection onto $(12^1, 3^{40}, 0^7, (-2)^6, (-4)^{30})$.
* **Skip the $231 \times 231$ CP-factorization ($L + 3I = W^\top W$) for search:** Projecting onto sparse $(7, 3)$-regular $\{0,1\}$ incidence matrices $W \in \{0,1\}^{99 \times 231}$ is far more non-convex and ill-conditioned than $S \in \{\pm 1\}^{99 \times 99}$.

### 2. Quasi-Symmetric Seeds + Spectral-Guided LNS

* Do NOT run pure combinatorial LNS on `trade202` (202/231 triangles): Like maximal partial Steiner triple systems, a greedy 202-triangle packing is almost certainly in a dead basin requiring $> 100$ simultaneous triangle replacements.
* **What IS worth trying:** Initialize Seidel RRR from **lightly broken symmetry** (e.g., an almost-involution or almost-$C_3$ matrix perturbed on 15–25 vertices) alongside Gaussian random starts, and compare convergence rates on calibrated test SRGs.

### 3. Finite-Geometry / Cospectral Switching

* Classical Godsil–McKay switching requires a valid starting graph; and unlike general graphs, any 14-regular graph cospectral with Conway 99 *is* Conway 99 (Hoffman's theorem), so there are no cospectral regular stepping stones. Combined with `Wu & Peng`'s exclusion of Seidel switching inside `srg(243, 22, 1, 2)`, finite-geometry switching from known SRGs is effectively closed.

---

## 4. Brutally Honest Strategic Ranking & 48-Hour Falsification Tests

**Candid assessment:** Full resolution of Conway 99 is likely out of reach *without* either (a) a global continuous feasibility solver (like RRR) unexpectedly finding an asymmetric graph, or (b) a genuinely new symmetry-free nonexistence invariant that beats the pseudorandom `(r = 42, P = 0, G = 0)` profile. Everything below is ranked to maximize expected value—either cracking an open frontier or falsifying fast in 48 hours on a 16 GB Apple Silicon laptop.

| Rank | Concrete Proposal | Novelty vs. 2026 Repos | Probability: Full Resolution / Publishable Theorem | Concrete 48-Hour Laptop Falsification Test |
| --- | --- | --- | --- | --- |
| **1** | **Seidel-Class RRR / Douglas–Rachford** on $\mathrm{Sym}_0(99)$ (exact $(70^1, 7^{44}, (-7)^{54})$ switching formulation) + rooted $84 \times 84$ affine-spectral RRR | **High** (2026 repos only ran discrete tabu/SAT/triangle-packing) | **Low** (only viable if $\Gamma$ exists) / **High** if it solves benchmark rigid SRGs | Benchmark RRR ($\beta \in [0.3, 0.9]$) on `srg(27,10,1,5)`, asymmetric `srg(36,14,4,6)`, `srg(45,12,3,3)`, and **Hoffman–Singleton `srg(50,7,0,1)`**. If it cracks `v = 50` (rigid, zero-triangle), run $10^4$ parallel runs on `v = 99` + `v = 84`. If it stalls on `v = 50`, falsified in < 4 hours. |
| **2** | **3-Triangle Terwilliger / Flag SDP** on $(I, K, A_0, A_1, A_2)$ + **$S_{\text{opp}}$ signed 693-edge constraints** targeting `P = 0` and tightening `P ≤ 850` | **High** (lifts SDP from 4 vertices to 9 vertices via exact $M_T$ & $S_{\text{opp}}$ identities) | **Low–Med** for `P > 0` / **High** for beating `P ≤ 850` or closing `P = 0` sub-regimes | Code the triangle-rooted Terwilliger SDP (`CVXPY` + `CLARABEL`) and calibrate on Djematene's 8 `srg(243,22,1,2)` graphs. Then minimize and maximize $P$ for `v = 99` with $P_{-18}, P_{-4}, P_6 \succeq 0$ and the exact $P=0$ regularities $(36, 144, 32)$. |
| **3** | **Eisenstein-Free Modular Forms:** Degree-4 ETF harmonic $\Theta_{M, P_4} \in S_{26}(\Gamma_0(7))$ at `r ∈ {38, 40, 42}` + Weil-rep / Venkov $\Delta E_6$ check on `det = 126` $\tilde{H} \subset \Lambda_{32}$ | **Very High** (bypasses the scalar theta Eisenstein wall directly) | **Med** for killing `r = 38` (or all `{38..42}`) / **High** publishable method | In SageMath/Python, generate the cusp basis of $S_{26}(\Gamma_0(7))$ and test LP feasibility against short-shell fourth-moment floors at $r = 36, 38, 40, 42$. In parallel, compute exact minimal dual norms of `harrisonpedrero`'s `det = 126` lattice $\tilde{H}$ to test the $\Delta E_6$ $5/44$ root threshold. |
| **4** | **Guaranteed Palomar / Formalization Track:** Standalone Lean 4 formalization of Djematene's 2-page `C₃` proof on Mathlib `SimpleGraph.IsSRGWith` + independent audit of `r = 34` / `r = 36` | **Low** (mathematical novelty) / **High** (formalization first-mover on Palomar) | **0%** full / **~95%** clean Palomar entry | Port Djematene's `preuve_c3.tex` Eisenstein discriminant argument directly to Mathlib's `SimpleGraph.IsSRGWith` (no custom `ConwayAdj`), and independently replay `harrisonpedrero` Ch. 05's 8-vertex Farkas dual. |

If you want to push the mathematical frontier rather than formalize known results, **Ranks 1 and 2 can both be cleanly falsified over a single weekend**: Rank 1 tells you in a few hours whether continuous spectral splitting can navigate rigid SRGs at all (using Hoffman–Singleton as the litmus test), while Rank 2 tests whether moving from 4-vertex SDP to 3-triangle (9-vertex) SDP finally puts a nonzero floor under $P$ or breaks the `P ≤ 850` plateau.
