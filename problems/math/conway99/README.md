# Conway's 99-Graph (`srg(99, 14, 1, 2)`)

Conway's 99-graph problem asks whether there exists a strongly regular graph on `99` vertices of degree `14` in which every adjacent pair shares `lambda = 1` common neighbor and every non-adjacent pair shares `mu = 2` common neighbors. Existence remains open (unrefereed external preprints/repos claim to exclude `F_7`-rank `r <= 36` and odd-order automorphisms, leaving `|Aut| <= 2`, `r in {38, 40, 42}`, and prism count `P >= 0`).

This folder packages our two research tracks from December 2026:
1. **Near-miss optimization:** The complete 16-graph core Pareto frontier across `(CAISc, L1, L2SQ)` computed over all `6,714` graph files generated across our runs (`3,901` distinct valid 14-regular labelings), plus 5 single-metric extrema, 2 public baselines, exact local-optimality proofs, and standalone C/Python search engines.
2. **Full-problem attacks:** A fast C layer-decider (`ext_agy_v3.c`, validated on `9/9` `srg(243,22,1,2)` positive controls), exact structural/mod-7 analyses of the 39-vertex triangle closure, 3-eigenspace Bachoc–Vallentin SDPs at `P = 0`, harmonic and tensor-product (`K ⊗ A_2`) theta-series LPs, and smooth optimization on the rooted Grassmannian `Gr(30, 70)`.

---

## Quick Verification

All graphs are 14-regular on `99` vertices (`693` edges) and checked by [`verifier/verify.py`](verifier/verify.py) (metric v1: `SCORE = B + L1 + L2SQ`, where `B = 4950 - CAISc`; `0` iff `srg(99, 14, 1, 2)`):

```bash
# Run verifier self-tests (pure-Python cross-check, Frobenius identity, nauty iso-hash)
python3 verifier/verify.py selftest

# Verify checksums of all 23 bundled graphs
(cd graphs && shasum -a 256 -c SHA256SUMS)

# Score any individual graph
python3 verifier/verify.py check graphs/pareto/S004836_C4134_L11368_L22652_c1920db3fd02.edges
```

Dependencies: `numpy`, `pynauty` (for canonical isomorphism hashing in `selftest`/`submit`; `check` only needs `numpy`).

---

## Headline Graphs & Complete Core Pareto Frontier `(CAISc ↑, L1 ↓, L2SQ ↓)`

Three graphs anchor our frontier (with **`S004103_C3839_L11298_L21694_2f38a0b8c8e6.edges`** standing out as our **best all-around graph**):

