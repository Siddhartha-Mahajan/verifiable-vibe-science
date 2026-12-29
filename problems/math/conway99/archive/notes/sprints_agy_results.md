# sprints_agy Results (22 Dec 2026)

All runs kept completely separate from `autoresearch/`. Every metric verified with the frozen `autoresearch/verifier/verify.py check` (metric v1: `SCORE = B + L1 + L2SQ`, lower is better; `0` iff `srg(99,14,1,2)`).

## Headline findings
Set a **new all-time `CAISc` record (`4134 / 4950 = 83.52%`)** on `Z/3 x Z/12` (`sprint_agy_006_gls_long`), officially archived to `autoresearch/archive/`. Did **not** beat `autoresearch`'s global best `SCORE = 4074` (`g42b`) or `min L1 = 1298` (`z44_3839`). Summary of results:
1. **`tri36_fresh_C.edges` (`Z/3 x Z/12`, `core=1`, 600s GLS-PT):** **new all-time `CAISc = 4134 / 4950`** (`B = 816`, `L1 = 1368`, `L2SQ = 2652`, `SCORE = 4836`, `max|e| = 4`, `eig_gt3 = 23`, `triangles = 323`) — beats `z44_4070` (`4070`) by `+64`, public record (`3811`) by `+323`, and rook-minus-1 (`3888`) by `+246`, while beating `z44_4070` on `L1` (`1368` vs `1672`), `L2SQ` (`2652` vs `4862`), and `SCORE` (`4836` vs `7414`). Archived as `autoresearch/archive/graphs/S004836_C4134_L11368_L22652_c1920db3fd02.edges` (`sprint 906`).
2. **`tri36_fresh_S.edges` (`Z/3 x Z/12`, `core=1`, 600s GLS-PT):** `SCORE = 4782`, `CAISc = 3996`, `L1 = 1392`, `L2SQ = 2436` (on Pareto front; archived as `S004782_C3996_L11392_L22436_23c72547ebe3.edges`). Same family also reached `L2SQ = 1776` (`max|e| = 2`, `tri = 229`) in `tri36_fresh_L2.edges`.
3. **`g42c_nofix_S.edges` (`g42c_m3neg`, `core=1`):** new high **`perfect_nbhd = 57 / 99`** (previous best 44), `SCORE = 4578`, `max|e| = 2`, `eig_gt3 = 15`, `triangles = 189`, zero positive `lambda` errors (`e_lam: {-1: 126, 0: 567}`).
4. **`pt_gls.c` (Dynamic Constraint-Weighted PT):** rediscovered `4074` in `g42b` in **`36.1s`** (3x faster than `sprint_011`'s `105s`, 8x faster than `sprint_010`'s `295s`), and broke `tri36_gls` from `5322` down to `4782` / `CAISc = 4134`.
5. **`swap23_g42b.c`:** proved all three `4074` graphs in `g42b` are **strict Hamming-distance-6 local optima** across all `12,203,030` `1/2/3`-for-`1/2/3` orbit swaps each (`36.6M` moves in 17s).

## Verified table
| File | Group / Frame | SCORE | CAISc | B | L1 | L2SQ | max\|e\| | eig>3 | tri | 7K2 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `sprint_agy_006_gls_long/out/tri36_fresh_C.edges` | `Z/3 x Z/12` `core=1` (600s GLS-PT) | 4836 | **4134** | **816** | 1368 | 2652 | 4 | 23 | 323 | 0 |
| `sprint_agy_006_gls_long/out/tri36_fresh_S.edges` | `Z/3 x Z/12` `core=1` (600s GLS-PT) | 4782 | 3996 | 954 | 1392 | 2436 | 5 | 23 | 311 | 0 |
| `sprint_agy_006_gls_long/out/tri36_fresh_L2.edges` | `Z/3 x Z/12` `core=1` (600s GLS-PT) | 5088 | 3318 | 1632 | 1680 | 1776 | 2 | 25 | 229 | 0 |
| `sprint_agy_001_b7screen/out/g42c_nofix_S.edges` | `g42c_m3neg` `core=1` (PT) | 4578 | 3480 | 1470 | 1512 | 1596 | 2 | 15 | 189 | **57** |
| `sprint_agy_001_b7screen/out/g42c_deep_S.edges` | `g42c_m3neg` `fix.edges` (PT) | 4704 | 3438 | 1512 | 1554 | 1638 | 2 | 30 | 280 | 15 |
| `sprint_agy_001_b7screen/out/g42c_m3neg_S.edges` | `g42c_m3neg` `fix.edges` (45s PT) | 4830 | 3396 | 1554 | 1596 | 1680 | 2 | 21 | 133 | 15 |
| `sprint_agy_001_b7screen/out/g28_d7_neg_S.edges` | `g28_d7_neg` `fix.edges` (45s PT) | 5831 | 3305 | 1645 | 1862 | 2324 | 3 | 28 | 245 | 1 |
| `sprint_agy_005_gls/out/tri36_gls_nofix_S.edges` | `Z/3 x Z/12` `core=1` (GLS-PT) | 4782 | 3780 | 1170 | 1464 | 2148 | 4 | 22 | 311 | 0 |
| `sprint_agy_005_gls/out/tri36_gls_nofix_L1.edges` | `Z/3 x Z/12` `core=1` (GLS-PT) | 4812 | 3918 | 1032 | 1440 | 2340 | 3 | 22 | 311 | 0 |
| `sprint_agy_005_gls/out/tri36_gls_nofix_C.edges` | `Z/3 x Z/12` `core=1` (GLS-PT) | 4884 | 3990 | 960 | 1440 | 2484 | 3 | 22 | 311 | 0 |
| `sprint_agy_005_gls/out/tri36_gls_nofix_L2.edges` | `Z/3 x Z/12` `core=1` (GLS-PT) | 5280 | 3342 | 1608 | 1716 | 1956 | 3 | 30 | 265 | 0 |
| `sprint_agy_003_tri_frame/out/deep_tri36_s4_S.edges` | `K3` frame `s=4` (PT) | 4848 | 3774 | 1176 | 1488 | 2184 | 4 | 17 | 235 | 39 |
| `sprint_agy_003_tri_frame/out/tri36_s2_S.edges` | `K3` frame `s=2, q_T=0` (PT) | 4866 | 3552 | 1398 | 1560 | 1908 | 3 | 18 | 203 | 3 |
| `sprint_agy_003_tri_frame/out/tri36_s2_C.edges` | `K3` frame `s=2, q_T=0` (PT) | 4908 | 3714 | 1236 | 1512 | 2160 | 4 | 18 | 207 | 3 |

