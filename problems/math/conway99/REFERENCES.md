# Literature, Sources & References (Conway's 99-Graph)

Verified bibliography, benchmark links, 2026 preprints, and open research repositories referenced throughout this project.

---

## 1. Benchmark & Problem Statement

- **CAISc 2026 Verifiable Problems Track — Conway's 99-Graph:**  
  Siddhartha Mahajan (curated; reviewed by Dr. Ankan Pal). *Conway's 99-Graph*.  
  https://caisc2026.github.io/verifiable-problems/?problem=conways-99-graph  
  Defines the `CAISc` constraint-satisfaction metric (`4,950` total constraints = `99` degrees + `4,851` pairs).
- **Conway, J. H. (2017):** *Five $1,000 Problems (Update 2017)*. https://oeis.org/A248380/a248380.pdf
- **Biggs, N. L. (1971):** *Finite Groups of Automorphisms*, Cambridge University Press. https://books.google.com/books?id=flA4AAAAIAAJ&pg=PA111
- **Brouwer, A. E., Cohen, A. M., & Neumaier, A. (1989):** *Distance-Regular Graphs*, Springer. https://doi.org/10.1007/978-3-642-74341-2
- **Brouwer, A. E.:** *Parameters of Strongly Regular Graphs*. https://aeb.win.tue.nl/graphs/srg/srgtab.html
- **Wikipedia:** *Conway's 99-graph problem*. https://en.wikipedia.org/wiki/Conway%27s_99-graph_problem

---

## 2. Near-Miss & Partial-Score Literature (`CAISc` & Triangle Packings)

| Score / Result | Author / Source | Method & Notes | Link |
|---|---|---|---|
| **3,883 / 4,950** (`78.44%`, 14-reg) | `nakanoh` *(Dec 29, 2026)* | Highest public Lean 4–verified 14-regular graph (`CAISc` metric) | https://github.com/nakanoh/conway99-14regular-score-3883 |
| **3,811 / 4,950** (`76.99%`, 14-reg) | `Doguqann` *(Nov 27, 2026)* | Symmetry-free 2-switch refinement from `3,795` (`L1 = 1,634`, `L2SQ = 2,840`, `SCORE = 5,613`; bundled in [`graphs/baselines/`](graphs/baselines/public_3811_doguqann.edges)) | https://github.com/Doguqann/conway99-partial-record |
| **3,795 / 4,950** (`76.67%`, 14-reg) | Aalok Thakkar & Simone Severini *(v3, Nov 9, 2026)* | `Z/33 -> Z/11` orbit tabu search (`L1 = 1,650`, `L2SQ = 2,860`, `SCORE = 5,665`; bundled in [`graphs/baselines/`](graphs/baselines/public_3795_thakkar_severini.edges)); also reports AlphaEvolve `3,501` (`70.73%`), proven `Z/99` circulant cap `3,366` (`68.00%`), and non-14-regular loophole `3,888` (`78.55%`) | https://arxiv.org/abs/2608.11211 |
| **3,729 / 4,950** (`75.33%`, 14-reg) | Adrien Bouchet *(Oct 2026)* | `Z/33`-invariant graph (`eig>3 = 29`); proposed the `L1` distance metric and flagged the non-14-regular CAISc loophole (credited in Thakkar & Severini v3 and audited in `harrisonpedrero` Ch. 09) | Credited in https://arxiv.org/abs/2608.11211 |
| **3,338 / 4,950** (`67.43%`, 14-reg) | Vatsal Shah *(CAISc 2026)* | Recombining local optima on Conway's 99-graph (CAISc 2026 Verifiable Problems submission) | https://caisc2026.github.io/verifiable-problems/?problem=conways-99-graph |
| **202 / 231 triangles** (`trade202`) | `harrisonpedrero` *(Dec 2026)* | Maximum diamond- and $K_{2,3}$-free triangle packing on 99 vertices (`606/693` edges; local optimum under 5-for-6 trades) | https://github.com/harrisonpedrero/conway-99-graph |

---

## 3. Peer-Reviewed Papers & Classical / Pre-2026 ArXiv

- **Crnković, D., & Maksimović, M. (2020):** Automorphisms of Conway's 99-graph (*Contributions to Discrete Mathematics*).
- **Cesarz, P. G., & Woldar, A. J. (2023 / ALCO 2025):** *On the automorphism group of a putative Conway 99-graph*. https://arxiv.org/abs/2308.02978
- **Reimbayev, R. (2025):** *On Conway's 99-graph problem* (`v2`, Nov 2025). https://arxiv.org/abs/2508.03377
- **Keramatipour, M. (2026):** (`v2`, Apr 2026). https://arxiv.org/abs/2604.23037

### Withdrawn / Refuted Nonexistence Claims (Noted for Completeness)
- **Ishihara, K. (2022):** *JSAI SIG-AGI-021-01*, Thm 28 — invalid (eq. 88 overcounts outer common neighbors by 20; independently confirmed by `YesterdaysLemon`, `1337isnot1337`, and `harrisonpedrero` Ch. 09).
- **Natal, M., & Al-saadi, H. (Oct 2026):** `v1` claimed nonexistence via a `<= 55` triangle bound (refuted by `11 × (K_3 □ K_3)` = 66 triangles and `trade202` = 202 triangles); replaced by `v2` (189-edge forced spanning subgraph). https://arxiv.org/abs/2610.16266

