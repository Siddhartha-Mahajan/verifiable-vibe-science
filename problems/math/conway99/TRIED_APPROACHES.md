# Tried Approaches (Near-Miss Search & Full-Problem Attacks)

Summary of every major method tried across December 2026, what worked, what hit a wall, and why.

---

## Part 1: Near-Miss Graph Search

### What Worked
1. **Orbit-compressed incremental search (`gsa.c`, `pt.c`, `pt_gls.c`, `pt_gls_l1.c`):**
   Evaluating rows of $A^2$ only for vertex-orbit representatives achieves $>10^6$ moves/s per core and crosses degree-2-switch barriers via temporary degree relaxation.
   - **Dynamic constraint-weighted parallel tempering (`pt_gls.c`, `pt_gls_l1.c`):** Adding GLS pair weights plus `delta-dev = 0` compound moves accelerated finding `g42b`'s `SCORE = 4,074` from `295s` (`pt.c`) and `105s` (`gsa.c`) down to `36.1s` (`pt_gls.c`) and **`0.6s`** (`pt_gls_l1.c`).
2. **Winning symmetry families:**
   - **`Z/3 × Z/12` triangle-frame family (`tri36` + sub-orbits `Z/3×Z/4`, `Z/3×Z/6`, `Z/3×Z/2`, `Z/6`):** Produced the all-time **`CAISc = 4,134 / 4,950`** record (`L1 = 1,368`, `SCORE = 4,836`) and 9 additional Pareto-frontier graphs bridging `CAISc = 3,885..4,082`.
   - **`Z/44` (`44+44+11`):** Produced the all-time minimum **Bouchet `L1 = 1,298`** (`CAISc = 3,839`, `L2SQ = 1,694`, `SCORE = 4,103`, `pn = 44`).
   - **`g42b` (order-42 signed permutation on 1 perfect vertex + 7 blades + 84 second neighbors):** Produced four non-isomorphic graphs tied at the best **`SCORE = 4,074`** and best spectral **`L2SQ = 1,428`**, spanning `eig>3 = 13` (`bd1b6cd34132`) to `pn = 57` (`05e1ca7c4472`).
   - **`Z/45` and `Z/3 × Z/3 × Z/6` (`27+27+27+18`):** Reached **`pn = 90/99`** (`Z/45`, `lam_ok = 684/693`) and **`pn = 81/99`, `lam_ok = 684/693`, `CAISc = 4,122`, `eig>3 = 17`** (`Z/3×Z/3×Z/6`, exact `L1_LB = 0` quotient matrix).

### What Hit a Wall (and Exact Local-Optimality Proofs)
- **Free-space 2-switch SA / ruin-recreate LNS (`lns.c`, `lns_gls_l1.c`, `pt_free_l1.c`):** Tops out near `CAISc ~ 3,100–3,200` from random starts; warm-started from `4,074`, `3,839`, or `4,134`, it never improves `SCORE` or `L1` (`g42b` unlocks 290 equal-`L1` plateau moves at `1,344`, while `z44_3839` at `1,298` is a strict local optimum).
- **Exact `1/2/3`-for-`1/2/3` orbit-swap proof (`swap23_g42b.c`):** Exhaustively tested all `12,203,030` moves of Hamming distance `<= 6` in the `g42b` orbit-variable space around each of the first three `SCORE = 4,074` `g42b` graphs (`36.6M` moves in 17s): all three are **strict local optima** in that orbit space.
- **Exact `Z/22` block-rewiring proof (`block_proof.py`):** Enumerated all `166,375` `Z/22`-invariant rewirings of the last 11 vertices of `z44_3839` (`L1 = 1,298`): `1,298` is the **unique minimum** (next best `1,540`).
- **CP-SAT exact optimization & LNS (`cplns_l1.py`, `cplns_l1_z22.py`):** Product-linearization lower bounds are too weak on global `g42b` (`lb = 504` vs `4,074` after 11 min) and `Z/44` (`lb = 396` vs `4,103`); `Z/22` LNS with up to 95 free variables took only equal-`L1` plateau steps at `1,298`.
- **Forcing 15 perfect vertices (exact rows for `0` and `N(0)`):** CP-SAT proved exact minima `SCORE = 5,082` (`g42b`, `g42a`) and `5,880` (`g84`), which is too rigid under symmetry.
- **Structural ansatz probes (`code/structure_probe/`):**
  - *11 disjoint `3×3` rook grids (`gridsa.c`):* Reduces to matching permutation matrices; SA reached `CAISc = 3,039`, no easier than free search (`3,061`).
  - *Hoffman-bound 22-coclique (`alpha22.py`, `design_cyclic.py`):* Outside vertices form a `2-(22,4,2)` design with no 3-point block intersections; cyclic designs exist in `<1s`, LP relaxation is fractional-feasible, CP-SAT `UNKNOWN` at 60s.