## Folders
- `sprint_agy_001_b7screen/`: 39 newly enumerated `B7` subgroups (`enum_b7.py`), 16 screened with PT (`pt.c`), deep `g42c_m3neg` runs.
- `sprint_agy_002_g42b_cpsat/`: `cpsat_frame.py` (`UNKNOWN` at 300s, `lb=0`) and `swap23_g42b.c` (exhaustive 1/2/3-for-1/2/3 local optimality check).
- `sprint_agy_003_tri_frame/`: `build_tri.py` (`K3 + 3x12 + 60`), `pt_tri.c`, `s=0,1,2,4` PT screens + deep `tri36`.
- `sprint_agy_004_g42c_exploit/`: `g42c_fresh` (480s PT -> 4704), `g21c_warm` (480s PT -> 4942 new).
- `sprint_agy_005_gls/`: `pt_gls.c` (GLS-PT), `g42b_gls` (4074 in 36.1s), `tri36_gls_nofix` (4782 / CAISc 3990 / L1 1440).
- `sprint_agy_006_gls_long/`: 600s `R=20` GLS-PT runs on `tri36_fresh` (new all-time `CAISc = 4134`, `L1 = 1368`, `SCORE = 4836`; `S = 4782`; `L2SQ = 1776`), `tri36_warm` (`S = 4782`, `L2SQ = 1776`), `g42c_warm` (`S = 4578`, `57` perfect `7K2`).
- `sprint_agy_007_pt_gls_l1/`: `pt_gls_l1.c` (`L1 + 0.01*B` concave lexicographic surrogate + `delta-dev=0` compound moves; hit `g42b`'s `4074 / L1=1344` in **`0.6s`** — 60x faster than `pt_gls.c`), plus 55+ newly screened non-cyclic & exact-Q group actions:
  - **`eq_z3z3z6_27-27-27-18_C.edges` (`Z/3 x Z/3 x Z/6`, `27+27+27+18`):** **new all-time `perfect_nbhd = 81 / 99`** (previous high `57/99`), **`lam_ok = 684 / 693`** (`98.7%`), `CAISc = 4122`, `B = 828`, `L1 = 1764`, `L2SQ = 4176`, `SCORE = 6768`, `eig>3 = 17`, `tri = 255`. Exact `L1_LB = 0.0` 4-block quotient `[[6,3,3,2],[3,6,3,2],[3,3,6,2],[3,3,3,5]]`; all `1458/1458` cross-pairs `(B0 u B1 u B2) x B3` are exact, and every error is even (`{-2,0,+2,+4,+8}`).
  - **`ms8_1402` (`Z/3 x Z/3 x Z/8`, `36+36+18+9`):** `L1 = 1440`, `SCORE = 4500`, `L2SQ = 1764`, `CAISc = 3654`, `eig>3 = 19`, `tri = 261` (plus `eq_z3z3z8_36-36-18-9_L1`: `L1 = 1440`, `CAISc = 3843`, `lam_ok = 639/693`, `eig>3 = 19`, `pn = 9`).
  - `z3e3_w81` (`Z/3^3` warm-started from `81/99`): dropped `SCORE` from `6768 -> 4896` (`L1 = 1584`, `L2SQ = 1872`).
  - `V4 x Z/11` (`44+44+11`): `L1 = 1386, CAISc = 3707, pn = 44`; `v4z11_C`: `CAISc = 4059, L1 = 1672, L2SQ = 4840`.
  - `Z/3 x Z/3 x Z/5` (`45+45+9`): `L1 = 1530, CAISc = 3870, S = 4680, eig>3 = 19`.
  - `Dic11` (`44+44+11`): `CAISc = 3861`; `Z/6 x Z/6` (`36+36+18+9`): `CAISc = 3816`.
- `sprint_agy_008_cplns_l1/`: `cplns_l1.py` (exact 2-Boolean theorem for `L1` + RLT cuts in CP-SAT). Verified 0-free sanity `1298 == 1298`; exact `B2`-only 49-var proof in `Z/22` raised lower bound to `352`; 12 rounds of LNS (`nf = 68..95`) took 3 equal-`L1` plateau steps at `1298`.
- `sprint_agy_009_free_lns_gls_l1/`: `lns_gls_l1.c` and `pt_free_l1.c` (free-space `L1`-first GLS-LNS and GLS-PT). `g42b_bd1b` unlocked 290 plateau moves at `L1 = 1344` (`tri36` 31), while `z44_3839` (`1298`) and `v4z11` (`1386`) remained strict local optima.
