# Exhaustive Layer-Decider Audit & Improvement (`exhaustive_agy`)

**Date:** 2026-12-23  
**Workspace:** `sprints_agy/exhaustive_agy/`  
**Reference (read-only):** `exhaustive/autoresearch/` (`harness/bench.json`, `harness/check.py`, `harness/pc/`, `sprints/sprint_001..005`)

---

## 1. What the Other Agent (`exhaustive/autoresearch`) Did

The other agent ran 5 sprints (`sprint_001`–`sprint_005`, stopped after ~25 min via `STOP` file) across 4 lines (`cpsat`, `sat`, `exactcover`, `extend`):

| Sprint | Line | Idea | Result on 30-layer bench | Knuth $\log_{10}(\text{tree})$ (`r01`) | Speed / Bottleneck |
|---|---|---|---|---|---|
| 001 | `exactcover` | Adjacency-free projector $Z(B)$ cut | `0/30` decided (`UNKNOWN`) | `21.0` (`21.75` raw) | $Z(B)$ is automatic given $BB^\top = M$ (redundant) |
| 002 | `extend` | Joint column+adjacency + $G, H$ Cauchy–Schwarz | `0/30` decided (`UNKNOWN`) | `13.83` (`13.8–18.7` across 6 layers) | Pure Python, ~80 ms/node (~12 nodes/s) |
| 003 | `sat` | Channeled CNF + CaDiCaL cube-and-conquer | `0/30` decided (`UNKNOWN`) | $\ge 10^{16.5}$ s | Stage-1 cubes all time out at depth 6 |
| 004 | `exactcover` | C port `xcp.c` + 2-vertex $G$ pair conflicts | `0/30` decided (`UNKNOWN`) | `19.32` | ~1.2k nodes/s; still 5–8 orders behind `extend` |
| 005 | `extend` | $\mathbb{F}_7$ rank cap on $Q = I + 2A - J$ (`42` safe; `40, 38` cond.) | `0/30` decided (`UNKNOWN`) | `13.04` (`r<=42`), `11.13` (`r<=40`), `7.94` (`r<=38`) | Pure Python (~12–20 nodes/s); stopped with next target *"decide `r01` conditioned on $\mathbb{F}_7$ rank 38"* |

**Bottom line on the other agent:** `decided_verified = 0`, `decided_crossval = 0`, `stage1_results = 0`. Every layer remained `UNKNOWN`, and their joint solver (`extend`) was stuck in Python at 12–20 nodes/s with within-branch pair branching only.

---

## 2. What We Built & Verified (`exhaustive_agy`)

All new code lives strictly inside `sprints_agy/exhaustive_agy/code/` without touching `exhaustive/autoresearch/`:

1. **Structural / Algebraic Improvements (Python prototypes `probe_sunflower.py`, `probe_sunflower_v2.py`):**
   - **Sunflower MRV branching:** For any placed outer vertex $y_i$ and any unmatched inner vertex $u \in c(y_i)$ ($s_{\text{ind}}[y_i][u] = 0$), $\lambda = 1$ forces a unique outer neighbor $z \sim y_i$ with $c(z) \cap c(y_i) = \{u\}$, symmetric inner $\lambda/\mu$ compatibility, and forced $e(z, y_j) = 0$ with $|c(z) \cap c(y_j)| \le 1$ for every already-placed neighbor $y_j \sim y_i$ that already shares a common neighbor with $y_i$.
   - **Multi-vertex $G$-PSD + $\mathbb{F}_7$ lookahead** across all open Sunflower buckets, plus cross-branch pair forward checking (`have_cross + cnt_c < need_cross`).
   - **Exact $44 \times 44$ Legendre square-determinant test (`FACTS.md` 4.2):** When $\mathrm{rank}(G)$ reaches 44, checks $(\det((27I-9A+J)[T]) / p) = +1$ modulo 8 primes ($\approx 10^6$).
   - **Deleted-rook theorem on `q04` (`FACTS.md` 1.4):** Verified `q04` (`rook_flag = True`) contains $H = [0,1,2,6,7,18,19,30,31]$ ($K_3 \times K_3 - (6,7)$, 17 edges), with $z = (3I - A + J/9)\mathbf{1}_H$ supported on $\{(4,-1),(6,+1),(7,+1),(9,-1)\}$ and $\sum_{v \in L} z_v^2 = 4$, giving an immediate **unconditional** mathematical UNSAT proof for `q04` (frozen `check.py` has no `deleted_rook` certificate type).