---

## Part 2: Full-Problem Attacks (Existence / Nonexistence of `srg(99, 14, 1, 2)`)

### 1. Exact Layer-Extension & Mod-7 Exhaustive Search (`code/exhaustive_search/`, `code/sdp_and_harmonic/structure/`)
Fixing a root triangle `T = {0,1,2}` and its 36 neighbors `N(T)` gives a 39-vertex closure `L` (a 3-regular balanced graph `S` on 36 vertices; ~`1.4 × 10^11` isomorphism classes overall) and 60 outer vertices `W`.
- **Native C Sunflower + incremental $\mathbb{F}_7$ solver (`ext_agy_v3.c`):**
  - Combines petal-local MRV Sunflower branching, 2nd-hop multi-center Sunflower, incremental $O(n^2)$ $\mathbb{F}_7$ RREF with 21-addition quadratic-form filtering, Schur-complement $G$-PSD pruning, and exact 44×44 Legendre square-determinant testing.
  - **Throughput:** `35k–186k nodes/s` on 8 threads (~6,000×–10,000× faster than the Python baseline).
  - **Positive controls (`validate_ext_v3.py`):** Passed **9/9** `srg(243, 22, 1, 2)` controls (`gamma3`, `gamma4`, `twin243` at `f12/f24/f60`) with the modular-rank rule switched ON at exact mod-3 rank (`90/81/86` → `SAT_VERIFIED` in `0.25–0.40s`), rejected `rank - 1` (`3/3 UNSAT`), `0` mismatches against brute-force $\mathbb{F}_7$ elimination across all `72,031` columns of `r01`, and `0` false kills across all `540` Sunflower centers / `2,964` true petals.
  - **Decisions:** Proved `q04` **unconditionally UNSAT** via the deleted-rook $K_3 \times K_3 - e$ lemma, and exhaustively proved both **`q04` (`51.3s`, `9.56M` nodes)** and **`r01` (`295.6s`, `35.86M` nodes)** **conditionally UNSAT at `r <= 38`**.
- **Why per-layer search hits a conservation wall (`r38_exact.py`, `residual.py`, `hermite.py`):**
  - Proved exact closure ranks for every layer $S$ with $c_0$ components: $\mathrm{rank}_{\mathbb{Q}}(G_L) = 37 - c_0$, $\mathrm{rank}_{\mathbb{Q}}(H_L) = 36$, and $\dim\ker_{\mathbb{F}_7}(Q_L) = 2 + \dim\ker_{\mathbb{F}_7}(3I - S)$.
  - On any rank-36 layer (`20/30` benchmark layers), every outer candidate column automatically lies in $\mathrm{col}_{\mathbb{F}_7}(Q_L)$ (the 3 root dependencies evaluate to $-14 \equiv 0 \pmod 7$). Rank grows only via a quadratic condition (`1/7` per new vertex); at `r = 38`, the first saturated state still leaves `52,709` survivors.
  - Unconditional `r <= 42` trees remain `10^10.7-10^13.5` nodes per layer across `1.4 × 10^11` layers, ruling out a pure per-layer census without a global obstruction at `r = 38, 40, 42`.