---

## 4. 2026 Preprints (Unrefereed)

These 6 Zenodo/DOI preprints (indexed via OpenAlex as citing `arXiv:2608.11211`) define much of the late-2026 structural barrier literature:

1. **Anton Koval** *(2026-10-10)* — *On the local structure of a hypothetical strongly regular graph with parameters (99,14,1,2)*.  
   https://doi.org/10.5281/zenodo.23281435 ([PDF](https://zenodo.org/records/23281436/files/conway99_local.pdf))
2. **Austin Healy-Gardner** *(2026-12-04)* — *Exact Semidefinite Programming Barriers Through Order $p = 9$ and Exact-Rational Short-Shell Eigenlattice Packings for Conway's 99-Graph*.  
   https://doi.org/10.5281/zenodo.24763239
3. **Mathieu Rannou** *(2026-12-05)* — *Triangle Frames and Root-Sparse Lattices for Conway's 99-Graph* (Lean 4 `P <= 1,100` / `N_2 >= 858`).  
   https://doi.org/10.83249/drp3-ga44
4. **Lluis Eriksson** *(2026-12-08)* — *Terwilliger Subconstituent Splitting, Association Scheme Commutativity, Exact Walk Invariants, and Prime-Order Automorphism Obstructions for Conway's 99-Graph srg(99, 14, 1, 2)*.  
   https://doi.org/10.5281/zenodo.25660447 ([PDF](https://zenodo.org/records/25660448/files/ARR-2026-5H6Y25BQY093MBNW-v1.pdf))
5. **Peiwei Wu & Qian Peng** *(2026-12-10)* — *Automorphisms and four-point semidefinite relaxations for Conway's 99-graph*.  
   https://doi.org/10.5281/zenodo.25038247 · Repo: https://github.com/zxcipo753/conway99-symmetry-free-exclusions
6. **Austin Healy-Gardner** *(2026-12-13)* — *Modular 7-Rank Obstructions for Conway's 99-Graph: Rook Grids at Rank 36, Eigenlattice Packings, and Exact Terwilliger Polytopes* (Theorem 4.2 dual floor `32 y_1 + y_2^(0) >= 238` at `r = 42` & Barrier Theorem 4.7).  
   https://doi.org/10.5281/zenodo.25149753

---

## 5. Active 2026 Research Repositories (Unrefereed)

- **Cinna Davis (`1337isnot1337/conway-99`):** Level-7 theta-series certificates (`Conway99LevelSeven.lean`), `harmonic_theta.py` (used by our [`code/sdp_and_harmonic/harmonic/review_test.py`](code/sdp_and_harmonic/harmonic/review_test.py)), rook-grid bounds (`G <= 120`), and short-shell floors.  
  Repo: https://github.com/1337isnot1337/conway-99 · Project page: https://itsdavis.com/projects/conway-99/
- **Dilan Djematene (`amazing-source/strongly-regular-graphs-research`):** Elementary Eisenstein-discriminant exclusion of order-3 automorphisms (`preuve_c3.tex`), Borcherds rank-24 odd unimodular lattice search for involutions (`order2.tex`), and the **8 non-isomorphic `srg(243, 22, 1, 2)` graphs** (`srg243_eight/`, used as our `gamma3`/`gamma4`/`twin243` positive controls).  
  Repo: https://github.com/amazing-source/strongly-regular-graphs-research
- **Antonio Machuca (`antoniomachuca/conway-99-graph`):** Lean 4 formalizations of order-3/5/7/11 exclusions (`ConwayLattice`, `0 sorry`, standard axioms) and clean-room dual-engine C++/GMP computational verification of the `r00` involution case.  
  Repo: https://github.com/antoniomachuca/conway-99-graph
- **Harrison Pedrero (`harrisonpedrero/conway-99-graph`):** Chapters 00–09: `r = 34` 8-vertex graphlet Farkas dual, `P <= 850` / `N_2 >= 1,608`, rank-32 even unimodular lattice gluing (`Lambda_32`), 15-cocliques, `trade202`, and literature audits.  
  Repo: https://github.com/harrisonpedrero/conway-99-graph
- **`ibenarb/conway99-research`:** Proposed `r = 36` exclusion (`v1.0.1`, Dec 2026, norm-16/norm-18 branch split).  
  Repo: https://github.com/ibenarb/conway99-research
- **Andrew Buchanan (`andrew-buchanan/Conway99`):** Rook-grid upper bound `G <= 97`, disjoint-triangle crossings `N_2 >= 1,602` (`P <= 852`), and rank-34 notes.  
  Repo: https://github.com/andrew-buchanan/Conway99
- **`YesterdaysLemon/conway-99-research`:** Multi-agent research ledger, failed-routes tracking, and `N_2 >= 708` / `P <= 1,150` bounds.  
  Repo: https://github.com/YesterdaysLemon/conway-99-research
- **Gray Taylor (`GrayTaylor/conway99`):** Adjacent-pair neighborhood analysis notebooks.  
  Repo: https://github.com/GrayTaylor/conway99
- **Additional symmetry/SAT efforts:** `guileen/formal-math` (10.366T-node CUDA DFS on involutions), `mizopl` (Pure-RUP LRAT certification of `B_6` involution orbits), Daniel Lewis (`https://danzllc.com/`, compass-group SAT exclusions), and `hogaku/conway-99-graph`.