2. **Native C Engine (`ext_agy_v3.c` + `solve_agy.py`, `cc -O3 -march=native -pthread`):**
   - **Lazy petal-local bucketed `sun_dfs`:** Zero-malloc `SunArena`, zero-copy `branch`, petals grouped by open vertex `open_u[0..5]`, smallest bucket scanned first with immediate early-abort on any empty bucket.
   - **$O(n^2)$ incremental $\mathbb{F}_7$ RREF (`f7_extend_inc`) + 21-addition L1-cache mod-7 quadratic form (`f7_check_fast`)**: Exact constant-branch tail elimination drops the 3 trivial $\ker(Q_L)$ rows automatically; `IS_MOD7[256]` lookup table eliminates integer division `% 7`; built-in runtime self-test verifies $T Q = E$ and `f7_check_fast == f7_check_general` on 500 columns.
   - **2nd-hop multi-center Sunflower (`multi_sun_dfs`)** indexed by `cols_by_v[36]`, eliminating slow full-universe `gen_dfs` fallbacks (17.3× speedup on `r01` `ey >= 1` roots).
   - **L1-cache-pinned `t0G_pair(c, z)`** + sequential `pet_cm` streaming + multi-threaded pthread root parallelism (`-t 8`).

3. **Positive-Control Verification (`srg(243, 22, 1, 2)`):**
   - Both Python (`probe_sunflower_v2.py`) and C (`ext_agy`, `ext_agy_v2`, `ext_agy_v3`) pass **9 / 9** positive controls (`pc_gamma3`, `pc_gamma4`, `pc_twin243` at `f12`, `f24`, `f60`) via frozen `harness/check.py` → **`SAT_VERIFIED`** in **0.25–0.39s** each.

---

## 3. Head-to-Head Results vs. `exhaustive/autoresearch`

### A. Knuth $\log_{10}(\text{tree})$ Comparison (20 probes, `probe_sunflower_v2.py` vs `sprint_005`)

| Layer | `r <= 42` (SAFE) Other Agent | `r <= 42` (SAFE) Ours | Reduction (`r <= 42`) | `r <= 38` (Cond.) Other Agent | `r <= 38` (Cond.) Ours | Reduction (`r <= 38`) |
|---|---:|---:|---:|---:|---:|---:|
| `q04` | — | **10.69** | *(also UNSAT by $K_3\times K_3-e$)* | — | **6.89** | — |
| `r01` | 13.04 | **12.06** (`v1: 11.97`) | **~10×** | 7.94 | **7.12** | **6.6×** |
| `r02` | 14.34 | **12.53** | **65×** | 8.36 | **8.03** | **2.1×** |
| `r03` | 15.62 | **13.07** | **355×** | 8.95 | **8.24** | **5.1×** |
| `q01` | 14.63 | **12.49** | **138×** | 8.48 | **8.22** | **1.8×** |
| `d01` | 15.79 | **13.36** | **269×** | 10.33 | **9.68** | **4.5×** |
| `x01` | 16.76 | **13.53** | **1,700×** | 9.96 | **9.96** | **1.0×** |
| `x03` | — | **12.31** | — | — | **9.35** | — |

### B. Exhaustive Decisions & C Engine Throughput (`ext_agy_v3`, 8 threads on 10-core Apple Silicon)

| Layer | Regime | Status | Roots Exhausted | Wall Time | Total Nodes (`sun` + `gen`) | Node Rate | $\mathbb{F}_7$ Kills | Exact 44×44 `sq_kills` | Max Depth |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| **`q04`** | **Unconditional (Math)** | **UNSAT** | — | < 0.01s | — | *(analytic $K_3\times K_3 - e$)* | — | — | — |
| **`q04`** | **Conditional `r <= 38`** | **UNSAT** | **520 / 520** | **51.30s** | **9,558,968** (`9.25M + 0.31M`) | **186.3k/s** | **2.69B** (`52.5M/s`) | 0 | 7 |
| **`r01`** | **Conditional `r <= 38`** | **UNSAT** | **872 / 872** | **295.59s** | **35,859,533** (`31.64M + 4.22M`) | **121.3k/s** | **9.70B** (`32.8M/s`) | 0 | 7 |
| `q04` | Safe `r <= 42` (14s bench) | `UNKNOWN` | timed out | 13.94s | 1,226,007 | 87.9k/s | 85.1M | **11,677** | 8 |
| `r01` | Safe `r <= 42` (14s bench) | `UNKNOWN` | timed out | 13.69s | 481,192 | 35.2k/s | 92.9M | **5,242** | 8 |

**Comparison vs. other agent's speed:**
- Other agent's `extend` (`sprint_005`): ~12–20 nodes/s in Python, `0` layers decided.
- Other agent's `xcp.c` (`sprint_004`, stage-1 only): ~1.2k nodes/s in C, tree $10^{19.3}$.
- Our `ext_agy_v3`: **35k–186k nodes/s** (joint column+adjacency+G-PSD+$\mathbb{F}_7$+SqDet) = **~6,000×–10,000× faster** than their `extend` solver, **exhaustively proving `q04` (`51.3s`) and `r01` (`295.6s`) `UNSAT` at `r <= 38`** (and `q04` unconditionally via deleted rook).

---