### 2. Triangle-Code SDPs at `P = 0` (`code/sdp_and_harmonic/triangle_sdp/`)
Tested the 231-triangle signed graph $Z = 2A_3 + A_2 - A_0$ ($\mathrm{spec}(Z) = (4^{187}, (-17)^{44})$), which at prism count $P = 0$ becomes a strict 3-distance spherical 2-design in $\mathbb{R}^{44}$ ($\cos\theta \in \{0, \pm 1/4\}$):
- **2-point Delsarte (`delsarte.py`):** Excludes only $P \ge 1{,}156$ (weaker than elementary $P \le 1{,}150$).
- **Bachoc–Vallentin 3-point SDP (`bvsolve.py`, `run99.py`, `ranges99.py`):** Feasible at $P = 0$ for degrees `6–14`; triple-count ranges saturate by degree `10`.
- **Refined 3-eigenspace SDP (`refined.py`, `refined_multi.py`):** Enforces exact per-pair identities ($LG=0$, $G^2=21G$, $EG=-12G$), exact point-star counts, and simultaneous Bachoc–Vallentin PSD blocks across **all three eigenspaces** of $N^\top N$ ($V_{-4}$ dim 44, $V_3$ dim 54, $\ker N$ dim 132). Positive-controlled on `twin243` (`1e-15` closed-form agreement, `t* = 1e-9`), yet **feasible for Conway 99 at `P = 0`** through degree `14–16` (`t* ~ 1e-9`).

### 3. Modular Forms: Harmonic Theta & `K ⊗ A_2` Siegel Pullback (`code/sdp_and_harmonic/harmonic/`, `review2_checks/`)
- **Harmonic theta series (`harmonic/review_test.py` + `1337isnot1337` third-party module):** Control `r = 32` is `UNSAT`. Degree `4–10` with all 4 frames (triangle, point, edge, non-edge; order `16` and `24`) is **`SAT` at `r = 38, 40, 42`**. Even imposing `y_1 = 0`, `P = 0`, and zero class-0 norm-4 vectors stays `SAT` at `r = 42` (all 538 extra norm-4 vectors sit in classes `±1`).
- **Tensor-product pullback `K ⊗ A_2` in `M_44(Gamma_0(21))^{+_3}` (`tensor_theta_basis.py`, `tensor_theta_lp.py`, `tensor_theta_joint.py`):** Built an exact rational 116-dim basis (`W_3 = +1` has dim `59`, verified on `22 × [2,1;1,4]`, Coxeter–Todd, and `A_6`). Exact `z3` rational LP:
  - Alone: `UNSAT` for `r <= 16`, **`SAT` from `r = 18` through `42`** (fails its own `r = 32` control; weaker than ordinary `M_22(Gamma_0(7))` which excludes `r <= 26`).
  - Coupled with ordinary `M_22(Gamma_0(7))` via exact links (`A_4 = 3 N_K(4)`, `B_n = 3 N_H(n)` for `n=14..20`): `UNSAT` at `r = 26`, **`SAT` for `r = 28..42`** (models verified exactly to `q^317`). Coupling adds zero rank.

### 4. Smooth Optimization on the Rooted Grassmannian `Gr(30, 70)` (`review2_checks/rooted_grassmann.py`, `rooted_variants.py`)
Pinning one vertex and its `7K_2` neighborhood reduces existence of an asymmetric `srg(99, 14, 1, 2)` equivalently to finding a zero of a smooth quartic $F(Y)$ on the 1,200-dim compact manifold $\mathrm{Gr}(30, 70)$ with exact spectrum and incidence everywhere.
- **Controls (L-BFGS / annealed Langevin / RRR):**
  - Petersen `Gr(1,3)`: `20 / 20` solved.
  - Hoffman–Singleton `Gr(14,35)` (~`10^20` solutions): `9 / 200` (L-BFGS), `8 / 180` (annealed), `0 / 40` (RRR).
  - Gewirtz `Gr(10,35)` (`2,520` solutions): `1 / 20,000` (L-BFGS), `0 / 300` (annealed), `0 / 20` (RRR).
  - `srg(243,22,1,2)` `Gr(88,198)` (exists!): `0 / 8`, trapped at `F = 224–226`.
- **Conway 99 `Gr(30,70)`:** `0 / 300`, trapped in a narrow band `F = 45.1–48.4`. Stopped because the method already fails on the `v = 243` positive control.