- **Best all-around & min Bouchet `L1` (`Z/44`, `44+44+11`):** [`S004103_C3839_L11298_L21694_2f38a0b8c8e6.edges`](graphs/pareto/S004103_C3839_L11298_L21694_2f38a0b8c8e6.edges): **`L1 = 1,298`** (all-time lowest across all `6,714` graphs, proved unique over all `166,375` `Z/22` block rewirings), **`CAISc = 3,839`** (above Doguqann's `3,811`), **`SCORE = 4,103`** (within 29 of the absolute best `4,074`), **`L2SQ = 1,694`**, **`44/99` perfect neighborhoods**, **`638/693` (92.1%) `lam_ok`**, and **`242` triangles** (target `231`). Unlike the high-`CAISc` graphs (which drop to `0` perfect neighborhoods and `L2SQ = 2,652`) or the `SCORE = 4,074` graphs (`CAISc = 3,648`), it is simultaneously near the top on every metric at once.
- **Highest `CAISc` (`Z/3 × Z/12`):** [`S004836_C4134_L11368_L22652_c1920db3fd02.edges`](graphs/pareto/S004836_C4134_L11368_L22652_c1920db3fd02.edges): **`CAISc = 4,134 / 4,950` (83.52%)**, beating the highest public Lean 4 record (`3,883`) by `+251` (`L1 = 1,368`, `L2SQ = 2,652`, `SCORE = 4,836`).
- **Lowest combined `SCORE` & spectral `L2SQ` (`g42b`, 4 non-isomorphic graphs):** [`S004074_C3648_L11344_L21428_bd1b6cd34132.edges`](graphs/pareto/S004074_C3648_L11344_L21428_bd1b6cd34132.edges) (plus 3 non-isomorphic mates): **`SCORE = 4,074`**, **`L2SQ = 1,428`**, **`eig>3 = 13`** (and `pn = 57` in mate `05e1ca7c4472`).

All **16 non-isomorphic graphs** that are Pareto-undominated on `(B, L1, L2SQ)` across all `6,714` candidate graphs generated across our searches (sorted by `CAISc` descending; see [`METRICS.md`](METRICS.md) for definitions and [`graphs/manifest.json`](graphs/manifest.json) for full metadata):

| # | Graph | `CAISc` (/4950) | `B` | `L1` | `L2SQ` | `SCORE` | `eig>3` | `pn` (/99) | `lam_ok` (/693) | `tri` | `\|Aut\|` | Origin |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | [`S004836_C4134_L11368_L22652_c1920db3fd02.edges`](graphs/pareto/S004836_C4134_L11368_L22652_c1920db3fd02.edges) | **4134** | **816** | 1368 | 2652 | 4836 | 23 | 0 | 513 | 323 | 36 | Gemini (`Z/3×Z/12` GLS-PT) |
| 2 | [`S004728_C4082_L11368_L22492_36c722677a25.edges`](graphs/pareto/S004728_C4082_L11368_L22492_36c722677a25.edges) | 4082 | 868 | 1368 | 2492 | 4728 | 23 | 0 | 505 | 315 | 12 | Gemini (`Z/3×Z/4` warm-start) |
| 3 | [`S004704_C4062_L11368_L22448_9264b5c4e0b2.edges`](graphs/pareto/S004704_C4062_L11368_L22448_9264b5c4e0b2.edges) | 4062 | 888 | 1368 | 2448 | 4704 | 20 | 0 | 513 | 311 | 18 | Gemini (`Z/3×Z/6` warm-start) |
| 4 | [`S004656_C4030_L11368_L22368_9d9bd521c46c.edges`](graphs/pareto/S004656_C4030_L11368_L22368_9d9bd521c46c.edges) | 4030 | 920 | 1368 | 2368 | 4656 | 20 | 0 | 513 | 311 | 6 | Gemini (`Z/3×Z/2` warm-start) |
| 5 | [`S004644_C4002_L11376_L22320_bcf587117c03.edges`](graphs/pareto/S004644_C4002_L11376_L22320_bcf587117c03.edges) | 4002 | 948 | 1376 | 2320 | 4644 | 22 | 0 | 501 | 311 | 6 | Gemini (`Z/3×Z/2` warm-start) |
| 6 | [`S004678_C3972_L11384_L22316_902bf208e6d3.edges`](graphs/pareto/S004678_C3972_L11384_L22316_902bf208e6d3.edges) | 3972 | 978 | 1384 | 2316 | 4678 | 23 | 0 | 513 | 303 | 12 | Gemini (`Z/3×Z/4` sub-orbit) |
| 7 | [`S004644_C3954_L11380_L22268_24fa50f87d5a.edges`](graphs/pareto/S004644_C3954_L11380_L22268_24fa50f87d5a.edges) | 3954 | 996 | 1380 | 2268 | 4644 | 20 | 0 | 519 | 299 | 18 | Gemini (`Z/3×Z/6`, iso A) |
| 8 | [`S004644_C3954_L11380_L22268_652fd0f8f77d.edges`](graphs/pareto/S004644_C3954_L11380_L22268_652fd0f8f77d.edges) | 3954 | 996 | 1380 | 2268 | 4644 | 20 | 0 | 519 | 299 | 18 | Gemini (`Z/3×Z/6`, iso B) |
| 9 | [`S004629_C3885_L11392_L22172_2a725b37cca1.edges`](graphs/pareto/S004629_C3885_L11392_L22172_2a725b37cca1.edges) | 3885 | 1065 | 1392 | 2172 | 4629 | 24 | 0 | 507 | 281 | 6 | Gemini (`Z/6`, iso A) |
| 10 | [`S004629_C3885_L11392_L22172_5332d9f957c5.edges`](graphs/pareto/S004629_C3885_L11392_L22172_5332d9f957c5.edges) | 3885 | 1065 | 1392 | 2172 | 4629 | 24 | 0 | 507 | 281 | 6 | Gemini (`Z/6`, iso B) |
| 11 | **[`S004103_C3839_L11298_L21694_2f38a0b8c8e6.edges`](graphs/pareto/S004103_C3839_L11298_L21694_2f38a0b8c8e6.edges)** | 3839 | 1111 | **1298** | 1694 | 4103 | 32 | **44** | **638** | 242 | 44 | **Best all-around** · Claude (`Z/44`, `44+44+11`) |
| 12 | [`S004200_C3774_L11344_L21680_5ba84c8c818a.edges`](graphs/pareto/S004200_C3774_L11344_L21680_5ba84c8c818a.edges) | 3774 | 1176 | 1344 | 1680 | 4200 | 21 | 15 | 567 | 273 | 84 | Claude (`g42b_nofix`, `\|Aut\| = 84`) |
| 13 | [`S004074_C3648_L11344_L21428_bd1b6cd34132.edges`](graphs/pareto/S004074_C3648_L11344_L21428_bd1b6cd34132.edges) | 3648 | 1302 | 1344 | **1428** | **4074** | **13** | 15 | 567 | 245 | 42 | Claude (`g42b`, iso A) |
| 14 | [`S004074_C3648_L11344_L21428_0a5cb4d62b3f.edges`](graphs/pareto/S004074_C3648_L11344_L21428_0a5cb4d62b3f.edges) | 3648 | 1302 | 1344 | **1428** | **4074** | 16 | 15 | 567 | 245 | 42 | Claude (`g42b`, iso B) |
| 15 | [`S004074_C3648_L11344_L21428_05e1ca7c4472.edges`](graphs/pareto/S004074_C3648_L11344_L21428_05e1ca7c4472.edges) | 3648 | 1302 | 1344 | **1428** | **4074** | 29 | 57 | 609 | 259 | 42 | Claude (`sprint 020` via Gemini's `pt_gls.c`, iso C) |
| 16 | [`S004074_C3648_L11344_L21428_425f6ebd4886.edges`](graphs/pareto/S004074_C3648_L11344_L21428_425f6ebd4886.edges) | 3648 | 1302 | 1344 | **1428** | **4074** | 31 | 1 | 441 | 273 | 42 | Claude (`g42b`, iso D) |

### Notable Single-Metric Extrema

| Graph | Highlight | `CAISc` | `L1` | `L2SQ` | `SCORE` | `eig>3` | `pn` | `lam_ok` | `tri` |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| [`notable_pn90_lam684_z45.edges`](graphs/notable/notable_pn90_lam684_z45.edges) | Max `pn = 90/99`, `lam_ok = 684/693` (`Z/45`, Claude) | 3537 | 1530 | 1818 | 4761 | 24 | **90** | **684** | 234 |
| [`notable_pn81_lam684_C4122_z3z3z6.edges`](graphs/notable/notable_pn81_lam684_C4122_z3z3z6.edges) | `CAISc = 4122` with `pn = 81/99`, `lam_ok = 684/693`, `eig>3 = 17` (`Z/3×Z/3×Z/6`, Gemini) | 4122 | 1764 | 4176 | 6768 | 17 | 81 | **684** | 255 |
| [`notable_tri231_exact_S004326.edges`](graphs/notable/notable_tri231_exact_S004326.edges) | Best `SCORE` with exact `231` triangles (`g42b`, Claude) | 3564 | 1428 | 1512 | 4326 | 21 | 1 | 525 | **231** |
| [`notable_eig8_perfect15_S005082.edges`](graphs/notable/notable_eig8_perfect15_S005082.edges) | Min `eig>3 = 8` among sub-6000 `SCORE` graphs; exact min `SCORE` with 15 forced-perfect rows (`g42b`, Claude) | 3312 | 1680 | 1764 | 5082 | **8** | 15 | 483 | 161 |
| [`notable_historical_z44_C4070.edges`](graphs/notable/notable_historical_z44_C4070.edges) | Earlier `Z/44` `CAISc = 4070` milestone (Claude) | 4070 | 1672 | 4862 | 7414 | 28 | 0 | 451 | 286 |

### Best Literature & Public Near-Miss Graphs (Comparison)

The `CAISc` constraint-satisfaction metric (`4,950` total constraints = `99` degrees + `4,851` pairs) comes from our [CAISc 2026 Verifiable Problems page](https://caisc2026.github.io/verifiable-problems/?problem=conways-99-graph). For comparison with our `4,134 / 4,950` (`83.52%`) record, here are the strongest published / public near-miss graphs in the literature (full citations in [`REFERENCES.md`](REFERENCES.md)):

| Graph / Source | Reference | `CAISc` (/4950) | `%` | `L1` | `L2SQ` | `SCORE` | `eig>3` | `lam_ok` | `tri` | Notes |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **`nakanoh` (Dec 29, 2026)** | [`nakanoh/conway99-14regular-score-3883`](https://github.com/nakanoh/conway99-14regular-score-3883) | **3883** | 78.44% | - | - | - | - | - | - | Highest public Lean 4-verified 14-regular graph (`-251` vs. our `4134`) |
| **Doguqann (Nov 27, 2026)** | [`Doguqann/conway99-partial-record`](https://github.com/Doguqann/conway99-partial-record) · [`public_3811_doguqann.edges`](graphs/baselines/public_3811_doguqann.edges) | 3811 | 76.99% | 1634 | 2840 | 5613 | 34 | 330 | 385 | Bundled baseline; symmetry-free 2-switch refinement from `3795` |
| **Thakkar & Severini v3 (Nov 9, 2026)** | [`arXiv:2608.11211`](https://arxiv.org/abs/2608.11211) · [`public_3795_thakkar_severini.edges`](graphs/baselines/public_3795_thakkar_severini.edges) | 3795 | 76.67% | 1650 | 2860 | 5665 | 34 | 330 | 385 | Bundled baseline; `Z/33 -> Z/11` orbit tabu search |
| **Adrien Bouchet (Oct 2026)** | Credited in [`arXiv:2608.11211`](https://arxiv.org/abs/2608.11211) & `harrisonpedrero` Ch. 09 | 3729 | 75.33% | - | - | - | 29 | - | - | `Z/33`-invariant graph; suggested the `L1` metric |
| **AlphaEvolve-style 4-switch tabu** | Reported in [`arXiv:2608.11211`](https://arxiv.org/abs/2608.11211) | 3501 | 70.73% | - | - | - | - | - | - | Earlier 14-regular search milestone |
| **`Z/99` circulant cap** | Proven in [`arXiv:2608.11211`](https://arxiv.org/abs/2608.11211) | 3366 | 68.00% | - | - | - | - | - | - | Exact upper bound over all 14-regular `Z/99` circulants |
| **Vatsal Shah (CAISc 2026)** | [CAISc 2026](https://caisc2026.github.io/verifiable-problems/?problem=conways-99-graph) | 3338 | 67.43% | - | - | - | - | - | - | Local-optima recombination submission |
| *Non-14-regular loophole (excluded)* | Noted in [`arXiv:2608.11211`](https://arxiv.org/abs/2608.11211) v3, p. 2 | *3888* | *78.55%* | - | - | - | - | - | - | *Degenerate non-14-regular construction (0 degree / 0 lambda satisfied); our 14-regular `4134` beats even this by `+246`* |
| *Exact triangle packing (`trade202`)* | [`harrisonpedrero/conway-99-graph`](https://github.com/harrisonpedrero/conway-99-graph) | - | - | - | - | - | - | - | *202* | *Maximal diamond- & $K_{2,3}$-free packing (`202/231` triangles, `606/693` edges; non-14-regular)* |

---

## How It Played Out

After I put Conway's 99-graph on the [CAISc 2026 Verifiable Problems Track](https://caisc2026.github.io/verifiable-problems/?problem=conways-99-graph), public near-miss scores climbed from `3,366` to `3,811` (and later `3,883`). In late December 2026 I froze a convex verifier (`SCORE = B + L1 + L2SQ`) so search couldn't game `CAISc` by dumping huge errors on a few pairs, ran Claude and Gemini side by side on both near-miss search and full-problem existence/nonexistence attacks, and tested every idea from two rounds of external reviews against `srg(243, 22, 1, 2)` positive controls. Neither agent broke the full problem, and both hit real walls (which are documented here), while pushing the near-miss frontier well past public records:

- **Claude** built the core orbit-search framework (`gsa.c`, `pt.c`, frozen `verify.py`) and discovered the **`Z/44` (`44+44+11`)** family giving the all-time minimum **Bouchet `L1 = 1,298`** (`CAISc = 3,839`, `pn = 44`), the **`g42b` order-42 local-frame** family giving all four non-isomorphic graphs tied for the best combined **`SCORE = 4,074`** and best spectral **`L2SQ = 1,428`** (including the `eig>3 = 13` variant, and the 4th `pn = 57` variant found in `sprint 020` using Gemini's `pt_gls.c`), plus the **`90/99` perfect-neighborhood `Z/45`** graph (`lam_ok = 684/693`) and the exact `Z/22` block-rewiring uniqueness proof (`block_proof.py`). On the full-problem side, Claude derived the exact 39-vertex closure residual ranks (`rank G_L = 37 - c_0`, `rank H_L = 36`, `dim ker_{F7}(Q_L) = 2 + dim ker_{F7}(3I - S)`), proved why the `r <= 38` mod-7 squeeze fails to compress per-layer branching (`r38_exact.py`), and executed all positive-controlled SDP, harmonic theta, `K ⊗ A_2` tensor-theta, and rooted Grassmannian `Gr(30, 70)` falsification checks.
- **Gemini** introduced dynamic constraint-weighted parallel tempering (`pt_gls.c`, `pt_gls_l1.c`), hitting `g42b`'s `SCORE = 4,074` in `0.6s` (60× faster than `pt_gls.c`, 175× faster than `gsa.c`), and discovered the all-time **`CAISc = 4,134 / 4,950` (83.52%)** record in `Z/3 × Z/12` along with 9 additional non-isomorphic Pareto-frontier graphs bridging `CAISc = 3,885..4,082` and the **`81/99` perfect-neighborhood, `684/693` `lam_ok`, `CAISc = 4,122`** graph in `Z/3 × Z/3 × Z/6`. Gemini also proved that the first three `4,074` `g42b` graphs (`bd1b6cd34132`, `0a5cb4d62b3f`, `425f6ebd4886`) are strict Hamming-distance-6 local optima in the `g42b` orbit-variable space across `12.2M` `1/2/3`-orbit swaps each (`swap23_g42b.c`), and built the native C Sunflower + incremental $\mathbb{F}_7$ layer decider **`ext_agy_v3.c`** (validated on `9/9` `srg(243)` controls at true mod-3 rank, rejecting `r - 1`; ~6,000×–10,000× faster than the Python baseline), exhausting `q04` (`51.3s`) and `r01` (`295.6s`) as conditionally UNSAT at `r <= 38` and proving `q04` unconditionally UNSAT via the deleted-rook $K_3 \times K_3 - e$ lemma.

---

## Directory Layout

- [`METRICS.md`](METRICS.md): exact definitions of all scoring metrics and algebraic identities
- [`TRIED_APPROACHES.md`](TRIED_APPROACHES.md): structured map of everything tried (near-miss search + full-problem attacks)
- [`REVIEWS_SUMMARY.md`](REVIEWS_SUMMARY.md): condensed takeaways from the Dec 22 & Dec 24 external mathematical reviews and our verification checks
- [`REFERENCES.md`](REFERENCES.md): complete bibliography, CAISc benchmark page, near-miss baselines, 2026 preprints, and research repos
- [`verifier/verify.py`](verifier/verify.py): frozen standalone verifier (exact integer metrics + `nauty` isomorphism hashing)
- [`graphs/`](graphs/): `pareto/` (all 16 core Pareto graphs), `notable/` (5 single-metric extrema), `baselines/` (2 public references), `manifest.json`, `SHA256SUMS`
- [`code/near_miss_search/`](code/near_miss_search/): C/Python orbit search engines, CP-SAT LNS, exact swap/block provers, and key `.gens` files
- [`code/exhaustive_search/`](code/exhaustive_search/): `ext_agy_v3.c`, `validate_ext_v3.py`, `solve_agy.py`, `xcp.c`, `xcz.c`, and self-contained `harness/` (`bench.json` + `srg(243)` positive controls)
- [`code/sdp_and_harmonic/`](code/sdp_and_harmonic/): Bachoc-Vallentin 3-eigenspace SDPs, harmonic theta, `K ⊗ A_2` tensor-theta LP, rooted `Gr(30, 70)` manifold optimizer, and closure-structure scripts
- [`code/structure_probe/`](code/structure_probe/): `11 × (3×3)` grid-partition and 22-coclique `2-(22,4,2)` design probes
- [`archive/`](archive/): full verbatim external reviews, full handoff memo, and detailed raw lab notes