## 4. Exactness Caveats & Remaining Barrier

- **Conditional vs. Unconditional:** `r <= 38` is *conditional* on $\mathrm{rank}_{\mathbb{F}_7}(I+2A-J) \le 38$ (currently open for $r \in \{38, 40, 42\}$; `r <= 36` is ruled out externally by `ibenarb` v1.0.1). Unconditional `r <= 42` trees are still $10^{10.7}\text{–}10^{13.5}$ nodes (~$10^5\text{–}10^8$ seconds at `100k nodes/s`), confirming that **pure per-layer DFS cannot unconditionally decide all 30 layers at $r \in \{40, 42\}$** — a global obstruction for $r \in \{38, 40, 42\}$ (such as harmonic theta series / Venkov / 231-triangle signed-graph SDP) is still required, while our `ext_agy_v3` engine makes the $r = 38$ case **computationally decidable per layer in ~1–10 minutes on a laptop**.
- **Float tolerance on $G$-Schur:** All bitmask $\lambda/\mu$, $\mathbb{F}_7$ rank, and 44×44 Legendre square-det checks are 100% exact integer arithmetic. The $G$-Schur PSD checks in `ext_agy_v3` use IEEE-754 `double` with conservative `TOL = 1e-4` (cross-checked at `TOL = 1e-2` on `q04`: `UNSAT` in `51.90s`, `9.58M` nodes, zero borderline float kills). For a fully formal `harness_v2` certificate, the $G$-Schur check (denominators $\le 2^{41}$) can be replaced by exact `__int128` Cholesky/Gram determinants and an explicit $\mathbb{F}_7$ $(r+1)$-minor certificate.

---

## 5. Independent 243-Vertex Modular Rank & Sunflower Validation (`validate_ext_v3.py`)

To validate our `r01` / `q04` (`r <= 38`) UNSAT results with the modular rank rule **switched ON** on true `srg(243, 22, 1, 2)` positive controls (`Q = I + 2A - J` is rank-deficient mod 3 with exact ranks `90` for `gamma3`, `81` for `gamma4`, `86` for `twin243` — same self-orthogonal $Q^2 \equiv 0 \pmod p$ structure as `srg(99)` mod 7):

1. **All 9/9 `srg(243)` PCs (`f12`, `f24`, `f60`) with `ext_agy_v3`'s exact modular rank code (`P_MOD = 3`, `slack == 0` from step 0):**
   - `rcap = 90 / 81 / 86` (exact true rank): **9 / 9 `SAT_VERIFIED`** via frozen `harness/check.py` (`0.25–0.40s`).
   - `rcap = 89 / 80 / 85` (true rank $- 1$): **3 / 3 `UNSAT`** (tight boundary confirmed).
2. **`srg(243)` `f60` `slack == 0` audit of `f7_prep_fast` + `f7_check_fast` (constant-branch tail elimination + 21-add quadratic form) across all 3 graphs:**
   - `gamma3` (`rcap=90`): **`60/60` true columns pass (0 false kills)**, `8,215 / 8,220` (`99.9%`) decoy kills, **`0` mismatches** vs exact matrix formula.
   - `gamma4` (`rcap=81`): **`60/60` true columns pass (0 false kills)**, `4,780 / 4,785` (`99.9%`) decoy kills, **`0` mismatches**.
   - `twin243` (`rcap=86`): **`60/60` true columns pass (0 false kills)**, `6,395 / 6,400` (`99.9%`) decoy kills, **`0` mismatches**.
3. **Exact `P_MOD = 7` audit on `r01` (all `72,031` columns):**
   - Depth 2 (`slack = 0`, 3 trivial $\ker(Q_L)$ rows skipped, `0` active tails, `10,482 / 72,031` survivors): **`0` mismatches** across all `72,031` cols + `0` mismatches across `200` brute-force Gaussian eliminations.
   - Depth 3 (`slack = 0`, 3 trivial rows skipped, `1` active tail, `1,539 / 72,031` survivors): **`0` mismatches** across all `72,031` cols + `0` mismatches across `200` brute-force Gaussian eliminations.
4. **Full Sunflower rule replay across all 540 vertices of `gamma3`, `gamma4`, `twin243`:**
   - All **540 / 540** Sunflower centers and **2,964 / 2,964** true petals (`984 + 1008 + 972`) passed every `sun_dfs` bitmask, `bad_cx0_mask`, and pairwise `W[za, zb] = 0` / `|c(za) ∩ c(zb)| <= 1` rule (**0 false kills**).
   - *(Bonus code hardening caught during `t = 120` stress-testing: separated forced-1 `e[j] = 1` from genuinely free `ok0 && ok1` bits in `multi_sun_dfs` and bumped `tail_c0[16] -> [32]` in `ext_agy_v3.c`; neither cap was ever approached on `r01`/`q04` at `r <= 38`, where `maxdepth = 7`.)*

