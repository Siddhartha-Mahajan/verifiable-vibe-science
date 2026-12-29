# Conway's 99-graph: single-file handoff

State of the mathematics: 23 December 2026. Single-file edition built 24 December 2026.

This one file is the whole handoff on the question of whether a strongly regular graph srg(99,14,1,2) exists: what is known, who claims what, what we did, what failed, what is left, together with the notes, graphs and code behind it. It needs no other file.

How to read it:

- Part I is the handoff itself and stands alone. If you can read only one part, read Part I.
- Parts II to V are reference material. Part I cites them where they matter: notes as [N01] to [N41], graphs and code by file name.
- The graphs, layers and source files are embedded with checksums. The script in Part V writes them out as ordinary files.

| Part | Contents | Lines |
|---|---|---|
| I | The handoff document: problem, facts, state of the field, our work, costs, open routes, traps, references, appendices | 26 to 1093 |
| II | Source notes [N01] to [N41], verbatim | 1096 to 4764 |
| III | Graphs (graph6) and benchmark layers | 4767 to 5780 |
| IV | Source code | 5783 to 9678 |
| V | Extractor script | 9681 to 9796 |

Two optional companions are shipped next to this file and add nothing that is needed to follow the argument: `extract_handoff.py` (the same script as in Part V) and `handoff_2026-12-23.tar.gz` (the complete folder edition, which also holds the programs that were too large to embed here; Part I, section 13.2 lists them).

---


# Part I. The handoff document

Snapshot date: 23 December 2026. Written for a reviewer (human or agent) who has not followed the work.

This document says what is known about the existence of a strongly regular graph srg(99,14,1,2), who claims what, what we did ourselves between 20 and 23 December 2026, what failed, and what is left. It is long on purpose. Section 0 explains how to read it and section 13 says where things are in this file.

Short version, so nobody has to hunt for it:

1. Existence is open. Nobody has a construction and nobody has a nonexistence proof.
2. Any such graph almost certainly has no symmetry at all. Order 3 is excluded by a short proof that is also checked in Lean. Order 2 is excluded by several large computations that agree, but there is no end-to-end certificate.
3. Every relaxation anyone has run is feasible in the hard regime: SDP hierarchies through order 9, subgraph-count LPs through order 10, scalar and harmonic theta series, code and lattice invariants. We added two more feasible ones on 23 December (section 9.12).
4. One arithmetic invariant, the rank r of I + 2A - J over the field of 7 elements, is being eliminated value by value. r is even and at most 42. Values up to 32 are excluded by three groups. 34 and 36 are claimed excluded in unrefereed work. 38, 40 and 42 are open, and there is a stated barrier explaining why the current method stops at 36.
5. Local search does not get close. Our best near-miss graphs still have 13 to 32 eigenvalues above 3, where a true graph has one.
6. An exhaustive search rooted at a triangle would need to decide about 1.4e11 local configurations. We measured the cost of deciding one: far too high without assuming r <= 38, and still too high for the whole census with it.
7. Our view: the problem needs a new idea. The most useful concrete thing a small team can do is an independent check of the r = 36 exclusion.

---

## 0. How to read this document

### 0.1 Evidence tags

Almost everything from 2026 on this problem is unrefereed, and much of it was produced with AI assistance. Statements below carry tags so that a reader knows what they rest on.

| Tag | Meaning |
|---|---|
| [PR] | Peer-reviewed publication. |
| [LEAN] | Checked in Lean by its authors. Where we re-ran or read the Lean ourselves it says so. |
| [U] | Unrefereed claim by others (preprint or repository). We read it but did not replay it. |
| [V] | Verified by us with our own code or by hand. |
| [D] | Derived by us (short argument or exact computation). Not checked by anyone else. |
| [M] | Measured by us. An estimate, usually a Knuth tree-size estimate or a run of a heuristic. |
| [agy] | Produced by a second agent ("agy", Google antigravity) working in parallel for the same user, in `sprints_agy/`. We read its reports. Where we re-scored or validated something it says so. |

"Feasible" for a relaxation means the relaxation does not rule the graph out. It never means a graph was found.

### 0.2 People and handles

Several groups are known mostly by GitHub handles. The table in section 6.7 maps handles to names. The most frequent ones: Djematene (`amazing-source`), Machuca (`antoniomachuca`), Davis (`1337isnot1337`), Pedrero (`harrisonpedrero`), Buchanan (`andrew-buchanan`), Afshan (`YesterdaysLemon`), Beckmann (`ibenarb`), Wu and Peng (`zxcipo753`), Zhang (`mxym`), Healy-Gardner (Zenodo only).

### 0.3 Paths and citations inside this file

This is the single-file edition. Our notes are in Part II and are cited as [N01] to [N41]; the index is Appendix C. Graphs and benchmark layers are in Part III and source code is in Part IV, under the same file names and paths that the text uses (paths beginning with `graphs/`, `code/` or `tools/`); the extractor of Part V writes them out as files. A few larger programs and data files that the text names are not embedded (section 13.2 lists them); they are in the companion archive. Paths beginning with `notes/` name the original note files and are followed by their note number. Paths beginning with `repos/` or `papers/` refer to third-party material in the original working tree ``, which is not included; section 14 gives URLs and commits.

### 0.4 What we did not do

- We did not referee any of the long unrefereed proofs end to end. Section 6 says which parts we checked.
- We ran no third-party code, with two exceptions: the Lean checker on one of Davis's Lean files on 22 December (section 5), and Davis's harmonic theta scripts on 23 December after reading them (section 9.12).
- All compute was on one 16 GB Apple Silicon laptop, usually 1 to 4 processes. Nothing here used a cluster.

---

## 1. The problem

A strongly regular graph srg(v, k, lambda, mu) is a k-regular graph on v vertices in which any two adjacent vertices have exactly lambda common neighbours and any two non-adjacent vertices have exactly mu. Conway's 99-graph problem asks whether srg(99,14,1,2) exists: 99 vertices, degree 14, every edge in exactly one triangle, every non-adjacent pair a diagonal of exactly one 4-cycle.

History and bookkeeping:

- The parameter set goes back to Biggs's 1969 course, printed as Biggs 1971 [B71].
- Conway listed it as problem 2 of his "Five $1,000 Problems" [C17].
- Brouwer's table of strongly regular graphs marks (99,14,1,2) with a question mark [BT].
- Trackers: Epoch's FrontierMath open-problems page (https://epoch.ai/frontiermath/open-problems/conway-99-graph); `google-deepmind/formal-conjectures`, file `FormalConjectures/Wikipedia/Conway99Graph.lean`, marked open; the ProofAtlas collaboration page (https://www.proofatlas.ai/collaboration/conways-99-graph-conjecture/); the CAISc 2026 verifiable-problems page, which scores partial graphs (section 9.6). On 21 December 2026 we found no Conway 99 entry on the Palomar registry.

The parameters pass every standard necessary condition (section 2.4). That is why the problem is hard: nothing simple rules it out, and nothing simple builds it.

---

## 2. Basic facts and notation

Everything in this section is elementary and safe to use. Items marked [V] were also checked numerically by us on the control graphs of section 4 with the constants changed to their parameters.

### 2.1 Counts

- 99 vertices, 693 edges, 4,158 non-adjacent pairs.
- 231 triangles. Every edge lies in exactly one. Every vertex lies in 7, and the neighbourhood of a vertex is 7 disjoint edges (written 7K2). The 7 edges at a vertex are called its blades.
- 2,079 induced 4-cycles. Each non-adjacent pair is a diagonal of exactly one.
- No K4, no diamond (K4 minus an edge), no K_{2,3}. Clique number 3.
- Points and triangles form a partial linear space with 99 points, 231 lines of size 3, 7 lines on each point.

### 2.2 Matrices and spectra

Let A be the adjacency matrix, I the identity, J the all-ones matrix.

- A^2 + A = 12 I + 2 J and A J = 14 J.
- Eigenvalues of A: 14 (once), 3 (54 times), -4 (44 times).
- Projectors onto the eigenspaces [V]: 63 P_{-4} = 27 I - 9 A + J and 77 P_3 = 44 I + 11 A - 2 J. We write G = 27 I - 9 A + J (rank 44, positive semidefinite) and H = 44 I + 11 A - 2 J (rank 54, positive semidefinite). Any induced subgraph on a vertex set U must have G[U] and H[U] positive semidefinite with ranks at most 44 and 54. This is the workhorse test of every search.
- Seidel matrix S = J - I - 2A, eigenvalues 70, 7 (44 times), -7 (54 times). We write Q = I + 2A - J = -S. Q has zero diagonal, off-diagonal entries +1 (adjacent) and -1 (non-adjacent), and Q^2 = 49 (I + J). So Q^2 = 0 over the field of 7 elements. Note 27 I - 9 A + J = -(I + 2A - J) modulo 7, so G and Q have the same rank over F7.
- Point-triangle incidence N (99 x 231): N N^T = 7 I + A, with eigenvalues 21, 10 (54 times), 3 (44 times). N^T N = 3 I + L, where L is the graph on triangles "share a point"; L is 18-regular with spectrum 18, 7 (54 times), 0 (44 times), -3 (132 times).

### 2.3 Structure around a vertex and around a triangle

Around a vertex o (elementary; written out in TS26 and NA26): the 14 neighbours form 7 blades. The other 84 vertices are at distance 2, and each is identified with the pair of neighbours of o it is adjacent to. These pairs are exactly the 84 pairs of neighbours of o that are not blades. The induced graph on the 84 is 12-regular with spectrum 12, 3 (40 times), 0 (7 times), -2 (6 times), -4 (30 times).

Around a triangle T = {A, B, C} [LM14, WP26a]:

- Each root has 12 further neighbours. These three sets of 12 are the branches V_A, V_B, V_C. Together they are the inner layer N(T), 36 vertices.
- The graph S induced on N(T) is 3-regular: each inner vertex has one neighbour in its own branch (its mate) and one in each other branch.
- The remaining 60 vertices are the outer layer W. An outer vertex has no neighbour in T, exactly 2 in each branch (never mates), and 8 in W.
- q(T) = number of triangles inside N(T) that use one vertex from each branch (transverse triangles) = number of induced prisms K3 x K2 that contain T.
- d(T) = number of induced 3x3 rook graphs K3 x K3 that contain T.

Pairs of triangles [V]: fix a triangle t that lies in p prisms. Of the other 230 triangles, 18 share a point with t, and the 212 disjoint ones are joined to t by 0, 1, 2 or 3 edges in numbers 32 - p, 144 + 3p, 36 - 3p and p.

### 2.4 Standard conditions

All pass [D, and stated in every source]: integrality of multiplicities; the Krein conditions (strict, so no vanishing Krein parameter to exploit); the absolute bound (far from tight); Hoffman's coclique bound gives independence number at most 22; the two-point linear programming bound in the 44-dimensional embedding equals exactly 99 [HG26a].

### 2.5 Global counting identities

Let P be the number of induced prisms K3 x K2, N2 the number of unordered pairs of disjoint triangles joined by exactly two edges, G_rook the number of induced 3x3 rook graphs, H6 the number of induced 6-cycles, S0 the number of induced 4-cycles that lie in no prism, U the number of 4-cycles in two prisms outside any rook graph. Then [V for the first on the control graphs; the others as stated in HP, WP26a]:

- N2 + 3 P = 4,158.
- H6 = 213,444 - 3 P = 209,286 + N2.
- 3 P = 2,079 - S0 + U + 9 G_rook.
- Each rook graph contains 6 prisms and no prism lies in two rook graphs, so 6 G_rook <= P.
- Sum over triangles of q(T) = 2 P. N2 is divisible by 3.

### 2.6 Notation crosswalk

Different sources use different letters for the same thing. This caused real confusion in our own notes, so here is the table.

| Quantity | This document | Other names |
|---|---|---|
| rank over F7 of I + 2A - J | r | alpha (Healy-Gardner); a = 44 - r (Pedrero); rank_F7(A - 3I) = r + 1 (Djematene "rank7"); k = r - 14 (Djematene C1 notes) |
| induced prisms K3 x K2 | P | N3 (Rannou, Healy-Gardner); q (Pedrero, global); P = 0 is the "prism-free endpoint" |
| disjoint triangle pairs with exactly 2 joining edges | N2 | delta (Pedrero); n3 (Afshan). Careful: Afshan's "n3" is our N2, and his endpoint n3 = 4,158 is our P = 0 |
| induced 3x3 rook graphs | G_rook | g, G, R; "grids"; gamma (Zhang) |
| prisms on a fixed triangle | q(T) | transverse triangles; fixed points of s |
| rook graphs on a fixed triangle | d(T) | g(T) |
| the two eigen-Grams | G = 27I - 9A + J, H = 44I + 11A - 2J | D and E (Wu-Peng); B_-(F), B_+(F) are different matrices used by Healy-Gardner |
| integer vectors in the -4 eigenspace | fields | short vectors, short words |

In our own files of 23 December, the letter G is the Gram matrix 27I - 9A + J. When a count of rook graphs is meant, this document writes G_rook.

---

## 3. Equivalent formulations

Items 1 to 4 are equivalent to the existence of srg(99,14,1,2). Items 5 to 7 are consequences of existence, not equivalences. They matter because each has been used as a search space or as a source of obstructions.

1. Adjacency form. A symmetric 0/1 matrix A with zero diagonal and A^2 + A = 12 I + 2 J.

2. Seidel form [V]. A symmetric matrix with zero diagonal, off-diagonal entries +1 or -1 and spectrum 70, 7 (44 times), -7 (54 times). Any such matrix can be switched to the Seidel matrix of an srg(99,14,1,2): flip signs according to the signs of the top eigenvector. We tested this on the control graphs (`notes/survey_2026-12-20_22/review_identities_check_2026-12-22.md` [N07], row 8). Also, every graph with the spectrum 14, 3^54, (-4)^44 is automatically 14-regular.

3. Rooted 84-vertex form (elementary; written out in TS26, NA26 and HP ch. 01). Fix a root o. With the 84 x 14 incidence N_o between distance-2 vertices and neighbours of o, and the blade involution Pi on the 14 neighbours, the distance-2 graph B_o satisfies B_o N_o = 2J - N_o (I + Pi) and B_o^2 + B_o - 12 I = 2J - N_o N_o^T. Pedrero states an unlabelled version: the graph exists if and only if some 12-regular graph T on 84 vertices has second eigenvalue at most 3 and least eigenvalue at least -4, equivalently rank((T - 3I)(T + 4I)) <= 14 [U].

4. Line form [U, HP ch. 02]. A 231-vertex graph with spectrum 18, 7^54, 0^44, (-3)^132 and no induced K_{1,4}. Equivalently an integer matrix W with 231 columns whose nonzero squared singular values are 21, 10 (54 times), 3 (44 times) with |W 1|^2 = 4,851.

5. Equiangular lines (a consequence only). The 99 vertices give 99 equiangular lines with common angle 1/7 in R^45. This is not useful for exclusion: 344 such lines already exist in R^43 (Taylor's construction), so no bound on the number of lines can exclude 99 (`notes/survey_2026-12-20_22/lit_search_methods_2026-12-22.md` [N03], section 2).

6. Lattices (a consequence only). The integer vectors in the -4 eigenspace form an even lattice of rank 44 with strong arithmetic constraints. Section 5.

7. Rooted 15-coclique and a unimodular lattice of rank 32 [U, HP ch. 08]. Pedrero proves every graph has a coclique of size 15 made of 7 neighbours of a root and 8 vertices at distance 2 (at 46 or more roots). The graph on the other 84 vertices has characteristic polynomial (z-3)^39 (z+4)^29 (z+1)^14 (z^2 - 13z + 16), and its rank-29 integer -4 eigenlattice glues into an even unimodular lattice of rank 32. Nobody has extracted an obstruction from this (section 9.5).

---

## 4. The family and the control graphs

Graphs with lambda = 1 and mu = 2 can only have k = 4, 14, 22, 112 or 994, that is v = 9, 99, 243, 6,273 or 494,019.

| Parameters | Status | Notes |
|---|---|---|
| srg(9,4,1,2) | exists, unique | the 3x3 rook graph K3 x K3 |
| srg(99,14,1,2) | open | this problem |
| srg(243,22,1,2) | exists, at least 8 graphs | see below |
| srg(6273,112,1,2) | open | |
| srg(494019,994,1,2) | open | |

The 243-vertex case is our positive control for everything. Its eigenvalues are 22, 4 (132 times), -5 (110 times). The classical example is the Berlekamp-van Lint-Seidel graph from the ternary Golay code [BvLS73]. It was long believed to be the only one. Djematene published seven more in October to December 2026 [DJ26]. We verified all eight edge lists ourselves [V]: each is an srg(243,22,1,2) with 891 triangles, and the eight have pairwise different numbers of disjoint triangle pairs joined by 2 edges, so they are pairwise non-isomorphic.

| File in `graphs/controls_243/` | Aut order (as stated by Djematene) | (N0, N1, N2, N3), N3 = prisms |
|---|---|---|
| bvls243.edges | 3,849,120 | (133650, 240570, 0, 8910) |
| gamma4_aut3888.edges | 3,888 | (136890, 230850, 9720, 5670) |
| new243_tricayley_Z3x4_grids25.edges | 2,916 | (138024, 227448, 13122, 4536) |
| gamma3_aut864.edges | 864 | (138402, 226314, 14256, 4158) |
| new243_trade_aut108_b.edges | 108 | (138726, 225342, 15228, 3834) |
| new243_trade_aut108.edges | 108 | (139320, 223560, 17010, 3240) |
| new243_trade_aut162.edges | 162 | (139374, 223398, 17172, 3186) |
| twin243.edges | 4,320 | (140130, 221130, 19440, 2430) |

The table is reproduced by `tools/check_graph.py --table graphs/controls_243/*.edges` (about a minute, standard library only). The edge lists are Djematene's, under CC BY 4.0.

Things the controls teach:

- At 243 the analogue of the F7 rank is the rank of I + 2A - J over F3 (its eigenvalues are plus or minus 9). It varies from 67 to 95 over the eight graphs: bvls243 67, gamma4 81, tricayley 84, twin243 86, gamma3 90, trade_aut108_b 90, trade_aut108 94, trade_aut162 95 [V]. So the modular rank is a real invariant that varies between graphs with the same parameters, though it does not separate all of them.
- Moving away from the most symmetric graph trades prisms (N3) for 2-edge pairs (N2) and shrinks the automorphism group. No 243-vertex graph with N3 = 0 is known.
- The triangle-rooted layer equations of section 9.9 hold on them exactly. Given a triangle, its inner layer and the inner-outer incidence, the outer graph is unique in 62 of the 64 triangle orbits of the eight graphs (in 60 of them every outer vertex already has a single possible outer neighbourhood). The two exceptions are one orbit of bvls243 and one of twin243, where there is exactly one other completion, and it is the other graph. So bvls243 and twin243 share a whole triangle layer and inner-outer incidence and differ only inside the outer layer [V, `code/srg243_trades/far.log`].
- All known constructions at 243 are algebraic (inside the affine space AG(5,3)). None transfers to 99. Wu and Peng show no Seidel switching of a 99-subset of a 243-graph gives the 99-graph, and Pedrero bounds a common induced subgraph by 72 vertices [U].

The 9-vertex graph is used as a trivial control. A warning from the identity checks: the two-eigenvalue behaviour of some triangle operators at 99 is special to 99 and does not happen at 243 (section 9.3).

---

## 5. Lattices and the F7 rank

This is the part of the subject where progress is happening, so the definitions are spelled out. Sources: Davis `research/eigenlattices/level_seven.md` and `square_certificate.md`; Afshan waves 66 and 71; Djematene; Healy-Gardner [HG26c] section 4; Beckmann [BK26].

Let E be the -4 eigenspace (dimension 44) and P its orthogonal projector.

- L = E intersect Z^99, the lattice of integer -4 eigenvectors ("fields"). It is even. Its determinant is 9 * 7^r, where r = rank over F7 of I + 2A - J [U; a short determinant argument by Djematene, restated by Davis]. Its minimum norm is at least 14 [U, Davis `shortest_vectors.md`; we use it but have not re-proved it].
- H = E intersect (Z^99 + (1/3) Z 1), an overlattice of index 3, determinant 7^r.
- K = sqrt(7) times the projection of {b in Z^99 : sum of b divisible by 3}. Then H = sqrt(7) K*, and det K = 7^(44 - r). K contains at least 462 vectors of norm 4 (plus and minus the 231 triangle indicators) and at least 24,948 of norm 6. At norm 8 the simple floor is 1,386 (signed differences of adjacent vertices); Davis's count of sparse projected vectors raises the floors at norms 8, 10, 12 to 1,398,474, 18,001,368 and 86,356,116, and those larger numbers are what his certificates use.
- Both H and K are even lattices of level dividing 7. Their theta series are modular forms of weight 22 for Gamma_0(7), a space of dimension 15, and they determine each other through the Fricke involution.

A warning on names: Afshan's "difference lattice M" with 63 M* inside M and M*/M = Z/9 + (Z/7)^(44-r) is on the K side of this duality, not the L side. On 23 December we mixed the two up once and used the wrong determinant; see section 12.

Facts about r:

| Statement | Status |
|---|---|
| r is even and r <= 42 | [LEAN] Machuca (`Full99MilgramW44.lean`, 0 sorry, standard axioms, as he reports); also a genus argument by Djematene [U] |
| r >= 28 (a lower bound of 27 from local rank floors, plus parity) | [U] Afshan, Davis; superseded by the next rows |
| r <= 32 is impossible | [U] three groups: ProofAtlas (August 2026), Davis (exact rational theta certificates), Pedrero. We ran `lean --trust=0` on Davis's `Conway99LevelSeven.lean` and it passes, but that file only checks the final arithmetic from hypotheses. It does not formalise the passage from the graph to the modular forms [V for the Lean run only] |
| r = 34 is impossible | [U] Pedrero ch. 05, an exact rational certificate built on counts of 8-vertex subgraphs. Davis's and Buchanan's own notes still treat 34 as open. Healy-Gardner's bibliography describes a Davis pull request of 18 December as covering ranks up to 34; the main branch at the head we have (a85f9b8, dated 19 December) only claims 28, 30, 32. Unresolved by us |
| r = 36 is impossible | [U] Beckmann's project, v1.0.1 of 19 December, 65 pages. Margin 1.5 percent. No outside check of the proof exists; Healy-Gardner matched the modular rows only. Section 6.3 |
| r = 38 | open. Partial results by Healy-Gardner [HG26c]: at most 3 rook graphs per triangle, some cases closed |
| r = 40, 42 | open |

So the surviving values are {38, 40, 42} if both unrefereed exclusions hold, and {34, 36, 38, 40, 42} on a conservative reading.

Why the method weakens as r grows, roughly: for small r the lattice H (determinant 7^r) is too dense to avoid vectors of norm below 14, given the floors that K must meet and the modular relation between the two theta series. As r grows, H thins out and K (determinant 7^(44 - r)) gets denser, so the minimum of H and the floors on K's short shells both become easy to meet. Healy-Gardner's Theorem 4.7 makes this precise for the system used at rank 36: for r >= 38 that system has explicit non-negative rational solutions with no vectors of norm 14, 16, 18 or 20 at all, so it cannot force a short field [U]. We call this the Healy-Gardner barrier.

Everything local is blind to r in the same way: 2-adic and 7-adic invariants, discriminant forms and Milgram-type conditions take the same values for every even r from 34 to 42 (Afshan waves 28, 128, 140; Djematene's notes; summarised in `notes/survey_2026-12-20_22/attack_surfaces_updated_2026-12-22.md` [N05]).

---

## 6. State of the field on 23 December 2026

Main sources for this section: our survey notes (`MASTER_SYNTHESIS_AND_RESOLUTION_2026-12-22.md` [N01], `ai_era_claims_and_lit_check_2026-12-20.md` [N02], `lit_search_methods_2026-12-22.md` [N03], `attack_surfaces_updated_2026-12-22.md` [N05]), which cite the primary files line by line.

### 6.1 Existence

Open. Brouwer's table, Epoch's page, formal-conjectures and every repository agree. We found no credible construction claim and no credible nonexistence claim. Section 6.6 lists two defective or withdrawn ones, one unreliable repository, and one preprint with "nonexistence" in its title that we have not read.

### 6.2 Automorphism group

Published results [PR, several computer assisted]:

- Wilbrink 1984: no automorphism of order 11 [W84].
- Makhnev and Minakova 2004: restrictions on fixed subgraphs; the order of the group divides 2 * 3^3 * 7 * 11 [MM04].
- Behbahani and Lam 2011: any automorphism of prime order has order 2 or 3 [BL11].
- Crnkovic and Maksimovic 2020: no automorphism group Z6, S3, Z9 or E9 [CM20].
- Cesarz and Woldar 2025, computer free: if 2 divides the group order then the order divides 6; if 7 divides it then the group is Z7 [CW25].

Together these leave only the trivial group, Z2 or Z3.

Order 3 [U, but strong]:

- Djematene, `repos/amazing-source-srg/papers/conway99_order3/preuve_c3.tex`, two pages, no computer. Outline: a counting argument gives at most 3 fixed points, so 0 or 3. With no fixed point, form the 33 x 33 integer quotient Q0 = A0 + A1 + A2 and its twist M0 = A0 + w A1 + w^2 A2 over the Eisenstein integers (w a cube root of unity). The lattices ker(Q0 - 3I) over Z and ker(M0 - 3I) over Z[w] have Gram determinants 7^a 11^b and 7^c. A gluing argument forces b odd, so the first determinant is 2 modulo 3, while the second is 1 modulo 3. Reduction modulo (1 - w) says they must agree modulo 3. The 3-fixed-point case runs the same way.
- We read this proof line by line and found no gap [V, by hand, 22 December].
- Machuca formalised it in Lean 4 (`ConwayLattice/Discriminant.lean`, `Bridge.lean`, `Fixed3Bridge.lean`; theorems `conway_no_z3_fpf`, `conway_no_z3_fixed3`), 0 sorry, standard axioms [LEAN; we read the statements, not the whole bridge from graphs to matrices].
- drkang7 reports an independent orbit-matrix exhaustion for order 3 [U].
- Wu and Peng's paper of 10 December still lists order 3 as open. They did not know of the above. An earlier order-3 claim by tonykoval was retracted by its author.

Order 2 [U, computational]:

- All involutions with 3 or more fixed points are excluded (Lean by Machuca, LRAT proofs by mizopl, hand arguments by Makhnev-Minakova and Djematene).
- The one hard case is an involution with exactly one fixed vertex that swaps the two ends of each of its 7 blades. Profile name (0,7,0). It has 42 orbits on the distance-2 vertices.
- Computations reporting no solution for (0,7,0): Machuca (two separately written C++ engines over 259,111 + 2,848 blocks, about 308 CPU-hours for one run, labelled by him "computationally verified", not "proved"); Djematene (reduction to a 51-vector frame in one of Borcherds's 156 odd unimodular lattices of rank 24, then a search of more than 6,700 CPU-hours; code private); guileen (GPU search, 10.37e12 nodes); Zhang (a direct exclusion note, partly replayed by Beckmann's project).
- What is missing: an end-to-end certificate. mizopl has LRAT proofs for 1,199 of 3,580 orbit classes of this case. Machuca's two engines share pruning rules that are marked PENDING in his Lean development, and their search trees differ on 542 of 2,386 blocks at depth 3 (both still end with no survivor). Our earlier notes said "four independent teams"; that overstates the independence.

Working conclusion used everywhere below: a graph has trivial automorphism group, or at worst the (0,7,0) involution. A construction must be asymmetric. A nonexistence proof cannot quotient by a group.

### 6.3 The r = 36 exclusion in detail

Source: `repos/ibenarb-conway99-research/results/rank36/2026-12-19-v1.0.1/rank36.pdf` (65 pages) and the internal review of 21 December. Our reading: `notes/survey_2026-12-20_22/r36_verification_scope_2026-12-22.md` [N06]. All authors and internal reviewers of that project are AI systems run by one coordinator (Ralph Beckmann), who claims no mathematical authorship.

Structure of the proof:

1. Short fields have entries 0, 1, -1 with bipartite supports, and norm at least 14 (hand).
2. No field of norm 14 (a Fano-plane labelling argument plus a search over 33,508 diagrams).
3. At most 2 rook graphs per triangle at this rank, so G_rook <= 77 (rank tests on local stars; cases d = 3, 4, 6 by computation).
4. Five level-7 lattices are glued (the eigenlattice, A8, sqrt(7) A8 and two binary lattices of determinant 63). This gives 14 linear identities, three of them using harmonic polynomials of degree 2 and 4, and 8 combinatorial inequalities.
5. An explicit integer combination gives 588816548047728 K(0,16) + 97322540298984 K(0,18) >= 1217177783118513216, where K(0,n) counts fields of norm n.
6. Branch A, no field of norm 16: then the number b of norm-18 fields up to sign is at least 6,254, while a packing argument gives b <= 6,160. The margin is 94, that is 1.5 percent.
7. Branch B, some field of norm 16: its support is classified (5 shapes) and each is shown not to extend. This is the heavy computation: 52,047 intervals, 7.46e9 labelled graphs on 35 vertices, 806 million pass a filter, 480 survive, and those are killed by F7 rank tests on 1,059,791 extensions.

What we checked [V]: the arithmetic of step 6 (6,254 and the shortfall at 6,160); a nine-row enumeration table in their section 5.8, reproduced by a 30-line script written from the text; several constants by hand. We found no error and no circularity. We did not check the counting arguments of step 4 (about 30 dense pages) or any search.

Weak points, as we see them:

- Several searches were not re-run for the release, and between the 35-vertex filter and the 480 survivors no second implementation exists.
- The internal review caught a near-miss false symmetry in the record of the 480 survivors.
- The margin is 1.5 percent, so one wrong row or inequality kills branch A.
- Healy-Gardner independently re-derived the modular rows (225 of 225 entries of 13 rows match) but not the counting rows, and he calls a line-by-line outside verification of this proof the highest-value open check at rank 36.
- Their code needs x86 AVX2 and does not run on our machine. A real check means reimplementation.

Our estimate of an independent check: about a week part-time for a useful partial check (recompute the 14 rows, referee the 8 inequalities, redo the endpoint on the 480), three to four weeks for all of it. CPU is not the obstacle (about 36 core-hours for the heavy part at their speed).

### 6.4 Counting bounds

All symmetry free. Most are unrefereed. They are successive improvements, not disagreements.

| Quantity | Best bound | Chain and sources |
|---|---|---|
| Prisms P | P <= 852 (two independent derivations), so N2 >= 1,602 and H6 >= 210,888. 851 and 850 are claimed | 1,150 (Afshan) -> 1,100 (Rannou, two Lean developments) -> 990 (Davis) -> 981 (Wu-Peng) -> 852 (Buchanan note 7 and Pedrero ch. 07 independently, a finite check over 283 patterns). 851 (Zhang) and 850 with an extra shell audit (Pedrero). 792 at r = 36 only (Healy-Gardner) |
| N2 > 0 | some disjoint triangle pair has exactly 2 joining edges | Makhnev [PR], as cited by Healy-Gardner |
| Rook graphs G_rook | G_rook <= 97 | 231 (published, [ILM25]) -> 126 (Pedrero) -> 120 (Davis) -> 108 (Wu-Peng) -> 107 (drkang7) -> 102, 98, 97 (Buchanan notes 2, 5, 8). Zhang claims 64 (seen only as a citation). At r = 36: at most 33 (Healy-Gardner) |
| Rook graphs through a vertex | at most 13 | 15 (Davis), 14 (drkang7), 13 (Wu-Peng) |
| Rook graphs on a triangle d(T) | at most 4 | Wu-Peng, uses their six-prism exclusion, which rests on a large computation. Rank-conditional: at most 3 at r = 38 (Healy-Gardner), at most 2 at r = 36 (Beckmann), at most 1 at r = 36 (Healy-Gardner's second paper) |
| q(T) | in {0..10, 12} | elementary |
| Root triangles with small invariants | at least 7 triangles with d <= 2 and q <= 10 | Wu-Peng |
| Independence number | at most 22; every root has a 14-coclique (Davis); a 15-coclique at 46 or more roots (Pedrero ch. 08) | Hoffman; [U] |
| rank over F3 of the point-triangle incidence | at least 90 | Pedrero ch. 05 |
| Percolating non-adjacent pairs | at least 2,232 | drkang7; 2,214 Wu-Peng |
| Short fields | norm >= 14; at most 792 of norm 14 and 18,708 of norm 16 | Davis `cube_shells.md` |
| Forbidden induced subgraphs | K3 x K3 minus an edge; H(3,3) | the first is the "deleted rook" rule, section 9.9; Pedrero ch. 06 |
| Structures excluded | 4-cycle-consistent edge orientation; equitable partition into 33 triples; Cayley graphs on groups of order 99 | Pedrero ch. 04; Afshan; mizopl |

Important negative fact: P = 0 is not excluded, G_rook = 0 is not excluded, and no prism, rook graph, 22-coclique or transverse triangle is known to be forced.

### 6.5 Relaxations known to be feasible

| Relaxation | Who | Outcome |
|---|---|---|
| Rooted 3-point and 4-point Boolean moment relaxations on the 84 outer labels of a vertex, also for the involution and order-3 quotients | Wu-Peng [WP26b] | exact rational feasible points, covering the whole triangle of edge-type counts |
| Multipoint spherical SDP with induced-subgraph counting (Liao-Yu style), orders 4 to 9, both eigenspaces, with pair-flag blocks and integer moment cuts | Healy-Gardner [HG26a] | feasible. At order 8 only P <= 1,337. At order 9 an integer witness passes all 3,510 blocks and 13,315 cuts. His explanation: at least eigenvalue -4 the relevant Gram has even norms with minimum 4, so the short-vector cuts that drive the published least-eigenvalue -3 exclusions never fire |
| Pure multipoint spherical bound | Liao-Yu's own table [LY26] | certified bound exactly 99 at levels 2 to 6 |
| Counts of induced subgraphs up to order 10; decks of order 6 and 7; order 8 and 9 LPs | Davis, Afshan, Pedrero, Djematene | integer witnesses exist |
| Scalar theta series of weight 22 at level 7 | Davis, Pedrero, Afshan | feasible for r from 34 or 36 up |
| Harmonic theta series (degrees 4 to 8, triangle frame; up to 12 with the point frame) | Davis | feasible or undecided at r = 34 to 42. We re-ran degrees 4 to 10 with four frames on 23 December: feasible (section 9.12) |
| Jacobi forms of index 10 and 70 | Afshan | feasible |
| Weight enumerators of the F7 and F3 codes | Afshan | actual codes exist with every tested enumerator |
| One-point Terwilliger SDP on signed edges; triple-count tensor on triangles | Afshan waves 62, 51; Djematene C1 notes | feasible |
| Two-point Gegenbauer on the 231 triangle vectors to degree 60 | Afshan wave 20; ours to degree 60 | only P <= 1,155 |
| Three-point SDP on the 231 triangle vectors at P = 0, with exact triangle identities | ours, 23 December | feasible (section 9.12) |

### 6.6 Defective or withdrawn nonexistence claims

- Ishihara, JSAI SIG-AGI-021-01 (July 2022), Theorem 28. Its equation (88) assumes a uniform residual degree that is false: 20 of the outer labels give one outer common neighbour, not two. Found by Afshan's and Davis's audits and by Pedrero ch. 09. We did not re-derive it. PDF in `papers/ishihara_2022_jsai_sig-agi-021-01.pdf`.
- Natal and Al-saadi, arXiv 2610.16266 v1 (12 October 2026) claimed nonexistence through a bound of 55 on a triangle count. Withdrawn by the authors and replaced on 24 October by v2, a structural result (a forced spanning subgraph with 189 edges) [U].
- Baker, arXiv 2610.22299, is titled "On the nonexistence of Conway's 99-graph" in Wu-Peng's bibliography. Our notes record it as bounds on induced subgraphs generalising Lou-Murin, read by an agent only. Treat the title with care and read it before citing.
- A repository `LainVs/open-conjectures-lean4` makes false statements about this problem. Unreliable.

### 6.7 Who is who

Local clones are shallow, taken 20 to 23 December 2026. "Commit" is the head we have.

| Handle / author | Source | Local path | Commit | Main content | Status |
|---|---|---|---|---|---|
| Djematene (`amazing-source`) | github.com/amazing-source/strongly-regular-graphs-research; Zenodo 10.5281/zenodo.23305123 and, for the eight 243-graphs, 10.5281/zenodo.25077279 | `repos/amazing-source-srg` | 364592c, 11 Dec | order 3 by hand; order 2 by lattice search; order 7; the seven new 243-graphs; rank bound 42 by genus; a separate notes repo `conway99-c1` (French) with RRR experiments and the "floors, no ceilings" diagnosis | [U]; Lean and search code private. 243-graphs [V] |
| Machuca | github.com/antoniomachuca/conway-99-graph; Zenodo 10.5281/zenodo.25162877 | `repos/antoniomachuca-conway99` (sparse) | 61a0868, 13 Dec | Lean 4: order 3, order 11, r even and <= 42, involution reductions; two C++ engines for (0,7,0) | [LEAN] for the Lean parts; involution "computationally verified" |
| Davis (`1337isnot1337`) | github.com/1337isnot1337/conway-99 | `repos/1337isnot1337-conway-99` | a85f9b8, 19 Dec | theta certificates for r <= 32; shortest-vector lemmas; rook graph and prism bounds; harmonic theta scripts; coclique work | [U]; one Lean file checked by us for arithmetic only. No licence file |
| Pedrero (`harrisonpedrero`) | github.com/harrisonpedrero/conway-99-graph | `repos/harrisonpedrero-conway99` | d867fb0, 6 Dec | ten proof chapters with verifiers: equivalences, F3 rank, r = 34, 15-coclique and rank-32 lattice, P <= 850, a 202-triangle packing, why local search stalls | [U] |
| Buchanan | github.com/andrew-buchanan/Conway99; anselan.com/conway99 | `repos/andrew-buchanan-Conway99` | 7697199, 17 Dec | G_rook <= 97; N2 >= 1,602; rank-34 companion lattice | [U], with programs |
| Afshan (`YesterdaysLemon`) | github.com/YesterdaysLemon/conway-99-research | `repos/conway-99-research` | 85e705c, 30 Jul | a 200-wave multi-agent ledger: lattice language, codes, flags, the prism-free endpoint, many failed routes with reasons | [U]; several floating-point "infeasible" reports in it were later found false by its own verifiers |
| Beckmann (`ibenarb`) | github.com/ibenarb/conway99-research | `repos/ibenarb-conway99-research` | fd799ed, 21 Dec | r = 36 exclusion | [U]; section 6.3 |
| Wu and Peng (`zxcipo753`) | github.com/zxcipo753/conway99-symmetry-free-exclusions, Zenodo 10.5281/zenodo.24834120; and "Automorphisms and four-point semidefinite relaxations", Zenodo 10.5281/zenodo.25038248 | `repos/wupeng-symmetry-free`; `papers/wu_peng_2026-12_automorphisms_sdp_source.tex` | 2f75a9f, 5 Dec | census of triangle layers; six-prism exclusion; G_rook <= 108; rooted SDP feasibility | [U]; the most careful source on layers. Appendix B |
| Healy-Gardner | Zenodo 10.5281/zenodo.24763240 (4 Dec), 25149754 (13 Dec), 25484855 (21 Dec) | `papers/healygardner_2026_sdp_p9.pdf`, `papers/healygardner_2026_rank38.pdf` | | SDP barriers to order 9; rank 36 and 38 partial results; barrier theorem | [U] |
| Zhang (`mxym`) | github.com/mxym/math | not cloned | | involution note; G_rook <= 64; marked lattices | [U], seen through citations |
| mizopl | github.com/mizopl/conway-99-graph | snapshot of README only | | LRAT proofs for involution profiles; order 7 | [U] |
| Rannou (`Math680`) | github.com/Math680/conway99-minimal-lean | snapshot of README only | | Lean: N2 + 3 N3 = 4158, N2 >= 858; a rank-44 determinant-49 lattice | [LEAN] by author |
| drkang7 | github.com/drkang7/math-preprints-and-certificates | snapshot | | order 3; G_rook <= 107; percolation | [U] |
| guileen | github.com/guileen/formal-math | snapshot | | GPU involution search | [U] |
| Thakkar and Severini | arXiv 2608.11211 v3 | `papers/2608.11211_thakkar_severini.pdf` | | 84-vertex reduction; circulant ceiling; partial scores | arXiv |
| Doguqann | github.com/Doguqann/conway99-partial-record | snapshot; graph in `graphs/near_miss_99/archive/S005613_*` | | partial score 3811 | public record before ours |
| Natal and Al-saadi | arXiv 2610.16266 v2 | `papers/2610.16266_spanning_subgraph.pdf` | | forced 189-edge spanning subgraph | arXiv |
| Reimbayev | arXiv 2508.03377; arXiv 2409.10620 | `papers/2508.03377_reimbayev.pdf` | | induced subgraphs of order up to 6; hexagon bound | arXiv / journal |
| Keramatipour | arXiv 2604.23037 | `papers/2604.23037_keramatipour.pdf` | | SAT encodings; reports exhaustive SAT out of reach | thesis |
| GrayTaylor | github.com/GrayTaylor/conway99 | `repos/GrayTaylor-conway99` | 68a9f2d, 2021 | notebooks on neighbourhoods of an edge | old |

README snapshots of 14 repositories as of 20 December exist in the folder edition only.

---

## 7. What other groups tried that did not work

Compiled on 22 December by text reading only (`notes/survey_2026-12-20_22/failed_routes_ledger_2026-12-22.md` [N04], which gives a file path for every row). Numbers are as the sources state them. Shorthand: YL = Afshan's repository (wNN = wave NN), HP = Pedrero, CD = Davis, DJ = Djematene, AM = Machuca, AB = Buchanan, WP = Wu-Peng.

### 7.1 Local search and construction

| Method (who) | Result |
|---|---|
| Orbit tabu in Z/33 then Z/11 (Thakkar-Severini) | 3795 of 4950. A true graph cannot have such symmetry |
| 2-switch tabu without symmetry (Doguqann) | 3811, no improving move at depth 2 or 3 |
| Kempe chains, ruin and recreate, CP-SAT neighbourhoods, GPU tempering, a 231-triple model, several small groups (Doguqann) | all at most 3811 |
| Douglas-Rachford spectral projection (Doguqann) | 35 percent |
| RRR projection method on adjacency, on the rooted 84-vertex form and on the line form (DJ, C1 notes) | finds Hoffman-Singleton in under 2 s and Gewirtz in 82 s; fails srg(81,20,1,6) in 10 minutes; nothing at 99 |
| Triangle packing with 5-for-6 trades (HP) | 202 of 231 triangles, locally optimal. Any 14-regular change inside 10 or fewer vertices breaks at least 88 pairs |
| Low-rank 12-regular graphs on 84 vertices (HP) | best rank((T-3I)(T+4I)) is 32, 35, 83 against a target of 14 |
| Special roots: 21 rook graphs at a root, 17 at a root; a C7-symmetric involution quotient (CD) | excluded, but only those special shapes |
| Linear extensions of C4 x K3, coupled design swaps, triangle-factor search (YL w33, w35, w60, w105 to w110, w151) | stall or timeout |
| Random sampling of local ranks (YL w40, w43) | missed hundreds of witnesses later found exhaustively. Random sampling misleads here |

### 7.2 SAT, CP, MILP, exhaustive

| Method | Result |
|---|---|
| Rooted encodings, 78 cases (YL w5, w6); proof-producing full target; prism-free branches | UNKNOWN or no conclusion within budgets |
| Branch 15 propagation and F2 polynomial calculus (YL w39 to w55) | 830 forced variables, no contradiction; a degree-4 barrier |
| Full prism clause family (YL w38) | 24.4e9 clauses, never run |
| 36 x 60 binary factorisation of a forced Gram at one layer (YL w149) | unknown after 60 s and 120 s; only attempt |
| Order-3 fixed-point-free by SAT (AM; Thakkar-Severini CP-SAT) | no verdict; replaced by the determinant proof |
| Stage-1 exact cover at five q = 10 layers (WP, CP-SAT, 90 s) | UNKNOWN on all five |
| Keramatipour's SAT study | behaves like exhaustive search; out of reach |

### 7.3 LP, SDP, flags, Terwilliger

See section 6.5. Extra details: rooted flag moments with 1, 3 and 5 roots did not converge and sat on a numerical boundary (YL w45 to w53); an order-8 pair-root flag programme stalled, and a coupled conic dual (YL w163) was drafted and never executed; a triangle-root 36 x 36 Gram was feasible with rank 32 (YL w149).

### 7.4 Lattices, theta series, modular forms

| Method | Result |
|---|---|
| Scalar theta, weight 22 on Gamma_0(7) (CD, HP, ProofAtlas) | excludes r <= 32; HP also 34; 36 to 42 feasible |
| Averaged maximal extensions, r = 34 to 40 (CD) | rationally feasible |
| Harmonic theta along the triangle frame, degree 4, and degrees to 8 (CD) | feasible at r = 34 to 42 |
| Same with triangle and point frames, degree to 12, order 22 (CD) | Z3 returned unknown at all five ranks |
| Nine-coset determinant-49 extension with harmonics (CD) | exact feasible at 34; feasible or timeout at 42 |
| Positive (eigenvalue 3) glued lattice of determinant 11 (CD) | necessary conditions only |
| Degree-4 harmonic and Fricke LP for short vectors (YL w90, w96) | bound 2.46e8 against a need near 5,868: four orders too weak |
| Level-7 formal theta rows to q^1000; Jacobi forms (YL) | feasible |
| Root lattices, A2 frames, determinant-729 cases (YL w24 to w34) | only special shapes excluded |
| Smith forms, discriminant forms, Milgram, genus, local 7-adic signs (YL, DJ) | give "r even and at most 42" and floors only. DJ: "no ceiling on torsion known" |
| Rank-32 even unimodular gluing from a 15-coclique (HP ch. 08) | built; no test run on it by them. Our Venkov check: section 9.5 |
| Roots in a rank-34 companion lattice (AB) | at most 912 roots; no exclusion |

### 7.5 Codes and p-ranks

MacWilliams LPs for the [231, r] code over F7, binary, Z4, GF(4) and interlace enumerators, ternary polar geometry at the prism-free endpoint, Schur squares (YL w46 to w180): feasible, timeouts, or bounds with slack. F3 rank at least 90 is a bound, not a contradiction (HP ch. 05).

### 7.6 Counting identities and structure

Permutation parity, Euler characteristic of surfaces, percolation, 4-cycle imbalance, hypergraph spectra, cube and Wagner cuts, a long cover-counting chain at the endpoint (YL w186 to w203), fourth traces of star projectors: all consistent or stalled. Rook-graph and prism counting gives better and better bounds and no contradiction.

Design side: a coclique of size 22 would give a 2-(22,4,2) design in which no two blocks share 3 points. Such designs exist in general (Gronau and Mullin 1992), so the design alone is no obstruction. Only completions with an 11-fold symmetry were excluded (CD). A cyclic design exists and whether it completes is open (YL wave 3). A coclique of size 22 is not known to be forced.

Transfer of the Wilbrink-Brouwer proof for (57,14,1,4): does not work. Its prism lemma has slack 30 at 99 and its pigeonhole step meets equality (84 = 84). Details in `notes/survey_2026-12-20_22/lit_search_methods_2026-12-22.md` [N03], section 6.

### 7.7 Things that were said to be untried and are not

- "Nobody ran continuous projection methods": false. Doguqann and Djematene did; we did the Seidel form (section 9.4).
- "Harmonic theta series are untried": false. Davis ran them, and Beckmann's rank-36 proof uses three harmonic relations.
- "A 5- or 6-point SDP on 99 is untried": false. Healy-Gardner went to order 9.
- "The 231-triangle signed operator Z is new": false. Afshan wave 38 has Z^2 + 13Z - 68I = 0 and its traces; wave 51 and Djematene tested triangle triples linearly. Our PSD version is in section 9.12.

---

## 8. Why it is hard

These are the recurring reasons that attacks fail. A new idea has to get past at least one of them.

1. Floors, no ceilings (Djematene's phrase). Every known lemma is an upper bound on P, an upper bound on G_rook or a lower bound on r. No known lemma excludes the extreme profile P = 0, G_rook = 0, r = 42, trivial group (nobody has assembled every bound at that one point; see question 6 in section 11.4). Nothing known forces a prism, a rook graph, a short field, a large coclique or r < 42. A graph with that profile would look as unstructured as an srg can.
2. Even norms with minimum 4. At least eigenvalue -4 the natural integral Gram on small vertex sets has even norms and minimum 4, so there are no norm-2 vectors and no forced unique extensions through order 9. This is Healy-Gardner's explanation for why the SDP-plus-counting method that excluded ten other parameter sets in 2026 does nothing here.
3. The rank ladder runs out of force. The theta method needs a lattice that is too thin or too dense. At r >= 38 neither is forced (section 5).
4. Local arithmetic does not see r. Genus, discriminant form and local symbols agree for all even r from 34 to 42.
5. No symmetry. There is no group to reduce a search or a proof by.
6. Rigidity under local moves. Pedrero: any degree-preserving change inside 10 or fewer vertices breaks at least 88 pair constraints. Near-miss graphs are not near in any useful sense (section 9.6).
7. Overdetermined but uncountable. Our measurements (sections 9.9 to 9.11): a triangle layer plus 6 to 9 outer vertices already determines everything, and a heuristic count gives about 1e-26 expected completions per layer. But showing that one layer has none costs 1e7 to 1e13 search nodes, and there are 1.4e11 layers.
8. At P = 0 the triangle vectors look like generic points. Every Gegenbauer sum of degree 3 to 60 on the 231 triangle vectors lies between 0.98 and 1.06, where generic points give 1 (section 9.12).

---

## 9. Our own work, 20 to 23 December 2026

Two agents worked for the same user. "We" is the main session (Claude). "agy" is a second agent (Google antigravity) that worked in `sprints_agy/` in parallel and sometimes imported our verifier and harness. Its reports are notes [N38] to [N41].

### 9.1 Timeline

| Date | What |
|---|---|
| 20 Dec | Check of AI-era claims across about 20 repositories (`ai_era_claims_and_lit_check_2026-12-20.md` [N02]). README snapshots frozen. |
| 21 Dec | Literature survey; papers downloaded; repositories cloned. |
| 22 Dec | Master synthesis resolving disagreements between sources. Hand audit of the order-3 proof. Verification of the eight 243-graphs. A handoff prompt sent to two outside review models, whose ideas ([N17], [N18]) were then checked against prior work ([N08]), against the mathematics ([N07]) and against a ledger of failed routes ([N04]). Targeted literature search on methods. Three quick experiments (Seidel RRR, the S_opp operator, a Venkov identity) and an audit of them. Scope of an r = 36 check. Record search: a 14-regular graph with CAISc score 4070. A three-hour search loop in two rounds (19 sprints). agy's sprints 1 to 10 in parallel (its report covers 1 to 9). |
| 23 Dec | L1 test of agy's plan (nothing below 1298). Two structural probes. Exhaustive-search pilot: knowledge base, equations, measurements. A 25-minute decider loop (5 sprints, 0 layers decided). Structural analysis of a layer. agy's C engine decides two layers under r <= 38. Triangle SDP and harmonic theta tests (both feasible). This handoff. |

Both lines of work are stopped. The search loop ended on 22 December at its time cap with no improvement after its tenth sprint, and the user chose not to restart it. The decider loop was stopped on 23 December at the user's request, when nothing was close.

### 9.2 Audits and independent checks

- The eight srg(243,22,1,2) graphs: verified (section 4). This corrects the old belief, repeated on some problem pages, that the Berlekamp-van Lint-Seidel graph is unique.
- Order-3 proof: read line by line, no gap found (section 6.2).
- Davis's `Conway99LevelSeven.lean`: `lean --trust=0` passes on Lean 4.35.0-rc2. Scope caveat in section 5.
- Wu-Peng layer screens: we re-derived the quota rules Q1, Q2 and the two deleted-rook patterns from the paper and compared a uniform sampler of 1,258,100 labelled layers with their exact labelled pass rates: 0.788316 / 0.770955 / 0.762518 against 0.787905 / 0.770552 / 0.762044. Agreement within about one standard error [V]. The balanced-cut step (0.09 percent) is below our sampling resolution and unverified.
- The layer formula M = 12I + 2J - A_S - A_S^2 - J_br and the layer equations: verified on three 243-graphs [V] (`code/exhaustive_pilot/identities.py`). On K3 x K3 the formula gives M = 0, as it must since there is no outer layer (a scratch check, not in the folder).
- r = 36 proof: partial checks listed in section 6.3.
- A small new observation [D]: in Afshan's wave 140, an Arf-type sign was left undetermined. Because det L = 9 * 7^r with r even is 1 modulo 8, the sign is fixed (the "plus" branch of his waves 137 and 140 is impossible). It removes a case from his analysis and nothing more. Details: `attack_surfaces_updated_2026-12-22.md` [N05], key corrections, item 2.
- An observation on Davis's scripts: `harmonic_theta.py` and two others still use older bounds (at most 990 and 148,995 fields of norm 14 and 16) where his own later note has 792 and 18,708, and `positive_theta.py` uses P <= 1,386 where 852 is available. Tighter inputs could sharpen his LPs. We did not change his code when we ran it.

### 9.3 Checks of operators proposed by outside reviews

Two outside models proposed attack ideas built on a few operators. We checked every claimed identity on K3 x K3 and on the eight 243-graphs (`code/identity_check/`, results in `res.json`; write-up `review_identities_check_2026-12-22.md` [N07]).

- Triangle operators. With N the point-triangle incidence, M_T = N^T A N - 6I - 4L counts joining edges between disjoint triangles, and Z = 2 A_3 + A_2 - A_0 (A_i = disjoint pairs joined by i edges). Both are polynomials in N^T N, so their spectra are fixed by the parameters and carry no information beyond P. At 99, Z has exactly two eigenvalues, 4 (187 times) and -17 (44 times). This two-eigenvalue property is a coincidence of 99 (it needs the positive eigenvalue to be 3); at 243 Z has four eigenvalues. It only becomes a strong structure when P = 0, where Z has entries 0, +1, -1.
- The signed opposite-edge operator S_opp. A 693 x 693 symmetric matrix on edges: two edges are related when they are opposite sides of an induced 4-cycle, with a sign from a fixed orientation. Each edge has 12 such partners. With D the oriented vertex-edge incidence, D S_opp = (A + I) D [V]. tr(S_opp^3) = 6 P [V]. tr(S_opp^4) is a new invariant: over the eight 243-graphs it is not a function of P, G_rook and F3 ranks [V]. But the simplest use fails: the moment (Hankel) lower bound on tr(S_opp^4) at 99 is about 101,000 to 103,000 for P between 0 and 852, far below the trivial count 191,268, so nothing is forced [D]. Nobody else has studied this operator. Using it would need a full SDP on the 693-dimensional edge space.
- A warning we produced ourselves: a count of "twisted prisms" (prisms where a sign product is negative) depends on vertex labels. The same graph gave 558, 1,566, 1,606 and 1,586 under relabellings. Only products of signs around closed loops can be invariant (`experiments_audit_2026-12-22.md` [N10]).

What became of each idea from the two outside reviews (their texts are notes [N17] and [N18]):

| Proposed idea | Outcome |
|---|---|
| Projection method (RRR, Douglas-Rachford) on the Seidel switching class | run; plain form dead (section 9.4). Djematene and Doguqann had run other forms earlier |
| The signed triangle graph Z and a three-triangle relaxation at P = 0 | linear versions were already feasible (Afshan waves 38, 51; Djematene); the positive-semidefinite version is feasible too (section 9.12) |
| The signed edge operator S_opp | identities true; trace bounds do not bind; an edge-space SDP is untried (route M8) |
| Cusp forms with no Eisenstein part: degree-4 harmonic theta of the eigenlattice | feasible (Davis; section 9.12) |
| Venkov identities and Siegel forms on the rank-32 lattice | degree-2 identity vacuous without roots (section 9.5); genus 2 untried (route M9) |
| Vector-valued forms on the determinant-126 lattice | untried (route M9) |
| 5- and 6-point SDP on the 99 equiangular lines | closed by others: Healy-Gardner to order 9; line bounds cannot work (section 3) |
| Audits and a Lean formalisation of the order-3 proof | open (routes V4, V5) |

### 9.4 Projection methods (RRR)

Idea: alternate projections between "symmetric matrices with entries plus or minus 1 and zero diagonal" and "matrices with the Seidel spectrum" (formulation 2 of section 3), with the RRR update x += beta (P_B(2 P_A(x) - x) - P_A(x)). Code: `code/rrr/rrr_seidel.cpp`. A run counts as solved only after an exact integer check.

| Target | Result |
|---|---|
| srg(27,10,1,5), srg(50,7,0,1) Hoffman-Singleton | solved 5 of 5 in milliseconds |
| srg(35,16,6,8), srg(56,10,0,2) Gewirtz, srg(81,20,1,6) Brouwer-Haemers | 0 solved in the budgets tried (minutes) |
| srg(99,14,1,2) | 0 solved; the gap between the two projections plateaus near 22.9 |

The agreed kill test was srg(81,20,1,6), and it failed. Budgets were short (about 6 minutes per graph), so this kills the plain method, not every projection method. Djematene's 0/1 variant solved Gewirtz where ours did not, and also failed at 81. Any further attempt should first solve srg(35), srg(56) and srg(81).

### 9.5 A Venkov-type identity on the rank-32 lattice

For Pedrero's even unimodular lattice of rank 32 (formulation 7), the theta series is fixed by the number N_2 of roots: the numbers of vectors of norm 4 and 6 are 146,880 + 216 N_2 and 64,757,760 - 3,348 N_2, and the degree-2 harmonic identity reads: sum over norm-4 vectors x of (x.y)^2 = |y|^2 (18,360 + 60 N_2) - 528 * sum over roots x of (x.y)^2 [V, exact arithmetic]. For a lattice with no roots the right side is trivially non-negative, so the identity gives nothing unless one first proves that roots with a large projection on a specific sublattice must occur. Dead as it stands. Genus-2 Siegel forms and vector-valued forms on the determinant-126 lattice were not tried by anyone.

### 9.6 Near-miss search

This is the part of the work with the most compute and the least bearing on existence. It is recorded so that nobody repeats it.

Metrics (`code/verifier/METRIC.md`, frozen 22 December). For a 99-vertex graph let e_ij = (common neighbours of i, j) - target, target 1 if adjacent and 2 if not, and d_i = degree - 14.

- CAISc = number of satisfied constraints out of 4,950 (99 degrees plus 4,851 pairs). This is the score on the CAISc 2026 verifiable-problems page. It has a known flaw: a graph that is not 14-regular can score 3,888, above every honest record, so scores are only comparable among 14-regular graphs (stated in Thakkar-Severini v3, page 2).
- L1 = sum |e_ij| + sum |d_i| (suggested by Adrien Bouchet).
- L2SQ = sum e_ij^2 + sum d_i^2. For 14-regular graphs 2 * L2SQ is the squared Frobenius norm of A^2 + A - 12I - 2J, an exact spectral distance.
- SCORE = (4950 - CAISc) + L1 + L2SQ. Zero exactly for a true graph, and convex in the errors.

Records among 14-regular graphs, all re-scored by us with `tools/check_graph.py` [V]:

| What | Value | File under `graphs/near_miss_99/` | Family | eig > 3 | triangles | 7K2 nbhds |
|---|---|---|---|---|---|---|
| Public record before us (Doguqann, 27 Nov) | CAISc 3811 | `archive/S005613_C3811_*` | none (from a Z/11 graph by 2-switches) | 34 | 385 | 0 |
| Public (Thakkar-Severini v3) | CAISc 3795 | `archive/S005665_C3795_*` | Z/11 | 34 | 385 | 0 |
| Our CAISc best | 4070 | `archive/S007766_C4070_*`, `S008822_*`, `S007414_*` | cyclic group of order 44, vertex orbits 44 + 44 + 11 | 24 to 32 | 286 to 330 | 0 |
| Highest CAISc on file [agy] | 4134 | `archive/S004836_C4134_*` | Z/3 x Z/12 on a triangle frame | 23 | 323 | 0 |
| Lowest L1 | 1298 (CAISc 3839) | `archive/S004103_C3839_*` | order 44, orbits 44 + 44 + 11 | 32 | 242 | 44 |
| Lowest SCORE and L2SQ | 4074 and 1428 (CAISc 3648, L1 1344) | three non-isomorphic graphs `archive/S004074_*` | a group of order 42 acting on a forced perfect vertex and its 84 labelled second neighbours | 13, 16, 31 | 245, 245, 273 | 15, 15, 1 |
| Most vertices with a 7K2 neighbourhood [agy; from its last sprint, which its report does not cover] | 90 of 99 | `agy_extra/g90_z90_45-45-9_gls_S.edges` | order 90, orbits 45 + 45 + 9 | 24 | 234 | 90 |
| Second most [agy] | 81 of 99, with 684 of 693 edges in exactly one triangle | `agy_extra/eq_z3z3z6_27-27-27-18_C.edges` | Z/3 x Z/3 x Z/6 | 17 | 255 | 81 |
| Fewest eigenvalues above 3 among decent graphs [agy] | 10 | `agy_extra/eq_z2e3z3e2_72-18-9_C.edges` | order 72 | 10 | 153 | 9 |

No web check for newer public records was made after 22 December. If these are ever quoted, say "beats the 3811 record we know of".

What the search taught:

1. From random starts without symmetry, 2-switch annealing tops out near CAISc 3,100 to 3,200. Every graph above 3,800 comes from imposing a group, and a true graph can have none.
2. Relaxing the symmetry never helped. From the best symmetric graphs, annealing under subgroups, free 2-switches, ruin and recreate on 12 to 45 vertices, crossover populations and exact CP-SAT neighbourhoods (up to 110 free orbit variables) found nothing better. The three 4074 graphs are strict local optima under all 12,203,030 swaps of 1, 2 or 3 orbits for 1, 2 or 3 [agy].
3. Exact optimisation could not certify anything: CP-SAT on the order-44 space left a bound of 396 against 4103, and on the order-42 frame space 504 against 4074.
4. Forcing a vertex and all 14 of its neighbours to have exact rows, under the same groups, is a linear condition that CP-SAT can enumerate. The exact optimum is then much worse (SCORE 5,082 and up). Perfect local structure and good global score pull against each other under symmetry.
5. A higher score is not closer in the spectrum. Every near-miss has between 10 and 34 eigenvalues above 3; a true graph has one. The 4070 graphs earn their points on non-adjacent pairs while 264 to 396 non-adjacent pairs have no common neighbour at all.
6. Errors are spread evenly. No large region of any near-miss is correct.
7. A screen of about 1,500 other orbit structures (10 to 40 s each) found nothing better, and neither did agy's screen of 16 of the 39 subgroups it enumerated in the signed-permutation group on 7 blades. Short screens are weak evidence for groups with many orbit variables.

The loop itself: 19 sprints in two three-hour rounds with a frozen verifier and an archive with a Pareto front (`notes/search/SEARCH_LOOP_STATE.md` [N33], `SEARCH_LOOP_LEDGER.tsv` [N34]). Only one sprint (parallel tempering in the order-42 frame space) produced a new best SCORE. Useful engines: `code/search_record/search.c` (orbit annealing; reproduces 4070 in 60 s), `code/search_loop/gsa.c` (rows of A^2 only for orbit representatives, over a million moves per second), `pt.c` (parallel tempering), agy's `pt_gls_l1.c` (constraint-weighted tempering aimed at L1; finds the 4074 graph in under a second).

L1 test, 23 December (`notes/search/L1_TEST_RESULT.md` [N35]). agy wrote a plan to push L1 below 1298 by splitting the order-44 symmetry and repairing one block. We tested its best ideas for an hour: order-44 control runs, V4 x Z/11, D22, Dic11, warm starts in Z/22 and Z/11, the order-36 and order-42 families, and exact CP-SAT neighbourhoods. Nothing below 1298. One exact result: with everything outside the last 11-vertex orbit fixed, all 166,375 Z/22-invariant rewirings of that block were enumerated; the original is the unique minimum (1298) and the next value is 1540. So splitting Z/44 to Z/22 cannot repair that block. Two errors in the plan were found: a CP-SAT linearisation `w + 2A + C >= 2` is infeasible at A = C = 0 and should be `2w + 2A + C >= 2`; and file names of the form `subK.gens` mean "generated by g^K", so `sub2` is Z/22, not Z/2.

Verdict: partial scores are a different problem from existence. The best graphs sit in symmetric families that a true graph cannot belong to, and nothing connects them to an asymmetric solution.

### 9.7 Trades at 243

`code/srg243_trades/`. A SAT engine (`engine.py`, pysat) re-solves a chosen set of free edges of a known 243-graph under the full srg constraints, to look for a ninth graph and to learn what radius of change is needed to move between graphs. Runs: neighbourhood searches seeded from the kernel of the incidence matrix over F3 (`lns.py`), a search under an order-11 symmetry plus one extra permutation (`fix.py`), Cayley and semiregular families (`cay.c`, `runcay.py`, `gen2.py` with their logs), and the outer-layer experiment described in section 4 (`far.py`). No new graph was found in any run (the pool stayed at the eight known graphs) [V, logs in the folder]. The one structural finding is the shared layer between bvls243 and twin243.

### 9.8 Two structural probes (23 December)

`notes/search/STRUCTURE_PROBE_NOTES.md` [N36], code in `code/structure_probe/`.

- Eleven disjoint rook graphs. A vertex outside a rook graph sees exactly one of its 9 vertices, so 11 disjoint rook graphs would partition the 99 vertices with a perfect matching between every two. The conditions reduce to permutation matrices P_ij with sum over k of P_ik P_kj = 2J - P_ij - R P_ij - P_ij R (R the rook graph). Davis excluded the case of affine matchings; Pedrero showed at most 4 mutually anti-isomorphic disjoint rook graphs. The general case is open. Annealing inside this space reached CAISc 3,021 to 3,039 in 55 s, no better than free search (3,061). The ansatz does not make search easier.
- A coclique of size 22. The 77 outside vertices are then blocks of a 2-(22,4,2) design with no two blocks sharing 3 points, and the outside graph D satisfies (D + I) N = 2J and (D^2 + D)_{ww'} = 2 - |w meet w'|. We derived: D has spectrum 10, -1 (21 times), 3 (33 times), -4 (22 times); it contains 77 triangles; every rook graph meets the coclique in exactly 2 points [D]. Cyclic designs on Z11 x {0,1} are easy to generate; for two of them the linear part has a fractional solution and CP-SAT returned UNKNOWN on the full problem in 60 s. Not a quick lottery. It would need a dedicated solver, and a negative answer would only give independence number at most 21.

### 9.9 Exhaustive search rooted at a triangle: the set-up

Plan and knowledge base: `notes/exhaustive_2026-12-23/PLAN.md` [N22], `FACTS.md` [N24] (about 80 pruning facts with proof status and a "safe to prune with" column), `WUPENG_PIPELINE.md` [N25] (how Wu and Peng's code works, read as text). Appendix A restates the equations and Appendix B the census.

The decomposition (Lou-Murin; Wu-Peng):

- Fix a triangle T. Its inner layer S is a cubic graph on 36 vertices, encoded by four permutations (a, b, c, s) of 12 points: a, b, c are the mate matchings inside the three branches (fixed-point-free involutions), the A-B and A-C matchings are the identity after relabelling, and s is the B-C matching. q(T) is the number of fixed points of s.
- Wu and Peng count these layers exactly by Burnside: 1,124,157,232,810 with the three roots named, 187,381,435,694 without names. Three screens remove about 24 percent: a quota check (no pair inside the 39 vertices may already have too many common neighbours), the "deleted rook" rule (no induced K3 x K3 minus an edge), and balanced 2-edge cuts. 142,559,920,450 unnamed layers remain. Their code counts the full census; it lists layers only for the strata q = 8, 9, 10, 12 and for small test widths.
- The last two screens rest on Davis's lemma about fields of norm 14 (an induced K3 x K3 minus an edge would give an integer -4 eigenvector of norm 14 of an impossible shape). That lemma is unrefereed. A proof that prunes with it must include it.

Completing a layer, in two stages (from A^2 + A = 12I + 2J):

- Stage 1. Let B be the 36 x 60 incidence between inner and outer vertices. Then B B^T = M, where M = 12I + 2J - A_S - A_S^2 - J_br is fixed by the layer (J_br is the all-ones matrix on each branch; diagonal 10, off-diagonal entries 0, 1, 2). Each column has two ones in each branch, never a mate pair. Within a branch every non-mate pair lies in exactly one column, so an outer vertex is a choice of one non-mate pair from each branch, each pair used exactly once: a 3-dimensional matching problem with prescribed cross counts.
- Stage 2. With W the outer adjacency: B W = 2J - (S + I) B and W^2 + W = 12I + 2J - B^T B.

All of this was verified on real 243-graphs with the constants changed [V].

Measured sizes on random layers [M]: 216,000 raw candidate columns; 136,000 to 172,000 after pairwise count tests; 86,000 to 140,000 after the single-column positive-semidefinite test on 40 vertices. Wu and Peng report about 51,000 for q = 10 layers.

Root choice [D]: by averaging, the triangle with the smallest q has q at most floor(2 P_max / 231), that is at most 7 with P <= 852. This removes almost no layers (layers with q >= 8 are under 0.1 percent of the census) but gives a constraint on all other triangles of the completed graph. P = 0 is not excluded, so layers with q = 0 must be searched.

### 9.10 Structural results on a layer

Sources: `notes/exhaustive_2026-12-23/STRUCTURE_NOTES.md` [N26] (numbered items), `DECIDER_LOOP_STATE.md` [N28], code in `code/exhaustive_structure/`. All [D] or [M], checked against the 243 controls where a control makes sense, and not reviewed by anyone outside.

1. The spectrum of the outer graph is fixed by the layer. For every eigenvector v of S orthogonal to the branch indicators with eigenvalue sigma, B^T v is an eigenvector of W with eigenvalue -1 - sigma. So W has spectrum 8, 3 (18 times), -4 (7 + c0 times) and -1 - sigma for the remaining 34 - c0 eigenvalues sigma of S (those not accounted for by the branch indicators and the components), where c0 is the number of components of S. Consequences: W has exactly 32 - q triangles and 171 + 3q + C4(S) four-cycles. These hold automatically, so they prune nothing.

2. Rank of the closure. Let L_T = T together with N(T), 39 vertices. One might expect G restricted to L_T to have rank 39. It has rank 37 - c0, so 36 when S is connected (24 of the 30 benchmark layers) and 35 when S has two components (the other 6) [V on all 30 benchmark layers, exact arithmetic modulo two large primes]. Each root x gives the dependency 4 e_x + sum over neighbours y of x of e_y, which lies in the kernel of G (and -3 e_x + sum e_y in the kernel of H); each extra component adds one more dependency on the G side. H restricted to L_T has rank 36 on all 30. So the 60 outer vertices, projected to the -4 eigenspace modulo the span of the closure, live in dimension 44 - (37 - c0) = 7 + c0 (8 for connected S), and on the eigenvalue-3 side in dimension 54 - 36 = 18. These are exactly the multiplicities of -4 and 3 in W.

3. Residual frame. For an outer vertex with column c let rho(c) be its Schur slack (the squared length of its residual vector). The 60 residual vectors form a tight frame in dimension 7 + c0: they are sqrt(63) times an orthonormal basis of the -4 eigenspace of W, and the sum of rho over the 60 vertices is 63 (7 + c0), which is 504 for connected S. On three layers no candidate column had rho = 0 (median about 5.5, maximum about 13.7).

4. Pairs. For two candidate columns the 2 x 2 residual Gram must be positive semidefinite for at least one choice of adjacent or non-adjacent. On random pairs 74 percent are compatible, and among compatible pairs the adjacency is forced in about 78 percent. So the outer graph is mostly determined by the columns.

5. The same pattern modulo 7. The rank over F7 of Q restricted to the closure is 36 on 36 of 40 random layers and 35 on the other 4. On the benchmark it is 36 on 20 layers and 35 on 10: all 6 with disconnected S and 4 with connected S (r02, r08, r09, q02) [V]. When the rank is 36 the kernel modulo 7 is spanned by the same three root vectors, and every candidate column q_c satisfies q_c . k_R = -14 = 0 modulo 7 for each root vector k_R, so every column already lies in the column space of Q on the closure (checked on one layer: one distinct image over 130,264 columns). Hence on such layers adding an outer vertex raises the F7 rank by at most 1, and by exactly 1 when a quadratic form q^T K q is non-zero modulo 7 (about 6 chances in 7). Layers of rank 35 have a fourth kernel vector that this argument does not cover; we did not analyse them. Since r <= 42 is proved, the 60 outer vertices can add at most 6 or 7 dimensions modulo 7. Under an assumed cap r, once the rank reaches r every further vertex must pass a quadratic test (1 in 7) and every pair a forced-value test (about 2 in 7). In matrix form, Q on the outer vertices equals Q_OL K Q_LO + R with rank(R) <= r - 36.

6. The graph is determined, in two independent ways (real residual dimension 7 + c0, F7 rank at most 6 or 7 above the closure), by the closure plus 6 to 9 outer vertices. This is the overdetermination. It does not reduce the number of layers, and the first 6 to 9 outer vertices are nearly free, which is where a search spends its time.

7. Tree sizes for vertex-by-vertex extension [M], by Knuth's random-probe estimator, with tests that pass a positive control (the true completions of bvls243 and twin243 replayed through them with no failing step out of 720):

| Tests used | Estimated nodes for one layer | Where probes die |
|---|---|---|
| Stage 1 alone as exact cover (six layers) | 1e21.6 to 1e24.1 | |
| Stage 1 with pair conflicts and the Z filter of item 8 | 1e19.3 to 1e23.6 | |
| Columns plus adjacency with all local real tests, our estimator on one random layer | about 1e19 (fixed order), 1e20 (most constrained first) | depth 6 to 8, when the 8-dimensional residual space fills |
| Same idea in the loop's "extend" line (six benchmark layers) | 1e13.8 to 1e18.7 | |
| With the F7 rank capped at 42 (safe) | 1e13.0 to 1e16.8 (loop); about 1e17.8 (ours, one layer); 1e12.1 to 1e13.5 with agy's branching rule on layers that pass the screens (1e10.7 on q04, which a screen removes) | depth 6 to 8 |
| Capped at 40 (conditional) | 1e11.1 to 1e14.3 | depth 5 to 7 |
| Capped at 38 (conditional) | 1e7.1 to 1e10.3 (1e6.9 on q04) | depth 4 to 5 |

The spread between rows of the same kind comes from different layers and different branching rules, not from disagreement.

8. A cut that looked useful and is not: the matrix Z(B) = R_G/63 + R_H/77 built from residuals does not involve W and must be a projector of rank 26. But it is automatically one for every B with B B^T = M. Every spectral condition that does not involve W is implied by stage 1.

9. A heuristic count: the expected number of stage-1 solutions on a random layer is about 1e-26. So almost every layer is infeasible already at stage 1, but proving it is the expensive part. SAT with cube and conquer on stage 1 was estimated at 1e15 seconds or more per layer.

10. Lattice attempt. The integer -4 eigenvectors vanishing on the closure form a lattice of rank 8 (for connected S) whose determinant is computed from det L = 9 * 7^r and the layer. Hermite's bound in dimension 8 with minimum norm 14 needs determinant at least 7^8; the slack on 8 random layers was about 7^3.9 at r = 34 and more for larger r. No layer is killed.

11. The shortest-field anchor, and why it is dead. Beckmann made rank 36 tractable by anchoring on a short integer eigenvector instead of a triangle. We asked whether that scales. Blichfeldt's bound on the Hermite constant in dimension 44 forces a field of norm at most 36, 40, 44 at r = 38, 40, 42. The lemmas that make short fields easy (entries 0, 1, -1 up to norm 24; independent sides and bounded codegree up to norm 18) stop there. Our count of support shapes: 1 at norm 14, 5 at norm 16 (both match Beckmann), at least 25 at norm 18, and an estimated million at norm 22. Completing the 5 shapes at norm 16 already cost Beckmann 7.46e9 cases. And by Healy-Gardner's barrier no field of norm up to 20 is forced at r >= 38. So the anchor is feasible only in the range where no field need exist.

### 9.11 The decider loop and agy's engine

Harness (`code/exhaustive_harness/`, frozen 23 December): an exact reference checker with certificate types (a negative vector for a Gram, a count, a Farkas vector, or a case-split tree), a benchmark of 30 layers (`graphs/layers/bench.json`: r01 to r20 uniform random, q01 to q04 with q >= 4, d01 to d03 with a prism component, x01 to x03 with disconnected S), and positive controls made from three 243-graphs with 12, 24 or 60 of the 180 outer columns hidden (`graphs/layers/pc/`). The controls are easy instances: they test correctness, not difficulty.

The loop ran four solver lines for 25 minutes and five sprints, then was stopped (`notes/exhaustive_2026-12-23/DECIDER_LOOP_STATE.md` [N28], `DECIDER_LOOP_LEDGER.tsv` [N29], per-sprint results in [N31]):

| Sprint | Line | Idea | Outcome |
|---|---|---|---|
| 1 | exact cover | filter with the projector Z(B) | redundant (item 8 above) |
| 2 | extend | columns and adjacency together, with real Schur tests | tree 5 to 8 orders smaller than stage 1 alone; Python, about 12 nodes per second |
| 3 | SAT | cube and conquer on stage 1 | every depth-6 cube times out |
| 4 | exact cover | pair conflicts ported to C | small gain; still far behind extend |
| 5 | extend | F7 rank cap | the cap-38 tree is small enough to finish in principle |

No layer was decided by our loop. All positive controls passed on every line.

agy then wrote a C engine on the same benchmark (`code/agy/ext_agy_v3.c`, report `notes/agy/AGY_EXHAUSTIVE_RESULTS.md` [N39]) [agy]:

- A branching rule it calls Sunflower: for a placed outer vertex y and an inner neighbour u of y not yet matched inside y's column, lambda = 1 forces a unique outer neighbour z of y whose column meets y's column exactly in u. Branch on z.
- Incremental F7 elimination, a table-driven mod-7 quadratic test, multithreading. 35,000 to 186,000 nodes per second.
- Results: layer r01 exhausted under the assumption r <= 38 (872 roots, 35.9 million nodes, 296 s on 8 threads), no completion. Layer q04 exhausted under r <= 38 (9.6 million nodes, 51 s), no completion. Under the safe cap r <= 42 both were only tried in 14-second benchmark runs and stayed undecided; estimated trees there are 1e10.7 (q04) and 1e12.1 (r01) nodes, up to 1e13.5 on other layers.
- Validation it reports: its modular rank rule switched on over F3 for the 243 controls finds the true completion when the cap equals the true rank (90, 81, 86 for gamma3, gamma4, twin243) and reports no completion at the true rank minus 1; the true columns pass the fast test with no false kill; a full replay of its branching rule on 540 centres of three 243-graphs has no false kill. Its determinant test ("a 44 x 44 principal minor of G is a perfect square") is sound given det L = 9 * 7^r with r even, and made no kills in the decided runs.

Status of those two results from our side: we read the report and the validation; we did not re-run the engine. Open caveats:

- The real-number Schur tests use floating point with a tolerance. q04 was cross-checked at a looser tolerance; r01 was not.
- "No completion under r <= 38" is a search result without a certificate. The harness has no certificate type for an F7 rank leaf.
- Exhaustiveness was tested only on the easy controls.
- agy also notes that q04 contains a K3 x K3 minus an edge inside its closure, so it is infeasible without any rank assumption. True, but such layers are exactly the ones Wu and Peng's screen already removes, and the argument rests on Davis's norm-14 lemma.

Meaning: under the extra hypothesis r <= 38 a single layer can be decided in minutes. That does not give the census (section 10), and r = 40 and 42 remain.

### 9.12 The triangle-code SDP and the harmonic theta test (23 December)

agy's closing review (`notes/agy/AGY_CLOSING_REVIEW_2026-12-23.md` [N41]) named two "last cheap tests". We ran both. Notes: `notes/exhaustive_2026-12-23/TRIANGLE_SDP_AND_HARMONIC_NOTES.md` [N32]. Code: `code/triangle_sdp/`, `code/harmonic_run/`.

Set-up. For a triangle t let w_t = sqrt(7) P_{-4} 1_t. The 231 vectors w_t lie in R^44. Their Gram matrix is 4I - Z = 7 N^T P_{-4} N, which equals 21 times a projector of rank 44. Entries: 4 on the diagonal, 0 for triangles sharing a point, and 1 - k for disjoint triangles joined by k edges. At P = 0 the normalised inner products are 1/4, 0, -1/4 with multiplicities 32, 162, 36 at every triangle, and the vectors form a spherical 2-design. (agy called it a tight design. It is a design; it is not tight.)

Test 1, in three strengths:

1. Two-point Delsarte check, exact rationals (`delsarte.py`). At P = 0 every Gegenbauer sum of degree 3 to 60 is between 0.98 and 1.06 (generic points give 1; a negative value would be a contradiction). The check only excludes P >= 1,156, which is weaker than the known P <= 852.
2. Bachoc-Vallentin three-point SDP (`bvcore.py`, `bvsolve.py`, `run99.py`, `ranges99.py`). Unknowns: the 10 counts of ordered triples of triangles by inner-product pattern, with exact marginals. Feasible at degrees 6 to 14. The feasible ranges of all 10 counts are identical at degrees 10 and 14, so the hierarchy has saturated.
3. Refined version (`refined.py`). Relation types are finer than inner products (sharing a point and "joined by one edge" both have inner product 0). With types I, D0, D1, D2 we add identities that hold for every pair of triangles, hence summed over each type: L G_t = 0, G_t^2 = 21 G_t and E G_t = -12 G_t, where G_t = 4I - Z, L is "share a point" and E = N^T A N counts joining edges. We also add exact counts that follow from the 7 triangles at a point at P = 0: for triangles a, b sharing a point p and c sharing a different point of a, c is disjoint from b and joined to it by 1 edge in four cases out of six and by 2 edges in two; so x(I,I,I) = 20,790, x(I,I,D0) = 0, x(I,I,D1) = 33,264, x(I,I,D2) = 16,632. Still feasible at degrees 10 and 16.

Controls: random point sets give positive semidefinite blocks; on twin243 (891 triangle vectors in the 110-dimensional eigenspace) the true triple counts give positive semidefinite blocks, the identities hold exactly (with L G_t = 3 G_t there; the general constant is t + s - 3, which is 0 only at 99), and the whole pipeline returns feasible on the true marginals. A real configuration sits on the boundary of the SDP (some blocks are singular for every 2-design), so the solver reports a slack of order 1e-8 for both the control and Conway; we judge feasibility by comparing with the control, not by an exact certificate. An infeasibility result would have needed an exact dual; a feasibility result does not.

Test 2. The harmonic theta test: for each lattice shell, unknown non-negative counts of how the frame vectors (231 triangles, 99 points, 693 edges, 4,158 non-edges) pair with shell vectors; their zonal sums of degree h must be coefficients of cusp forms of weight 22 + h on Gamma_0(7) at both cusps, coupled to the scalar constraints. Davis had already written this (`harmonic_theta.py`). We read it and its dependencies, copied them unchanged to a clean folder and ran them with z3:

| Run | Result |
|---|---|
| r = 32, degree 4, triangle frame (control: must be impossible) | unsat |
| r = 34, 36, 38, 40, 42, degree 4 (weight 26), triangle frame | sat at all five |
| r = 38, 40, 42, degrees 4 to 10, all four frames, order 16 | sat at all three |
| r = 38, same with order 24 | sat |

Since the test stays satisfiable at 34 and 36, which others exclude by different means, it is weak in this regime. This matches Davis's own logs and the Healy-Gardner barrier.

Both of agy's tests are therefore closed as feasible. Not run by anyone: Venkov-style identities beyond section 9.5, genus-2 Siegel forms on the rank-32 lattice, vector-valued forms on the determinant-126 lattice. Each is a project of weeks with an unclear prior.

---

## 10. What an exhaustive search would cost

All numbers are ours [M] unless a source is named. They are estimates from random probes on a handful of layers and should be read as orders of magnitude.

| Item | Value |
|---|---|
| Layers to decide (unnamed, after Wu-Peng screens) | 1.4256e11 |
| A generous academic budget, 200 to 400 cores for a few weeks | about 1e5 core-hours = 3.6e8 core-seconds, so 2.5 ms per layer |
| Deciding one layer with the safe cap r <= 42, best branching rule so far [agy] | 1e12.1 to 1e13.5 nodes on seven layers that pass the screens, so 1e7 to 3e8 core-seconds at 1e5 nodes per second |
| Deciding one layer assuming r <= 38 [agy] | about 2,400 core-seconds for r01, the one decided layer that passes the screens (q04 took about 400 but a screen removes it anyway); estimated trees 1e7.1 to 1e10 nodes over seven layers |
| Whole census assuming r <= 38, optimistic 1e3 core-seconds per layer | 1.4e14 core-seconds, about 4e10 core-hours |
| Whole census with r <= 42 | at least 4e14 core-hours |
| For scale: the exclusion of srg(75,32,10,16) by Azarija and Marc | about 155,000 CPU-hours |
| For scale: guileen's involution search | 1.04e13 nodes |

So the triangle-rooted census is out of reach by at least five orders of magnitude even under the most favourable unproved assumption, and r = 40, 42 would still be untouched. The gap cannot be closed by engineering alone. It needs either work shared across layers (nothing known) or a different anchor (the short-field anchor fails for r >= 38, section 9.10 item 11).

Other costs we estimated or read:

- Independent check of the r = 36 proof: about 36 core-hours for the heavy search, plus one to four weeks of human or agent time (section 6.3).
- End-to-end certificate for the (0,7,0) involution: 1e2 to 1e3 core-hours and 1e10 to 1e12 bytes of proof, extrapolated from Machuca's figures.
- Healy-Gardner's remaining rank-38 cases: "several thousand workstation hours" by his estimate.

---

## 11. Open routes and recommendations

### 11.1 Routes that are still open

Odds are our guesses. "Win" says what success would establish.

Verification work. These do not solve the problem. They test claims the field is treating as settled.

| # | Route | Win | Cost | Kill test or first step |
|---|---|---|---|---|
| V1 | Independent check of the r = 36 exclusion | the frontier really is {38, 40, 42}, or a gap is found | one week for a partial check, three to four for all | recompute the 14 lattice rows from scratch and the integer combination; if a row disagrees, stop and report |
| V2 | Audit of the r = 34 exclusion (Pedrero ch. 05) | settles a status that three sources disagree on | days | re-derive the constants hard-coded in `verifiers/verify_ranks_f3_f7.py` lines 266 to 279, the values k4 = 4 and k5 = 2, and the file `graphlets_through8.json` |
| V3 | Involution (0,7,0): test the pruning rules that both of Machuca's engines share and that are PENDING in Lean, on small random instances | a false rule would void an exclusion | days | rules hold on random instances |
| V4 | Positive-control audit of Djematene's hand reduction for the involution (his `order2.tex`, sections 2 to 4) on bvls243 with x -> -x and on K3 x K3 | a gap, or independent support | 1 to 2 days | both controls reproduce |
| V5 | A standalone Lean proof of the order-3 exclusion against Mathlib's `SimpleGraph.IsSRGWith` | a clean certified theorem; no Conway entry exists on Palomar | a week or two | none needed; the mathematics is settled |
| V6 | Close the caveats on agy's two decided layers: exact arithmetic for the Schur tests, a certificate type for the F7 rank, a harder control | makes "decidable under r <= 38" a checked statement | days | r01 gives the same answer in exact arithmetic |

Mathematical routes that nobody has closed:

| # | Route | Why it might work | Status and caveat |
|---|---|---|---|
| M1 | Upper bounds on the dual shells L(0,18) and L(0,27) | By Healy-Gardner's own analysis this is the only known way around his barrier: the feasible solutions at r >= 38 put their slack into these two unbounded shells | untried. Needs a new combinatorial bound on dual vectors of norm 4 and 6 in class 0 |
| M2 | Short-vector cuts on the true Gram 7 P_{-4} restricted to vertex sets of size 10 or more, with general integer vectors | at size 9 the first norm-0 and norm-14 vectors appear (K3 x K3 and K3 x K3 minus an edge); the published hierarchy stopped at 9 with a different Gram | untried |
| M3 | Pair-flag blocks left out by Healy-Gardner (4 roots at order 8, 5 at order 9), including Afshan's drafted and never executed wave 163 | his witness at order 9 has P = 196; P = 0 is not excluded by him | wave 163 only targets P = 0 |
| M4 | Couple the -4 and +3 eigenlattices; Pedrero's rank-29 lattice has determinant 2 * 3^(16+2d) * 7^(1+a), which ties the F3 and F7 ranks together | every test so far uses one eigenlattice or one prime | untried by anyone |
| M5 | Davis's exact theta pipeline with tighter inputs (section 9.2), and its unfinished runs (nine cosets at r = 36 to 42, the positive lattice at r = 36 to 42) | cheap | our z3 run with four frames to degree 10 was satisfiable, which lowers the odds |
| M6 | A ceiling: any theorem that forces a prism, a rook graph, a short field or r < 42 | this is what a nonexistence proof needs | nobody knows how. Clearest statement of the gap: Djematene's notes |
| M7 | Rooted SDP that keeps phases instead of averaging over the signed permutations of the 7 blades (needs 8 physical vertices) | averaging destroys a holonomy obstruction that exists at special roots | untried; size unknown |
| M8 | SDP on the 693-dimensional edge space using S_opp | its fourth moment is a new invariant | the first moment bound is far from binding |
| M9 | Siegel forms of genus 2 on the rank-32 unimodular lattice; vector-valued forms on the determinant-126 lattice | independent of r | weeks each; the degree-2 scalar version is vacuous without roots (section 9.5) |

Constructive routes. All have low odds, because a true graph is asymmetric and no structure is known to be forced.

| # | Route | Gate before spending compute |
|---|---|---|
| C1 | A projection method that fixes one vertex and its 14 blades and iterates on the 84 x 84 outer block | must first solve srg(35,16,6,8), srg(56,10,0,2) and srg(81,20,1,6) |
| C2 | Exact SAT or CP large-neighbourhood search with hard regularity, patterned on `code/srg243_trades/engine.py` | first measure, at 243, what radius of freed edges is needed to move between known graphs |
| C3 | Search anchored at a triangle with d <= 2 and q <= 10 (at least 7 exist) | same per-layer cost problem as section 10 |
| C4 | The size-22 coclique design lottery | needs a dedicated solver; a negative result only bounds the independence number |

Cluster-scale routes: the triangle census (section 10); Healy-Gardner's remaining charts at r = 38 and 40; proof certificates for the involution.

### 11.2 Closed routes: do not redo

| Route | Why closed | Where |
|---|---|---|
| Plain multipoint spherical SDP or counting SDP through order 9 | feasible in both eigenspaces | [HG26a]; Liao-Yu table |
| Equiangular-line bounds | 344 lines at angle 1/7 exist in R^43 | section 3 |
| Two-point and three-point SDP on the 231 triangle vectors, including exact triangle identities, at P = 0 | feasible; ranges saturate by degree 10 | section 9.12 |
| Harmonic theta, degrees 4 to 10, triangle, point, edge and non-edge frames, r = 38, 40, 42 | satisfiable | section 9.12; Davis's logs |
| Scalar theta and maximal-extension LPs at r >= 36 | feasible | Davis |
| The five-lattice harmonic system of the rank-36 proof at r >= 38 | Healy-Gardner Theorem 4.7 | [HG26c] |
| Pedrero's 8-vertex certificate at r >= 36 | short by factors 6.85, 47.9, 335, 2,347 at r = 36, 38, 40, 42 | `attack_surfaces_updated_2026-12-22.md` [N05], correction 1 |
| Local 2-adic, 7-adic, genus, Milgram invariants | identical for all even r from 34 to 42 | Afshan, Djematene |
| Ordinary weight enumerators of the associated codes | codes with those enumerators exist | Afshan |
| Wilbrink-Brouwer argument for (57,14,1,4) | slack 30; equality 84 = 84 | section 7.6 |
| Existence of a 2-(22,4,2) design with no two blocks sharing 3 points | such designs exist | Gronau-Mullin |
| Venkov degree-2 identity on the rank-32 lattice | vacuous without roots | section 9.5 |
| Plain Seidel RRR | fails srg(35), srg(56), srg(81) | section 9.4 |
| Local search for partial scores; symmetric families; relaxing symmetry from the best graphs | best graphs are strict local optima in symmetric families a true graph cannot belong to | section 9.6 |
| Eleven disjoint rook graphs as a search ansatz | no easier than free search | section 9.8 |
| Stage-1 exact cover alone (DFS, CP-SAT or SAT) | 1e19 to 1e24 nodes per layer | section 9.10 |
| Filters that do not involve the outer adjacency | implied by stage 1 | section 9.10 item 8 |
| Hermite bound on the rank-8 residual lattice of a layer | slack 7^3.9 or more | section 9.10 item 10 |
| Anchoring on the shortest field at r >= 38 | no short field is forced; shape counts explode | section 9.10 item 11 |
| Trace bounds from S_opp | far from binding | section 9.3 |
| Raw sign counts of prisms | depend on labelling | section 9.3 |
| Automorphisms of order 3, 5, 7, 11, 13 and involutions with 3 or more fixed points | closed | section 6.2 |

### 11.3 Our recommendation

Stop searching. The honest reading of sections 6 to 10 is that no route with a real chance of settling existence fits on a laptop or a small cluster, and the field's remaining method (the rank ladder) has a stated barrier at exactly the surviving values.

If effort is to be spent, spend it in this order:

1. V1, the independent check of r = 36. It is the pivot of the current frontier, it has had no outside check, its margin is 1.5 percent, and its authors ask for it.
2. V2 and V3, cheap audits that could each change what the field believes.
3. M1, the only named way past the barrier. It needs a new counting idea, not compute.

A reviewer who disagrees should look hardest at section 8 (are the barriers really as described?) and section 9.10 (is there a way to share work between layers, or another anchor?).

### 11.4 Questions we would put to a reviewer

1. Section 9.10, items 1, 2 and 5 are our own derivations and nobody else has checked them. Are they right? In particular: the outer spectrum being fixed by the layer, the closure rank 37 - c0 with its kernel vectors, and the claim that on layers of F7 rank 36 every outer column lies in the column space of Q on the closure modulo 7.
2. The cost table of section 10 assumes layers are decided one at a time. Is there any way to decide many layers at once, for instance by a relaxation over the stage-1 matching polytope with integer cuts, or by ordering layers so that refutations transfer?
3. Is there an anchor other than a triangle or a short field whose closure has high rank and few types? Candidates we did not cost: a 15-coclique with its 84-vertex exterior (Pedrero), an edge with its 26-vertex neighbourhood, a 4-cycle with its neighbourhood (Healy-Gardner samples this).
4. Route M1 asks for upper bounds on dual vectors of norm 4 and 6 in the zero class. Is there a counting argument, in the style of the bounds on P and G_rook, that gives one?
5. The three-point SDP of section 9.12 uses identities per pair type. Did we miss exact identities for triples (for example from the product of three incidence matrices, or from the 7 mutually orthogonal triangle vectors at each point) that would cut the feasible region?
6. Is the extreme profile (P = 0, no rook graph, r = 42, trivial group) internally consistent in every test we know, or does some pair of known results already conflict there? Nobody has assembled all bounds at that single point.
7. Are any of the unrefereed inputs we lean on wrong? The ones that matter most: Davis's norm-14 lemma (used by the layer screens), det L = 9 * 7^r, r <= 42, and the r = 34 and r = 36 exclusions.

---

## 12. Traps and errors

Mistakes we made and caught, and mistakes we saw in other sources. Each one cost time or nearly produced a false result.

Ours:

1. The diagonal of Q = I + 2A - J is 0, not 1. With 1 on the diagonal a control graph had an impossible F3 rank, which exposed it. Measurements were redone.
2. Two dual lattices, two determinants. det L = 9 * 7^r for the lattice of integer eigenvectors; the dual-side lattice has 7^(44 - r). We once used the second for the first in a Hermite test, and it "killed" every layer. The giveaway: an integral lattice of rank 8 cannot have determinant below 1.
3. The closure of a triangle has Gram rank 37 - c0 (36 when the inner layer is connected), not 39 (section 9.10 item 2). An early note claimed residual dimension 5; it is 7 + c0. Our structure note of 23 December states 36 and 8 without the dependence on c0; the fact-check of this document caught that.
4. Floating-point false kills. The exact denominators in the Schur tests are about 2^41 on the -4 side and 2^61 on the +3 side. A double-precision range test on the +3 side rejected true steps of a 243 control. We turned that test off. Any kill used in a proof must be exact.
5. A tree estimator with an index bug gave wrong counts until it was rebuilt on the validated core (`ext_core.py`). Use `knuth99.py`, not `knuth_tree.py`.
6. A guessed compression at r = 38 (about 600 survivors after rank saturation) was wrong by two orders (52,709), because every column lies in the column space modulo 7 automatically.
7. The "twisted prism" count depends on vertex labels (section 9.3).
8. In the refined triangle SDP the identity is G_t^2 = (N g0 / dim) G_t with g0 the diagonal entry; we first wrote N / dim and the linear system was infeasible at degree 0. The 243 control caught it. A degree-0 "infeasible" is a bug, not a theorem.
9. A real configuration lies on the boundary of a multipoint SDP, so interior-point solvers report "inaccurate" or fail even on true data. Always run the same pipeline on a real graph first.
10. A solver in the search loop did not count its starting graph as a candidate best, so a warm start could report a worse graph than its input. Fixed in `pt_l1.c`.
11. Our notes say "four independent teams" excluded the involution. That overstates the independence (section 6.2). The master synthesis still uses the phrase; the caution is in `attack_surface_merged_2026-12-22.md` [N12] and `attack_surface_automorphisms_2026-12-22.md` [N14]. An early note also attributed a drkang7 computation to the involution when it was for order 3; the master synthesis corrects that one.
12. Our own experiment write-ups overclaimed ("50 times faster", "clean falsification"). The audit note corrects them. Short budgets give weak negative evidence.
13. We briefly ran six processes against a budget of four.

Others:

1. Afshan's ledger records at least four floating-point "infeasible" results that its own verifiers later found false. An infeasibility claim without an exact dual is not evidence.
2. Wu and Peng's paper says "two of" where their code and the mathematics need "exactly two of" in the deleted-rook pattern. All three conditions together is a genuine prism component and must not be removed.
3. Wu and Peng's code counts the full census by Burnside; it never lists it (only the strata q = 8, 9, 10, 12 and small widths are listed). A lister has to be written. Their census rows above width 8 have no independent enumeration. Their "3-edge-cut" events are never stated in the paper and should not be used.
4. Healy-Gardner's second paper misstates an orbit split, corrected in the third. Beckmann's internal review caught a false symmetry in a data record. Errors do occur in these sources.
5. The first archive of Beckmann's release was withdrawn after an antivirus alert on a JavaScript file. Treat third-party archives as text and data. Their code also needs x86.
6. Wu and Peng's "order 3 is open" is stale. The uniqueness of the 243-graph is false. "18 of 19 involution profiles excluded" counts the easy ones.
7. The CAISc score can be gamed by non-regular graphs.
8. Random sampling of local ranks missed hundreds of witnesses later found exhaustively (Afshan). Sampling is weak evidence in this problem.
9. Positive controls built from 243-graphs are easy instances. They show a rule does not kill a true solution. They do not show a search is exhaustive.
10. Notation: Afshan's n3 is everyone else's N2. Djematene's rank is r + 1. Pedrero's a is 44 - r. Beckmann's a and b count fields of norm 16 and 18.

---

## 13. What is in this file, and how to reproduce

| Part | Contents |
|---|---|
| I | this document |
| II | our 41 source notes, verbatim |
| III | the eight srg(243,22,1,2) control graphs, 54 near-miss graphs on 99 vertices with their leaderboard, and the 30 benchmark layers |
| IV | the source code behind the checks and measurements of sections 9.2, 9.3, 9.7 and 9.9 to 9.12 |
| V | the extractor |

### 13.1 Extract and reproduce the tables

```
python3 extract_handoff.py CONWAY99_HANDOFF_FULL.md out
python3 out/tools/check_graph.py --table out/graphs/controls_243/*.edges
python3 out/tools/check_graph.py --table out/graphs/near_miss_99/agy_extra/*.edges out/graphs/near_miss_99/archive/S004074_*
```

The first command writes every embedded file and checks its sha256. The second takes about a minute and prints the table of section 4. The third prints rows of the table in section 9.6 (the eigenvalue column needs numpy; everything else is exact integers and needs only the standard library).

### 13.2 Code map

Embedded in Part IV:

| Files | What they are | Needs |
|---|---|---|
| `tools/check_graph.py` | standalone checker for the graph tables | Python only |
| `code/verifier/METRIC.md` | definition of the near-miss metrics | |
| `code/exhaustive_pilot/` | `identities.py` (layer equations on real graphs), `stage1_cpsat.py` | numpy; ortools |
| `code/exhaustive_structure/` | `ext_core.py` (validated extension tests for k = 14 or 22, with the mod-p rank test), `knuth99.py` (tree estimates, rank cap), `replay243.py` (positive control), `residual.py`, `pairs.py`, `f7rank.py`, `hermite.py`, `field_supports.py`, `r38_exact.py` | numpy |
| `code/exhaustive_harness/` | exact layer library, benchmark and control builders, reference checker with certificate formats (`README.md`) | Python only |
| `code/exhaustive_lines/` | shared front end `common/lay.py` and the last solver of the decider loop, `sprint_005_extend_f7cap/solve.py` | numpy |
| `code/triangle_sdp/` | `delsarte.py`, `bvcore.py`, `bvsolve.py`, `run99.py`, `ranges99.py`, `refined.py`, controls `control243.py`, `refined_control.py` | numpy, cvxpy, clarabel |
| `code/harmonic_run/` | launcher, the commit of Davis's repository whose scripts were run, and the four logs | z3-solver, numpy, scipy, pynauty, plus his scripts |
| `code/identity_check/` | `check.py`, `post.py` (operator identities on nine graphs) | numpy |
| `code/srg243_trades/` | `common.py`, `engine.py` (SAT trade engine), `far.py` with `far.log` (outer-layer experiment of section 4) | pysat, pynauty |
| `code/l1_test/` | `enum_block.py`, `block_proof.py` (the exact block enumeration of section 9.6) | Python only |

Not embedded, for size (all are in the companion archive `handoff_2026-12-23.tar.gz`, which is the complete folder edition): the near-miss search engines (`code/search_record/`, `code/search_loop/`, the rest of `code/l1_test/`), the frozen scorer `code/verifier/verify.py`, the exact-cover, CP-SAT and SAT lines of the decider loop, `code/rrr/rrr_seidel.cpp`, `code/structure_probe/`, the remaining trade scripts, the positive-control layer files, the README snapshots of 14 repositories, and agy's programs (`code/agy/`: its C engine `ext_agy_v3.c`, driver, validation script, branching prototype and L1 search engine). Third-party code is not included anywhere (Davis's repository has no licence file).

The code is a snapshot. Some scripts contain absolute paths into the original tree and expect its layout; for example `replay243.py` and `control243.py` take the path of a control graph as an argument, while `make_pc.py` has the source folder of the control graphs written into it.

Examples, after extraction:

```
# positive control for the extension tests (seed, then a control graph)
python3 out/code/exhaustive_structure/replay243.py 1 out/graphs/controls_243/twin243.edges
# exact two-point check on the triangle vectors
python3 out/code/triangle_sdp/delsarte.py
# triangle SDP at P = 0, degrees 6 to 14, then the refined version
uv run --no-project --with numpy --with cvxpy --with clarabel python out/code/triangle_sdp/run99.py P0 6 8 10 12 14
uv run --no-project --with numpy --with cvxpy --with clarabel python out/code/triangle_sdp/refined.py 10 t
```

---

## 14. References

Tags are the ones used in the text. "Local" gives the path in the working tree.

Published or classical:

- [B71] N. Biggs, Finite Groups of Automorphisms, London Math. Soc. Lecture Note Series 6, Cambridge University Press, 1971.
- [BvLS73] E. R. Berlekamp, J. H. van Lint, J. J. Seidel, A strongly regular graph derived from the perfect ternary Golay code, in A Survey of Combinatorial Theory, North-Holland, 1973, 25-30.
- [W84] H. A. Wilbrink, On the (99,14,1,2) strongly regular graph, in Papers Dedicated to J. J. Seidel, EUT Report 84-WSK-03, Eindhoven, 1984, 342-355. https://pure.tue.nl/ws/files/1856500/688724168091800.pdf
- [WB83] H. A. Wilbrink, A. E. Brouwer, A (57,14,1) strongly regular graph does not exist, Indag. Math. 45 (1983); report ZW 121/78, https://ir.cwi.nl/pub/6822. Local: `papers/wilbrink_brouwer_1983_srg57.pdf`.
- [M88] A. A. Makhnev, On strongly regular graphs with lambda = 1, Math. Notes 44 (1988), 847-850.
- [MM04] A. A. Makhnev, I. M. Minakova, On automorphisms of strongly regular graphs with the parameters lambda = 1 and mu = 2, Discrete Math. Appl. 14 (2004), 201-210. doi 10.1515/156939204872374.
- [BL11] M. Behbahani, C. W. H. Lam, Strongly regular graphs with non-trivial automorphisms, Discrete Math. 311 (2011), 132-144. doi 10.1016/j.disc.2010.10.005.
- [LM14] S. Lou, M. Murin, On the strongly regular graph of parameters (99,14,1,2), MIT PRIMES-USA, 2014. https://math.mit.edu/research/highschool/primes/materials/2014/Lou-Murin.pdf (Wu and Peng cite the authors as B. Lou and P. Murin.)
- [C17] J. H. Conway, Five $1,000 Problems (Update 2017). https://oeis.org/A248380/a248380.pdf
- [CM20] D. Crnkovic, M. Maksimovic, Construction of strongly regular graphs having an automorphism group of composite order, Contrib. Discrete Math. 15 (2020), 22-41. Local: `papers/crnkovic_maksimovic_2020.pdf`.
- [CW25] P. G. Cesarz, A. J. Woldar, On the automorphism group of a putative Conway 99-graph, Algebraic Combinatorics 8 (2025), 379-398. doi 10.5802/alco.418. Local: `papers/cesarz_woldar_2025_alco418.pdf`.
- [ILM25] R. Ibrahim, H. LaFayette, K. McCall, Minimum 2-percolating sets in 2-connected, diameter 2 graphs, Australas. J. Combin. 93 (2025), 60-89.
- [BT] A. E. Brouwer, Parameters of strongly regular graphs. https://aeb.win.tue.nl/graphs/srg/srgtab.html
- [BvM22] A. E. Brouwer, H. Van Maldeghem, Strongly Regular Graphs, Cambridge University Press, 2022.
- [BV08] C. Bachoc, F. Vallentin, New upper bounds for kissing numbers from semidefinite programming, J. Amer. Math. Soc. 21 (2008), 909-924.
- [AM15] J. Azarija, T. Marc, There is no (75,32,10,16) strongly regular graph, arXiv 1509.05933. Local: `papers/azarija_marc_2015_srg75.pdf`.

Preprints and repositories, 2022 to 2026 (all unrefereed unless noted):

- [TS26] Thakkar, Severini, A forced-structure reduction and verifiable bounds for Conway's 99-graph, arXiv 2608.11211 v3 (9 Nov 2026).
- [NA26] Natal, Al-saadi, A spanning subgraph of Conway's 99-graph, arXiv 2610.16266 v2 (24 Oct 2026).
- [K23] Keramatipour, Approaching the Conway-99 problem using SAT solvers, arXiv 2604.23037 v2.
- [R25] Reimbayev, The subgraphs of order six of the family of strongly regular graphs with lambda = 1 and mu = 2, arXiv 2508.03377 v2; and The lower bound for number of hexagons, arXiv 2409.10620.
- [LY26] Z.-Q. Liao, W.-H. Yu, Nonexistence of strongly regular graphs via multipoint spherical semidefinite bounds, arXiv 2609.37901 v2. Local: `papers/liao_yu_2026_multipoint_srg.pdf`.
- [LWYC26] Liao, Wang, Yu, Cai, Nonexistence of strongly regular graphs via Gegenbauer positivity and SRG counting, arXiv 2610.20259. Local: `papers/liao_etal_2026_gegenbauer_srg.pdf`.
- [HG26a] A. Healy-Gardner, Exact semidefinite programming barriers through order p = 9 and exact-rational short-shell eigenlattice packings for Conway's 99-graph, Zenodo 10.5281/zenodo.24763240 (4 Dec 2026). Local: `papers/healygardner_2026_sdp_p9.pdf`.
- [HG26b] A. Healy-Gardner, Modular 7-rank obstructions for Conway's 99-graph: rook grids at rank 36, eigenlattice packings, and exact Terwilliger polytopes, Zenodo 10.5281/zenodo.25149754 (13 Dec 2026). Not local.
- [HG26c] A. Healy-Gardner, Higher modular 7-rank obstructions for Conway's 99-graph, Zenodo 10.5281/zenodo.25484855 (21 Dec 2026). Local: `papers/healygardner_2026_rank38.pdf`. Its bibliography is the best single list of 2026 sources.
- [WP26a] P. Wu, Q. Peng, Symmetry-free six-prism exclusion, rook-graph bounds, and non-transverse roots for Conway's 99-graph, Zenodo 10.5281/zenodo.24834120 (4 Dec 2026); https://github.com/zxcipo753/conway99-symmetry-free-exclusions. Local: `repos/wupeng-symmetry-free`.
- [WP26b] P. Wu, Q. Peng, Automorphisms and four-point semidefinite relaxations for Conway's 99-graph, Zenodo 10.5281/zenodo.25038248 (10 Dec 2026). Local: `papers/wu_peng_2026-12_automorphisms_sdp_source.tex`.
- [DJ26] D. Djematene, Strongly regular graphs: the automorphism group of a Conway 99-graph, new graphs with parameters (243,22,1,2), and a 2-adic feasibility condition, Zenodo 10.5281/zenodo.23305123 (v1.0, 11 Oct 2026); the paper with all eight (243,22,1,2) graphs is Zenodo 10.5281/zenodo.25077279 (11 Dec 2026); https://github.com/amazing-source/strongly-regular-graphs-research. Local: `repos/amazing-source-srg`.
- [BK26] R. Beckmann (coordinator), A proposed exclusion of Seidel rank 36 for Conway's 99-graph, v1.0.1 (19 Dec 2026), https://github.com/ibenarb/conway99-research. Local: `repos/ibenarb-conway99-research/results/rank36/`.
- Machuca, https://github.com/antoniomachuca/conway-99-graph, Zenodo 10.5281/zenodo.25162877.
- Davis, https://github.com/1337isnot1337/conway-99.
- Pedrero, https://github.com/harrisonpedrero/conway-99-graph.
- Buchanan, https://github.com/andrew-buchanan/Conway99.
- Afshan, https://github.com/YesterdaysLemon/conway-99-research.
- Zhang, https://github.com/mxym/math. Rannou, https://github.com/Math680/conway99-minimal-lean. mizopl, https://github.com/mizopl/conway-99-graph. drkang7, https://github.com/drkang7/math-preprints-and-certificates. guileen, https://github.com/guileen/formal-math. Doguqann, https://github.com/Doguqann/conway99-partial-record.
- Ishihara, JSAI SIG-AGI-021-01 (2022), defective. Baker, arXiv 2610.22299 (not read by us). Song, Zenodo 25487004 (N2 >= 1,245, superseded). Akiyama, arXiv 2609.08319, a Lean nonexistence proof for srg(266,45,0,9) through a lattice route (abstract only read).

---

## Appendix A. Layer equations and tests

Conventions as in our harness (`code/exhaustive_harness/README.md`). Layer (a, b, c, s) on n = 12 points. Inner vertices a_i, b_i, c_i. Edges of S: a_i a_{a(i)}, b_i b_{b(i)}, c_i c_{c(i)}, a_i b_i, a_i c_i, b_i c_{s(i)}. The closure is T plus the 36 inner vertices, 39 in all.

Fixed by the layer:

- M = 12 I + 2 J - A_S - A_S^2 - J_br. Diagonal 10. Mates: 0. Same branch, not mates: 1 - (A_S^2)_uv. Different branches, adjacent: 1 - (A_S^2)_uv. Different branches, not adjacent: 2 - (A_S^2)_uv. A layer passes the quota screen exactly when M has no negative entry.
- For general lambda = 1, mu = 2: M = (k - 2) I + 2J - A_S - A_S^2 - J_br.

A column (an outer vertex) is a 6-set with two non-mates in each branch such that:

- every pair inside it has M >= 1;
- the 6 points induce a matching in S, and every inner vertex outside the column has at most 2 neighbours in it;
- each component C of S contains exactly |C|/6 points of the column;
- the one-vertex Schur tests hold: on the 40 vertices (closure plus the new vertex) both G and H are positive semidefinite. In exact terms the new row g must lie in the range of the 39 x 39 block and rho = (diagonal) - g^T (pseudo-inverse) g >= 0.

Stage 1: choose 60 columns with B B^T = M. Two columns share at most 2 points, and at most 1 if their vertices are adjacent.

Pair test: for two columns and each choice of adjacent or not, the 2 x 2 residual Gram on both the G side and the H side must be positive semidefinite. The entry of G between two outer vertices is -8 if adjacent and 1 if not; of H, 9 if adjacent and -2 if not.

Rank saturation: once the placed vertices bring G to rank 44, every further vertex must have rho exactly 0 and every pair entry is forced. Same with H at rank 54.

Stage 2: B W = 2J - (S + I) B and W^2 + W = 12 I + 2J - B^T B. W is 8-regular with 32 - q triangles, and the vertex of a column with e edges of S inside it lies in e + 1 of them.

Modular test: with Q = I + 2A - J (zero diagonal), the rank over F7 of Q on any vertex set is at most r, and r <= 42 unconditionally. On the closure the rank is 35 or 36 (section 9.10 item 5). Adding a vertex with row q to a set U whose Q[U] has a generalised inverse K modulo 7 raises the rank by 0 if q is in the column space and q^T K q = 0, by 1 if in the column space and non-zero, by 2 otherwise. For outer columns over a closure of rank 36 the last case does not occur (section 9.10 item 5).

Determinant test: for a 44-set U on which G has full rank, det G[U] is a perfect square (from det L = 9 * 7^r with r even). Status [U]: a short hand argument in Davis's `square_certificate.md`, resting on Djematene's determinant theorem. Re-prove it before a proof relies on it.

Certificates accepted by our checker: a negative vector for G or H on the closure; a pair covered by fewer available columns than M requires; an integer Farkas vector for the stage-1 equations; a case-split tree over columns and adjacencies with leaves of those kinds, or a principal minor certifying rank above 44 or 54.

## Appendix B. Wu-Peng census numbers

Named layers have the three roots distinguished; unnamed is about one sixth.

| Cumulative screen | Named | Percent | Unnamed |
|---|---|---|---|
| all | 1,124,157,232,810 | 100 | 187,381,435,694 |
| quota | 885,375,645,131 | 78.759 | 147,579,095,390 |
| + deleted rook | 856,305,517,267 | 76.173 | 142,732,624,873 |
| + balanced 2-edge cuts | 855,271,339,882 | 76.081 | 142,559,920,451 |
| + six-prism | 855,271,339,881 | 76.081 | 142,559,920,450 |

By number of rook graphs on the triangle (named): d = 0: 854,666,432,778; d = 1: 604,141,213; d = 2: 763,772; d = 3: 2,089; d = 4: 29.

Low-prism strata with d <= 2 (unnamed): q = 10: 7,852; q = 9: 61,140; q = 8: 747,490. Transverse layers (q = 12): 790 raw, 154 after cuts.

Base classes (a, b, c) up to conjugation: 3,580. Of these 1,701 have trivial centraliser and carry 72.5 percent of all named classes.

Labelled pass rates for a uniform sampler: quota 0.787905; plus one deleted-rook pattern 0.770552; plus the other 0.762044; plus all 2-cuts 0.761125.

What they did beyond counting: column enumeration for q = 10 layers (403,094,767 labelled columns over 7,852 layers); stage-1 CP-SAT on five q = 10 layers (UNKNOWN); refutation of particular prefixes on the 155 transverse classes. No layer with q = 10 or q = 12 is excluded by them. Details and line references: `notes/exhaustive_2026-12-23/WUPENG_PIPELINE.md` [N25].

## Appendix C. Index of the notes in Part II

| Note | Original file | What it is |
|---|---|---|
| [N01] | `MASTER_SYNTHESIS_AND_RESOLUTION_2026-12-22.md` | Master synthesis: resolves the disagreements between sources. Best summary of the field as of 22 December. Caution: its phrase "four independent teams" for the involution overstates independence (Part I, section 6.2) |
| [N02] | `ai_era_claims_and_lit_check_2026-12-20.md` | Who claims what across about 20 repositories, with read / agent / search tags |
| [N03] | `lit_search_methods_2026-12-22.md` | Targeted literature search on methods: multipoint SDP, harmonic theta, projection methods, designs, Wilbrink-Brouwer |
| [N04] | `failed_routes_ledger_2026-12-22.md` | Ledger of every failed route found in the cloned repositories, with file paths |
| [N05] | `attack_surfaces_updated_2026-12-22.md` | Latest map of open attack surfaces after five primary-source audits. Source for Part I, section 11 |
| [N06] | `r36_verification_scope_2026-12-22.md` | Scope of an independent check of the rank-36 exclusion |
| [N07] | `review_identities_check_2026-12-22.md` | Numerical check of every identity proposed by the two outside reviews |
| [N08] | `overlap_audit_review_ideas_2026-12-22.md` | Which of the outside review ideas were already tried by others |
| [N09] | `experiments_2026-12-22.md` | Three quick experiments: Seidel RRR, the S_opp operator, a Venkov identity. Read together with the audit that follows; this note overclaims in places |
| [N10] | `experiments_audit_2026-12-22.md` | Audit of the previous note; corrects its overclaims and the gauge artifact |
| [N11] | `record_search_2026-12-22.md` | How the CAISc 4070 graph was found; what the near-misses look like |
| [N12] | `attack_surface_merged_2026-12-22.md` | Merge of the three agent reports that follow |
| [N13] | `attack_surface_algebraic_2026-12-22.md` | Agent report: algebraic, spectral and finite-geometry angle |
| [N14] | `attack_surface_automorphisms_2026-12-22.md` | Agent report: automorphisms, with the detailed state of the involution case |
| [N15] | `attack_surface_computational_2026-12-22.md` | Agent report: computational angle and cost estimates |
| [N16] | `HANDOFF_CONWAY99_ATTACK_IDEAS.md` | The prompt given to two outside review models on 22 December. Useful as a compact statement of formulations and bounds |
| [N17] | `review_01_attack_ideas_2026-12-22.md` | Answer of the first outside review model. Ideas only; several were already tried or are wrong (Part I, section 9.3) |
| [N18] | `review_02_attack_ideas_2026-12-22.md` | Answer of the second outside review model. Same caution |
| [N19] | `next_steps_2026-12-22.md` | Ranking of next steps as of 22 December. Superseded by Part I, section 11 |
| [N20] | `literature_search_2026-12-21.md` | First literature survey. Partly superseded; see the corrections at the top of the claims check |
| [N21] | `field_landscape_2026-12-22.md` | Early landscape note. Partly superseded; its statement that no public graph beats 3795 is wrong |
| [N22] | `PLAN.md` | Plan of the exhaustive-search pilot |
| [N23] | `PILOT_RESULTS.md` | Pilot results: verified equations and measured sizes |
| [N24] | `FACTS.md` | About 80 pruning facts with proof status and a safe-to-prune column |
| [N25] | `WUPENG_PIPELINE.md` | How Wu and Peng's layer census and column code work, read as text, with our re-derivations |
| [N26] | `STRUCTURE_NOTES.md` | Structural notes on a layer. Item 11 corrects item 2 |
| [N27] | `DECIDER_LOOP_RULES.md` | Rules of the layer-decider loop |
| [N28] | `DECIDER_LOOP_STATE.md` | State and findings of the layer-decider loop when it was stopped |
| [N29] | `DECIDER_LOOP_LEDGER.tsv` | Ledger of the five decider sprints |
| [N30] | `DECIDER_LOOP_IDEAS_INBOX.md` | Ideas passed from the structural analysis to the loop, newest first |
| [N31] | `sprint_00*_RESULT.md (9 files)` | Per-sprint result files of the decider loop |
| [N32] | `TRIANGLE_SDP_AND_HARMONIC_NOTES.md` | Notes on the triangle-code SDP and the harmonic theta run of 23 December |
| [N33] | `SEARCH_LOOP_STATE.md` | State and final summary of the near-miss search loop |
| [N34] | `SEARCH_LOOP_LEDGER.tsv` | Ledger of the 19 search sprints |
| [N35] | `L1_TEST_RESULT.md` | Result of the one-hour L1 test of 23 December |
| [N36] | `STRUCTURE_PROBE_NOTES.md` | Two structural probes: eleven disjoint rook graphs; a coclique of size 22 |
| [N37] | `NEAR_MISSES_README.md` | README of the first three saved near-miss graphs |
| [N38] | `AGY_SEARCH_RESULTS.md` | agy's report on its search sprints 1 to 9 |
| [N39] | `AGY_EXHAUSTIVE_RESULTS.md` | agy's report on its C engine and the two layers decided under r <= 38 |
| [N40] | `AGY_L1_ATTACK_PLAN.md` | agy's plan for lowering L1, tested in the L1 test above |
| [N41] | `AGY_CLOSING_REVIEW_2026-12-23.md` | agy's closing review, which proposed the two tests of Part I, section 9.12 |

Where a note and Part I disagree, Part I is later. The README snapshots of 14 third-party repositories that the notes mention are not in this file.

## Appendix D. Glossary

| Term | Meaning |
|---|---|
| blade | one of the 7 edges in the neighbourhood of a vertex |
| branch | the 12 neighbours of one root of a triangle, outside the triangle |
| closure | a triangle together with its 36 inner vertices |
| column | the set of 6 inner neighbours of an outer vertex |
| deleted rook | K3 x K3 minus an edge; cannot occur as an induced subgraph (rests on the norm-14 lemma) |
| field | an integer vector in the -4 eigenspace |
| floor / ceiling | Djematene's words for bounds that the extreme profile satisfies / would violate |
| layer | the cubic graph on the 36 inner vertices of a triangle, as (a, b, c, s) |
| named / unnamed | layers counted with the three roots distinguished / up to permuting them |
| perfect vertex | a vertex all of whose 98 pair constraints hold; "7K2 neighbourhood" is the weaker condition that its neighbourhood is 7 disjoint edges |
| prism | induced K3 x K2: two disjoint triangles joined by a perfect matching |
| prism-free endpoint | the case P = 0, equivalently N2 = 4,158 |
| rook graph, grid | induced K3 x K3 |
| transverse triangle | a triangle in the inner layer with one vertex in each branch |
| (0,7,0) | the involution with one fixed vertex that flips all 7 of its blades |

---

# Part II. Source notes

These are our working notes, reproduced as they were written (headings moved down two levels). They carry the detail and the file-level provenance behind Part I. Where a note and Part I disagree, Part I is later. Paths inside the notes that begin with `/` or `repos/` or `papers/` point into the original working tree, which is not part of this file.

## N01. MASTER_SYNTHESIS_AND_RESOLUTION_2026-12-22.md

Original file: `notes/survey_2026-12-20_22/MASTER_SYNTHESIS_AND_RESOLUTION_2026-12-22.md`. Master synthesis: resolves the disagreements between sources. Best summary of the field as of 22 December. Caution: its phrase "four independent teams" for the involution overstates independence (Part I, section 6.2).

### Conway's 99-Graph (`srg(99, 14, 1, 2)`): Master Synthesis & Resolution of Disagreements

Date: 2026-12-22

This document synthesizes all papers, cloned repositories, README snapshots, and direct verifications in ``, and resolves every apparent contradiction across the 2026 literature and AI-era repos.

---

#### 1. Executive Verdict

- **Existence of `srg(99, 14, 1, 2)`:** **OPEN.** No credible construction or nonexistence proof exists. All known relaxations (4-point SDP, subgraph counts through order 10, `𝔽₃`/`𝔽₇` modular ranks, lattice shell bounds) remain feasible for the unrestricted graph, and the asymmetric search space (`~1.43 × 10¹¹` unnamed 36-vertex triangle-neighborhood inner layers before 60-vertex completion) is far beyond current brute-force/SAT reach.
- **Order-3 automorphisms (`C₃`):** **EFFECTIVELY SETTLED (NONEXISTENT).** Dilan Djematene's 2-page elementary Eisenstein discriminant proof (`preuve_c3.tex` (`repos/amazing-source-srg/papers/conway99_order3/preuve_c3.tex`)) was verified line-by-line by hand in this audit, and Antonio Machuca's public Lean 4 formalization of it (`Discriminant.lean` (`repos/antoniomachuca-conway99/ConwayLattice/ConwayLattice/Discriminant.lean`), `Bridge.lean` (`repos/antoniomachuca-conway99/ConwayLattice/ConwayLattice/Bridge.lean`), `Fixed3Bridge.lean` (`repos/antoniomachuca-conway99/ConwayLattice/ConwayLattice/Fixed3Bridge.lean`), `GrandClassificationOrder11.lean` (`repos/antoniomachuca-conway99/ConwayLattice/ConwayLattice/GrandClassificationOrder11.lean`)) uses `0 sorry`, `0 native_decide`, and standard axioms `[propext, Classical.choice, Quot.sound]`. (Still unrefereed in a journal, but mathematically airtight.)
- **Order-2 automorphisms (`C₂`, involution):** **COMPUTATIONALLY EXCLUDED BY 4 INDEPENDENT TEAMS, NOT YET FORMALLY DRAT/LEAN-CERTIFIED.** Everyone agrees `|Fix(g)| ≥ 3` is dead; only the unique-fixed-point (`|Fix| = 1`, 7 flipped blades) case is nontrivial. Four separate computational efforts (Djematene via Borcherds' 156 rank-24 odd unimodular lattices; Machuca via two clean-room GMP/interval C++ engines; `guileen` via 10.366T-node CUDA DFS; Zhang/`mxym`) all report `0` solutions. Only formal DRAT/Lean search certification of the remaining search leaves is still open (`mizopl` has `1,199 / 3,580` `B₆` orbits LRAT-certified; Machuca explicitly keeps the status at `COMPUTATIONALLY VERIFIED`, not `PROVED`).
- **`srg(243, 22, 1, 2)` uniqueness:** **DISPROVED — INDEPENDENTLY VERIFIED HERE.** All 8 edge lists published by Djematene (`srg243_eight/supplement/graphs/` (`repos/amazing-source-srg/papers/srg243_eight/supplement/graphs`)) were independently checked with our own pure-Python verifier: all 8 are exact `srg(243, 22, 1, 2)` graphs with **8 strictly distinct disjoint-triangle cross-edge histograms**, certifying pairwise non-isomorphism. (The CAISC page `conways-99-graph.json` (`./caisc/caisc2026.github.io/verifiable-problems/conways-99-graph.json`) incorrectly calls Berlekamp–van Lint–Seidel "unique".)

---

#### 2. Resolution of Every Disagreement

##### Disagreement A — Order-3 Automorphisms (`C₃`): Open (Wu–Peng) vs. Proved Excluded (Djematene, Machuca, drkang7)
- **Resolution:** **Order 3 is excluded (no computer needed).**
- **Why the disagreement existed:** Wu & Peng's Dec 10, 2026 paper (`wu_peng_2026-12_automorphisms_sdp_source.tex` (`papers/wu_peng_2026-12_automorphisms_sdp_source.tex`)) only cited up to Katukala (`t ∈ {6, 27}` triangle orbits) and was unaware of Djematene's Sep 23 / Oct 11 Eisenstein discriminant proof (`preuve_c3.tex`) and Machuca's Oct 21 Lean 4 formalization.
- **Direct hand-audit of Djematene's proof (`preuve_c3.tex`):**
  1. Elementary closing/counting argument (Lemma 5) proves `|Fix(g)| ≤ 3`, hence `|Fix(g)| ∈ {0, 3}` (since `|Fix| ≡ 99 ≡ 0 (mod 3)`).
  2. For `|Fix| = 0`: form the `33 × 33` integer quotient `Q = A₀ + A₁ + A₂` (`Q² + Q = 12I + 6J`, `Q1 = 14·1`) and Eisenstein twist `M = A₀ + ωA₁ + ω²A₂` (`M² + M = 12I`, `M ≡ Q (mod 1 - ω)`). Over PIDs `ℤ` and `ℤ[ω]`, the saturated 3-eigenspace lattices `L = ker_ℤ(Q - 3I)` and `L' = ker_{ℤ[ω]}(M - 3I)` have Gram determinants `d = 7^a 11^b` and `d' = 7^c ≡ 1 (mod 3)`.
  3. Gluing `[B | 1]` inside `L_W = ker_ℤ((Q-3I)(Q-14I))` (where `det G_W ∣ 21^{r+1}`, so `11 ∤ det G_W`) gives `33 d = (det T)² det G_W`, forcing `v₁₁(d) = b` odd, hence **`d ≡ (-1)^b = 2 (mod 3)`**.
  4. Reducing `N = 11(Q+4I) - 6J ≡ 2(Q+I) = 2N' (mod 1 - ω)` over `𝔽₃` forces `rank(L) = rank(L')` and **`d ≡ d' (mod 3)`**, contradicting `2 ≡ 1 (mod 3)`.
  5. For `|Fix| = 3` (a fixed triangle): the last 3 rows of `Ñ = 11(Ã + 4I) - 2·1wᵀ` vanish mod 3, forcing `3 ∣ x_{t_i}` on `ker_ℤ(Ã - 3I)`, so the exact same weighted Gram argument goes through identically.
- **Audit of Machuca's Lean 4 formalization:** `Matrix99.conway_no_z3_fpf`, `Matrix99.conway_no_z3_fixed3`, and `Matrix99.conway_aut_trivial_of_hZ2` (which also closes orders 5, 7, and 11 in the Lean kernel with `0 sorry`, `0 native_decide`, standard axioms) faithfully formalize `ConwayAdj A` (`A² + A = 12I + 2J`, symmetric, binary, zero diagonal) and the exact Djematene proof.
- **Note on `drkang7`:** An earlier note (`ai_era_claims_and_lit_check_2026-12-20.md` §2) misattributed `drkang7`'s 146,872 incidence tables (82,884 differing tree counts) to the involution branch; `drkang7`'s README (`papers/conway-order-three/audits/FINAL-EMPTY.md`) confirms that exhaustive orbit-matrix computation was for **order 3**, independently corroborating the exclusion.

##### Disagreement B — Order-2 Automorphisms (`C₂`, Involution): Excluded vs. Computationally Verified vs. Open
- **Resolution:** All profiles with `|Fix| ≥ 3` are formally dead (Lean in Machuca `InvolutionFixed.lean`; LRAT in `mizopl`; hand proof in Makhnev–Minakova / Djematene). For the **sole remaining case `|Fix| = 1`** (unique fixed vertex flipping all 7 blades, 42 outer orbits):
  - **Four independent computational attacks all found `0` solutions:**
    1. **Machuca (`85_r00_computational_verification.md` (`repos/antoniomachuca-conway99/docs/hz2_paths/85_r00_computational_verification.md`), 10 Dec 2026):** Strongest engineering discipline. Proves the reductions to `NoKEdge` (`K ≠ ∅`, 259,111 blocks) and `r00` (`K = ∅`, 2,848 blocks) in Lean 4 (including `W15` Hasse–Witt & Hilbert reciprocity), then exhausts all blocks with **two independent clean-room C++20/GMP engines** (`engine1_d1_v2/v3` outward-rounded IEEE-754 interval Cholesky + exact Bareiss fallback; `engine2_d1_v5b` pure integer `__int128`/GMP with 0 FP arithmetic instructions verified by disassembly; `308` CPU-h on `r00` Run 2). Honest label: **`COMPUTATIONALLY VERIFIED`**, NOT formal `PROVED`.
    2. **Djematene (`order2.tex` (`repos/amazing-source-srg/papers/conway99_order2/order2.tex`), Oct/Dec 2026):** Completely different method — reduces `|Fix|=1` by hand to a 51-vector frame in one of Borcherds' 156 odd unimodular rank-24 lattices (`Theorem R`), rules out 20 analytically and 136 via Python/Numba/FLINT search (`~2.6 × 10⁷` normal pairs, `>6,700` CPU-h). Limitations explicitly stated by Djematene: private repo (`conway99-c2-aws`), single audited search program (no duplicate implementation), relies on Borcherds (1985) and 3 computer-assisted eigenfunction lemmas.
    3. **`guileen/formal-math` (`conway-99-no-involution`, 17 Dec 2026):** 3-sector CUDA DFS (`Type A` 27 pairs / `0.103T` nodes, `Type B` 428 orbits / `0.558T` nodes, `Pure Type C` 2,581 orbits / `9.705T` nodes → `10.366T` total nodes, max depth `5/12`, `0` solutions), paired with 7 Bare Lean 4 reduction files + 64 shard SHA-256 receipts.
    4. **Zhang (`mxym/math`):** Direct involution exclusion note (partially replayed by `ibenarb`).
  - **Why `mizopl` and `Wu & Peng` still call Order 2 open:**
    - `mizopl` is certifying all 3,580 `B₆` orbits via **Pure-RUP LRAT** proofs (`1,199 / 3,580` done; the remaining `Class 6` tail is open for distributed LRAT certification).
    - `Wu & Peng` (10 Dec 2026) only did their own algebraic/SDP/small-SAT bounds (`≤ 6` same-support doubles, star `G270` open) and did not run an exhaustive `r00` search or cite Djematene/Machuca/guileen.
- **Bottom line:** There is strong cross-method computational convergence that `|Aut(Γ)| = 1` (asymmetric), but **zero formal Lean/DRAT end-to-end proof of `hZ2`** and **zero peer review** yet.

##### Disagreement C — `srg(243, 22, 1, 2)` Uniqueness (Folklore / CAISC vs. Djematene)
- **Resolution:** **Berlekamp–van Lint–Seidel is NOT unique.** We independently verified all 8 edge lists in `amazing-source-srg/papers/srg243_eight/supplement/graphs/` (`repos/amazing-source-srg/papers/srg243_eight/supplement/graphs`) using our own pure-Python bitmask checker (`deg = 22`, `λ = 1`, `μ = 2`, `891` triangles):

| Graph file | Valid `srg(243,22,1,2)` | Disjoint-triangle crossings `(N₀, N₁, N₂, N₃)` |
|---|---|---|
| `bvls243.edges` | **True** | `(133650, 240570, 0, 8910)` |
| `gamma4_aut3888.edges` | **True** | `(136890, 230850, 9720, 5670)` |
| `new243_tricayley_Z3x4_grids25.edges` | **True** | `(138024, 227448, 13122, 4536)` |
| `gamma3_aut864.edges` | **True** | `(138402, 226314, 14256, 4158)` |
| `new243_trade_aut108_b.edges` | **True** | `(138726, 225342, 15228, 3834)` |
| `new243_trade_aut108.edges` | **True** | `(139320, 223560, 17010, 3240)` |
| `new243_trade_aut162.edges` | **True** | `(139374, 223398, 17172, 3186)` |
| `twin243.edges` | **True** | `(140130, 221130, 19440, 2430)` |

All 8 have strictly distinct `N₂` (and `N₃`), immediately proving all 8 are pairwise non-isomorphic. (Also refutes Reimbayev's hexagon-minimum conjecture via `twin243`.)

##### Disagreement D — The `𝔽₇`-Rank Frontier (Notation Confusion Resolved!)
Different repos used four different names for the **exact same invariant**:
- `r = rank_F7(I + 2A - J) = rank_F7(2A - J + I)` (Seidel rank mod 7; even, `2 ≤ r ≤ 42`) — used by `YesterdaysLemon`, `1337isnot1337`, `harrisonpedrero`, `ibenarb`.
- `a = 44 - r` (even, `2 ≤ a ≤ 42`) — used by `harrisonpedrero`.
- `rank_F7(A - 3I) = r + 1` (odd, `≤ 43`, because `(A - 3I)1 = 11·1 ≡ 4·1 ≠ 0 (mod 7)` whereas `(2A - J + I)1 = -70·1 ≡ 0`) — used by Djematene (`rank7`).
- `k = r - 14` (even, `≤ 28`, via `rank_F7(A - 3I) = 15 + k`) — used by Djematene (`conway99-c1`).

**Actual frontier on `r = rank_F7(I + 2A - J)`:**
- **`r` even, `2 ≤ r ≤ 42`:** Proved in Lean 4 (`Machuca`, `Full99MilgramW44.lean`, `0 sorry`, standard axioms) and by Djematene (`L22`, genus/oddity).
- **`r ≤ 32` (`a ≥ 12`) excluded:** Independently obtained by ProofAtlas (Aug 2026), `1337isnot1337` (theta-series certificates + `Conway99LevelSeven.lean` (`repos/1337isnot1337-conway-99/lean/Conway99LevelSeven.lean`)), and `harrisonpedrero` Ch. 05 (weight-22 `Γ₀(7)` Ligozat theta identity).
  - **Direct Lean check performed by us:** `lean --trust=0 Conway99LevelSeven.lean` passes cleanly on Lean `v4.35.0-rc2` (`0` errors/warnings/`sorry`), **with an important scope caveat:** it kernel-checks the 15 Ligozat basis cancellations and the arithmetic contradictions `conway99_no_even_rank_le_30` / `conway99_no_rank_32` *given* `hFricke`, `hL*`, and `hK*` as hypotheses — it does **not** formalize the bridge from `srg(99, 14, 1, 2)` to $M_{22}(\Gamma_0(7))$ or the dual shell floors `K₂..K₅`.
- **`r = 34` (`a = 10`) excluded (unrefereed):** `harrisonpedrero` (`05_modular_ranks_f3_f7.md` (`repos/harrisonpedrero-conway99/proofs/05_modular_ranks_f3_f7.md`)) via an exact rational 8-vertex graphlet Farkas dual (`W_shell ≥ 757,705,983,573 / 5 > 149,138,017,336`, excess `12,015,896,893 / 5`).
- **`r = 36` (`a = 8`) proposed exclusion (unrefereed, external checks invited):** `ibenarb/conway99-research` v1.0.1 (19 Dec 2026; internal review 21 Dec 2026 — splits into norm-16 branch over 52,047 intervals / 480 occurrences / 1,059,791 extensions, and norm-16-free branch yielding `6,254 ≤ N₁₈/2 ≤ 6,160`).
- **Surviving ranks:** **`{38, 40, 42}`** if `harrisonpedrero` Ch. 05 + `ibenarb` v1.0.1 hold up (or **`{34, 36, 38, 40, 42}`** conservatively).

##### Disagreement E — Disjoint-Triangle Crossings (`N₂`), Prisms (`P`), and Hexagons (`H₆`)
Another pure notation collision! Every repo uses the same exact identities:
$$N_2 + 3P = 4{,}158, \qquad H_6 = 213{,}444 - 3P = 209{,}286 + N_2,$$
where `P` (= `N₃` in Rannou, `q` in `harrisonpedrero`) counts induced triangular prisms $K_3 \square K_2$, and `N₂` (= `δ` in `harrisonpedrero`, confusingly `n₃` in `YesterdaysLemon`) counts unordered disjoint triangle pairs with 2 cross-edges.

Clean monotonic progression (no contradiction):
1. `YesterdaysLemon`: `N₂ ≥ 708`, `P ≤ 1,150`, `H₆ ≥ 209,994` (internally checked)
2. **Rannou (`Math680/conway99-minimal-lean`, Lean 4):** `N₂ ≥ 858`, `P ≤ 1,100` (two independent Lean 4 developments, `0 sorry`, standard axioms!)
3. `1337isnot1337`: `N₂ ≥ 1,188`, `P ≤ 990`
4. `Wu & Peng` (5 Dec 2026): `N₂ ≥ 1,215`, `P ≤ 981`
5. `orda-aska`: `N₂ ≥ 1,224` → `Buchanan Note 6`: `N₂ ≥ 1,260`
6. **`Buchanan Note 7` (17 Dec) & `harrisonpedrero Ch. 07` (independent convergence!):** **`N₂ ≥ 1,602`**, **`P ≤ 852`**, **`H₆ ≥ 210,888`** unconditionally (via `78P + 8S + 4U + 3(3D + R₀) = 66,528`, checked over all 283 hub-triple patterns).
7. **`harrisonpedrero Ch. 07` (with `S ≥ 18` from 48/49-vertex shell audits + mod 9):** **`P ≤ 850`**, **`N₂ ≥ 1,608`**, **`H₆ ≥ 210,894`** (unrefereed).

##### Disagreement F — Induced `3 × 3` Rook Grids (`G`)
Pure monotonic improvement (no contradiction):
- `231` (classical) → `126` (`harrisonpedrero`) → `120` (`1337isnot1337`, `≤ 15/vertex`) → `108` (`Wu & Peng`, `≤ 13/vertex`, `≤ 4/triangle`) → `107` (`drkang7`, `≤ 14/vertex`) → `102` → `98` → **`97`** (`Andrew Buchanan`, Note 8, 17 Dec 2026; unrefereed, with `≥ 9` vertices in `< 9` grids).

##### Disagreement G — CAISc Partial-Score Record (`4,950` constraints)
- **Best 14-regular graph:** **`3,811 / 4,950 = 76.99%`** (`99` deg, `330` λ, `3,382` μ) — `Doguqann/conway99-partial-record` (27 Nov 2026), dropping symmetry from `3,795` (`ℤ/11`) and running 19 2-switch steps.
- **Previous record:** `3,795 / 4,950 = 76.67%` (Thakkar & Severini v3, 9 Nov 2026, `ℤ/33` → `ℤ/11` orbit tabu) > `3,501` (`70.73%`, AlphaEvolve-style 4-vertex-switch tabu) > `3,366` (`68.0%`, proven circulant cap on `ℤ/99`).
- **Metric loophole:** A degenerate non-14-regular graph scores **`3,888 / 4,950 = 78.5%`** (noted in Thakkar & Severini v3, p. 2). Moreover, `harrisonpedrero` Ch. 06 & 09 show any 14-regular change inside `≤ 10` vertices breaks `≥ 88` pairs, and Bouchet's `75.33%` graph has `29` eigenvalues `> 3` (vs. `1` for Conway 99), so partial-score hill-climbing is not on a path to `4,950`.

##### Disagreement H — Defective / Withdrawn Nonexistence Claims
- **Ishihara (JSAI SIG-AGI-021-01, Jul 2022, Thm 28):** Invalid — eq. (88) overcounts outer common neighbors by `20` (forgetting the `20` outer labels sharing an anchor endpoint with `{a,b}`, which only have `1` outer common neighbor instead of `2`). Independently confirmed by `YesterdaysLemon`, `1337isnot1337`, and `harrisonpedrero` Ch. 09.
- **Natal & Al-saadi (`arXiv:2610.16266`):** `v1` (12 Oct 2026) claimed nonexistence via a `≤ 55` triangle bound (refuted by 11 disjoint `K₃ □ K₃` = 66 triangles and `trade202` = 202 triangles). Withdrawn and replaced by `v2` (24 Oct 2026, 189-edge forced spanning subgraph whose 84-vertex complement has spectrum `12¹, (-4)³⁰, 3⁴⁰, (-2)⁶, 0⁷`, summing to `84`, not a typo).

---

#### 3. Inventory of Local Files (`math/conway99/`)

- **Notes (`notes/`):**
  - `MASTER_SYNTHESIS_AND_RESOLUTION_2026-12-22.md` (`notes/MASTER_SYNTHESIS_AND_RESOLUTION_2026-12-22.md`) — this master resolution doc.
  - `ai_era_claims_and_lit_check_2026-12-20.md` (`notes/ai_era_claims_and_lit_check_2026-12-20.md`) — Dec 20 survey across ~20 repos & CAISc housekeeping notes.
  - `readme_snapshots_2026-12-20/` (`notes/readme_snapshots_2026-12-20`) — 14 frozen README snapshots.
  - `literature_search_2026-12-21.md` (`notes/literature_search_2026-12-21.md`) & `field_landscape_2026-12-22.md` (`notes/field_landscape_2026-12-22.md`) — earlier iterations (superseded where noted above).
- **Papers (`papers/`):**
  - `cesarz_woldar_2025_alco418.pdf` (published ALCO 2025) & `2308.02978_cesarz_woldar.pdf`
  - `crnkovic_maksimovic_2020.pdf` (published CDM 2020)
  - `2508.03377_reimbayev.pdf` (`v2`, Nov 2025)
  - `2604.23037_keramatipour.pdf` (`v2`, Apr 2026)
  - `2608.11211_thakkar_severini.pdf` (`v3`, Nov 2026)
  - `2610.16266_spanning_subgraph.pdf` (`v2`, Oct 2026)
  - `ishihara_2022_jsai_sig-agi-021-01.pdf` (defective 2022 claim)
  - `wu_peng_2026-12_automorphisms_sdp_source.tex` (Dec 10, 2026)
- **Cloned Repos (`repos/`):**
  - `amazing-source-srg` (Djematene — all manuscripts including `preuve_c3.tex`, `order2.tex`, `order7.tex`, `srg243_eight/` graphs)
  - `antoniomachuca-conway99` (sparse checkout of Lean 4 order-3/7/11/classification proofs + Note 85 `r00` CV dossier)
  - `1337isnot1337-conway-99` (Cinna Davis — `STATE.md`, `Conway99LevelSeven.lean`)
  - `harrisonpedrero-conway99` (Chapters 00–09: `rank_F3 ≥ 90`, `rank_F7 ≥ 36`, `q ≤ 850`, `15`-cocliques, `trade202`)
  - `andrew-buchanan-Conway99` (`rooks97`, `crossings1602`, `rank34`)
  - `conway-99-research` (`YesterdaysLemon` multi-agent ledger)
  - `GrayTaylor-conway99` (adjacent-pair neighborhood notebooks)

---

#### 4. Strategic Recommendation: Where Is Real Leverage Now?

1. **Do NOT chase Conway 99 existence/nonexistence blindly on a laptop, and do NOT chase the CAISc partial score (`3,811`).** Over a dozen groups have already saturated local search, 4-point SDP, rook-grid counting (`97`), prism counting (`850`), and the automorphism group (`C₃` is dead in Lean; `C₂` is computationally excluded 4× over).
2. **If you DO want a clean, high-signal, Palomar-worthy contribution on Conway 99:**
   - **Option 1 (Fastest Palomar win — standalone Lean 4):** Formalize Djematene's **2-page Order-3 exclusion** directly against Mathlib's `SimpleGraph.IsSRGWith` (just like our Surányi submission — Djematene's own Lean repo is still *private* and there are **zero** Conway 99 entries on Palomar yet!). Or inspect Machuca's public `ConwayLattice` to see if he plans to submit it.
   - **Option 2 (Genuine open mathematical frontier — `𝔽₇` ranks `{36, 38, 40, 42}`):** Audit `harrisonpedrero` Ch. 05 (`r = 34`) and `ibenarb` v1.0.1 (`r = 36`), and see whether the exact same `Γ₀(7)` / 8-vertex / norm-16/18 machinery (or `1337isnot1337`'s `Conway99LevelSeven.lean` bridge) can push the frontier or formally certify `r ≤ 34` end-to-end in Lean.
   - **Option 3 (CAISc housekeeping — zero math risk, high practical value):** Update your CAISC problem page (`conways-99-graph.json`): fix the `"Exists (unique)"` claim on `srg(243, 22, 1, 2)` (now 8 verified non-isomorphic graphs!), close the `78.5%` non-14-regular scoring loophole (require all 99 degree constraints), remove the misleading `"scores in the high 90s"` text, reply to Adrien Bouchet, and check `sasanktumpati/ai_reviewer_review_artifacts`.

## N02. ai_era_claims_and_lit_check_2026-12-20.md

Original file: `notes/survey_2026-12-20_22/ai_era_claims_and_lit_check_2026-12-20.md`. Who claims what across about 20 repositories, with read / agent / search tags.

### Conway's 99-graph: AI-era claims and literature check

Written 2026-12-22 from the Claude Code session of 2026-12-20 (lit checks on 20 Dec 2026).
Companion to `literature_search_2026-12-21.md` and `field_landscape_2026-12-22.md`, which another session wrote. Those two are not edited. Read section 0 first, because three statements in them are out of date.

#### How to read this note

- Everything below is a **claim by the author of the repo or paper**. Nothing in it has been refereed. Most of it is AI-assisted, and several authors say so.
- **(read)** means I opened the source myself. **(agent)** means a Sonnet agent reported it and I did not re-open it. **(search)** means it came from a search-result summary only.
- Snapshots of the READMEs I read are in `readme_snapshots_2026-12-20/` (repos change, these do not).
- Date of every status below: 20 Dec 2026 unless stated.

#### 0. Corrections to the two earlier notes in this folder

1. **`field_landscape_2026-12-22.md` says no public repo beats 76.67% (3795/4950).** That is wrong. `Doguqann/conway99-partial-record` (27 Nov 2026) has a 14-regular graph scoring **3811/4950 = 76.99%** (99 degree + 330 lambda + 3382 mu), no symmetry assumed, found by a Gemini/Claude agent swarm. It uses the same CAISc metric and checks with a standard-library `verify.py`. (read)
2. **`literature_search_2026-12-21.md` section 7 says ruling out Z3 or Z2 "would be a genuinely new publishable theorem".** At least six public efforts now claim to have excluded an involution or an order-3 automorphism (Djematene, Machuca, mizopl for 18 of 19 involution profiles, drkang7, guileen, Zhang; section 2 below), and a seventh excludes a subcase of order 3. None is refereed, so the claims are not established, but the target is no longer unclaimed.
3. **The same section says nobody has Lean/LRAT-checked the automorphism exclusions.** Machuca, Djematene, mizopl and others publish Lean kernel checks and LRAT proofs for various cases (section 2). Palomar entries for Conway were not rechecked by me.

#### 1. Verdict on 20 Dec 2026

- **Existence is open.** Epoch's FrontierMath open-problems page, Brouwer's table (row 99,14,1,2 marked `?`, no comment), formal-conjectures (`Conway99Graph.lean`, `research open`, `sorry`) and every README say open. (agent)
- **No credible resolution claim.** The only two nonexistence claims I found are defective or withdrawn (section 6).
- **"Asymmetric" is not settled.** It rests on unrefereed, mostly AI-produced manuscripts that do not agree with each other (section 2).
- **Nobody has an exhaustive search for the asymmetric case**, and no one has costed one beyond local censuses (section 5).
- **Best partial score is 3811/4950**, which is not on a path to 4950 (section 4).
- **My recommendation was not to start an attempt**: a dozen or more groups are already on it, and the remaining routes are a cluster-scale search or an unknown idea. The user has not said otherwise.

#### 2. Automorphism group: who claims what

Peer-reviewed and computer-assisted baseline (from the existing note): Makhnev-Minakova 2004, Behbahani-Lam 2011, Crnkovic-Maksimovic 2020, Cesarz-Woldar 2025 leave |Aut| in {1, 2, 3}. Lou-Murin (MIT PRIMES 2014) also give: independence number at most 22, no automorphism of order 11 or 13. (search)

New claims, all unrefereed:

| Who / where | Order 2 (involution) | Order 3 | Other | Caveats stated by the author or visible in the repo |
|---|---|---|---|---|
| **Djematene**, [amazing-source/strongly-regular-graphs-research](https://github.com/amazing-source/strongly-regular-graphs-research), Zenodo 10.5281/zenodo.23305122 (README badge; the earlier note cites ...123) (read) | excluded, computer-assisted lattice proof (51-vector frame in one of Borcherds' 156 odd unimodular lattices of rank 24, then lattice-by-lattice) | excluded by hand (French paper), "formalised in Lean 4 / Mathlib", `lake comparator` | order 7 excluded by hand, Lean; concludes **asymmetric** | "awaiting independent review". Programs and Lean files are in **private repos**, available on request. Order-2 supplement is 90 pages. |
| **Machuca**, [antoniomachuca/conway-99-graph](https://github.com/antoniomachuca/conway-99-graph) (read) | "COMPUTATIONALLY VERIFIED" (10 Dec), explicitly **not proved**; his own table keeps a residual case | `conway_no_z3_fpf`, `conway_no_z3_fixed3` proved in Lean | order 11 excluded in the Lean kernel (24 Nov); `Aut = 1` is conditional on the involution step | 0 sorry; axioms stated per file. |
| **mizopl**, [mizopl/conway-99-graph](https://github.com/mizopl/conway-99-graph) (read) | 18 of 19 involution profiles excluded (LRAT). **One profile, central involution (0,7,0) with 1 fixed point, open** ("Class 6") | sample profiles only | all order-7 automorphisms excluded (`p7_fix1` in 0.82 s); Frobenius(21); Cayley on v in {99, 6273, 494019} | 54 LRAT proofs, 92,259 RUP steps, 42 zero-axiom Lean theorems. Says "does not rule out an asymmetric graph". ibenarb reports replaying the 3,580 B6-orbit decomposition (issue #1). Agent: 1,199 of 3,580 B6 orbits certified. |
| **Wu and Peng**, [conway-99-graph-automorphism-and-sdp-obstructions](https://github.com/zxcipo753/conway-99-graph-automorphism-and-sdp-obstructions) (10 Dec) (read) | treats as **open**: unique fixed vertex flips all seven blades, outer single-edge matrix has binary rank 26; at most six of 21 double edges on the same blade pair; at six, only the six-edge star **G270** remains (G256 and G257 have no lift) | treats as **open**: exactly six of the 33 vertex orbits are triangles; the 27-triangle-orbit alternative is excluded by a rank-8 Gram test; at most 3 double-edge components are triangles; 92 of 103 cycle profiles remain | they list Aut in {1, C2, C3} | The most careful source. They do not cite Djematene or Zhang. Replay driver `verification/run_all_checks.sh`. |
| **drkang7**, [math-preprints-and-certificates](https://github.com/drkang7/math-preprints-and-certificates) (4 Dec) (read) | involution branch: two row generators exhausted 146,872 incidence tables, search trees differ on 82,884 tables | order 3 excluded (orbit-matrix exhaustion) | concludes |Aut| at most 2 | Records that an earlier order-3 claim ([tonykoval/hunting-srg99](https://github.com/tonykoval/hunting-srg99)) was **retracted** in its corrected chapter (fixed-point-free case unfinished). |
| **guileen**, [guileen/formal-math](https://github.com/guileen/formal-math), `conway-99-no-involution` (17 Dec) (agent) | excluded: CUDA DFS over 77.2M canonical pairs, 10.37 trillion nodes, 0 solutions, plus Lean | **left open** (Aut subset of {1, Z3 fpf}) | | Self-described. |
| **Zhang (mxym)**, [mxym/math](https://github.com/mxym/math), `conway-99-involution/even-axis-exclusion` (agent) | direct involution exclusion note | | | "Accepted" by the ibenarb project on 22 Nov after a Claude referee report plus replays; they say this is **not** journal acceptance and not a full re-implementation. |
| **Prathik Katukala**, [Prathik578/Conway-99-Graph-Problem](https://github.com/Prathik578/Conway-99-Graph-Problem), clawXiv 2610.00005, Zenodo 10.5281/zenodo.23760617 (read) | congruences under stated assumptions | congruences | | "does not establish whether the Conway 99-graph exists". The README says to verify that the DOI and record resolve before citing. |
| **klabianco**, [closed-a9-conway99](https://github.com/klabianco/closed-a9-conway99), Zenodo 10.5281/zenodo.21464959 (read) | | narrow subcase only: fixed-point-free order-3 quotient, t=6, P = K_{3,3}, nine-column cell A9 closed under the doubled-edge graph | | Pushed 21 Jul 2026. "not yet specialist-reviewed". The repo says a previous seven-row SAT certificate was dropped. |
| Others (agent, not opened): `infinityscroll/conway99-order3-f27`, `Kuberwastaken/conway99-c3-orbit-restriction`, `MABS3D/diehard99` (Lean, "t=6 case remains open") | | order 3 pieces | | |

Summary of disagreements: Djematene says everything is excluded; Machuca and guileen say the involution is only computationally excluded or excluded by large search; mizopl keeps one involution profile open; Wu and Peng keep both orders 2 and 3 open. The strongest independent checks are the Lean kernel checks of order 3 (Machuca, Djematene) and ibenarb's partial replay of Zhang's search. Nobody has refereed anything.

#### 3. Structure and counting bounds (unrefereed)

Rook-grid (induced 3x3 K3 box K3) upper bounds have moved fast. Older published bound: 231. The rows below are not in strict date order:

| Bound on number of rook grids | Source |
|---|---|
| at most 120 (15 per vertex) | [1337isnot1337/conway-99](https://github.com/1337isnot1337/conway-99) (Cinna Davis), later 102 (issue #9) (agent) |
| at most 108 (13 per vertex, 4 per triangle) | Wu and Peng, [symmetry-free-exclusions](https://github.com/zxcipo753/conway99-symmetry-free-exclusions) v1.1.0, Zenodo 10.5281/zenodo.24834120 (read) |
| at most 107 (14 per vertex), at least 2,232 percolating nonadjacent pairs | drkang7 (read) |
| at most 102, then 98, then **97** | Andrew Buchanan, [andrew-buchanan/Conway99](https://github.com/andrew-buchanan/Conway99), notes 2, 5 and 8, all 15-17 Dec; site anselan.com/conway99 (read) |

Other counts and structure:
- Buchanan note 7 (17 Dec): at least **1,602** unordered pairs of disjoint triangles joined by exactly two edges (improves his 1,260, which improved orda-aska's 1,224). Verification programs are in his repo. (read)
- Wu and Peng 5 Dec: no root triangle has d(T)=6 (six-prism exclusion, 82 integer spectra over F_101, 1,476,184,275 labeled cases checked); at least 7 root triangles with d(T) at most 2 and q(T) at most 10; at least 2,214 percolating nonadjacent pairs; exact censuses of 36-vertex inner layers. (read)
- **Rannou**, [Math680/conway99-minimal-lean](https://github.com/Math680/conway99-minimal-lean) (Nov): N2 + 3 N3 = 4158 and delta = N2 - 693 in 3Z, delta at least 165 (so N2 at least 858, N3 at most 1100); even integral lattice of rank 44 and determinant 49 containing the triangle lattice, dual minimum at least 2, root system A1^rho with rho at most 3. Two separate Lean developments (Codex on Lean v4.24.0, Opus on v4.34.1). No nonexistence claimed. (read)
- **ibenarb**, [conway99-research](https://github.com/ibenarb/conway99-research): Seidel rank-36 exclusion over F_7, no symmetry assumed (v0.1 17 Dec, v1.0.1 19 Dec). Open issue #4 invites checks. The 1.0 ZIP was withdrawn after a Defender alert. Run by a coordinator, credits ChatGPT and Claude, lemma chain "under joint review". Cases take about 9.5 h each, weeks for the remaining 48. (agent)
- Others: [tommac/conway99-hexagons](https://github.com/tommac/conway99-hexagons) (at least 209,781 induced hexagons, Nov), [harrisonpedrero/conway-99-graph](https://github.com/harrisonpedrero/conway-99-graph) (ten proof notes with verifiers: equivalences to 84/83/82-vertex graphs, F_3 rank at least 90, a 202-triangle packing trade, "why local search stalls"), [lluiseriksson/conway-99-graph-spectral-barriers](https://github.com/lluiseriksson/conway-99-graph-spectral-barriers) (Init-only Lean, local obstructions for 691-edge near-graphs), arXiv 2508.03377 (Reimbayev, order-6 subgraphs), arXiv 2610.22299 (Baker, induced-subgraph bounds generalising Lou-Murin) (agent), arXiv 2610.30142 (Osorio et al., a QUBO no-go) (agent).
- Existing note still holds for: Thakkar-Severini 84-vertex reduction, arXiv 2610.16266 v2 189-edge subgraph, YesterdaysLemon ledger, F_7-rank frontier.

#### 4. Partial records and the metric

- Metric: 99 degree + 4851 pair constraints = 4950, as in the CAISc 2026 Verifiable Problems page (live JSON: `caisc2026/caisc2026.github.io/verifiable-problems/conways-99-graph.json`). An impossibility proof goes to manual review. (agent)
- Records on 14-regular graphs: 3811 (Doguqann, 27 Nov, no symmetry) > 3795 (Thakkar-Severini v3, Z/33 then order-11 subgroup, Bouchet's method) > 3501 (4-vertex-switch tabu) > 3437 (v1/v2). Circulants on Z/99 are provably capped at 3366 (68.0%).
- **Weakness of the metric, stated in the paper (Thakkar-Severini v3):** a graph that satisfies none of the degree or lambda constraints scores 3888/4950 = 78.5%, above every real record, so scores only compare among 14-regular graphs. (agent reading, and a search-result summary)
- **Symmetric graphs cannot reach 4950** if the asymmetry claims in section 2 are right. The 3795 record uses Z/33 and then its order-11 subgroup. Doguqann's 3811 imposes no symmetry (their own re-runs with Z/11 give 3795, with Z/33 give 3762).
- harrisonpedrero's argument: score near 77% is not on a path to 4950, because degree-preserving local moves cannot cross the 88-pair switch gap. (read)
- Nobody above 3811 found. The 3811 graph is in `Doguqann/conway99-partial-record/graphs/`.

#### 5. Exhaustive search and relaxation barriers

**Cost numbers found:**
- Wu and Peng: a triangle plus its 36 neighbours leaves 60 exterior vertices. Inner-layer census 1,124,157,232,810 named (187,381,435,694 unnamed), reduced by balanced 2-edge-cut and deleted-grid exclusions to **855,271,339,881 named (142,559,920,450 unnamed)**. Each still needs a completion check. (read)
- harrisonpedrero: about 10^12 unlabeled partial configurations before mu=2 closes the graph. (read)
- Keramatipour (arXiv 2604.23037): exhaustive attack "beyond the capabilities of computing power"; SAT behaves like exhaustive search. (agent)
- Thakkar-Severini: lambda and mu constraints are tightly coupled near degree 14, so mu cannot be improved cheaply in isolation. (agent)
- Reference points: mizopl 56 classes in about 1.7 h; guileen involution search 10.37 trillion nodes.
- **No one has started a full search for the asymmetric case.**

**Techniques reported not to suffice (self-reports):**
- Four-point SDP: Wu and Peng give exact rational witnesses, including a rooted four-point LP extension, so the relaxation is feasible for the unrestricted rooted system and both automorphism quotients.
- First and second moments: no contradiction (Thakkar-Severini).
- amazing-source/conway99-c1 (French notes): 21 lemmas, all "floors" and no "ceiling", so no combination contradicts; rank-17 switch and an order-8 hierarchy "all hit L16". (read, headline only)
- 1337isnot1337: averaged maximal-extension tests at F_7 ranks 34-40 stay rationally feasible; a 100,136-column real feasibility run timed out. (agent)
- Krein, absolute bound, integrality: the parameters pass all (CAISc JSON).
- Subgraph-count LPs, modular ranks, lattice arguments: all leave room (harrisonpedrero, Rannou, Wu-Peng).

#### 6. Defective or withdrawn nonexistence claims

- **Ishihara, JSAI SIG-AGI-021-01 (14 Jul 2022), "Theory of the pain of humans etc."**: Theorem 28 claims nonexistence of (99,14,1,2); Theorem 29 the same for (494019,994,1,2). Two project audits (YesterdaysLemon, 1337isnot1337 `STATE.md`) say equation (88) assumes a false uniform residual degree: 20 of the other outer labels give only 1 outer common neighbour. I did not re-derive this. PDF saved in `../papers/ishihara_2022_jsai_sig-agi-021-01.pdf`. (agent, PDF opened by the agent for 2 pages)
- **arXiv 2610.16266 v1 (12 Oct 2026, Natal and Al-saadi)**: abstract claimed nonexistence via a sum-of-squares bound on the triangle count. The authors replaced it on 24 Oct (v2, the 189-edge spanning-subgraph result already in `papers/`). The agent noticed the v2 abstract's spectrum multiplicities sum to 84, not 99. That is probably because the spectrum belongs to the 84-vertex complementary part, not a typo, but I did not check.
- **LainVs/open-conjectures-lean4**: its Conway/Moore report makes false claims (e.g. "k = 54, 119, ... proved nonexistent"). Treat as unreliable. (agent)
- Other self-described "open" trackers with no content on Conway: 0thernes/unsolved-mathematics. (agent)

#### 7. Neighbouring cases (which techniques are working this quarter)

- (6273,112,1,2) and (494019,994,1,2): still open. mizopl claims Cayley nonexistence for all three parameter sets.
- srg(266,45,0,9): arXiv 2609.08319 (Akiyama, 8 Sep 2026) claims nonexistence by a Lean proof via a rank-12 lattice to rank-24 unimodular route. Abstract only read. (agent)
- srg(243,22,1,2): Djematene claims eight graphs, seven new (Zenodo 25077279, unrefereed). Berlekamp-van Lint-Seidel was thought unique, so this needs an independent check. (agent)
- What is working: lattice and unimodular classification plus Lean, and SAT with LRAT. What is not: relaxations, local search.

#### 8. Registries, trackers, other lists

- **formal-conjectures**: `FormalConjectures/Wikipedia/Conway99Graph.lean`, `research open`. No PR touches it. Only related issue is #6050, a closed API-lemma request. (agent)
- **Epoch FrontierMath open problems**: https://epoch.ai/frontiermath/open-problems/conway-99-graph (agent)
- **OpenAI math repo catalogue** (756 manuscripts, `CONTENTS.md` at 20 Dec): no entry for Conway, 99-graph or strongly regular graphs. (read, plain-text count, 0 hits)
- **Brouwer SRG table** (https://aeb.win.tue.nl/graphs/srg/srgtab51-100.html): `?`, no comment. **Wikipedia** page last edited 30 Jan 2026 and has no 2026 content. (agent)
- No public comment from an established combinatorialist on the AI-assisted claims was found. Zenodo, viXra, MathOverflow, Lean Zulip, Reddit, HN and X searches returned nothing usable.
- proofatlas.ai collaboration page exists (https://www.proofatlas.ai/collaboration/conways-99-graph-conjecture/); the earlier note credits ProofAtlas (Aug 2026) with the F_7-rank exclusions of 28, 30, 32.

#### 9. Who mentions our CAISc page or uses the metric

(GitHub code search was rate-limited, so this is incomplete.)
- Metric on this problem: Thakkar-Severini (CAISc scoring function as fitness harness; the paper received a CAISc best-paper award per a search summary), **Doguqann** (same metric, 3811), [chy4pro/automath](https://github.com/chy4pro/automath) `problems/recon/conway99_s1.md` (17 Aug scouting note; describes a leaderboard; decided not to attempt).
- Other problem pages named: HP folding ([khamirdesai/Grid-Accelerated-Pivot-REMC](https://github.com/khamirdesai/Grid-Accelerated-Pivot-REMC)), connected still life ([elder-plinius/V3R1T4S](https://github.com/elder-plinius/V3R1T4S) entry, praxelhq, suraj-phanindra, sagarreddy324).
- Conference lists only: awesome-automated-research, alezenonos/araa, DoHaiSon/cfp.
- **Side finding to check:** `sasanktumpati/ai_reviewer_review_artifacts` is public and contains extracted text of verifiable-track submissions and files named `hidden_decision.md`. I did not open it. If it is the CAISc reviewer pipeline and meant to be private, it needs a look.

#### 10. Our own open items on Conway (from earlier in the session history, not new)

- The reply to **Adrien Bouchet** appears unsent: only drafts of 19 and 23 Oct exist in `caisc/verifier/conway_99_loophole_2026-10/`. Thakkar-Severini v3 credits Bouchet and states our scoring loophole in print.
- The problem pages on three sites still say "Even scores in the high 90s represent significant partial progress". That is misleading given the 78.5% degenerate score.
- The verifier has no 14-regular gate or L1-style metric. A gate on all 99 degree constraints would close the loophole.
- Housekeeping is the useful work here. None of it needs new mathematics.

#### 11. Not checked

- Zenodo, viXra, clawXiv, MathOverflow, Lean Zulip, Reddit, HN, X: nothing usable surfaced.
- Epoch's LeanOpenProblems(-results) for Conway; Axiom, Harmonic and DeepMind release pages.
- Wu-Peng PDFs and Djematene papers beyond READMEs, abstracts and one introduction. The Djematene Lean and the order-2 programs are private. Zhang's full proof and ibenarb's rank-36 PDF were not read.
- Brouwer's table entries "354/-444".
- Whether any Conway entry exists on Palomar today.
- I have not run any downloaded verifier (`verify.py`, `run_checks.sh`, `run_all_checks.sh`). Running third-party code was not done and needs the user's go-ahead and an isolated directory.

#### 12. If we ever pick this up

1. Replaying other people's claims is the cheapest real contribution: Djematene's Lean (request the private repo), Machuca's `hZ2` residual, mizopl's one open profile, Wu-Peng's star G270. Anyone who closes one of these makes the "asymmetric" statement either true or false.
2. The F_7-rank frontier is down to ranks 34-42 (existing note).
3. Anything touching the asymmetric case needs a cluster-scale search (section 5) or a new idea. The laptop is not enough.
4. Keep compute within the budget rule (about 4 workers, 7-8 GB).

## N03. lit_search_methods_2026-12-22.md

Original file: `notes/survey_2026-12-20_22/lit_search_methods_2026-12-22.md`. Targeted literature search on methods: multipoint SDP, harmonic theta, projection methods, designs, Wilbrink-Brouwer.

### Conway 99: targeted literature search on methods (22 Dec 2026)

Tags: (read) means the source was opened (often only the relevant sections); (search) means snippet only; (mine) means my own inference or arithmetic, not from a source. Nothing below was run or verified. All 2026 Conway material cited is unrefereed unless said otherwise.

#### Headlines that change our notes

1. A multipoint SDP on 99 is NOT untried. Healy-Gardner (4 Dec 2026) ran the Liao-Yu style Gegenbauer plus counting hierarchy through order p = 9 and reports that it does not refute existence. This kills vector 2 of `attack_surface_merged_2026-12-22.md` in its 5 and 6 point form. (read) https://doi.org/10.5281/zenodo.24763240
2. The F7-rank ladder has a very recent entrant: rank 38 partial results, posted 21 Dec. (read) https://zenodo.org/records/25484855
3. Harmonic theta relations on the eigenlattice are already in use on this problem (Beckmann/ibenarb, then Healy-Gardner). (read)
4. Equiangular-line bounds can never exclude 99: 344 lines at angle 1/7 already exist in R^43. (read and search)

#### 1. New since about 19 Dec 2026

Rank r = rank_F7(I + 2A - J):
- ibenarb (coordinator Ralph Beckmann): rank 36 exclusion v1.0.1 on 19 Dec, "internal review" supplement 21 Dec, external checks invited. No external reply on issue 4. (read) https://github.com/ibenarb/conway99-research/issues/4
- Healy-Gardner, "Higher Modular 7-Rank Obstructions", 21 Dec. At rank 38 claims only g(T) <= 3 rook grids per triangle and some chart refutations. NOT an exclusion of rank 38. Some rank-40 charts closed. His explicit "barrier" (Thm 4.7): Beckmann's five-glue plus harmonic system cannot force a short shell for rank >= 38. So the rank-36 method does not climb the ladder as it stands. (read: abstract, intro, parts of sections 2 and 4) https://zenodo.org/records/25484855
- His earlier paper (13 Dec) claims at rank 36 at most one rook grid per triangle, g <= 33. (read: record description) https://zenodo.org/records/25149754
- Surviving ranks as he states them: {36, 38, 40, 42}. No full claim on 36 (beyond ibenarb) or 38 found.

Other:
- Hohyeon Song, 21 Dec: lower bound N2 >= 1245. Weaker than bounds already in our synthesis (1602 to 1608). (read: record description) https://zenodo.org/records/25487004
- mizopl: 19 Dec commit is metadata only. 1337isnot1337/conway-99: 20 Dec wording change only. No commits since 19 Dec in antoniomachuca, andrew-buchanan, harrisonpedrero, YesterdaysLemon, drkang7, amazing-source/strongly-regular-graphs-research. (read, GitHub API)
- 1337isnot1337/solved-conjectures issue 1352 (11 Dec, older): a research claim on completing the exterior outside one triangle. No result. (read) https://github.com/1337isnot1337/solved-conjectures/issues/1352
- Order 2: I found no new end-to-end certificate. Construction claim: none found. (search)
- (243,22,1,2): Healy-Gardner says Djematene's additional graphs (three, in his wording) are recorded in Brouwer's online tables. I did not open the table to confirm; our synthesis counts 8 graphs. (read in his paper only) (6273,112,1,2): nothing new found. (search)
- Not covered: Lean Zulip and MathOverflow gave no hits in web search, which is weak evidence. arXiv API query showed nothing newer than our known items.

#### 2. Multipoint SDP scope

Is the -3 restriction essential? No. It is chosen scope.
- Liao-Yu: the general bound takes any two inner products and a dimension. They restrict to -3 because, in Brouwer's table through v = 1300, every set their pure spherical bound excluded beyond Krein and absolute bound had smallest eigenvalue -3 (up to complement). This is an observation, not a theorem. (read) https://arxiv.org/abs/2609.37901
- Liao, Wang, Yu, Cai: the counting version is written with s = -3 formulas, chosen because of the Koolen-Gebremichel list and their experiments. They say their own four-point experiments excluded nothing. Certificates need 5 to 7 vertices. (read) https://arxiv.org/abs/2610.20259 code: https://github.com/SelenaJXWANG/srg-gegenbauer-counting
- Liao-Yu's published table already contains 99: certified bound is exactly 99 at every level h = 2..6 for (99,14,1,2) in dimension 44. So cardinality-only spherical SDP to six points does not exclude it. (read, CSV) https://github.com/Wideep886/Nonexistence_of_strongly_regular_graphs_via_multipoint_spherical_semidefinite_bounds/blob/HEAD/reproduction/brouwer_h2_h6.csv
- Healy-Gardner p = 4..9 with counting, pair-flag blocks and integer moment cuts, both eigenspaces (dims 44 and 54): feasible. At p = 8 only P <= 1337; at p = 9 an integer witness passes all 3,510 blocks and 13,315 cuts. His stated reason: s = -4 gives even Gram norm 4, so the short-vector and unique-extension cuts that power the -3 proofs never fire through order 9. Caveats: truncated harmonic degrees, unrefereed, not replayed by us. (read: intro, section 6) Local copy `../papers/healygardner_2026_sdp_p9.pdf`.
- Also: the 2-point LP bound on the 44-dim embedding equals 99 exactly (zero slack). (read, same paper)
- Kováčiková's thesis (2015, arXiv 2018) combined Gegenbauer positivity with subgraph counts earlier; I saw no 99 result in it. (read by text search only) https://arxiv.org/abs/1812.05353

Equiangular lines:
- The 99-graph gives 99 lines at angle 1/7 in R^45 (our framing). The relative bound at n = 45 is 45*48/4 = 540, and Barg-Yu's SDP table lists 540. (search) https://arxiv.org/abs/1311.3219
- Lower bound: Taylor's construction gives 344 lines at 1/7 in R^43, hence at least 344 in R^45. (read in Kao-Yu's table for n = 43; search for the construction) So 99 is far below what exists, and NO k-point equiangular-lines bound can exclude it. Only the two-distance structure or graph counts can. (mine)
- de Laat et al. k = 4, 5, 6 work: https://link.springer.com/article/10.1007/s10107-021-01638-x (search). Lasserre third level for angle 1/7: https://arxiv.org/abs/2211.16471 (read in part).

What Wu and Peng ran (read the source in `../papers/wu_peng_2026-12_automorphisms_sdp_source.tex`): not a spherical SDP. Boolean moment (Lasserre-like) relaxations on the 84 outer labels around one root.
- Rooted 3-point: 62 coordinates, 9 PSD blocks. Rooted 4-point: 1,113 coordinates, 1,565 identities, 164 blocks (full edge Gram of order 3,487). Also involution (physical and 42-cell) and order-3 quotient (t = 6) versions.
- All have exact rational feasible points. The 4-point rooted system covers the whole (a, b) triangle of edge-type counts. They note a model keeping all phases on four involution cells would involve eight physical vertices and lies outside these cones.

#### 3. Harmonic theta series as a nonexistence tool

- On this problem: yes, precedent exists. Beckmann v0.1 glued five level-7 lattices and used three harmonic theta relations (Cq, Eq, Q4) for rank 36; Healy-Gardner generalised to ranks 36 to 42 with harmonic degrees 0, 2, 4. (read, Healy-Gardner section 4) https://github.com/ibenarb/conway99-research
- Plain (unweighted) level-7 theta, weight 22, has been used for low ranks by several groups (see our synthesis).
- Classical relative: Venkov-style lattice arguments for tight spherical designs (Bannai, Munemasa, Venkov 2004; Nebe, Venkov 2012). (search) https://arxiv.org/abs/1201.1834
- I found no published, refereed SRG nonexistence proof using a harmonic theta series of an eigenlattice. Absence in search is weak evidence. (search)

#### 4. RRR / Douglas-Rachford / divide-and-concur

- Found no application to strongly regular graphs, Hadamard or conference matrices, or equiangular lines, and so no list of successes or failures (including srg(81,20,1,6)). Three searches only. (search)
- Elser's general difference-map and RRR work: https://www.pnas.org/doi/pdf/10.1073/pnas.0606359104 , https://arxiv.org/abs/2512.23843 . His 2025 book "Solving Problems with Projections" was not checked. (search)
- So it is apparently untried on 99, and it could only find a graph, never exclude one. A natural control would be srg(243,22,1,2) and small SRGs before 99. (mine)

#### 5. 2-(22,4,2) designs

- r = 14, b = 77. "No two blocks share 3 points" means "super-simple".
- Super-simple (v,4,2) BIBDs exist if and only if v = 1 mod 3, v != 4 (Gronau and Mullin 1992, restated in Khodkar's Main Theorem). So super-simple 2-(22,4,2) designs exist: the design by itself gives no obstruction. (read, Khodkar) https://ajc-new.maths.uq.edu.au/pdf/9/ocr-ajc-v9-p201.pdf
- I found no classification or count of 2-(22,4,2) designs. I expect the number is very large and a classification out of reach, but that is a guess (mine). Check Mathon-Rosa's table in the Handbook before asserting. (search)

#### 6. Wilbrink-Brouwer 1983 and locally linear results

Report ZW 121/78 (the journal note is its published form), saved as `../papers/wilbrink_brouwer_1983_srg57.pdf`. (read, full) https://ir.cwi.nl/pub/6822

Argument for (57,14,1,4):
1. Case A, a 15-coclique (tight Hoffman) exists: it gives a 2-(15,5,4) design on the other 42 vertices; block-intersection counting around one triangle of blocks gives a contradiction.
2. Case B: a variance inequality (their Lemma 1) is tight on an induced K3,3 or prism and forces a 15-coclique. So no prism or K3,3.
3. Then the neighbourhood view is a group divisible design GD[4,3,2;14]; 42 blocks but only C(7,4) = 35 sets of four groups, so two blocks meet the same four groups, contradiction.

Transfer to 99 (mine):
- Step 1 has an analogue: a 22-coclique gives the 2-(22,4,2) design (our vector 5), but existence of the design is not obstructed.
- Step 2 fails: for a prism in (99,14,1,2), Lemma 1 reads 63 <= 93, slack 30. Nothing is forced.
- Step 3 fails: outer vertices give blocks of size 2 on 7 groups, and there are exactly C(7,2)*4 = 84 of them, so no pigeonhole.
- I found no published attempt to transfer it. (search)

Other:
- Brouwer-Neumaier: a connected partial linear space of girth >= 5 in which every point has λ neighbours has at least λ(λ+3)/2 points; it applies to local graphs when mu = 2. For λ = 1 it says nothing. (read, Brouwer-Van Maldeghem Theorem 8.18.1) https://homepages.cwi.nl/~aeb/math/srg/rk3/srgw.pdf
- Makhnev slides: Makhnev-Minakova fixed-subgraph theorem and Wilbrink's order-11 exclusion for 99. (read) https://www.math.uni-bielefeld.de/~baumeist/sommerschule/makhnev.pdf
- Healy-Gardner reports Makhnev excluded the global condition "no two disjoint triangles joined by exactly 2 edges" (P = 1386). (read there, not at source)
- Gavrilyuk-Makhnev results found concern amply regular and locally X graphs; nothing further on 99. (search)

#### 7. srg(75,32,10,16) cost

Confirmed from the paper (read, section 5 of arXiv 1509.05933v6): about 240 CPU-h for graph extension, about 5,000 CPU-h for compatibility graphs, about 150,000 CPU-h for clique numbers on a grid of 2,000 CPUs. Total about 155,000 CPU-h. Local copy `../papers/azarija_marc_2015_srg75.pdf`. https://arxiv.org/abs/1509.05933

#### 8. Expert commentary

- Found no statement by Brouwer, Haemers, Godsil, Koolen or Cameron naming a most promising approach or listing abandoned ones. (search)
- Brouwer-Van Maldeghem records only: Conway's prize, Wilbrink (no order 11), Behbahani-Lam (prime orders 2 or 3), Crnković-Maksimović (no groups of order 6 or 9). (read)
- Epoch's page gives no approach history in the fetched text; it notes the main risk is that no graph exists. (read) https://epoch.ai/frontiermath/open-problems/conway-99-graph
- Reported pre-2025 or cross-era difficulties: exhaustive SAT beyond reach (Keramatipour, https://arxiv.org/abs/2604.23037 , taken from our earlier notes and a snippet) (search).

#### What this suggests (mine)

- Drop "run a 5 or 6 point SDP" unless the aim is to replay Healy-Gardner or go to order 10 or higher with stronger integrality input. His own diagnosis is that continuous averaging loses the integral obstruction.
- Drop equiangular-line bounds entirely.
- The F7 ladder now has at least two active groups at 36 to 42; the known harmonic system provably stalls above 36.
- Untried as far as found: projection-method (RRR) search for a construction. Low odds, cheap to test on positive controls.

#### Saved PDFs (`../papers/`)

liao_yu_2026_multipoint_srg, liao_etal_2026_gegenbauer_srg, kao_yu_2022_fourpoint, delaat_etal_2022_lasserre_lines, healygardner_2026_sdp_p9, healygardner_2026_rank38, kovacikova_2018_induced_subgraphs, wilbrink_brouwer_1983_srg57, azarija_marc_2015_srg75.

## N04. failed_routes_ledger_2026-12-22.md

Original file: `notes/survey_2026-12-20_22/failed_routes_ledger_2026-12-22.md`. Ledger of every failed route found in the cloned repositories, with file paths.

### Conway 99: ledger of failed routes (22 Dec 2026)

Method: text reading and grep only. No code run, no web. The conway-99-research part was compiled by two Sonnet agents from failed-routes files; I did not re-open most of those files. Numbers are as the sources state them, not checked.

Path shorthand (all under ):
- YL = repos/conway-99-research (wNN = attempts/waveNN-*, usually failed-routes.md)
- HP = repos/harrisonpedrero-conway99
- CD = repos/1337isnot1337-conway-99 (Cinna Davis)
- DJ = repos/amazing-source-srg (Djematene)
- AM = repos/antoniomachuca-conway99
- AB = repos/andrew-buchanan-Conway99
- SN = notes/readme_snapshots_2026-12-20
- WP = papers/wu_peng_2026-12_automorphisms_sdp_source.tex

Notation: r = rank_F7(I+2A-J). P = prisms (= q in HP). G = 3x3 rook grids. n3 = 4158 is YL's prism-free endpoint.

#### 1. Local search and construction

| method (who) | computed | result | why | path |
|---|---|---|---|---|
| Orbit tabu, Z/33 then order 11 (Thakkar-Severini) | partial score | 3795/4950 | a true graph cannot have order 11 | SN/Doguqann_conway99-partial-record.md |
| 2-switch tabu, no symmetry (Doguqann) | same | 3811, no improving depth 2 or 3 move | plateau | same |
| Kempe chains, ruin-and-recreate, CP-SAT LNS, GPU tempering, 231-triple model, Z/2, Z/3, Z/9, Z3xZ3, F55 (Doguqann) | same | all <= 3811; triple model 52%, symmetric ones 60 to 69% | not stated | same |
| Douglas-Rachford spectral projection (Doguqann) | same | 35% | not stated | same |
| RRR with calibration (Djematene C1, 92_CONSTRUCTION.md) | README line only | construction attempt, "70% ceiling" control experiment | note NOT in local clones; details unknown | SN/amazing-source_conway99-c1.md |
| Bouchet Z/33 candidate audit (HP) | Sturm count | 29 eigenvalues above 3; at least 28 switches away | switch changes one eigenvalue at a time | HP/proofs/09_literature_audits.md |
| Triangle packing, 5-for-6 trades (HP) | 202 of 231 triangles | locally optimal | 14-regular changes on <= 10 vertices break >= 88 pairs | HP/README.md, HP/proofs/06_extremal_packings_and_rigidity.md |
| 84-vertex low-rank candidates (HP) | rank((T-3I)(T+4I)), need <= 14 | 32, 35, 83 | not stated | HP/README.md |
| Two-centre annealing (CD) | 71 exterior vertices on 28-vertex core | core identity holds; exterior incidence LP infeasible for that one assignment | partial matrix | CD/STATE.md |
| Root with 21 grids (CD) | signed cover model | zero compatible frames (this family is excluded; 17-grid root too) | no reason a root has 21 grids | CD/STATE.md |
| Involution quotient with C7 rotation (CD) | row equations | no matrix | only that symmetric quotient | CD/STATE.md |
| C4 box K3 linear extension (YL w105, w107, w109) | degree and block equations, spectrum, F7 | feasible 549-edge witness, no obstruction (one wrong factor corrected) | quadratic equation never imposed | YL w105, w107, w109 |
| Coupled 2-(15,3,2) swap/anneal (w33); 60-block swap (w35); kappa=3 ledgers (w60) | defect | stalls at 12, 106, 82 to 104 | heuristic | YL w33, w35, w60 |
| Triangle-factor local search (w151) | residual | 80, 108 | heuristic | YL w151 |
| Random draws of local ranks (w40, w43) | samples | missed hundreds of witnesses found later exhaustively | random sampling misleads | YL w40-exact, w43-rank28 |
| Lattice frame walk (w30) | det-729 rootless lattice | lattice found; frame selection timed out | | YL w30-h729-construction |
| Bounded unrooted runs (CD) | root_search.py on the 84-vertex model | undecided | | CD/STATE.md |

#### 2. SAT, CP, MILP, exhaustive

| method | computed | result | why | path |
|---|---|---|---|---|
| Rooted encodings, 11/12 branches, 78 cases (YL w5, w6) | bounded solvers | all UNKNOWN | | YL agents/2026-07-22-wave5*, wave6* |
| Proof-producing full target (w37, w53, native OPB) | 10 s runs | checked NO CONCLUSION | | YL attempts/2026-07-22-native-opb-proof-pipeline.md, w37, w53 |
| Prism-free branches, 5 then 33 cases (w35, w36, w38) | 100k conflicts | BUDGET_UNKNOWN; two sweeps never harvested | | YL w35, w36, w38 |
| Branch 15 (w39 to w43, w47, w55) | propagation, F2 polynomial calculus | 830 forced variables, no contradiction | degree-4 barrier | YL w39, w43, w47, w55 |
| Full prism clause family (w38) | 24.4e9 clauses | lazy loop built, never run | too large | YL w38-complete-endpoint |
| 60-block three-fibre incidence (w35, w36, w42, w43) | CaDiCaL 5e6 conflicts, HiGHS 600 s | UNKNOWN, crashes | | YL w42, w43 |
| Rooted 70-vertex extension (w84) | CaDiCaL, Kissat | UNKNOWN | | YL w84 |
| Terwilliger-triple factor G = C C^T, 36x60 (w149) | HiGHS 60 s, Z3 120 s | unknown | tiny budgets; only attempt | YL w149 |
| Fixed-Q1 triangle factor (w151, w154) | Z3 40 to 58 s UNSAT | uncertified, two Q1 branches; unfixed runs time out | | YL w151, w154 |
| C4 box K3 MiniCard (w105, w110, w125) | 45 to 900 s | timeout | | YL w105, w110, w125 |
| Order-3 fixed-point-free by SAT (AM) | CDCL up to 48 h per case | no verdict; replaced by determinant proof | | AM/docs/hT6_discriminant_route.md |
| Order-3 CP-SAT (Thakkar-Severini) | 1800 s | unknown | | same |
| Involution exhaustion (AM) | 2,848 blocks, two engines | 0 survivors (a result, about 308 CPU-h for one run) | | AM/docs/hz2_paths/85_r00_computational_verification.md |

#### 3. LP, SDP, flags, Terwilliger

| method | computed | result | why | path |
|---|---|---|---|---|
| 3 and 4 point rooted SDP on 99 vertices (WP) | rational witnesses | feasible, unrestricted and both symmetry quotients | | WP section "three- and four-point relaxations" |
| Induced counts through order 10 (CD) | mod 2 system, integer witnesses at 8, 9 | consistent | counts are not graphs | CD/STATE.md |
| Root-averaged outer-edge moments, order 3 (CD) | 47,226 orbit coords; PSD cuts | no certificate, no joint witness; LP timed out at 180 s | | CD/STATE.md |
| Flag moment outer sums (CD) | integer cuts | feasible point, not certified | | CD/STATE.md |
| 6 and 7 vertex deck equations (w21 to w23, w43, w44) | order-7 full deck | integer witnesses; floating "infeasible" reports were false | | YL w21 to w23, w44 |
| Rooted flag moments, 1/3/5 roots, cut loops (w45, w47 to w49, w53) | PSD | loop did not converge, margin about -7e-6, no rational dual | numerical boundary | YL w45, w48, w49, w53 |
| One-point Terwilliger on 84 signed edges (w62) | 23,388 inequalities | feasible for every parameter value | one-point averaging too weak | YL w62 |
| Triple-count tensor (w51) | pair tables | positive aggregate witness | averaged tables fail associativity | YL w51-global-triple |
| Order-8 pair-root flags, four-root cuts (w147 to w163) | up to 15 exact cuts | stall; full root-3 and root-12 blocks never imposed; coupled conic dual (w163) DRAFT, never executed | memory floor, budget | YL w150, w152, w159, w162, w163 |
| Triangle-root PSD Gram (w149) | 36x36 | feasible, rank 32 | no negative eigenvalue | YL w149 |
| Triples of lines, 9-point model (Djematene C1) | validated on BvLS | P in [0,1155]; no gain. Also Krein on lines gives P <= 1151 by hand | | SN/amazing-source_conway99-c1.md |
| Order-8 and 9 count LPs, Farkas (HP ch.07) | 54 integral count vectors with S = 0 survive | feasible | label averaging | HP/README.md, HP/proofs/07_naked_squares_and_hexagons.md |
| Star complement moments, C3 rational cone (w57, w60, w63) | | survivors | pair data only | YL w57, w60, w63 |

#### 4. Lattice, theta, modular forms

| method | computed | result | why | path |
|---|---|---|---|---|
| Scalar theta, weight 22 on Gamma_0(7) (CD, HP, ProofAtlas) | rank-44 pair H, K | excludes r <= 32 (CD), HP also excludes 34; 36 to 42 feasible | relaxation feasible | CD/research/eigenlattices/level_seven.md, HP/proofs/05_modular_ranks_f3_f7.md |
| Averaged maximal extensions, r = 34 to 40 (CD) | scalar LP | rationally feasible | | CD/STATE.md, CD/experiments/workspace/averaged_extensions.py |
| Harmonic theta along triangle frame, degree 4 (CD) | weight 26, order 16 | SAT (feasible) at r = 34, 36, 38, 40, 42 | | CD/experiments/logs/eigenlattices/harmonic-four.log, workspace/harmonic_theta.py |
| Same, degrees up to 8 | order 16 | feasible at all five ranks | | logs/eigenlattices/harmonic-jacobi-triangle.log |
| Same, triangle + point frames, degrees up to 12 | order 22, Z3 | UNKNOWN at all five ranks | solver did not decide | logs/eigenlattices/harmonic-jacobi-joint.log |
| Nine-coset det-49 extension with harmonics (CD) | r = 34, 42 | exact feasible (rank 34), rank 42 runs feasible or timeout | aggregate shell counts only | CD/research/eigenlattices/nine_cosets.md, logs nine-34-exact.log, energy42.log, nine-cosets.log |
| Positive (3-eigenspace) glued lattice, det 11 (CD) | scalar and harmonic, r = 36 exported | SoPlex solved; necessary conditions only | | CD/research/eigenlattices/positive_lattice.md, logs positive-ranks.log |
| Degree-4 harmonic/Fricke LP for short vectors (w90, w96) | upper bound | 2.46e8 against need near 5,868 | four orders too weak | YL w90, w96 |
| Level-7 formal theta rows (w71, w86, w98, w101) | q to degree 1000 | nonnegative, feasible | | YL w71, w86, w101 |
| Jacobi forms, index 10/70 (w116 to w130) | LP to q^28 | feasible; earlier floating "infeasible" was an error | | YL w124, w129, w130 |
| Root lattice / A2 frame / det-729 exclusions (w24 to w34) | | only special shapes excluded | general rootless indecomposable lattices remain | YL w24 to w34 |
| Smith, discriminant forms, Milgram (w28, w66, w82, w128, w140) | 12 form types | even r <= 42 only; no further row removed; 2-adic symbol and one pairing not computed | group order is not a genus | YL w28, w66, w128, w140 |
| Genus of the -4 lattice; local 7-adic signs (Djematene C1, L19 to L23) | k = 7-rank minus 14 | only floors, plus the parity ceiling | "no ceiling on torsion known" | SN/amazing-source_conway99-c1.md |
| Rank-32 even unimodular gluing from a 15-coclique (HP ch.08) | construction | built; no harmonic test run on it | | HP/proofs/08_rooted_15_cocliques.md |
| Roots in rank-34 companion lattice (AB) | ADE analysis | at most 912 roots; rank 34 not excluded there | | AB/rank34/README.md |

#### 5. Codes and p-rank

| method | computed | result | why | path |
|---|---|---|---|---|
| F7 [231,r] MacWilliams LP (w46, w54) | | actual codes exist for each dim 28 to 44; complete/joint enumerators not tried | | YL w46, w54 |
| F3 and F7 local rank floors (w36 to w43) | type by type | floors up to 28; local blocks do not add | shared kernel | YL w38 to w43 |
| F3 incidence rank >= 90 (HP ch.05) | split MacWilliams | a bound, not a contradiction | | HP/proofs/05_modular_ranks_f3_f7.md |
| Binary LCD, Z4, GF(4), bivariate, interlace enumerators (w131 to w143) | LPs | feasible, timeout or numerical failure; 4 modelling bugs fixed in Z4 | | YL w131, w134, w137, w139, w141 |
| Ternary endpoint geometry (w170 to w180) | polar bounds, circuits | rank interval 55..98 not contradictory | | YL w170 to w180 |
| Schur square, exterior matroid, overlattice code (w61, w80, w97) | | saturated or much slack | | YL w80, w97 |
| F2 even sets of size 36 (AB) | counting | at most 28; existence of any unknown | | AB/Conway99-short-words.md |

#### 6. Counting identities

| method | result | path |
|---|---|---|
| Permutation parity, surface Euler characteristic, percolation, C4 imbalance, hypergraph spectra | all consistent | YL w35, w40, w56, w65, w133 |
| Cube/Wagner cut, rooted Wagner spaces, failure hypergraph | slack 37,422 at endpoint; cross-root compatibility missing | YL w157, w165 to w169 |
| Endpoint cover-counting chain (w186 to w203) | lower bounds only, no upper bound to meet; stalled | YL w186, w188 to w203 |
| A6 root gluing (w181 to w185) | made vacuous by w186 | YL w182 |
| Fourth trace of star projectors (w204, w205) | pairwise data does not fix fourth order; w205 globalization unfinished | YL w204-*, w205-* |
| Slot holonomy / sheaf | no global object definable | YL w204-* |
| Rook and prism counting (HP, CD, WP, AB) | G <= 97 (AB), P <= 850 (HP): progressively better bounds, no contradiction | HP/README.md, CD/research/grids-and-triangles/grid_intersections.md, AB/README.md |

#### 7. Spectral optimisation

Only two traces: Doguqann's Douglas-Rachford (35%) and Djematene C1's RRR note (contents unavailable locally). No RRR or Elser hit anywhere in YL. No Seidel-class projection method found; YL w82 only warns that switching loses the all-ones eigenvector (YL w82 failed-routes.md). YL w20 opposite-edge interlacing and two-point Gegenbauer on the 231 vectors to degree 60 recover only the elementary bounds (YL w20-global-obstruction).

#### 8. Triangle / 231-line structure

| method | result | path |
|---|---|---|
| Single triangle star, third fibre (CD) | all 456 cyclic designs at two twists fail; cyclic only | CD/STATE.md |
| 8-regular 60-vertex exterior shell (HP ch.03) | partial rigidity, rules out 18-cycle shells | HP/proofs/03_exterior60_and_sunflowers.md |
| Inner-layer census (Wu-Peng) | 1.4e11 unnamed layers after screens; no completion run | notes/ai_era_claims_and_lit_check_2026-12-20.md section 6 |
| Edge orientation across opposite sides (HP ch.04) | no such orientation exists (a result, not the signed operator) | HP/proofs/04_orientations_and_partitions.md |
| Unsigned opposite-edge graph J | identities only | YL w20, w40-edge-type |
| Equitable 33-triple partition (HP ch.04) | excluded (a result) | HP/README.md |

#### 9. Coclique and design structure

| method | result | path |
|---|---|---|
| alpha = 22 gives 2-(22,4,2), no two blocks share 3 points | cyclic design exists, linear system consistent over F2,3,5,7; 445,599-var relaxation crashed | YL agents/2026-07-22-wave3-coclique-design.md, STRUCTURE.md near line 3515 |
| Free 11-action on the design (CD) | 5,550 mixed + 42,372 pure labelled records, none completes; 11-cycle + 11 fixed impossible | CD/STATE.md, CD/experiments/workspace/coclique_families.cpp |
| Witt-design reduction, order 7 census (CD) | 6 solutions in census; search OPTIMAL | CD/experiments/logs/eigenlattices/witt-*.log (purpose read only from file names and log tails) |
| Coclique incidence equations, h = 14..20 (CD) | several profiles survive | CD/STATE.md |
| 13 and 15 cocliques (YL w38, HP ch.08) | rank floor 13; compulsory 15-coclique | YL w38, HP/proofs/08_rooted_15_cocliques.md |
| Sizes 22 not known to be forced | | CD/STATE.md |

#### 10. Contradictions and traps between sources

1. r = 34. HP says excluded (r in {36,38,40,42}, HP/README.md). CD says open (CD/research/eigenlattices/level_seven.md). AB studies it as open (AB/rank34/README.md). YL README still has 28..42 (YL w66). ibenarb claims 36 too (notes/MASTER_SYNTHESIS_AND_RESOLUTION_2026-12-22.md). HP and ibenarb are unrefereed.
2. Order 3: excluded per DJ and AM; open per WP. Involution: excluded per DJ and AM; open per WP and mizopl (notes/ai_era_claims_and_lit_check_2026-12-20.md).
3. "Nobody has run continuous projection methods" is false: Doguqann ran Douglas-Rachford and Djematene C1 ran RRR (SN files). notes/review_02_attack_ideas_2026-12-22.md says 2026 repos only ran discrete search.
4. "Harmonic theta series are untried" is false: CD ran them (section 4). YL only proposed them (YL w28, w86). Any note based on YL alone will miss this.
5. P bounds 1151 (DJ C1), 850 (HP) and G bounds 126, 120, 108, 97 are successive improvements, not conflicts.
6. YL internal: floating-solver "infeasible" results were false at least four times (w23, w44, w124/126, w146, w150). YL w181 to w185 rest on a case w186 excludes.

#### Part 2. Candidate next steps

| item | verdict | evidence and what is missing |
|---|---|---|
| a. 5/6-point SDP (99 vertices, or 99 lines at 1/7 in R^45) | UNTOUCHED | Only Gerzon/relative bounds (YL w66), 4-point feasible (WP), de Laat et al. cited only (YL w204 literature audit). Caveat: Liao-Yu is stated for least eigenvalue -3 (notes/attack_surface_computational_2026-12-22.md). No 99 run found anywhere. |
| b. 3-point Terwilliger SDP with PSD blocks on 231 triangle vectors | PARTLY (neighbours only) | Done: 2-point Gegenbauer on 231 (YL w20), 1-point rooted (YL w62), linear 9-point triples-of-lines model giving P in [0,1155] (SN C1), one forced Gram (YL w149). Proposed and left unfinished: two-root order-8 SDP (YL w136 strategy-memo, w152, w159, w163). Missing: the PSD 3-point blocks themselves. Prior is modest given the C1 linear result. |
| c. Signed 693x693 S_opp, D S = (A+I) D, tr S^3 = 6P | UNTOUCHED | No hit in any clone. Only unsigned J (YL w20, w40) and an orientation argument (HP ch.04). I did not verify the two identities. |
| d. Eisenstein-free harmonic theta | PARTLY, mostly done for the first piece | Degree 4 (weight 26) along the triangle frame is DONE and feasible at 34 to 42; degrees to 8 feasible; degrees to 12 with point frame unknown (CD logs). Point-only degree 4 along the 99 frame: not seen as a separate run (the point family appears only in the joint run and in nine-coset tests). Untouched: Venkov identities on the rank-32 unimodular lattice; Weil-representation forms on the det-126 lattice. |
| e. Seidel switching-class RRR | PARTLY | DR on some formulation got 35% (Doguqann); RRR with calibration in C1 92_CONSTRUCTION.md (not cloned, read it before doing anything). The exact switching-class formulation with spectrum (70,7^44,(-7)^54) and an srg(81,20,1,6) calibration: not seen. |
| f. Classify 2-(22,4,2) with no two blocks sharing 3 points | PARTLY | Only cyclic/11-action cases (YL wave3; CD STATE.md). No full classification, and a 22-coclique is not forced, so even a complete negative only gives alpha <= 21. |
| g. F7 ladder r = 36, 38 | 36: claimed by ibenarb (not read by me). 38: UNTOUCHED as an exclusion, TRIED as LP | Scalar, averaged, degree-4 and degree-8 harmonic relaxations all feasible at 38 (CD logs). No targeted short-vector/8-vertex Farkas attempt at 38 found. Why it weakens: det 7^(44-r) falls, so dual short-vector counts that had to fit get more room; margins already about 1.5% with 8-vertex duals (notes/review_02_attack_ideas_2026-12-22.md, not checked). |
| h. Completion of Wu-Peng census; partitioned interlacing screens | UNTOUCHED for completion; PARTLY for screens | Only the census and two screens (notes/ai_era_claims_and_lit_check_2026-12-20.md). Interlacing was sampled on CD square shells (CD/STATE.md), never on the Wu-Peng layers (notes/attack_surface_computational_2026-12-22.md). Scale 1.4e11 is a cluster job. |
| i. Gluing -4 and 3 lattices; 2-adic, 7-adic, Hilbert bookkeeping | PARTLY | Done: 7-adic genus/sign work (C1 L19 to L23), det-11 gluing on the 3 side and nine cosets (CD), discriminant forms (YL w28, w128, w140), Hilbert reciprocity only inside the involution case (AM/ConwayLattice). Not seen: one joint computation coupling the two eigenlattices, or the 2-adic symbol (left open in YL w128). C1 reports all arithmetic lemmas give floors, never ceilings. |
| j. Other openings | see below | |

##### j. Untried or barely tried

1. Finish the w149 factorisation: binary 36x60 C with C C^T equal to the forced Gram. Only 60 s and 120 s general-solver attempts (YL w149). It is a small exact-cover-type problem and a dedicated clique or DLX search is a cheap test. Scope: prism-free root triangle, and only the exhibited permutation system; other systems need their own run.
2. Venkov harmonic identities on HP's rank-32 lattice: all shells are tied to the root system, independent of r. Not found run (HP/proofs/08_rooted_15_cocliques.md). Risk: the constraints may involve too many unknown inner-product classes.
3. Complete or joint F7 weight enumerators for the [231,r] code: listed as not tried (YL w46, w54).
4. Run the unexecuted conic dual and impose the two large PSD blocks never imposed (YL w152, w163). Endpoint only.
5. Look for a torsion ceiling: C1 says all its lemmas are floors and the missing piece is an upper bound on k (SN C1). This is the clearest statement of what a proof would need.
6. A certificate that a 22-coclique or a particular substructure is forced would turn several partial censuses (f, CD coclique runs) into theorems. No such forcing was found beyond size 15 (HP ch.08).

#### Not covered

- YL: derivation.md files, most READMEs, most of agents/ and verification/, CLAIMS.yaml, OBLIGATIONS.yaml, most of STRUCTURE.md. Waves without failed-routes.md were only skimmed. "Not found" means no grep hit.
- CD: research/ notes read in part; most of experiments/ read only as log tails. HP: chapters 00 to 04 and 06 to 08 read only via README and grep.
- DJ: only README and snapshot; the order 2/3/7 and rank7 papers not read.
- AM: only the two docs; Lean not read. GrayTaylor notebooks and conway99.py not read.
- Not local at all: ibenarb, mizopl code, ProofAtlas, Djematene's C1 notes (including 92_CONSTRUCTION.md and 99_VERROU_BOULES_DE_DROITES.md), Wu-Peng symmetry-free PDFs.
- Papers folder PDFs not read.

## N05. attack_surfaces_updated_2026-12-22.md

Original file: `notes/survey_2026-12-20_22/attack_surfaces_updated_2026-12-22.md`. Latest map of open attack surfaces after five primary-source audits. Source for Part I, section 11.

### Conway 99 (`srg(99, 14, 1, 2)`): Updated Attack Surfaces Map (22 Dec 2026)

Compiled from five parallel primary-source audits of:
- `papers/healygardner_2026_sdp_p9.pdf` (Zenodo `10.5281/zenodo.24763240`, 4 Dec 2026)
- `papers/healygardner_2026_rank38.pdf` (Zenodo `10.5281/zenodo.25484855`, 21 Dec 2026)
- `repos/harrisonpedrero-conway99/proofs/{00..09}_*.md` & `verifiers/verify_ranks_f3_f7.py`
- `repos/ibenarb-conway99-research/` (`results/rank36/2026-12-19-v1.0.1/rank36.pdf`, `2026-12-21-internal-review/README.md`, `docs/`, `RUNS.md`, `CHECKS.md`, `REPLAY.md`, `SOURCES.md`)
- `repos/1337isnot1337-conway-99/` (`STATE.md`, `research/eigenlattices/`, `experiments/logs/eigenlattices/`, `experiments/workspace/`)
- `repos/andrew-buchanan-Conway99/` (`Conway99-short-words.md`, `rank34/`, `high-triangles/`, `double-partners/`, `notes/`)
- `repos/conway-99-research/` (`wave46`, `wave54`, `wave80`, `wave128`, `wave137`, `wave140`, `wave149`, `wave151`, `wave152`, `wave154`, `wave159`, `wave162`, `wave163`)
- `notes/{attack_surface_merged,attack_surface_algebraic,attack_surface_automorphisms,attack_surface_computational,ai_era_claims_and_lit_check_2026-12-20,lit_search_methods_2026-12-22,failed_routes_ledger_2026-12-22,experiments_audit_2026-12-22,review_identities_check_2026-12-22,r36_verification_scope_2026-12-22}.md`
- `experiments/srg243_trades/{common,engine,far}.py` and `experiments/record_search/`

All third-party repos were inspected read-only; no untrusted code was executed.

---

#### Key Corrections & New Catches from This Pass

1. **Correction — `harrisonpedrero` Ch. 05 (`r = 34` 8-vertex Farkas dual) cannot break `r ≥ 36` or Barrier Theorem 4.7:**
   - Exact weight-22 `Γ₀(7)` identity (`l = 7^{a/2 - 6}`, `a = 44 - r`):
     $$l\bigl(193{,}442\,p_2 + 109{,}208\,p_3 + 10{,}223\,p_4 + 638\,p_5 - 1{,}024{,}188{,}242\bigr) + 994\,d_9 + 105\,d_{12} = 21{,}159{,}118{,}442.$$
   - Ch. 05 yields `W_shell ≥ 757,705,983,573/5 = 151,541,196,714.6` vs. cutoffs:
     - `r = 34` (`a = 10`): `149.14B` (`0.98×` — cleared, excess `12,015,896,893/5`)
     - `r = 36` (`a = 8`): `1,037.82B` (**`6.85×` short**)
     - `r = 38` (`a = 6`): `7,258.60B` (**`47.90×` short**)
     - `r = 40` (`a = 4`): `50,804.07B` (**`335.25×` short**)
     - `r = 42` (`a = 2`): `355,622.33B` (**`2,346.70×` short**)
   - Audit weakness inside `verifiers/verify_ranks_f3_f7.py` (ll. 266–279): every collision constant in `pairs` and `nonzero`, plus `k₄ = 4, k₅ = 2`, is **hardcoded without derivation**, and `graphlets_through8.json` (1,223 records, denominator 8) is trusted without re-derivation.
   - Ch. 05 also leaves `p₂, p₃` untouched at `462, 24,948`; `ibenarb`'s System F truncates dual shells at norms `2, 4, 6` (`L_{d,9}, L_{d,18}, L_{d,27}`), so `p₄, p₅` do not even appear in System F.

2. **New catch — `wave140`'s `UNKNOWN` Arf sign is resolved unconditionally:**
   - `wave140-arf-sign-lattice` splits `K = 1⊥ ⊂ Z_2^99` into `U ⊕ W` (`U = M_2`, rank 54; `W = L_2`, rank 44), proves `ε_R = (2 / det U)`, and leaves `plus` (`det W ≡ 5 mod 8`, `ε_R = +1`) vs `minus` (`det W ≡ 1 mod 8`, `ε_R = -1`) open.
   - Because `L = E_{-4} ∩ Z^99` is saturated in `Z^99` with `det(L) = 9 · 7^r` and `r` even (and `7` is a 2-adic unit), `det(W) = det(L) = 9 · 49^{r/2} ≡ 1 (mod 8)` unconditionally.
   - Therefore `det(U) ≡ 3 (mod 8)`, **`ε_R = -1`**, **`ε_E = +1`**, and the **`plus` Arf branch of `wave137`/`wave140` is impossible** (note `wave137` already found rational witnesses on the `minus` branch).

3. **New catch — `1337isnot1337`'s theta scripts hardcode stale upper bounds:**
   - `harmonic_theta.py:89`, `nine_cosets.py:83`, `averaged_extensions.py:36` still use `L7 ≤ 990`, `L8 ≤ 148,995` instead of `cube_shells.md`'s tightened `a ≤ 792`, `b ≤ 18,708`, `8C+21a ≤ 24,948`, `8C+42a ≤ 33,264`, `b ≤ 6C`.
   - `positive_theta.py:41` still uses `prism ≤ 1,386` instead of Buchanan's `P ≤ 852` (and `sparse-theta-flags.json` has negative coefficients on `prism`, so tightening `P` genuinely sharpens lower bounds).

4. **Prior self-audit reminder (`experiments_audit_2026-12-22.md`):**
   - The earlier `"558 twisted prisms"` count on `new243_trade_aut162` is a **vertex-labeling gauge artifact** (random relabelings give `1,566`, `1,606`, `1,586`); only closed-loop products (holonomies) of `S_opp` signs can be invariant.

---

#### Tier 1 — Live Mathematical Attack Surfaces (Laptop-Scale, Genuinely Untried)

##### 1.1 Dual-shell *upper bounds* on `L_{0,18}` (`y₂⁽⁰⁾`) and `L_{0,27}` (`y₃⁽⁰⁾`)
- **Why it matters:** The **only** known way to defeat Healy-Gardner's Barrier Theorem 4.7 (`healygardner_2026_rank38.pdf`, pp. 10–13).
- In System F (27 equations at `α ∈ {38, 40}`, 29 at `α = 42`), explicit nonnegative rational witnesses exist on the min-22 face **`K_{0,14} = K_{0,16} = K_{0,18} = K_{0,20} = 0`** — even when `g = 0` (`g ∈ {0, 33, 77}` verified). Hence **no** primal short-shell upper bound (`K_{0,16}, K_{0,18}`) and **no** `g(T) ≤ 1` bound cuts off the witness.
- The LP absorbs the deficit into unbounded class-0 dual shells `y₂⁽⁰⁾ = L_{0,18}` and `y₃⁽⁰⁾ = L_{0,27} = 8,316 + z` as the Fricke divisor `d_{27} = 7^{(46 - α)/2}` collapses (`16,807` at `α=36` → `2,401` at `38` → `343` at `40` → `49` at `42`).
- **Concrete targets:**
  - **`r = 42` (`α = 42`):** oppose Theorem 4.2's `32 y₁ + y₂⁽⁰⁾ ≥ 238` (`y₂⁽⁰⁾ ≥ 238` if `y₁ = 0`; `y₁ ≤ 4 ⇒ y₂⁽⁰⁾ ≥ 110`). Remark 4.3 notes degree convexity only kills `k = e(P) = e(N) ≥ 6`, leaving `k ∈ {0..5}` open.
  - **`r = 40` (`α = 40`):** combine with the new `O⁻(4,7)` discriminant-scheme cap **`N₂₀ ≤ 47,048`** (on `N₁₄ = N₁₆ = N₁₈ = 0`; Table 6, p. 16).

##### 1.2 `n ≥ 10` short-vector / unique-extension cuts on the *true* Gram `7 P_{-4}|_F`
- **Exact mechanism for why `p ≤ 9` failed (`healygardner_2026_sdp_p9.pdf`, Thm 3.7, `§6.1`):**
  - `B_+(F) = A_F + 4I_n` and `B_-(F) = 3I_n - A_F + J_n` have diagonal `4` and off-diagonal `{0,1}`, so `hᵀ B_±(F) h` is always even and `≥ 4` across all `6,534` graphs in `G_{≤9}` (`52.3M` checks at `n = 9`). Zero norm-2 short vectors, zero nontrivial unique extensions.
  - Under the **true** negative-eigenspace Gram `7 P_{-4}|_F = 3I_n - A_F + (1/9) J_n`, the **first onset of kernel / norm-14 vectors occurs right at `n = 9`**:
    - `F = K₃ □ K₃`, `h = 1₉`: norm `0` (unique non-PD Gram in `G_{≤9}`)
    - `F = K₃ □ K₃ - e`, `h = 1₉`: norm `14` (recovers `N₃ = 0`).
- **Untried:**
  - `n ≥ 10` short-vector / unique-extension cuts on `7 P_{-4}|_F` using **general integer `h ∈ Z^n`** (not just ternary).
  - Full **`⌊p/2⌋`-tuple Lasserre** moment matrices for `p ≥ 8` (explicitly omitted in Cor 3.6).
  - Coupling integral eigenlattice short-shell cuts directly into the `G_{≤p}` SDP (`p ≤ 9` keeps them separate).

##### 1.3 Pair-flag `m = 4, 5` blocks — starting with unexecuted `wave163` (`P = 0`)
- Healy-Gardner explicitly omitted **`m = 4` pair-flag blocks at `p = 8`** (Thm 3.2(ii)) and **`m = 5` pair-flag blocks at `p = 9`** (Thm 3.5), and did **not** exclude `P = 0` (his `p = 9` witness has `P = 196`).
- `repos/conway-99-research/attempts/wave152-four-root-order8` & `wave159` are precisely the `m = 4` pair-flag blocks at `p = 8`: through 15 cuts, negative eigenvectors appeared **exclusively** on root mask **3** (two incident edges + isolated root, dim 155) and mask **12** (two disjoint edges, dim 178).
- `attempts/wave163-coupled-conic-dual` (`DRAFT_UNEXECUTED`, blocked only by unrelated RAM pressure on the author's machine) compresses `U₃` (`≤ 6` cols, `Y₃ ∈ S₊⁶`, 21 coords) and `U₁₂` (`≤ 8` cols, `Y₁₂ ∈ S₊⁸`, 36 coords) into **57 scalar coordinates** over `1,125` columns `(1, x₇[208], x₈[916])` — seconds/minutes on a laptop via `sympy`/modular rank + `CLARABEL`/`SCS` + exact `LDLᵀ` replay.
- **Scope caveat:** targets `n₃ = 4,158` (`P = 0`), proving at most `P ≥ 1` (not Conway 99), and must be run on the *universal* `n₃ = 4,158` system rather than the conditional Wave 152/159 slice. Main upside: testing whether omitted pair-flag blocks strictly beat single-vertex projected Gegenbauer blocks (motivating `m = 5` at `p = 9`).

##### 1.4 Upgrading & finishing `1337isnot1337`'s exact SoPlex theta pipeline
- Zero new theory; all exact rational (`flint.fmpq_mat.rref()` + SoPlex exact simplex):
  1. Inject `cube_shells.md` (`a ≤ 792`, `b ≤ 18,708`, `8C+21a ≤ 24,948`, `8C+42a ≤ 33,264`, `b ≤ 6C`) into `harmonic_theta.py`, `nine_cosets.py`, `averaged_extensions.py`.
  2. Inject Buchanan's `P ≤ 852` and `R ≤ 97` into `positive_theta.py` and `nine_cosets.py`, plus Buchanan's `≤ 912` root cap on `B₀` at `r = 34`.
  3. Run **`harmonic-jacobi-joint` deg 12, order 22** (`triangle + point`, all 5 ranks `unknown` in raw Z3) through `flint` + SoPlex.
  4. Run the **never-tested `edge` and `nonedge` frames** (`harmonic_theta.py:73`: `FAMILIES = {'point':(28,99,9), 'triangle':(4,231,3), 'nonedge':(6,4158,81), 'edge':(8,693,18)}`).
  5. Resolve `nine_cosets.py` with `aux=['prim','root','16a','16b']` at `r = 36, 38, 40, 42` (only `r = 34` finished in `nine-34-exact.log`), finish `positive_theta.py` at `r = 36..42` (`r = 36` exported only), and finish `point-line.log`, `convex42.log`, `extended-pairs.log`.
  6. Prune the `plus` Arf branch from `wave137`/`wave136` using `ε_R = -1`.

##### 1.5 Joint `(-4) ↔ (+3)` eigenlattice & `(F₃, F₇)` coupling
- Completely unrun in every repo:
  - Couple `-4` (`L`) and `+3` (`M`) theta identities through shared `r`, `P`, `n₃`, order-`≤ 6` counts, and simultaneous projections of each vertex `eᵢ` into both eigenspaces.
  - **`harrisonpedrero` Ch. 08 rank-29 exterior lattice `L`** (`proofs/08_rooted_15_cocliques.md`): `det L = 2 · 3^{16+2d} · 7^{1+a}` couples `F₃`-rank `d = dim ker_{F₃} Bᵀ ≤ 9` and `F₇`-rank `a = 44 - r ∈ {2,4,6,8}` inside the same lattice!
    - **Kneser-neighbor coupling:** for `H ⊥ Q ⊂ Λ₃₂^{(η)}` (`Q = A₂(7) ⊥ ⟨42⟩`, `det = 6,174`, independent of `a, d`), *every* `η ∈ Q*/Q` with `q(η) ≡ 41/42 (mod 2)` gives a distinct even unimodular rank-32 overlattice sharing the exact same `H` and `Q` (e.g., `η_a = (-6,1,-1)` lifts to norms `[8..12]`, `η_b = (2,0,5)` lifts to `[6..22]` with explicit norm-6 vectors at `b_r = 7`). At **`r = 42` (`a = 2`)**, `det₇(L) = 7³` already matches `det₇(H)` (zero 7-adic extension needed!).
    - **Guaranteed non-rootless `det 126` embedding:** `Q₁₂₆ = A₁ ⊥ [[6,3],[3,12]]` contains an **explicit `A₁` root pair** orthogonal to `L_ext`, so Venkov degrees `2, 4, 6` terms are forced nonzero and locked to roots of `L_ext`.
    - **Hoffman 22-coclique dual criterion:** `∑ z_i(z_i+1) = ||y||² + (3/2)m² - 11m ≥ 0` with equality at `(m, ||y||²) = (2, 16)` (disjoint 22-coclique) or `(7, 7/2)` (extending `S` to a 22-coclique) — linking the `α = 22` stratum directly to norm-16 dual vectors in the rank-44 lattice (`A₁^ρ, ρ ≤ 3`).

##### 1.6 Sharpening `ibenarb` §5–6 + untouched `harrisonpedrero` Ch. 03–07 hooks
- **`ibenarb` §5 at `r = 36`:**
  - Replacing `G ≤ 77` with Zhang's `G ≤ 63` adds **`~1,115` to `b_min`** at *fixed* multipliers (`15,507,515,214,199,008 / (2 · 97,322,540,298,984) ≈ 79.67` unsigned norm-18 fields per unit reduction in `G`).
  - Untouched in §5: Ch. 07's `q ≤ 850`, `S ≥ 18`, `3q = 2079 - S + U + 9G`, `78q + 8S + 4U + 3(3D + R₀) = 66,528`, `18M ≤ 23S + U`, `H₆ ≥ 210,894`; moments `h ∈ {2, 5}`; Fourier orders `j = 14, 15`; and **any harmonic polynomials on `A₈` or `√7 A₈`** (`A, B` only used `p = 1`).
- **`ibenarb` §6 (`b ≤ 6,160`):**
  - 9 of the 10 triple patterns (`778..999`) do not use `rk₇(R(W)) ≤ r` or local triangle/prism/naked-square (`S ≥ 18`) weighting; alternative smaller rooted frames (e.g., 3-set `Q` in `N(x)`) and joint `016 + 018` packing inequalities `αa + βb ≤ C` are also untried.
- **Healy-Gardner `sdp_p9` Remark 5.8:** full orbit classification of the **26-vertex `C₄`-seed `N(o) ∪ N(z)`** (sampled `min P_{aa} ∈ [12.74, 13.25] > 12`) to tighten `N₂₀`.
- **Buchanan `rank34` extension:** extend the ADE residual-Gram root-cap method (`≤ 912` roots in `B₀` at `r = 34`) to `r = 36, 38, 40, 42`.
- **`harrisonpedrero` Ch. 03 (`CE ≠ EC ≥ 84`, `rk_R(C₁ - C₂) ≥ 6`, no 18-cycle ladder) & Ch. 04 (no square-parallel orientation):** not yet injected into `ibenarb` §4 (`d(T) ∈ {3, 4}` wings).
- **`wave80` 3-class `{0}, {±3}, other` hull/complete enumerator:** `[99, 44]_7` unconditional evaluation code with `d(C⊥) ≥ 6`, hull `R = row_{F₇}(S)`. Full CWE (`1.62×10⁹` states) is infeasible, but the 3-class specialization has **`C(101, 2) = 5,050` states** (feasible in SoPlex). At **`r = 42`**, anisotropy of `C/R ≅ O⁻(2,7)` forbids every norm-14 word (self-dot `0 mod 7`) from lying in `C \ R`.
- **Exact order-7 subgraph-frequency *ILP* (Comp V6, narrowed):** only integrality (coupling `arXiv 2608.19410` order-7 counts with `G ≤ 97`, `N₂ ≥ 1,602`, `P ≤ 852`, `δ ∈ 3Z`, `H₆ ≥ 210,888`) survives `sdp_p9`; low odds, hours to test.

##### 1.7 Unaveraged / phase-retaining rooted SDP (`S₄`-holonomy on `KG(7,2)`)
- Healy-Gardner's `§4` Terwilliger SDPs and Wu–Peng's 3/4-point cones average over `B₇` / `W(B₇)`, destroying the discrete `S₄`-gain-graph / Fano-plane holonomy obstruction at `m₂(x₀) = 21`. Wu–Peng note that retaining all phases on 4 involution cells requires **8 physical vertices** (outside their cones).

---

#### Tier 2 — Defect-Finding & Verification Audits (Highest Immediate Credibility Leverage)

*(Does not solve Conway 99, but tests uncertified pillars currently treated as closed.)*

1. **Auto V6 — Truth-test Machuca's `PENDING` pruning rules:** Both C++ engines share hand-proved cuts marked Lean `PENDING` (`corank-2 rank-13 cut`, `Corank0_Sq`, `MsSExactSquare`, `W15`) and **disagree on `542 / 2,386` blocks at depth 3** (up to 9,571 extra leaves). Generate small random signed systems satisfying each rule's hypotheses and brute-force the conclusion. *Cost: days on laptop.*
2. **Auto V7 + `srg243_trades/engine.py` — Unified Wu–Peng + Machuca `(0,7,0)` small SAT:** Combine Wu–Peng's `F₂`-rank-26 / `G270` reductions with Machuca's no-twin / kind-2 `≤ 2` reductions into one ~2,350-bool `CardEnc` + `Glucose4` instance, validated on `bvls243`'s `x ↦ -x` central inversion. *Cost: days on laptop; both a clean-room verifier and a ~1% existence lottery.*
3. **Auto V2 — Positive-control audit of Djematene's `order2.tex` §§2–4:** Run the `|Fix| = 1` reduction on real SRGs (`bvls243` `x ↦ -x`, `K₃ □ K₃`, and all other involution-bearing graphs among the 8 in `common.py`). *Cost: 1–2 days.*
4. **Targeted audit of `ibenarb` v1.0.1 (`r = 36`)** (see also `r36_verification_scope_2026-12-22.md`):
   - **Softest point:** `check35 → 480` (`7.46B → 806M → 480` leaves) has **no second implementation** across intermediate rejections (only 105 jobs spot-checked, yielding 37 float-filter disagreements, all certified negative).
   - **Un-replayed `a = 0` runs:** `d = 3`, extended `d = 4/6`, full Fano 33,508 reps, and both 507-block §6 searches (`788, 789, 888, 889, 899`, `37.2M` nodes) + `nine-classes.tsv` (especially class `18182` = `26011/26014`).
   - **Hard hand-proof spots:** `§5.8` deficit transfer (`(5,2,3,4)`, `(5,3,3,5)`, involution `θ_j`) and `§5.5` eq. (10)–(11).
   - **Symmetry-soundness sweep:** internal review caught a near-miss **false symmetry** in `kerne480.jsonl` record 0 (preserving `|S_i ∩ S_j|` without preserving marked support); audit `§3.2`, `§4.3`, `§4.5`, `§6.3–6.7`, `§7.2–7.4`.
   - Note: Healy-Gardner's Prop. 4.8 (`g ≤ 33` + `ZAEHLAUDIT` rows) widens `r = 36` from **`+1.5%` to `+58.4%`** (`K_{0,18} ≥ 19,518` vs `12,320`), conditional on both unrefereed works.
5. **Audit `harrisonpedrero` Ch. 05 (`r = 34`):** Re-derive the hardcoded collision constants (`verify_ranks_f3_f7.py` ll. 266–279), `k₄ = 4, k₅ = 2`, and `graphlets_through8.json`.
6. **Auto V1 — Involution-split rank-54 3-eigenlattice 2-adic coupling:** Under `(0,7,0)`, `T⁻ = L(2)` (rank 27, det `7^c`) glues to `T⁺ = M⁺(2)` (rank 27, det `7^a 11^b`) over `(Z/2)²⁷`. Distinct from the symmetry-free rank-44 lattice. Check Machuca notes 81–84 first; *cost: <1 day, ~5% chance of computer-free `|Aut| = 1` closure.*
7. **Guaranteed finished artifact:** Standalone **Lean 4 formalization of Djematene's 2-page `C₃` proof** on Mathlib's `SimpleGraph.IsSRGWith` (zero Conway 99 entries on Palomar yet; Djematene's repo is private; Machuca uses custom `ConwayAdj`).

---

#### Tier 3 — Constructive / Existence-Side Attack Surfaces

- **Constrained 84×84 outer-layer RRR (NOT vanilla Seidel RRR):** Djematene's `{0,1}` RRR solved Gewirtz `srg(56,10,0,2)` in 82s where Seidel RRR failed. Pin the **14 blade matchings** into `P_A` (fixing 15 vertices and `λ=1, μ=2` around one root by construction). **Hard gate:** must crack `srg(35,16,6,8)`, `srg(56,10,0,2)`, and `srg(81,20,1,6)` before touching `99`.
- **Exact SAT/MaxSAT LNS (patterned on `srg243_trades/engine.py`):** First measure minimum `freemask` radius yielding non-isomorphic trades on `srg(243,22,1,2)`; then unfreeze local multi-vertex/blade neighborhoods minimizing exact `∑(cn - target)²` under hard 14-regularity (never the flawed CAISc metric). Diagnose Doguqann's `3,811` graph first to see if any vertex layer has `< 100` bad pairs.
- **Anchored constructive search on `d(T) ≤ 2, q(T) ≤ 10`** (Wu–Peng guarantees `≥ 7` such root triangles if Conway 99 exists).
- **Conditional `α = 22` lottery:** sample super-simple `2-(22,4,2)` designs (max pairwise overlap `≤ 2`) and attempt extending to the 77-vertex 4-regular outside graph `D` (`spectrum 10¹, {3,-4}⁵⁵, {0,-1}²¹`).

---

#### Tier 4 — Cluster-Scale Exhaustive Routes

- **Wu–Peng inner-layer census (`1.4256 × 10¹¹` unnamed layers)** intersected with **Wu–Peng's `d(T) ≤ 2, q(T) ≤ 10`**, **Azarija–Marc partitioned interlacing** (`[-4, 3]`), **incomplete-patch `τ + 4w ≡ 0 mod 7` trace tests**, and Buchanan's `G ≤ 97`. (Pilot of `10⁴–10⁵` layers is laptop-scale; full run is `4×10³–4×10⁵` core-hours.)
- **`α = 38` remaining 486 `N₃ = 0` orbits of `g(T) = 3`** (563 total, 854,400 reduced charts; several thousand workstation hours per Healy-Gardner).
- **`α = 40` `g(T) = 6` (`k_max = 9`)** and remaining **`72/120` `e ≥ 1` same-shift `Z₆` charts** (`d_glob = 0` branch; Theorem 3.1 already kills `d_glob ≥ 1`).
- **Full DRAT/LRAT certification of `r00`** (2,848 blocks; `50–500` CPU-h).
- **Note on `g(T) = 1`:** hits a Burnside barrier of `≳ 1.008 × 10⁸` `N₃ = 0` orbits (`≈ 1.435 × 10¹¹` at `g(T) = 0`), `99.74%` with `rk₇ ∈ {34, 35}`.

---

#### Cleanly Killed / Drop List

| Surface | Reason Killed / Blocked |
|---|---|
| Plain multipoint spherical / counting SDP `≤ 9` | Feasible in both eigenspaces (`healygardner_2026_sdp_p9.pdf`; Liao–Yu CSV bound `99` for `h = 2..6`) |
| `harrisonpedrero` Ch. 05 8-vertex Farkas at `r ≥ 36` | `6.85×` short at `r=36`, `47.9×` at `38`, `335×` at `40`, `2,347×` at `42`; misses System F |
| Beckmann 5-glue + harmonic System F at `r ≥ 38` | Barrier Theorem 4.7 (`K_{0,14..20} = 0` feasible even at `g = 0`) |
| Pure scalar theta / maximal-extension LPs at `r = 34..42` | `averaged_extensions.py` feasible in <1s; `nine-max-integrality` has explicit integer witness at `r = 42` |
| Symmetry-free 2-adic / Milgram / Hilbert / genus on `r = 34..42` | Every local invariant is identical across all even `r` (`O⁻(r,7)`, `det L ≡ 1`, `det M ≡ 3 mod 8`) |
| Ordinary WEs of `[231, r]_7`, `[99, 44]_7`, `[231, 11]_3` | Explicit code/formal counterexamples (`wave46`, `wave54`, `wave80`) |
| Equiangular-line bounds | Taylor gives `344` lines at `1/7` in `ℝ⁴³` (vs `99` in `ℝ⁴⁵`) |
| Wilbrink–Brouwer `(57,14,1,4)` transfer | Prism lemma slack `30`; `C(7,2)·4 = 84` exact match; no pigeonhole |
| `2-(22,4,2)` super-simple design nonexistence alone | Exists (Gronau–Mullin 1992) |
| `wave149` single-branch `36 × 60` factorization | Strictly conditional on one permutation system; neither refutes `P = 0` nor builds a graph |
| Vanilla Seidel RRR | Failed `srg35`, `srg56`, `srg81`, and `srg99` (`gap ≈ 22.9`) |
| Random-start 2-switch SA (`experiments/record_search/`) | Topped at `3,168/4,950` vs Doguqann's `3,811` plateau (itself below degenerate CAISc `3,888`) |
| Raw `S_opp` prism sign counts | Vertex-labeling gauge artifact (only closed-loop holonomies are invariant) |
| `|Aut|` orders `5, 7, 11, 13`, `3`, and 18 `|Fix| ≥ 3` involutions | Closed (note: `r = 3` and `(0,7,0)` are the only residual verification nuances; `(0,7,0)` is 100% of the open `|Aut|` gap) |
| `wave128` motif Gauss phases / `Z₈` lift | Phases independent of `k = r - 12`; `Z₈` lift has `4.42M` raw states before geometry |

---

#### Status of `|Aut(G)| = 1` Summary

- **Orders 5, 7, 11, 13:** Closed (published + Lean/LRAT). Zero ROI.
- **Order 3:** Mathematically closed (Djematene `preuve_c3.tex`, Machuca Lean `no_QMData`, drkang7). Only minor housekeeping (2 h control on a real `C₃` SRG / full Lean bridge).
- **Order 2 — 18 profiles (`|Fix| ≥ 3`):** Closed.
- **Order 2 — `(0,7,0)`, `|Fix| = 1`:** 100% of the open gap; **no end-to-end certificate**. Five agreeing exclusions, but Machuca's engines differ on `542 / 2,386` blocks at depth 3 + share `PENDING` rules; Djematene's repos are private with uncertified search/transfer rule; `mizopl` has `1,199 / 3,580` B6 orbits (2,381 tail open). High-ROI laptop slices: Auto V6, V7, V2, V1.

## N06. r36_verification_scope_2026-12-22.md

Original file: `notes/survey_2026-12-20_22/r36_verification_scope_2026-12-22.md`. Scope of an independent check of the rank-36 exclusion.

### Scoping an independent check of the r = 36 exclusion

22 December 2026. Repo: `repos/ibenarb-conway99-research` (read), shallow clone, commit fd799ed, 21 Dec. Nothing from it was run, built or imported. Proof: `results/rank36/2026-12-19-v1.0.1/rank36.pdf` (65 pages); section numbers below refer to it. Code and records sit in `Conway99_R36_Public_1.0.1.zip` next to it, listed and read through `unzip -p` only.

Notation: r = rank_F7(I + 2A - J) = 36. In the paper's sections 5 to 9, a and b are NOT our a = 44 - r: they count norm-16 and norm-18 integral (-4)-eigenvectors ("fields") up to sign.

#### Answer

A full independent check in about a week of part-time work: **no** (derived). CPU and RAM are not the obstacle. The obstacle is several thousand lines of reimplementation and about 30 pages of dense counting arguments. My estimate is 3 to 4 weeks part-time for the whole thing. A useful partial check (section 5, the certificate, the endpoint) does fit in a week.

#### Why it beats the bound we expected

The proof does not use harrisonpedrero's graphlet bound W at all (read, section 5). It replaces one theta identity by a much larger system:

- glues V0 (the eigenlattice) to auxiliary lattices, giving five level-7 lattices V, A (A8), B (sqrt7 A8), C and E (binary, determinant 63);
- extracts 14 linear identities, three of them with harmonic polynomials (Cq, Eq of degree 2; Q4 of degree 4, which needs the entry histogram of the short vectors);
- adds 8 combinatorial inequalities (mark, zz, from2, ws, m3, m4, C3, X1);
- feeds in N14 = 0 (section 3) and at most 2 grids per triangle, so G <= 77 (section 4);
- combines with explicit integer multipliers to 588816548047728 K(0,16) + 97322540298984 K(0,18) >= 1217177783118513216.

With K(0,16) = 0 this gives b >= 6254 (arithmetic checked, derived). A packing bound gives b <= 6160. The margin is 94 vectors, 1.5%.

#### Steps, inputs and evidence type

Types: H = hand argument; EC = exact computation with a certificate that can be checked as data; NC = computation with logs or counters only, no certificate for the negative decisions. All rows are (read).

| # | Step | Input | Type | Size as reported |
|---|---|---|---|---|
| 1 | §2: short fields are 0, ±1; bipartite supports; norm >= 14 | eigen-equation counting | H | |
| 2 | §3 Lemma 3.1: non-square determinant | lattice Gauss sum | H | |
| 3 | §3: no norm 14 | Fano labelling, 33,508 cubic diagrams, extension search | NC (28 interval records) | 71M lifted rows |
| 4 | §4: d(T) <= 2, so G <= 77. d=5 by hand | rank tests on local stars | reductions H; d=3 (563 anchors), d=4 (15 cases), d=6 (68 stars) NC | 1.3M words; final d=6 case has a small hand-checkable contradiction |
| 5 | §4.6-4.7: prism multiplicity lemmas | counting | H | |
| 6 | §5.1-5.3: lattices, theta transformation, basis of forms, 14 identities | standard modular forms | H + exact computation, fully recomputable | minutes |
| 7 | §5.4-5.9: the 8 inequalities, moment transfer | counting on short shells | H, plus one tiny enumeration table in §5.8 | table reproduced by me (derived) |
| 8 | §5.10: integer combination | `coefficients.json` | EC | seconds |
| 9 | §6: b <= 6160, ten inner-product patterns 777 to 999 | gluing 2 or 3 norm-18 supports | reductions H; all searches NC (stated on p.43) | 9-pair 219M nodes (about 3 min); 8-pair edge 30M nodes (30 s); 2,000,194 pairs, 6.7M unions, about 37M nodes |
| 10 | §7.1-7.2: norm-16 support, five shore matrices, 478/338 orbits | counting + small enumeration | H + small computation | 4,985 lists |
| 11 | §7.3: no edge inside H | 1,310 marked inputs, 263k then 82k extensions, 2 survivors | coverage NC; the 2 survivors EC (integer witness, value -8) | small |
| 12 | §7.4-7.5: 86 incidence table families | enumeration | NC, hashes only | 40M records |
| 13 | §8.1-8.5: 52,047 intervals, 7.46e9 graphs, 806M pass the 35-vertex filter, 480 occurrences | float-proposed, integer-confirmed rejections | NC (integer witnesses only for 33 early intervals) | 1.1e11 search nodes; about 36 core-hours (inferred from a log of about 10,000 s for 40k jobs on 10 workers) |
| 14 | §8.6: the 480 cores do not extend (26,288 stars, 1,059,791 extensions, all rank 37 or 38) | F7 rank | EC in part (`beleg480.txt` names one obstructing pair per star); the star list must be regenerated | 11M matrix tests, small |
| 15 | §9: assembly | | H | |

#### What an independent check would take (derived estimates)

| Part | Method | Code | CPU / RAM on our laptop | Human time |
|---|---|---|---|---|
| Steps 1, 2, 5, 10, 14-15 logic | re-derive by hand (agent drafts, we review) | none | none | 2 days |
| Step 6 + 8 | own Python, exact integers; their multipliers as data | 300-500 lines | minutes, < 1 GB | 1-2 days |
| Step 7 | line-by-line referee read; no data can stand in | small spot checks | negligible | 2-4 days, the hardest part |
| Step 14 | own C++ from the lemma; `kerne480.jsonl` and `beleg480.txt` as data | 300-400 lines | under 1 CPU-h | 0.5-1 day |
| Steps 3, 4 | own code | 600-900 lines | a few CPU-h | 2 days |
| Step 9 | own code, likely SAT or exact cover for the last stage | 1,200-2,000 lines | a few CPU-h, < 2 GB | 3-5 days |
| Steps 11-13 | own C++; exact or double-proposed, integer-confirmed witnesses | 1,200-1,800 lines | about 36 core-h at their speed, so about 9 h wall on 4 workers; allow 2 to 3 nights. Stream the tables (about 0.7 GB); RAM < 2 GB | 3-5 days |

Their code would not run here anyway: it wants x86 AVX2/BMI and the laptop is arm64 (read, verification guide §2.1; `uname`). Our venv is enough for everything except speed, where we need C++.

Data checkable with our own checker: `coefficients.json`; the four order-24 witnesses; the two 43-vertex witnesses (-8); the 37 integer vectors in `witness35.jsonl`; `kerne480.jsonl` and `beleg480.txt`; the pair permutations in `pairs43.json`. None of these certifies coverage. Coverage is where the proof can fail (the authors say this too, section 9).

**Suggested one-week scope.** (1) Recompute the 14 rows from scratch and verify the combination and b >= 6254. (2) Referee §5.4-5.8. (3) Independent endpoint on the 480. A single wrong lattice row or inequality kills the a = 0 branch, and the 1.5% margin leaves little slack.

#### Findings on a first read

No error and no circularity found (read; I did not verify most arguments). The ordering is sound: §5 uses only §3 and §4; §6 assumes no norm 16 and applies only in that branch; §7-8 use no bound on b.

Checked by me (derived, scripts in `<scratchpad>/r36/`):
- §5.8 enumeration table: all nine rows reproduced exactly with a 30-line script written from the text.
- b >= ceil(1217177783118513216 / (2 x 97322540298984)) = 6254; shortfall at b = 6160 matches 18164086635030336.
- By hand: ranks, weights and 7-exponents of the five lattices; harmonicity of Cq, Eq and the 2/69 in Q4; §5.9 constants 12, 52, 16, 60; §6 totals 6,706,054 and 998,544; 18b <= 2 x 55,440.

Weak spots (read):
1. Several searches were not rerun for this release: degree 3, degree 4, degree 6, and both 507-block searches of §6 (`results/rank36/2026-12-19-v1.0.1/RUNS.md:54`). §4 (p.13-14) says only two of the 563 degree-3 anchors were replayed. §6.6 (p.40) assumes no later replay.
2. Between the order-35 filter and the 480 occurrences, intermediate rejections were never rerun by a second implementation (`results/rank36/2026-12-21-internal-review/README.md:29`). That review also relied on earlier checks for the other local degrees, the Fano exclusion and several lemmas (same file, around line 39 onward).
3. The text calls some internal computations "independent" (§4, pp.13-14). All authors and reviewers are AI systems run by one project; the coordinator claims no mathematical authorship (title page).
4. §6 gives no certificates for failed branches (p.43, stated by the authors).
5. A second filter disagreed with theirs on 37 graphs at order 35; each has an exact witness, so these are harmless (verification guide §5.4). It shows that the float-guided filter is implementation dependent in one direction.
6. The 1.0 archive was withdrawn after a Defender alert on a JavaScript file (`CHANGES.md`). Another reason to use it as text and data only.

#### Healy-Gardner

- Zenodo 25149754 (13 Dec) predates the announcement and does not mention Beckmann (search, record page). The local `healygardner_2026_rank38.pdf` matches record 25484855 (its §8 cites that DOI).
- 25484855 (read, §4 and §8.1): it takes Beckmann's v0.1 (17 Dec) as an assumption, not as verified. It generalises the lattice system to all ranks in its own stdlib code and reports that its 225/225 entries of 13 rows match a transcription of theirs, with Fricke identities tested on real control lattices. That is a partial outside check of the modular rows (not of Q4 as far as the match goes, and not of the counting arguments). I did not run or inspect that code.
- Proposition 4.8 there: assuming v0.1 plus its own g(T) <= 1, K(0,18) >= 19,518 against the cap 12,320, a margin of 58% where the original has 1.5%. Conditional on two unrefereed works.
- §8.1 calls "independent line-by-line verification" of the v0.1 exclusion, especially the norm-16 completeness and the counting rows, the highest-value open check at rank 36.
- `healygardner_2026_sdp_p9.pdf` cites Beckmann only for a symmetry audit archive and states that its own bounds do not close rank 36 (Remark 5.8).
- So "he builds on it" is true conditionally: Proposition 4.8 and Corollary 4.9 assume it.

#### External checks so far

- GitHub (search, `gh api`, read only): 0 forks, 0 stars. Issue #4 invites checks and has one comment, by the authors (a ZIP correction). Issue #3 is about another topic. PRs #1 and #2 are the authors' own and old.
- One web search found no outside verification (search). It was not exhaustive: I did not sweep every other Conway-99 repo.
- Conclusion: apart from Healy-Gardner's partial row match, I know of no external check.

## N07. review_identities_check_2026-12-22.md

Original file: `notes/survey_2026-12-20_22/review_identities_check_2026-12-22.md`. Numerical check of every identity proposed by the two outside reviews.

### Check of the identities proposed in review_01 and review_02 (22 Dec 2026)

Computed on the 3x3 rook graph srg(9,4,1,2) and on Djematene's eight srg(243,22,1,2) graphs (edge lists read as data). Every graph was first checked to be srg(v,k,1,2). Code and raw output: `math/conway99/scripts/identity_check/` (check.py asserts every identity below on all 9 graphs; post.py does the fits and the bounds; res.json holds the numbers). A Sonnet agent wrote and ran the code; its write-up step was cut off, so I read the output and wrote this note myself.

Notation: v, k with lambda=1, mu=2; eigenvalues k, r, s (r = 3, s = -4 at 99). N is the point-triangle incidence matrix, G = N^T N, K = G - 3I (triangles meeting in a point), A_i = disjoint triangle pairs with i cross edges, P = induced prisms = number of A_3 pairs.

#### Verdicts

| # | Claim | Verdict | General form | New information beyond P, G, r? |
|---|---|---|---|---|
| 1 | M_T = A_1 + 2A_2 + 3A_3 = N^T A N - 6I - 4K | TRUE | also M_T = G^2 - (k/2+4)G + 6I | no: a polynomial in G, so its spectrum is fixed by the parameters |
| 2 | Z = N^T A N - 3G + 4I - J = 2A_3 + A_2 - A_0 | TRUE | Z = G^2 - (k/2+3)G + 4I - J | no, spectrum fixed by parameters |
| 2a | Z has exactly two eigenvalues (4^187, (-17)^44) at 99 | TRUE, but it is a coincidence of 99 | eigenvalue on the theta-eigenspace is (k/2+theta)(theta-3)+4. That equals 4 exactly when theta = 3, which holds only for the 99 member of the family. At 243 Z has four eigenvalues (-260, -44, 4, 19) | Two eigenvalues only gives a strong structure once Z is a {0,+1,-1} matrix, i.e. when P = 0. YesterdaysLemon waves 38 and 51 already worked that case and found it feasible |
| 3 | Per-triangle identities N_2(T)+3P(T) = 36, N_1(T) = 144+3P(T), N_0(T) = 32-P(T) | TRUE | 3(k-2), 3(k-2)(k/2-3)+3P(T), (t-1-3(k/2-1)) - 3(k-2)(k/2-2) - P(T) | so P = 0 does force A_0, A_1, A_2 to be regular. True, but the per-triangle prism count P(T) is the only free local datum |
| 4 | Every edge lies in exactly k-2 = 12 induced 4-cycles | TRUE | k-2 | no |
| 5 | S_opp (693x693) is symmetric, (k-2)-regular and satisfies D S_opp = (A+I) D | TRUE | eigenvalue theta+1 on D^T V_theta (4 and -3 at 99) | none from these facts alone |
| 5a | tr(S_opp^3) = 6P, independent of orientation | TRUE | checked on all 9 graphs and under a random reorientation | it is P again |
| 5b | tr(S_opp^4) carries new information | TRUE | not a function of P: a least-squares fit of tr(S_opp^4) on (1, P, G, F3 ranks) over the eight 243-graphs leaves residuals of 65,000 to 270,000 | yes, it is a genuinely new invariant (signed 4-cycles of the opposite-edge relation; the negative ones are 0 for BvLS and twin243 and 7,776 to 16,038 for the others) |
| 5c | Moment bound on ker D forces something at 99 | FALSE as a lever | using the known traces on the 595-dim cycle space (-84, 7056, 6P-2268), the Hankel bound gives tr(S_opp^4) >= about 101,300 at P = 0 and about 103,200 at P = 852, far below the trivial count 693*12*23 = 191,268 | the simplest version of the review_02 S_opp attack gives nothing |
| 6 | 63 P_{-4} = 27I - 9A + J and 77 P_3 = 44I + 11A - 2J | TRUE | P_s = (rI - A + (k-r)/v J)/(r-s), P_r = (A - sI - (k-s)/v J)/(r-s); checked idempotent | no |
| 7 | Delsarte LP on the 231 triangle vectors in S^43 (inner products 1, 1/4, 0, -1/4, -1/2) | gives only P <= 1155 | degree 3 gives P <= 1155 (the review's "Schur cube" bound); degrees 1 to 40 never exclude P = 0 | no; matches the wave20 failed route |
| 8 | Any symmetric hollow +-1 matrix with spectrum (70^1, 7^44, (-7)^54) switches to an srg(99,14,1,2) | TRUE | S = J - I - 2A has eigenvalue v-1-2k on 1 and -1-2theta on V_theta, so (70, 7^44, (-7)^54) is right. Tested: a random switching of each test graph was undone exactly by the signs of the top eigenvector | the formulation is sound; whether RRR on it works is a separate question (see the overlap audit: Djematene's {0,1} RRR failed on srg(81,20,1,6)) |
| 9 | Every graph cospectral with (14, 3^54, (-4)^44) is 14-regular | TRUE | sum of squared eigenvalues 1386 = 99*14 = v*k, and the largest eigenvalue equals the average degree only for regular graphs | no |

#### What this means for the review ideas

- The 231-triangle operators (Z, M_T) are fixed polynomials in N^T N. Their only content is at P = 0, where they become signed graphs. That case was already examined and found feasible (YesterdaysLemon waves 38 and 51). Low priority.
- S_opp is real and its fourth moment is a new invariant that the eight 243-graphs separate. But the first moment bound that uses it is far from binding. Any use needs a full SDP on the edge space, not trace inequalities.
- The Seidel switching formulation is correct and is the cleanest input for an RRR run, but it must first beat srg(81,20,1,6), where {0,1} RRR failed.
- Side data: the eight 243-graphs have F3 ranks of A - 4I from 67 (BvLS) to 95, and F3 rank of N from 231 to 237. P and G move together with these ranks but do not determine tr(S_opp^4).

## N08. overlap_audit_review_ideas_2026-12-22.md

Original file: `notes/survey_2026-12-20_22/overlap_audit_review_ideas_2026-12-22.md`. Which of the outside review ideas were already tried by others.

### Overlap Audit: Which Proposed Attack Angles Were Already Tried in Cloned Repos?

Date: 2026-12-22

Cross-checks every attack angle proposed across [review_01_attack_ideas_2026-12-22.md](review_01_attack_ideas_2026-12-22.md), [review_02_attack_ideas_2026-12-22.md](review_02_attack_ideas_2026-12-22.md), and [attack_surface_merged_2026-12-22.md](attack_surface_merged_2026-12-22.md) against all 7 cloned repos in `math/conway99/repos/`, all 14 README snapshots in `notes/readme_snapshots_2026-12-20/`, and Djematene's `amazing-source/conway99-c1` notes (`notes/92_CONSTRUCTION.md`, `notes/99_VERROU_BOULES_DE_DROITES.md`).

---

#### Summary Table

| Proposed Attack Angle | Status in Existing Repos | Exact Prior Work Found | What Remains Genuinely Untried |
|---|---|---|---|
| **1. Elser's RRR / Douglas–Rachford** | **PARTIALLY DONE (and hit a wall at `v = 81`)** | **Djematene (`conway99-c1/notes/92_CONSTRUCTION.md`, Sep 2026)** already implemented `{0,1}` adjacency RRR (`rrr_srg.py`), rooted `84×84` RRR (`rrr_rooted.py`, incl. `P=0`), and `99×231` line SVD RRR (`rrr_lines.py`). Found Hoffman–Singleton (`v=50`) in `< 2 s` and Gewirtz (`v=56`) in `82 s`, **failed on Brouwer–Haemers `srg(81,20,1,6)`** in 10 min. `Doguqann` also tried Douglas–Rachford spectral projection (`35%`). | **Seidel switching-class RRR** (`S ∈ {0,±1}^{99×99}`, `spec = (70¹, 7⁴⁴, (-7)⁵⁴)`, zero regularity constraint, `2⁹⁸` switching mates per solution). **New real kill-test:** must first crack **`srg(81,20,1,6)`** (where `{0,1}` RRR failed!), not just Hoffman–Singleton (`v=50`). |
| **2. 231-Triangle Signed Graph `Z = 2A₃ + A₂ - A_∅` (`Z² + 13Z - 68I = 0`) & 3-Triangle Relaxation at `P = 0`** | **LARGELY ALREADY DONE (negative / feasible!)** | **`YesterdaysLemon` Wave 38** derived `S² = 13S + 68I`, `spec = 17⁴⁴, (-4)¹⁸⁷`, `tr(S³)/6`, `tr(S⁴) = 3,722,796` (200,277 C4 imbalance) → feasible. **Wave 51** solved the exact symmetric 3-triangle triple-count relaxation on `(I,K,D,C,B)` with valencies `(1,18,32,144,36)` and `S²+13S-68I=0` → **feasible** (exact integer tensor `(288,0,288)`, though average tables fail associativity `81 ≠ 153`). **Wave 62** ran 1-root Terwilliger SDP on 84 signed edges of `K₇` → feasible for all `y ∈ [0,42]`. **Djematene (`notes/99`)** tested 3-triangle (`9`-point) configurations with 4 frames of the 231-line space (incl. dim 132) → **negative (`P ∈ [0,1155]`, `P=0` survives)**. | Full **3-point Terwilliger PSD matrix blocks** on the 231-point spherical 2-design `{t_T/2} ⊂ S⁴³` with forbidden inner product `-1/2` (Wave 51 was linear-only; Wave 62 was on 84 vertices). However, the Wave 51 + Djematene `notes/99` feasible points substantially lower prior odds. |
| **3. Signed 693-Edge Opposite-in-4-Cycle Operator `S_opp` (`D S_opp = (A+I)D`, `tr(S_opp³) = 6P`)** | **COMPLETELY UNTRIED (0 hits)** | Only `harrisonpedrero` Ch. 04 studied an *edge orientation* `A = P + Pᵀ` (proving non-orientability). Nobody has studied the `693 × 693` signed adjacency operator `S_opp`, its 4th moment `tr(S_opp⁴)`, or its `Q_T ⊕ Q_hom` block coupling at `P = 0` (`G_opp` triangle-free). | The entire `S_opp` operator / 4th-moment / homology-block-coupling lane. |
| **4. Eisenstein-Free Pure Cusp Forms (Rank 44 & Rank 32)** | **COMPLETELY UNTRIED (0 hits)** | Existing repos only tested *scalar* `Γ₀(7)` theta series (`1337isnot1337`, `harrisonpedrero`, `YesterdaysLemon`, `ibenarb`) and scalar Jacobi relaxations (`YesterdaysLemon`). `harrisonpedrero` Ch. 08 constructed the rank-32 unimodular gluing `Λ₃₂` and `det = 126` `H̃` and stopped there. | (a) **Degree-4 frame-potential harmonic** `Θ_{M, P₄} ∈ S₂₆(Γ₀(7))` (zero Eisenstein component); (b) **Venkov harmonic identities (`Δ E₆`, `5/44` threshold)** and **genus-2 Siegel forms (`dim M₁₆(Sp₄(ℤ)) = 4`)** on `Λ₃₂`; (c) **Weight-`29/2` Weil-rep vector-valued forms** directly on `det = 126` `H̃` (independent of `r ∈ {38,40,42}`). |
| **5. 5- and 6-Point Vertex SDP (`de Laat et al. 2021` / `Liao–Yu`) on 99 Equiangular Lines in `ℝ⁴⁵`** | **COMPLETELY UNTRIED (0 hits)** | `YesterdaysLemon` Wave 204 (`literature-audit.md`) explicitly cited `de Laat–Machado–de Oliveira Filho–Vallentin (2021)` and noted it was **never translated or run** on Conway 99. | Full 4-/5-/6-point packing-hierarchy SDP on the 99-line real equiangular code in `ℝ⁴⁵` (angle `1/7`). |
| **6. Audits & Palomar Formalization (`order2.tex` §§2–4 controls; Mathlib `IsSRGWith` `C₃` Lean proof)** | **UNTRIED PUBLICLY** | Djematene's `IsSRGWith` Lean repo is private; Machuca uses custom `ConwayAdj` and is not on Palomar; zero Conway 99 entries exist on Palomar. | Standalone Palomar-verified Lean 4 `C₃` proof on `SimpleGraph.IsSRGWith`; independent positive-control audit of `order2.tex` §§2–4 on `K₃ □ K₃` and `srg(243,22,1,2)`. |

---

#### Revised Priority Order After Overlap Filtering

1. **Truly untouched & highest mathematical novelty:**
   - **Eisenstein-free pure cusp forms** — specifically (i) **Weil-rep weight-`29/2` forms on `det = 126` `H̃`** (rank-independent!), (ii) **Venkov `Δ E₆` harmonic identities on `Λ₃₂`**, and (iii) **degree-4 harmonic `Θ_{M, P₄} ∈ S₂₆(Γ₀(7))`** for `r ∈ {38, 40, 42}`.
   - **693-edge signed opposite-in-4-cycle operator `S_opp`** (`D S_opp = (A+I)D`, `tr(S_opp³) = 6P`, 4th moment + `Q_T ⊕ Q_hom` coupling).
   - **5/6-point equiangular-line SDP** (`de Laat et al. 2021`) in `ℝ⁴⁵`.
2. **Fast 30-minute kill-test (sharper than the reviews realized):**
   - **Seidel switching-class RRR (`S ∈ {0,±1}`, `spec = (70¹, 7⁴⁴, (-7)⁵⁴)`)** — benchmark directly against **`srg(81, 20, 1, 6)`** (since Djematene already showed `{0,1}` RRR passes `v=50` in 2s and `v=56` in 82s, but fails `v=81`). If Seidel switching-class RRR cracks `srg(81, 20, 1, 6)`, it's genuinely stronger than Djematene's RRR; if not, kill it in 30 minutes.
3. **Downgraded (already heavily mined with negative/feasible results):**
   - **231-triangle `Z = A₂ - A_∅` triple-count relaxation** — `YesterdaysLemon` Waves 38 & 51 and Djematene `notes/99` already proved the linear/4-frame versions are feasible at `P = 0`. Only worth touching if specifically adding **full 3-triangle PSD Terwilliger blocks** (which Wave 51 omitted).

## N09. experiments_2026-12-22.md

Original file: `notes/survey_2026-12-20_22/experiments_2026-12-22.md`. Three quick experiments: Seidel RRR, the S_opp operator, a Venkov identity. Read together with the audit that follows; this note overclaims in places.

### Fast Falsification Experiments on Untouched Conway-99 Attack Angles

Date: 2026-12-22

Executed on Apple Silicon (16 GB), Clang 21 + Apple Accelerate (`dsyevd`), and pure Python 3.9 stdlib.

---

#### 1. Seidel Switching-Class RRR ([`rrr_seidel.cpp`](../experiments/rrr_seidel.cpp))

Exact formulation: `P_A` zeros diagonal and rounds off-diagonals to `±1`; `P_B` eigendecomposes and snaps sorted eigenvalues to the target Seidel spectrum `(s₂^g, s₁^f, s₀¹)` (`seidel`), or fixes `1` as the `s₀`-eigenvector (`seidel_reg`), compared against `{0,1}` adjacency RRR (`adj01`).

Runtime on `srg99`: **`0.46 ms / iter`** (`10,000` iters in `4.57s`).

| SRG | Mode | `beta` | Restarts × Iters | Solved | Best Gap `‖P_A - P_B‖_F` | Wall Time |
|---|---|---:|---|---:|---:|---:|
| `srg(27,10,1,5)` | `adj01` | 0.100 | 5 × 5,000 | 0/5 | 2.8247 | 0.92s |
| `srg(27,10,1,5)` | **`seidel`** | **0.100** | 5 × 5,000 | **5/5** | **0.1880** | **0.02s** |
| `srg(50,7,0,1)` (Hoffman–Singleton) | `adj01` | 0.100 | 5 × 10,000 | 0/5 | 8.2904 | 7.83s |
| `srg(50,7,0,1)` (Hoffman–Singleton) | **`seidel`** | **0.100** | 5 × 10,000 | **5/5** | **0.1769** | **0.21s** |
| `srg(50,7,0,1)` (Hoffman–Singleton) | **`seidel_reg`** | **0.100** | 5 × 10,000 | **5/5** | **0.1718** | **0.18s** |
| `srg(50,7,0,1)` (Hoffman–Singleton) | `seidel` | 0.500 | 5 × 10,000 | 0/5 | 17.8749 | 8.46s |
| `srg(35,16,6,8)` (asymmetric) | `seidel` | 0.050 | 5 × 30,000 | 0/5 | 7.4614 | 9.81s |
| `srg(35,16,6,8)` (asymmetric) | `seidel_reg` | 0.050 | 5 × 30,000 | 0/5 | 8.6035 | 9.91s |
| `srg(56,10,0,2)` (Gewirtz) | `seidel` | 0.100 | 5 × 20,000 | 0/5 | 14.6579 | 17.04s |
| `srg(56,10,0,2)` (Gewirtz) | `seidel` | 0.020 | 5 × 50,000 | 0/5 | 13.4548 | 40.68s |
| `srg(56,10,0,2)` (Gewirtz) | `seidel_reg` | 0.020 | 5 × 50,000 | 0/5 | 13.7231 | 40.68s |
| `srg(56,10,0,2)` (Gewirtz) | `seidel` | 0.010 | 3 × 50,000 | 0/3 | 13.5568 | 24.94s |
| `srg(81,20,1,6)` (Brouwer–Haemers) | `seidel` | 0.500 | 5 × 20,000 | 0/5 | 41.2164 | 30.65s |
| `srg(81,20,1,6)` (Brouwer–Haemers) | `seidel` | 0.100 | 5 × 20,000 | 0/5 | 27.9218 | 30.72s |
| `srg(81,20,1,6)` (Brouwer–Haemers) | `seidel` | 0.050 | 5 × 20,000 | 0/5 | 26.5984 | 30.84s |
| `srg(81,20,1,6)` (Brouwer–Haemers) | `seidel` | 0.020 | 5 × 50,000 | 0/5 | 25.4963 | 78.39s |
| `srg(81,20,1,6)` (Brouwer–Haemers) | `seidel_reg` | 0.020 | 5 × 50,000 | 0/5 | 26.3095 | 79.56s |
| **`srg(99,14,1,2)` (Conway 99)** | `seidel` | 0.100 | 5 × 10,000 | 0/5 | 26.1917 | 22.95s |
| **`srg(99,14,1,2)` (Conway 99)** | `seidel` | 0.050 | 5 × 10,000 | 0/5 | 24.9881 | 22.88s |
| **`srg(99,14,1,2)` (Conway 99)** | `seidel` | 0.020 | 3 × 15,000 | 0/3 | 23.4520 | 20.61s |
| **`srg(99,14,1,2)` (Conway 99)** | `seidel` | 0.010 | 2 × 40,000 | 0/2 | 23.3182 | 36.70s |
| **`srg(99,14,1,2)` (Conway 99)** | `seidel` | 0.005 | 2 × 40,000 | 0/2 | 22.9051 | 36.62s |

##### Takeaways
1. **Huge algorithmic upgrade on small/equiangular SRGs:** `seidel` beats `adj01` decisively — solving `srg27` in `4 ms` each (`5/5`) and **Hoffman–Singleton `srg50` in `40 ms` each (`5/5`)** (50× faster than Djematene's `{0,1}` RRR `< 2s`).
2. **Clean falsification of vanilla Seidel-RRR for `srg99`:** It stalls on known existing graphs (`srg35`, `srg56`, `srg81`) and plateaus at `gap ≈ 22.9` on `srg99` even down to `beta = 0.005`. Do not burn thousands of restarts on vanilla Seidel-RRR unless a modified projection/annealing/hybrid scheme first cracks `srg35`, `srg56`, and `srg81`.

---

#### 2. Signed 693-Edge Opposite-in-4-Cycle Operator `S_opp`

Verified exact on `srg(9,4,1,2)` and 4 of Djematene's `srg(243,22,1,2)` graphs:
- **`D * S_opp = (A + I) * D`** holds identically on all 5 graphs.
- **`tr(S_opp³) = 6P`** holds identically on all 5 (`P = 6, 8910, 5670, 2430, 3186`).
- **4th moment `tr(S_opp⁴)` & Hankel test:**
  - `bvls243`: `P = 8,910`, `tr(S_opp⁴) = 3,047,220` (`c₄⁺ - c₄⁻ = +120,285`, `hankel_min = 1,012,000.0`).
  - `gamma4_aut3888`: `P = 5,670`, `tr(S_opp⁴) = 2,541,780` (`+57,105`).
  - `twin243`: `P = 2,430`, `tr(S_opp⁴) = 2,425,140` (`+42,525`).
  - `new243_trade_aut162`: `P = 3,186`, `tr(S_opp⁴) = 2,139,372` (`+6,804`).
  - On `srg(99, 14, 1, 2)` at `P = 0` (`m₀ = 595, m₁ = -84, m₂ = 7,056, m₃ = -2,268`): `hankel_min = 83,905.5`, whereas backtracking walks alone give `191,268`. **So simple global `tr(S_opp⁴)` Hankel bounds cannot exclude `P = 0`.**
- **Compression `C_T = c_Tᵀ S_opp c_T` onto the 231-dim triangle-cycle space `Q_T`:**
  - Supported strictly on `e ∈ {2, 3}` with entries `±1` (`e = 2`) and `±3` (`e = 3`).
  - `bvls243`: `(3, +3): 8910` (all prisms consistent).
  - `twin243`: `(2, -1): 6480, (2, +1): 12960, (3, +3): 2430` (all prisms consistent).
  - `new243_trade_aut162`: `(2, -1): 7056, (2, +1): 10116, (3, -3): 558, (3, +3): 2628` (**558 twisted prisms**).

---

#### 3. Venkov `Δ E₆` Harmonic Identity on `Λ₃₂`

Verified in exact integer arithmetic:
- `N₄(Λ₃₂) = 146,880 + 216 N₂(Λ₃₂)`, `N₆(Λ₃₂) = 64,757,760 - 3,348 N₂(Λ₃₂)`.
- `Δ E₆ = q - 528 q² - 4,284 q³ + ...`.
- `∑_{x ∈ Λ₃₂(4)} ⟨x, y⟩² = ‖y‖²(18,360 + 60 N₂) - 528 ∑_{x ∈ Λ₃₂(2)} ⟨x, y⟩²`, ratio `60 / 528 = 5 / 44`.
- `K₃* = A₂(7)* ⊥ ⟨42⟩*` has `918` nonzero vectors with norm `≤ 2` (smallest norms `1/42, 4/42, 5/42, 8/42, 9/42, ...`). For `y = e₃`, a root burns net budget when `|c| ≥ 3` (`9/42 ≈ 0.214 > 5/44 ≈ 0.114`).
- **Key limitation:** For a rootless lattice (`N₂ = 0`), the RHS is `18,360 ‖y‖² ≥ 0` trivially — so `Δ E₆` cannot contradict unless you separately prove roots must occur with nonzero `K₃*`-projection.

## N10. experiments_audit_2026-12-22.md

Original file: `notes/survey_2026-12-20_22/experiments_audit_2026-12-22.md`. Audit of the previous note; corrects its overclaims and the gauge artifact.

### Audit of experiments_2026-12-22.md (22 Dec 2026)

#### 1. Seidel RRR (experiments/rrr_seidel.cpp)

- Code read in full for the parts that matter. The RRR update is the standard one, x += beta (P_B(2 P_A(x) - x) - P_A(x)). The spectral projection matches eigenvalues to targets in sorted order, which is the correct Frobenius projection. The seidel_reg projection onto matrices with 1 as an eigenvector is also correct.
- "Solved" is trustworthy: a run counts as solved only if the rounded matrix, directly or after switching by the signs of the top eigenvector, passes an exact integer check of degree, lambda and mu on every pair.
- Parameter table checked: all seven parameter sets and eigenvalue multiplicities are right.
- Overclaims:
  - "50x faster than Djematene's RRR" compares different code on different machines. Also, this note's own adj01 baseline fails Hoffman-Singleton, while Djematene's {0,1} RRR solved it in under 2 s, so the baseline is weaker than his, not the same method.
  - Seidel mode is not uniformly better: it fails Gewirtz srg(56,10,0,2), which Djematene's {0,1} RRR solved in 82 s.
  - "Clean falsification" is strong for about 6 minutes per graph (5 restarts, up to 50k iterations, a few betas). The planned gate was a few CPU-hours on srg(81,20,1,6).
- Verdict: the conclusion stands. Vanilla Seidel RRR solves the easy cases (srg27, srg50) and fails every hard existing graph tried (asymmetric srg35, Gewirtz, Brouwer-Haemers). Failing srg81 was the agreed kill test. Plain Seidel RRR is dead; only a changed method that first solves srg35, srg56 and srg81 would justify more compute.

#### 2. S_opp

- The identities and every number listed match our independent computation (review_identities_check_2026-12-22.md): D S_opp = (A+I) D, tr(S_opp^3) = 6P, tr(S_opp^4) values and signed 4-cycle differences (57,105, 42,525, 6,804), and the Hankel numbers 83,905.5 against 191,268.
- Error: the "558 twisted prisms" in new243_trade_aut162 is an artifact of vertex labels. The sign of a triangle cycle is fixed by sorting vertex labels, so relabelling the same graph changes the count: 558 with the file's labels, 1,566, 1,606 and 1,586 under three random relabellings (script: scratchpad twist.py). The prism sign in this compression is gauge dependent and carries no information by itself. Only products of signs around closed loops could be invariant.

#### 3. Venkov identity on the rank-32 lattice

- Checked by hand: N_4 = 146,880 + 216 N_2 and N_6 = 64,757,760 - 3,348 N_2 (from E_16 with -2k/B_k = 16,320/3,617 and 32,553 = 9 x 3,617), Delta E_6 = q - 528 q^2 + ..., and the harmonic identity with 18,360 + 60 N_2. The count of 918 nonzero vectors of norm at most 2 in K_3* checks out. The threshold 9/42 > 5/44 > 4/42 is right.
- The stated limitation is correct: with no roots the identity is trivially satisfied, so it gives nothing unless one first proves that roots with a large K_3* projection must occur. Dead as it stands.

## N11. record_search_2026-12-22.md

Original file: `notes/survey_2026-12-20_22/record_search_2026-12-22.md`. How the CAISc 4070 graph was found; what the near-misses look like.

### Record search, 22 Dec 2026

#### Result

A 14-regular graph on 99 vertices satisfying **4070 / 4950** constraints.
The best public record we had on file was 3811 (Doguqann, 27 Nov 2026), so +259.
No new web check was made for anything published since, so say "beats the 3811 record we know of".
This is not a Conway graph and says nothing about existence.

| | value |
|---|---|
| degree-14 vertices | 99 / 99 |
| adjacent pairs with 1 common neighbour | 495 / 693 |
| non-adjacent pairs with 2 common neighbours | 3476 / 4158 |
| total | 4070 |

Files (all in `experiments/record_search/`):
- `best/best_4070.txt`: edge list, "u v" per line, vertices 1..99. SHA-256 `5ff851dc25e26e6a86f5bd8473e9c6a9f3243519c3f192a2f2ba60d43a46cfcb`.
- `best/best_4070_b.txt`: a second 4070 graph with a different profile (lambda 539, mu 3432).
- `score.py`: independent scorer (numpy, A squared). `python -I score.py best/best_4070.txt`.
- `search.c`: the search. Reproduce in 60 s (checked):
  `clang -O3 -march=native -o search search.c -lm && ./search algo=orbit 'cyc=44*2,11' T0=400 T1=60 P=16 restart=0 cycle=6 secs=60 seed=11 out=x.txt`

#### Why it works: a group nobody seems to have tried

The graph is invariant under a cyclic group of order 44 with vertex orbits 44 + 44 + 11.
The element of order 4 fixes the 11 vertices of the small orbit; the part of order 11 is fixed-point-free.
There are only 115 edge-orbit variables, and annealing exhausts that space quickly.
The record pipeline went Z/33 (3 orbits of 33) then Z/11, then no symmetry.
4070 does not come from that line: it is a different family.

Orbit degrees (rows are a vertex in orbit A, B, C; columns are neighbours in A, B, C):

| graph | A | B | C |
|---|---|---|---|
| best_4070 | 4 8 2 | 8 6 0 | 8 0 6 |

Connection sets (A, B indexed mod 44, C mod 11): S0 = {8,18,26,36}, T01 = {6,8,9,21,28,30,31,43},
T02 = {1,7}, S1 = {10,16,20,24,28,34}, T12 = empty, S2 = {1,2,5,6,9,10}.
(`analyze.py` prints these; T02 lists the neighbours of vertex 0 in C.)

#### What the near-misses look like

| graph | score | triangles (true 231) | locally perfect N(v) = 7K2 | bad pairs per vertex (min/med/max) | eigenvalues above 3 (true 1) | in (2.5,3.5) (true 54) | in (-4.5,-3.5) (true 44) |
|---|---|---|---|---|---|---|---|
| Z/44, best_4070 | 4070 | 330 | 0 | 15/20/20 | 32 | 8 | 7 |
| Z/44, best_3839 | 3839 | 242 | 44 | 18/20/26 | 32 | 20 | 20 |
| record 3811 | 3811 | 385 | 0 | 19/23/31 | 34 | 11 | 11 |
| Z/11 3795 | 3795 | 385 | 0 | 21/23/27 | 34 | 10 | 14 |
| rooted, abs energy | 3217 | 269 | 15 | 0/36/49 | 28 | 18 | 14 |

- A higher score does not mean spectrally closer. All of these have about 30 eigenvalues above 3.
  best_3839 is structurally much nearer to a true graph (638/693 lambda pairs right, 242 triangles)
  while scoring lower than 4070.
- best_4070 gets its points from mu: 352 non-adjacent pairs have 0 common neighbours.
- Violations are spread evenly. No large region of the graph is right.

#### Everything else tried

| method | best |
|---|---|
| free 2-switch annealing from random (0/1, abs, square, mixed energies) | 3018 to 3134 (45 s each) |
| same with pair-weight breakout | 2561 |
| rooted seed (vertex v plus N(v) kept exact) | 3217 |
| free annealing or tabu from 3811 | 3811 |
| free annealing from either 4070 (with reheating), tabu from the first | 4070 |
| orbit annealing from 4070 under subgroups of order 22, 11, 4, 2 | 4070 |
| Z/33 orbit annealing from random (our optimiser) | 3465 (below the public 3762) |
| Z/11 orbit annealing from the 3762 or 3795 seeds | no gain |
| Z/44, 44+44+11 | 4070 (3 of 6 one-minute runs, 1 of 2 longer runs, and the reproduction run) |
| Z/11 with an extra generator permuting the 9 blocks: all 30 cycle types, multipliers 1, 10, and 3 where order allows (10 s each) | nothing above 3817 in this screen; 30 s runs gave 3938 for type 4,4,1 |
| same with two extra generators (Q8, D8, Z4xZ2, Klein, Z3xZ3, S3) | 4059 (Klein four) |
| other cyclic cycle types (42x2+14+1, 22x4+11, 36x2+9x3, 14x7+1, 3x33, 2x49+1, ...) | 3655 or less |

#### Limits and next steps

- Screens were short (10 to 30 s per group). Our annealer is weak once there are more than about
  300 orbit variables (it did not even reach 3795 in Z/11 from random), so "nothing higher" in those
  groups is weak evidence. The Z/33 optimiser also fell short of the public 3762.
- "No free-search gain" means local search found none, not that none exists. The exact
  large-neighbourhood (pysat) step in the plan was not done.
- Next: (1) exhaust the 115-variable Z/44 problem exactly (CP-SAT or branch and bound) to prove 4070
  is the Z/44 maximum or beat it; (2) a proper group sweep over all groups of order 8 to 110 acting
  on 99 points, with a full-neighbourhood tabu; (3) exact LNS from the 4070 graphs; (4) check for
  newer public records before posting anything.

Wall time about 55 minutes, at most 2 search processes at once, all finished.

## N12. attack_surface_merged_2026-12-22.md

Original file: `notes/survey_2026-12-20_22/attack_surface_merged_2026-12-22.md`. Merge of the three agent reports that follow.

### Conway 99: merged attack surface (22 Dec 2026)

Merges three Sonnet agent reports written the same day:
- attack_surface_algebraic_2026-12-22.md
- attack_surface_automorphisms_2026-12-22.md
- attack_surface_computational_2026-12-22.md

Everything here is agent output that I have not independently checked, except where marked. Treat numbers as leads, not facts. The agents ran no third-party code. No solver is installed on this machine.

#### Where the three reports agree

1. Parameter-level necessary conditions are exhausted. Krein is strict, the absolute bound is far from tight, Hoffman and Lovasz give alpha <= 22 and clique <= 3. Vanishing-Krein tools do not apply.
2. The open automorphism question is one case: an involution with exactly one fixed vertex that flips all 7 blades there. Order 3 is excluded by Djematene's proof, which one agent re-derived by hand, and by a Lean statement from Machuca that matches it. The Lean bridge from graph to matrices was not read.
3. Nobody has an end-to-end certificate for the involution case. Full certification is weeks on a laptop (10^2 to 10^3 core-hours, 10^10 to 10^12 bytes of proof, extrapolated from Machuca's numbers).
4. The general case is a cluster job. The Wu-Peng census has about 1.4e11 inner layers, each needing a completion check. A naive outer-layer search is about 1e18 nodes after symmetry.
5. No agent found a reason to think the graph exists. Credence that Aut is trivial: 85 to 90 percent (automorphisms agent).

#### Corrections to our own notes

- The involution headline "18 of 19 profiles" (mizopl) counts the easy profiles. The one missing profile is the whole difficulty.
- The internal notes saying "4 independent teams" for the involution case overstate it.
- Wu-Peng's "order 3 open" is stale.

#### Ranked list across all three reports

Ranked by chance of producing something real per unit of our effort. Odds are the agents' own guesses.

| # | Vector | Source | What a win is | Cost | Kill test |
|---|---|---|---|---|---|
| 1 | Positive-control audit of Djematene's unformalized involution reduction (sections 2 to 4 of order2.tex) on K3 box K3 and the 243-graph | automorphisms V2 | a gap or error in a published exclusion, or independent support for it | days, pencil and a small script | the audit reproduces both controls cleanly |
| 2 | 5- and 6-point counting SDP (Liao-Yu style) on 99 in the dimension-44 embedding | algebraic 2, computational 6 | infeasibility, which would be nonexistence | days to build, needs an SDP solver (not installed) | infeasible on srg(81,20,1,6) or srg(243,22,1,2), or the n3 interval [693, 4158] does not move at level 5 |
| 3 | Finish the F7-rank ladder, ranks 34, 36, 38, 40, 42 | algebraic 1 | nonexistence if all five fall | crowded race, at least three groups; 28, 30, 32 done by two groups | at r=34 the level-7 theta system still has a non-negative integer solution |
| 4 | 2-adic and 7-adic coupling of the two halves of the 3-eigenlattice | automorphisms V1 | an obstruction | about 5 percent odds | check Machuca's notes 81 to 84 first, then run the same bookkeeping on K3 box K3 and the 243-graph |
| 5 | Classify the tight 22-coclique (forces a 2-(22,4,2) design, 77 blocks, no two sharing 3 points) | algebraic 3 | alpha <= 21 or a finite SAT instance, not nonexistence | moderate | only Z11 case is excluded; naive sampler found 0 completions in 6,325 probes, inconclusive |
| 6 | Wu-Peng census: completion checks, then partitioned-interlacing screen | computational 1 | kills layers; needs cluster | 4e3 to 4e5 core-hours by guess | median check over 50 ms, or screen kills under 1 percent |
| 7 | Our own quotient encoding with DRAT/LRAT certificate for one slice (Machuca r00 or mizopl Class 6 tail) | automorphisms V3, V4 | first certified slice of the involution case | weeks | median leaf over 10 minutes |
| 8 | Truth-test of the pruning rules marked PENDING in both Machuca engines | automorphisms V6 | a false rule would void an exclusion | days | rules hold on small random instances |

Lower odds, not worth starting now: generalising the trace test (algebraic 4), rooted Lasserre above degree 2 (algebraic 5), Wilbrink-Brouwer argument for (57,14,1,4) transferring to mu=2 (algebraic 6, rests on memory), F11/F3 code audit (algebraic 7), genus mass of the rank-44 det-49 lattice and a subgraph-frequency LP (computational).

#### Overlaps and conflicts

- Both the algebraic and the computational agent point at a multipoint SDP. The algebraic agent says Liao-Yu covers smallest eigenvalue -3 with v > 276 and never mentions 99. Neither found a published negative result for 99.
- The algebraic agent says Wu-Peng claim 4-point feasibility; not re-opened.
- Machuca's two engines disagree on 542 of 2,386 blocks at depth 3 (automorphisms agent). That is the nearest thing to a concrete defect in the record.

#### Honest read

Nothing here closes on a laptop. The realistic ways to "find something" are:
- a defect in someone's involution exclusion (vector 1 or 8), which is a correction to the record and not a nonexistence proof;
- an SDP infeasibility (vector 2), long odds but the only one that would settle the whole problem and is untried on 99 as far as the agents found;
- a cluster run, which needs an outside compute grant.

Vector 3 is a race the field is already running.

#### Not checked

Guileen, Zhang, drkang7 proof files, ibenarb, tonykoval; Machuca's Lean bridge (only 3 of about 539 modules cloned); Reimbayev's srg(19,6,1,2) proof; arXiv 2608.19410; Wilbrink-Brouwer 1983; Azarija-Marc cost figure re-read in the paper; the pilot estimator at <scratchpad>/pilot/est.c was not audited by me.

## N13. attack_surface_algebraic_2026-12-22.md

Original file: `notes/survey_2026-12-20_22/attack_surface_algebraic_2026-12-22.md`. Agent report: algebraic, spectral and finite-geometry angle.

### Conway 99-graph: attack surface, algebraic / spectral / finite-geometry angle

Written 2026-12-22. Read-only research plus one scratch calculation. Tags: (read) I opened the source, (search) search snippet only, (derived) I worked it out, (note) taken from the three earlier notes in this folder.

#### 0. Setup (derived)

- srg(99,14,1,2): eigenvalues 14^1, 3^54, (-4)^44. Lines of size 3, 7 per point, 231 lines, so PQ(2,6,2) in Cameron's sense (1+s(t+1)(1+st/mu) = 99).
- Local structure: Gamma(x) = 7K2. Gamma_2(x) has 84 vertices, in bijection with the 84 nonadjacent pairs of neighbours of x (mu=2 gives exactly one second common neighbour). It is 12-regular, carries 140 lines of size 3 and 14 perfect matchings. Its spectrum is forced: 12^1, 3^40, (-4)^30, (-2)^6, 0^7 (note, arXiv 2610.16266v2; wave62 in the YesterdaysLemon repo recovers it independently, read).
- Seidel matrix S = 2A-J+I satisfies S^2 = 49(I+J), eigenvalues 70, 7^54, (-7)^44 up to sign (derived; wave51 in the YesterdaysLemon repo, read).
- Eigenspace embeddings: dimension 44 with inner products -2/7 (adjacent) and 1/28 (nonadjacent); dimension 54 with 3/14 and -1/21 (derived from the standard formulas).

#### 1. Status of each classical tool

| Tool | Result on (99,14,1,2) | Source |
|---|---|---|
| Integrality, feasibility | pass | (read) CAISc JSON, notes |
| Krein conditions | strict, not tight: (r+1)(k+r+2rs) = -28 <= 153 and (s+1)(k+s+2rs) = 42 <= 160, so no vanishing Krein parameter, no Coolsaet-Jurisic style argument | (derived) |
| Absolute bound | 1539 and 1034 against v=99, nowhere near tight | (derived) |
| Hoffman / Lovasz theta / Delsarte LP | alpha <= 22, clique <= 3 (tight bound for cliques is 4.5, not tight), chromatic >= 5, inertia bound 44 | (derived); Lou-Murin alpha <= 22 (search) |
| Bondarenko-Radchenko (JCTB 2013) | family is ((n^2+3n-1)^2, n^2(n+3), 1, n(n+1)); allows only n in {1,2,4}. 99 is not of this form because n^2+3n-1 = sqrt(99) has no integer root. Their tools (code from graph, Euclidean representation, vertex-transitivity) do not apply | (read abstract and intro, arXiv 1201.0383) |
| Brouwer-Neumaier girth-5 theorem | the reason Gamma(x) is 7 disjoint edges; nothing beyond that | (search) |
| Liao-Yu multipoint spherical SDP (arXiv 2609.37901 v2, 8 Dec 2026) and Liao-Wang-Yu-Cai Gegenbauer + SRG counting (arXiv 2610.20259, 14 Oct 2026) | work on smallest eigenvalue -3 with v > 276 only. 99 appears in neither paper (grep of the full text found no (99,14,1,2)). Exclusions come from 5- and 6-point rational dual certificates | (read, PDF text) |
| Terwilliger algebra SDP | rooted, one-root invariant version done, but conditional on the prism-free endpoint n3 = 4158 (wave62, "CONDITIONAL_ENDPOINT_ONE_ROOT_INVARIANT_SDP", 1,949 matrices, null result). Unconditional rooted moment SDP at degree 2 (275 classes, 3,486 binary variables): 120 cut rounds, no certificate (harrisonpedrero README, read). Wu-Peng claim 4-point feasible with rational witnesses (note) | read as marked |
| Gegenbauer inequalities in the 231-line embedding (dimension 44, inner products 1/4, 0, -1/4, -1/2) | through degree 60 only reproduce n3 >= 693 (wave20 failed-routes, read) | read |
| Triple intersection numbers | YesterdaysLemon wave149 (terwilliger-triple) and wave123 (three-point) exist; Buchanan's high-triangles supplement uses them. No contradiction | (search of repo files, headings only) |
| p-rank / Smith normal form | only p = 7 divides r-s. S has SNF diag(1^r, 7^(99-2r), 49^(r-1), 490), r in {28,...,42} even (wave51, read; Djematene genus bound 42, note). Ranks 28, 30, 32 excluded by ProofAtlas and by 1337isnot1337 (note). Other primes: derived below | read / note |
| Lattice | even integral, rank 44, det 49, dual min >= 2, root system A1^rho with rho <= 3 (Rannou, note) | note |
| Equitable partitions / interlacing | see section 3, mostly known | derived |
| Switching, two-graph | S is not a regular two-graph matrix (three eigenvalues 70, 7, -7; a regular two-graph needs two). Only use is the F7 / lattice route above | (derived) |

#### 2. Things I worked out that may or may not be in the literature

1. **Rook grids are tight sets (known).** Each outside vertex has exactly one neighbour in a 3x3 rook grid, so the grid partition is equitable with quotient eigenvalue 3, and chi_G - (1/11)1 lies in the 54-dimensional eigenspace. This is already stated in 1337isnot1337 `grid_intersections.md` line 7 (read), and the same repo uses the trace-integrality trick (7r - 176 = 44 impossible) to exclude 121 grids. In Cameron's language a grid is a subquadrangle GQ(2, mu-1) = GQ(2,1) of PQ(2,6,2). (derived + read)
2. **Equitable 2-cell partitions** (m vertices, d neighbours inside, second quotient eigenvalue theta): for theta = 3 one needs m = 9k, d = k+3 (grid is k=1). For theta = -4 one needs 11 | m, d = (2m-44)/11 (m = 22, d = 0 is the Hoffman coclique; m = 33, d = 2; m = 44, d = 4). (derived)
3. **Tight Hoffman coclique (m = 22).** Each outside vertex has exactly 4 neighbours in it. Then the 22x77 incidence matrix B has BB^T = 12I + 2J, so it is a 2-(22,4,2) design with 77 blocks and no two blocks sharing 3 points (two such outside vertices would be 3 common neighbours). The 77 outside vertices carry a 4-regular graph from lines through a coclique point plus 77 triples (3 per point). The outside graph D has spectrum 10^1, {3,-4} on 55 dimensions, {0,-1} on 21 dimensions, with the number a of eigenvalue 3 in 30..33 and the number d of eigenvalue -1 equal to 7a - 210 in {0,7,14,21}. (derived; 1337isnot1337 STATE.md line 59 already states the design and a completion method, read)
4. **Prime 11.** rank_11(A+4I) = 55 exactly and rank_11(A-3I) is 44 or 45, because (A-3I)(A+4I) = 2J and 14 = 3 mod 11. This gives a pair of nearly dual F_11 codes of length 99 with dimensions 55 and 44 or 45. Nothing contradictory found at the level of dimension counts. (derived; a different matrix over F_11 appears in STRUCTURE.md line 886, so this one may be new but is probably low value)

#### 3. Ranked attack vectors (risky first)

##### 1. Finish the F7-rank ladder: ranks 34, 36, 38, 40, 42 (finish line, crowded)
- **What it would prove:** nonexistence outright. r must lie in {28,...,42} and the remaining five values are the only gap (note, wave51 read).
- **Why 99:** S^2 = 49(I+J) forces the Smith form above, so r fixes a genus of rank-44 lattices of level 7. The theta series is a level-7 modular form of weight 22. Dimension of the space grows with nothing else, so extra inputs (99 minimal vectors, rho <= 3, dual min >= 2, integrality of the dual theta, glue to an even unimodular rank-48 lattice with the rank-4 det-49 quaternion order trace form, which has class number 1) are the levers. The glue condition makes theta_N a weight-24 level-1 form, which has dimension 3 and is fixed by the root count and one more coefficient.
- **Done:** 28, 30, 32 by ProofAtlas and 1337isnot1337 (Lean `Conway99LevelSeven.lean`). ibenarb claims rank 36 (Seidel rank-36 exclusion over F_7, no symmetry assumed) but the 1.0 ZIP was withdrawn after a Defender alert and the proof is "under joint review" (note). Djematene proves the upper bound 42 by genus (note).
- **First step (<1 day):** read `research/eigenlattices/level_seven.md` in 1337isnot1337, re-implement the rank-32 linear system in exact rational arithmetic, and run the identical system at r = 34 to see which coefficient inequality fails to be contradictory.
- **KILL TEST:** if at r = 34 the system has a rational solution with all theta coefficients non-negative integers and the first coefficients matching (1, at most 6, ...) then theta series alone cannot do it, and one needs a genuinely new constraint. If the failing inequality at r = 32 has slack that vanishes as r grows, expect the same.

##### 2. Five- and six-point counting SDP in dimension 44 (Liao-Yu method, never run on 99)
- **What it would prove:** nonexistence (if infeasible), or a tighter interval on n3 and on the number of rook grids (if feasible).
- **Why 99:** the method is fresh (Oct to Dec 2026), uses only the dimension and the two inner products plus induced-subgraph counts, and gives rational certificates. For lambda=1, mu=2 the induced subgraphs on at most 6 vertices are classified (Reimbayev, in `papers/`, note), so the count variables are few. Dimensions 44 and 54 are both within what they handle, and v=99 is far below their smallest case (351).
- **Done:** 3-point Gegenbauer level gives n3 >= 693 (wave20). Wu-Peng claim a 4-point rooted LP/SDP is feasible (note, not re-opened). Degree-2 rooted moment SDP: no certificate after 120 rounds. Nobody has run the Liao-Yu 5/6-point level on 99 (my search and grep found no mention).
- **First step:** use the local PDF text of arXiv 2609.37901 and 2610.20259 (scratchpad `pdfs/`, converted with pdftotext), write your own 3-point version, check it reproduces feasibility on srg(81,20,1,6), srg(243,22,1,2) and srg(9,4,1,2) (all exist, so it must be feasible), then run it for 99. Do not run their released code.
- **KILL TEST:** the existing graphs. If your SDP at level 5 is infeasible on any existing srg, the formulation is wrong. If on 99 the level-4 result leaves the n3 interval at [693, 4158] and the level-5 result does too, stop.

##### 3. Classify the tight Hoffman 22-coclique case
- **What it would prove:** either alpha <= 21 for every Conway graph (a clean structural theorem, and it removes the one equality case of Hoffman), or a rigid sub-structure (2-(22,4,2) design with triple packing plus 77 triples) that cuts the graph search to a finite SAT instance. Not a full existence result by itself.
- **Why 99:** the Hoffman bound is tight at exactly 22, the counting is consistent (462 = 462, derived above), and all the data collapses to a design.
- **Done:** only under a free Z_11 action (5,550 mixed and 42,372 pure labelled records, 1337isnot1337 STATE.md line 65, read); 22-cocliques are "not known to be forced". Harrison shows a lattice dual criterion that equality corresponds to a norm-16 dual vector (proof 08, read).
- **First step:** write an exact-cover enumerator for 2-(22,4,2) designs with pairwise block intersections at most 2 (labelled counts first, then orbit-reduce). I tried a naive random greedy sampler: 6,325 probes, 0 completions, max depth 65 of 77 blocks, so it is inconclusive and a real DLX with symmetry breaking is needed (scratch `knuth22.py`, derived).
- **KILL TEST:** a first block set of 7 or 8 blocks plus pair-coverage propagation in a SAT solver. If the number of inequivalent designs is above about 10^9 (estimated from partial enumeration) classify only with a graph-completion filter from the start; if completion propagation (the `coclique_finish.py` method) does not prune within seconds at 20 blocks, drop.

##### 4. Generalise the invariant-subspace trace trick
- **What it would prove:** forbids local patches, which sharpens counts such as grids, n3, and rooted fibers; with enough patches it can give a global contradiction.
- **Why 99:** if W is an A-invariant subspace of dimension w orthogonal to 1 with trace tau, then tau = 3a - 4(w-a) for integers 0 <= a <= 54, w-a <= 44, so tau + 4w must be a multiple of 7. 1337isnot1337 used it for 121 grids and for a rook grid minus an edge (STATE.md, read). The 84-vertex association scheme of wave62 (valencies 1,2,1,20,20,40, multiplicities 1,6,7,14,21,35, read) supplies many candidate invariant subspaces.
- **First step:** script the divisibility test (tau + 4w mod 7, plus range) and apply it to every invariant subspace you can build from the 84-label scheme and the Gamma_2 spectrum 12, 3^40, (-4)^30, (-2)^6, 0^7.
- **KILL TEST:** if every subspace from the scheme has tau + 4w divisible by 7 automatically (likely, since the scheme comes from a consistent spectrum), the trick gives nothing beyond what the spectrum already says; only patches that are not forced by the scheme can fail.

##### 5. Unconditional rooted Lasserre/Terwilliger SDP at the next level
- **What it would prove:** nonexistence, by pushing the harrisonpedrero rooted moment SDP (degree 2, 275 classes under signed permutations of the 14 neighbours, group order 645,120) one level higher, or by dropping the prism-free assumption from wave62.
- **Done:** see section 1. Harrison states averaged feasibility is not a graph certificate.
- **First step:** count orbit blocks at level 3 and the largest block size under the hyperoctahedral group (a small computation).
- **KILL TEST:** if the largest block exceeds about 3,000 the level is out of reach on a laptop; if the degree-2 solution is far from the boundary (min eigenvalue well above zero), the next level is very unlikely to cut it off.

##### 6. Re-derive the Wilbrink-Brouwer argument for PQ(2,6,4), i.e. (57,14,1,4), and test the analogue for mu = 2
- **What it would prove:** a nonexistence argument for a close neighbour (57,14,1,4) is established (Wilbrink and Brouwer 1983, search/memory, I did not open it). If its technique is triad or sub-GQ counting, the analogue for PQ(2,6,2) with sub-GQ(2,1) grids may be run.
- **Why 99:** same s = 2, t = 6, mu differs; (99,14,1,2) is the other PQ with these s, t.
- **First step:** obtain the 1983 paper and note exactly which count yields the contradiction.
- **KILL TEST:** if the contradiction depends on mu = 4 (for instance on divisibility by 4 or on triples of pairwise nonadjacent points having a forced 4-fold common structure), it does not transfer, and the 1988 Brouwer-Neumaier and 2005 Gavrilyuk-Makhnev follow-ups would have used it.

##### 7. F_11, F_3, F_2 code audit (low payoff, cheap)
- **What it would prove:** probably nothing; possibly a weight constraint on the 55-dimensional and 44/45-dimensional F_11 codes (rows of A+4I and A-3I have weight 15).
- **First step:** list the exact ranks mod 2, 3, 5, 11 of A, A+4I, A-3I and N (the 99x231 incidence) for any realised close relative (srg(243,22,1,2), srg(81,20,1,6)) and compare with the bounds (rank_11(A+4I) = 55 exactly, rank_11(A-3I) in {44,45}; for p = 3, rank_3(A) >= 45).
- **KILL TEST:** if the corresponding ranks on the related graphs sit at the bound with no slack, the 99 case also has no room.

#### 4. Dead or near-dead (state plainly)

- Krein, absolute bound, integrality, Hoffman, Lovasz theta: all pass with slack (derived).
- Bondarenko-Radchenko family: 99 is outside it (read).
- Terwilliger / 4-point SDP: feasible according to Wu-Peng; conditional version null in wave62 (read, note).
- Plain first and second moments, subgraph-count LPs, F_7-rank alone, Gegenbauer to degree 60: leave room (note, read).
- Vanishing Krein / equality-case tools (Coolsaet-Jurisic, Terwilliger polynomial, 1-homogeneous): not applicable since nothing is tight (derived).
- Ovoid in PQ(2,6,2): would need 33 points but alpha <= 22 (derived).

#### 5. Honest verdict

At the level of parameters, nothing is left. The field's structural results already contain the equitable-set facts I rediscovered (grids are tight sets). I think nothing promising is left in the purely spectral toolbox except two things: (a) the finite F_7-rank ladder (5 cases, Lean/theta route, already in the hands of at least three groups, so only speed or a new inequality matters) and (b) the 5/6-point counting SDP, which has not been applied to 99 and has a plausible, though not high, chance. The 22-coclique classification is a clean structural paper but not an existence result.

#### Sources

- Bondarenko and Radchenko, [arXiv 1201.0383](https://arxiv.org/abs/1201.0383)
- Liao and Yu, [arXiv 2609.37901](https://arxiv.org/pdf/2609.37901); Liao, Wang, Yu, Cai, [arXiv 2610.20259](https://arxiv.org/pdf/2610.20259)
- Brouwer and Neumaier 1988 (search): [researchr](https://researchr.org/publication/BrouwerN88)
- Local: `repos/1337isnot1337-conway-99/STATE.md`, `research/grids-and-triangles/grid_intersections.md`, `repos/harrisonpedrero-conway99/proofs/08_rooted_15_cocliques.md`, `repos/conway-99-research/agents/2026-07-27-wave51-seidel-smith.md`, `attempts/wave20-global-obstruction/failed-routes.md`, `verification/wave62-terwilliger-sdp/`
- Scratch: `<scratchpad>/knuth22.py`, `<scratchpad>/pdfs/`

## N14. attack_surface_automorphisms_2026-12-22.md

Original file: `notes/survey_2026-12-20_22/attack_surface_automorphisms_2026-12-22.md`. Agent report: automorphisms, with the detailed state of the involution case.

### Conway 99-graph: attack surface in the automorphism cases

Written 2026-12-22. Angle: which automorphism exclusions are real, where the gaps are, what to try.
Tags: (read) I opened the source myself. (derived) my own calculation or argument in this session. (search) taken from the earlier note, not re-checked. I ran no third-party code. One tiny scratch script (`scratchpad/prof.py`, profile table) was the only computation.
Sources opened: Djematene `preuve_c3.tex` (all of it), `order2.tex` (intro, section 2, verification section, lattice enumeration section), Machuca `Discriminant.lean` (structure), `Bridge.lean`, `InvolutionFixed.lean` (header), `GrandClassification.lean` (header), `hT6_discriminant_route.md`, `85_r00_computational_verification.md` (status, cost, PENDING lines), the Machuca, mizopl, drkang7 README snapshots, Wu-Peng abstract plus involution and scope sections, Cesarz-Woldar and Crnkovic-Maksimovic text. NOT opened: guileen, Zhang/mxym, drkang7's actual proof files, ibenarb, tonykoval (no clones; claims below about them are from the earlier note and are (search) level at best). The Machuca clone is partial: `Conway/` holds only 3 of the ~539 modules, so `ConwayAdj` and `IsZ3FpfAutomorphism` definitions could not be read here.

#### 0. Bottom line

1. Order 3 is dead, and I checked it. I verified every step of Djematene's discriminant proof by hand (free case, the three-fixed-points case, and the "at most 3 fixed points" lemma) and found no error (derived). Machuca's Lean `no_QMData` has the same hypotheses as the paper's Theorem 3 (read). So the only residual risk is statement fidelity of the Lean bridge (not readable in the partial clone) and the fact that nobody independent has read it. The earlier note's table row "Wu-Peng treat order 3 as open" is literature lag, not a mathematical disagreement: Wu-Peng cite neither Djematene nor Machuca (read).
2. Orders 5, 7, 11, 13: peer-reviewed computer search (Behbahani-Lam) plus several redundant unrefereed hand/LRAT/Lean exclusions. Not where the action is.
3. The entire open automorphism question is one case: an involution with exactly one fixed vertex that flips all seven blades there (profile (0,7,0)). Everything else about Z2 is settled by elementary counting that three groups did independently (Makhnev-Minakova Thm 1, Djematene section 2, Machuca `InvolutionFixed.lean`, Wu-Peng's involution theorem all agree) (read).
4. mizopl's "18 of 19 profiles" is therefore a misleading headline. The 18 are the trivial profiles (fixed count at least 3), already excluded by a two-page counting argument. The unproved 1 of 19 is 100 percent of the difficulty, and mizopl has certified 1,199 of 3,580 orbits of it (read).
5. For that one case there are five-ish computational exclusions that agree (Machuca, Djematene, guileen, Zhang, mizopl partial). None is certificate-checked end to end. The two most independent in method (Djematene lattice route, Machuca direct route) agree, which I rate as strong but not conclusive evidence that Aut is trivial (derived judgement, roughly 85 to 90 percent).
6. Asymmetry gives no usable constraint by itself (section 4).

#### 1. Claim-by-claim: what each exclusion rests on

##### The structural fact all involution work shares (derived and read)
Let t be an involution, p a fixed vertex, s blades fixed pointwise, b flipped, r pairs of blades exchanged, s+b+2r=7. Distance-2 vertices are indexed by pairs of endpoints in different blades (84 of them), so |Fix| = 1 + 2s^2 + 2r. I derived this independently and it matches Djematene's eq. (f) exactly (read). Checked on K3 box K3 with the transpose-type involution: formula gives 3 for r=1, s=0, which is right. Excluding |Fix| at least 3 is counting plus integrality of the character of t; leaves s=r=0, b=7. Then the multiplicities on the odd space are exactly half of 54 and 44, i.e. 27 and 22, the same signature as central inversion x to -x in a Cayley graph on an abelian group (derived). This is not exotic: the Berlekamp-van Lint-Seidel srg(243,22,1,2) is a Cayley graph on F_3^5 with connection set closed under negation, so x to -x is an automorphism fixing only 0 and flipping all 11 blades (derived; the 243 repo data in `results/srg243_family/` can test it). So the surviving Z2 case is the natural "half-Cayley" case, and the real obstruction must be arithmetic of 99, not structure.

##### Claim table

| Source | What it excludes | Proof steps | Machine-checked | Script's say-so only | Where an error could hide |
|---|---|---|---|---|---|
| Djematene order 3 (`preuve_c3.tex`, 23 Sep, plus Lean via Machuca) | all order 3 | Q, M matrices from the group ring; kernel lattices over Z and Z[w]; GK=77I, G'K'=7I; 33d=det(T)^2 det G_W gives v_11(d) odd so d is 2 mod 3; mod-3 reduction gives d = d' mod 3; d' power of 7 is 1 mod 3. Fixed-3 case: fixed coordinates divisible by 3, weighted Gram. Fix lemma by counting. | Lean `no_QMData : QMData -> False`, 0 sorry, classical axioms (read). Bridge from graph to QMData in `Bridge.lean`, not independently checked by me. | none | (a) Lean bridge fidelity (`fpfGroupRing`, `ConwayAdj`, not in my clone). (b) Nothing in the maths: I re-derived all identities (derived). |
| Machuca order 3 | same | Lean port of the same argument, plus fixed-3 port | yes | none | Not an independent mathematical derivation, a formalization of Djematene's. He says so. |
| Order 7, 11 | all | Djematene by hand and Lean (7), Machuca kernel (11), mizopl LRAT (7, 0.82 s), Behbahani-Lam computer search | partly | BL peer-reviewed | Redundant. Skip. |
| Involution |Fix|>=3 | 18 profiles | counting + character integrality | Lean `involution_fixed`, mizopl LRAT (54 proofs) | none | Redundant by three routes. mizopl's file names list fix 29 for profile (0,1,6); my formula gives 73 for s=6. Either their naming differs or their encoded fixed counts are off for large-s profiles. Unreconciled (derived). Their small-s values (5, 7, 9, 13) agree with my formula. |
| **Djematene order 2** (`order2.tex`) | the (0,7,0) case | 49x49 signed quotient S, S^2+S=12I; tight frame of 49 vectors, rank 22, lattice N of det power of 7, min N* at least 8/7; glue two norm-7 vectors to an odd unimodular rank-24 lattice with no norm-1 vector (Thm R, by hand with oddity formula); then for each of Borcherds' 156 lattices enumerate pairs (y1,y2) of normals up to Weyl group and diagram automorphisms and kill each pair by T16/T18/T20 eigenfunction lemmas, a witness, a search, or a "transfer" | nothing in Lean (the paper says formalization "planned"); witnesses have two exact checkers | the search for about 2.6e7 pairs is ONE program, no certificate, no second program (read, their own words). 4.16e6 pairs closed by a "transfer rule" depend on floating-point root-system recognition and on the order the lattices were processed. Pair enumeration compared with an independent enumerator on only 4 of 136 lattices; the diagram-automorphism reduction is not covered. Lattices 000, 004, 010 records not regenerated. Programs and Lean private. | Completeness of pair enumeration; the search program; transfer bookkeeping; the T20 lemma has one configuration where the second program shares the model with the first; whether Borcherds' count of 156 and the "no norm 1" reduction are right (an earlier Machuca audit caught a wrong count, 132 vs 156, in a different document, read). |
| **Machuca order 2** (note 85) | (0,7,0) | Lean reductions (twin edge, Theorem P, K-types, `noInvolution_iff_q0`, Z84 symmetry) then two clean-room C++ GMP engines over 259,111 blocks (K nonempty) and 2,848 blocks (r00) | the reductions: yes, `[propext, Quot.sound]`. K-types r06 to r28: DRAT at CNF scope. | NoKEdge (259,111 blocks) and r00 (2,848 blocks) are engine runs, not DRAT or Lean. The two engines do not match bit for bit: 542 of 2,386 blocks differ at depth 3, accepted by the project's own judgement (read). Some pruning rules have hand proofs with Lean "PENDING" (for example the corank-2 rank-13 cut) and are shared by both engines. | Shared rules between the engines; C++ to Lean bridge is "written proof and differential testing, not extraction" (read, criterion 3); the earlier retraction of a "zero survivor" claim for the 3K2 partner 3-cycle case (note 82) shows the branch has produced false exclusions before (read). |
| guileen | (0,7,0) | CUDA DFS, 77.2M canonical pairs, 10.37T nodes | 7 Lean reduction files (agent, not opened) | the DFS | unknown, not opened |
| Zhang (mxym) | (0,7,0) | not opened | ibenarb replayed part | most | unknown |
| mizopl | 18 trivial profiles; (0,7,0) partly | SAT/LRAT, B6 orbit decomposition (3,580 orbits), 913 of 913 decomposable orbits, 1,199 of 3,580 total | LRAT RUP checked by a small Python checker (read), 42 Lean theorems about the orthoplex reduction | the generator of the CNFs (`verify_lens*.py`), the orbit decomposition (ibenarb replayed it) | CNF encodes the right problem? Only controls: srg(9,4,1,2) SAT. The remaining 2,381 orbits ("Class 6" tail) are the hardest ones by construction. |
| Wu-Peng | none, reduces | involution: one fixed vertex; rank 26 over F_2 of the outer single-edge matrix; at most 6 same-support doubles, six forces the star G270; plus rational SDP witnesses | exact rational, regenerated from labels | propositional encodings for the support exclusions | They do not know the exclusions exist. Their reductions (G270 only) are a free structural handle on the same single case. |
| drkang7 | order 3 (orbit matrices, 146,872 incidence tables) | two row generators with partly shared pruning | no | yes | corroborates order 3 only. The earlier note's row assigns it to the involution branch; the master synthesis already corrected that (read). |

#### 2. Unclaimed or single-source cases; the order-3 requirements; the missing profile

- Order 3 needs: |Fix| in {0,3} (the count is a multiple of 3 and at most 3 by an 8-line counting lemma, which I re-checked), then the free case (6 triangle orbits, trace 2*6) and the triangle-fixing case. Both are done in one framework, there is no cycle-type bookkeeping needed. Wu-Peng's "92 of 103 cycle profiles remain" is simply moot.
- mizopl's missing profile (derived from their own file names and my table): it is (a,b,c)=(0,7,0), i.e. s=0, b=7, r=0, |Fix|=1. It is not "plausibly the hard one", it is the only non-vacuous one.
- Cases claimed by nobody: none among prime orders. Cases claimed by exactly one unchecked source: the involution exclusion has no end-to-end certificate from anyone. The strongest partial certificates are Machuca's DRAT for K-types r06, r07, r08 to r28 (18,404 + 151 + more cubes) and mizopl's 1,199 B6 orbits. Not covered by any certificate: Machuca's r01 to r05 and r00 (Lean-reduced, engine-run), mizopl's Class 6 tail, all of Djematene.
- The non-cyclic remainder: Aut of order 4 (Z4 or V4) is excluded by anyone who excludes an involution; by Cesarz-Woldar even order divides 6, so no 4 anyway. No gap.

#### 3. Cost of an independent certificate-checked exclusion of the (0,7,0) case

Facts (read): Machuca's r00 run, Engine 2: 490,861,203 nodes, 308 CPU-hours, 19.3 wall-hours over 2,848 blocks; Engine 1 Part B: 888 CPU-hours, Part A: 1,517 CPU-hours. NoKEdge: 259,111 blocks, 220,125 Farkas refutations, about 2.4e8 nodes. One DRAT leaf: 4 seconds, 444 core clauses. guileen: 10.37T DFS nodes on GPU. Djematene: about 6,700 elapsed hours, 1 to 2 cores each.

Estimate (derived, wide error bars): a DRAT/LRAT certificate of the whole case by cube-and-conquer is of order 10^2 to 10^3 core-hours of CDCL plus 2 to 3 times that to check, and proof data of order 10^10 to 10^12 bytes unless trimmed hard. That is a one to four week job on four laptop cores for the cheaper strata, and not a one-day job. The r00 stratum alone (2,848 blocks) has a precedent of about 300 CPU-hours in C++; as CDCL with LRAT I would guess 50 to 500 CPU-hours (I have no measurement). What fits in a day: build the encoding, validate it on controls, time 50 random cubes, extrapolate.

#### 4. If Z2 and Z3 are both excluded: what does an asymmetric srg(99,14,1,2) face?

- Nothing new (derived). Asymmetry is the generic case. All relaxations (4-point SDP with exact rational witnesses, F_7-rank frontier 38/40/42, subgraph LPs) are blind to symmetry, so they neither gain nor lose.
- Hidden symmetry is vacuous. The Seidel matrix S=J-I-2A has eigenvalues 70 (simple, eigenvector the all-ones vector), 7 and -7, so the 99 equiangular lines have a unique 70-eigenvector up to sign. A signed permutation that fixes S fixes that vector up to sign, so it is a plain permutation. Hence the symmetry group of the line system equals Aut(Gamma), and the srg inside the switching class is unique if it exists. There is no "two-graph automorphism" loophole (derived).
- One usable consequence: all 99 rooted residuals (84-vertex 12-regular graph with the blade matching) are pairwise non-isomorphic and each has trivial automorphism group. Any canonical-form search that divides by root symmetry C2 wr S7 (order 645,120) loses nothing and a found completion would come with exactly 645,120 labelled copies per root (derived).
- Combination with counting bounds: none visible. Rook grids at most 97, Buchanan's at least 1,602 disjoint-triangle pairs joined by two edges, Wu-Peng's at least 2,214 percolating pairs are all "floors" or "ceilings" in the rooted counting; none refers to orbits. Burnside-type divisibility constraints become trivial when the group is trivial. I found no way to combine them (derived; honest: I did not try hard, this was not the angle's strongest thread).

#### 5. Ranked attack vectors (at most 8)

Ordered by (payoff if it works) x (chance it is real), risky first. Probabilities are my guesses.

##### V1. A computer-free local-global obstruction for the involution, by transplanting the order-3 mechanism (long shot, about 5 percent)
- Establishes: Aut trivial as a short theorem (kills the whole involution case without Borcherds' 156 lattices).
- Done: Djematene's order 3 used exactly this with prime 3. For the involution, Djematene only uses the odd (sign) part and obtains a genuine odd unimodular rank-24 overlattice, so the odd part alone passes all local tests (read). Machuca notes 78 to 84 explored 7-adic oddity, Milgram, Hasse-Witt, Hilbert reciprocity on the quotient system and "none closes r00 or hZ2" (read). What I do not see anyone using is the coupling of the even and odd parts at 2. Derived: let T be the integer 3-eigenlattice of A (rank 54, det a product of 7 and 11), T+ and T- its even/odd parts. T- is the standard lattice L (det power of 7, rank 27) scaled by 2, so its 2-part discriminant group is (Z/2)^27. The fixed vertex row of the weighted matrix is 0 mod 2, so coordinates of T+ at the fixed vertex are even, T+ also equals M+ scaled by 2 with det M+ = 7^a 11^b. Comparing 2-adic valuations of det(T+)det(T-) = 4^k det T gives k = 27, the maximal glue. So the glue is a full anti-isometry of two (Z/2)^27 discriminant forms, which pins mod-4 invariants (oddity or Brown invariant) of M+ against L. Combine with Hilbert reciprocity for the positive definite rank-27 lattice M+ (infinite place known, 7 and 11 determined by T and L, so the 2-adic Hasse invariant is forced) and see whether the two 2-adic constraints agree.
- First step (under a day, pencil and a CAS): carry out that bookkeeping symbolically in the unknown exponents a, b, c; list which (a,b,c) survive.
- KILL TEST: run the identical bookkeeping for true members of the family that carry the same central involution: srg(9,4,1,2) (K3 box K3, 2 blades) and the BvLS srg(243,22,1,2) (inversion, 11 blades). The prime 2 glue structure is the same (odd and even halves of multiplicities), only the eigenvalue gap and the 7, 11 factors change. If the 99 bookkeeping has any consistent (a,b,c), V1 is dead. If it has none while 9 and 243 are consistent, that is a proof candidate. Also dead if Machuca's notes 81 to 84 (`Z2Quotient*`, W15 Hilbert reciprocity Lean files) already contain the 2-adic coupling; check those first.
- Honesty: Machuca spent months on adjacent lattice arguments with no kill. Low odds.

##### V2. Positive-control audit of the hand-proved reduction on a real graph (cheap, catches a shared systematic error; about 10 percent chance of finding a real slip)
- Establishes: whether Sections 2 to 4 of `order2.tex` (|Fix|=1, signed quotient, S^2+S=12I, rank 22, det power of 7, min N* at least 8/7, Theorem R) are right. These are the only parts that are hand-proved by AI, not formalized, and every lattice-route conclusion depends on them. Machuca's engines rest on a different reduction, so a slip here would break Djematene only, not the others. That matters for how many independent exclusions there really are.
- Done: nothing public. No test on any real graph.
- First step: take `repos/amazing-source-srg/results/srg243_family/bvls243.edges`, apply inversion x to -x (check it is an automorphism, fixes only the origin, flips 11 blades), build the odd-space signed quotient S (121x121), check the 243-analogue of each claim (S^2+S=20I, rank of frame = 55, determinant of frame lattice a power of 3, dual minimum bound). Repeat for K3 box K3 (9 vertices). One process, small matrices.
- KILL TEST: if every analogue holds exactly, the reduction machinery is validated on a true member of the (v,k,1,2) family and V2 is closed with no error found. If one fails and the failure is not explained by a 99-specific constant (7 vs 3, 8/7 vs analogue), a real error in the reduction exists.

##### V3. Solution hunt in the quotient space (existence side; about 1 percent but the payoff is the whole problem)
- Establishes: a graph with an involution (if any of the five exclusions is wrong).
- Done: all exclusions are exhaustive in principle; nobody has run a diversified satisfiable-mode hunt (random-restart CDCL or local search on the signed quotient) separate from the proof engines.
- First step: build the quotient model myself (fixed vertex, 7 flipped blades, 42 outer orbits, about 2,350 booleans e_ij, f_ij, m_i), validate by feeding it srg(9,4,1,2)'s involution (positive control) and by the planted K3 box K3 solution, then run kissat or cadical with symmetry breaking for a few hours on random cubes at depth about 8.
- KILL TEST: the encoding fails to accept the planted control, or after 8 hours of mixed cubes every cube returns UNSAT within minutes (the instance is too tight for hunting to differ from the proof, so it only becomes V4).

##### V4. Certificate-check one slice end to end (turns "computational" into "certified" for a slice; high probability to work, modest payoff)
- Establishes: DRAT or LRAT proof, checked by drat-trim or cake_lpr, that one stratum has no solution: choose Machuca's r00 stratum (2,848 blocks, 12 K=empty subcases), or mizopl's Class 6 tail.
- Done: Machuca has r06 to r28 K-types certified at CNF scope; r00 and NoKEdge by engine only. mizopl 1,199 of 3,580.
- First step: write my own CNF for the 12 K=empty subcases from the quotient definition (not copying Machuca's), cube to depth 2 or 3, time 50 random leaves.
- KILL TEST: median leaf over 10 minutes on one laptop core, or the 12 subcases need more than 500 CPU-hours extrapolated. Then the full certificate is cluster work and V4 stops at "feasibility measured".

##### V5. A second, independent search program for Djematene's pair exclusions on a small lattice class (finds the weakest link in the lattice route)
- Establishes: replaces the single un-certified search program (2.6e7 pairs) by an independent implementation on a slice. The paper admits "a second, independently written search program does not exist".
- Done: certificates only for T18/T20 witnesses (7,762 + 17,983 + 171,056 + 4,073), not for the search or the transfer rule.
- First step: ask for the private repo (the repo README says available on request); meanwhile pick the 13 lattices with smallest root systems (001 to 003, 005 to 009, 011 to 015) and the odd Leech lattice, regenerate the lattice from Borcherds' glue data with exact arithmetic, and independently write the frame search for one pair of normals class.
- KILL TEST: any pair that Djematene's table says is excluded by search for which my search returns a frame (that would also be a candidate Conway graph with involution; immediate cross-check by lifting to a graph).

##### V6. Test the shared-rule dependency inside Machuca's two engines
- Establishes: that the two C++ engines are independent in code but share rules with hand proofs and Lean "PENDING" (corank-2 rank-13 cut, `Corank0_Sq`, `MsSExactSquare`, `W15`). If one rule is false, both engines are vacuous.
- Done: 80 positive/negative controls at rule level (read, note 85 section 5). They test implementation, not truth of the rules.
- First step: for each rule marked PENDING, check it on an actual true object: the K3 box K3 and the BvLS inversion are not sufficient (99-specific constants), so instead construct small random signed systems satisfying the rule's hypotheses and brute force the conclusion. Cheap on laptop.
- KILL TEST: a rule whose conclusion fails on a small instance satisfying its stated hypotheses.

##### V7. Mine Wu-Peng's structural handle for a pencil-and-paper closure
- Establishes: possibly a clean contradiction in the single case. They prove: outer single-edge matrix has F_2-rank 26; the 21 matched double edges: at most 6 with identical blade support; six forces a star G270 and G256, G257 have no lift. Machuca proves no twin edge, no matching edge with three kind-2 pairs. Both are statements about the same 42-orbit structure and I have not seen anyone put them together.
- First step: write the two sets of constraints in one notation (Wu-Peng blades-and-supports versus Machuca kinds and K-vector) and check whether "at most 6 same-support doubles" combined with "kind-2 graph has maximum degree at most 2" and the 7 blade count forces a parity contradiction mod 2 or mod 7.
- KILL TEST: an explicit combinatorial configuration meeting all stated constraints (find by small SAT on the combined abstract constraints only, not on the graph).

##### V8. Asymmetric lower-level structure that uses "all 99 rooted residuals distinct"
- Establishes: little. Included because the question asked. A search for the graph can break root symmetry for free and run all 99 roots in parallel as independent canonical searches; if the graph exists every root yields a completion, a free redundancy check on any proposed search, and a probabilistic early-abort for heuristic searches (a heuristic that finds a nearly valid residual at one root should find structurally similar ones at other roots).
- First step: none worth a day. Listed so nobody spends time looking for more from asymmetry.
- KILL TEST: a heuristic search at two different roots finds the same rooted residual up to labelling (then the graph has a symmetry, contradiction), so this is a consistency check, not a lead.

#### 6. Places where a published claim looks wrong or unsupported by its own repo

1. **mizopl "18 of 19 involution profiles":** headline overstates progress. The 18 are not hard. Also the stated fixed-point counts for large-s profiles (fix 29 for (0,1,6)) disagree with the count derived from the structure (73), which Djematene's paper also states as f = 1 + 2s^2 + 2r (read, derived). The small-s counts agree. Needs a look at the CNF generator before trusting those proofs mean what the names say; but those profiles are excluded by counting anyway, so the damage is limited to credibility of the encoding.
2. **Djematene order 2, "Theorem excludes involution":** the paper itself says no human expert has read it, the search is one program without certificate, and the code and Lean are in private repos. The README summary row presents it with the same weight as the order-3 proof (which is checked). Treat as unverified.
3. **Machuca `Aut = 1`:** repo says "COMPUTATIONALLY VERIFIED, not PROVED" and keeps strict wording. Fine. But the engines disagree on 542 of 2,386 blocks at depth 3 (up to 9,571 extra leaves in one block) and the project accepted this by its own judgement. Not wrong, but not "two exact identical engines".
4. **The two internal notes in this folder** (`HANDOFF_...` and `MASTER_SYNTHESIS_...`) say "Order 2 computationally excluded by 4 independent teams". Independence is overstated: Djematene's lattice route and Machuca's direct route are independent in method; guileen and Zhang I could not open; mizopl is partial. And "order 3 SETTLED" is right (I re-checked), but "Aut effectively trivial" is conditional on the involution case, which no one has certified.
5. **Wu-Peng** treat orders 2 and 3 as open. For order 3 that is out of date. Their statement "exactly six of the 33 orbits are triangles" is reproduced in Djematene's remark on tau (tau = 6) (read), a nice cross-check between unrelated groups.
6. **Earlier note table:** drkang7 does order 3, not the involution (already corrected in the master synthesis).
7. **Machuca's clone is partial.** The README advertises 539 modules and an `Order3Fixed`, `NoOrder5`, `Z3FpfGroupRing` chain; only three of them are in the local clone, so the "audit of the Lean bridge" mentioned in the master synthesis cannot be re-done from these files.

#### 7. Not checked / uncertainty

- I did not read guileen, Zhang, drkang7 proof files, ibenarb, tonykoval.
- I did not run any Lean, SAT or verifier. All "checked" statements are my reading of text or hand derivation.
- My order-3 audit covers the text of `preuve_c3.tex`; the Lean bridge was not read. Ten minutes of pencil work would not catch an error that only a computation exposes; the numerical positive control for the generic congruence d = d' mod 3 (a free C3 action on a real srg whose eigenvalue differences satisfy the same coprimality) was not done and would be a worthwhile 2-hour check.
- The V1 derivation (k = 27, T+ = M+(2)) is my own and could contain an off-by-weight slip; I used the weight diag(1,2,...,2) for even functions and 2 times the standard form for odd ones.
- The cost estimates in section 3 are extrapolated from other people's numbers.

## N15. attack_surface_computational_2026-12-22.md

Original file: `notes/survey_2026-12-20_22/attack_surface_computational_2026-12-22.md`. Agent report: computational angle and cost estimates.

### Conway 99-graph: computational and constructive attack surface

Date 2026-12-22. Angle: exhaustive search design, classification precedents, SDP-type relaxations, constructive heuristics, cheap pilots. Time budget about 25 minutes, so this is a scoping note, not a survey.

Tags: (read) I opened the source or the notes in this folder. (search) from a search-result or fetch summary only. (derived) my own reasoning or my own pilot computation.

#### 0. Bottom line

- The laptop route to a full classification is out of reach. The best known partial-structure census (Wu and Peng, 8.55e11 named / 1.4e11 unnamed inner layers) is a real handle, but each layer still needs a completion check, and at 0.1 to 10 ms per check that is roughly 4e3 to 4e5 core-hours (derived). That is a modest-cluster job, not a laptop job.
- The closest precedent for the cost scale is srg(75,32,10,16): about 1.55e5 CPU-hours (240 + 5,000 + 150,000) on a grid of about 2,000 CPUs (search/read of the ar5iv text of arXiv:1509.05933). Our case has a far bigger star complement (45 or 55 vertices against 19), so that technique does not transfer as is (derived). It transfers only as a screen on a partial structure.
- My pilot (section 6) shows that the naive "decide the 84-vertex outer layer entry by entry" search has about 5e23 feasible nodes (high variance, plausible range 1e22 to 1e24). That decomposition is much worse than the Wu-Peng one and should not be used without much stronger propagation (derived).
- There is no published SDP or flag-algebra negative result for 99. Wu and Peng report the four-point SDP and LP extension feasible (read, ai_era note section 5). The multipoint Gegenbauer machinery of Liao-Yu is restricted to least eigenvalue -3; 99 has -4 (search).
- No argument that 99 exists. No feasible-region argument from the CAISc score either (section 4).

#### 1. Structure facts used below (derived, checked by my pilot code on small cases)

Fix a vertex v. N(v) is 7 disjoint edges ("blades", 14 labels). An outer vertex has exactly 2 neighbours in N(v), and they cannot be a blade pair (an edge a,a' already has its one triangle through v). Because mu=2, each non-adjacent pair of labels (a,b) from different blades has exactly one outer common neighbour. So the 84 outer vertices are in bijection with the 84 cross pairs of labels (C(14,2) - 7 = 84).

Consequences:
- For each label a, the 12 outer vertices carrying a are N(a) minus {v, a'}, and N(a) is 7 disjoint edges, so those 12 induce a perfect matching. That is 14 perfect matchings of K12 (10,395 choices each, about 10^56 raw, about 10^50 after dividing by the label symmetry group of order 2^7 * 7! = 645,120).
- For an outer vertex u and a label a not in u: the number of H-neighbours of u carrying a is 1 if a is a blade mate of a label of u, else 2.
- H is 12-regular on 84 vertices; each vertex has 2 "label edges" and 10 free edges. Two adjacent outer vertices with disjoint labels have exactly 1 common H-neighbour; non-adjacent with disjoint labels exactly 2; adjacent sharing a label 0; non-adjacent sharing a label 1.

Star complement sizes (derived from the spectrum): eigenvalue 3 with multiplicity 54 gives a 45-vertex star complement; eigenvalue -4 with multiplicity 44 gives 55 vertices.

#### 2. Classification precedents and what transfers

| Case | What settled it | Transfers to 99? |
|---|---|---|
| srg(81,20,1,6), unique (Brouwer and Haemers 1992) (search) | Positive semidefiniteness of B = 4J - (A+2I)^2 + 16I on the second subconstituent gives bounds on common neighbours, then root system identification (A5+A5) | Partly. The same PSD matrix trick has a 99 analogue that Wu-Peng and Thakkar-Severini (first and second moments) say leaves room. The root-lattice step is the Rannou rank-44 / det-49 lattice with root system A1^rho, rho at most 3 (read). Not closed. |
| srg(75,32,10,16), none (Azarija and Marc) (search) | Star complement (19 vertices), 4- and 5-clique case split, genbg bipartite extensions, partitioned interlacing, isomorph rejection by Bliss, clique search (mcqd) for a 56-clique. About 155,000 CPU-hours on about 2,000 CPUs | The interlacing screen and the clique-search step transfer. The star complement size does not (45 or 55). |
| srg(95,40,12,20), none (Azarija and Marc) (search) | Star complement plus "small amount of computation" | Same remark. |
| srg(76,30,8,14), none (Bondarenko, Prymak, Radchenko) (search) | Euclidean representation, lower bound on 4-cliques forces a larger nice induced subgraph, then exclusion | Needs a forced clique-like substructure. For lambda=1 the forced substructure is the rook grid / triangle pairs (Buchanan, Wu-Peng), still bounded only from one side. |
| srg(19,6,1,2), none (Reimbayev, arXiv 2511.06569, combinatorial proof) (search) | Local counting in the lambda=1, mu=2 family | Closest same-family precedent. I could not read the argument (PDF unreadable to my fetcher). My pilot code reproduces it: the outer-layer search for the 19-vertex case closes in 420 nodes. |
| srg(1911,270,105,27) (Koolen and Gebremichel) and four more with least eigenvalue -3 (Liao and Yu 2026, arXiv 2609.37901; follow-up 2610.20259 excludes six more) (search) | Multipoint spherical SDP at 5 and 6 points with rational dual certificates | The method is the best "relaxation" precedent but is stated for least eigenvalue -3. 99 is outside the stated scope. |
| srg(45,12,3,3), 78 graphs (Coolsaet, Degraer, Spence 2006) (search) | Two independent backtrack programs with SRG-derived pruning | Shows that small orders are tractable with orderly generation, and that asymmetric srg exist at small orders (automorphism group orders from 1 up). Order 99 with these parameters is about 10 orders of magnitude harder, by my pilot growth. |
| srg(266,45,0,9) (claim, Akiyama, arXiv 2609.08319) (agent, from the ai_era note) | Rank-12 lattice into rank-24 unimodular, Lean | Same flavour as Djematene's involution proof. For the asymmetric case the lattice has rank 44, see vector 5. |

I did not find sources for srg(65,..), srg(85,14,3,2) or srg(96,19,2,4) in the time available, so I make no claim about them.

#### 3. Ranked attack vectors

##### 1. Complete the Wu-Peng inner-layer census by cluster completion checks (risky, highest payoff)

- Shows: a computer-assisted decision of existence in the asymmetric case, given their exclusions are right. Every one of 1.42e11 unnamed inner layers (a triangle plus its 36 neighbours, 60 exterior vertices left) either has no completion or yields a graph (read, ai_era section 5).
- Feasibility (derived): per layer, a unit-propagation and CDCL completion with mu=2 forcing. At 0.1 ms: about 4e3 core-hours; at 1 ms: 4e4; at 10 ms: 4e5. Memory is small per worker (under 1 GB) if the census is streamed, but the census itself is on the order of 1e11 records, so storage would be several TB unless it is regenerated on the fly. Not a laptop job at 1 ms or worse; borderline at 0.1 ms with a 10-core machine for about 400 hours.
- Done: census and screening claimed by Wu and Peng (read, unrefereed). Nobody has run completions as far as I found. The earlier note says "each still needs a completion check".
- First step under a day: read their census description and replay driver (needs the user's go-ahead for running third-party code, in an isolated directory); then sample 1e5 layers at random and time a completion attempt with a SAT solver. We have no SAT solver installed locally (checked: no kissat, cadical, minisat, pysat), so installing one is part of the step.
- KILL TEST: if the median completion time is above 50 ms, or if more than 1 percent of sampled layers are not refuted by unit propagation plus one round of failed-literal probing, the cluster cost exceeds about 1e6 core-hours and the vector is dead on modest resources. A second kill: if an independent regeneration of the census count at a smaller layer (for example 24 of the 36 vertices) disagrees with the stated numbers, the screening is unsound.

##### 2. Partitioned-interlacing and clique screen on the same layers (technique transfer from 75 and 95)

- Shows: how much of the census a spectral screen removes before SAT. A kill rate of 99 percent would cut vector 1 by 100 times.
- Feasibility (derived): an induced subgraph on t vertices of an srg with eigenvalues 14, 3, -4 has lambda_2 at most 3 and lambda_min at least -4, and the quotient-matrix version with a partition (inner layer in singletons, exterior as one part, or a finer partition by number of neighbours in the layer, which is forced by mu=2) is sharper. Cost per layer: an eigenvalue problem of size 37 to 40, microseconds to a millisecond. Memory tiny. Needs numpy or LAPACK (not installed here).
- Done: Azarija and Marc did exactly this on star complements for 75 and 95 (search). For 99 I found no report of applying it to the Wu-Peng layers or to the 84-vertex reduction.
- First step: generate by hand the layer of a known srg with lambda=1, mu=2 where one exists (the srg(243,22,1,2) analogue, since Berlekamp-van Lint-Seidel exists), check the screen never kills it (soundness), then apply it to layers that fail simple counting tests.
- KILL TEST: if the screen kills under 1 percent of layers that already passed the Wu-Peng exclusions (sample 1e4), drop it.

##### 3. Cube-and-conquer on the 84-vertex outer layer with matchings as cubes

- Shows: a different, label-based route (the 14 perfect matchings pi_a of section 1) that is independent of the triangle layering, so it would cross-check vector 1 if it ever finished.
- Feasibility: my pilot gives about 5e23 feasible nodes for naive entry-by-entry search on 84 vertices (section 6), about 1e18 after dividing by the label symmetry 645,120. With CDCL learning the effective size is smaller by an unknown factor. Keramatipour reports plain SAT hopeless in reasonable time (search, abstract). Realistic cost is cluster scale or worse; I would not budget under 1e6 core-hours.
- Done: Thakkar and Severini encode the 84-vertex reduction in CP-SAT and validate it on srg(9,4,1,2) only (read, papers folder). Keramatipour SAT attempts (search).
- First step: write the exact encoding (the constraints listed in section 1), solve the m=3 and m=4 analogues (nonexistent) to confirm unsatisfiability, and measure conflicts versus number of fixed matchings pi_a (0 to 14) on random partial assignments. The curve gives the cube cutoff.
- KILL TEST: if after fixing 7 of 14 matchings the median conflicts to refutation exceed 1e6, or if the fraction of random 7-matching assignments surviving unit propagation is above 1e-3 (so cubes are too many), stop.

##### 4. Higher-point multipoint SDP for two-distance sets from the eigenspaces

- Shows: a possible nonexistence certificate with no search at all, if the 5- or 6-point multipoint bound (the Liao-Yu method) is infeasible for the 99 parameters. The 99 vertices project to a spherical two-distance set in dimension 44 (eigenvalue -4) or 54 (eigenvalue 3).
- Feasibility: small SDPs (sizes in the hundreds to low thousands), hours on a laptop with a standard solver, under 4 GB. A solver is not installed here.
- Done: Wu-Peng find the 4-point SDP and LP extension feasible (read, secondhand). Liao-Yu certified several srg with least eigenvalue -3 only (search). I found no report of the 5- or 6-point run for 99.
- First step: reproduce one Liao-Yu certificate for a least-eigenvalue -3 case (soundness of my implementation), then run the same code for (99,14,1,2) with the two eigenspace embeddings, adding the lambda=1 counting identities (each edge in exactly one triangle) as extra equalities, which the plain spherical bound does not use.
- KILL TEST: if the 5-point and 6-point programs are feasible with a margin (rational primal solution of rank above 1), the relaxation hierarchy at that level is dead and the level needed is beyond 6 points, which is out of reach.
- Honest probability: low, since four points is already feasible and 99 is a case people have surely tried. But the cost is tiny.

##### 5. Genus of the rank-44, det-49 even lattice (lattice classification, as in the srg(266,45,0,9) claim)

- Shows: whether the lattice route Rannou set up can ever close the asymmetric case. If the mass of the genus is astronomically large, classification is dead, and only the extra constraints (dual minimum at least 2, root system A1^rho, rho at most 3) can help.
- Feasibility (derived): the mass computation by the Conway-Sloane mass formula is a minutes-long calculation (needs only Python). Enumeration by Kneser neighbours is not feasible if the mass is above about 1e8.
- Done: Rannou states the lattice and root restrictions (read). Djematene uses the 156 Borcherds odd unimodular lattices of rank 24 for the involution case only (read).
- First step: compute the mass for the even genus of rank 44 and determinant 49 with the right 7-adic form.
- KILL TEST: mass above 1e12 means no classification is possible. Also add: if the lattice has no vectors of norm 2 beyond the claimed root system then the mass restricted to that subgenus must be computed, and if still above 1e9, stop.

##### 6. Exact subgraph-frequency LP at orders 7 and 8 (flag-algebra style, integrality included)

- Shows: a contradiction between the upper bound on rook grids (at most 97, Buchanan) and the lower bounds on triangle-pair and percolating-pair counts (at least 1,602 and 2,232), or a stronger consequence of the full order-7 frequency system.
- Feasibility: LP/ILP with a few thousand variables (induced-subgraph types on 7 vertices of the lambda=1, mu=2 family; a recent paper arXiv 2608.19410 gives order-7 frequencies in srg(n,k,1,2), per search listing, not opened). Minutes to hours, under 2 GB.
- Done: Reimbayev (order 6) and the order-7 paper; Rannou, harrisonpedrero and Wu-Peng LPs "leave room" (read, ai_era sections 3 and 5). I could not tell whether anyone solved the full order-7 system with integrality.
- First step: implement the order-6 system from Reimbayev for general n, k and verify it reproduces the srg(243,22,1,2) counts as a soundness check.
- KILL TEST: if the order-7 LP with integrality is feasible and has a vertex solution matching the known known bounds, stop.

##### 7. Near-miss structure transplant (constructive, high risk)

- Shows: where the best graphs (3,811 of 4,950) fail, and whether the failures are local (a few blades) or global. If the best graph's vertex layers are nearly the structure of section 1 at many vertices, a repair search that holds the 14 matchings fixed and optimises H could do better than switch moves.
- Feasibility: MaxSAT or local search on the 84-vertex layer, a few core-hours, under 2 GB.
- Done: score records only, via local search and Bouchet's orbit method (read). harrisonpedrero claims degree-preserving local moves cannot cross the 88-pair switch gap (read). No one reports a repair search anchored on a vertex layer.
- First step: take the public 3,811 graph (data only, not code), compute for each vertex the number of violated constraints in its local layer and in the global score, and plot the distribution.
- KILL TEST: if every vertex layer violates at least 100 pair constraints, there is no good vertex-centred structure to transplant. Also stop if repair never exceeds the stored score after 1e6 steps.
- Probability that this finds the graph is very low. Its value is diagnostic.

##### 8. Residual symmetric profiles as cheap anchors (not my main angle, listed for completeness)

- Shows: whether mizopl's last open involution profile (central involution (0,7,0), one fixed point), Machuca's `hZ2` residual and Wu-Peng's star G270 can be closed. If so, the asymmetric case becomes the only one left.
- Feasibility: mizopl's other 56 classes took about 1.7 CPU-hours (read, ai_era section 5), so one profile should be in the 1 to 100 CPU-hour range, under 4 GB.
- Done: 18 of 19 profiles by LRAT (read); the rest is open.
- First step: ask for or regenerate the profile instance and solve it with a SAT solver.
- KILL TEST: if no result after 200 CPU-hours on one profile, give up.
- This closes a symmetry subcase, not the asymmetric one, so it does not help the existence question directly.

#### 4. Why local search stalls at 77 to 79 percent, and is there a reason 99 exists

- Metric note (read, ai_era section 4): the degenerate baseline scores 3,888 of 4,950 (78.5 percent), above every real record (3,811 is 76.99 percent). So the 77 to 79 percent band is largely the baseline. It is not evidence of closeness.
- The stall (derived): lambda=1 and mu=2 are tight on every one of the 4,851 pairs, and the sum of common neighbours is fixed by regularity (9,009 for any 14-regular graph, equal to the target sum 693 * 1 + 4,158 * 2). So errors must cancel. A single edge switch changes the common-neighbour counts of about 28 vertices' worth of pairs, so a violation repaired in one place is created in another. This agrees with the 88-pair switch gap that harrisonpedrero describes (read).
- Symmetric constructions: with Aut in {1, 2, 3}, groups of order 11, 9, 7 and Cayley graphs on groups of order 99 are excluded by the peer-reviewed results or by (unrefereed) Lean/LRAT claims (read, ai_era section 2). So only an asymmetric graph, or one with a Z2 or Z3, can exist. The 3,795 record via Z/33 then Z/11 therefore cannot be a near-miss of a real symmetric graph.
- Feasible-region argument for the CAISc score: I see none. The score counts exact hits, so it has no continuity. A continuous surrogate, such as the Frobenius norm of A^2 + A - 2J + 2I - 12 I (adjusting constants), has spectral lower bounds but at a 14-regular graph I did not derive a gap that excludes zero.
- Reason to believe 99 exists: none beyond rarity heuristics. Reason to doubt: asymmetric srg do exist at small order (45,12,3,3), so asymmetry alone is not an argument. Every structural bound found so far, from 231 rook grids down to 97, makes the structure tighter without contradiction.

#### 5. What has failed (relaxation barriers, from the notes plus my search)

- Four-point SDP and LP extensions: feasible (Wu-Peng, read).
- First and second moments, Krein, absolute bound: pass (read).
- Plain SAT: Keramatipour's abstract states SAT solvers are incapable in reasonable time (search).
- Subgraph-count LPs, modular ranks, lattice arguments: leave room (read).
- Local search and circulants: capped at 3,366 (circulants proven) and 3,811 (best).

#### 6. Pilot computation (done, derived)

Code: `<scratchpad>/pilot/est.c` (one process, under nice, plain C, no dependencies; compile with cc -O2 est.c -lm).

Model: the 84-vertex outer layer for general k = 2m, with the constraints of section 1, decided one adjacency entry at a time in row-major order, with degree, per-label count and common-neighbour upper bounds, and exact checks when a row closes. No isomorph rejection. m=7 is the 99 case (n = 84 outer vertices); m=2 is srg(9,4,1,2); m=3 is srg(19,6,1,2).

Exhaustive results:
- m=2: exactly 1 labelled solution (Paley 9 outer layer), 12 nodes. Sanity check passes.
- m=3: 0 solutions, 420 nodes. Matches the known nonexistence of srg(19,6,1,2).
- m=4: 0 solutions, 3,301,534 nodes attempted.
- m=5: not finished in 100 s.

Knuth random-probing estimates of the number of feasible nodes (naive, no symmetry reduction):

| m | outer vertices | est. feasible nodes | relative std error |
|---|---|---|---|
| 4 | 24 | 1.0e6 (exact attempts 3.3e6, consistent) | 0.27 |
| 5 | 40 | 5.8e10 | 0.28 |
| 7 | 84 | 5e23 (peak level width about 5e22, at depth about 320 of 3,486 entries) | 0.94 |

Reading: growth is steep (roughly 1e6, 6e10, 5e23). Dividing by the 645,120 label symmetries gives about 1e18 for m=7 with the same propagation, still more than the Wu-Peng census (8.55e11 named). The m=7 estimate is noisy (standard error 94 percent from 1e5 probes); treat it as a range 1e22 to 1e24. The estimator had never been run on a case with a solution at large m, so tail-heavy behaviour is possible. The peak is early in the search, which says the first few vertices' rows are the bottleneck and that the matchings approach (vector 3) is where cubes would be cut.

#### 7. Cheap day-sized pilots, in order

1. Vector 5 mass computation (minutes, Python). Decides whether to talk about lattice classification at all.
2. Vector 6 order-6 LP soundness check on (243,22,1,2) counts (an hour or two).
3. Vector 3 conflicts-versus-fixed-matchings curve, once a SAT solver is installed (needs user go-ahead for installing a package or building a solver; I did not install anything).
4. Vector 1 timing sample, once the Wu-Peng census generator is replayed in an isolated directory (needs the user's go-ahead because it means running third-party code).
5. Vector 4 SDP run (needs an SDP solver).

#### 8. Not checked

- I did not open the Reimbayev srg(19,6,1,2) proof (PDF unreadable to my fetcher) or the order-7 frequency paper arXiv 2608.19410.
- I did not find sources for srg(65,..), srg(85,14,3,2) or srg(96,19,2,4), so those precedents are missing.
- The CPU-hour totals for 75 come from an ar5iv summary produced by a fetch tool and should be re-read in the paper before quoting.
- The completion-check times in vector 1 are guesses (0.1 to 10 ms), not measurements.

## N16. HANDOFF_CONWAY99_ATTACK_IDEAS.md

Original file: `notes/survey_2026-12-20_22/HANDOFF_CONWAY99_ATTACK_IDEAS.md`. The prompt given to two outside review models on 22 December. Useful as a compact statement of formulations and bounds.

### Research Handoff: Potential Attack Angles on Conway's 99-Graph (`srg(99, 14, 1, 2)`)

**Purpose of this handoff:** You are being asked to brainstorm **genuinely new mathematical, structural, or hybrid computational attack directions** for Conway's 99-graph problem — either toward **nonexistence**, **construction**, or a **major structural breakthrough** (e.g., killing the remaining `𝔽₇`-rank frontier `{36, 38, 40, 42}`, proving `P > 0`, or finding a viable asymmetric construction mechanism).

We have already completed a comprehensive audit of the 2025–2026 literature and ~20 AI-assisted/human research repositories (as of **December 22, 2026**). Everything below is verified against primary PDFs, Lean files, and our own independent checks so you do **not** waste time rediscovering already-closed lanes or known dead ends.

---

#### 1. Problem Statement & Equivalent Formulations

Determine whether there exists a finite simple undirected graph $\Gamma = \mathrm{srg}(99, 14, 1, 2)$:
- `99` vertices, `14`-regular (`693` edges),
- every adjacent pair shares `λ = 1` common neighbor (equivalently: `231` edge-disjoint triangles; locally linear),
- every non-adjacent pair shares `μ = 2` common neighbors (equivalently: `2,079` induced 4-cycles).

##### Equivalent Formulations (Pick Whichever Space Gives Best Leverage)
1. **Adjacency matrix:** Symmetric hollow `A ∈ {0,1}^{99×99}` satisfying
   $$A^2 + A = 12I + 2J, \qquad \mathrm{spec}(A) = (14^1,\ 3^{54},\ (-4)^{44}).$$
2. **Rooted 84-vertex reduction:** Fixing any root vertex `o`, `λ = 1` forces `N(o) ≅ 7 K₂` (`14` signed endpoints `i^±`, 7 "blades"), and `μ = 2` puts the `84` distance-2 vertices `H = Γ₂(o)` into canonical bijection with the `C(14,2) - 7 = 84` non-matching pairs `{i^±, j^±}` (`i ≠ j`). With `84 × 14` endpoint incidence `N` and blade-mate involution `P`:
   $$BN = 2J - N(I + P), \qquad B^2 + B - 12I = 2J - NN^\top, \qquad \mathrm{spec}(B) = (12^1,\ 3^{40},\ 0^7,\ (-2)^6,\ (-4)^{30}).$$
   - *Unlabeled spectral equivalence (`harrisonpedrero` Ch. 01):* $\mathrm{srg}(99,14,1,2)$ exists **iff** an unlabeled `12`-regular `84`-vertex graph `T` satisfies `λ₂(T) ≤ 3` and `λ_min(T) ≥ -4` — equivalently,
     $$\mathrm{rank}_{\mathbb{Q}}\bigl((T - 3I)(T + 4I)\bigr) \le 14$$
     (at least `70` eigenvalues in `{3, -4}`). Exact characteristic-polynomial equivalences also exist on `83` and `82` vertices.
3. **Partial quadrangle / 231-line incidence geometry `PQ(2, 6, 2)`:**
   - Let `N` be the `99 × 231` point–triangle incidence matrix (`N Nᵀ = 7I + A`, `SNF₃(N Nᵀ) = 1⁵⁵ ⊕ 3⁴³ ⊕ 9`).
   - The `231`-vertex triangle-intersection graph `K` is `18`-regular with spectrum `(18¹, 7⁵⁴, 0⁴⁴, (-3)¹³²)`.
   - *Equivalence (`harrisonpedrero` Ch. 02):* $\mathrm{srg}(99,14,1,2)$ exists **iff** a `231`-vertex graph with spectrum `(18¹, 7⁵⁴, 0⁴⁴, (-3)¹³²)` is `K_{1,4}`-free (or makes `L + 3I` completely positive), **iff** an integer matrix `W` with `231` columns has nonzero squared singular values `(21¹, 10⁵⁴, 3⁴⁴)` and `‖W 1‖² = 4,851`.
4. **Equiangular lines & rank-44 `(-4)`-eigenlattice:**
   - Equivalent to `99` equiangular lines of angle `1/7` in `ℝ⁴⁵`.
   - The integral `(-4)`-eigenlattice `M` has rank `44`, is even, satisfies `63 M* ⊂ M`, `M*/M ≅ ℤ/9 ⊕ (ℤ/7)^{44-r}`, `min(M*) ≥ 2`, where `r = rank_F7(I + 2A - J)` is even (`2 ≤ r ≤ 42`).
   - Equivalently (Rannou, Lean 4): an even positive-definite rank-44 lattice containing the triangle lattice with Gram determinant `49`, dual minimum `≥ 2`, and root system `A₁^ρ` (`ρ ≤ 3`).
5. **Compulsory 15-coclique → even unimodular rank-32 lattice (`harrisonpedrero` Ch. 08):**
   - Every $\mathrm{srg}(99,14,1,2)$ has a rooted 15-coclique `S` (`7` neighbors of a root + `8` distance-2 vertices, realized at `≥ 46` roots, in `97` unlabeled shapes).
   - Exterior adjacency `C` on the remaining `84` vertices has characteristic polynomial `(z-3)^{39}(z+4)^{29}(z+1)^{14}(z²-13z+16)`.
   - Its rank-29 `(-4)`-eigenlattice `L` has `det(L) = 2 · 3^{16+2d} · 7^{1+a}` (`a = 44 - r`, `d = dim ker_{F3} Bᵀ`).
   - Maximal isotropic extension leaves an even rank-29 lattice of `det = 126` gluing into an **even unimodular rank-32 lattice**; keeping all 84 projected points in the dual gives an even rank-29 extension `H` of `det = 6,174` gluing with `A₂(7) ⊥ ⟨42⟩` into an **even unimodular rank-32 lattice** (lifting all 84 exterior vertices to explicit short integral vectors of squared norms in `[6..22]`).

---

#### 2. State of the Field (Dec 22, 2026) — What Is Already Settled / Exhausted

##### A. Automorphism Group `G = Aut(Γ)` Is Effectively Trivial (`|G| = 1`)
- **Published peer-reviewed baseline:** Makhnev–Minakova (2004), Behbahani–Lam (2011), Crnković–Maksimović (2020), Cesarz–Woldar (ALCO 2025) leave `G ∈ {1, C₂, C₃}`.
- **Order 3 (`C₃`) — SETTLED (Nonexistent, no computer needed):**
  - Dilan Djematene (`preuve_c3.tex`, Sep/Oct 2026) gave a 2-page elementary discriminant proof over `ℤ` and `ℤ[ω]`: for `|Fix| = 0`, `L = ker_ℤ(Q - 3I)` has `det G = 7^a 11^b` with `b` odd (from `33 d = (det T)² det G_W` with `11 ∤ det G_W`), so `d ≡ 2 (mod 3)`, while `L' = ker_{ℤ[ω]}(M - 3I)` has `det G' = 7^c ≡ 1 (mod 3)`, contradicting `d ≡ d' (mod 3)` via `Q ≡ M (mod 1 - ω)`. The same argument kills `|Fix| = 3`, and elementary counting gives `|Fix| ≤ 3`.
  - We audited this proof line by line by hand AND audited Antonio Machuca's public Lean 4 formalization (`ConwayLattice/{Discriminant,Bridge,Fixed3Bridge}.lean`, `0 sorry`, standard axioms).
- **Order 2 (`C₂`, involution) — COMPUTATIONALLY EXCLUDED BY 4 INDEPENDENT TEAMS (not yet DRAT/Lean-certified):**
  - `|Fix| ≥ 3` is formally dead (Lean + LRAT). Only `|Fix| = 1` (unique fixed vertex flipping all 7 blades, 42 outer orbits) remained.
  - Four independent computational attacks all report `0` solutions:
    1. **Machuca** (10 Dec 2026): Lean reductions + **two clean-room C++20/GMP engines** over `259,111` `K≠∅` blocks + `2,848` `r00` blocks (`0` survivors, disassembly-audited FP-free exact path; strictly tagged `COMPUTATIONALLY VERIFIED`).
    2. **Djematene** (Oct/Dec 2026): hand reduction to a 51-vector frame in Borcherds' `156` odd unimodular rank-24 lattices + `>6,700` CPU-h Python/Numba/FLINT search (`0` solutions, single audited program, private code).
    3. **`guileen/formal-math`** (17 Dec 2026): 3-sector CUDA DFS over `77.2M` canonical pairs / `10.366T` nodes (`0` solutions) + 7 Bare Lean 4 reduction files.
    4. **Zhang (`mxym/math`)**: direct involution exclusion (partially replayed by `ibenarb`).
  - Meanwhile `mizopl` has Pure-RUP LRAT-certified `1,199 / 3,580` `B₆` orbits of `|Fix| = 1`.
- **Implication for new attacks:** Do **NOT** propose symmetry-based constructions or automorphism exclusions (except possibly formalizing `C₂` into DRAT/Lean). Any existence proof must build an **asymmetric** graph; any nonexistence proof must be **symmetry-free**.

##### B. Tightest Current Symmetry-Free Quantitative Bounds (Mostly Unrefereed 2026 Preprints/Repos)
Let `P` = induced triangular prisms `K₃ □ K₂`, `N₂` = unordered disjoint triangle pairs joined by `2` cross-edges, `G` = induced `3 × 3` rook grids `K₃ □ K₃`, `H₆` = induced 6-cycles, `S` = "naked" squares (0 prism bridges), `r = rank_F7(I + 2A - J)`, `a = 44 - r`.

Exact global identities:
$$N_2 + 3P = 4{,}158, \qquad H_6 = 213{,}444 - 3P = 209{,}286 + N_2, \qquad 3P = 2{,}079 - S + U + 9G.$$

| Invariant | Tightest Known Bound (Dec 2026) | Method / Source |
|---|---|---|
| **`r = rank_F7(I + 2A - J)`** | Even, `r ≤ 42` (`a ≥ 2`, Lean 4); **`r ≤ 32` dead** (ProofAtlas, `1337isnot1337` Lean arithmetic cert, `harrisonpedrero`); **`r = 34` dead** (`harrisonpedrero` Ch. 05, 8-vertex Farkas dual); **`r = 36` proposed dead** (`ibenarb` v1.0.1, 19 Dec) → **only `{38, 40, 42}` survive** (or `{34..42}` conservatively) | Weight-22 `Γ₀(7)` Ligozat theta identity (`dim = 15`) + Fricke involution + short dual floors (`K₂..K₅`) + norm-16/18 shell counting |
| **`rank_F3(N)`** | **`≥ 90`** (`dim ker_F3 Nᵀ ≤ 9`) | Bivariate MacWilliams on `99 × 231` point–triangle incidence (`harrisonpedrero` Ch. 05) |
| **Rook grids `G`** | **`G ≤ 97`** (down from `231 → 126 → 120 → 108 → 107 → 102 → 98 → 97`); `≤ 13`/vertex, `≤ 4`/triangle (`Wu & Peng`); `≥ 9` vertices in `< 9` grids (`Buchanan` Note 8); `≤ 4` mutually anti-isomorphic disjoint grids (`harrisonpedrero`) | Right-angle double counting + 3-rook triangle holonomy (`Buchanan` Note 8); flag weights (`Wu & Peng`) |
| **Prisms `P` & Crossings `N₂`** | Unconditionally **`P ≤ 852`, `N₂ ≥ 1,602`, `H₆ ≥ 210,888`** (independently by `Buchanan` Note 7 & `harrisonpedrero` Ch. 07 via `78P + 8S + 4U + 3(3D+R₀) = 66,528`); with `S ≥ 18` shell audit: **`P ≤ 850`, `N₂ ≥ 1,608`, `H₆ ≥ 210,894`** | Hub-triple 283-pattern certificate + mark-chart `18M ≤ 23S + U` |
| **Independent sets** | `α ≤ 22` (Hoffman); every root has a **14-coclique** (`1337isnot1337`); `≥ 46` roots have a **15-coclique** (`harrisonpedrero` Ch. 08) | 21-vertex distance-2 selector `Q(s) = e + 2t` + 4-round WL overlap |
| **Percolation** | `≥ 2,232` (`drkang7`) / `≥ 2,214` (`Wu & Peng`) non-adjacent pairs generate all 99 vertices under common-neighbor closure | Grid bounds |
| **Orientations / Partitions** | No 4-cycle-consistent edge orientation (reversing 4-cycle strip of length `≤ 46`); no equitable partition into 33 triples (`harrisonpedrero` Ch. 04) | Spectral trace `1188 ≤ Δ ≤ 1089`; ADE lattices + 75 OAs |
| **Forbidden embeddings** | No `H(3,3)` even minus 3 vertices (`drkang7`); no `srg(99,14,1,2)` via Seidel switching inside `srg(243,22,1,2)` (`Wu & Peng`); max common induced subgraph with `srg(243,22,1,2)` is `≤ 72` vertices (`harrisonpedrero`) | Spectral / switching / packing |

##### C. Known Dead Ends — What Already FAILED / Stalled (Do NOT Re-Propose!)
1. **Standard algebraic conditions:** Integrality, Krein, absolute bound all pass.
2. **Rooted 3-point and 4-point SDP:** Wu & Peng (Dec 10, 2026) constructed **exact rational feasible witnesses** filling the entire rooted 4-point count triangle and involution/order-3 4-cell simplices.
3. **Unlabeled induced-subgraph LPs / flag moments through orders 8–10:** `1337isnot1337`, `YesterdaysLemon`, `harrisonpedrero`, and Djematene (`conway99-c1`) all show exact rational/integer count witnesses survive (`54` integral count vectors even at `S = 0`; consistent mod 2, 3, 7, 8 through order 10).
4. **Ordinary scalar theta series at `r ≥ 34`:** `1337isnot1337` showed averaged maximal-extension scalar theta tests at `r ∈ {34, 36, 38, 40}` stay rationally feasible; `YesterdaysLemon` showed scalar `Γ₀(7)` theta series stay nonnegative/even through degree 1,000 and level-7 Jacobi relaxations remain feasible through cutoff 28.
5. **Local search / SAT / CP-SAT / evolutionary hill-climbing:**
   - Best 14-regular CAISc score (`4,950` total = `99` deg + `4,851` pair constraints) is **`3,811 / 4,950 = 76.99%`** (`Doguqann`, 27 Nov 2026: `99/99` deg, `330/693` λ, `3,382/4,158` μ), beating Thakkar & Severini v3's **`3,795 / 4,950 = 76.67%`** (`ℤ/33` → `ℤ/11` orbit tabu), AlphaEvolve's **`3,501 / 4,950 = 70.73%`**, and the proven circulant cap **`3,366 / 4,950 = 68.0%`** on `ℤ/99`.
   - **Why local search is a mirage:** Every score above `70%` comes from perturbing forbidden `ℤ/33` / `ℤ/11` graphs; Bouchet's `75.33%` graph has `29` eigenvalues `> 3` (vs. `1` in Conway 99); any 14-regular change inside `≤ 10` vertices breaks `≥ 88` pairs (`harrisonpedrero` Ch. 06); bottom-up diamond/`K_{2,3}`-free triangle packing traps at **`202 / 231`** triangles (`trade202`, locally optimal under all 5-for-6 trades).
   - **Brute-force shell branching:** Fixing a triangle `T` and its 36 neighbors leaves **`142.6 billion`** unnamed inner layers (`Wu & Peng`, after balanced-cut/deleted-grid pruning) and `~10¹²` partial configs (`harrisonpedrero`) before 60-vertex completion.
6. **The "Maximal Torsion / Floor-Only" Trap (Djematene's diagnosis):** Almost every known combinatorial/local lemma gives a **floor on torsion** (upper bound on `P`, upper bound on `G`, lower bound on `r`), which is satisfied by the prism-free, grid-free, maximal-rank profile `(P = 0, G = 0, r = 42)`! Even `YesterdaysLemon`'s massive 200-wave assault on the `P = 0` endpoint (`Q ≥ 7,059` short circuits in `Q(10,3)` at `r₃ = 11`) has not closed `P = 0`.

---

#### 3. Concrete Examples, Neighbors, and Best Partial Constructions

##### A. The `(λ = 1, μ = 2)` SRG Family (`k = u² + u + 2`, `u ∈ {1, 3, 4, 10, 31}`)
- `u = 1`: **`srg(9, 4, 1, 2)`** — Unique (`K₃ □ K₃ = Paley(9)`, `|Aut| = 72`, `6` triangles, `1` rook grid, `N₂ = 0, P = 6`).
- `u = 3`: **`srg(99, 14, 1, 2)`** — **Conway's 99-graph (OPEN).**
- `u = 4`: **`srg(243, 22, 1, 2)` — NOT UNIQUE! Now 8 verified pairwise non-isomorphic graphs!**
  - Contrary to older folklore, Djematene (Oct–Dec 2026) constructed **7 new `srg(243, 22, 1, 2)` graphs** alongside the Berlekamp–van Lint–Seidel (BvLS) graph. All 8 embed in `AG(5, 3)` with their triangles as affine lines; 4 are cyclic 3-fold covers of the Brouwer–Haemers graph `srg(81, 20, 1, 6)`.
  - **Independently verified by our own Python checker (`891` triangles each):**
    - `bvls243`: `|Aut| = 3,849,120`, `(N₀, N₁, N₂, N₃) = (133650, 240570, 0, 8910)` (1,485 grids; 55/vertex; `H₆ = 4,980,690`)
    - `gamma4_aut3888`: `|Aut| = 3,888`, `(136890, 230850, 9720, 5670)`
    - `new243_tricayley_Z3x4_grids25`: `(138024, 227448, 13122, 4536)`
    - `gamma3_aut864`: `|Aut| = 864`, `(138402, 226314, 14256, 4158)`
    - `new243_trade_aut108_b`: `(138726, 225342, 15228, 3834)`
    - `new243_trade_aut108`: `(139320, 223560, 17010, 3240)`
    - `new243_trade_aut162`: `(139374, 223398, 17172, 3186)`
    - `twin243`: `|Aut| = 4,320`, `(140130, 221130, 19440, 2430)` (405 grids; `H₆ = 5,000,130`)
  - *Takeaway:* Even at `v = 243`, moving away from `BvLS` via triangle-switching / trades dramatically drops `|Aut|` (from `3.8M` to `108`) and replaces prisms (`N₃`) with 2-crossings (`N₂`), while preserving the `srg(243,22,1,2)` parameters!
- `u = 10, 31`: `srg(6273, 112, 1, 2)` and `srg(494019, 994, 1, 2)` — both OPEN.
- **Neighboring recent success (`srg(266, 45, 0, 9)`):** Akiyama (`arXiv:2609.08319`, Sep 2026) reportedly proved nonexistence in Lean 4 via a **rank-12 lattice → rank-24 unimodular lattice** route.

##### B. Best Partial Constructions for `v = 99` / `v = 84`
- **Best 14-regular CAISc graph (`99` vertices):** `Doguqann` `conway99_3811`: `3,811 / 4,950 = 76.99%` (`99/99` deg, `330/693` λ, `3,382/4,158` μ, no symmetry; depth-2/3 2-switch local optimum).
- **Best exact triangle packing (`99` vertices, diamond- & `K_{2,3}`-free):** `harrisonpedrero` `trade202`: **`202 / 231` triangles (`606 / 693` edges)**, locally optimal under all 5-for-6 triangle trades.
- **Best 12-regular `84`-vertex graphs minimizing `rank_ℚ((T - 3I)(T + 4I))`** (target `≤ 14`):
  - Petrescu Hadamard lift: rank **`32`**
  - Coxeter 3-cover: rank **`35`**
  - 140-triangle 84-vertex graph: rank **`83`**

---

#### 4. Questions for the Master Review Model

Please think deeply and **avoid suggesting anything already listed in Section 2.C**. We want your best mathematical intuition and concrete technical proposals across the following four questions:

1. **Nonexistence via Unimodular Lattices & Modular Forms (Breaking `{38, 40, 42}` Uniformly):**
   - Look at `harrisonpedrero`'s **compulsory rooted 15-coclique → even rank-29 lattice (`det = 126` or `6,174`) glued into an even unimodular rank-32 lattice** (Section 1.5). Unlike `M₂₂(Γ₀(7))` (dimension 15), the space of weight-16 modular forms for `SL₂(ℤ)` has **dimension only 2** (`E₁₆` and `E₄ Δ` — every even unimodular rank-32 lattice has `Θ_Λ = E₁₆ + c · E₄ Δ`, completely determined by a single scalar `N₂` = number of roots!!).
   - Can that **even unimodular rank-32 embedding** (or **genus-2 Siegel modular forms** / **Borcherds products** / **weighted theta series with spherical harmonics** / **Akiyama's rank-12→24 trick**) produce a **rank-independent** obstruction (covering `r ∈ {38, 40, 42}` simultaneously), OR does `det = 6,174` / the glue vector `η` leave too many degrees of freedom? Analyze the exact math!
   - Also: in the rank-44 `(-4)`-eigenlattice (or the rank-54 `3`-eigenlattice!), why did `r = 28, 30, 32, 34, 36` fall and what fundamentally changes at `r = 38, 40, 42`? Is there a **spherical 2-design / harmonic theta series** (using the 99 vectors of the tight frame, not just the scalar theta series!) or **Jacobi form / shadow lattice** obstruction at `r = 38, 40, 42`?

2. **Breaking the "Floor-Only / Maximal Torsion" Barrier (Can We Force `P > 0` or Kill `P = 0`?):**
   - Why have ALL local/counting/SDP arguments failed to force a single triangular prism (`P > 0`) or bound `r < 42`?
   - Is there an **algebraic / topological / cohomological / spectral / coding-theoretic** invariant (e.g., on the 231-vertex triangle-intersection graph `K`, the `1,386`-state connected orientation double cover, the `ℤ/4ℤ` or `𝔽₃` incidence code, or the `99`-line equiangular tight frame in `ℝ⁴⁵`) that provides a **ceiling on torsion** (forces `P > 0` or contradicts `P = 0`)?

3. **If Conway 99 DOES Exist — Non-Local Asymmetric Construction Ideas:**
   - Given that local search / 2-switches are provably dead (88-pair gap), `|Aut| = 1`, and the 7 new `srg(243,22,1,2)` graphs were found via **algebraic/trade deformations** inside `AG(5,3)`:
   - Are there any **genuinely new asymmetric construction mechanisms** not yet tried? Specifically evaluate:
     - **Spectral / low-rank optimization** directly on the 84-vertex equivalence (`min rank((T-3I)(T+4I))` or `min ∑_{i=15}^{84} σ_i((T-3I)(T+4I))`, or alternating projections between `{0,1}`-symmetric `12`-regular matrices and matrices with spectrum `(12¹, 3⁴⁰, 0⁷, (-2)⁶, (-4)³⁰)` — e.g., Douglas–Rachford / ADMM / nuclear-norm / Sinkhorn-like Riemannian optimization on the `84 × 84` or `231 × 231` CP-factorization formulation `L + 3I = Wᵀ W`)!
     - **Quasi-symmetric / nearly-symmetric seeds** (e.g., starting from a valid structure with a *partial* or *broken* symmetry, or a `202`-triangle packing with global SAT/LNS repair on the remaining 29 triangles, or gluing two complementary `48`-vertex / `51`-vertex pieces via exact incidence)?
     - **Finite-geometry / switching constructions** (e.g., twisted `PQ(2, 6, 2)`, switching in a larger or related partial linear space, or `99`-line equiangular tight frame construction in `ℝ⁴⁵` via rational/integer Gram matrix completion `G = 7I + S` with `S ∈ {±1}^{99×99}`, `rank(G) = 45` — wait: what about constructing a Seidel matrix `S` of `99` equiangular lines at angle `1/7` in `ℝ⁴⁵` directly?!).

4. **Honest Strategic Ranking (Expected Value & Feasibility):**
   - Rank your top 3–5 concrete proposals by:
     1. Mathematical novelty relative to the 2026 repos summarized above,
     2. Realistic probability of yielding either a full resolution OR a publishable/Palomar-worthy theorem,
     3. Concrete first 48-hour falsification test we can run on a 16 GB Apple Silicon laptop (Python/C++/Lean 4) before committing to heavy compute.
   - Be brutally honest if you think Conway 99 is currently out of reach without a fundamentally new theory of asymmetric SRGs, and tell us which **specific intermediate theorem** (if any) is actually worth attempting!

## N17. review_01_attack_ideas_2026-12-22.md

Original file: `notes/survey_2026-12-20_22/review_01_attack_ideas_2026-12-22.md`. Answer of the first outside review model. Ideas only; several were already tried or are wrong (Part I, section 9.3).

### Master Review Model — Review 1: Technical Assessment & Attack Angles on Conway's 99-Graph

Date: 2026-12-22  
Response to: [HANDOFF_CONWAY99_ATTACK_IDEAS.md](HANDOFF_CONWAY99_ATTACK_IDEAS.md)

---

Here is a technical assessment of all four directions in your handoff, with exact calculations where they sharpen the picture and a brutal prioritization at the end.

---

#### 1. Unimodular Lattices & Modular Forms: Can We Break $r \in \{38, 40, 42\}$ Uniformly?

##### Why $r \le 36$ fell and why scalar theta series hit a brick wall at $r \in \{38, 40, 42\}$

In the rank-44 $(-4)$-eigenlattice $M$, $\det(M) = 9 \cdot 7^a$ with $a = 44 - r$. Under the Fricke involution $W_7$, $\Theta_M$ couples to $\Theta_{M^*}$ with a scaling factor of $7^{a/2}$.

* For $r \le 36$ ($a \ge 8$), $7^{a/2} \ge 2{,}401$ is large enough that the forced lower bounds on short dual vectors ($K_2, \dots, K_5$ in $M^*$) amplify into negative coefficients in the norm-16/18 shells of $M$.
* For $r \in \{38, 40, 42\}$ ($a \in \{6, 4, 2\}$), $7^{a/2}$ collapses to $\{343, 49, 7\}$. At $r = 42$, $\det(M) = 441 = 21^2$ is tiny for rank 44. By Minkowski–Siegel mass estimates, astronomical numbers of generic even rank-44 lattices with $\det = 441$ and $\min(M^*) \ge 2$ exist.

**Conclusion:** Any *scalar* theta-series test on $M$ alone is mathematically doomed at $r = 42$ (and likely $r = 40$). Scalar theta series treat $M$ as an anonymous lattice and forget the rigid 99-vector frame inside it.

##### Exact analysis of `harrisonpedrero`'s rank-32 even unimodular embedding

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

##### Graph-directed harmonic theta series in rank 44 and the neglected rank-54 lattice $M_3$

1. **Harmonic theta series along graph-structured directions in $M$:** The scaled projector onto the $(-4)$-eigenspace is $63 P_{-4} = 27I - 9A + J$ (diagonal $28$, edge $-8$, non-edge $+1$). Its 99 vectors form an exact **spherical 2-design** in $\mathbb{R}^{44}$ ($\sum_j \langle x_i, x_j \rangle = 0$, $\sum_j \langle x_i, x_j \rangle^2 = 1{,}764 = \frac{99}{44} \cdot 28^2$), though not a 3-design ($\sum_j \langle x_i, x_j \rangle^3 = 14{,}868$). Taking a degree-2 or degree-4 zonal harmonic $P_k(v)$ along a vertex $x_i$, a triangle sum $t_T = x_a + x_b + x_c$, or a 15-coclique sum $s_C$ produces a cusp form $\Theta_{M, P_k} \in S_{22+k}(\Gamma_0(7))$. This directly couples the combinatorial graph to the theta series — breaking the "anonymous lattice" blindness that killed scalar tests at $r \ge 38$.
2. **Coupling $M_{-4}$ with the rank-54 $3$-eigenlattice $M_3$:** The $3$-eigenspace projector is $77 P_3 = 44I + 11A - 2J$ (diagonal $42$, edge $+9$, non-edge $-2$). Notice the primes:
* Mod $11$: $77 P_3 \equiv 9J \pmod{11}$ (rank 1).
* Mod $7$: $77 P_3 \equiv 2(I + 2A - J) = -2S \pmod 7$ — the **exact same $\mathbb{F}_7$-rank $r$** as $M_{-4}$!
Because $M_{-4} \perp M_3 \subset \mathbb{Z}^{99} \cap \mathbf{1}^\perp$ are glued across $7$, a coupled (shadow/genus-2) constraint on the pair $(M_{-4}, M_3)$ accesses arithmetic at both $p = 7$ and $p = 11$ that single-lattice scalar tests miss.

---

#### 2. Breaking the "Floor-Only / Maximal Torsion" Barrier (Killing $P = 0$ or Forcing $P > 0$)

##### Why local/SDP/flag methods are structurally blind to $P = 0$

The profile $(P = 0, G = 0, r = 42)$ is the **pseudorandom ideal** for a locally linear 14-regular graph with $\mu = 2$:

* Avoiding prisms ($K_3 \square K_2$) and rook grids ($K_3 \square K_3$) makes local neighborhoods *more* tree-like, so local subgraph LPs and 3/4-point SDPs effortlessly admit fractional count witnesses at $P = 0$.
* Over $\mathbb{F}_7$, the Seidel matrix $S = J - I - 2A$ satisfies $S^2 = 49(I + J) \equiv 0 \pmod 7$, so $\mathrm{im}_{\mathbb{F}_7}(S)$ is a self-orthogonal code. A generic self-orthogonal matrix has *maximal* rank ($r = 42$); lower rank is a degeneracy.

To kill $P = 0$, you need a **global integrality or rigidity obstruction** that tightens *specifically* when $P = 0$.

##### Three genuinely new mechanisms that tighten at $P = 0$

###### A. The exact two-eigenvalue signed graph $Z = A_2 - A_\emptyset$ on 231 triangles (Sharpest New Angle)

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

###### B. Self-orthogonal $[99, r]_7$ code weight enumerators

Because $S = J - I - 2A$ satisfies $S^2 = 49(I + J) \equiv 0 \pmod 7$ and $S\mathbf{1} \equiv 0 \pmod 7$, the column space $C = \mathrm{im}_{\mathbb{F}_7}(S)$ is a **self-orthogonal $[99, r]_7$ code** inside $\mathbf{1}^\perp$ generated by 99 weight-98 vectors with entries in $\{\pm 1\}$ whose pairwise inner products are fixed by $S^2 \equiv 0$. At $r = 42$, $C^\perp / C$ has dimension only $15$ ($14$ inside $\mathbf{1}^\perp$). Applying MacWilliams / shadow weight-enumerator LPs to $C$ (coupled with the 231 weight-3 triangle relations in $\mathbb{F}_7^{99}$) tests $r = 42$ directly from the coding side rather than the lattice side.

###### C. $\mathbb{F}_2$-cohomology / frustration of the 4-cycle complex

`harrisonpedrero` Ch. 04 proved no 4-cycle-consistent edge orientation exists — i.e., a specific $\mathbb{F}_2$-cocycle on the 2-complex (99 vertices, 693 edges, 231 triangles + 2,079 4-cycles) is non-trivial. Because a triangular prism is a 3-cycle of 4-cycles (a $C_4$-holonomy loop of length 3), bounding the minimum cocycle weight (frustration index) under the constraint that no 3-cycle of 4-cycles exists ($P = 0$) is a genuinely topological test distinct from local counting.

---

#### 3. If Conway 99 Exists: Non-Local Asymmetric Construction Mechanisms

First, two sharp mathematical corrections/clarifications to avoid wasted effort:

1. **Equiangular lines in $\mathbb{R}^{45}$ are NOT a tight frame:** For $S = J - I - 2A$, $G = 7I + S$ has eigenvalues $(77^1, 14^{44}, 0^{54})$ — rank 45, angle $1/7$, two nonzero eigenvalues (an ETF of 99 lines in $\mathbb{R}^{45}$ would have angle $\sqrt{3/245} \ne 1/7$). However, this is **still a goldmine**: any symmetric hollow $\{\pm 1\}$ matrix $S$ with $\mathrm{spec}(S) = (70^1, 7^{44}, (-7)^{54})$ whose $70$-eigenvector is in $\{\pm 1\}^{99}$ switches directly into a `srg(99, 14, 1, 2)`.
2. **No non-regular cospectral mates exist:** Since $\sum \lambda_i^2 = 14^2 + 54(9) + 44(16) = 1{,}386 = 99 \cdot 14$, Hoffman's bound forces *every* graph with spectrum $(14^1, 3^{54}, (-4)^{44})$ to be 14-regular and hence already a `srg(99, 14, 1, 2)`. So Godsil–McKay switching cannot bridge from a non-regular cospectral mate to a solution; it only moves *between* solutions.

##### Evaluating the candidate construction approaches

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

#### 4. Honest Strategic Ranking & 48-Hour Laptop Falsification Tests

**Brutal honesty check:** A complete resolution of Conway 99 is likely out of reach of incremental tightenings of 2026 methods. Both the nonexistence side ($r = 42$, $P = 0$) and the construction side ($\vert{}\mathrm{Aut}\vert{} = 1$, 88-pair rigidity) are sitting in the "genuinely hard" regime where standard relaxations are satisfied by pseudorandom ghosts. The smartest play is to run **fast, cheap falsification tests** on the few *qualitatively new* invariants above before investing heavy compute, while targeting **publishable intermediate theorems** (especially $P \ge 1$ or killing $r = 38$).

| Rank | Concrete Proposal | Novelty vs. 2026 Repos | Realistic Payoff | 48-Hour Falsification Test (16 GB Apple Silicon) |
| --- | --- | --- | --- | --- |
| **1** | **Kill $P = 0$ via the 231-vector signed graph $Z = A_2 - A_\emptyset$ & 3-distance spherical code** (`spec = (4^187, -17^44)`, angles strictly $\{0, \pm 1/4\}$) | **High** — shifts from 99-vertex local counts to the rigid 231-vector triangle code where $P=0$ forbids $-1/2$ inner products | **Medium-High** for a breakthrough intermediate theorem (**$P \ge 1$**, breaking the floor-only barrier) | Build a 3-point harmonic/Terwilliger SDP in Python (`cvxpy` + `CLARABEL` / `SCS` / `SDPA`) for a 231-point spherical 2-design in $\mathbb{R}^{44}$ with inner products $\{0, \pm 1/4\}$, valencies $(36, 32, 162)$, and $\mathrm{tr}(Z^3) = -204{,}204$. Check if the SDP is infeasible or forces a contradiction with $B^2 = B \pmod 2$. |
| **2** | **Graph-directed harmonic theta series in rank 44 ($S_{24}(\Gamma_0(7))$) + Venkov 7-design moments in rank 32 ($S_{18}, S_{20}, S_{22}$)** | **High** — breaks the anonymous-lattice barrier of scalar theta series | **Medium** for killing $r = 38$ (and possibly $40$); **Low-Medium** for $r = 42$ | In `SageMath`/Python, compute the cusp-form basis of $S_{24}(\Gamma_0(7))$ and evaluate zonal harmonics along $x_i$ and $t_T$ to see if they cut the feasible polytope at $r = 38, 40, 42$. In parallel, test the Venkov degree-2/4/6 equations on $\Lambda_4$ projected onto $K_3 = A_2(7) \perp \langle 42 \rangle$ for small $N_2(\Lambda)$. |
| **3** | **Elser's RRR on `99 × 99` Seidel matrix $S$ & `84 × 84` rooted $B$** | **Medium-High** — non-local spectral-combinatorial feasibility, avoids 2-switch traps | **Low** (lottery ticket for existence), **High** upside if Conway 99 exists | Write a ~150-line C++/Accelerate RRR solver. **Hard Gate (Hours 1–6):** Calibrate on Hoffman–Singleton (`srg(50,7,0,1)`) and asymmetric `srg(35,16,6,8)`. **Only if** it reliably solves both from random starts, run 10,000+ restarts on `99 × 99` Seidel and `84 × 84` rooted $B$ (Hours 6–48). |
| **4** | **Self-orthogonal $[99, r]_7$ code $C = \mathrm{im}_{\mathbb{F}_7}(S)$ MacWilliams/shadow LP + $(M_{-4}, M_3)$ coupling** | **Medium** — coding-theoretic dual of the lattice attack, brings in $p = 11$ | **Low-Medium** for eliminating $r = 42$ or $40$ | Set up the exact MacWilliams weight-enumerator LP for a self-orthogonal $[99, 42]_7$ code inside $\mathbf{1}^\perp$ with weight-98 $\{\pm 1\}$ generators and the 231 triangle weight-3 constraints; test feasibility in Python (`scipy.optimize.linprog` / `HiGHS`). |
| **5** | **Formal DRAT/LRAT + Lean 4 certification of $C_2$ nonexistence** (finishing `mizopl`'s remaining `2,381 / 3,580` `B_6` orbits) | **Low** (already computationally excluded by 4 teams) | **Guaranteed** publishable theorem (`|Aut(Γ)| = 1`) | — *(row truncated in pasted review)* |

##### Recommended Immediate Move

Run **Rank 1 (the $P = 0$ two-eigenvalue 231-vector SDP)** and **Rank 3 Gate 1 (the 6-hour RRR calibration on Hoffman–Singleton and asymmetric `srg(35, 16, 6, 8)`)** in parallel over the next 48 hours. Both have crisp pass/fail signals: if Rank 1 returns infeasible, you have a genuine breakthrough theorem ($P \ge 1$); if Rank 3 Gate 1 fails to find asymmetric `srg(35, 16, 6, 8)`, you cleanly kill the spectral-projection construction lane without burning compute.

## N18. review_02_attack_ideas_2026-12-22.md

Original file: `notes/survey_2026-12-20_22/review_02_attack_ideas_2026-12-22.md`. Answer of the second outside review model. Same caution.

### Master Review Model — Review 2: Technical Assessment & Attack Angles on Conway's 99-Graph

Date: 2026-12-22  
Response to: [HANDOFF_CONWAY99_ATTACK_IDEAS.md](HANDOFF_CONWAY99_ATTACK_IDEAS.md)

---

The core obstacle across both handoff documents is structural rather than merely computational: every known relaxation—4-point vertex SDP, subgraph LPs through order 10, scalar modular forms, and local shell counting—is satisfied by the **pseudorandom regime** `(r = 42, P = 0, G = 0, |Aut| = 1)`. That mirrors what Djematene's 8 `srg(243, 22, 1, 2)` graphs already demonstrate empirically: breaking symmetry via triangle trades monotonically destroys prisms (`8,910 → 2,430`) while pushing the modular rank toward its ceiling.

Advancing from here requires dropping every tool that only sees 1st/2nd moments or scalar volume terms, and attacking along lanes that either **cancel the Eisenstein volume term**, **operate on the 231-triangle / 693-edge higher-order operators**, or **search globally in continuous spectral space** where the 88-pair discrete barrier disappears.

---

#### 1. Unimodular Rank-32 Gluing & Breaking `{38, 40, 42}`

##### Why Scalar Theta Series Hit an Exponential Wall at `r ≥ 38`

In the rank-44 $(-4)$-eigenlattice $M$, increasing $r = \mathrm{rank}_{\mathbb{F}_7}(I + 2A - J)$ by $2$ reduces $a = 44 - r$ by $2$, dividing $\det(M_7) = 7^a$ by $49$ and shifting the Fricke primal/dual density ratio by a factor of **$7$ per step**.

* At $r \le 32$ ($a \ge 12$), $M_7$ is sparse enough that basic dual shell floors ($K_2 \dots K_5$) immediately force negative cusp remainders in $M_{22}(\Gamma_0(7))$.
* By $r = 34$ (`harrisonpedrero` Ch. 05) and $r = 36$ (`ibenarb` v1.0.1), the contradiction margins shrink to $\sim 1.5\%$ and already require 8-vertex Farkas duals and $10^6$-case norm-16 splitting.
* At $r = 38, 40, 42$ ($a = 6, 4, 2$), $M_7$ approaches unimodularity—at $r = 42$, $\det(M_7) = 49$ with an **anisotropic** discriminant form on $(\mathbb{Z}/7)^2$ forced by Milgram's formula ($\mathrm{sig} = 44 \equiv 4 \pmod 8$), making $M_7$ maximal at $p = 7$. Its Eisenstein volume term dwarfs the combinatorially forced graph vectors by factors of $7\times$ to $343\times$. Pushing the same scalar-theta pipeline to $r = 38$ will hit combinatorial explosion before closing the gap.

##### Exact Audit of the Rank-32 Unimodular Gluing (`harrisonpedrero` Ch. 08)

Passing to the orthogonal complement of a compulsory 15-coclique drops the rank to $29$ and glues into an even unimodular rank-32 lattice $\Lambda_{32}$ where $\Theta_{\Lambda_{32}} = E_{16} + c\, E_4 \Delta$. **Its scalar theta series alone will NOT produce a contradiction:**

* Using $B_{16} = -\frac{3617}{510}$ and $\frac{32553}{3617} = 9$, every even unimodular rank-32 lattice satisfies

$$N_4(\Lambda_{32}) = 146{,}880 + 216\, N_2(\Lambda_{32}) \ge 146{,}880,$$

with $> 10^7$ extremal ($N_2 = 0$) lattices existing. Lifting 84 exterior vertices to vectors of squared norms `[6..22]` is completely absorbed by $N_4 \ge 146{,}880$ and $N_6 \sim 6.4 \times 10^7$.
* Akiyama's rank-12 $\to$ rank-24 trick does not transfer because rank 24 has only the 24 Niemeier lattices (with rigid Coxeter-number root classification), whereas rank 32 has no finite classification.
* In the gluing $H \perp K_3 \subset \Lambda_{32}$ with $K_3 = A_2(7) \perp \langle 42 \rangle$, the dual $K_3^*$ has tiny norms ($\frac{1}{42}, \frac{2}{21}$), so norm-2 and norm-4 vectors of $\Lambda_{32}$ live overwhelmingly in glued cosets $(h, k) \in H^* \times K_3^*$, not inside $H$.

##### Where Modular Forms Still Have Unexplored Teeth (Cancelling the Eisenstein Term)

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

#### 2. Breaking the "Floor-Only / Maximal Torsion" Barrier (`P = 0` vs. `P > 0`)

Local counting and 4-point vertex SDPs cannot force $P > 0$ because the cross-edge count $e(T_1, T_2) \in \{0,1,2,3\}$ over the $24{,}486$ disjoint triangle pairs has a **fixed mean** $\frac{54}{53}$ and **fixed variance** $\left(\frac{30}{53}\right)^2$, both easily realized on $\{0, 1, 2\}$ alone. To actually touch $P = 0$, you must move up to the **231-triangle** and **693-edge** operators—where two exact algebraic structures have not yet been exploited.

##### Structure A: The 231-Triangle Cross-Edge Algebra (`M_T`) and 3-Triangle SDP (= 9-Vertex Subgraphs)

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

##### Structure B: The Signed 693-Edge Opposite-in-4-Cycle Operator (`S_opp`)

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

#### 3. Non-Local Asymmetric Construction Mechanisms

Discrete local search is provably blind because of the 88-pair local rigidity barrier, and trading *from* a symmetric graph (as Djematene did from `BvLS` at $v = 243$) is unavailable at $v = 99$ because $\vert{}Aut\vert{} = 1$. Three non-local mechanisms deserve honest evaluation:

##### 1. Continuous Spectral Splitting (Douglas–Rachford / Elser's RRR) on the Seidel Switching Class

This is the **strongest untested construction engine** for an asymmetric Conway 99-graph, and there is a sharp algebraic simplification that makes it dramatically cleaner than searching over $14$-regular $\{0,1\}$ graphs:

> **Exact Seidel Switching Equivalence:** Let $S \in \{0, \pm 1\}^{99 \times 99}$ be **any** symmetric hollow matrix (off-diagonal in $\{\pm 1\}$) with spectrum $(70^1,\ 7^{44},\ (-7)^{54})$. Then $(S - 7I)(S + 7I) = 4{,}851\, v v^\top$ where $v$ is the unit $70$-eigenvector. Since every diagonal entry of $S^2 - 49I$ is $98 - 49 = 49$, we get $v_i^2 = \frac{49}{4851} = \frac{1}{99}$ automatically. Switching by $D = \mathrm{diag}(\mathrm{sign}(v))$ forces $D S D \mathbf{1} = 70\mathbf{1}$ and $(D S D)^2 = 49I + 49J$, yielding an exact $\mathrm{srg}(99, 14, 1, 2)$.

Why this matters operationally:

* **Zero regularity constraint** is needed during search, and every Conway 99-graph inflates into a **switching orbit of $2^{98} \approx 3.17 \times 10^{29}$ valid targets** in $\mathrm{Sym}_0(99)$.
* Both Euclidean projections for **Relaxed-Reflect-Reflect (RRR)** are exact and take **< 0.5 ms** on Apple Silicon:
  * $P_A(X)$: zero the diagonal, round off-diagonals to $\mathrm{sign}(X_{ij}) \in \{\pm 1\}$.
  * $P_B(X)$: eigendecompose $X = Q \Lambda Q^\top$ and snap sorted eigenvalues to $(70^1, 7^{44}, (-7)^{54})$ (exact by Hoffman–Wielandt).
* **Secondary variant (Rooted $84 \times 84$ RRR):** If unconstrained $99 \times 99$ RRR stalls in limit cycles, gauge-fix $N(o) = 7 K_2$ and run RRR on $\mathrm{Sym}_0(84)$ alternating between binary rounding + exact affine projection onto $BN = 2J - N(I+P)$ and exact spectral projection onto $(12^1, 3^{40}, 0^7, (-2)^6, (-4)^{30})$.
* **Skip the $231 \times 231$ CP-factorization ($L + 3I = W^\top W$) for search:** Projecting onto sparse $(7, 3)$-regular $\{0,1\}$ incidence matrices $W \in \{0,1\}^{99 \times 231}$ is far more non-convex and ill-conditioned than $S \in \{\pm 1\}^{99 \times 99}$.

##### 2. Quasi-Symmetric Seeds + Spectral-Guided LNS

* Do NOT run pure combinatorial LNS on `trade202` (202/231 triangles): Like maximal partial Steiner triple systems, a greedy 202-triangle packing is almost certainly in a dead basin requiring $> 100$ simultaneous triangle replacements.
* **What IS worth trying:** Initialize Seidel RRR from **lightly broken symmetry** (e.g., an almost-involution or almost-$C_3$ matrix perturbed on 15–25 vertices) alongside Gaussian random starts, and compare convergence rates on calibrated test SRGs.

##### 3. Finite-Geometry / Cospectral Switching

* Classical Godsil–McKay switching requires a valid starting graph; and unlike general graphs, any 14-regular graph cospectral with Conway 99 *is* Conway 99 (Hoffman's theorem), so there are no cospectral regular stepping stones. Combined with `Wu & Peng`'s exclusion of Seidel switching inside `srg(243, 22, 1, 2)`, finite-geometry switching from known SRGs is effectively closed.

---

#### 4. Brutally Honest Strategic Ranking & 48-Hour Falsification Tests

**Candid assessment:** Full resolution of Conway 99 is likely out of reach *without* either (a) a global continuous feasibility solver (like RRR) unexpectedly finding an asymmetric graph, or (b) a genuinely new symmetry-free nonexistence invariant that beats the pseudorandom `(r = 42, P = 0, G = 0)` profile. Everything below is ranked to maximize expected value—either cracking an open frontier or falsifying fast in 48 hours on a 16 GB Apple Silicon laptop.

| Rank | Concrete Proposal | Novelty vs. 2026 Repos | Probability: Full Resolution / Publishable Theorem | Concrete 48-Hour Laptop Falsification Test |
| --- | --- | --- | --- | --- |
| **1** | **Seidel-Class RRR / Douglas–Rachford** on $\mathrm{Sym}_0(99)$ (exact $(70^1, 7^{44}, (-7)^{54})$ switching formulation) + rooted $84 \times 84$ affine-spectral RRR | **High** (2026 repos only ran discrete tabu/SAT/triangle-packing) | **Low** (only viable if $\Gamma$ exists) / **High** if it solves benchmark rigid SRGs | Benchmark RRR ($\beta \in [0.3, 0.9]$) on `srg(27,10,1,5)`, asymmetric `srg(36,14,4,6)`, `srg(45,12,3,3)`, and **Hoffman–Singleton `srg(50,7,0,1)`**. If it cracks `v = 50` (rigid, zero-triangle), run $10^4$ parallel runs on `v = 99` + `v = 84`. If it stalls on `v = 50`, falsified in < 4 hours. |
| **2** | **3-Triangle Terwilliger / Flag SDP** on $(I, K, A_0, A_1, A_2)$ + **$S_{\text{opp}}$ signed 693-edge constraints** targeting `P = 0` and tightening `P ≤ 850` | **High** (lifts SDP from 4 vertices to 9 vertices via exact $M_T$ & $S_{\text{opp}}$ identities) | **Low–Med** for `P > 0` / **High** for beating `P ≤ 850` or closing `P = 0` sub-regimes | Code the triangle-rooted Terwilliger SDP (`CVXPY` + `CLARABEL`) and calibrate on Djematene's 8 `srg(243,22,1,2)` graphs. Then minimize and maximize $P$ for `v = 99` with $P_{-18}, P_{-4}, P_6 \succeq 0$ and the exact $P=0$ regularities $(36, 144, 32)$. |
| **3** | **Eisenstein-Free Modular Forms:** Degree-4 ETF harmonic $\Theta_{M, P_4} \in S_{26}(\Gamma_0(7))$ at `r ∈ {38, 40, 42}` + Weil-rep / Venkov $\Delta E_6$ check on `det = 126` $\tilde{H} \subset \Lambda_{32}$ | **Very High** (bypasses the scalar theta Eisenstein wall directly) | **Med** for killing `r = 38` (or all `{38..42}`) / **High** publishable method | In SageMath/Python, generate the cusp basis of $S_{26}(\Gamma_0(7))$ and test LP feasibility against short-shell fourth-moment floors at $r = 36, 38, 40, 42$. In parallel, compute exact minimal dual norms of `harrisonpedrero`'s `det = 126` lattice $\tilde{H}$ to test the $\Delta E_6$ $5/44$ root threshold. |
| **4** | **Guaranteed Palomar / Formalization Track:** Standalone Lean 4 formalization of Djematene's 2-page `C₃` proof on Mathlib `SimpleGraph.IsSRGWith` + independent audit of `r = 34` / `r = 36` | **Low** (mathematical novelty) / **High** (formalization first-mover on Palomar) | **0%** full / **~95%** clean Palomar entry | Port Djematene's `preuve_c3.tex` Eisenstein discriminant argument directly to Mathlib's `SimpleGraph.IsSRGWith` (no custom `ConwayAdj`), and independently replay `harrisonpedrero` Ch. 05's 8-vertex Farkas dual. |

If you want to push the mathematical frontier rather than formalize known results, **Ranks 1 and 2 can both be cleanly falsified over a single weekend**: Rank 1 tells you in a few hours whether continuous spectral splitting can navigate rigid SRGs at all (using Hoffman–Singleton as the litmus test), while Rank 2 tests whether moving from 4-vertex SDP to 3-triangle (9-vertex) SDP finally puts a nonzero floor under $P$ or breaks the `P ≤ 850` plateau.

## N19. next_steps_2026-12-22.md

Original file: `notes/survey_2026-12-20_22/next_steps_2026-12-22.md`. Ranking of next steps as of 22 December. Superseded by Part I, section 11.

### Conway 99: next strongest steps (22 Dec 2026)

#### Update after the literature report (lit_search_methods_2026-12-22.md)

This changes the ranking below.
- Step 1 is already done by someone else. Healy-Gardner (Zenodo 24763240, 4 Dec 2026, local copy papers/healygardner_2026_sdp_p9.pdf) ran the Gegenbauer plus counting hierarchy on 99 through order 9, in both eigenspaces, with integer moment cuts, and it stays feasible. His diagnosis is that s = -4 makes the short-vector and unique-extension cuts that drive the -3 proofs never fire. Liao-Yu's own CSV also lists 99 as not excluded at levels 2 to 6. Drop step 1 unless the aim is to replay his result or go well beyond order 9.
- Step 2 is weaker. Healy-Gardner (Zenodo 25484855, 21 Dec) has partial rank-38 results and proves a barrier: the five-glue plus harmonic system used for rank 36 cannot force a short shell at rank 38 or above. The harrisonpedrero 8-vertex Farkas method is a different method, so the barrier may not apply to it, but nobody has checked. The r = 34 replay is still a useful independent check.
- Equiangular-line bounds can never exclude 99 (Taylor gives 344 lines at angle 1/7 in R^43).
- Wilbrink-Brouwer for (57,14,1,4) does not transfer (prism lemma slack 30 at 99).
- 2-(22,4,2) designs with no two blocks sharing 3 points exist, so the design alone is no obstruction.
- No RRR or Douglas-Rachford use on SRGs found in the literature, so step 3 is still untried in its Seidel form.

Revised order: (a) Seidel RRR with the srg(81,20,1,6) gate, cheap and untried; (b) exact replay of the r = 34 proof, then check whether the 8-vertex Farkas method escapes Healy-Gardner's rank-38 barrier; (c) nothing else is cheap. Honest read: no route with a good chance of a full resolution is left that a laptop can carry.

Built from: the two external reviews, overlap_audit, HANDOFF and MASTER notes, the three attack_surface reports, failed_routes_ledger_2026-12-22.md, review_identities_check_2026-12-22.md, and the Liao-Yu and Liao-Wang-Yu-Cai PDFs (now in papers/). The literature-search agent saved PDFs but did not write its report, so open questions it was meant to answer are marked.

#### What changed today

1. The plain multipoint spherical SDP is very likely dead for 99. Liao and Yu (papers/liao_yu_2026_multipoint_srg.pdf, p. 2) swept Brouwer's tables through v = 1300 and found that every parameter set their multipoint bounds exclude has smallest eigenvalue -3 (up to complement). 99 has -4 and is in that range, so their 2- to 6-point spherical bounds did not exclude it. This was our agents' top "untried" SDP item.
2. The counting version is a different method and is still open on 99. Liao, Wang, Yu and Cai (papers/liao_etal_2026_gegenbauer_srg.pdf) put Musin's projected kernels at fixed reference configurations into variables that are counts of labelled induced subgraphs on 5 to 7 vertices, add the SRG extension equations, and get rational certificates for ten parameter sets. Their own 4-point attempts in late 2025 excluded nothing, which fits Wu-Peng's 4-point feasibility for 99. They chose least eigenvalue -3 from a candidate list and from "repeated experiments", so they may have tried 99 privately; nothing public says so.
3. The reviews' triangle operators (Z, M_T) are fixed polynomials in N^T N. Z having two eigenvalues at 99 comes from r = 3 and gives structure only when P = 0, a case already found feasible. The 231-vector Delsarte LP gives only P <= 1155. S_opp is genuine and its fourth trace is a new invariant (it separates the eight 243-graphs beyond P and G), but the trace bound from it does not bind. The Seidel switching construction is correct.
4. Corrections to the reviews from the ledger: degree-4 to degree-8 harmonic theta series along the triangle frame were already run by 1337isnot1337 and are feasible at r = 34 to 42; continuous projection was already tried (Doguqann's Douglas-Rachford, Djematene's RRR, which found Hoffman-Singleton and Gewirtz and failed on srg(81,20,1,6)).
5. The r = 34 status is disputed. harrisonpedrero says excluded; 1337isnot1337 and Buchanan treat it as open.

#### Ranked steps

##### 1. Counting SDP with 5- to 7-vertex induced-subgraph counts on (99,14,1,2)

- Why first: the only relaxation family with recent successes (ten parameter sets in 2026) that nobody has published for 99. lambda = 1, mu = 2 graphs have very few small induced subgraph types (no diamond, no K_{2,3}), so the count space is small.
- First step: rebuild their framework from the paper (do not run their code), reproduce one of their certificates or at least their feasibility on graphs that exist (srg(81,20,1,6), srg(243,22,1,2)), then run 99 in both eigenspace embeddings (dimension 44 and 54).
- Needs: an SDP solver (cvxpy with Clarabel or SCS in a new venv); none is installed.
- Kill test: infeasible on an existing graph means the code is wrong. On 99, if 5- and 6-vertex levels with degrees 1 to 3 stay feasible with a strictly positive slack, stop.
- Odds: low to moderate, but it is the one clean shot at a full nonexistence proof.

##### 2. F7 ladder: settle r = 34 independently, then attack r = 38 with the same 8-vertex Farkas method

- Why: the ladder is finite (34, 36, 38, 40, 42) and ends in nonexistence. The r = 34 dispute is itself a contribution: an exact rational replay of harrisonpedrero Ch. 05 either confirms or breaks it.
- First step: re-implement the Ch. 05 graphlet Farkas dual in exact arithmetic from the written proof (scipy/HiGHS plus fractions; no install needed), reproduce the stated excess, then rerun at r = 36 and 38.
- Kill test: if the replay at r = 34 does not reproduce the stated contradiction, report the gap and stop; if r = 38 has slack above about 5 percent with 8-vertex duals, stop.
- Caveat: at least three groups are on the ladder.

##### 3. Seidel switching-class RRR with an srg(81,20,1,6) gate

- Why: cheap, uses only numpy (available), and is the only construction bet with any upside. The Seidel form drops the regularity constraint and gives 2^98 targets per solution.
- First step: find Djematene's 92_CONSTRUCTION.md (not cloned) to avoid repeating it; write about 150 lines of RRR; test on srg(50,7,0,1), srg(56,10,0,2), then srg(81,20,1,6).
- Kill test: fails srg(81,20,1,6) in a few CPU-hours, stop. Only if it passes, spend more.
- Odds: very low (only pays if the graph exists).

##### 4. Edge-space SDP using S_opp

- Novel (nobody else has the operator) and its fourth moment carries information. But the trace bound is far from binding, so only a full SDP over the 693-dim edge space could help. Park unless step 1 is built, since it would reuse the same solver setup.

##### 5. Certify the remaining involution case

- A near-certain theorem (|Aut| = 1) but weeks of SAT and proof checking, and mizopl and Machuca are already on it. Only worth it with a cluster.

#### Dropped

Pure spherical multipoint SDP (Liao-Yu sweep), 231-triangle Z/M_T relaxations and Delsarte LP, scalar and degree-4/8 harmonic theta at r >= 38 (feasible), 22-coclique classification (not forced), Wu-Peng census completion (cluster scale), local search and the CAISc score.

#### Cheap leftovers from the ledger

- YesterdaysLemon wave149: a 36x60 binary factorisation tried only for 60 s and 120 s.
- Venkov harmonic identities on harrisonpedrero's rank-32 unimodular lattice (untouched; risk of too many unknown inner-product classes).

#### Still unanswered

- Literature since 19 Dec 2026 (the search agent did not finish its write-up).
- Contents of Djematene's RRR note and of ibenarb's r = 36 proof.

## N20. literature_search_2026-12-21.md

Original file: `notes/survey_2026-12-20_22/literature_search_2026-12-21.md`. First literature survey. Partly superseded; see the corrections at the top of the claims check.

### Conway's 99-Graph Problem (`srg(99, 14, 1, 2)`): Literature & Repo Survey

Date: 2026-12-21 (updated with downloaded primary PDFs and cloned repos)

#### 1. Status

Conway's 99-graph problem—whether there exists a strongly regular graph $\mathrm{srg}(99, 14, 1, 2)$ (99 vertices, degree 14, every edge in a unique triangle $\lambda = 1$, every non-edge a diagonal of a unique 4-cycle $\mu = 2$)—remains **open**. Neither a construction nor a non-existence proof is known.

The parameters satisfy all standard necessary conditions (integrality, Krein, absolute bound, spectrum $14^1, 3^{54}, (-4)^{44}$).

#### 2. Downloaded Papers (`math/conway99/papers/`)

| File | Paper | Version / Date | Key verified content |
|---|---|---|---|
| cesarz_woldar_2025_alco418.pdf (`papers/cesarz_woldar_2025_alco418.pdf`) | Cesarz & Woldar, *"On the automorphism group of a putative Conway 99-graph"* | **Published** *Algebraic Combinatorics* 8(2), 379–398 (2025), DOI `10.5802/alco.418` (942 KB) | Computer-free proofs that $2 \mid \|G\| \implies \|G\| \mid 6$, and $7 \mid \|G\| \implies G \cong \mathbb{Z}_7$. Explicitly summarizes prior computer-assisted results: (a) Behbahani & Lam (2011) showed any prime-order automorphism has order $2$ or $3$; (b) Crnković & Maksimović (2020) ruled out orders $6$ and $9$. |
| 2308.02978_cesarz_woldar.pdf (`papers/2308.02978_cesarz_woldar.pdf`) | Cesarz & Woldar (arXiv preprint) | `arXiv:2308.02978v1` (6 Aug 2023, 19 pp.) | Earlier draft of the ALCO 2025 paper above. |
| crnkovic_maksimovic_2020.pdf (`papers/crnkovic_maksimovic_2020.pdf`) | Crnković & Maksimović, *"Construction of strongly regular graphs having an automorphism group of composite order"* | **Published** *Contrib. Discrete Math.* 15(1), 22–41 (2020), DOI `10.55016/ojs/cdm.v15i1.62323` (374 KB, 6 pp.) | Orbit-matrix construction method for composite-order groups; Section 7 rules out $\mathrm{srg}(99,14,1,2)$ with automorphism group $\mathbb{Z}_6, S_3, \mathbb{Z}_9,$ or $E_9$. |
| 2608.11211_thakkar_severini.pdf (`papers/2608.11211_thakkar_severini.pdf`) | Thakkar & Severini, *"A Forced-Structure Reduction and Verifiable Bounds for Conway's 99-Graph"* | **`arXiv:2608.11211v3`** (9 Nov 2026, 263 KB) | Fixing one vertex reduces the unresolved part to a constrained 12-regular graph on 84 vertices; CP-SAT encoding validated on $\mathrm{srg}(9,4,1,2)$; exhaustive proof that no circulant graph on $\mathbb{Z}/99$ exceeds $68.0\%$ of CAISc constraints; validated orbit formulation; evolutionary program search reaches $70.73\%$ (4-vertex-switch tabu search), and $\mathbb{Z}/33$ → order-11 restricted tabu search reaches $76.67\%$. |
| 2610.16266_spanning_subgraph.pdf (`papers/2610.16266_spanning_subgraph.pdf`) | Natal & Al-saadi, *"A Spanning Subgraph of Conway's 99-graph"* | **`arXiv:2610.16266v2`** (24 Oct 2026, 213 KB) | Shows any hypothetical $\mathrm{srg}(99,14,1,2)$ contains a forced spanning subgraph with 189 edges (7-bladed fan $F$ around pivot $f$ + connections to the 84 remaining vertices), and the complementary graph has spectrum $(12^1, -4^{30}, 3^{40}, -2^6, 0^7)$. |
| 2604.23037_keramatipour.pdf (`papers/2604.23037_keramatipour.pdf`) | Keramatipour, *"Approaching the Conway-99 problem using SAT solvers"* | `arXiv:2604.23037v2` (28 Apr 2026; MPhil thesis originally dated June 2023, 2.6 MB) | SAT encodings of Conway's 99-graph and analysis of computational bottlenecks. |
| 2508.03377_reimbayev.pdf (`papers/2508.03377_reimbayev.pdf`) | Reimbayev, *"The Subgraphs of Order Six of the Family of Strongly Regular Graphs with Parameters $\lambda = 1$ and $\mu = 2$"* | `arXiv:2508.03377v2` (3 Nov 2025, 25 pp., 853 KB) | Classifies all induced subgraphs of order $\le 6$ for the $(\lambda=1, \mu=2)$ SRG family and gives their counts in terms of $n$ (or $k$). |

*Also noted online:* `danzllc.com` (Daniel Lewis) mentions a "compass group" / edge-transport 6-case split with 3 cases ruled out via CaDiCaL/Kissat + `drat-trim` (homepage only at `danzllc.com/`; research subpage URL not yet fetched).

#### 3. Automorphism Group Summary (Combining Primary Literature)

Putting Makhnev–Minakova (2004), Behbahani–Lam (2011), Crnković–Maksimović (2020), and Cesarz–Woldar (2025) together:
- **Makhnev & Minakova (2004):** $|G| \mid 2 \cdot 3^3 \cdot 7 \cdot 11$ (where $G = \mathrm{Aut}(\Gamma)$).
- **Behbahani & Lam (2011)** *(computer-assisted, cited in Cesarz–Woldar 2025)*: any prime-order automorphism has order **$2$ or $3$** (ruling out $7$ and $11$).
  - Independently reproduced for order $11$ in `YesterdaysLemon/conway-99-research` (Waves 69 & 72: exact 9-orbit quotient census checking 1,108,533 nodes; also excludes all Cayley realizations on groups of order 99).
- **Crnković & Maksimović (2020)** *(computer-assisted)*: no automorphism group isomorphic to $\mathbb{Z}_6, S_3, \mathbb{Z}_9,$ or $E_9$.
- **Cesarz & Woldar (2025)** *(computer-free)*: $2 \mid |G| \implies |G| \mid 6$, and $7 \mid |G| \implies G \cong \mathbb{Z}_7$.

**Net result (using the computer-assisted results):** Since $|G|$ has prime factors only in $\{2, 3\}$, no group of order $6$ or $9$ can appear, and $2 \mid |G| \implies |G| \mid 6$, the **only remaining possibilities** for $G = \mathrm{Aut}(\Gamma)$ are:
$$G \in \{\mathbf{1},\ \mathbb{Z}_2,\ \mathbb{Z}_3\}.$$
*(For **computer-free / Lean-verified** theorems without trusting Behbahani–Lam or Crnković–Maksimović, excluding $\mathbb{Z}_7, \mathbb{Z}_{11}, \mathbb{Z}_6, S_3, \mathbb{Z}_9, E_9$ in Lean + DRAT/LRAT is still completely open!)*

#### 4. Cloned GitHub Repositories (`math/conway99/repos/`)

- `conway-99-research` (`repos/conway-99-research`) (`YesterdaysLemon/conway-99-research`)
  - Massive open, reproducible multi-agent research ledger (4,000-line README, `CLAIMS.yaml`, `OBLIGATIONS.yaml`, `STATUS.yaml`, `SOURCES.bib`, `verification/`, `formal/`).
  - Highlights (self-described as internally checked, **not** peer-reviewed):
    - Strongest conditional count bound: $n_3 \ge 708$ (hence $\ge 209,994$ induced 6-cycles), interval $708 \le n_3 \le 4158$.
    - Equiangular lines in $\mathbb{R}^{45}$ / even rank-44 difference lattice $M$: narrows $r = \mathrm{rank}_{\mathbb{F}_7}(2A - J + I) \in \{28, 30, 32, 34, 36, 38, 40, 42\}$.
    - Order-11 automorphism exclusion (1,108,533 nodes) and Cayley-of-order-99 exclusion.
    - Deep analysis of the prism-free endpoint $n_3 = 4158$, $PQ(2,6,2)$ / $Q(10,3)$ polar geometry, ternary dual distance $d(W^\perp) \ge 4$, and short-circuit lower bounds ($Q \ge 7059$).
- `GrayTaylor-conway99` (`repos/GrayTaylor-conway99`) (`GrayTaylor/conway99`)
  - Python tools + Jupyter notebooks classifying induced subgraphs of two adjacent vertices and their combined neighborhoods (using Nauty via `OApackage`), plus `srg(9,4,1,2)` warm-up.

#### 5. Formalization & Registries

- **`google-deepmind/formal-conjectures`:** `Conway99Graph.lean` (`./math/formal-conjectures/FormalConjectures/Wikipedia/Conway99Graph.lean`) defines `Conway99Graph.conway99Graph` (`sorry`), with `Fin 3` and `Conway9 := K_3 □ K_3` proved as tests.
- **Palomar Registry (`palomar-registry.org`):** No entries for Conway's 99-graph / `srg(99, 14, 1, 2)` as of 2026-12-21.
- **`prove2.me` / `proofatlas.ai`:** Track structural Lean 4 fragments; no full resolution.

#### 6. Local CAISC Files

- `conways-99-graph.json` (`./caisc/caisc2026.github.io/verifiable-problems/conways-99-graph.json`)
- `conway.py` (`./caisc/verifier/helper/conway.py`)
- `./caisc/verifier/conway_99_loophole_2026-10/`

#### 7. Sharpest Realistic Targets If We Pursue This

1. **Formalize + certify the automorphism exclusions in Lean 4 (no one has done this on Palomar yet):**
   - E.g. Cesarz–Woldar (2025) computer-free proofs (`2 ∣ |G| ⇒ |G| ∣ 6`, `7 ∣ |G| ⇒ G ≅ ℤ₇`), and/or LRAT/Lean-checked exclusions of `ℤ₁₁`, `ℤ₇`, `ℤ₆`, `S₃`, `ℤ₉`, `E₉`.
2. **Actually attack `ℤ₃` or `ℤ₂`:**
   - With `1, ℤ₂, ℤ₃` as the *only* surviving automorphism groups under the published computer-assisted bounds, ruling out `ℤ₃` or `ℤ₂` (via orbit matrices + SAT/DRAT) would be a **genuinely new publishable theorem** proving any Conway 99-graph is asymmetric (or has `|G| ∈ {1, 2}` / `{1, 3}`).
3. **Note on `conway-99-research`:** Before starting any lattice/code/prism-free endpoint angle, check `YesterdaysLemon/conway-99-research` — it has already pushed the `n_3 = 4158` endpoint and `rank_F7` lanes extraordinarily far.

## N21. field_landscape_2026-12-22.md

Original file: `notes/survey_2026-12-20_22/field_landscape_2026-12-22.md`. Early landscape note. Partly superseded; its statement that no public graph beats 3795 is wrong.

### Conway's 99-Graph: CAISc Metric Leaderboard & State of the Field

Date: 2026-12-22

#### 1. CAISc Partial-Score Metric (`4,950` constraints)

Metric: `99` degree constraints (`deg = 14`) + `C(99, 2) = 4,851` pair constraints (`λ = 1` on edges, `μ = 2` on non-edges) = **`4,950` total**.

> **Important caveat (Thakkar & Severini v3, p. 2):** A degenerate non-14-regular graph (deleting a vertex / trivial structure) already scores **`3,888 / 4,950 = 78.5%`** without resembling an `srg(99, 14, 1, 2)`. Scores are therefore **only meaningfully comparable among 14-regular graphs** (or with all 99 degree constraints satisfied).

| Score | Constraints | Method / Source | Graph Type / Caveat |
|---:|---:|---|---|
| **78.5%** | 3,888 / 4,950 | Degenerate baseline noted in Thakkar & Severini v3 (`arXiv:2608.11211v3`) | **Not 14-regular** (does not resemble `srg(99,14,1,2)`) |
| **76.67%** | ~3,795 / 4,950 | **Best verified 14-regular graph:** Thakkar & Severini v3 (9 Nov 2026) — orbit tabu search over `ℤ/33` then its order-11 subgroup (Bouchet's method) | 14-regular, verified search artifact |
| **70.73%** | ~3,501 / 4,950 | Thakkar & Severini v2/v3 — evolutionary program-search generated 4-vertex-switch tabu search | 14-regular, no imposed symmetry |
| **69.43%** | ~3,437 / 4,950 | Thakkar & Severini v2 — best of 14 human-designed configs (min-conflicts; blended SA + island EA) | Satisfies only 69 / 99 degree constraints |
| **69.3%** | — | Thakkar & Severini — human tabu / ILS | Heuristic |
| **68.0%** | 3,366 / 4,950 | **Proven ceiling** on circulants over `ℤ/99` (exhaustive FFT enumeration over 85,900,584 connection sets; max 33 satisfied difference classes). Also best hit by Cayley `ℤ₃×ℤ₃×ℤ₁₁`, block CP-SAT (`ℤ/11, ℤ/9, ℤ/3`), full MaxSAT (504,504 vars) | Exact / proven ceiling for circulants |
| **59.798%** | — | Highest score in local CAISC backup (conway.json (`./caisc/submission_backups/submissions_from_backup_20260501T131455Z/conway.json`), 15 Apr 2026) | Early CAISC submission |

*Search note:* As of 2026-12-22, web search did **not** surface a public GitHub repo beating Thakkar & Severini v3's **`76.67%`** on 14-regular graphs (the closest newly found GitHub repo referencing the `4,950`-constraint / CAISc framing is **`1337isnot1337/conway-99`**, cloned below — it focuses on structural bounds, eigenlattices, and Lean 4 rather than beating the CAISc score).

---

#### 2. Newly Found Primary Works & Repos

##### A. Dilan Djematene — Zenodo Archive (11 Oct 2026)
- DOI: [`10.5281/zenodo.23305123`](https://doi.org/10.5281/zenodo.23305123) (2.85 MB zip: `strongly-regular-graphs-research-v1.0.zip`)
- Title: *"Strongly regular graphs: the automorphism group of a Conway 99-graph, new graphs with parameters (243,22,1,2), and a 2-adic feasibility condition"*
- Status: **Explicitly marked "awaiting independent review"**, listed in Brouwer's references.
- **Claims (if independently verified, these are huge):**
  1. **Asymmetry:** *"A Conway 99-graph, if it exists, is asymmetric: statement and dependencies"* — assembling prime-order exclusions.
  2. **Order 2 excluded** (computer-assisted).
  3. **Order 3 excluded** (by hand; **formalized in Lean 4**).
  4. **Order 7 excluded** (computer-free; **formalized in Lean 4**).
  5. **Order-3 / 7-rank bounds:** genus proof of the even rank upper bound `42` on `27I - 9A + J (mod 7)`.
  6. **New `srg(243, 22, 1, 2)` graphs** (claimed 2nd + two more with `|Aut| = 864, 3888` — noteworthy because Berlekamp–van Lint–Seidel was classically unique, so this needs careful independent checking!).
  7. **A 2-adic nonexistence condition for SRGs.**

##### B. Cinna Davis — `1337isnot1337/conway-99` (`repos/1337isnot1337-conway-99`) (cloned locally)
- Site: `https://itsdavis.com/projects/conway-99/`
- Focus: exact structural bounds, eigenlattice certificates, and Lean 4 (`lean/Conway99LevelSeven.lean`).
- **Main results (self-described as internally checked):**
  - **Rook grids & triangles:** at most **`120`** induced `3 × 3` rook grids (improving published `231`), at most `15` grids through any vertex; at least **`1,998`** percolating nonedges; at least **`1,188`** disjoint triangle pairs with exactly 2 cross-edges.
  - **Independent sets:** every root has a **`14`-vertex independent set** containing 7 of its neighbors (extending to maximal independent sets of size `14..20`).
  - **Eigenlattices / `𝔽₇`-rank:** exact rational theta-series certificates independently recovering the exclusions of **`rank_F7 = 28, 30, 32`** (prior-art credited to ProofAtlas, Aug 2026).
  - **Conditional exclusions:** 21-grid root excluded; 17-grid root excluded; one-fixed-point involution with 7-rotation on the 42-vertex far quotient excluded.
  - **Prior-art audit:** also notes a J-STAGE (2022) workshop claim of nonexistence has an equation-(88) overcount bug (overcounts by 20).

##### C. `YesterdaysLemon/conway-99-research` (cloned locally)
- Path: `conway-99-research` (`repos/conway-99-research`)
- Highlights:
  - Conditional count interval: **`708 ≤ n₃ ≤ 4,158`** (≥ `209,994` induced 6-cycles).
  - Lattice/code rank restriction: `r = rank_F7(2A - J + I) ∈ {28, 30, 32, 34, 36, 38, 40, 42}`.
  - Independent order-11 automorphism exclusion (1,108,533 nodes) and Cayley-of-order-99 exclusion.
  - Deep prism-free endpoint (`n₃ = 4,158`) analysis via `PQ(2,6,2)` and `Q(10,3)`.

---

#### 3. Synthesizing Where the Field Stands (Dec 2026)

1. **Existence:** Still **open**.
2. **Automorphism group `G = Aut(Γ)`:**
   - Under peer-reviewed computer-assisted literature (Makhnev–Minakova 2004 + Behbahani–Lam 2011 + Crnković–Maksimović 2020 + Cesarz–Woldar 2025): **`G ∈ {1, ℤ₂, ℤ₃}`**.
   - Under Djematene's unrefereed Oct 2026 Zenodo preprint (including Lean 4 for orders 3 and 7): **`G = 1` (completely asymmetric)** — *worth auditing/replaying before trusting, especially the order-2 computer proof and the order-3 Lean file!*
3. **`𝔽₇`-rank of `2A - J + I`:**
   - Lattice/difference-lattice theory restricts it to even integers in **`{28, 30, 32, 34, 36, 38, 40, 42}`**.
   - ProofAtlas (Aug 2026) and `1337isnot1337/conway-99` (independently, via level-7 theta-series certificates in Lean!) report ruling out **`28, 30, 32`**, leaving **`{34, 36, 38, 40, 42}`**.
4. **Local / subgraph counts:**
   - `708 ≤ n₃ ≤ 4,158` (`YesterdaysLemon`).
   - Induced `3 × 3` rook grids `g ≤ 120` (≤ 15 per vertex), ≥ `1,998` percolating nonedges (`1337isnot1337`).
   - Every root lies in a 14-vertex coclique (`1337isnot1337`).
   - 21-grid and 17-grid roots ruled out (`1337isnot1337`).
   - Forced 189-edge spanning subgraph with complement spectrum `(12¹, (-4)³⁰, 3⁴⁰, (-2)⁶, 0⁷)` (`arXiv:2610.16266v2`).
5. **High-leverage open opportunities right now:**
   - **Independently audit / replay Djematene's `zenodo.23305123` Lean 4 proofs** (order 3 and order 7) and verify the new `(243, 22, 1, 2)` graphs (and the order-2 computer proof)! If real, that's huge; if buggy, finding the bug is also immediately valuable.
   - **Push the `𝔽₇`-rank frontier** past `{34, 36, 38, 40, 42}` (only 5 ranks left!).
   - **Formalize clean structural theorems in Lean 4** (e.g., `Conway99LevelSeven.lean` or Cesarz–Woldar 2025) for Palomar.

## N22. PLAN.md

Original file: `notes/exhaustive_2026-12-23/PLAN.md`. Plan of the exhaustive-search pilot.

### Exhaustive search for srg(99,14,1,2): pilot plan (23 Dec 2026)

#### Goal
Measure what a complete, symmetry-free search would cost, and build the first correct version of it.
A finished search either finds the graph or proves it does not exist (the second needs certificates).

#### Decomposition (Wu-Peng section 1, Lou-Murin)
Root triangle T = {A,B,C}. Branches V_A, V_B, V_C (12 each) form the inner layer N(T) (36 vertices), which induces a
3-regular graph S: within-branch mate matchings a, b, c and cross-branch matchings; encoded by (a,b,c,s) in S_12.
Outer layer W (60 vertices): each outer vertex has 2 neighbours in each branch and 8 in W.
q(T) = fixed points of s = number of prisms on T. d(T) = number of rook grids on T (prism components of N(T)).

#### Completion of one inner layer, in two stages (derived from A^2 + A = 12I + 2J)
Let B be the 36 x 60 inner-outer incidence and Wm the outer adjacency.
1. Columns: every column has two 1s per branch; every inner vertex has 10 outer neighbours; B B^T = M where
   M_uv = target(u,v) - (common neighbours of u,v inside T and S) is FIXED by the layer (entries 0, 1, 2 off the diagonal).
   Two columns share at most 2 rows (at most 1 if the outer vertices are adjacent). Exact cover with multiplicities.
2. Outer graph: B Wm = 2J - (S + I) B (linear, 2160 equations on 1770 unknowns) and Wm^2 + Wm = 12I + 2J - B^T B.
   Given B, Wm lies in an affine space of dimension about 300, then 0/1 and the quadratic condition.

#### Size
1.4256e11 unnamed inner layers survive Wu-Peng's screens (named: 8.55e11). Theorem: every graph has >= 7 roots with
d <= 2 and q <= 10, but P = 0 is not excluded, so roots with q = 0 must be covered; the q = 8..10 census (816,482 types) is not enough.
Budget: 200 to 400 cores for a few weeks is about 1e5 core-hours, so about 1 to 3 ms per layer on average.

#### Pilot steps
1. Knowledge base (knowledge/): proven facts usable for pruning, with proof status; structures already excluded;
   the Wu-Peng pipeline as implemented. Only proven or certificate-backed facts may prune; unrefereed ones are flagged.
2. Layer sampler + in-layer screens (reproduce Wu-Peng screen pass rates on random samples).
3. Stage 1 solver (columns, exact cover), Stage 2 solver (outer graph). Time per layer on a fixed benchmark of layers.
4. Soundness harness: a slow independent reference checker; every kill carries a checkable reason; random re-checks.
   Positive control: the same code, parametrised for lambda = 1, mu = 2, must complete layers taken from the known
   srg(243,22,1,2) graphs (fully or from a partial true B).
5. Then autoresearch on speed: frozen benchmark + frozen soundness harness; population of solver variants with
   diversity (islands, crossover of pruning rules, forced exploration), not a single hill climb.

## N23. PILOT_RESULTS.md

Original file: `notes/exhaustive_2026-12-23/PILOT_RESULTS.md`. Pilot results: verified equations and measured sizes.

### Pilot results so far (23 Dec 2026)

#### Verified
- Layer equations hold on bvls243, twin243, gamma4_aut3888 (pilot/identities.py, 5 random root triangles each):
  B B^T = M (fixed by the layer), B Wm = 2J - (S+I)B, Wm^2 + Wm = (k-2)I + 2J - B^T B, and within a branch every
  non-mate pair lies in exactly one outer column. So an outer vertex = one non-mate pair from each branch, each pair
  used once: stage 1 is a 3-dimensional matching with exact cross-branch counts M_uv.
- Derived (linear algebra from the verified equations): W B^T v = -(1+sigma) B^T v for every eigenvector v of S
  orthogonal to the branch indicators. So the outer graph's spectrum is fixed by the layer:
  {8, 3^18, (-4)^(7+c0)} plus -1-sigma for the other 34-c0 eigenvalues sigma of S (c0 = components of S).
  Consequences: W has 32-q triangles (agrees with the facts agent's count) and 171 + 3q + C4(S) four-cycles.
  These moment conditions hold automatically, so they kill no layer.

#### Measured (named random layers, our sampler; pass rates match Wu-Peng's targets per the pipeline agent)
- Admissible outer columns per layer: 136k to 172k (cross-pair test), 86k to 140k after the exact-in-principle
  single-column PSD test on 40 vertices (numeric here). Wu-Peng report about 51k per root at q = 10.
- Stage 1 (find B) with CP-SAT: UNKNOWN on every layer tried: 8 layers at 20 s (1 worker), 3 at 30 s with the
  PSD filter, 2 at 240 s with 3 workers. Wu-Peng: UNKNOWN on 5 roots at 90 s.

#### What this means
Budget for 1.4e11 layers on 200 to 400 cores for a few weeks: about 1 to 3 ms per layer.
Current: no single layer decided in 4 CPU-minutes, so at least 1e5 times too slow, probably far more.
A full search needs a single-layer decider first (dedicated exact cover with multiplicities plus PSD pruning on
partial column sets), then large speedups, or a decomposition that shares work across layers.

## N24. FACTS.md

Original file: `notes/exhaustive_2026-12-23/FACTS.md`. About 80 pruning facts with proof status and a safe-to-prune column.

### Pruning facts for a symmetry-free search for srg(99,14,1,2)

Compiled 23 Dec 2026 from local notes, repo text and paper text. No third-party code was run. "Not found" means not seen in what was read, not a proof of absence.

#### How to read

Proof status tags:

- [ELEM] short argument from lambda=1, mu=2, linear algebra; checked here by hand or re-derived. Safe.
- [PR] peer reviewed.
- [LEAN] Lean-checked (by others; not re-run here).
- [CERT] exact computation with rational or integer certificate (by others; not replayed here).
- [HAND-U] hand proof in an unrefereed preprint or repo.
- [COMP-U] computation without a standalone certificate.

Use column: SAFE means usable for pruning in a nonexistence proof (ELEM, PR, or something we can re-check cheaply). CONDITIONAL means certificate exists but we have not replayed it, so a proof must replay it. LOTTERY means only for a search for the graph.

Path shorthand (under ):

- WP = repos/wupeng-symmetry-free/conway99-symmetry-free-exclusions.tex (line numbers)
- WPc = repos/wupeng-symmetry-free/continuation/, WPl = repos/wupeng-symmetry-free/low-prism/
- HP = repos/harrisonpedrero-conway99/proofs/
- CD = repos/1337isnot1337-conway-99/
- AB = repos/andrew-buchanan-Conway99/
- YL = repos/conway-99-research/
- HG3 = papers/healygardner_2026_rank38.pdf; HG1 = papers/healygardner_2026_sdp_p9.pdf

Notation: T root triangle {A,B,C}; N(T) = 36 inner vertices, three branches of 12; S = induced graph on N(T) (cubic); W = 60 outer vertices; B = 36 x 60 incidence; Wm = outer adjacency; q(T) = transverse triangles in N(T) = prisms on T; d(T) = rook grids K3xK3 on T; P = induced prisms (also called q in HP, N3 in Rannou and HG); g or G = induced rook grids; n2 = disjoint triangle pairs with exactly 2 cross edges (delta in HP); e_p = grids through vertex p.

---

#### 1. Local facts about T and N(T)

| # | Statement | Acts on | Status / use | Source |
|---|---|---|---|---|
| 1.1 | Each branch has a mate matching; each pair of branches is joined by a perfect matching; S is cubic; encoded by (a,b,c,s), a,b,c fixed-point-free involutions, s in S_12 | layer generation | ELEM, SAFE | WP 72, 504 |
| 1.2 | No edge from an outer vertex to T; every outer vertex has 2 neighbours in each branch (not mates) and 8 in W | layer, columns | ELEM, SAFE | WP 72 |
| 1.3 | Quota check: for all pairs in T+N(T) (39 vertices), common neighbours inside <= 1 if adjacent, <= 2 if not. Equivalently M_uv = 12[u=v] + 2 - [same branch] - [u~v] - #(common nbrs in S) >= 0, diagonal 10 | inner layer | ELEM, SAFE. Removes about 21% of named types | WP 537-538; WPc ../continuation/components.py `gram` |
| 1.4 | No induced K3xK3 minus one edge anywhere (N3' = 0 for the 9-vertex graph). Proof: z = (3I - A + J/9) 1_H is an integer -4 eigenvector of norm 14, which forces the two ends of the missing edge to violate the Fano structure | inner layer, columns, outer graph | ELEM once checked (Lou and Murin; re-proved in CD STATE.md line 47 and HP/WP). SAFE | CD/STATE.md:47; WP 447 |
| 1.5 | In (a,b,c,s) form, 1.4 inside T+N(T) is exactly two patterns: (i) two fixed points i,j of s that are mates in EXACTLY two of a,b,c; (ii) a fixed point i of s with u=a(i), v=b(i), w=c(i) where EXACTLY two of u=v, u=w, s(v)=w hold. WARNING: the paper's prose says "two of"; all three is a genuine rook component and must not be killed (code uses == 2) | inner layer | ELEM, SAFE | WP 526; WPc general_census.cpp (tips test), general_check.py |
| 1.6 | Balanced cut identity: for W0 with t vertices in each branch and cut size c: sum over outer y of (2 deg_W0(y) - t)^2 + 4 sum_x degcut(x)^2 = 28c | inner layer | HAND-U, one-line eigenvector computation, SAFE | WP 509-520 |
| 1.7 | Every component C of S is balanced, has t = size(C)/3 even per branch (so 6 divides size(C)), and every outer vertex has exactly size(C)/6 neighbours in C. S has no bridge | layer and columns | from 1.6, SAFE | WP 513 |
| 1.8 | Balanced 2-edge cut: t even, both cut edges in one matching, endpoints on each side non-adjacent with no zero-signed common neighbour in T+N(T). A union of s-cycles never has cut size 1 or 2 | inner layer | HAND-U using norm-14 structure lemma, SAFE after re-check | WP 514, 521 |
| 1.9 | A prism component of S is a rook grid with T: every outer vertex has exactly one neighbour in it (it is a perfect code) | columns | ELEM, SAFE, very strong when d >= 1 | WP 173, 346 |
| 1.10 | q(T) is in {0..10, 12}; 11 impossible | layer | ELEM | WP 79 |
| 1.11 | d(T) <= q(T)/2 (each grid on T gives 2 transverse triangles) | layer | ELEM | WP 262 |
| 1.12 | d(T)=5 implies d(T)=6 (else K3,3 and a mu violation) | layer | ELEM, SAFE | WP 437; HG3 sec 2.2 |
| 1.13 | No T has d(T)=6 (six disjoint prisms) | layer | COMP-U mostly (58.9e9-node replay; only 7 of 82 spectra have DRAT). Removes exactly 1 unnamed type, so do not rely on it: just search it | WP 136, 341-414 |
| 1.14 | Hence d(T) <= 4 | layer | follows 1.12 + 1.13; CONDITIONAL | WP 437 |
| 1.15 | Six-prism, half-integer spectra: excluded by a parity proof; single one-factorization case by hand | layer | HAND-U | WP 360-386 |
| 1.16 | Census after 1.3, 1.5, 1.8, 1.13: 855,271,339,881 named, 142,559,920,450 unnamed (raw 1,124,157,232,810 / 187,381,435,694). By d: d=0 854,666,432,778; d=1 604,141,213; d=2 763,772; d=3 2,089; d=4 29 (named) | sizing | CERT (counts), good positive control for our sampler | WP 530-558 |
| 1.17 | d<=2 censuses, unnamed: q=10: 7,852; q=9: 61,140; q=8: 747,490. Transverse q=12: 790 raw, 154 survive cuts | sizing, controls | COMP-U / CERT | WP 543-544, 576-580 |
| 1.18 | q=10 layers: non-transverse cross edges form one alternating 6-cycle with 0 or 1 mate chord (2 chords overload) | columns | HAND-U; 117 (+6 chorded) labelled column projection multisets onto the 6-cycle | WP 581; WPl hexagon.py |
| 1.19 | Transverse layers (s = id): every one of 155 classes has a fractional column solution, so column LP alone cannot exclude any | negative fact | CERT | WP 572 |

Not found: any other forbidden pattern in (a,b,c,s); any exclusion of q = 0 layers.

#### 2. Facts about outer columns (rows of B^T)

Setting: a column is a 6-set, 2 non-mate points per branch: 60^3 = 216,000 raw candidates.

| # | Statement | Status / use | Source |
|---|---|---|---|
| 2.1 | B B^T = M (M as in 1.3): pair {u,v} lies in exactly M_uv columns, entries 0,1,2; each point in 10 columns | ELEM, SAFE (this is the exact cover) | WP 563; WPl columns.py |
| 2.2 | The 6 points of a column induce a matching in S (y's neighbourhood is 7K2), and every inner vertex outside the column has <= 2 neighbours in it (mu). Matching edges are non-transverse cross edges only | ELEM, SAFE | WPl columns.py (`ne<=2`, with self counted) |
| 2.3 | Each non-transverse cross edge (36 - 3q of them) lies in exactly one column (its apex). Transverse and mate edges lie in none | ELEM, SAFE (implied by 2.1; good branching variable) | WP 166 |
| 2.4 | Let e_y = number of S-edges inside column y. Sum e_y = 36 - 3q. The edge y-u for u unmatched in the column is completed inside W. So y lies in e_y + 1 triangles wholly inside W, and W contains exactly 32 - q triangles. y's 8 outer neighbours: 6 - 2e_y are apexes to unmatched column points, 2 + 2e_y pair up among themselves | derived here, ELEM, two independent counts agree (scratch check). SAFE | this file |
| 2.5 | Two columns share <= 2 points; <= 1 if the outer vertices are adjacent | ELEM, SAFE | PLAN.md; WP 352 |
| 2.6 | Schur/PSD bound per column: the 40-vertex set T+N(T)+y must have D = 27I - 9A + J >= 0 and E = 44I + 11A - 2J >= 0. For connected-type S: b^T(3I - S + J_C)^-1 b <= (111 + c0)/36 and b^T(4I+S)^-1 b <= 138/35 (c0 = components of S) | ELEM (interlacing), SAFE with exact arithmetic | WP 566-571; WPl columns.py `projector` |
| 2.7 | Pair PSD: the same test on 41 vertices, once with y~y' and once without, often fixes adjacency or forbids the pair | ELEM, SAFE | standard; CD/research/grids-and-triangles/triangle_star.md:5-7 |
| 2.8 | Rank saturation (star complement): E_-4 has dim 44 and E_3 dim 54. Once 39 + k columns have D of rank 44, every further column b has its norm equation exact (zero Schur residual) and every further pair's adjacency is forced by D entry in {1 (non-adjacent), -8 (adjacent)}. Same with E and rank 54 | ELEM, SAFE. Wu-Peng kill all 155 transverse 45-vertex prefixes and all rank-42/43/44 prefixes this way | WP 572 |
| 2.9 | Integer -4 eigenvectors: if h integral with sum divisible by 9, z = (3I - A + J/9)h is integral in E_-4, and 7 h^T(3I - A + J/9)h = norm2(z) is 0 or >= 14 (norm 14 needs the 7+7 Fano shape). General form: for integer h with sum m, 7 h^T(3I-A)h >= 11 abs(m) - 2m^2 | ELEM, SAFE | CD/research/eigenlattices/shortest_vectors.md; HP 00 sec 3 |
| 2.10 | q=10 screen: the two exact column enumerators give 403,094,767 labelled Schur-valid columns over 7,852 roots (mean about 51,000 per layer), and kill 61,263 of 739,752 root-projection pairs | sizing, COMP-U | WP 581 |
| 2.11 | Fix a column w whose 6 points are independent (at least 24 such w exist): its 8 outer neighbours are determined in pattern (6 matched to its inner points, 2 matched to each other), giving a 48-vertex core | ELEM, branching heuristic | CD/research/grids-and-triangles/triangle_star.md:3; HP 03 sec 2 (compulsory "sunflowers") |

#### 3. Facts about the outer graph

| # | Statement | Status / use | Source |
|---|---|---|---|
| 3.1 | Wm is 8-regular on 60 vertices, 240 edges, exactly 32 - q triangles, each edge in at most one triangle | ELEM, SAFE | 2.4 |
| 3.2 | B Wm = 2J - (S+I)B and Wm^2 + Wm = 12I + 2J - B^T B | ELEM, SAFE | PLAN.md; HP 03 |
| 3.3 | 12I + 2J - Wm - Wm^2 = B^T B is PSD with rank <= 36 (observed 29..34), diagonal 6, off-diagonal 0,1,2 | ELEM (rank <= 36), SAFE | HP 03 sec 1 |
| 3.4 | Given S, the spectrum of Wm is fixed in advance: every eigenvalue mu not in {3,-4} of the 39-vertex graph with eigenvector orthogonal to all-ones gives eigenvalue -1-mu of Wm (eigenvector B^T x); 3 and -4 have multiplicities at least 15 and 5. Eigenvalues of Wm other than 8 lie in [-4,3] | ELEM, SAFE; check partial Wm by interlacing | derived; HP 01 confirms analogue for the 84-exterior |
| 3.5 | Two completions C1, C2 of the same (H,Q) satisfy rank(C1 - C2) >= 6; at a suitable triangle 9 outer rows determine the whole graph | HAND-U / COMP-U. LOTTERY only, but suggests shallow branching | HP 03 sec 3 |
| 3.6 | Never C E = E C (E = edges of C in outer triangles), diameter 3 | HAND-U, not useful for pruning | HP 03 sec 1 |
| 3.7 | If S is a connected "18-cycle of axes" ladder (or its twist), no column set exists (quadratic-form contradiction) | COMP-U exact inequality, re-checkable; CONDITIONAL | HP 03 sec 3 |
| 3.8 | 1.4 (no grid minus an edge) applies to any 9 vertices touching W | ELEM, SAFE | CD STATE.md |
| 3.9 | Outer vertex outside any rook grid R meets R exactly once; applies to grids found during outer search | ELEM, SAFE | WP 173 |
| 3.10 | No induced H(3,3) (27 vertices); also not H(3,3) minus 3 vertices | first: HAND-U short, SAFE; second: not verified (drkang7, not local) | HP 06 sec 4; MASTER_SYNTHESIS / HANDOFF table |

#### 4. Global counts and spectral tests

Identities [ELEM, SAFE]: 231 triangles; n2 + 3P = 4,158; n2(T) = 3(12 - q(T)); sum_T q(T) = 2P; 3 | n2; 3P = 2,079 - S0 + U + 9g (S0 = squares on no prism, U = 2-prism squares outside grids; HP 00); induced 6-cycles = 213,444 - 3P; grids share at most a triangle; each grid holds 6 prisms and no prism lies in two grids, so 6g <= P. (WP 166-171, 475; HP 00, 07.)

Upper and lower bounds (usable mainly late, when many triangles are known):

| Quantity | Bound | Source | Status |
|---|---|---|---|
| g | <= 231 | Ibrahim et al. 2025 | PR |
| g | <= 120 | CD grid_intersections.md | HAND-U + 2^21 enumeration |
| g | <= 108 | WP 142 (uses 1.13) | CERT, CONDITIONAL |
| g | <= 107 | drkang7 (not local) | not checked |
| g | <= 102, 98, 97 | AB notes 2, 5, 8 | COMP-U (102 not replayed end to end) |
| g | <= 64 | Zhang, only as cited in HG3 sec 1.1 | not found locally |
| g | <= 33 at F7 rank 36 only | HG Paper 2 (cited in HG3) | rank-conditional |
| P | <= 1,100 (n2 >= 858) | Rannou | LEAN (repo not local) |
| P | <= 990 | CD | HAND-U |
| P | <= 981 (n2 >= 1,215) | WP 147, 475 | CERT, CONDITIONAL |
| P | <= 852 (n2 >= 1,602) | AB note 7, HP 07, Zhang | CERT-style finite check of 283 patterns; re-checkable in minutes; unrefereed |
| P | <= 851 / 850 | Zhang / HP 07 | COMP-U |
| P | <= 792 at F7 rank 36 only | HG3 | rank-conditional |
| n2 | > 0 (some disjoint triangle pair has exactly 2 edges) | Makhnev | PR |
| e_p | <= 15 (CD), <= 14 (drkang7), <= 13 (WP, equality only with complement C4 v C4) | | HAND-U / CERT |
| triangles with d<=2 / d<=3 | >= 33 / >= 110 | WP 146 | CERT, CONDITIONAL |

Spectral, lattice and modular tests on any fully-decided induced subgraph U:

| # | Statement | Status / use |
|---|---|---|
| 4.1 | 27I - 9A_U + J >= 0 with rank <= 44; 44I + 11A_U - 2J >= 0 with rank <= 54 | ELEM, SAFE |
| 4.2 | For size(U) = 44, det(27I - 9A + J)[U] is a perfect square (0 allowed). Restated by Wu-Peng style square-class tests at rank 42..44 | HAND-U (CD/research/eigenlattices/square_certificate.md, from Djematene's determinant theorem). Short proof, re-check then SAFE |
| 4.3 | F7 rank of (27I - 9A + J)[U] <= r <= 42, r even (upper bound 42: LEAN by Machuca; genus proof by Djematene) | LEAN (global bound), SAFE; cheap modular test once size(U) > 42 |
| 4.4 | Any A-invariant patch subspace of dim w orthogonal to 1 with trace tau has tau + 4w = 0 mod 7 | ELEM, SAFE; yield unknown |
| 4.5 | Hoffman: independence number <= 22. Clique number 3. No K4, no diamond, no K_{2,3} | ELEM / PR |
| 4.6 | F7 rank r of I+2A-J: r <= 32 excluded (three teams; CD Lean checks only the arithmetic); r = 34 (HP 05), 36 (ibenarb; Beckmann v0.1) claimed excluded; remaining {38,40,42} or conservatively {34..42} | unrefereed. LOTTERY / not for layer pruning (lower bounds bind only on the full graph) |
| 4.7 | rank_F3 of point-triangle incidence >= 90 | COMP-U, not useful locally |
| 4.8 | Short -4 eigenvectors: norm >= 14; norm-14 count a <= 792, norm-16 b <= 18,708 (CD cube_shells.md); e_p=13 forces two orthogonal norm-28 {-1,0,1} eigenvectors | global, near-end only |
| 4.9 | Every graph has a rooted 14-coclique at every root (CD) and a rooted 15-coclique (7 nbrs + 8 distance-2) at >= 46 roots (HP 08). Gives an alternative vertex-rooted decomposition | HAND-U / COMP-U |
| 4.10 | 36 <= size(even set) <= 60; at most 28 even sets of size 36 | HAND-U, not useful |
| 4.11 | No Seidel switching of a 99-set of any srg(243,22,1,2) gives the graph; common induced subgraph with any srg(243) has <= 72 vertices | ELEM-style proofs, only rules out construction routes. WP 418; HP 06 |

#### 5. Root-choice theorems

| # | Statement | Status |
|---|---|---|
| 5.1 | >= 7 roots with d <= 2 and q <= 10 (>= 16 if two transverse triangles meet; if exactly 7, >= 32 disjoint low-d transverse triangles exist) | HAND-U plus 2^21 check, independent of 1.13. WP 154-156 |
| 5.2 | >= 33 roots with d <= 2; >= 110 with d <= 3 | CERT, uses 1.13. WP 146 |
| 5.3 | Joint: >= 28 (d<=3, q<=9); >= 79 (d<=3, q<=10); >= 23 / 55 / 132 with q <= 8 / 9 / 10 | CERT, uses 1.13. WP 148, 489-493 |
| 5.4 | DERIVED HERE: pick the root with MINIMUM q. Then q_min <= floor(2 Pmax / 231): <= 9 with the Lean bound P<=1,100; <= 8 with P<=990 or 981; <= 7 with P<=852. And d <= floor(q/2) <= 4 comes free | ELEM from the P bound. SAFE to the strength of that bound. So q = 9, 10, 12 layers need not be searched once P <= 981 is replayed |
| 5.5 | With a min-q root (value q0), every triangle T' of the completed graph has q(T') >= q0, i.e. at most 3(12 - q0) two-edge partners. Weak at q0 = 0 | ELEM, SAFE |
| 5.6 | Alternative: pick the root with MAXIMUM q. Every other triangle has q(T') <= q0. Stratum q0 = 0 is then "prism-free outer search"; low-q strata get very strong pruning. All q values must be searched | ELEM, SAFE. Choose 5.5 or 5.6 per run, not both |
| 5.7 | Same trick works for (d, q) lexicographic order, or any triangle invariant; only one extremal choice can be used | ELEM |

Effect on size: transverse-count of a random layer is small, so dropping q >= 9 removes under 0.1% of layers (d<=2 counts at q=9,10 are about 69,000 of 1.4e11). Root choice helps through the constraint on other triangles (5.5, 5.6), not by shrinking the census. P = 0 is not excluded, so q = 0 layers must be covered.

#### 6. Automorphisms

| # | Statement | Status |
|---|---|---|
| 6.1 | Published work leaves Aut in {1, C2, C3}: orders 11, 13 (Wilbrink, Behbahani-Lam), 7 (Behbahani-Lam), 6 and 9 (Crnkovic-Maksimovic) excluded; see also Cesarz-Woldar | PR (computer assisted) |
| 6.2 | Order 3 excluded (Djematene preuve_c3.tex; Machuca Lean 4, 0 sorry) | LEAN, unrefereed. Wu-Peng (10 Dec) still call it open (they missed it) |
| 6.3 | Order 2: all profiles with >= 3 fixed points excluded (LRAT / Lean / hand); only (0,7,0), one fixed point swapping all seven blades, was open; four unrefereed computations report 0 solutions; no end-to-end certificate (mizopl 1,199 of 3,580 orbits LRAT) | COMP-U |
| 6.4 | Conclusion: a graph is asymmetric, or has the (0,7,0) involution. Search must not assume symmetry of the graph. Symmetry breaking with automorphisms of the LAYER (scaffold) is valid; requiring them to survive on the graph is not (YL STRUCTURE.md, automorphism section) | |
| 6.5 | Local: no order-3 root rotation on any of the 13 four-prism layers | COMP-U, irrelevant if 6.2 |

#### 7. Things NOT forced (do not prune on these)

- P = 0 is not excluded (n2 = 4,158 allowed); no prism, no rook grid is known to be forced. Almost every known lemma is a floor satisfied by (P=0, g=0, r=42). (HANDOFF sec 2.C)
- A 22-coclique is not forced (HP 08, CD STATE.md).
- No root with q >= 1, d >= 1 is forced. No transverse triangle is forced.
- Even sets, K3xK3, cubes: existence unknown.
- Naked squares: S0 > 0 (S0 >= 18) claimed by HP 07 only, COMP-U with summarized audits; do not rely.
- The 36 x 60 single-permutation factorization (YL wave149) says nothing about other layers.
- Exclusions under construction assumptions only (21 grids at a root, 11 disjoint grids with affine matchings, cyclic designs, Z7 quotient, equitable 33-triples partition without the full-graph scope) must not be used as layer filters. The 33-triple equitable partition exclusion (HP 04) is a genuine global theorem but only forbids that exact structure.
- No parallel square orientation (HP 04): true statement, no search use.

#### 8. Conflicts between sources

| Topic | Values | Comment |
|---|---|---|
| g bound | 231, 126, 120, 108, 107, 104, 102, 98, 97, 64 | successive claims, not contradictions; 64 (Zhang) seen only as a citation in HG3 |
| P bound | 1,150, 1,100, 990, 981, 852, 851, 850 | successive |
| e_p | 15, 14, 13 | successive |
| triangle cap | d<=4 (WP, rank-free). d<=3 at rank 38 (HG3), d<=2 at rank 36 (ibenarb), d<=1 at rank 36 (HG Paper 2) | the last three are rank-conditional |
| highs (d=6) | WP: none. AB: at most 7, "if a triangle is in 6 rooks then g<=96" | AB does not use WP's six-prism exclusion |
| Wu-Peng census | cut row 855,271,339,882 vs after six-prism 855,271,339,881 | consistent |
| Wu-Peng transverse | 155 classes "prior to removing 6-prism", 154 after | consistent |
| HG Paper 2 g(T)=4 orbit split | misstated, corrected in HG3 Remark 2.2 (2 orbits contain grid-minus-edge, 13 do not) | shows errors occur in these sources |
| order 3 and order 2 | excluded (Djematene, Machuca, others) vs open (WP, mizopl for one profile) | see 6 |
| F7 rank frontier | {38,40,42} vs {36..42} vs {34..42} | depends on trusting HP 05 and ibenarb/Beckmann |
| r=34 | excluded (HP) vs open (CD, AB) | |
| Solver reports | YL had at least four false floating "infeasible" results (w23, w44, w124/126, w146) | any kill must be exact |

#### 9. Ten facts likely to prune the most (my ranking, not measured)

1. 2.1 exact cover B B^T = M with many zero entries: defines Stage 1 and kills most candidate columns by pairs.
2. 2.6 / 2.7 PSD tests on 40 and 41 vertices: exact, cheap after one inverse, filters single columns and fixes outer adjacencies.
3. 2.8 rank saturation at 44: once rank 44 is reached (at least 5 independent columns beyond the 39) every later column and adjacency is forced or contradicted.
4. 2.2 + 2.3 column induces a matching, mu cap, each non-transverse edge in exactly one column: cuts the 216,000 candidates and gives a natural branching order.
5. 3.2 linear equations B Wm = 2J - (S+I)B: 2,160 equations on 1,770 unknowns once B is known.
6. 1.9 / 1.7 perfect-code condition for prism components and split layers: divides column space by a large factor (only for d >= 1 or disconnected S).
7. 2.4 / 3.1 W has exactly 32 - q triangles with per-vertex count e_y + 1: strong outer-graph propagation.
8. 4.2 square-determinant and 4.3 F7-rank tests on 44-sets: independent of PSD, kill roughly the non-square majority of surviving 44-vertex prefixes (to be measured; verify 4.2 first).
9. 5.5 / 5.6 extremal-root constraints: global bound on two-edge partners or prisms in the outer search, strong in the low-q max-root strata.
10. 1.3 + 1.5 + 1.8 layer screens: proven to remove 23.9% of named layers before any search (small compared with the rest, but free).

#### Open checks before a proof can lean on these

- Re-prove or replay: 4.2 (square determinant), the P bound used in 5.4, 1.8 (needs the norm-14 structure lemma).
- Positive control: run every filter on srg(243,22,1,2) analogues (constants change: branch size 20, outer size 180, D and E matrices differ); 1.13, 4.x numeric constants are specific to 99.

## N25. WUPENG_PIPELINE.md

Original file: `notes/exhaustive_2026-12-23/WUPENG_PIPELINE.md`. How Wu and Peng's layer census and column code work, read as text, with our re-derivations.

### Wu-Peng inner-layer and outer-column pipeline, as implemented

Read 23 Dec 2026 from the read-only clone `math/conway99/repos/wupeng-symmetry-free` (paper tex dated 5 Dec 2026).
Code was read as text only; nothing from the repo was built or run. Paths below are relative to that clone
(`tex` = `conway99-symmetry-free-exclusions.tex`). Own checks: scripts in
`<scratchpad>/` (`wp_checks.py`, `labelled_rates.py`, `sample_screens.py`).

#### 0. Conventions in their code

- Branch vertices: A = 0..11, B = 12..23, C = 24..35 (add 3 in 39-vertex graphs, where roots are 0,1,2).
  Edges: a_i a_{a(i)}, b_i b_{b(i)}, c_i c_{c(i)}, a_i b_i, a_i c_i, b_i c_{s(i)} (`low-prism/shells.hpp:20-33`,
  `low-prism/layer_verify.cpp:13-17`). `n[v][t]` = the neighbour of v in branch t (own branch gives the mate).
- Transverse triangles = fixed points of s, so q(T) = fix(s); a prism component = {i,j} with a(i)=b(i)=c(i)=j and
  s(i)=i, s(j)=j (`low-prism/roots.py:28-30`).

#### 1. Encoding, named vs unnamed, counting vs listing

- Labelling (tex:504): V_A labelled 1..12 arbitrarily; V_B and V_C labels are pulled back so that the A-B and A-C cross
  matchings are the identity. Then a, b, c are fixed-point-free involutions (mates) and s is the B-C bijection.
  The only freedom left is one g in S12 acting by simultaneous conjugation, so named isomorphism classes
  (roots A, B, C distinguishable) = S12-orbits on (a,b,c,s). This equals colour/port-preserving isomorphism of the
  36-vertex structure.
- Base classes (a,b,c) up to conjugation: `triangle/cores.py:63-86`. a = (01)(23)..., b fixed by the cycle type of
  <a,b> (alternating cycles, a partition of 6, `pair_and_group` 36-60), c = orbit representatives under generators
  of the common centraliser of (a,b) (rotation by 2, reflection, swapping equal cycles). 3,580 bases at width 12
  (1, 5, 16, 86, 448 at widths 2..10, used only for checks). The bases are exactly the named transverse classes.
- Named census: for each base, orbits of s under C = Cent(a,b,c) by Burnside.
  `continuation/general_census.cpp`: `autos()` 210-223 enumerates every g in C by propagation; `record()` 122-209
  counts s fixed by g: s commutes with g, so s is assigned on g-orbits of b-pairs {i, b(i)} (blocks, 131-170) and
  the blocks are combined by a DP over the image bitmask (`count()` 106-121). Output per base (231): |C|,
  classes, classes after quota, after rook, raw labelled counts for g = id, classes after cuts.
  The headline cut row uses `continuation/complete_cuts.cpp` / `complete_cuts_wide.cpp` (section 2c).
- Unnamed: S3 on root names by Burnside, unnamed = (named + 3 Fix(transposition) + 2 Fix(3-cycle)) / 6
  (`continuation/verify_unnamed_general.py:57`). A root transposition maps (a,b,c,s) to a layer with g s g^-1 = s^-1
  type conditions (`root_reflections.py`, counted by `reflected_core_census.cpp`). Width-12 values
  (`general_unnamed_counts.json`): Fix(transposition) = 43,785,362 / 32,968,665 / 30,070,353 / 29,387,304 and
  Fix(3-cycle) = 12,634 / 10,607 / 10,456 / 10,456 for all / quota / rook / cuts. So unnamed is about named / 6.
- Centraliser sizes: 1,701 of 3,580 bases have |C| = 1 and carry 72.5% of all named classes; 3,134 have |C| <= 4;
  max |C| = 46,080 (base 0).
- COUNT ONLY at width 12. `general_census.cpp`, `complete_cuts*.cpp` never materialise a layer. Lists exist only for:
  (i) q = 12 (the bases); (ii) q = 10, 9, 8: loop over every s with that many fixed points (66, 440, 4,455) times
  3,580 bases, screen with `shells.hpp`, deduplicate with a canonical BFS string in an `unordered_set`
  (`low-prism/q10_catalogue.cpp:9-19`, `layer_census.cpp:13-23`, unnamed via `Shell::key(true)` or nauty in
  `check_layers.py`); (iii) `continuation/direct_balanced.cpp` (widths <= 8 only): a true orderly generator that runs
  over all s and keeps s iff s <=_lex g s g^-1 for every g in C (lines 42-52).
- What a lister at width 12 needs: (1) the 3,580 bases with explicit C (generate them ourselves, cores.py idea);
  (2) per base a DFS over s with the screens applied incrementally; (3) orderly acceptance: s minimal in its
  C-conjugacy orbit (cheap: 72.5% of classes have C = 1, most others |C| <= 4); (4) for unnamed output, also require
  minimality among the 6 root renamings, which needs a canonical form of a named layer: (base id of the renamed
  (a,b,c), then min over its C of the conjugated s). `Shell::code/key` (`shells.hpp:34-52`) is a valid canonical
  form (sorted per-component minimum BFS words; `key(true)` also minimises over the 6 branch orders) and is a good
  independent cross-check, but hash-set deduplication cannot scale to 1e11.

#### 2. In-layer screens as exact tests on (a,b,c,s)

Pass rates (named classes; tex:537-541, sums of the count files checked by me):

| cumulative screen | named | % of all | step kill | unnamed |
|---|---|---|---|---|
| all | 1,124,157,232,810 | 100 | | 187,381,435,694 |
| quota | 885,375,645,131 | 78.759 | 21.241% | 147,579,095,390 |
| + deleted rook graph | 856,305,517,267 | 76.173 | 3.283% | 142,732,624,873 |
| + all balanced 2-edge cuts | 855,271,339,882 | 76.081 | 0.121% | 142,559,920,451 |
| + six-prism | 855,271,339,881 | 76.081 | 1 class | 142,559,920,450 |

By d(T) (tex:551-557): d=0: 854,666,432,778; 1: 604,141,213; 2: 763,772; 3: 2,089; 4: 29 (sum checks).

**2a. Quota** (common neighbours inside T u N(T) at most 1 for adjacent pairs, 2 otherwise). Only two local rules
survive; I re-derived them from all pair types (a_i b_j: [a(i)=j]+[b(i)=j]+[s(j)=i] <= 2; a_i c_j:
[a(i)=j]+[c(i)=j]+[s(i)=j] <= 2; b_i c_j non-adjacent: [i=j]+[s(b(i))=j]+[s(i)=c(j)] <= 2; all other pairs are
automatic). For every r:
- Q1: if a(r) = b(r) or a(r) = c(r), then s(r) != a(r) (`general_census.cpp:101-103`, `complete_cuts.cpp:90`);
- Q2: not (s(r) = c(r) and s(b(r)) = r) (`general_census.cpp:146`, `complete_cuts.cpp:91`).
Direct form: |N_S(u) n N_S(v)| + [same branch] + [u~v] <= 2 over all 630 inner pairs (`shells.hpp:53-56`).
My check: Q1+Q2 agreed with the direct 39-vertex test on 50,324 random layers.

**2b. Deleted rook graph K3xK3 - e.** Two patterns (tex:526):
- tips: s(i) = i and exactly two of [a(i)=b(i)], [a(i)=c(i)], [s(b(i))=c(i)] (all three = a prism, allowed)
  (`general_census.cpp:144-145`, `complete_cuts.cpp:92`);
- doubles: i != j, s(i)=i, s(j)=j, and exactly two of a, b, c map i to j (`general_census.cpp:226-228`,
  inclusion-exclusion 172-182). In `complete_cuts.cpp` doubles are not separate: they are the 2-cut event below
  with v = {i,j}.
Why K3xK3-e is impossible: not by interlacing (I checked: 3I-A+J/9 and 4I+A-2J/11 are both positive definite on it).
The real argument is at tex:447: for h = indicator of the 9 vertices, z = Ph = 3h - Ah + 1 is an integer
(-4)-eigenvector of squared norm 7 h^T P h = 7(27 - 34 + 9) = 14; the two ends of the missing edge get +1 and share
a 0-valued neighbour, contradicting Davis's norm-14 lemma. The "degree check" of tex:526 only shows the 9 vertices
contain T. Direct form: brute-force search in the 39-vertex graph from a degree-4 corner (`shells.hpp:58-80`);
it agreed with tips+doubles on my 50,324 samples (weak test: few fixed points under uniform s).

**2c. Balanced 2-edge cuts** (Theorem 5.1, tex:506-522). W balanced (t per branch), d = 2 forces t even and both cut
edges in one of the 6 matchings; the two W-side ends (and the two outside ends) must be non-adjacent with no common
neighbour in T u N(T) of z-value 0 (z = 0 on T and on inner vertices not touching the cut). Complete list of failing
cuts in index form (`complete_cuts.cpp` catalogue 35-65; I re-derived it):
- E1 (cut in a mate matching): v an even index set whose mate edges cross exactly twice; forbid s(v) = v (line 46;
  the ends share a root).
- E2 (cut in the B-C matching): v a union of components of <a,b,c>; forbid s(v-i) = v-i with s(i) != i (47-49;
  ends b_i, c_i share a_i). The case with different exit/entry indices always passes.
- E3 (cut in A-B, leg 1; A-C, leg 2 symmetric): X = v closed under a and c, Y = v - r + t closed under b, where r in v,
  b(r) not in v, t not in v, b(t) in v, b(r) != t; forbid s(Y) = X together with s(t) = r (W-ends a_r, b_t share
  c_r) or s(r) = t (outside ends share c_t) (50-62). Normalisation and trivial cases in `add()` 19-34.
Counting: DP over blocks with a bitmask of still-possible events (`complete_cuts.cpp:69-75`, at most 50 events),
`complete_cuts_wide.cpp` for up to 384 events (6 words) with Burnside over conjugacy classes of C (118-131).
Bases have up to 372 events. Earlier partial versions in `general_census.cpp`: index-uniform cuts only (33-49),
`--mixed` E2 per single component (64-98), `--odd` 3-edge-cut "tip" events (50-63, dropped entirely when a base has
more than 8, line 62); totals 855,643,719,124 / 855,520,604,595 / 855,380,267,173. The "3-edge-cut extensions" of
tex:526 are these odd events; their rule is never stated or proved in the paper, but the headline row comes from
`complete_balanced_counts.txt.gz` (2-cuts only), and `complete_cuts.cpp:43-44` claims the odd tests are implied.
Direct form for explicit layers: `shells.hpp:82-115` (fundamental cuts of a spanning tree per S-component).

**2d. Six-prism** removes the single class a = b = c, s = id (d = 6). Proof: S6 duality + signed-bit search + DRAT.

**Labelled targets for a uniform sampler** (exact, from their per-base raw counts weighted by 1/|C|):
quota 0.787905; +tips 0.770552; +doubles 0.762044; +all 2-cuts 0.761125. My independent sampler (1,258,100 uniform
labelled layers, Q1/Q2/tips/doubles written from the paper) gave 0.788316 / 0.770955 / 0.762518, about 1.1 standard
errors high on each (correlated). Agrees; the 0.09% cut step is below sampling resolution.

#### 3. M = B B^T

From A^2 + A = 12I + 2J restricted to N(T): M = 12 I + 2 J - A_S - A_S^2 - J_br, J_br = block-diagonal all-ones
on the 3 branches (same as `low-prism/columns.py:56`, `hex_screen.cpp:20`). Entries: diagonal 10; mates 0 (forces
A_S^2 = 0 there); same branch non-mates 1 - (A_S^2)_uv; cross adjacent 1 - (A_S^2)_uv; cross non-adjacent
2 - (A_S^2)_uv. Row sums 60, row sums into each branch 20 (automatic). General lambda=1, mu=2 form:
(k-2) I + 2J - A_S - A_S^2 - J_br.
Toy checks (`wp_checks.py`): on srg(243,22,1,2) (coset graph of the ternary Golay code, verified lambda=1, mu=2),
for 4 root triangles B B^T equals the formula exactly, off-diagonal entries {0,1,2}, every outer column has 2 per
branch; on srg(9,4,1,2) = K3xK3 the formula gives M = 0 (no outer layer), as it must.
Column rules used by them: 2 per branch; every pair in a column has M >= 1; for every inner x,
|N_S[x] n col| <= 2 (`neighbors.hpp:44`); each S-component C gets |C|/6 of every column (`columns.py:66-70`, from
Theorem 5.1(1)); two columns share <= 2 rows (<= 1 if adjacent), and a shared pair needs M = 2 (`neighbors.hpp:51-61`).

#### 4. Outer columns

- Enumeration (`low-prism/columns.py:55-87`): per branch all pairs with M > 0; all triples of pairs with all cross
  M > 0; codegree <= 2; component balance; then the one-vertex Schur tests for 27I - 9A + J (= 63 E_-4) and
  44I + 11A - 2J (= 77 E_3) on the 40 vertices T u N(T) u {y}: g must lie in the range of the 39x39 block
  (defect = 0) and rho = d(diag + one) - g^T Q g >= 0, with Q = d x inverse on a pivot submatrix
  (`continuation/square_class_completion.py:32-41`). Orbits under Aut of the rooted graph via pynauty.
  Second enumerator `hex_screen.cpp` (pairs x pairs x pairs with precomputed quadratic forms; inputs built by
  `hex_all.py:16-34`). Paper form for s = id: b^T(3I - S + J_C)^-1 b <= (111 + c0)/36, b^T(4I + S)^-1 b <= 138/35
  (tex:566-571).
- Pair test: z^2 <= rho_u rho_v for both projectors, z = bias + e*shift + linear terms (`neighbors.hpp:47-61`).
- Counts: q = 10: 403,094,767 labelled columns over 7,852 roots (mean 51,337 per root), 363,207,284 orbits
  (`results.json`). Transverse: 11,328 to about 33,000 per root (`column_inventory.json`). No root lost all columns.
- Hexagon (q = 10): s a transposition (i j) leaves one 6-cycle a_i b_i c_j a_j b_j c_i with 0 or 1 mate chord
  (`hexagon.py:42-49`). Profiles = feasible multisets of 60 projections: 117 labelled (16 dihedral) without chord,
  6 (3) with. A profile is dead for a root iff some projection w has fewer Schur-valid columns than the profile
  needs (`hex_all.py:41`). 61,263 of 739,752 root-profile pairs die across 6,503 roots; 38 roots keep one profile;
  0 roots excluded. `q10_screen.py`: every pair (u,v) keeps at least 4 column orbits.
- Completion attempts: (a) CP-SAT exact cover of B, `low-prism/incidence_search.py` (60 columns meeting all pair
  quotas, about 579 equations, 11,872 to 18,240 column variables): UNKNOWN for all 5 q = 10 roots tried at the
  default 90 s / 2 threads; the Aut-aggregated orbit-total model is feasible for all 5 (`incidence_controls.json.gz`).
  (b) Transverse: exact rational LP covers exist for all 155 classes (33,182 positive columns), so single-column
  bounds cannot kill them; 155 specified 45-vertex prefixes (two fixed disjoint outer triangles) refuted (97
  missing pairs, 57 integer Farkas, 1 split on class 174), rank 42/43/44 prefixes refuted by Gram square-class
  bounds (`partial_pair_cover.py`, `pair_cover_branch.py`, `rank_ext_replay.py`). (c) `star_search.cpp`: an anchor
  column plus its 8 outer neighbours, DFS with exact negative-vector checks, 200,000-node budget, random order; 14
  specified 48-vertex partial graphs found and then refuted (5 missing common neighbours, 9 Farkas). (a)-(c) refute
  particular prefixes, not roots: no transverse or q = 10 root is excluded. (d) Four-prism: exhaustive only under
  an order-3 symmetry. No runtimes are logged anywhere (README, receipts, json).

#### 5. Uniform sampling

No sampler exists. Usable pieces: `Shell` (`shells.hpp`) screens one explicit (a,b,c,s) (`init`, `quota`, `rook`,
`cuts`, `pieces`); `layer_verify.cpp` re-checks a kill reason independently. Uniform named sampling: draw a, b, c
uniform fixed-point-free involutions and s uniform in S12 (uniform on labelled layers; class-uniform needs weight
|Stab|, negligible here). Compare with the labelled targets of section 2. Use E1-E3 for cuts, not `shells.hpp`
cuts, which only see cuts inside one S-component.

#### 6. Gaps and doubts

1. Width-12 census rows come only from Burnside DP code by the same authors. Independent enumeration exists only at
   widths <= 8 (108 bases, `direct_balanced.cpp` vs `complete_balanced_counts`); narrow vs wide cut programs agree
   only where both run (<= 50 events). My sampling confirms quota/tips/doubles to about 4e-4, not the cut row.
2. Deleted-grid and 2-cut screens both rest on Davis's norm-14 lemma (unrefereed GitHub repo, cited tex:521, 447).
   We must prove it ourselves before pruning with it. Quota needs nothing beyond lambda, mu.
3. `--odd` 3-cut events: rule not in the paper, capped at 8 per base. Do not use unless re-derived.
4. q = 8, 9, 10 strata use `shells.hpp` cuts (per-component), a different test from the census; a balanced W whose
   two cut edges are bridges of two different components is missed. Strata counts are not cross-checked against the
   census restricted to those s.
5. Six-prism rests on heavy computation, but removes one class: do not rely on it.
6. Columns use int64 with a size heuristic and object fallback (`columns.py:43`); two enumerators reportedly agree.
7. Completion results are about specific prefixes (section 4); wording like "screen the strata" overstates them.

#### Recommended design: our layer enumerator and column generator

Layer enumerator (output: unnamed classes passing Q1, Q2, tips, doubles, E1-E3, with d <= 4):
1. Precompute the 3,580 bases ourselves (canonical (a,b,c)), each with C as an explicit list of perms, plus a hash
   from canonical (a,b,c) string to base id. Precompile per base the event list E1-E3 (X, Y masks, optional
   (u, v, sign)), as bitmasks.
2. Per base, DFS over s in b-pair order (s(r), s(b(r))) so Q1, Q2 and tips are decided at each pair; keep a used-image
   mask; doubles checked when the second fixed point appears; each event keeps a counter of undecided positions and
   kills the branch once it is fully satisfied.
3. Orderly acceptance at the leaf: s <=_lex g s g^-1 for all g in C (prefix pruning only when |C| > 4).
4. Unnamed: compute the 6 root renamings, map each to (base id, min over C of conjugated s), keep iff ours is least.
5. Emit a 64-bit id (12-bit base, 48-bit s); stream to the solver, never store; shard by (base, s(0), s(b(0))).
6. Per layer build 36 u64 adjacency masks, components, q, d, M (int8 36x36) once.
7. Validation: reproduce labelled rates 0.787905 / 0.770552 / 0.762044 / 0.761125 by sampling, exact class counts
   for widths <= 8 by brute force, and the 3,580 / 579 transverse counts exactly.
Column generator (per layer):
8. Per branch, legal pairs (M > 0, not mates): <= 66 each, with closed-neighbourhood masks and Schur contributions.
9. Columns = (pA, pB, pC) with cross-compatibility bit tables, triple codegree via mask AND, component balance via
   per-component counts, then the two exact integer Schur tests (range equations as integer linear forms, rho >= 0).
   Expect 1e4 to 6e4 columns.
10. Index columns by inner pair (u,v) with M_uv > 0 and by inner vertex; precompute pairwise conflicts (shared > 2,
    shared pair with M < 2) lazily.
11. Stage 1 exact cover with multiplicities: branch on the pair with the least slack (live columns versus residual
    M_uv); propagate residual pair and vertex capacities (vertex needs 10, total 60); cheap counting bounds first,
    then the 2x2 Schur pair test, LP or rank checks only deep in the tree. CP-SAT stalled at 90 s on 5 q = 10 roots,
    so a custom propagator plus learned nogoods is needed; break Aut(layer) by a lex rule on the first column.
12. Every kill writes a reason (pair, event, Schur vector) that the slow reference checker can replay.

## N26. STRUCTURE_NOTES.md

Original file: `notes/exhaustive_2026-12-23/STRUCTURE_NOTES.md`. Structural notes on a layer. Item 11 corrects item 2.

### Structural notes (coordinator), 23 Dec 2026

1. Outer graph spectrum fixed by the layer: {8, 3^18, (-4)^(7+c0)} + {-1-sigma}. Moment identities automatic.
2. Residual geometry: rank G_L = 36 (root dependencies), -4 residual dim 8 = E_W(-4), 3-side dim 18 = E_W(3).
   Columns' Schur slack rho: median about 5.5, max about 13.7, none zero on 3 layers. Pair test: 74% compatible,
   adjacency forced in about 78% of compatible pairs (pairs.py).
3. Lattice Lambda_T (integer -4 eigenvectors of A vanishing on L): rank 8, det = det(M) det(K_sat), det(M) = 9 * 7^r.
   det(N_L) about 7^-23.2 on 8 random layers. Hermite (gamma_8 = 2, min 14) needs det >= 7^8: slack about 7^3.9 at
   r = 34 and more at higher r. No kill. (First run used det(M) = 9 * 7^(44-r) by mistake and "killed" every layer;
   impossible since an integral rank-8 lattice has det >= 1, which exposed the error.)
   Integrality of det(Lambda_T) reduces to v3, v7 conditions on a principal 36x36 minor of G_L that hold automatically.
4. Extension tree (knuth99.py with ext_core.py; positive control replay243.py PASSED on bvls243 and twin243, 2 roots
   each, 180 steps each, including the exact-rank steps). One random layer (seed 5, q = 0, 118,068 columns):
   probes die at depth 6 to 8; estimated 1e19 nodes (fixed pair order), 1e20 (dynamic most-constrained order).
   The first 8 outer vertices are nearly free, then the rank-8 residual condition kills almost everything.
   So: the problem is massively overdetermined after 8 outer vertices, and a vertex-by-vertex search wastes all its
   time on the first 8. The search variable should be the residual frame (or the rank-8 lattice of integer -4
   eigenvectors vanishing on L), or an anchor whose closure already has full -4 rank.
5. Stage 1 as permutations: Phi (A-pairs -> B-pairs), Psi (A-pairs -> C-pairs), 60x60 permutation matrices with
   N_A Phi N_B^T = M_AB, N_A Psi N_C^T = M_AC, N_B Phi^T Psi N_C^T = M_BC, N_X = vertex-pair incidence of the
   cocktail-party graph K12 minus the mate matching. M_AB rows: 1 at the cross neighbour, 2 elsewhere minus one per
   common S-neighbour (three per row), row sum 20.
6. F7: rank_F7(I + 2A - J) on L is 36 (36/40 layers) or 35 (4/40); r <= 42 (Lean) leaves <= 6 or 7 F7 dimensions for
   the 60 outer vertices. So the graph is fixed by the closure plus about 6 to 8 outer vertices, in two independent ways.
7. Consequence: layer-rooted search pays ~1e17 to 1e20 branches per layer to choose those first outer vertices.
   The way ibenarb made rank 36 tractable was a different anchor: a short integer -4 eigenvector (norm 16 field), whose
   types are few and whose closure has high rank at once. Hermite in dimension 44 forces a vector of norm at most about
   6.65 * (9 * 7^r)^(1/44) (about 45 at r = 42, using the crude bound gamma_44 <= 6.65) in the -4 lattice M, and norm >= 14.
   At r >= 38 Healy-Gardner says theta series cannot force norms <= 20, so the shortest field would have norm 22 to ~45.
   Main-idea candidate: anchor on the shortest field (classify field configurations by norm), complete by rank saturation.
   Unknown cost: number of field types at norms 22 to 45. Needs: a sharper bound on min(M) (Cohn-Elkies style LP for
   n = 44) and a count of field types at small norms.
8. The two unknowns for the shortest-field anchor (23 Dec 2026):
   a. Bound on the shortest field. Blichfeldt: gamma_44 <= (2/pi) (23!)^(1/22) = 6.646, so min(M) <= 6.646 (9 * 7^r)^(1/44)
      = 37.5, 41.0, 44.8 at r = 38, 40, 42, i.e. norm <= 36, 40, 44 (M is even). Healy-Gardner's theta LP is stronger
      than any packing bound and already admits no vectors of norm 14 to 20 at r >= 38, so no theta or packing argument
      can force a field of norm <= 20 there. Window for the shortest field: 22 to 36/40/44.
   b. Shapes. field_supports.py counts 4-regular bipartite supports with same-side codegree <= 2 (ibenarb Lemma 2.2,
      valid for norm <= 18): norm 14: 1, norm 16: 5 (both match ibenarb), norm 18: >= 25 (100 s cap). From norm 20 on,
      Lemma 2.2 no longer forces independent shores, and Lemma 2.1 ({0,1,-1} entries) only holds up to norm 24.
      The real cost is completing each shape: ibenarb's norm-16 case needed 7.46e9 labelled 35-vertex cores
      (about 36 core-hours) from 5 shapes. Norms 22 and up: supports on 22 to 44 vertices with edges allowed inside
      shores; a configuration-model estimate gives about 1e6 support types at norm 22 before completion.
   Verdict: the shortest-field anchor is feasible only up to about norm 18 to 20, exactly the range Healy-Gardner shows
   need not contain any field at r >= 38. Dead for r >= 38 unless someone proves a short field is forced.
9. Rank-conditioned trees (fixed zero diagonal of Q; mod-p test passes the 243 control at true F3 ranks 67, 86; H-side float
   tests turned off after a false kill in the control). Layer seed 5, 12 probes each:
   r = 38: ~1e9.8 nodes (die at depth 4-5); r = 40: ~1e14.3 (depth 5-7); r = 42: ~1e17.8 (depth 6-7).
   Total over 1.4e11 layers is still far out of reach at every r, but a single-layer decider at r = 38 is plausible in C.
   Note: layers with rank_F7(Q_L) > r are impossible for that r; at r = 34 typical layers (rank 36) are excluded.
10. Why the r <= 38 cap works, and why it does not compress further (r38_exact.py, layer seed 5):
    ker(Q_L) mod 7 is exactly the three root vectors 4e_R + sum_{x in N(R)} e_x. Every outer column has two neighbours per
    branch, so q_c . k_R = -4 - 2 + (2 - 10) = -14 = 0 mod 7: ALL columns lie in col(Q_L) (1 distinct image over 130,264
    columns). So the rank never jumps by 2; it grows by 1 only when q^T K q != 0 (uniform over F7, 1/7 each value).
    At r = 38 the rank saturates after two such outer vertices; afterwards each candidate passes a 1/7 quadratic test and
    each pair must take a forced value +-1 mod 7 (2/7). Structure: Q_OO = Q_OL K Q_LO + R with R of rank <= r - 36
    (2, 4, 6 for r = 38, 40, 42): each outer vertex carries (column, point on a conic in F7^(r-36)).
    First saturated state on seed 5: 52,709 survivors, not the ~600 I had guessed. So per-layer trees stay ~1e8 to 1e10 at
    r = 38 (matching sprint 005 and the other agent), and the 1.4e11-layer census stays out of reach.

11. Correction (23 Dec, from the fact-check of the handoff document): item 2 holds for connected S only. In general rank G_L = 37 - c0
    (c0 = components of S), residual dimension 7 + c0, sum of rho = 63 (7 + c0); rank H_L = 36 always. Checked on the 30 benchmark
    layers: 24 connected (rank 36), 6 with two components (rank 35). F7 rank of Q_L there: 36 on 20 layers, 35 on 10 (all 6
    disconnected ones and r02, r08, r09, q02). Item 10's column-space argument is for F7 rank 36.

## N27. DECIDER_LOOP_RULES.md

Original file: `notes/exhaustive_2026-12-23/DECIDER_LOOP_RULES.md`. Rules of the layer-decider loop.

### Layer-decider autoresearch: rules (23 Dec 2026)

Goal: a program that DECIDES inner layers of srg(99,14,1,2) (decides whether the 39-vertex root closure T + N(T)
extends to a full graph), as fast as possible, with checkable evidence. Background: ../PLAN.md, ../PILOT_RESULTS.md,
../knowledge/FACTS.md, ../knowledge/WUPENG_PIPELINE.md, ../pilot/ (identities.py, stage1_cpsat.py).

#### 1. Harness (build first, then freeze with chmod -R a-w harness/)
- harness/bench.json: 30 named layers (a,b,c,s) from a seeded sampler, each passing the exact quota rule (M >= 0):
  20 plain random, 4 with q >= 4, 3 with d >= 1, 3 with S disconnected (if found within the sampler budget). Seed recorded.
- harness/check.py (exact integers only): (a) layer validity; (b) a claimed stage-1 solution B (36x60) satisfies
  B B^T = M, two 1s per branch per column, the triple rule, column sums; (c) a claimed full completion is an
  srg(99,14,1,2) (then STOP EVERYTHING, write STOP, report); (d) certificate checkers as they are added
  (integer PSD witness b with b^T(27I-9A_H+J)b < 0 or b^T(44I+11A_H-2J)b < 0 on a fully specified partial graph;
  exact Farkas vectors for a frozen LP; others only after review).
- harness/positive_control: run every solver variant, parametrised by k, on layers of the known srg(243,22,1,2)
  graphs in ../../repos/amazing-source-srg/results/srg243_family/ with part of the true B given; it must recover a
  valid completion of the rest. A variant that fails the positive control scores 0.
- Pilot equations already verified on three 243 graphs (pilot/identities.py).

#### 2. Score
- Per sprint, evaluate the variant on a fixed subset (sprint chooses; report which) or all 30 layers, with a per-layer
  CPU cap of 60 s, at most 3 processes.
- decided_verified: layers with a SAT result checked by check.py, or an UNSAT result carrying a certificate checked by
  check.py. decided_crossval: UNSAT reached independently by two different lines (different engines), no certificate.
  Report both; the primary score is decided_verified + 0.5 * decided_crossval, ties broken by CPU time.
- Stage-1-only results (B found or proved impossible) are reported separately; they do not decide a layer.
- Never trust floating-point infeasibility: any kill must be exact or carry an exact witness.

#### 3. Lines (keep diversity)
Maintain 4 lines under lines/<name>/ with their own best code: exactcover (Knuth Algorithm M style, multiplicities),
sat (CNF + cardinality, pysat), cpsat (CP-SAT with custom cuts), extend (vertex-by-vertex outer extension with
ibenarb-style PSD/rank pruning and integer witnesses). Each sprint works on ONE line:
- pick the line by UCB over recent score gains with a novelty bonus;
- every 4th sprint is a crossover sprint: port the best pruning idea from the leading line into another line;
- every 5th sprint is a wildcard: take the top unused item from IDEAS_INBOX.md (written by the coordinator) or an
  unused fact from FACTS.md, and implement it in the line where it fits best;
- if a line has not improved in 4 of its sprints, restart it from a fresh design (keep the old code in its history).

#### 4. Where things go
sprints/sprint_NNN_<line>_<slug>/{README.md, code/, runs/, RESULT.md}; lines/<line>/ holds the current best of each
line; LEDGER.tsv one row per sprint: sprint line kind hypothesis wall_min decided_verified decided_crossval
stage1_results cpu_s notes; STATE.md kept current so a fresh agent can continue.

#### 5. Compute (strict)
- At most 3 processes at once, each via <memcap.sh> 2 -- <cmd>.
- Sprints at most 15 minutes wall; check `uptime` first and wait if the 1-minute load is above 8.
- Python: python3 -I (numpy, scipy, sympy, networkx, pysat, ortools).
  C/C++: cc/c++ -O3 -march=native. No network, no installs, no third-party code (reading papers/repos as text is fine).
- Record PIDs; make sure all exit at sprint end. Stop if STOP exists. Total wall budget 3 hours from the first sprint.

#### 6. Honesty
Numbers only from runs. Say plainly when nothing was decided. No em dashes in files. Never post or push anything.

## N28. DECIDER_LOOP_STATE.md

Original file: `notes/exhaustive_2026-12-23/DECIDER_LOOP_STATE.md`. State and findings of the layer-decider loop when it was stopped.

### Autoresearch state (layer decider for srg(99,14,1,2))

Read RULES.md, harness/README.md, this file and LEDGER.tsv first. STOP file present (set by the coordinator at
Siddhartha's request, about 15:21 IST 23 Dec 2026); the loop stopped after sprint 005. Remove STOP to resume.

#### Clock
- Harness frozen 14:41 IST (sha256 of harness files: scratchpad ar/harness_sha.txt; check.py 78b88631...).
- Baselines seeded 14:54. Sprint clock started 15:00:53; stopped after sprint 005 (about 25 minutes of the 3 h used).

#### Lines (current best code in lines/<line>/; shared front end lines/common/lay.py)
| line | current best | positive control | decided_verified | decided_crossval | best Knuth log10 tree (r01) |
|---|---|---|---|---|---|
| cpsat | pilot model (column vars), solve.py | PASS (12, 24, 60) | 0 | 0 | n/a (UNKNOWN on 6/6 at 60 s) |
| sat | channeled CNF (X columns + Z pair projections), CaDiCaL 1.9.5, solve.py | PASS | 0 | 0 | cube estimate >= 1e16.5 s |
| exactcover | xcp.c + solve_xcp.py (stage 1 + Z filter + G pair conflicts), probes | PASS | 0 | 0 | 19.3 (none: 21.75) |
| extend | solve.py (columns + adjacency, conditional Cauchy-Schwarz on G and H, probes) | PASS (full srg243 completions) | 0 | 0 | 13.8; with F7 cap 42: 13.0, 40: 11.1, 38: 7.9 |
Sprint 005 F7 code lives in sprints/sprint_005_extend_f7cap/code/solve.py (args LAYER OUT CAP [probes] [rcap]).
Nothing was decided on any layer by any line (all UNKNOWN). No UNSAT claims were made.

#### Findings
1. rank G_L = rank H_L = 36 on typical layers (35 for G on d01, x01). Kernel: 4e_x + sum_{y~x} e_y (G) and
   -3e_x + sum_{y~x} e_y (H) for each root x. Residual dims 8 (G) and 18 (H), not 5 and 15.
2. W cancels in Z(B) = R_G/63 + R_H/77 (since -9/63 + 11/77 = 0); R_G/63 and R_H/77 are orthogonal projectors with
   product 0, so Z(B) is a rank-26 projector (checked exactly on true 243 layers: rank 122 = 50 + 72). BUT it is
   automatic for every B with B B^T = M: Z_F = I - Phi Phi^T, T = Phi^T Phi = Pi - Phi_L^T Phi_L and
   Phi_L Phi_L^T = J/99 + G_L/63 + H_L/77 = I_39. Only a redundant cut (about 0.5 orders on the stage-1 tree).
   So every W-free spectral condition is implied by stage 1; extra power must come from W.
3. Knuth tree estimates (log10 nodes, geometric mean over probes) on r01 r02 r03 q01 d01 x01:
   stage-1 exact cover 21.6 to 24.1; + G pair conflicts and Z 19.3 to 23.6; column-plus-adjacency (extend) 13.8 to
   18.7; extend with F7 rank cap 38: 7.9 on r01 (see sprint 005 RESULT for all layers).
4. CDCL on stage 1 (cube and conquer, sprint 003): depth-6 cubes all time out at 5 s; estimated cost >= 1e15 s per
   layer. Stage 1 alone is not the place to look.
5. Heuristic count: expected number of stage-1 solutions on a random layer is about 1e-26, so stage 1 is almost
   surely infeasible, but proving it is the expensive part.
6. Exact Schur denominators: G side about 2^41 (int64 forms, int128 products exact), H side about 2^61 (needs
   big integers; the coordinator also saw float false kills on the H side for one 243 layer).
7. The positive-control instances are easy (26 to 957 candidates); they test correctness, not difficulty.

#### Harness issues
- None found in check.py. Known limitation: the tree certificate format has no adjacency-free leaf, and the F7 rank
  test is not a certificate type; deciding with either would need a harness_v2 with a reviewed checker.
- runner.py measures CPU through wait4 of the memcap tree (includes memcap's ps/pgrep polling, a few tenths of a s).

#### Next (if resumed)
- Port extend to C with exact G-side integer tests, an F7-live filter over ALL live candidates (not only the MRV
  pair's), and choose the branching pair by number of placements. Target: decide r01 conditioned on F7 rank 38
  (estimate 1e7.9 nodes before the live filter).
- Add certificate leaves for the F7 rank (det mod 7 nonzero of a (cap+1)-minor) in harness_v2, with review.
- For r = 40 and 42 the tree is still 1e11 to 1e13 per layer; needs a global argument, not more DFS.

## N29. DECIDER_LOOP_LEDGER.tsv

Original file: `notes/exhaustive_2026-12-23/DECIDER_LOOP_LEDGER.tsv`. Ledger of the five decider sprints.

````text
sprint	line	kind	hypothesis	wall_min	decided_verified	decided_crossval	stage1_results	cpu_s	notes
001	exactcover	normal	adjacency-free projector Z(B) filter cuts the stage-1 tree	9	0	0	0	150	Z automatic given BBt=M (redundant cut); Knuth log10 tree 21.0-23.7 vs 21.6-24.1 without; 3.7x slower nodes; est time unchanged ~1e18 s
002	extend	normal	W-dependent geometry (G rank 8, H rank 18) shrinks the joint tree vs stage 1	7	0	0	0	158	Knuth log10 tree extend 13.8-18.7 vs exact cover 21.6-24.1 (5-8 orders smaller); ~80 ms/node in Python
003	sat	normal	CDCL (cube-and-conquer) beats DFS on stage 1	6	0	0	0	420	cube estimate >= 1e15.3-1e17.1 s at depth 6 (all cubes time out 5 s), >= 1e19.5-1e23.6 at depth 9; no better than DFS
004	exactcover	crossover	port extend 2-vertex G test as adjacency-free column-pair conflicts into C exact cover	6	0	0	0	420	Knuth log10 r01 19.3 (pair+Z) vs 21.75; d01/x01 ~no gain; extend still 5-8 orders better; ~1.2k nodes/s; promoted xcp
005	extend	wildcard	inbox 0000: F7 rank cap on Q=I+2A-J (42 safe; 40, 38 conditional) shrinks the joint tree	9	0	0	0	420	Knuth log10: cap42 13.0-16.8 (vs 13.8-18.7), cap40 11.1 (r01), cap38 7.9-10.3; probes die at depth 4-5 at cap 38; pc PASS cap off; stopped after this sprint (STOP)
````

## N30. DECIDER_LOOP_IDEAS_INBOX.md

Original file: `notes/exhaustive_2026-12-23/DECIDER_LOOP_IDEAS_INBOX.md`. Ideas passed from the structural analysis to the loop, newest first.

### Ideas from the coordinator (newest first). Wildcard sprints take the top unused item and mark it USED.

0000. [USED sprint 005, extend line] RANK-CONDITIONED TREES (coordinator, ../structure/knuth99.py + ext_core.py with a mod-7 rank cap; the mod-p test passes
      the 243 control at the true F3 ranks 67 and 86). Q = I + 2A - J has ZERO diagonal (an earlier inbox note used 1 on the
      diagonal; the F7 rank of Q_L is still 36 on 36/40 layers, 35 on 4/40). Same random layer, capping rank_F7 on
      L + placed outer vertices at r: r = 38: tree ~1e9.8 nodes, probes die at depth 4 to 5; r = 40: ~1e14.3; r = 42: ~1e17.8.
      A decider conditioned on r = 38 is within reach per layer (about 1e10 nodes); r = 42 is not. Also: the H-side float
      range test gave false kills on one 243 layer (denominators ~2^61); use exact arithmetic or leave it off.

000. F7 rank lever (coordinator, ../structure/f7rank.py): rank over F7 of Q = I + 2A - J on the 39-vertex closure is 36
     on 36 of 40 random layers (35 on 4). r <= 42 is Lean-checked (FACTS 4.3), so the outer vertices add at most 6 (or 7)
     dimensions mod 7: once rank 42 is reached every further outer vertex's row must lie in the span mod 7 (cheap exact
     test, safe for pruning). Like the real rank-8 condition it acts only after about 6 outer vertices, so it shrinks
     the tree's tail, not its width at depth 6.

00. MEASUREMENT (coordinator, ../structure/knuth99.py, tests in ../structure/ext_core.py that PASS a positive control:
    the true completions of bvls243 and twin243 replayed through them, 0 failing steps out of 720).
    Vertex-by-vertex extension below a random 99 layer with all local tests (cross counts, inner-outer budgets,
    shared-neighbour limits, residual PSD and rank on both sides): every random probe dies at depth 6 to 8, right when
    the 8-dimensional -4 residual space fills, but the tree is about 1e19 nodes (fixed order) or 1e20 (most-constrained
    first) per layer. So a plain DFS "extend" line cannot decide a layer in 60 s. Deciding layers needs global
    reasoning: relaxations with integer cuts over the whole column set, or algebra on the residual frame. Main
    rejection causes in the tree: inner-outer budgets (io-new, io-old), cross-branch counts, -4 PSD.

0. CORRECTION and measurements for item 1 (coordinator, numeric survey in ../structure/):
   rank(G_L) = 36, not 39: each root vertex gives the dependency 4 P e_A + sum_{x in N(A)} P e_x = 0 inside L.
   So the -4 residual space has dimension 8 (= multiplicity of eigenvalue -4 of the outer graph W when S is
   connected: W's spectrum is fixed by S as {8, 3^18, (-4)^(7+c0)} plus -1-sigma for the other eigenvalues sigma of S),
   and the 3-side residual space has dimension 18. Sum of rho over the 60 outer vertices = 63 * 8 = 504 (automatic).
   Residual vectors r_y satisfy W R = -4 R, i.e. they are sqrt(63) times an orthonormal basis of E_W(-4).
   Pair test on random column pairs: 74% compatible; among compatible pairs adjacency is FORCED in about 78%
   (only 15 to 17% of pairs leave both adjacency choices open). So W is mostly determined by B: search over columns,
   derive adjacencies, and use the rank-8 condition: after 8 independent outer vertices, every further one is fixed by
   (column, adjacency to those 8) and must hit rho(c) exactly.

1. Residual geometry in the -4 eigenspace. Let G = 27I - 9A + J (= 63 P_{-4}, rank 44). For a typical layer the
   39-vertex closure L has rank(G_L) = 39, so the 60 outer vertices' -4 projections, modulo span(L), live in a space of
   dimension 44 - rank(G_L) (usually 5). For an outer vertex with column c let g_c = 1 - 9 b_c on L and
   rho(c) = 28 - g_c^T G_L^{-1} g_c (exact rational, the Schur slack, must be >= 0). For two outer vertices,
   <r, r'> = G_{yy'} - g_c^T G_L^{-1} g_c' with G_{yy'} = -8 if adjacent, 1 if not. The 60x60 residual Gram must be
   PSD of rank exactly 44 - rank(G_L). Consequences to exploit: Cauchy-Schwarz pair test (compatible or forced
   adjacency), columns with rho = 0 are rigid (all their adjacencies forced), any 6 residuals in dimension 5 have
   zero determinant, and once 5 independent outer vertices are placed every further one is fixed by its adjacency to
   those 5 plus its column and must hit rho exactly. Same with H = 44I + 11A - 2J (= 77 P_3, rank 54): residual
   dimension 54 - rank(H_L), usually 15.

## N31. Decider loop: per-sprint results

Per-sprint result files of the decider loop.

#### sprint_000_cpsat_baseline_RESULT.md

##### Sprint 000 (cpsat baseline)
Seeded 14:54 IST. Evaluated on r01 r02 r03 q01 d01 x01 at 60 s CPU, 3 processes: UNKNOWN on 6/6 (runs/sub6.txt). Positive control PASS at levels 12, 24, 60. Harness sha256 (check.py) 78b886314d7342d054cf5a00940a9675c00101cc37b033833df5e5ebda3b1e9b.

#### sprint_000_exactcover_baseline_RESULT.md

##### Sprint 000 (exactcover baseline)
Seeded 14:54 IST. Evaluated on r01 r02 r03 q01 d01 x01 at 60 s CPU, 3 processes: UNKNOWN on 6/6 (runs/sub6.txt). Positive control PASS at levels 12, 24, 60. Harness sha256 (check.py) 78b886314d7342d054cf5a00940a9675c00101cc37b033833df5e5ebda3b1e9b.

#### sprint_000_extend_baseline_RESULT.md

##### Sprint 000 (extend baseline)
Seeded 14:54 IST. Evaluated on r01 r02 r03 q01 d01 x01 at 60 s CPU, 3 processes: UNKNOWN on 6/6 (runs/sub6.txt). Positive control PASS at levels 12, 24, 60. Harness sha256 (check.py) 78b886314d7342d054cf5a00940a9675c00101cc37b033833df5e5ebda3b1e9b.

#### sprint_000_sat_baseline_RESULT.md

##### Sprint 000 (sat baseline)
Seeded 14:54 IST. Evaluated on r01 r02 r03 q01 d01 x01 at 60 s CPU, 3 processes: UNKNOWN on 6/6 (runs/sub6.txt). Positive control PASS at levels 12, 24, 60. Harness sha256 (check.py) 78b886314d7342d054cf5a00940a9675c00101cc37b033833df5e5ebda3b1e9b.

#### sprint_001_exactcover_zfilter_RESULT.md

##### Sprint 001 result
- Theory check: on the true twin243 and gamma3 layers, R_G = 243 x (rank 50 projector), R_H = 81 x (rank 72),
  Z = R_G/243 + R_H/81 is a rank-122 projector to 2e-15. Positive control PASS at levels 12, 24, 60 with the filter on.
- But the condition is AUTOMATIC: Z_F = I - Phi_F Phi_F^T with phi_c = (1/sqrt 99, G_L^{+1/2} g_c/sqrt 63,
  H_L^{+1/2} h_c/sqrt 77); T = Phi_F^T Phi_F is linear in the pair counts, and T = Pi - Phi_L^T Phi_L with
  Phi_L Phi_L^T = J/99 + G_L/63 + H_L/77 = I_39, so T is a rank-34 projector for every B with B B^T = M.
  The filter is only a redundant propagation cut for stage 1.
- Knuth estimates (300 probes, geometric mean of estimates, log10 nodes), Z off -> on:
  r01 21.75 -> 21.09, r02 23.50 -> 22.63, r03 24.14 -> 23.69, q01 22.68 -> 21.95, d01 21.64 -> 21.02, x01 23.62 -> 23.30.
  Random probe paths die at depth about 10 with or without the filter.
- Node rate on r01: 84,480 nodes / 57 s with the filter vs 310,272 without (3.7x slower), so estimated time per layer
  is unchanged (about 1e18 s). DFS 60 s on r01, d01: UNKNOWN.
- Decided: 0 verified, 0 crossval. Not promoted as default (usez kept as an option; probe mode is promoted).

#### sprint_002_extend_probe_RESULT.md

##### Sprint 002 result
Knuth estimate, log10 nodes (geometric mean over 30 probes), extend vs stage-1 exact cover (sprint 001, Z off):
| layer | extend | exact cover | mean probe depth (extend) |
|---|---|---|---|
| r01 | 13.83 | 21.75 | see summary.json |
| r02 | 15.27 | 23.50 | |
| r03 | 16.39 | 24.14 | |
| q01 | 15.98 | 22.68 | |
| d01 | 15.57 | 21.64 | |
| x01 | 18.65 | 23.62 | |
First r01 probe branching: 872, 440, 282, 98, 12, 2, 0 (geometry bites from depth 4).
Python node cost about 80 ms (placements for all MRV candidates), so even 1e14 nodes is far out of reach; the
estimate says the joint search is the right object, and speed plus earlier pruning are what matter.
Decided: 0. Promoted: probe mode into lines/extend/solve.py.

#### sprint_003_sat_cubes_RESULT.md

##### Sprint 003 result (log10 CPU seconds, lower bounds where cubes time out)
| layer | depth 6: cubes timed out | est | depth 9: UNSAT/timeout/dead | est |
|---|---|---|---|---|
| r01 | 11/11 | >= 16.46 | 9/2/1 (UNSAT in 7-90 ms) | >= 19.52 |
| r02 | 10/10 | >= 17.06 | 6/4/0 | >= 23.55 |
| d01 | 10/10 | >= 16.05 | 5/4/1 | >= 20.29 |
| x01 | 10/10 | >= 15.25 | 4/6/0 | >= 21.16 |
CDCL does not change the picture: depth-6 subproblems are out of reach in 5 s and there are about 1e15 to 1e16 of
them. Stage 1 alone costs at least 1e15 CPU seconds per layer with these tools. Decided: 0. Nothing promoted.

#### sprint_004_exactcover_pairgeo_RESULT.md

##### Sprint 004 result
Knuth log10 tree (300 probes, geometric mean): none / Z (s001) / pair / pair+Z / extend (s002)
| layer | none | Z | pair | pair+Z | extend |
|---|---|---|---|---|---|
| r01 | 21.75 | 21.09 | 19.70 | 19.32 | 13.83 |
| r02 | 23.50 | 22.63 | 21.26 | 20.73 | 15.27 |
| r03 | 24.14 | 23.69 | 22.70 | 22.56 | 16.39 |
| q01 | 22.68 | 21.95 | 21.06 | 20.83 | 15.98 |
| d01 | 21.64 | 21.02 | 21.67 | 20.76 | 15.57 |
| x01 | 23.62 | 23.30 | 23.62 | 23.56 | 18.65 |
Node rate with pair+Z: about 1,100 to 1,350 nodes/s (r01 38,912 nodes in 30 s), so estimated time is about
1e16 s on r01. Pair conflicts recover only 1.5 to 2.5 of extend's 5 to 8 orders; the rest needs the adjacency
(rank-8 residual geometry), so the engine to speed up is the joint column-plus-adjacency search.
Decided: 0. Promoted to lines/exactcover as xcp (best stage-1 engine so far by estimate), default usez = 3.

#### sprint_005_extend_f7cap_RESULT.md

##### Sprint 005 result
rank_F7(Q_L) = 36 on r01, r03, q01; 35 on r02, d01, x01.
Knuth log10 tree (geometric mean of 30 probes) and mean probe depth:
| layer | no cap (s002) | r <= 42 (safe) | r <= 40 | r <= 38 |
|---|---|---|---|---|
| r01 | 13.83 | 13.04 (6.5) | 11.13 (5.3) | 7.94 (4.1) |
| r02 | 15.27 | 14.34 (6.6) | not run | 8.36 (4.2) |
| r03 | 16.39 | 15.62 (6.8) | not run | 8.95 (4.4) |
| q01 | 15.98 | 14.63 (6.6) | not run | 8.48 (4.1) |
| d01 | 15.57 | 15.79 (7.3) | not run | 10.33 (4.9) |
| x01 | 18.65 | 16.76 (8.0) | not run | 9.96 (5.2) |
(d01 at r <= 42 is 15.79 vs 15.57 without the cap: within probe noise; the cap cannot enlarge the tree.)
r01 first probe branching: cap 42: 872, 440, 282, 98, 12, 2, 0; cap 40: 872, 440, 282, 98, 1, 0;
cap 38: 872, 440, 48, 1, 0. Coordinator's own engine reported 1e9.8 / 1e14.3 / 1e17.8 for 38 / 40 / 42.
Safe cap 42 gains about 1 order; the conditional cap 38 gives trees of 1e8 to 1e10 nodes, which a C port with an
F7 filter over all live candidates could plausibly decide (Python here costs about 50 to 80 ms per node).
Positive control PASS (levels 12, 24) with the cap off (no regression; the mod-7 test is specific to k = 14 and is
not exercised by the 243 control). Decided: 0 (probe mode only; no UNSAT claims). Not promoted to lines/extend.

## N32. TRIANGLE_SDP_AND_HARMONIC_NOTES.md

Original file: `notes/exhaustive_2026-12-23/TRIANGLE_SDP_AND_HARMONIC_NOTES.md`. Notes on the triangle-code SDP and the harmonic theta run of 23 December.

### Triangle-code SDP and harmonic theta checks (23 Dec 2026)

These are the two "bounded falsification" tests suggested in the agy review. Neither one rules anything out.

#### Setup

w_t = sqrt7 * E_{-4} * 1_t for each of the 231 triangles. The Gram is 4I - Z, where Z = 2A3 + A2 - A0 (A_k marks disjoint pairs with k edges between them). The Gram equals 21 times a rank-44 projection. Entries: 4 on the diagonal, 0 for intersecting pairs, 1-k for disjoint pairs with k edges between them. Each triangle has 18 intersecting, 32-p D0, 144+3p D1, 36-3p D2 and p D3 (prism) partners. At P=0 the vectors form a 3-distance set (cosines 1/4, 0, -1/4) and a spherical 2-design in R^44. It is not "tight".

#### Results

1. 2-point Delsarte, exact (delsarte.py). At P=0 every Gegenbauer sum for k>=3 is about 1, which is what random points give. The check only excludes P>=1156, and n3+3P=4158 with n3>=708 already gives P<=1150.
2. Bachoc-Vallentin 3-point SDP (bvcore.py, bvsolve.py, run99.py, ranges99.py). Feasible at P=0 for degrees 6-14 (slack t* about 1e-8). The feasible ranges of all 10 triple classes are identical at degrees 10 and 14, so the hierarchy saturates.
3. Refined SDP (refined.py). Relation types I/D0/D1/D2. It adds the exact per-pair identities L G = 0, G^2 = 21 G and E G = -12 G (E = N^T A N), plus the exact counts x(I,I,I)=20790, x(I,I,D0)=0, x(I,I,D1)=33264, x(I,I,D2)=16632 (from the point stars, with P=0). Feasible at degrees 10 and 16 (t* about 1e-9).

Controls: random point sets give PSD BV blocks. On twin243 (srg(243,22,1,2), 891 triangles in the 110-dim -5 eigenspace), the true triple counts give PSD blocks. The G^2 and E G identities hold exactly, and L G = 3G there (the general form is L G = (t+s-3) G, which is 0 for Conway). The full refined pipeline on the true marginals returns feasible (t* = 1e-8). Bug found and fixed on the way: the unnormalised identity is G^2 = (N g0/dim) G, not (N/dim) G.

#### Harmonic theta (../harmonic_run)

This used 1337isnot1337's harmonic_theta.py, copied unchanged (commit in third_party/SOURCE_COMMIT). Per shell, it has nonnegative counts of frame-vector/lattice-vector inner products. Their zonal sums of degree h must match cusp forms of weight 22+h on Gamma0(7) at both cusps, together with the scalar level-7 constraints. The control r=32 is unsat, as it must be. Degree 4 (weight 26) with the triangle family is sat at r=34, 36, 38, 40, 42. Degrees 4-10 with all four families (triangle, point, edge, nonedge; order 16) are sat at r=38, 40, 42. Order 24 at r=38 is also sat. So harmonic theta in this form does not get past the Healy-Gardner barrier.

Not run: Venkov / genus-2 Siegel forms, and vector-valued forms on the det-126 lattice. Each of those is a separate project, not a quick check.

## N33. SEARCH_LOOP_STATE.md

Original file: `notes/search/SEARCH_LOOP_STATE.md`. State and final summary of the near-miss search loop.

### Autoresearch state

Loop started: 2026-12-22 05:09 IST (stop by 08:09 IST)

#### Starting bests (sprint 0 seeds; for current bests see Final summary below)
- SCORE 4103: archive/graphs/S004103_C3839_L11298_L21694_2f38a0b8c8e6.edges (Z/44, orbits 44+44+11; CAISc 3839, L1 1298, L2SQ 1694, 44 perfect neighbourhoods)
- min L2SQ 1518: archive/graphs/S004389_C3531_L11452_L21518_b6ef9a5b5b74.edges (Z/44, from orb_J fresh start)
- max CAISc 4070: archive/graphs/S007766_C4070_L11760_L25126_94baea5f3c22.edges

#### Known so far (before the loop)
- Free-space 2-switch annealing from random starts tops out near CAISc 3100-3200; local moves from 3811, 4070 and 3839 found nothing (3839 is a strict 2-switch local optimum on CAISc and L1).
- Orbit-structured search is what works: Z/44 with orbits 44+44+11 gives the best graphs. orb_J.c (single orbit toggles, allows temporary degree deviation) crosses basins that fixed-degree 2-switches cannot; it reached L2SQ 1518 in seconds from a fresh Z/44 start.
- A screen of about 1,500 other orbit structures (10-40 s each) found nothing above CAISc 3,789 (orders 72, 84, 90); short screens are weak for large variable counts.
- CP-SAT (ortools) is available in the venv; cpsat_*.py in sprint_000_baseline/code are starting points for exact neighbourhood solves.

#### Tried in the loop
See LEDGER.tsv, sprints/*/RESULT.md and the Final summary below.
Rule change (user, about 06:00): plateau stop is now 12 sprints without a new best SCORE; 3 h cap unchanged.

Sprints 1-6 (details in sprints/*/RESULT.md): no new best SCORE. Engine gsa.c (sprint_003+) is about 20x faster
than orb_J. Z/44 44+44+11 returns 4103 from random; relaxations and free-space LNS never go below 4103.
Sprint 6 local-frame group g42b gives new best L2SQ 1512 (S004536_*.edges).

Sprint 10 (about 06:52): NEW BEST SCORE 4074, archive/graphs/S004074_*.edges (frame + g42b, parallel tempering).
Plateau counter reset to 0. Next: exploit 4074 (sprint 11), recombination (sprint 12).

#### Final summary (loop 05:09 to 07:57 IST, 22 Dec 2026; stopped because no further full sprint fits in the 3 h cap)

Numbers from verifier/verify.py. 15 sprints; audit of 46 archived graphs OK. Only sprint 10 improved the best SCORE.

Best graphs (archive/graphs/):
- SCORE 4074 (CAISc 3648, B 1302, L1 1344, L2SQ 1428, new min L2SQ): three non-isomorphic graphs, all with
  automorphism group of order 42 and orbits 1,14,42,42:
  S004074_C3648_L11344_L21428_425f6ebd4886.edges (eig>3 31, triangles 273)
  S004074_C3648_L11344_L21428_0a5cb4d62b3f.edges (eig>3 16, triangles 245, 15 perfect neighbourhoods)
  S004074_C3648_L11344_L21428_bd1b6cd34132.edges (eig>3 13, triangles 245, 15 perfect neighbourhoods)
- min L1 1298: S004103_C3839_L11298_L21694_2f38a0b8c8e6.edges (previous best SCORE 4103)
- max CAISc 4070 (unchanged): S007766_C4070_L11760_L25126_94baea5f3c22.edges
- also on the front: S004200_C3774_L11344_L21680_5ba84c8c818a.edges (|Aut| 84)

What worked:
- gsa.c (rows of A^2 only for vertex-orbit representatives): arbitrary groups, over 1M moves/s per process.
- Forcing one perfect vertex and its 84 labelled second neighbours, under signed permutations of the 7 matched
  pairs (sprint 6). The order-42 group gave 1512 L2SQ there, then 4074 under parallel tempering (sprint 10);
  plain short restarts find 4074 again from random in about 105 s (sprint 11).

What did not work:
- Z/44 (44+44+11): always 4103. CP-SAT (sprint 7) did not prove it: lower bound 396, best 4103.
- Relaxing symmetry from 4103 or 4074, free-space ruin-recreate (lns.c), crossover populations: nothing lower.
- Z/11, Z/9, Z/3, Z/33 long runs: far above (search printouts about 4700 to 5800 from fresh starts). This shows
  the search is weak there, not that nothing lower exists.
- z44_fix (sprint 4) never reached a 14-regular graph; its DONE line shows unset sentinel values, not metrics.

Suggested next sprints:
1. Other local frames: two adjacent or several perfect vertices imposed (4074 variants have 15), or a perfect
   triangle, then signed-permutation groups.
2. All cyclic and metacyclic subgroups of the frame symmetry with 2 to 3 minute runs and several seeds
   (18 s screens miss minima: g42b needed about 100 s).
3. Explain the value 4074 in the order-42 space (exact CP-SAT there; few variables).
4. Constraint weighting (prepared idea, never run).

#### Round 2 (started 2026-12-22 11:48 IST, stop by 14:48 IST; numbering from sprint 016)
Plateau counter at start: 0 (round 2 counts fresh). Best SCORE at start: 4074.

- Sprint 016 (perfect15): forcing 0 and all of N(0) perfect (exact rows) on the frame is linear in the orbit
  variables, so CP-SAT can enumerate. Exact minima: g42b 5082, g42a 5082, g84 5880; several order 12/20/24 groups
  infeasible. g21/g14 not proved (best 6216/7994). Dead end under symmetry. New tools: code/perfect.py (enumerate),
  code/popt.py (CP-SAT minimise SCORE on frame space, optional exact rows, optional hint), code/pt2.c (pt.c plus
  penalty weight W on rows of a vertex set, writes _P.edges = best with those rows exact).
- Sprint 017 (exact42): CP-SAT on the g42b frame space, 11 min, 3 workers: best 4074 (hint), lower bound 504. Not
  proved; product linearisation is too weak.
- Sprint 018 (actionstemper): six next-best order-42 actions without the frame, 150 s gsa restarts each: best 4578
  (B_42-42-7-7-1, B_42-21-21-7-7-1). pt.c tempering was worse than gsa restarts there.
- Sprint 019 (cplns): exact CP-SAT large-neighbourhood search (code/cplns.py) from 4074 in g21 frame, g42b
  without frame and Z7 frame: no equal-or-better neighbour in any round, even with 110 of 498 variables free.
- Note (coordinator, 12:30): sprints_agy (separate agent) has pt_gls.c (constraint-weighted tempering; re-finds
  4074 in g42b in 36 s) and a CAISc 4134 graph in a Z/3 x Z/12 triangle frame; four of its graphs were imported
  to the archive as sprint 0. Keep to 2 own workers while load > 6.

## N34. SEARCH_LOOP_LEDGER.tsv

Original file: `notes/search/SEARCH_LOOP_LEDGER.tsv`. Ledger of the 19 search sprints.

````text
sprint	slug	hypothesis	wall_min	best_SCORE	best_CAISc	best_L1	best_L2SQ	new_global_best	notes
1	fastrows	fast quotient-row SA on Z/44, SCORE weights	8	4103	3839	1298	1606	no	rediscovers 4103 from random in 60-90s; Z/44 44+44+11 looks saturated
2	groupscreen	55 group actions (cyclic 9..99, metacyclic), 30s each	10	4741	3627	1540	1638	no	next best structures Z/33, Z/45, Z/30 about 4850-5000
3	relax	anneal from 4103 under subgroups Z/22,11,4,2,1 with 2-switch move	8	4103	3839	1298	1694	no	symmetry relaxation finds nothing below 4103
4	deepstruct	190s runs on Z/45, Z/33, Z/30, Z/28, Z/22, Z/44 variants	10	4689	3828	1430	1638	no	best other structure Z/45 4689
5	lns	free-space ruin-recreate (12-45 vertex subsets) from 4103, 4389, 4298	10	4103	3839	1298	1518	no	4103 is LNS-locally optimal; 4389 too
6	localframe	imposed perfect vertex + 89 signed-permutation groups, 18s each	9	4536	3480	1512	1512	no	new best L2SQ 1512 (all errors +-1), group g42b
7	cpsat	exact CP-SAT of Z/44 44+44+11, 11 min, 3 workers	11	4103	3839	1298	1694	no	bounds gap: lower bound 396, best 4103; not proved
8	z11long	long Z/11 runs: lift of 4103 plus two fresh	12	4103	3839	1298	1694	no	lift stays at 4103; fresh reach only 5214
9	z33z9z3	long runs in Z/33, Z/9, Z/3	12	4752	3630	1518	1716	no	Z/33 4752, Z/9 5499, Z/3 5763
10	tempering	parallel tempering (16 temps) on frame g42b, Z/11, Z/33	11	4074	3648	1344	1428	yes	new best SCORE 4074 from frame g42b
11	exploit4074	relax and LNS from 4074, more restarts in g42 frame groups	11	4074	3648	1344	1428	no	4074 reproduced from random; locally optimal under relaxation
12	recombine	population search with crossover in g42b, g14, Z/11	11	4074	3648	1344	1428	no	populations converge to 4074 and 4103
13	actions42	all orbit-type actions of two order-42 groups, 20s each	11	4536	3648	1512	1512	no	best is type 42,42,14,1 at 4536
14	frametempering	tempering in frame spaces of order 21, 14, 7	11	4452	3522	1470	1512	no	subgroups of the order-42 group give nothing below 4074
15	framelong	170s runs on nine next-best frame groups	9	4515	3585	1470	1596	no	g42a 4515, none below 4074
16	perfect15	force exact rows for 0 and all of N(0) on the frame; CP-SAT enumerate or minimise	12	4326	3564	1428	1512	no	perfect star: exact min 5082 in g42b and g42a, 5880 in g84; g21 6216 g14 7994 unproved
17	exact42	CP-SAT exact model of the g42b frame space (84 vars), hint 4074	12	4074	3648	1344	1428	no	bound 504 vs best 4074; not proved
18	actionstemper	longer runs (tempering, then gsa restarts) on six next-best order-42 actions	10	4578	3697	1484	1596	no	best B_42-42-7-7-1 and B_42-21-21-7-7-1 at 4578; pt weaker than restarts there
19	cplns	exact CP-SAT large-neighbourhood search from 4074 in g21 frame, g42b nofix, Z7 frame	12	4074	3648	1344	1428	no	4074 optimal in every exact neighbourhood (up to 110 free vars in Z7 frame)
````

## N35. L1_TEST_RESULT.md

Original file: `notes/search/L1_TEST_RESULT.md`. Result of the one-hour L1 test of 23 December.

### L1 test, 23 Dec 2026: no graph below L1 = 1298

Bounded test of the best ideas in `sprints_agy/L1_ATTACK_PLAN.md`. Nothing submitted to the archive.

| search | best L1 |
|---|---|
| Z/44 control, random starts, 9 x 6 s at the final settings | 1298 (1 of 9) |
| V4 x Z/11, 36 x 6 s | 1386 (at least 6 times) |
| D22, 36 x 6 s | 1562 |
| Dic11, 36 x 6 s | 1584 |
| Z/22 and Z/11 warm from 1298, 3 temperatures x 40 s each | 1298 |
| order 36 (tri36): 6 fresh x 25 s / 3 warm x 40 s | 1992 / 1368 (its start) |
| order 42 (g42b, no frame): 18 fresh x 7 s / 3 warm x 40 s | 1344 / 1344 |
| CP-SAT neighbourhoods in Z/22, 2 runs of about 220 s | 1298 (ties only) |

- The four tied graphs saved by the second CP-SAT run are isomorphic to the original (checked with vf2pp).
- Block claim: with everything outside the last 11 vertices fixed, all 166,375 Z/22-invariant rewirings
  (up to shifting that block) were enumerated. The original is the unique minimum, 1298; next is 1540.
  So splitting Z/44 to Z/22 does not repair the block by itself.
- Not settled: the same question in Z/11 (93 orbits) and in Z/22 with the B1 block also free (CP-SAT UNKNOWN at 60 s).
  The fresh runs were short, so they are weak evidence for the order-36 family in particular.

Plan errors: `w + 2A + C >= 2` is infeasible at (A,C) = (0,0); use `2w + 2A + C >= 2`. L1 had been targeted
before, in `experiments/record_search_v2`.
File naming in sprint_003: `subK.gens` is generated by g^K, so sub2 is Z/22, sub4 is Z/11, sub22 is Z/2.
Solver fix: `pt_l1.c` counts the starting graph as best; the older `pt_gls.c` does not.

## N36. STRUCTURE_PROBE_NOTES.md

Original file: `notes/search/STRUCTURE_PROBE_NOTES.md`. Two structural probes: eleven disjoint rook graphs; a coclique of size 22.

### Structural probes, 23 Dec 2026

#### Eleven disjoint 3x3 grids
- Facts: a grid's outside vertices each see exactly one grid vertex (90 = 9 x 10), so 11 disjoint grids partition V with a
  perfect matching between every two grids. Conditions reduce to permutation matrices P_ij with
  sum_{k != i,j} P_ik P_kj = 2J - P_ij - R P_ij - P_ij R (R = 3x3 rook graph).
  Each point's 5 crossing lines give a perfect matching on the other 10 grid labels; there are C(11,3) = 165 crossing lines,
  so if every triple of grids carries one line, each grid's 9 points form a 1-factorisation of K10.
- Prior work: 1337isnot1337 research/grids-and-triangles/affine_grids.md (affine matchings only, excluded);
  harrisonpedrero ch.07 section 2 (spectrum, at most 4 anti-isomorphic grids). The general case was not found.
- Probe (code/gridsa.c, 55 s each): annealing inside the grid space reached CAISc 3021 and 3039; a free 2-switch control
  reached 3061. The ansatz does not make local search easier.

#### Coclique of size 22 (Hoffman bound)
- Then outside vertices = blocks of a 2-(22,4,2) design, no two blocks sharing 3 points, and the outside graph D satisfies
  (D + I) N = 2J and (D^2 + D)_{ww'} = 2 - |w cap w'|. Derived: spec D = 10, (-1)^21, 3^33, (-4)^22; D contains 77 lines
  (each block on 3); every grid meets the coclique in exactly 2 points.
- Probe: generic annealing and CP-SAT did not produce a design in 40 to 60 s; cyclic designs on Z11 x {0,1} come in < 1 s.
  For two cyclic designs: LP relaxation of the linear part feasible (fractional); CP-SAT UNKNOWN on the linear part (20 s)
  and on the full problem (60 s). Not a quick lottery; would need a dedicated solver.

## N37. NEAR_MISSES_README.md

Original file: `notes/search/NEAR_MISSES_README.md`. README of the first three saved near-miss graphs.

### Near-miss graphs for srg(99,14,1,2), 22 Dec 2026

Edge lists (0-based, one edge per line). All three are 14-regular, 693 edges, found by our own orbit-structured annealing (experiments/record_search/search.c) with a cyclic symmetry of order 44, vertex orbits 44+44+11.

| File | CAISc score (of 4950) | L1 (Bouchet) | eigenvalues > 3 | triangles |
|---|---:|---:|---:|---:|
| z44_4070_a.edges | 4070 | 1760 | 32 | 330 |
| z44_4070_b.edges | 4070 | 1936 | 24 | 330 |
| z44_3839.edges | 3839 | 1298 | 32 | 242 |

L1 = sum over pairs |C_ij - target_ij| (target 1 adjacent, 2 non-adjacent) + sum |deg - 14|; lower is better; a Conway graph has L1 = 0, 1 eigenvalue above 3, 231 triangles.
References on file: public CAISc-score record 3811 (Doguqann) has L1 1634; Shah 3338 has L1 1718 (previous best L1 we knew of).
Re-score: python3 -I score_both_metrics.py (paths inside are absolute).

## N38. AGY_SEARCH_RESULTS.md

Original file: `notes/agy/AGY_SEARCH_RESULTS.md`. agy's report on its search sprints 1 to 9.

### sprints_agy Results (22 Dec 2026)

All runs kept completely separate from `autoresearch/`. Every metric verified with the frozen `autoresearch/verifier/verify.py check` (metric v1: `SCORE = B + L1 + L2SQ`, lower is better; `0` iff `srg(99,14,1,2)`).

#### Headline findings
Set a **new all-time `CAISc` record (`4134 / 4950 = 83.52%`)** on `Z/3 x Z/12` (`sprint_agy_006_gls_long`), officially archived to `autoresearch/archive/`. Did **not** beat `autoresearch`'s global best `SCORE = 4074` (`g42b`) or `min L1 = 1298` (`z44_3839`). Summary of results:
1. **`tri36_fresh_C.edges` (`Z/3 x Z/12`, `core=1`, 600s GLS-PT):** **new all-time `CAISc = 4134 / 4950`** (`B = 816`, `L1 = 1368`, `L2SQ = 2652`, `SCORE = 4836`, `max|e| = 4`, `eig_gt3 = 23`, `triangles = 323`) — beats `z44_4070` (`4070`) by `+64`, public record (`3811`) by `+323`, and rook-minus-1 (`3888`) by `+246`, while beating `z44_4070` on `L1` (`1368` vs `1672`), `L2SQ` (`2652` vs `4862`), and `SCORE` (`4836` vs `7414`). Archived as `autoresearch/archive/graphs/S004836_C4134_L11368_L22652_c1920db3fd02.edges` (`sprint 906`).
2. **`tri36_fresh_S.edges` (`Z/3 x Z/12`, `core=1`, 600s GLS-PT):** `SCORE = 4782`, `CAISc = 3996`, `L1 = 1392`, `L2SQ = 2436` (on Pareto front; archived as `S004782_C3996_L11392_L22436_23c72547ebe3.edges`). Same family also reached `L2SQ = 1776` (`max|e| = 2`, `tri = 229`) in `tri36_fresh_L2.edges`.
3. **`g42c_nofix_S.edges` (`g42c_m3neg`, `core=1`):** new high **`perfect_nbhd = 57 / 99`** (previous best 44), `SCORE = 4578`, `max|e| = 2`, `eig_gt3 = 15`, `triangles = 189`, zero positive `lambda` errors (`e_lam: {-1: 126, 0: 567}`).
4. **`pt_gls.c` (Dynamic Constraint-Weighted PT):** rediscovered `4074` in `g42b` in **`36.1s`** (3x faster than `sprint_011`'s `105s`, 8x faster than `sprint_010`'s `295s`), and broke `tri36_gls` from `5322` down to `4782` / `CAISc = 4134`.
5. **`swap23_g42b.c`:** proved all three `4074` graphs in `g42b` are **strict Hamming-distance-6 local optima** across all `12,203,030` `1/2/3`-for-`1/2/3` orbit swaps each (`36.6M` moves in 17s).

#### Verified table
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

#### Folders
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

## N39. AGY_EXHAUSTIVE_RESULTS.md

Original file: `notes/agy/AGY_EXHAUSTIVE_RESULTS.md`. agy's report on its C engine and the two layers decided under r <= 38.

### Exhaustive Layer-Decider Audit & Improvement (`exhaustive_agy`)

**Date:** 2026-12-23  
**Workspace:** `sprints_agy/exhaustive_agy/`  
**Reference (read-only):** `exhaustive/autoresearch/` (`harness/bench.json`, `harness/check.py`, `harness/pc/`, `sprints/sprint_001..005`)

---

#### 1. What the Other Agent (`exhaustive/autoresearch`) Did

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

#### 2. What We Built & Verified (`exhaustive_agy`)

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

#### 3. Head-to-Head Results vs. `exhaustive/autoresearch`

##### A. Knuth $\log_{10}(\text{tree})$ Comparison (20 probes, `probe_sunflower_v2.py` vs `sprint_005`)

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

##### B. Exhaustive Decisions & C Engine Throughput (`ext_agy_v3`, 8 threads on 10-core Apple Silicon)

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

#### 4. Exactness Caveats & Remaining Barrier

- **Conditional vs. Unconditional:** `r <= 38` is *conditional* on $\mathrm{rank}_{\mathbb{F}_7}(I+2A-J) \le 38$ (currently open for $r \in \{38, 40, 42\}$; `r <= 36` is ruled out externally by `ibenarb` v1.0.1). Unconditional `r <= 42` trees are still $10^{10.7}\text{–}10^{13.5}$ nodes (~$10^5\text{–}10^8$ seconds at `100k nodes/s`), confirming that **pure per-layer DFS cannot unconditionally decide all 30 layers at $r \in \{40, 42\}$** — a global obstruction for $r \in \{38, 40, 42\}$ (such as harmonic theta series / Venkov / 231-triangle signed-graph SDP) is still required, while our `ext_agy_v3` engine makes the $r = 38$ case **computationally decidable per layer in ~1–10 minutes on a laptop**.
- **Float tolerance on $G$-Schur:** All bitmask $\lambda/\mu$, $\mathbb{F}_7$ rank, and 44×44 Legendre square-det checks are 100% exact integer arithmetic. The $G$-Schur PSD checks in `ext_agy_v3` use IEEE-754 `double` with conservative `TOL = 1e-4` (cross-checked at `TOL = 1e-2` on `q04`: `UNSAT` in `51.90s`, `9.58M` nodes, zero borderline float kills). For a fully formal `harness_v2` certificate, the $G$-Schur check (denominators $\le 2^{41}$) can be replaced by exact `__int128` Cholesky/Gram determinants and an explicit $\mathbb{F}_7$ $(r+1)$-minor certificate.

---

#### 5. Independent 243-Vertex Modular Rank & Sunflower Validation (`validate_ext_v3.py`)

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

## N40. AGY_L1_ATTACK_PLAN.md

Original file: `notes/agy/AGY_L1_ATTACK_PLAN.md`. agy's plan for lowering L1, tested in the L1 test above.

### Blueprint to Beat `L1 = 1,298` (Bouchet Metric Record)

**Target:** Find a valid 14-regular simple graph on 99 vertices with **`L1 < 1,298`** (current all-time best: `z44_3839`, `S004103_C3839_L11298_L21694_2f38a0b8c8e6.edges`, `L1 = 1,298, CAISc = 3,839, L2SQ = 1,694, SCORE = 4,103`).

#### Guardrails for the Executing Agent (READ FIRST)
1. **Work ONLY inside `sprints_agy/`** (create `sprint_agy_007_...`, `sprint_agy_008_...`, etc.).
2. **NEVER edit** `autoresearch/verifier/`, `autoresearch/seeds/`, or `autoresearch/sprints/sprint_000..021`.
3. **Always use `python3 -I`** and verify every candidate with:
   ```zsh
   python3 -I autoresearch/verifier/verify.py check FILE.edges
   ```
4. **CPU / RAM safety on this 10-core Mac:** Run **at most 3–4 single-threaded jobs in parallel** (and `num_workers=2` or `3` if running a single CP-SAT process). Wrap jobs or keep memory `< 1.5 GB` per job.
5. Whenever `valid == true` and **`L1 < 1298`** (or a new Pareto-front record on `(B, L1, L2SQ)`), archive it officially via:
   ```zsh
   python3 -I autoresearch/verifier/verify.py submit FILE.edges --sprint 907 --note "description"
   ```

---

#### Why `L1 = 1,298` Has Not Been Beaten Yet (Diagnostic Summary)

1. **Zero `autoresearch` or `sprints_agy` runs ever optimized `L1`!**
   Every sprint (`sprint_001..021` and `sprint_agy_001..006`) hardcoded `cost(d) = (d != 0) + d + d*d` (`SCORE = B + L1 + L2SQ`).
   - For every 14-regular 99-vertex graph, $\sum_{i<j} C_{ij} = 99\binom{14}{2} = 9009 = 693\cdot 1 + 4158\cdot 2$, so **$\sum_{i<j} e_{ij} = 0$ identically** and **$L_1 = 2\sum_{e_{ij}>0} e_{ij} = 2\sum_{e_{ij}<0}(-e_{ij})$ is always even**.
   - Under `SCORE`, replacing four `|e|=1` pairs (`L1 = 4, SCORE = 12`) with one `|e|=3` pair (`L1 = 3, SCORE = 13`) **lowers `L1` by `-1` while raising `SCORE` by `+1`**, so every `SCORE` search **actively rejected `L1`-improving moves** that concentrate error into absorber orbits (`|e| in {2, 3}`).
   - Even while chasing `SCORE`, `tri36` (`Z/3 x Z/12`) casually hit `L1 = 1,368` (with `L1_mu = 1,020`, **223 points lower `L1_mu` than `z44_3839`'s `1,243`!**), and `g42b` hit `L1 = 1,344`. Neither has ever been searched under an `L1` objective.

2. **The exact structural defect inside `z44_3839` (`L1 = 1,298`):**
   `z44_3839` is `Z/44`-invariant with orbits `B0 (44) + B1 (44) + B2 (11)` and block degrees `[[4,8,2],[8,5,1],[8,4,2]]`.
   - `B0` has **44 perfect `7K2` neighborhoods** and **zero errors across all 484 pairs of `B0 x B2`**.
   - **Where `z44_3839` bleeds `L1`:** Out of $\binom{11}{2} = 55$ pairs inside `B2`, **0 pairs are right** (`e = {-2: 33, -1: 11, +3: 11}` -> `110` units of `L1` in 55 pairs!).
   - **Why:** The order-4 subgroup $\langle g^{11}\rangle \le \mathbb{Z}/44$ fixes `B2` pointwise, forcing all four conjugates `u, u+11, u+22, u+33` in `B0` to connect to the **identical** pair `{x+4, x+10}` in `B2`. That dumps `+4` common neighbors onto difference `+-5 mod 11` (`C = 5, e = +3`) and `0` onto `+-1, +-2, +-4 mod 11` (`C = 0, e = -2`).
   - Relaxing `Z/44` to **`Z/22` (`225` edge orbits)** or **`Z/11` (`441` edge orbits)** splits `B0` into two `22`-orbits or four `11`-orbits so those `+4` common neighbors can split as `2 + 2` (`C = 2, e = 0`!). Earlier `record_search_v2` runs (`dual_l1free`, `dual_l1z11`) had **`acc = 0.0000`** (`0` moves accepted in 82M steps!) because single 2-switches face a `+24..+88` barrier, while `sprint_003` / `sprint_005` / `sprint_008` optimized `SCORE` instead of `L1`.

3. **Three missing group families & two missing move operators:**
   - `mkgroups.py` (`sprint_002`) and `groups.py` (`record_search`) only built groups containing a **single cyclic base permutation `shift(lens)`**. They **completely missed the three non-cyclic groups of order 44** acting on the exact winning `44 + 44 + 11` partition:
     1. **`V4 x Z/11 = C2 x C22`** (`|G|=44`, `vorb=[44,44,11]`, **`117` usable edge orbits** — has 3 involutions instead of 1, giving 3 degree-1 matchings per 44-block!),
     2. **`D22 = Z/22 |x Z/2`** (`|G|=44`, `vorb=[44,44,11]`, **`137` usable edge orbits**, plus `44+22+22+11` with `138` / `148` usable orbits),
     3. **`Dic11 = Z/11 |x Z/4`** (`|G|=44`, `vorb=[44,44,11]`, **`115` usable edge orbits**, plus `44+22+22+11` with `158` usable orbits),
     plus non-cyclic groups of order **36** (`Z/6 x Z/6`, `D18`, `(Z/3 x Z/3) |x Z/4`, `S3 x C6`), **45** (`Z/3 x Z/15` on `45+45+9`), **27** (`Heis_3` and `(Z/3)^3` on `27+27+27+9+9`), and **22** (`D11` on `22+22+22+22+11`).
   - In `pt_gls.c`, toggling 1 or 2 orbits **cannot trade one degree-2 orbit (`osz=44`) against two degree-1 matching orbits (`22 + 22`)** or shift block degrees (`-(A,A)_1 + (A,B)_1 - (B,B)_1`), because intermediate states have `dev >= 44` (`+2,640` penalty at `P=60`, acceptance `< 3e-5` at `T0=250`).

4. **Exact 2-Boolean Theorem for `L1` (makes CP-SAT pure 0-1 MaxSAT!):**
   Because $\sum_{i<j} e_{ij} = 0$ and $e_{ij} = C_{ij} - (2 - A_{ij}) \ge -2$ on any 14-regular 99-vertex graph, summing $-e_{ij}$ over $e_{ij} < 0$ gives the **exact identity**:
   $$\frac{1}{2} L_1(G) \;=\; \#\{i < j : C_{ij} = 0\} \;+\; \#\{i < j : A_{ij} = 0 \;\wedge\; C_{ij} \le 1\}.$$
   Check all cases of $(A_{ij}, C_{ij})$:
   - $(0, 0) \mapsto 1 + 1 = 2$; $(0, 1) \mapsto 0 + 1 = 1$; $(0, \ge 2) \mapsto 0$;
   - $(1, 0) \mapsto 1 + 0 = 1$; $(1, \ge 1) \mapsto 0$.
   In CP-SAT, this eliminates integer error/square variables completely: each pair orbit $p$ needs **at most two `BoolVar`s** $z_p, w_p$ with pure boolean clauses `z_p + sum(terms) >= 1` and `w_p + 2*A_p + sum(terms) >= 2`!

---

#### Ranked Execution Plan (Run in This Order)

##### Sprint A (`sprint_agy_007_pt_gls_l1`): Upgrade `pt_gls.c` -> `pt_gls_l1.c` and Sweep Top + New Non-Cyclic Groups

###### 1. Code changes from `sprint_agy_005_gls/code/pt_gls.c` to `pt_gls_l1.c`
1. **Configurable surrogate weights `wB`, `wL1`, `wL2` (default: `wL1=200, wB=1, wL2=0`!):**
   ```c
   int wB = atoi(A_("wB","1")), wL1 = atoi(A_("wL1","200")), wL2 = atoi(A_("wL2","0"));
   for(int c=0;c<200;c++) for(int a=0;a<2;a++){
       int d = abs(c-(a?1:2));
       costU[a][c] = (int64_t)wB*(d!=0) + (int64_t)wL1*d + (int64_t)wL2*d*d;
   }
   ```
   *Why `wL1=200, wB=1, wL2=0` ("concave tie-breaking"):* It minimizes `L1` strictly first, and on constant-`L1` plateaus it prefers `(e=0, e=+2)` (`cost = 0 + 401 = 401`) over `(e=+1, e=+1)` (`cost = 201 + 201 = 402`), coalescing errors onto fewer pairs so one pair snaps to `0` (`CAISc` up) and concentrated defects can cancel! Also test `wL1=200, wB=0, wL2=1` (convex tie-breaker) as a second flavour.
   *Scale `Pdeg`, `T0`, `T1` to match `wL1`:* With `wL1=200`, one unit of `L1` is `200` (vs `~3..5` in `SCORE`), so either divide `costU` by `50.0` (`double` table: `costU = d + 0.005*(d!=0)` with `P=25, T0=120, T1=2.0`) **OR** scale `P`, `T0`, `T1` by `200`. **Recommended:** make `costU` a `double` table with **`cost(d) = 1.0 * d + epsB * (d != 0) + eps2 * d * d`** (default `epsB = 0.01, eps2 = 0.0`, `P = 25.0, T0 = 110.0, T1 = 1.5`) so temperature intuition is clean (`1.0` = 1 unit of `L1`)!
2. **Fix the end-of-run save bug at line 243:**
   At `DONE`, save **all four** best buffers (`_L1.edges`, `_S.edges`, `_C.edges`, `_L2.edges`) unconditionally, and print `[tag] NEW L1 %d (CAISc=%d S=%d L2=%d) t=%.1f` whenever `l1 < bl1` (or `l1 == bl1 && S < bS_at_bl1`)!
3. **Add `Δdev = 0` compound moves (20% of proposals) to jump the matching/2-factor barrier:**
   Precompute for each usable orbit `o` its vertex-orbit degree vector `odeg[o][0..k-1]` (`(Doff[o][rep[a]+1] - Doff[o][rep[a]])`).
   - **1-for-2 / 2-for-1 internal trade (12% of steps):** Inside any vertex orbit `a` that has both `deg=2` usable orbits and `deg=1` (matching) usable orbits:
     - If an ON `deg=2` orbit `o2` and two distinct OFF `deg=1` orbits `m1, m2` exist on `a` (`odeg` elsewhere `0`), propose `toggle(o2); toggle(m1); toggle(m2)` (`Δdev = 0`!).
     - Conversely, if two ON `deg=1` orbits `m1, m2` and one OFF `deg=2` orbit `o2` exist on `a`, propose `toggle(m1); toggle(m2); toggle(o2)` (`Δdev = 0`!).
   - **3-orbit cross-block degree shift (8% of steps):** Pick equal-size vertex orbits `a != b` where `m_a` (internal `deg=1` on `a`), `m_b` (internal `deg=1` on `b`), and `bip_ab` (bipartite `deg=(1,1)` on `(a,b)`) have `on_[m_a] == on_[m_b] != on_[bip_ab]`. Toggle all three (`Δdev = 0` everywhere!).

###### 2. Group generator script (`gen_l1_groups.py`)
Generate `.gens` files for:
- **Order 44 (all 4 groups on `44+44+11`, plus `44+22+22+11`):**
  - `z44_44-44-11` (warm-start control + fresh `L1` check),
  - `v4z11_44-44-11` (`V4 x Z/11`, 117 usable orbits),
  - `d22_44-44-11` (`D22`, 137 usable orbits), `d22_44-22-22-11_a` (148), `d22_44-22-22-11_b` (138),
  - `dic11_44-44-11` (`Z/11 |x Z/4`, 115 usable orbits), `dic11_44-22-22-11` (158).
- **Order 36 (the `CAISc = 4,134` family & cousins, NEVER tested on `L1`!):**
  - `z3z12_36-36-12-12-3` (`tri36` `core=1`, 153 usable orbits — warm-start from `tri36_fresh_C.edges` (`L1=1368`) AND fresh starts!),
  - `z3z12_36-36-18-9`, `z6z6_36-36-18-9` (150), `z6z6_36-36-12-12-3`,
  - `d18_36-36-18-9`, `d18_36-36-9-9-9`, `z3z3sz4_36-36-18-9`, `z3z3sz4_36-36-9-9-9`.
- **Order 42 (`SCORE = 4,074` family, NEVER tested on `L1`!):**
  - `g42b` (both `fix=fix.edges` 84 vars and `core=1` no-frame 116 vars, warm + fresh),
  - `g42a` (`core=1` and `fix.edges`), `g42c_m3neg` (`core=1`, 125 vars).
- **Order 45, 27, 22:**
  - `z3z15_45-45-9` (`Z/3 x Z/15`), `z45_45-45-9`,
  - `heis3_27-27-27-9-9` (`Heisenberg_3` of order 27) and `z3cubed_27-27-27-9-9`,
  - `z22_22x4-11` (**warm-started from `z44_3839` (`L1=1298`)!**) and `d11_22x4-11` (`D11`).

Run a fast **90s screen** (`R=16`) in batches of 3 across the new groups first, then run **600s deep `R=20` GLS-PT** on the top 4 groups + warm-started `z22_22x4-11` from `z44_3839`!

---

##### Sprint B (`sprint_agy_008_cplns_l1`): Exact 2-Boolean CP-SAT LNS Surgery on `z44_3839` (`Z/22` and `Z/11`)

This directly attacks the **`110`-unit `B2` clumping defect** in `z44_3839` (`L1 = 1,298`)!

1. **Model (`cplns_l1.py`):**
   - Lift `z44_3839` (`L1 = 1,298`) into:
     - **`Z/22` (`22+22+22+22+11`, `225` total binary orbit variables)**, and
     - **`Z/11` (`11 x 9`, `441` total binary orbit variables)**.
   - In each LNS round (15–30s per solve, `num_workers=2`), choose a subset `FREE` of `75..120` orbit variables to unlock while clamping the remaining orbits to the current incumbent `cur`:
     - **Neighborhood Mode 1 (`B2`-surgery, highest priority!):** Unlock **ALL** orbits inside `B2` (`5` vars) + **ALL** `B0 <-> B2` and `B1 <-> B2` orbits (`44` vars in `Z/22`; `88` vars in `Z/11`) + `20..30` random orbits in `B0`/`B1`!
     - **Neighborhood Mode 2 (Defect-focused):** Sample pair orbits weighted by `|e_p|` (especially `e = +3, -2, +2`), and unlock edge orbits contributing wedges or edges to them, up to `90..115` free vars.
     - **Neighborhood Mode 3 (Block-pair sweep):** Unlock all orbits between 2 or 3 chosen `11`-blocks (`~65..110` vars).
   - **Exact 2-Boolean Objective + RLT Cuts (crucial for fast `OPTIMAL` proofs):**
     - Degree constraint on each vertex-orbit rep `r`: `sum_{z != r} A(r, z) == 14`.
     - Product `y(o1, o2)` only created when *both* `o1, o2 in FREE` (`const` or single `X[o]` when 0 or 1 is free — so 80%+ of wedges simplify to constants or linear literals!).
     - **RLT equality** for every rep `r` and neighbor `w != r` where `(r, w)` is free:
       `sum_{z != r, w} wedge(r, w, z) == 13 * A(r, w)`.
     - **2-Boolean `L1` objective** over every pair orbit `p` (size `|E_p|`, representative `(u, v)`):
       Let `C(u, v) = const_p + sum(terms_p)`.
       - If `const_p == 0`: create `BoolVar` `z_p` with `m.AddBoolOr([z_p] + terms_p)` (Wait: if `terms_p` can contain duplicate `BoolVar`s from self-symmetric paths, use `z_p + sum(terms_p) >= 1`, or `AddBoolOr` on deduplicated positive literals — **they are logically equivalent for `>= 1`!** `AddBoolOr([z_p] + list(set(terms_p)))` is a single unit-propagating clause!).
       - If `const_p <= 1` (and `A_p` is not fixed to `1`): create `BoolVar` `w_p` with `w_p + 2*A_p + const_p + sum(terms_p) >= 2`.
       - Minimize `sum_p 2 * |E_p| * (z_p + w_p)`!
       - **Sanity check on round 0:** With `FREE = empty` (all variables fixed to `z44_3839`), assert that the CP-SAT objective evaluates to **exact `1298`** before starting the loop!
     - **Plateau surfing:** Accept zero-cost (`obj == cur_L1`) moves when the solution differs from `cur` (`X != cur_X`), so LNS walks across the `L1 = 1,298` plateau into fresh basins where the next neighborhood drops to `<= 1,296`!

---

##### Sprint C (`sprint_agy_009_free_lns_gls_l1`): Asymmetric Free-Space GLS-LNS (`lns_gls_l1.c`)

Because any true `srg(99, 14, 1, 2)` has `|Aut| = 1`, once Sprint A or Sprint B finds the best symmetric `L1` (or starting directly from `z44_3839` at `1,298`, `g42b` at `1,344`, and `tri36` at `1,368`):

1. Modify `autoresearch/sprints/sprint_005_lns/code/lns.c` -> `lns_gls_l1.c`:
   - Change `cost[a][c]` from `(d!=0) + d + d*d` to **`100 * d + (d != 0)`** (`L1` primary, concave `B` tie-breaker; track exact `L1 = sum |e_ij|` separately for saving!).
   - Fix temperature scale for `100 * d`: `T0 = 280` (`~2.8` units of `L1`!), `T1 = 15` (`0.15` units of `L1`). (Remember `dual_l1free` froze at `acc=0.0000` with global `T=0.3..4.0` while `J_free` melted globally at `T=18`; restricting 2-switches to an `m = 14..36` vertex patch `S` lets `S` cross a `+20` `L1` barrier inside `S` **without melting the other `63..85` vertices**!).
   - **Targeted patch selection around `B2 = {88..98}`:** Add `mode == 3` (chosen 40% of rounds when seeded from `z44_3839`): always include **all 11 vertices of `B2`** (`88..98`) plus `10..22` vertices sampled from `B0`/`B1` weighted by incident `|e_{uv}|`!
   - **GLS pair weights `W[u][v]` across LNS rounds:** Every 50 stalled rounds without improvement, bump `W[u][v] += 0.25 * |e_{uv}|` (cap `3.0`) on currently violated pairs inside `cur`, guide the sub-anneal by weighted `E_w`, and always accept/record improvements on **true unweighted `L1`** (resetting `W = 1` every 1,000 rounds or on every new global `bestL1`).

---

#### Success Criteria & Checkpoints
1. **Sanity checkpoint (first 5 minutes):**
   - `pt_gls_l1` on `z44.gens` from random start must re-find `L1 <= 1298` within ~60s (validates `pt_gls_l1.c`).
   - `cplns_l1.py` with 0 free vars on `z44_3839` must output `1298` (validates the 2-Boolean `L1` theorem implementation).
2. **Every file saved with `L1 < 1298`:**
   - Immediately run `verify.py check` to confirm `valid: true`, `deg_ok: 99`, `fro_check: "ok"`, and exact `L1 < 1298`.
   - Submit via `verify.py submit FILE.edges --sprint 907 --note "..."` and log in `sprints_agy/RESULTS.md`.

## N41. AGY_CLOSING_REVIEW_2026-12-23.md

Original file: `notes/agy/AGY_CLOSING_REVIEW_2026-12-23.md`. agy's closing review, which proposed the two tests of Part I, section 9.12.

### agy's closing review, 23 December 2026

This text was written by the second agent ("agy") and pasted into the main session by the user on 23 December 2026. It is reproduced as received. It is agy's assessment, not a checked result. Two points in it are corrected in HANDOFF.md: the highest verified CAISc score on file is 4134, not about 4082 (section 9.6), and the 231 triangle vectors form a spherical 2-design at P = 0 but not a tight one (section 9.12). Both tests it proposes at the end were then run and came back feasible (section 9.12).

---

Short answer: for search, enumeration, and every standard relaxation we've tested, yes, it looks genuinely out of reach right now.

Conway 99 isn't sitting just past a bigger-cluster engineering barrier; it's sitting behind a clean, self-consistent "pseudorandom wall" at (r in {38, 40, 42}, P = 0, G = 0, |Aut| = 1) that defeats every known family of tools simultaneously:

- Direct construction / optimization: Every discrete/symmetry search stalls far from a true graph (L1 about 1,298, CAISc about 4,082, 90/99 perfect neighborhoods, all with 24 to 32 eigenvalues above 3 instead of 1). That doesn't prove nonexistence, of course, but it strongly suggests no symmetric or easy-to-hit graph exists.
- Exhaustive layer enumeration (Wu-Peng): Even with our 10x to 1,700x smaller Sunflower trees and 121k to 186k nodes/s C engine, individual layers take minutes at conditional r <= 38 and 10^11 to 10^13.5 nodes at unconditional r <= 42, across 1.4 x 10^11 layers. All three local levers (rank-8 residual geometry, shortest-field anchor, mod-7 squeeze) have now been checked to the bottom and don't collapse the census.
- Scalar modular forms / eigenlattices: Killed r <= 36 (via ibenarb / harrisonpedrero), but hit an exponential wall at r >= 38: at r = 42, det(M) = 441 is so small for rank 44 that generic lattices completely swamp the 99-vertex frame, and theta LPs can no longer force a short norm <= 20 field.
- Local combinatorics / 4-point vertex SDP / flag LPs: Structurally blind to P = 0 (no prisms makes neighborhoods more tree-like, so local relaxations stay feasible).

What hasn't been refuted yet (and how realistic it is)

Only two genuinely untested global angles from the reviews actually engage the (r >= 38, P = 0) regime without enumerating layers:

1. The 231-triangle signed-graph / 3-triangle SDP (Z = 2A3 + A2 - A_empty with spec(Z) = ((+4)^187, (-17)^44), which snaps into a tight 3-distance spherical 2-design in R^44 specifically at P = 0).
2. Volume-canceling cusp-form / harmonic theta constraints (degree-4 frame harmonic Theta_{M,P4} in S_26(Gamma_0(7)), Venkov harmonics / genus-2 Siegel forms on Lambda_32, or vector-valued forms on the det = 126 lattice H-tilde).

Even on those two, my honest prior is low (about 5 to 15% that either closes the problem on its own). Both are fast to test as bounded falsification experiments (if the SDP / harmonic LP comes back feasible, you know in a day or two instead of burning weeks).

Bottom line

- As a compute / search / formalization problem (like Suranyi / Erdos #373): yes, Conway 99 is out of reach right now.
- As a short, disciplined probe: the only rational remaining move is a 1 to 2 day feasibility check on the 231-triangle SDP (targeting P = 0) and the degree-4 harmonic cusp-form LP (targeting r in {38, 40, 42}). If both come back feasible, there's no plausible shortcut left; resolving it will require a genuinely new mathematical idea, and your time is much better spent on another open problem where the gap is bridgeable.

---

# Part III. Graphs and layers

Every graph is stored in graph6, the format of nauty and of most graph software (for example `networkx.from_graph6_bytes`), wrapped over several lines inside a fenced block. Join the lines to get the graph6 string. The extractor of Part V writes each graph back as an edge list under the path shown (one edge "u v" per line, 0-based, sorted) and checks its sha256. File names of archived near-miss graphs encode their verified metrics: `S<SCORE>_C<CAISc>_L1<L1>_L2<L2SQ>_<hash>`.

## III.1 The eight srg(243,22,1,2) control graphs

Source: Djematene, CC BY 4.0 (Part I, section 4 and reference [DJ26]). Verified by us.

### bvls243.edges

<!-- BEGIN-GRAPH path="graphs/controls_243/bvls243.edges" n="243" edges="2673" sha256="bc15b2e9607a7e791dcd411a7489fbfa1635cfa020412b0eb9bc1d6a85dc5e29" -->
````
~?Br{S{aSf_A?cBCCAA__wCc?QS?c{?_A?OC_CBC?__OAA__CF?_Cc?OAQ_C?c{??O?O?@?C_?O?W_O??_OG??SCO??F?_O?C_A@??Q_CO??f?C??S??A??I?_?_?O_W?CA?CC??OG?OS??a??_w??_O?c_??OG?QS??CO?Cf?O?_C?_?@?A?OA?_O?C?_CBO??C?_CC
G??A?OAAo???_C?_wO??C?_Cc@???OA?QSO???_C?c{???G_?A?A???_O?@?C_??GC?A?BC???G_O??_O??CA@??A__??GCO??F?_?G?CA??c?O?_?A@??Q_C?G??a??CwG_???C??S?CA????O?@OCGC????_?O_W@C????_O?__CA????OG?OS@?_???CO?CFG?C??
??_O?cc??O???A@?AQg??_???CO?Cf??G_?A?C?_C???_O?@?A?OA?_?GC?A??_C?_W??G_O??C?_CC??CA@???OA?OS??GCO???_C?_w?G?CA???_C?c_?_?A@???OA?QS?G??a???C?_Cf_?O????I?@???a?@????CG?_??Ac?O????I?@???FC?A???G?O?G?_CA
?@???_?G?_?OA__A???G?O?G?C?wCO????G?P???_c?P????C?@_??AAS?o????G?P???CCw?_?OO???GC@??_??O?GG???_AC??OC?C?OO???G?`??CB??_?OO?@?_?@??__?A?@@??_A??_?AA_?C?OO?@?C?@??CF??CO?A??GC@???Cc??AG?@??_AC???AQ_??o
?A??G?`????cwO?C??I?????_G_C?@??O?CG????ACA?OCO??_?I?????CGC?_WA??_G?O???_?@C?__@??O_?G???O?CA?OSA??CG?O???C?@?_CFO???_G?O???_G?C?c`???AC?@???AC??OAQo???CG?O???CG??_Cf@???c?A????@OC??O?C???Q?@????CGA?
?G?`???C_A????@O?_?O?W@?C?C?A???G?OCA??C?_?O?O?G??C?@?OG??S@??_?_A???G?O?a???x???_?a????@?A?_O?Cc???O?P????C?@?OG?AT???C?E????@?A?CO??f?_G???_?OO???G?_?A_?AC???A?@@???C?A??I?_CG???C?OO???G?C?ACB_?@???
C?AA??G??CA?CCO?C???A?@@??_??A@?AAc?@????_AA??G???a??_w_G????CO?A??G??CA?CcAC?????P??G?C???OG?QSCG?????o?A??G???a??cw??_GA??_?@O???O?_C?_???O_@??O?CG???G?OA?OC??CGA??C?@O???O?C?_CB?C??GA??_G?O?A???_C?
__?O?C?G?AC?@??G??A?OAA_?_?GA??CG?O?A???C?_CF??_GA???C@?A??O??C?_Cc??O_@???AC?@??G??A?OAQ_?CGA????`?A??O???_C?cw??I?@???c?A??_??@C??O???CG?_??AO?G?A???_O?@?C??I?@???C_A??C??@?_?O?W?G?O?G?_?_?O?C???G_O
??_?_?G?_?O?O?G?A???_OG??S?G?O?G?C?C?O??_??GCO??F??G?P???_?a???C?@??_O?C_?C?@_??A?AG???O?_?A@??Q_?G?P???C?E????_@??CO??fO???GC@???C?A?G_???C??S?G???_AC???A?@?_O???A??I?o???G?`????_A?GC????_?O_WO?@?_?@
???C?A?G_???CA?CC@??_A??_???O?GCA????OG?OSO?@?C?@????_A?GC????a??_wA??GC@?????a?G?C????_O?c_@??_AC?????P?_?A????OG?QSA??G?`?????E?G??_???CO?Cf?I?????_GA??_??@C??O?_C?_?CG????AC?G?A???_O?@?A?OA?_I?????
CGA??C??@?_?O?C?_CBG?O???_?@?O?C???G_O??C?_CC_?G???O?C?G?A???_OG??A?OAAg?O???C?@?O??_??GCO???_C?_wG?O???_GA???C?@??_O??C?_CcC?@???AC?G???O?_?A@???OA?QSG?O???CGA????_@??CO???_C?c{???@?O_???G?O_?O????I?
@???a???C?GO???_?GO?G????`?C???S_??@?OC???G?OC?O????I?@???FC??GA??_???G?O_?O??@?A?@?C?_O?C?G?A???C?@A?@???_?G?_?OA__?GA??C???G?OC?O??@?A?@??_F?_?@?O_????@O?CO????G?P???_c?O?C?GO????CG?AG????_?K???OQ_C
?@?OC????@O??o????G?P???CCw@_????AC?O?@??C?AA???@?_G?C??a?????GO@??_??O?GG???_AC??OC@C????A?_O?@???_AA???@?CG??_X?C???A??_A??G??_?OO?@?_?@??_c?A???@??O@??_??O?GG?C?O?C??OT??_??A??CA??G??C?OO?@?C?@??CF
@?C???AC?O???G??a??O?@?_G???c__?O???GO@???C??AG?@??_AC???AQ`??_??A?_O???G??E??O?@?CG???Cf??@_?_??AG?O??O?C??I?????_G_C???CO?O??@_?G??G?A??`?????O_OA?_?@C?C??AG?O??O??_?I?????CGC?_W?G?_?_?O?G?O??O?C@?A
???C??G_CC?C?A?A?@?C?@??@??O_?G???O?CA?OS?G?C?C?O?G?O??O??`?A????_?GC?_w?@?C_??A?@O??O???_G?O???_G?C?c_?C?AO??@?CG??G???O_?G???O_?A?QS?@??c??A?@O??O???CG?O???CG??_Cf?@?AC???@?O_??G??C_?O????I?_?A???_?
GO???_@A??C???Q?@????CGA??G?_@?A?_??@?OC??G???c?O????I?C?A?B??G?O_?@?O?C??@?C?C?A???G?OCA??C??_?GO?C?G?A??C?A?A?@???_?GA@??A_?G?OC?@?O??_?@??_?_A???G?O?a???w??I??_?@?O_??G??C?CO????G?OCA??c??CG?A??_@A
??C???O?P????C?@?OG?AS??I??C?@?OC??G???_?o????G?O?a??CwO?@??K?????O_?_G???_?OO???G?_?A_?G?C??a?????GO?O_???O?GG???_?O?@OCO?@??G_????OC?CG???C?OO???G?C?ACB?O?@@?C???A??c??G???_?OO?@???_O?__@??__?O???G?
AO?C???A?@@??_??A@?AA_O?@@??_??A??C_?G???C?OO?@???CO?CFO???GG?_???O_?_G????CO?A??G??CA?CcG???__?O???GO?O_????AG?@??_??A@?AQo???GG?C???OC?CG?????o?A??G???a??cx?A????@_?_??A??C@?O?C??I???A?C?_C?_?G????a
?A???G??O_@??O?CG???G?OA?OD?A????@C?C??A???`?O??_?I???A??_C?_WG?O??@?C?C?A??C??GA??_G?O?A???_C?___?G??C?A?A?@??A??_@??O_?G?@???OA?OSG?O??@??_?_A???_?GA??CG?O?A???C?_CF?I????@?C_??A??C@?O???_G?O?A???_C
?c_CG????_?Q???G??O_@???AC?@??G??A?OAQ_I????@??c??A???`?O???CG?O?A???C?_Cf?O_???G?O_???G??I?@???c?A??_??@C??O??GO???_?GO???_??`?C???Q?@??O??CA??G?_OC???G?OC???G??I?@???C_A??C??@?_?O?Y??_???G?O_?@??@?A
?@?C?C?A??_??@CA??CG?A???C?@A??_??_?G?_?O?O?G?A???_OG??U??C???G?OC?@??@?A?@??_?_A??C??@?a???wO_????@O?C??G??G?P???_?a???C?@??_O?C_GO????CG?A??_??_?K???O?P???A?C??OG?ASOC????@O??_?G??G?P???C?E????_@??C
O??f??AC?O?@??K??A???@?_G???_?O@C????_?A_???GO@??_?CO??G???_AC???A?@?_O???A??I?_?A?_O?@??G_?A???@?CG???C?O@?_???C?ACB?A??_A??GG?_??O?@?_?@???C?A?G_???CA?CC?@??O@??__?O??G?C?O?C???A?@?_O???A@?AA_A??CA?
?GG?C??O?@?C?@????_A?GC????a??_w?AC?O???GG?_??O?@?_G????CO@??_???CA?Cc??GO@???CC?A??@??_AC?????P?_?A????OG?QS?A?_O???GG?C??O?@?CG?????o@??C????a??cw_??AG?O????K??I?????_GA??_??@C??O?_C?_?O??@_?G????a?
?`?????O_@??O??CA??G?OA?OCC??AG?O????G_?I?????CGA??C??@?_?O?C?_CB?_?O?G?O??@?C@?A???C??GA??_??@CA???_C?__A?@?C?@???_?O_?G???O?C?G?A???_OG??A?OAA_C?O?G?O??@??`?A????_?GA??C??@?a???C?_CF_??A?@O????G?_G?
O???_GA???C?@??_O??C?_CcO??@?CG????_?O_?G???O_@???A?C??OG??A?OAQc??A?@O????G?CG?O???CGA????_@??CO???_C?cw
````
<!-- END-GRAPH -->

### gamma3_aut864.edges

<!-- BEGIN-GRAPH path="graphs/controls_243/gamma3_aut864.edges" n="243" edges="2673" sha256="99d82832ff2f114ab6cf8232ab9d609a111f2421599ad5dc59c1df6cca96ffe2" -->
````
~?BryMXSLR_A?cBC@AC_`WAP?HcAP[?_A?OC_CBC?__OAA__CF?GAc?_@Q_GAC{??_?O?A?C_?C?W_O??_OG??SCO??F?GG?C_CC??Q_GG??f?A??I??@??`?_A??I?W?AC?AA??GO?GK?A?_AAW??_O?HO??OG?cK??CO?HR?O?G@?O?@?C?_@?_O?G@?OBG??@?GA@
_??C?_@Cg??@?GA@W_??A?O@PA???G@?`cC??A?O@P[???G_?A?A???_O?@?C_??GC?A?BC???O_G??GO??@AC??C__??OCG??J?O?_?@C??P?G?O?CA??K_O?C?@?_?PW_G???A??`?AC????G?A_CCG???A??D?W@@????OO?G_CC????GG?_S@@????OO?GFO?C??
??_G?c`??O???AC?AQo??_???CG?Cf??OO?@?@?O@???GG?C?C?GC?_?OO?@?@?O@?W??_O_??@?O@A??A@A???_@?_K??COC??@?O@AW?G?@A???OC?`O?_?C@???GA?SK?G?@A???O?_DRO?_????c?A???P?A????AO?G??@o?C????C_A???R@?@???_?G?O?GCC
?C???O?_?G?_A`?@???C?G?O?G?wA_????G?`???Oc?I????C?A_??@ASAC????G?D???OCw?_?GO???_A@??G??O?_G???O@C??_C?C?GO???CA@??GB??O?__?@?_?C??GO?@?AA??_A??O?C@_?O?CC?@?C??_?GR??C_?A??_C@???CI??AO?@??OAC???A`_??c
?A??C?`????iW_?@??H?????GOO@?A??_?C_????C@@?_CC?@??H?????GOO@?WC??__?O???G?CA?GGA??OO?G???_?A@?_c?_?CC?O???G??a?GJG???G_?G???__?C?aK???CA?C???AA??OAKg???GC?G???CC??_EJ@???P?@????CGA??O?C???K?C????A_@?
?G?`???P?@?????gA??O?WA?A?C?@???O?OA@??@?G?G?O?_??@?@?G_??cA?A??_@???O?OA@??@Y???G?I????A?@?__?AH???_?`????@?C?OO?@e???G?I????A?@?CC?AJ?_G???O?G_???O?G?C_?AC???@?CA???@?C??Q?_CG???O?GC???O?G??cBO?@???
@?A@??O??@A?CCG?C???C?@C??G??C@?AAo?@???@?A@??O??@A??_w__????AG?C??_??A@?AcAA?????K??O?A???G_?ISCC????AG??_?C??A@?ACw??__A??_?AO???G?_C?_???OO@??O?@G???_?OA?OC??CCA??C?AO???G?C?_CB?@??O@??O_?_?C???_C?
_O?_?@?_?@A?A??O??A?OA@_@??O@??OC?C??_??C?_CR??G_@???CA?A??O??@?GAI??_OC???A@?@??G??C?_@`_?GC@????a?A??O??@?GAIW??I?A???K?C??G??AA??G???CG?G??CO?O?C???GG?C?C??I?A???G_?_?G??AA??G?W?O?_?G?O?O?O?@???_O_
??O?G?O?_?G?G?G?C???OGO??K?O?C?G?O?O?O?@???COC??R??G?Q???O?a???C?@??_O?@O?C?@G??@?AG???O?_?A@??`_?G?Q???O?E????_@??CO?@RG???OCC???@?A?GO???@??Q?_???GAA???C?@?_G???C??H?g???O?__??@?A?GO???@??Q?WO?@?_?@
???C?A?OO???@@?A@@??_A??_???O?G@@????__?GcO?@?C?@????_A?OO???@@?A@W@??GA@?????K?_?@????O_?IGC??_@C?????a?O?C????GO?`c@??GA@?????G_C?@????OC?IJ?K?????G_A??O??CC??_?_@?O?CO????CA?G?@???OO?A?A?_@?_G_????
GCA??O???__?C?C@?OBG?G???_?C?_?@???G_O??C?GAC_?_???O?A?O?C???_OG??A?_@Ag?G???C??_C?@???GCO???_GA?wO?_???GOA???A?A??OG??@?O@c@?A???C@?G???G?G?@C???_@?aSO?C???GOA???A?A??OG??@?O@Cx???C?OO???G?_O?_????a?
@???K???A?GG???_?OG?O????P?C???d????_OO???G?CO?C????E?@???JA??_@??O???_?GG?_??A?C?A?@?GG?A?_?@???A?CC?A???G?O?G?_Ca??C@??O???C?GG?C??A??_A?@?J?G?A?G_????@G?AG????O?Q???_P?_?@?_O????C_?@_????G?H???OK_G
?A?GC????@G?AG????O?Q???CPWC_????A@?G?A??C?C@???A?OG?A??Q?????G_C??G??O?O_???G@C??GC?c????A@?G?A???_?`???A?OG?A?Y?@???A??O@??G??O?GO?A?G?@??O`?C???@??GC??_??G?_G?@?_?C??GU?@???A??O@??G??O?GO?A?G?@??OF
C?C???C@?_???O??c??G?C?O_???K_O?O???O_A???@??AO?C??O@A???CQ__?_???`?C???O??C_?G??_OC???Gf??AO?G??C_?G??G?@??S?????O_GA???@G?_??AO?_??_?C??I?????GO_@?_?AO?G???c?G??G?@??O_????OCGA?W?_?_?_?G?O?_??_?CC?@
???C??OGAA?A?A?A?C?@?A??A??OO?_???O?@C?GK?C?C?C?G?O?C??C??__@????_?OGAAW?C?A_??C?CG??_???GO?_???__?A?HO?A?@O??A?A_??O???_G?O???OO?@?cK??_AC???_?g??C???GO?C???CC?A?HR?C?AA???@?G_??O??CG?O????K?G?@???O?
GG???_CA??@???S?@????COC??_?_?_AA???@?GC??O???g?O????G_G?@?B??O?G_?A?O?A??@?@?C?@???O?G@C??A??G?_O?@?G?@??C?C?A?C???G?_CA??@_?O?GC?A?O?A??@?@??_@???O?G@?_?AW??a??O?A?GO??O??@?@G????G?_AA??I??AG?@??GC@
??@???_?c????C?A?GG?CK??E??O?A?GO??O??@?@G????G?CAA??IWG?@??P?????_G?O_???O?GO???O?_?AG?_?C??K?????O_?GO???G?_G???G?O?@_CG?@??P?????CG?OC???O?GO???O?C?AGB?O?CA?A???A??I??G???G?G_?@???_G?GG@??OG?G???G?
CG?C???C?CA??_??AC?CC_O??a?A???A??I??G???G?GC?@???CG?GJO???GG?G???OO?GG????AO?A??G??@C?CPG???__?_???GG?__????@G?@??_??CA?AKo???GG?G???OO?GG????AO?A??G??@?_?pY?A????A_?_??C??CC?G?C??H???C?A?O@?G?G????I
?A???O??OOC??O?C_???O?G@?_E?A????AC?C???_??__G??_?H????_A?O@?WG?O??@?@?@?C??A??_A??OG?O?A???OA?G__?G??C?C?C?A??@??O@??G_?G?@???G@?_SG?O??@?@?@??_?A??CA??OG?O?A???OA?GF?P????A?C_??@??CA?G???_O?G?@???_C
?c_@_????G?Q???_??OGC???A@?C??_??A?OAQ_P????A??c??@???a?G???CO?G?@???C?_Cf?GO???O?__???G??`?A???K?A??O??C@??_??_G???G?OO???_??S?@???a?@??G??AC??O?_GO???O?CC???G??D?A???G_A??O???`??C?X??_???G?_G?C??C?A
?A?C?A?C??O??@@A??C_?A???C?AC??O??O?G?G?O?G?O?@???__G??T??C???G?CG??_??_A?A??_A??_?O??@@A???wOO????AO?C??G??G?H???G?a???@?A??OG?C_GG????@G?A??_??_?c???_?P???C?@??G_?ASOO????AO??_?G??G?H???G?E???@?A??O
G??f??AA?_?C??a??C???C?GG???G?_AC????_?@_???GGA??O?AG??O???OCC???C?A?GO???A??a?_?AA?C??_?E???_???_GG???G?CA?_???C?@CB?C??GA??OG?_??G?@?O?C???C?A?__???CC?CA?A??_@??G_?O??_?C?G?A???A?@?OO???AA?A@_?_?GA?
?OG?C??G?@?O??_???_A?CC????__?aW?A@?_???_G?O??_?C?OG????@O@??O???@A?AI??G_A???AC?@??A??O@C?????`?_?@????_G?KK?A@?C???CG?O??C??_OG????@O@??O???@A?AIW_??@G?O????H??I?????_OA??O??@@??O?OC?_?O??C_?G????c?
?`?????OG@??G??CC??G?GA?OCC??@G?O????H??I?????COA??O??@@??O?O?_CB?_?_?_?_??@?AC?C???C??_A??G??A@@???OC?_GA?A?A?A???_?GO?O???O?A?G?C???G__??@?OAC_C?C?C?C??@?A?_?_???_?CA??G??A@@???O?_CJG??C?@_????_?G_?
O???O_C???A?C??__??C?GAP_??A?CO????O?_O?G???GOA???@?A??OO??A?_@Kg???_@C????C?GC?O???OC?_??A??_?CC???_GAPW
````
<!-- END-GRAPH -->

### gamma4_aut3888.edges

<!-- BEGIN-GRAPH path="graphs/controls_243/gamma4_aut3888.edges" n="243" edges="2673" sha256="ae530a319df0338d0d48e7ca993b25b9ccbbaa57133fe46251cfd19765dbd37e" -->
````
~?Br{S{aSf_A?cBCCAA__wCc?QS?c{?_A?OC_CBC?__OAA__CF?_Cc?OAQ_C?cy??_?G?A?E??C?W_O??_OG??SCO??F?O_?C_@A??Q_OC??f?C??S??A??I?_?_?O_W?AC?CC??GO?OS?A?_?_w??O_?c_??GO?QS??OC?Cf?_?OC?_?A?@?OA?_C?O?_CB_??A?_CC
O??@?OAAc??A?C?_wO??C?_Cc@???OA?QSO???_C?cx???_O?C?C???OG?A?D???CO??_BC???G_O??_O??CA@??A__??GCO??F?G?_?AC??c?_?O?@A??Q_G?C?A?_?CwG_???C??S?CA????O?@OCGC????_?O_WC@????O_?__AC????GO?OS?`????OC?CF_?@??
??O_?ca??_???@A?AQc?@????OC?Cf??_G?C?A?_C???O_?A?@?OA?_?CG??_A?C?_W??_G_??A?_CC??ACA???GA?OS??CGC??A?C?_w?G?CA???_C?c_?_?A@???OA?QS?G??a???C?_Cf_?O????I?@???a?@????CG?_??Ac?O????I?@???FC?A???G?O?_?GCA
?@???_?G?O?_A__A???G?O?C?G?wCO????G?S???Gc?P????C?@O??CAS?o????G?O_??GCw?_?OO???G@C??_??O?GG???_CA??OC?C?OO???G@?_?CB??_?OO?@?G?C??__?A?@@??_C??O?AA_?C?OO?@?G??_?CF??CO?A??GC@???Cc??AG?@??_AC???AQ_??o
?A??G?`????cwO?C??I?????G__C?@??O?CG????CAA?OCO??_?I?????GCC?_WA??_G?O???_?@C?__@??O_?G???O?CA?OSA??CG?O???C?@?_CFO???_G?O???G_?C?c`???AC?@???CA??OAQo???CG?O???GC??_Cf@???c?A????@OC??O?C???Q?@????CGA?
?G?`???C_A????@O?_?O?WC?@?C?A???G?OAC??C?O?_?O?G??C?@?GO??S?_@??_A???G?OA?_??{???G?a????@?A?O_?Ca???_?P????C?@?GO?AS_??G?E????@?A?OC??f?G_???_?OO???G?O?C_?CA???A?@@???C?@??Q?_GC???C?OO???G?O??cBG?C???
C?AA??G??AC?CC_?A???A?@@??_??@A?AAg??_???_AA??G??A?_?_w_G????CO?A??G??CA?CcAC?????P??G?C???OG?QSCG?????o?A??G???a??cw??G_A??_?@O???_?OC?_???_O@??O?CG???O?GA?OC??GCA??C?@O???C?O?_CB?C??GA??_G?O?A???_C?
__?O?C?G?AC?@??G??A?OAA_?_?GA??CG?O?A???C?_CF??G_A???C@?A??_??A?_Cc??_O@???AC?@??O??@?OAQ_?GCA????`?A??C??A?C?cw??I?@???c?A??_??@C??O???CG?_??AO?G?A???_O?@?C??I?@???C_A??C??@?_?O?W?G?O?_?G?_?O?@???_O_
??_?_?G?O?_?O?G?C???OGO??S?G?O?C?G?C?O?@???COC??F??G?S???G?a???@?C??O_?C_?C?@O??C?AG???_?O?@A??Q_?G?O_??G?E???@??_?OC??fO???G@C???C?A?_G???A??c?G???_CA???A?@?O_???@??Q?o???G@?_???_A?CG???A??C_WO?@?G?C
???C?A?_G???AC?CC@??_C??O???O?GAC????GO?OSO?@?G??_???_A?CG???A?_?_wA??GC@?????a?G?C????_O?c_@??_AC?????P?_?A????OG?QSA??G?`?????E?G??_???CO?Cf?I?????G_A??_??C@??_?OC?_?CG????CA?G?A???O_?A?@?OA?_I?????
GCA??C???`??C?O?_CBG?O???_?@?O?C???G_O??C?_CC_?G???O?C?G?A???_OG??A?OAAg?O???C?@?O??_??GCO???_C?_wG?O???G_A???C?C??G_??A?_CcC?@???CA?G???O?O?CA???GA?QSG?O???GCA????_?_?GC??A?C?c{???@?_O???G?O_?O????I?
C???I???C?OG???_?GO?G????`?A???c_??@?CO???G?OC?O????I??_??JC??GC??O???G?O_?O??@?A?C?@?_O?C?O?@???C?@A?@???_?G?O?_A__?G?_?O???G?OC?O??@?A??_@?F?_?@?O_????@O?CO????G?P???_c?O?C?GO????CG?AG????_?K???OQ_C
?@?OC????@O??o????G?P???CCw@_????CA?O?@??C?AA???@?G_?C??a?????OG@??_??O?GG???_CA??OC@C?????a?O?@???_AA???@?GC??_X?C???A??_A??G??_?OO?@?_?@??_c?A???@??O@??_??O?GG?C?O?C??OT??_??A??CA??G??C?OO?@?C?@??CF
@?C???CA?O???G??a??O?@?G_???c__?O???OG@???C??AG?@??_CA???AQ`??_???a?O???G??E??O?@?GC???Cf??@_?_??AG?O??O?C??I?????_G_C???CO?O??@_?G??G?A??`?????O_OA?_?@C?C??AG?O??O??_?I?????CGC?_W?G?_?O?_?G?O??O?C@?A
???@??__CC?C?A?@?A?C?@??@??O_?G???_?AA?OS?G?C?O?C?G?O??O??`?A???@??CC?_w?@?CO??C?@O??O???_G?O???G_?C?c_?C?AG??A?CG??G???O_?G???_O?A?QS?@??o???_@O??O???CG?O???GC??_Cf?@?AC???@?_O??_??@_?O????I?O?C???_?
GO???_A@??A???a?@????CG@??O?_@?A?_??@?CO??C??@C?O????I?O??_B??G?O_?@?_?A??C?@?C?A???G?OAC??C??_?GO?C?O?@??A?C?A?@???_?G@A??A_?G?OC?@?C?A???_@??_A???G?OA?_??w??I??_?@?O_??G??C?CO????G?OCA??c??CG?A??_@A
??C???O?P????C?@?OG?AS??I??C?@?OC??G???_?o????G?O?a??CwO?@??K?????_O?G_???_?OO???G?O?C_?G?C??a?????OG?_O???O?GG???_?G?AOCO?@??G_????CO?GC???C?OO???G?O??cB?O?@@?C???A??c??G???_?OO?@???_O?__@??__?O???G?
AO?C???A?@@??_??A@?AA_O?@@??_??A??C_?G???C?OO?@???CO?CFO???GG?_???_O?G_????CO?A??G??AC?CcG???__?O???OG?_O????AG?@??_??@A?AQo???GG?C???CO?GC?????o?A??G??A?_?cx?A????@_?_??A??C@?O?C??I???A?C?_C?_?G????a
?A???G??O_@??O?CG???G?OA?OD?A????@C?C??A???`?O??_?I???A??_C?_WG?O??@?C?A?C??@??_A??_G?O?C???OC?___?G??C?A?@?A??C??O@??O_?G?A???GA?OSG?O??@??_A??_?@??CA??CG?O??_??O?_CF?I????@?CO??C??@C?O???_G?O?C???OC
?c_CG????_?P???O??_O@???AC?@??O??@?OAQ_I????@??o???_?@?_O???CG?O??_??O?_Cf?_O???G?O_???G??I?C???K?A??G??CA??_??OG???_?GO???_??`?A???a?@??_??A@??O?_CO???G?OC???G??I??_??G_A??G???a??C?[??O???G?O_?@??@?A
?C?@?C?A??G??CAC??CO?@???C?@A??_??_?G?O?_?O?G?C???OGO??S_?O???G?OC?@??@?A??_@??_A??G???a?_??wO_????@O?C??G??G?P???_?a???C?@??_O?C_GO????CG?A??_??_?K???O?P???A?C??OG?ASOC????@O??_?G??G?P???C?E????_@??C
O??f??CA?O?@??K??A???@?G_???_?OC@????O?C_???OG@??_?CO??G???_CA???A?@?O_???@??Q?_??a?O?@??G_?A???@?GC???C?O?`????O??cB?A??_A??GG?_??O?@?_?@???C?A?G_???CA?CC?@??O@??__?O??G?C?O?C???A?@?_O???A@?AA_A??CA?
?GG?C??O?@?C?@????_A?GC????a??_w?CA?O???GG?_??O?@?G_????COC??G???AC?Cc??OG@???CC?A??@??_CA?????P?O?C????GO?QS??a?O???GG?C??O?@?GC?????o?_?G???A?_?cw_??AG?O????K??I?????_GA??_??@C??O?_C?_?O??@_?G????a?
?`?????O_@??O??CA??G?OA?OCC??AG?O????G_?I?????CGA??C??@?_?O?C?_CB?O?_?G?O??@?C@?A???@??_A??_??C@C???OC?__@?A?C?@???_?O_?G???_?A?G?A???O_O??@?OAA_O?C?G?O??@??`?A???@??CA??C???`?_??O?_CFO??C?@O????G?_G?
O???G_A???C?C??G_??A?_CcG??A?CG????_?O_?G???_O@???A?A??_O??@?OAQo???_@O????G?CG?O???GCA????_?_?GC??A?C?cw
````
<!-- END-GRAPH -->

### new243_trade_aut108.edges

<!-- BEGIN-GRAPH path="graphs/controls_243/new243_trade_aut108.edges" n="243" edges="2673" sha256="f49476e0726074e3d6328466594b7f32917b00be719a24eb27427f6cba927b2e" -->
````
~?Br{S{aSf_A?cBCCAA__wCc?QS?c{?_A?OC_CBC?__OAA__CF?_Cc?OAQ_C?c{???@O???c_??@W_?@?_O?C?SC?@?F?_?@C_A??_Q_C?@?f?K??C??a??A?_G_??_X?C??CC_?O??OT??_??_wG?_??c__?O??QSG?C??Cf??@_C?_???a?OA?_?@C?_CB?@?C?_CC
?C?A?OAA_@??_C?_w?@?C?_Cc??_?OA?QS?@??_C?c{?A??_???I?@??O???c_A??C???JC?A??_?@?_O?G?A??_A__A??C?@?F?a???C??Gc?P???A??_Q_E????_?GCw?_?O?K??C??A?@?CO??OC?C?O?G_??_W?C?AG?_??__?A?@_?O??OS??_AG?C??CF??CO?
G?_??c_??P?C?A??AQ_??o?G?C??CfA??_???K?_C?@??O???a?OA?a??C???G_C?_WA??_?@?C?_CC?G?A??_?OA?OSA??C?@??_C?_y???C??G?_C?c`???A??_?OA?QU????_?G?C?_Cf_???O??_GA@??A???@??AC?G_??C???O??CGA@???C??O??_?@?OG??A
??G??O?C?G_??__?O??C?@?OG??WC??O??_GA??G???O?@??AC?G?C????_?O??CGA??G???A_??@???_?A@???@O??C???O?@C???AC??@???C?A@???O?_??@?C???A@??@?A???_?O???G_??O?C??@??_??A@???A?C?@???_?A??G??@?A?C???O?@??_??a??_
@???C?A??G??W??S??_G?@???O?????@O?AC??_??@???C??O_?CG?@???O???W?O?__?@??G??A?????G?OO?C??_??@?????O?CC?@??G??A??????O?__G???G?O??????@?AAC???C?@???????O?CCG???G?O?????A@??C???A??C@?A???@C??A???@??AC?@
???a@???_??A???`?A???WA@??C??O??_?@?__???G_??O?@??A??_AA???A@???_?O??C?@?CC??A??G??_?A??C@?aq???@??_??O?@??AC?PX???A??G??C?A???`?EU??????OG?A_??@???_?sOO???@C??I???_??A?BP@????OG?AC??@???C?SoO????A@A?
C???G?_??O??????@C@?A???_?O??G????_?A@A??_??G?C??O????W?O?@A?C?@???_?C??_???@??_G?O?_??A??O?A????O?@A??_@???C??_?C??@???O??A_?C@??_??C???C???G??@O?AC??O??A???@???O??AC??`??C???_???@???O?O?__?@??A?As??
??_??@?@?AA??_??G?JO???@???O?O?CC?@??A?AS_????G?O??A?CC@??????O?????_?G??@?AAC??????G????_G?O??A??_`??????O????W??_GA@??C???Ah_??G__????AC?G_??O???Ma??CAA?????CGA@???_??ALC??GCC????_?@?OG??_?A?_??CAs?
O???O?C?G_??O?@?O??A@Y?G???C?@?OG??C?A?C???aS_O????_GA??G??_?A@????A??????AC?G?C??A??G_????G????_?CGA??G??C?A@????A????B@???_?A@??S????@????A???C???O?@C??I????C????@???`???C?A@??O_???@????A???W@?C???A
@A?C??GCh????__???_?O???G_G?O?C?U_???AA???@??_??A@A??_?G?l????CC??@???_?A??GO?_??__???aq???C???O?@??_G?O??OO???PX???@???C?A??GO?C??CC???EU?????_G?@???O??A_??_?CA??sO???AC??_??@???I??A??OG?BP????CG?@??
?O??AC??C??a??So???_?@??G??A?A?C????@???O????O?C??_??@?@?A????C???G????c?@??G??A?A??_???@???O????W_G???G?O??A?C??GKgC?C?????AC???C?@???G?O?CCU?O?O?????CG???G?O??A??_?GGk?_?_????C???A??@C?GO??A?G_QOa??
???GA???@??CA?_G??@?_OHGP?????_C_??A??@?_GO??A?GCQOE?????GBC??O??G?C?GO????I?B?_P?g@_G?O?@??C??OC@????CG?gA@_E?aC??_?O??G??_GO????I?B?CP?K@CG??_?A??@C?G?A??_GOO??C??c??`G?O?@??CA?_?@??O_GG??A??Q??S__C
?A??@?_G?A??CGOO???_?C_?DGWA_??C???G?@A??OCP???C?GcC?A??I???O??C??_G?@?P_???OCAOO?GCAC???_??G?@A??O?p????_GC__A?Y?C???_?G???GOS?A?G?AOa@?????P?A???O?_???_GI?@?_?@GPC?????M??_??C?G???GOO_A?G?AOE@?????R
A?C?C???G?@??OO?@?AGB?_@?k@???G?O?O??C??_?@@??_?K?gA?_EO_??A??_?_??G?@??OO?@?AGB?C@?K`?????A_?@C??O??@?G?O?_@AW@_GD??????@O?CA??G??C?_?G?OC@gCO_E??????AC?@?_?O??@?G?O?C@AW@CG@_?????O?_G?C??O??@AI?_?_?
???CGc??A??@?AC??O?@???_KGA?A?????SAO??GC?O?CG??_?O??@AI?C?C?????gC_?A?W?A?C@C???A?@?G?SOAC?AA??@??@??O?@?ACA???@?C?_?IG@A?@@??C??C??K?A??`?_??A?@?G?OoA?_AA??@??@??R@A??C???A??@CD?K@???G?R?_@ACO???_G?
?O???G??_OoCO_??C?@gA?_GP???@A???_??A??@?`_G`???G?R?C@A?o????GO??_?A??@??c_?CG_?PO??C????????_G??O?@??C??QO?A_O?KG??A???????_GO??C?A??@??Cc??gC?PO???_??????X??O??_?A??@C?????I?G?SOQC??Q??OA_?@??A??G??
_O????CGC?@P@GO?@G?@?L??O??C?A??@?_????I?G?OoQ?_?Q??OAW?@A??S???_??@G???CAA?G?AOa?AOO????C@??I???O??C_???A@@?_?@GP?@GG??C?@A??O_??C??@G????aA?G?AOE?AOO??B??@AA?C???_?G?GD?KO???IGB?_?AC??????_GG?O??A?C
?C?oCP???CK?gA??GO?????@AA??_??C?G?G@_Go???IGB?C?A?_????@??OO?_?_??@?`C_?A?_GO???C?????AG?C??GG?O?O??C?SAO?@?O_G???A?????@__@??OO?C?C??@?D?c?A?CGO????_????AGY???G??A_?@C???@C_aG?OC_?????????A?G??C???I
??_O???_QAK?@?Q??????????GE???G??AC?@?_??@?cEG?O?c?????????A?WO??@?A?C@??_???G??@S?ACO?AO?OAO@??OG??C?@?AC??O???_??CI?@AG?@G?G@GC??KO??@?A??`??C???G??@O_A?o?AO?OAO@??R?O?G??A?C@C??C@?GDG?O??CAGB???a??
???@?C???G?O_O??O_C?s?@???OK?g??AG?????O?G??A??`?_??`?G@g?O???aGB???E???????@C?GO??_???O?_??__?G_CP?AH?G????????CA?_G??O???G?O??OO?_OAK?@c?_??????_?@?_GO??C???O?C??CC?GC?p?AH?G??????W?G?C?GO??_?A?AOa?
????G?O@S?????Q??OA?C??OC@??A??G?HAG????C?@?`O????@G?@?K?G??_GO??C?A?AOE?????G?O@O_????Q??OAW?@C?G?A??C??O?WCAGD_G@?@?A@_???a??????CA?_?@??A??G?gA@_EO_C?C?@CO???P??????@?_G?A???_?O?W?aG@cG@?@?A@C???E?
????C???G?@A??S??@AWC?GD?K?A??G??K???CO???O??C??_G?@O??_L?OC?oCO?G?C??CO???P????_??G?@A??O_?@AW?_G@_G_A??G??G_???o????_?G???GOO?_?????_`C_?A?_?P??H?G????A??O?_???_GG?O?????OSAO?@?O?K??c?_????@?_C?G???
GOO?C?????CD?c?A?C?P??H?G????A?[???G?@??OO?_??AAO_@???Aa?G?????A?Q???AO??C??_?@@?A???GHA?_???IGC??????G@G???K_??G?@??OO?C??AAOC@???AE?G?????A?Q???AW@C??O??@???S?a??Q??G??@CAA???????AOP???CA??G??C???I?
P??H??_??CA@@???????@GK??C@?_?O??@???O_E??Q??G??@?aA???????AOP??BG?C??O??@?A?C?_P?W@_GD?@O?????_G??AC???C??O?@???_?G?OA@_D?aC?o?`?????AC???GO???G??_?O??@?A??_CP?W@CG@_@O?????CG??A?_???@C???A?@???O?_C?
????`C`AA?_G??GG??????AGCA???@?C???G?OA?????SAS@@?O_??__??????@_`?_??A?@???O?C?_????D?dAA?CG??GG??????AGW
````
<!-- END-GRAPH -->

### new243_trade_aut108_b.edges

<!-- BEGIN-GRAPH path="graphs/controls_243/new243_trade_aut108_b.edges" n="243" edges="2673" sha256="40877e459d332aae0e2d57c083c76457d8ac297f92be404d5add3f4ba345bac0" -->
````
~?Br??????????????????????????????????????????????????????????E_a??YAG?AcE???sCO??YAG??S_o??_qC??ABGO??CU?_???E_a???BOP???AcE????E_a????YAG???AcE????_qC????OXA????CU?_??a??s???AG?BO???E??S_???CO?E_???
AG?BO????o?Ac???AC?CE????GO?OW???A?_?a_???DC?C@sCO?EA?ACYAG?@__?`S_o??d??K?sCO?Ao?COBOP??D_?G_S_o??Cg?@cEO_??Ao?CQBGO???k?@CaoC??C@g_??E_a??OeA???YAG??`KC??AcE??@_d????sCO?COU????YAG?@CD_???S_o??@_d??
?_qC???aAo??ABGO??@CD_??CU?_???C@gcO?E_????ACoQG?BO?????`KCo?Ac?????KCgCO?E_????COU?P??Y?????G_k?o?Ac?????@_dO_?_o?????COUGO?OW?????@CDoC?CS????_???O??_GA@??A???@??AC?G_??C???O??CGA@???C??O??_?@?OG??A
??G??O?C?G_??__?O??C?@?OG??WC??O??_GA??G???O?@??AC?G?C????_?O??CGA??G???A_??@???_?A@???@O??C???O?@C???AC??@???C?A@???O?_??@?C???A@??@?A???_?O???G_??O?C??@??_??A@???A?C?@???_?A??G??@?A?C???O?@??_??a??_
@???C?A??G??W??S??_G?@???O?????@O?AC??_??@???C??O_?CG?@???O???W?O?__?@??G??A?????G?OO?C??_??@?????O?CC?@??G??A??????O?__G???G?O??????@?AAC???C?@???????O?CCG???G?O?????A@??C???A??C@?A???@C??A???@??AC?@
???a@???_??A???`?A???WA@??C??O??_?@?__???G_??O?@??A??_AA???A@???_?O??C?@?CC??A??G??_?A??C@?aq???@??_??O?@??AC?PX???A??G??C?A???`?EU??????OG?A_??@???_?sOO???@C??I???_??A?BP@????OG?AC??@???C?SoO????A@A?
C???G?_??O??????@C@?A???_?O??G????_?A@A??_??G?C??O????W?O?@A?C?@???_?C??_???@??_G?O?_??A??O?A????O?@A??_@???C??_?C??@???O??A_?C@??_??C???C???G??@O?AC??O??A???@???O??AC??`??C???_???@???O?O?__?@??A?As??
??_??@?@?AA??_??G?JO???@???O?O?CC?@??A?AS_????G?O??A?CC@??????O?????_?G??@?AAC??????G????_G?O??A??_`??????O????W??_GA@??C???Ah_??G__????AC?G_??O???Ma??CAA?????CGA@???_??ALC??GCC????_?@?OG??_?A?_??CAs?
O???O?C?G_??O?@?O??A@Y?G???C?@?OG??C?A?C???aS_O????_GA??G??_?A@????A??????AC?G?C??A??G_????G????_?CGA??G??C?A@????A????B@???_?A@??S????@????A???C???O?@C??I????C????@???`???C?A@??O_???@????A???W@?C???A
@A?C??GCh????__???_?O???G_G?O?C?U_???AA???@??_??A@A??_?G?l????CC??@???_?A??GO?_??__???aq???C???O?@??_G?O??OO???PX???@???C?A??GO?C??CC???EU?????_G?@???O??A_??_?CA??sO???AC??_??@???I??A??OG?BP????CG?@??
?O??AC??C??a??So???_?@??G??A?A?C????@???O????O?C??_??@?@?A????C???G????c?@??G??A?A??_???@???O????W_G???G?O??A?C??GKgC?C?????AC???C?@???G?O?CCU?O?O?????CG???G?O??A??_?GGk?_?_????C???A??@C?GO??A?G_QOa??
???GA???@??CA?_G??@?_OHGP?????_C_??A??@?_GO??A?GCQOE?????GBC??O??G?C?GO????I?B?_P?g@_G?O?@??C??OC@????CG?gA@_E?aC??_?O??G??_GO????I?B?CP?K@CG??_?A??@C?G?A??_GOO??C??c??`G?O?@??CA?_?@??O_GG??A??Q??S__C
?A??@?_G?A??CGOO???_?C_?DGWA_??C???G?@A??OCP???C?GcC?A??I???O??C??_G?@?P_???OCAOO?GCAC???_??G?@A??O?p????_GC__A?Y?C???_?G???GOS?A?G?AOa@?????P?A???O?_???_GI?@?_?@GPC?????M??_??C?G???GOO_A?G?AOE@?????R
A?C?C???G?@??OO?@?AGB?_@?k@???G?O?O??C??_?@@??_?K?gA?_EO_??A??_?_??G?@??OO?@?AGB?C@?K`?????A_?@C??O??@?G?O?_@AW@_GD??????@O?CA??G??C?_?G?OC@gCO_E??????AC?@?_?O??@?G?O?C@AW@CG@_?????O?_G?C??O??@AI?_?_?
???CGc??A??@?AC??O?@???_KGA?A?????SAO??GC?O?CG??_?O??@AI?C?C?????gC_?A?W?A?C@C???A?@?G?SOAC?AA??@??@??O?@?ACA???@?C?_?IG@A?@@??C??C??K?A??`?_??A?@?G?OoA?_AA??@??@??R@A??C???A??@CD?K@???G?R?_@ACO???_G?
?O???G??_OoCO_??C?@gA?_GP???@A???_??A??@?`_G`???G?R?C@A?o????GO??_?A??@??c_?CG_?PO??C????????_G??O?@??C??QO?A_O?KG??A???????_GO??C?A??@??Cc??gC?PO???_??????X??O??_?A??@C?????I?G?SOQC??Q??OA_?@??A??G??
_O????CGC?@P@GO?@G?@?L??O??C?A??@?_????I?G?OoQ?_?Q??OAW?@A??S???_??@G???CAA?G?AOa?AOO????C@??I???O??C_???A@@?_?@GP?@GG??C?@A??O_??C??@G????aA?G?AOE?AOO??B??@AA?C???_?G?GD?KO???IGB?_?AC??????_GG?O??A?C
?C?oCP???CK?gA??GO?????@AA??_??C?G?G@_Go???IGB?C?A?_????@??OO?_?_??@?`C_?A?_GO???C?????AG?C??GG?O?O??C?SAO?@?O_G???A?????@__@??OO?C?C??@?D?c?A?CGO????_????AGY???G??A_?@C???@C_aG?OC_?????????A?G??C???I
??_O???_QAK?@?Q??????????GE???G??AC?@?_??@?cEG?O?c?????????A?WO??@?A?C@??_???G??@S?ACO?AO?OAO@??OG??C?@?AC??O???_??CI?@AG?@G?G@GC??KO??@?A??`??C???G??@O_A?o?AO?OAO@??R?O?G??A?C@C??C@?GDG?O??CAGB???a??
???@?C???G?O_O??O_C?s?@???OK?g??AG?????O?G??A??`?_??`?G@g?O???aGB???E???????@C?GO??_???O?_??__?G_CP?AH?G????????CA?_G??O???G?O??OO?_OAK?@c?_??????_?@?_GO??C???O?C??CC?GC?p?AH?G??????W?G?C?GO??_?A?AOa?
????G?O@S?????Q??OA?C??OC@??A??G?HAG????C?@?`O????@G?@?K?G??_GO??C?A?AOE?????G?O@O_????Q??OAW?@C?G?A??C??O?WCAGD_G@?@?A@_???a??????CA?_?@??A??G?gA@_EO_C?C?@CO???P??????@?_G?A???_?O?W?aG@cG@?@?A@C???E?
????C???G?@A??S??@AWC?GD?K?A??G??K???CO???O??C??_G?@O??_L?OC?oCO?G?C??CO???P????_??G?@A??O_?@AW?_G@_G_A??G??G_???o????_?G???GOO?_?????_`C_?A?_?P??H?G????A??O?_???_GG?O?????OSAO?@?O?K??c?_????@?_C?G???
GOO?C?????CD?c?A?C?P??H?G????A?[???G?@??OO?_??AAO_@???Aa?G?????A?Q???AO??C??_?@@?A???GHA?_???IGC??????G@G???K_??G?@??OO?C??AAOC@???AE?G?????A?Q???AW@C??O??@???S?a??Q??G??@CAA???????AOP???CA??G??C???I?
P??H??_??CA@@???????@GK??C@?_?O??@???O_E??Q??G??@?aA???????AOP??BG?C??O??@?A?C?_P?W@_GD?@O?????_G??AC???C??O?@???_?G?OA@_D?aC?o?`?????AC???GO???G??_?O??@?A??_CP?W@CG@_@O?????CG??A?_???@C???A?@???O?_C?
????`C`AA?_G??GG??????AGCA???@?C???G?OA?????SAS@@?O_??__??????@_`?_??A?@???O?C?_????D?dAA?CG??GG??????AGW
````
<!-- END-GRAPH -->

### new243_trade_aut162.edges

<!-- BEGIN-GRAPH path="graphs/controls_243/new243_trade_aut162.edges" n="243" edges="2673" sha256="96d91c64cc51528b27fa80e6ae351e228cd3220f2a284a4aedb45663e07eb93f" -->
````
~?Br????????????????????????????????????????????????????????????AGJ??KCg?AGJ??GR@??_LC??GR@??AGJ???KCg??AGJ??@W?AG?Cg?@_?@W?AG?B@?@A??g_?_G?B@?@A??@W?AG??Cg?@_??@W?AG???AGJ?????KCg????AGJ?????GR@?????
_LC?????GR@?????AGJ??????KCg?????AGJ????????BOP??P@W?DGK??KCg?BOP??P@W?ABGO?GR@??Gk@?C@g_?ABGO?GR@??BOP??P@W??DGK??KCg??BOP??P@W??P??Y@W?AG?@_?DGd??K??P??Y@W?AG?@A?ABWG?GO?C@?@Dg_?_G?@A?ABWG?GO??P??Y@
W?AG??@_?DGd??K???P??Y@W?AG???BOP??P@W????DGK??KCg????BOP??P@W????ABGO?GR@?????Gk@?C@g_????ABGO?GR@?????BOP??P@W?????DGK??KCg?????BOP??P@W??????_???O??_GA@??A???@??AC?G_??C???O??CGA@???C??O??_?@?OG??A
??G??O?C?G_??__?O??C?@?OG??WC??O??_GA??G???O?@??AC?G?C????_?O??CGA??G???A_??@???_?A@???@O??C???O?@C???AC??@???C?A@???O?_??@?C???A@??@?A???_?O???G_??O?C??@??_??A@???A?C?@???_?A??G??@?A?C???O?@??_??a??_
@???C?A??G??W??S??_G?@???O?????@O?AC??_??@???C??O_?CG?@???O???W?O?__?@??G??A?????G?OO?C??_??@?????O?CC?@??G??A??????O?__G???G?O??????@?AAC???C?@???????O?CCG???G?O?????A@??C???A??C@?A???@C??A???@??AC?@
???a@???_??A???`?A???WA@??C??O??_?@?__???G_??O?@??A??_AA???A@???_?O??C?@?CC??A??G??_?A??C@?aq???@??_??O?@??AC?PX???A??G??C?A???`?EU??????OG?A_??@???_?sOO???@C??I???_??A?BP@????OG?AC??@???C?SoO????A@A?
C???G?_??O??????@C@?A???_?O??G????_?A@A??_??G?C??O????W?O?@A?C?@???_?C??_???@??_G?O?_??A??O?A????O?@A??_@???C??_?C??@???O??A_?C@??_??C???C???G??@O?AC??O??A???@???O??AC??`??C???_???@???O?O?__?@??A?As??
??_??@?@?AA??_??G?JO???@???O?O?CC?@??A?AS_????G?O??A?CC@??????O?????_?G??@?AAC??????G????_G?O??A??_`??????O????W??_GA@??C???Ah_??G__????AC?G_??O???Ma??CAA?????CGA@???_??ALC??GCC????_?@?OG??_?A?_??CAs?
O???O?C?G_??O?@?O??A@Y?G???C?@?OG??C?A?C???aS_O????_GA??G??_?A@????A??????AC?G?C??A??G_????G????_?CGA??G??C?A@????A????B@???_?A@??S????@????A???C???O?@C??I????C????@???`???C?A@??O_???@????A???W@?C???A
@A?C??GCh????__???_?O???G_G?O?C?U_???AA???@??_??A@A??_?G?l????CC??@???_?A??GO?_??__???aq???C???O?@??_G?O??OO???PX???@???C?A??GO?C??CC???EU?????_G?@???O??A_??_?CA??sO???AC??_??@???I??A??OG?BP????CG?@??
?O??AC??C??a??So???_?@??G??A?A?C????@???O????O?C??_??@?@?A????C???G????c?@??G??A?A??_???@???O????W_G???G?O??A?C??GKgC?C?????AC???C?@???G?O?CCU?O?O?????CG???G?O??A??_?GGk?_?_????C???A??@C?GO??A?G_QOa??
???GA???@??CA?_G??@?_OHGP?????_C_??A??@?_GO??A?GCQOE?????GBC??O??G?C?GO????I?B?_P?g@_G?O?@??C??OC@????CG?gA@_E?aC??_?O??G??_GO????I?B?CP?K@CG??_?A??@C?G?A??_GOO??C??c??`G?O?@??CA?_?@??O_GG??A??Q??S__C
?A??@?_G?A??CGOO???_?C_?DGWA_??C???G?@A??OCP???C?GcC?A??I???O??C??_G?@?P_???OCAOO?GCAC???_??G?@A??O?p????_GC__A?Y?C???_?G???GOS?A?G?AOa@?????P?A???O?_???_GI?@?_?@GPC?????M??_??C?G???GOO_A?G?AOE@?????R
A?C?C???G?@??OO?@?AGB?_@?k@???G?O?O??C??_?@@??_?K?gA?_EO_??A??_?_??G?@??OO?@?AGB?C@?K`?????A_?@C??O??@?G?O?_@AW@_GD??????@O?CA??G??C?_?G?OC@gCO_E??????AC?@?_?O??@?G?O?C@AW@CG@_?????O?_G?C??O??@AI?_?_?
???CGc??A??@?AC??O?@???_KGA?A?????SAO??GC?O?CG??_?O??@AI?C?C?????gC_?A?W?A?C@C???A?@?G?SOAC?AA??@??@??O?@?ACA???@?C?_?IG@A?@@??C??C??K?A??`?_??A?@?G?OoA?_AA??@??@??R@A??C???A??@CD?K@???G?R?_@ACO???_G?
?O???G??_OoCO_??C?@gA?_GP???@A???_??A??@?`_G`???G?R?C@A?o????GO??_?A??@??c_?CG_?PO??C????????_G??O?@??C??QO?A_O?KG??A???????_GO??C?A??@??Cc??gC?PO???_??????X??O??_?A??@C?????I?G?SOQC??Q??OA_?@??A??G??
_O????CGC?@P@GO?@G?@?L??O??C?A??@?_????I?G?OoQ?_?Q??OAW?@A??S???_??@G???CAA?G?AOa?AOO????C@??I???O??C_???A@@?_?@GP?@GG??C?@A??O_??C??@G????aA?G?AOE?AOO??B??@AA?C???_?G?GD?KO???IGB?_?AC??????_GG?O??A?C
?C?oCP???CK?gA??GO?????@AA??_??C?G?G@_Go???IGB?C?A?_????@??OO?_?_??@?`C_?A?_GO???C?????AG?C??GG?O?O??C?SAO?@?O_G???A?????@__@??OO?C?C??@?D?c?A?CGO????_????AGY???G??A_?@C???@C_aG?OC_?????????A?G??C???I
??_O???_QAK?@?Q??????????GE???G??AC?@?_??@?cEG?O?c?????????A?WO??@?A?C@??_???G??@S?ACO?AO?OAO@??OG??C?@?AC??O???_??CI?@AG?@G?G@GC??KO??@?A??`??C???G??@O_A?o?AO?OAO@??R?O?G??A?C@C??C@?GDG?O??CAGB???a??
???@?C???G?O_O??O_C?s?@???OK?g??AG?????O?G??A??`?_??`?G@g?O???aGB???E???????@C?GO??_???O?_??__?G_CP?AH?G????????CA?_G??O???G?O??OO?_OAK?@c?_??????_?@?_GO??C???O?C??CC?GC?p?AH?G??????W?G?C?GO??_?A?AOa?
????G?O@S?????Q??OA?C??OC@??A??G?HAG????C?@?`O????@G?@?K?G??_GO??C?A?AOE?????G?O@O_????Q??OAW?@C?G?A??C??O?WCAGD_G@?@?A@_???a??????CA?_?@??A??G?gA@_EO_C?C?@CO???P??????@?_G?A???_?O?W?aG@cG@?@?A@C???E?
????C???G?@A??S??@AWC?GD?K?A??G??K???CO???O??C??_G?@O??_L?OC?oCO?G?C??CO???P????_??G?@A??O_?@AW?_G@_G_A??G??G_???o????_?G???GOO?_?????_`C_?A?_?P??H?G????A??O?_???_GG?O?????OSAO?@?O?K??c?_????@?_C?G???
GOO?C?????CD?c?A?C?P??H?G????A?[???G?@??OO?_??AAO_@???Aa?G?????A?Q???AO??C??_?@@?A???GHA?_???IGC??????G@G???K_??G?@??OO?C??AAOC@???AE?G?????A?Q???AW@C??O??@???S?a??Q??G??@CAA???????AOP???CA??G??C???I?
P??H??_??CA@@???????@GK??C@?_?O??@???O_E??Q??G??@?aA???????AOP??BG?C??O??@?A?C?_P?W@_GD?@O?????_G??AC???C??O?@???_?G?OA@_D?aC?o?`?????AC???GO???G??_?O??@?A??_CP?W@CG@_@O?????CG??A?_???@C???A?@???O?_C?
????`C`AA?_G??GG??????AGCA???@?C???G?OA?????SAS@@?O_??__??????@_`?_??A?@???O?C?_????D?dAA?CG??GG??????AGW
````
<!-- END-GRAPH -->

### new243_tricayley_Z3x4_grids25.edges

<!-- BEGIN-GRAPH path="graphs/controls_243/new243_tricayley_Z3x4_grids25.edges" n="243" edges="2673" sha256="817145d53f75b85f52a2ad9a278bbbe26ae4bac3c4b5ec9270e65c8ca37fccf0" -->
````
~?Br{S{aSf_A?cBCCAA__wCc?QS?c{?_A?OC_CBC?__OAA__CF?_Cc?OAQ_C?c{???@O???c_??@W_?@?_O?C?SC?@?F?_?@C_A??_Q_C?@?f?K??C??a??A?_G_??_X?C??CC_?O??OT??_??_wG?_??c__?O??QSG?C??Cf??@_C?_???a?OA?_?@C?_CB?@?C?_CC
?C?A?OAA_@??_C?_w?@?C?_Cc??_?OA?QS?@??_C?c{?A??_???I?@??O???c_A??C???JC?A??_?@?_O?G?A??_A__A??C?@?F?a???C??Gc?P???A??_Q_E????_?GCw?_?O?K??C??A?@?CO??OC?C?O?G_??_W?C?AG?_??__?A?@_?O??OS??_AG?C??CF??CO?
G?_??c_??P?C?A??AQ_??o?G?C??CfA??_???K?_C?@??O???a?OA?a??C???G_C?_WA??_?@?C?_CC?G?A??_?OA?OSA??C?@??_C?_y???C??G?_C?c`???A??_?OA?QU????_?G?C?_Cf_???O??_GA@??A???@??AC?G_??c???O??CGA@??BC??O??_?@?OG?AA
??G??O?C?G_?@__?O??C?@?OG?AWC??O??_GA??G?I?O?@??AC?G?C?CK?_?O??CGA??G?IWA_??@???_?A@?O?@O??C???O?@C?GCAC??@???C?A@?OBO?_??@?C???A@?OP?A???_?O???G_@@o?C??@??_??A@?ORA?C?@???_?A??GAI@?A?C???O?@??_@`a??_
@???C?A??GAIW??S??_G?@???OGA???@O?AC??_??@C?GC??O_?CG?@???OGA?W?O?__?@??G??A@?OO?G?OO?C??_??@C?GK?O?CC?@??G??A@?OR??O?__G???G?O?@?PO?@?AAC???C?@??_@`_?O?CCG???G?O?@?PRA@??C???A??C@A???A@C??A???@??AC@?
??@a@???_??A???`A???AWA@??C??O??_?@A??OA?G_??O?@??A??_G?@?KA@???_?O??C?@A??OAY??G??_?A??C@??O?A@P??_??O?@??AC??G?@CM??G??C?A???`??O?A@R??OG?A_??@???_AO??O??@C??I???_??A?H??@?_?OG?AC??@???CAO??OB??A@A?
C???G?_A?A??AA??@C@?A???_?O@?@??@@_?A@A??_??G?CA?A??AAW?O?@A?C?@???_A?A??AI?@??_G?O?_??A?G?G??KK?O?@A??_@???CA?A??AIX???O??A_?C@????AO@?OC???G??@O?AC????@GC?GD???O??AC??`????AO@?OB@???O?O?__?@???O?O@?
OO_??@?@?AA??_??@?@?_@@`???O?O?CC?@???O?O@?OR?G?O??A?CC@????A?A?GAI?_?G??@?AAC????@?@?_@`_G?O??A??_`????A?A?GAIW??_GA@??C???AG?G?A???A??AC?G_??O???K?C??G???K??CGA@???_??AG?G?A???AW?_?@?OG??_?A?@?@??O?
A?O?O?C?G_??O?@?C?C??G?@?K?C?@?OG??C?A?@?@??O?A?R??_GA??G??_?A?@G???O?A@O?AC?G?C??A??G?c???@??G`_?CGA??G??C?A?@G???O?A@R@???_?A@??S????G?G?Q??A?C???O?@C??I????_?_?H??@?`???C?A@??O_???G?G?Q??A?W@?C???A
@A?C????G?I?A??AA?_?O???G_G?O???C?CG?G??GK@??_??A@A??_???G?I?A??AAX???_?A??GO?_???@G?O?O??PS???O?@??_G?O???C_?G?G??KL???C?A??GO?C???@G?O?O??PR?_G?@???O??A_?G?@???AO@?O?AC??_??@???I?C??_???H?_@?_CG?@??
?O??AC?G?@???AO@?OB_?@??G??A?A?C?@??G?A?A?GAAO?C??_??@?@?A?C??_?@?@?_@@c?@??G??A?A??_@??G?A?A?GAAW_G???G?O??A?CG???G?A?A?GAIAC???C?@???G?S???C??G?GC?KKCG???G?O??A??g???G?A?A?GAI[???A??@C?GO????G?OO_??
?_?GA???@??CA?_G????_?GGO???O?_?_??A??@?_GO????G?OOC???C?G?C??O??G?C?GO????I??O_?C???GoO?@??C??OC@????CG?@A??O??CB?_?O??G??_GO????I??OC??_??GS?_?A??@C?G?A???G?OO?C??_??@m?O?@??CA?_?@???_?GG?A??O??Cr?C
?A??@?_G?A???G?OO??_?C??@M_A_??C???G?@A??O?@??AC?G?C??_?I???O??C??_G?@??_??GOC??O?A?AC???_??G?@A??O?@??A?_G??_?CA?C???_?G???GOO???G??O_@C???Cp?A???O?_???_GG???_??GOCA???AY??_??C?G???GOO???G??OC@?_???s
A?C?C???G?@??OO?@??A??_@C??_DoG?O?O??C??_?@@??_??G?A?_O?A?rA??_?_??G?@??OO?@??A??C@?_?C@s??A_?@C??O??@?G?O?_??A??G?C?__??@O?CA??G??C?_?G?O??@??_?A?OO??AC?@?_?O??@?G?O?C??A??G??_CC??O?_G?C??O??@?I???_?
?A??G_C??e?@?AC??O?@???_CG??A???G?CA?O?AW?O?CG??_?O??@?I???C??A??GC?_?E_?A?C@C???A?@?G?O??C?A???@C?__Do?@?ACA???@?C?_?G??A?@???CA?OOEW?A??`?_??A?@?G?O???_A???@?_CC@s@A??C???A??@C?C?@???G?OO_??C??@?_G?
?O???G??_O?O?_??C?@@A???O??_@A???_??A??@?_?_@???G?OOC???_?@??GO??_?A??@??c???G??@O?AC???_??M?_G??O?@??C??Q???_??CG?@A???O??b?GO??C?A??@??C_??G??@O?A?_??C??I`??O??_?A??@C?C???G?G?OO?C?C??@?m_?@??A??G??
_O?O??C?C?@@??O?O??_EX??O??C?A??@?_?_??G?G?OO??_?_?@?M_?@A??S???_??@G?C??A??G??O_?GC??C??C@??I???O??C_?A??@??_??GO?_A??A??@A??O_??C??@G??_?A??G??OC?G?_??_??@AA?C???_?G?G_??O???G??O_?GC??Co??_GG?O??A?C
?CA??@???C??@A?C?O??R??@AA??_??C?G?GC??O???G??OC?G?_??s?@??OO?_?_??@?@C??A??G??O?CGC??C?m?C??GG?O?O??C?CA??@??_??G?A_A??A?r?@??OO?C?C??@?@?_?A??G??O??g?_??_Ma???G??A_?@C???@??_G?O?_??A??@?_?__G??C???I
??_O???_?AC?@?A???G??_A?AAA???G??AC?@?_??@??CG?O?C??A??@?C?CC?O??@?A?C@??_???G_?@O??C???O??GC_?CoG??C?@?AC??O???_O?CG??A???G??_AO?AWO??@?A??`??C???GC?@O???_??O??G?c??s?O?G??A?C@C?????G_G?O??C?A??@?_?_
_Do@?C???G?O_O????CAC?@???O?G??_A?AA?r?O?G??A??`?_????GCG?O???_A??@?C?CC@s??@C?GO??_???OO_???_?G??@?A?_A??_??G??CA?_G??O???GGO???O?_??C?@?O@??O??_??@?_GO??C???OOC???C?G??@?A?CA??C??G??G?C?GO??_?A??O_?
C???G??@OC?O???_??M?C??OC@??A??G?@A??O??C???`?O@???A??CW?G??_GO??C?A??OC??_??G??@O?_O???C??I_?@C?G?A??C??OO?C??_??@?@?A?_A??_??GDo?CA?_?@??A??GG?A??O??C?C?@?O@??O??_EW?@?_G?A???_?OO??_?C??@?@?A?CA??C?
?G@sC???G?@A??S????AC?G?C??A??G??C?OGC??C?O??C??_G?@O????GOC??O??G?C???O@C?O??O?_??G?@A??O_???A?_G??_?A??G???_OG?_??_?_?G???GOO?_????O_@C??A???@?C?O?@?_??e?O?_???_GG?O????GOCA??@???C?A?G?C?O??R?C?G???
GOO?C????OC@?_?A???@??_O?@?C??Ec???G?@??OO?_??A??_@C??A??G??C?OGC??C?mO??C??_?@@?A???G?A?_O??G?C???O@C?O??OEW_??G?@??OO?C??A??C@?_?A??G???_OG?_??_M_@C??O??@???S?_??A??G?C@?A??A??C??GC?CC?CA??G??C???I?
O??@??_?AC?@??@??A??_A?AA?@?_?O??@???O_C??A??G??`?A??A???_?G?_?__G?C??O??@?A?C?_??A??G_?@O??O??_???GC_?Cs??O?@???_?G?OA???G?CA??`??@??A???C?Q??RG??_?O??@?A??_C??A??GC?@O??O??C???G?c??s@C???A?@???O?_C?
A???@C@?A??A??C??GC?CC?mCA???@?C???G?OA?@???CAC?@??@??A??_A?AA?r@?_??A?@???O?C?_A???@?`?A??A???_?G?_?__M_
````
<!-- END-GRAPH -->

### twin243.edges

<!-- BEGIN-GRAPH path="graphs/controls_243/twin243.edges" n="243" edges="2673" sha256="7796454a050e96130cef18c2ef260ccf5c657d2afcf49e26f6d2306cf530886f" -->
````
~?Br{S{aSf_A?cBCCAA__wCc?QS?c{?_A?OC_CBC?__OAA__CF?_Cc?OAQ_C?c{??O?O?@?C_?O?W_O??_OG??SCO??F?_G?C_AC??Q_CG??f?C??K??A??a?_?_?G_W?@A?C@??_G?Oc?@A??`W??_O?QG??OG?Hc??CO?QJ?O?_C?_?@?A?OA?_O?C?_CBO??C?_CC
G??A?OAAo???_C?_wO??@?GAc@???_C?ISO??@?GAC{???G_?A?A???_O?@?C_??GC?A?BC???O_G??_O??@AC??A__??OCG??F?_?G?CA??c?O?_?A@??Q_C?G??a??CwG_???C??S?CA????O?@OCGC????_?O_W@A????GO?O_C@????_G?GS@A????GO?OFG?C??
??_O?cc??O???A@?AQg??_???CO?Cf??O_?@?C?_C???GO?C?A?OA?_?OC?@??_C?_W??G_O??C?GA@??CA@???OC?Gc??GCO???_GA@W?G?AA???GC?aG?_?@@???_A?Pc?G?AA???G?_EJ_?O????I?@???a?@????CG?_??Ac?O????I?@???FC?@???G?O?O?_CA
?C???_?G?G?OA__@???G?O?O?C?wCO????O?`???Gc?P????@?A_??CAS?o????O?D???GCw?_?GO???G@@??_??O?_G???_CC??OC?C?GO???G@@??CB??_?OG?A?_?@??OO?A?@C??GA??_?@@_?C?OG?A?C?@??OR??@O?A??GCC???CI??CG?@??_AA???A`_?@O
?A??G?__???iWO?C??`?????___C?@??O?A_????AAA?OCO??_?D?????CCC?_WA??GG?O???O?@@?O_@??__?G???G?CC?GSA??GG?O???O?@@?OFO???_G?O???_G?C?c`???AC?@???AC??OAQo???CG?O???CG??_Cf@???S?@????@GC??O?C???I?C????C_A?
?G?`???O_@????@G?_?O?W@?C?A?A???O?OA@??C?_?O?G?G??@?@?G_??S@??_A?A???O?OA@???x???_?a????@?A?_O?Cc???O?P????C?@?OG?AT???C?E????@?A?CO??f?_O???G?OO???O?_?AG?A@???C?@@???@?A??K?_CO???G?OO???O?C?AGB_?@???
C?AA??G??CA?CCO?C???A?@@??_??A@?AAc?@????_AA??G???a??_w_G????C_?@??G??@C?CcAC?????Q??_?C???_O?QSCG?????c?@??G??@?_?cw??_GA??_?@O???_?OA?G???O_@??O?CG???O?G@?_C??CGA??C?@O???C?OA?GB?C??OC??_G?_?A???_C?
_O?O?@?O?AC?A??G??A?OA@_?_?O?_?CG?C?A???C?_CR??OGA???AC?A??O??C?_CI??G_@???@A?@??G??A?OA`_?OGA???A?_A??O???_C?iW??a?A???c?A??_??CC??_???AG?G??AO?G?A???OO?A?C??E?A???C_A??C???__?C?W?G?_?G?O?_?O?@???GOO
??G?_?O?_?G?O?G?C???_GG??c?G?C?G?O?C?O?@???GOO??J??G?P???_?S???C?@??_O?AG?C?@_??A?@O???O?_?A@??K_?G?P???C?O_???_@??CO?AJO???GC@???C?A?G_???C??S?G???_AC???A?@?_O???A??I?o???G?`????_A?GC????_?O_WO?@?_?C
???A?@?__???CC?CC@??_A??O???G?_AA????OO?OSO?@?C??_??A?@?CC????__?_wA??_@@?????a?G?A????GO?K_@??OCC?????P?_?@????_G?aSA??C@@?????E?G?A????GO?Gf?I?????GGC??G??@@??O?OC?_?CG????CC?O?C???__?@?@?OA?_I?????
GG?_?G??@@??O?O?_CBG?O???_?@?O?C???G_O??C?_CC_?G???O?C?G?A???_OG??A?OAAg?O???C?@?O??_??GCO???_C?_wG?_???__A???C?A??_G??C?O@cC?A???AA?G???O?G?AC???O@?aSG?C???CCA????_A??CG???_O@C{???@?O_???G?O_?O????I?
@???a???C?GO???_?GO?G????`?C???S_??@?OC???G?OC?O????I?@???FC??GA??O???_?G_?O??A?C?@?@?_O?C?G?@???A?CA?@???G?O?_?_A__?GA??O???C?GC?O??A??_@?@?F?_?A?G_????@O?CG????G?Q???_c?O?@?_O????CG?A_????_?H???OQ_C
?A?GC????@O??g????G?Q???CCw@_????CC?_?A??C?A@???C?__?C??a?????OOA??G??O?G_???OAA??OC@C?????__C?A???_A@????_CC??_X?C???A??_A??G??_?OO?@?_?@??_c?A???@??O@??_??O?GG?C?O?C??OT??_??A??CA??G??C?OO?@?C?@??CF
@?A???A@?O???G??I??O?@?OG???S__?G???G_@???C??CG?@??_@C???@Q`?A???A@?O???G??I??O?@?OG???Of??A_?O??AG?O??G?C??I?????GG_C???@O?G??@_?G??_?A??`?????__OA?_?AC?O??AG?O??G??_?I?????GGC?_W?G?O?_?_?G?O??O?@@?A
???C??__CA?C?@?A?A?C?@??@??__?G???O?AA?OK?G?O?C?C?G?O??O?@@?A????_?CC?aW?@?C_??A?AG??O???_O?G???_G?@?PO?C?AO??@?@_??G???OG?_???O_?C?KK?@??c??A?AG??O???CO?G???CG?@?PR?@?CC???@?G_??O??C_?O????a?_?C???_?
OO???_CA??@???Q?@????AGA??O?_@??__??@?GC??O???c?O????E?C??_B??G?OG?C?O?C??@?C?A?C???G?OCA??@??_?G_?A?G?A??C?A?@?A???_?GA@??C_?G?OG??_O??_?@??_A??_??G?O?a??@W??a??_?@?OG??G??A?CO????G?_AA??P??AG?A??_@C
??C???G?P????C?A?GG?@c??E??C?@?OG??G??A??o????G?CAA??PWO?@??a?????OO?GG???G?_O???G?O?A_?G?C??P?????GG?__???_?OG???_?G?@OCO?@??E?????OO?GG???G?CO???G?O?ACB?O?C@?C???C??c??_???_?O_?@???_G?G_@??O_?O???O?
AO?A???A?@A??_??AC?CA_O??`??_???_?C_?C???C?OC?@???CG?GFO???GG?_???O_?_G????CO?A??G??CA?CcG???__?O???GO?O_????AG?@??_??A@?AQo???GG?C???OC?CG?????o?A??G???a??cx?A????@_?_??A??C@?O?C??I???A?C?_C?_?G????a
?A???G??O_@??O?CG???G?OA?OD?A????@C?C??A???`?O??_?I???A??_C?_WG?_??@?C?A?A??@??GA??__?O?A???GA?G__?O??C?A?@?@??C??_@??OO?G?@???_@?_SG?C??@??_A?A??@??GA??CC?O?A???GA?GF?I????A?@_??C??CC?G???OG?O?C???_C
?c_CG????G?a???O??OOC???@C?@??O??A?OAQ_I????A?@C???_??__G???OG?O??_??C?_Cf?OG???O?O_???O??H?@???S?@??_??@C??O??G_???G?GO???G??c?C???I?C??O??CA??G?_OG???O?OC???O??H?@???O_@??C??@?_?O?Y??_???G?O_?@??@?A
?@?C?C?A??_??@CA??CG?A???C?@A??_??_?G?_?O?O?G?A???_OG??U??C???G?OC?@??@?A?@??_?_A??C??@?a???wO_????@G?@??G??O?P???_?Q???@?A??OG?C_GO????C_?C??_??G?K???O?H???C?@??G_?ASOC????@G?@??G??O?P???C?Q???@?A??O
G??f??AC?O?@??K??A???@?_G???_?OC@????O?CG???GO@??_?CO??G???_AC???A?@?O_???@??S?_?A?_O?@??G_?A???@?CG???C?O?`????O??gB?A??GC??GG?G??O?C?O?@???A?A?G_???CA?CA?@??_A??__?_??G?A?G?C???@?@?_O???A@?A@_A??G?_
?GG?G??O??_O?@???A?A?GC????a??aW?@C?O???__?_??_?@?_O????C_@??_???CA?CI??_O@???AA?A??A??_A@?????Q?_?A????OG?SK?@?_O???CC?C??C?@?CO?????c@??C????a??iW_??@G?G????I??Q?????_OA??G??@C??O?_A?G?O??C_?_????`?
?H?????OG@??_??CA??G?O@?_CC??@G?G????I??Q?????COA??G??@?_?O?CA?GB?_?O?O?O??C?C@?@???C??GC??_??CAC???GC?__A?@?@?@???O?O_?_???O?C?O?A???OGO??C?OAA_C?O?O?O???_?`?@????_?G?_?C???a?_??G?_CF_??A?@O????G?_G?
O???_GA???C?@??_O??C?_CcO??@?CG????_?O_?G???O_@???A?C??OG??A?OAQc??A?@O????G?CG?O???CGA????_@??CO???_C?cw
````
<!-- END-GRAPH -->

## III.2 Near-miss graphs on 99 vertices

All are 14-regular with 693 edges and none is a Conway graph. The first block is the leaderboard of the archive (tab separated), which gives the metrics of each archived graph. The four graphs under `agy_extra` are from the second agent and are described in Part I, section 9.6. The two public reference graphs (CAISc 3811 by Doguqann and 3795 by Thakkar and Severini) are in the archive as `S005613_*` and `S005665_*`.

<!-- BEGIN-FILE path="graphs/near_miss_99/archive/leaderboard.tsv" sha256="5e220e696ae9ee593047690e07b3c6d0fd18f5bea44f0522543719d7ad6f53e6" -->
````text
time	metric_version	sprint	SCORE	CAISc	B	L1	L2SQ	eig_gt3	triangles	perfect_nbhd	iso_hash	file	note
2026-12-22T05:07:42	1	0	7315	3905	1045	1936	4334	24	374	0	49250abd776d5cf3ebc14be5a2cfbb2c39acc2c068feb921e690e2e505fe3736	S007315_C3905_L11936_L24334_49250abd776d.edges	seed m373_3905.edges
2026-12-22T05:07:42	1	0	5665	3795	1155	1650	2860	34	385	0	1e4ddf00fd3d75ef5453a4559ec8290f36a788af0142ae88c5d1e638e18d63a4	S005665_C3795_L11650_L22860_1e4ddf00fd3d.edges	seed public_3795_thakkar_severini.edges
2026-12-22T05:07:42	1	0	5613	3811	1139	1634	2840	34	385	0	e362866dacae1d8c2340a1812e3697d1952b34c9d9b6e24d20095ad158d70361	S005613_C3811_L11634_L22840_e362866dacae.edges	seed public_3811_doguqann.edges
2026-12-22T05:07:43	1	0	4103	3839	1111	1298	1694	32	242	44	2f38a0b8c8e6c14668c9c67fa0bb7248660f415ebd8ce1bec347886723c2cee5	S004103_C3839_L11298_L21694_2f38a0b8c8e6.edges	seed z44_3839.edges
2026-12-22T05:07:43	1	0	7766	4070	880	1760	5126	32	330	0	94baea5f3c2212b308a9a9f7b2a147f28bff20499cfc629ec17a9effc7226668	S007766_C4070_L11760_L25126_94baea5f3c22.edges	seed z44_4070_a.edges
2026-12-22T05:07:43	1	0	8822	4070	880	1936	6006	24	330	0	4a8655cb0dc00706301e340162e6d912f6078bbf448c93145b2f186779e74f36	S008822_C4070_L11936_L26006_4a8655cb0dc0.edges	seed z44_4070_b.edges
2026-12-22T05:07:43	1	0	7414	4070	880	1672	4862	28	286	0	aed05f56d897ef4662759b60e7c086756ab25d173fc52804b358cb1406041e14	S007414_C4070_L11672_L24862_aed05f56d897.edges	seed z44_4070_L1_1672.edges
2026-12-22T05:07:43	1	0	4389	3531	1419	1452	1518	27	242	0	b6ef9a5b5b749b512812f71093c26ffd61b492af5634da3a0652f144be4eb386	S004389_C3531_L11452_L21518_b6ef9a5b5b74.edges	seed z44_o44f_L2_1518.edges
2026-12-22T05:07:43	1	0	5225	3311	1639	1716	1870	29	242	0	1082004b09b63fa9eac518aef779ea11ded49ce61cbdc45bdc80a2be3b9cc2a2	S005225_C3311_L11716_L21870_1082004b09b6.edges	seed record_search_v2/opi441_L1.txt
2026-12-22T05:07:43	1	0	5511	3487	1463	1738	2310	29	286	0	8f37bd7c41a2880c9d8f2ce05713e7e05c82e9aaa7c2c27d8e5800b025255185	S005511_C3487_L11738_L22310_8f37bd7c41a2.edges	seed record_search_v2/opi441_J.txt
2026-12-22T05:07:43	1	0	6105	3487	1463	1892	2750	24	220	0	60c13215e5e1d1bdf41ba71d53531192abb55d0bf5872462dfafe6594bf769b6	S006105_C3487_L11892_L22750_60c13215e5e1.edges	seed record_search_v2/opi441_C.txt
2026-12-22T05:07:43	1	0	6413	3817	1133	1760	3520	26	385	0	c5b1c8f5b368cb426f8d8352ddb8f56f2aff22691bb6462b5ec1680f790bfd4d	S006413_C3817_L11760_L23520_c5b1c8f5b368.edges	seed record_search_v2/o44f_C.txt
2026-12-22T05:18:33	1	1	4433	3575	1375	1452	1606	27	286	0	5a040e74b0cd2b2b2c24fa42f66ee709f313437bf9f76af5f08edc3290ba66d8	S004433_C3575_L11452_L21606_5a040e74b0cd.edges	gsa SA, Z/44 44+44+11, SCORE weights a_L2.edges
2026-12-22T05:37:00	1	3	4298	3776	1174	1362	1762	31	244	40	01bbc18972e6f3f022be800cc0b97e03d30d9f93ae1ffba4d44f750f4112d7f3	S004298_C3776_L11362_L21762_01bbc18972e6.edges	gsa relax from 4103 to subgroups sub0_T30_C.edges
2026-12-22T05:37:00	1	3	4319	3767	1183	1370	1766	32	242	40	98d647b560bac9be5438375d543aeb82c5197577db79c6433214657e7fc8cd96	S004319_C3767_L11370_L21766_98d647b560ba.edges	gsa relax from 4103 to subgroups sub22_T90_C.edges
2026-12-22T05:37:00	1	3	4443	3731	1219	1410	1814	32	246	36	1a383d28040e11948eecbfb38fa350f10b9bae5f433c2744d88961a7e367ec93	S004443_C3731_L11410_L21814_1a383d28040e.edges	gsa relax from 4103 to subgroups sub11_T90_C.edges
2026-12-22T05:57:32	1	5	4197	3799	1151	1332	1714	31	242	41	59bd8e55b951e34f3bb5299bed0b406f290218288a89a47deadc6b475b708816	S004197_C3799_L11332_L21714_59bd8e55b951.edges	lns free-space ruin-recreate from 4103/4389/4298 a_near3_4197.edges
2026-12-22T05:57:32	1	5	4220	3804	1146	1336	1738	32	240	42	3feffef1cb0bc0c44e53bee6297e91e862d6c85ed623d2be7ecb3439e0c06b87	S004220_C3804_L11336_L21738_3feffef1cb0b.edges	lns free-space ruin-recreate from 4103/4389/4298 a_near2_4220.edges
2026-12-22T05:57:32	1	5	4257	3787	1163	1350	1744	32	243	41	1f22ffc9af65eadabb63a5f8fe7ef56e8d6ca5294ea0c385d5c44112c150bbcb	S004257_C3787_L11350_L21744_1f22ffc9af65.edges	lns free-space ruin-recreate from 4103/4389/4298 a_near1_4257.edges
2026-12-22T05:57:32	1	5	4282	3780	1170	1358	1754	31	242	39	fdae118b48efaf7abd3caa1f372511eb8b20d3845689c11a9c43261d6f5ae6c5	S004282_C3780_L11358_L21754_fdae118b48ef.edges	lns free-space ruin-recreate from 4103/4389/4298 a_near0_4282.edges
2026-12-22T05:57:32	1	5	4312	3762	1188	1370	1754	31	244	36	96cd788e6e8050f181b957e982b2ebedf450a308927e5084d79276867d4893c6	S004312_C3762_L11370_L21754_96cd788e6e80.edges	lns free-space ruin-recreate from 4103/4389/4298 c_near5_4312.edges
2026-12-22T05:57:32	1	5	4373	3757	1193	1386	1794	32	242	39	ccb6a5a0105bc7e2cdd3bd525d281a507c708987d796dc63774e24cab8df7f56	S004373_C3757_L11386_L21794_ccb6a5a0105b.edges	lns free-space ruin-recreate from 4103/4389/4298 c_near4_4373.edges
2026-12-22T05:57:32	1	5	4401	3751	1199	1394	1808	33	245	35	ba7c165b3d811785790e40124af4cef5d6305e3ec7c624e9f7097d01fd86d1c5	S004401_C3751_L11394_L21808_ba7c165b3d81.edges	lns free-space ruin-recreate from 4103/4389/4298 c_near3_4401.edges
2026-12-22T05:57:32	1	5	4404	3738	1212	1398	1794	31	244	38	cf419ec4b2f388dd2ae12e7819f8376fd56345041877a5242bbc4bd89c3af12f	S004404_C3738_L11398_L21794_cf419ec4b2f3.edges	lns free-space ruin-recreate from 4103/4389/4298 c_near2_4404.edges
2026-12-22T05:57:32	1	5	4424	3734	1216	1404	1804	31	247	37	a91d89d9319f879eafc0ebea3c6b2f9e90055d3a7f5978d0c1962ccc687e023c	S004424_C3734_L11404_L21804_a91d89d9319f.edges	lns free-space ruin-recreate from 4103/4389/4298 c_near1_4424.edges
2026-12-22T05:57:32	1	5	4462	3508	1442	1476	1544	27	241	0	a10f834d8c22c72bb2cf22fd382d4ee558602a209c41032c96ca8317f61154ec	S004462_C3508_L11476_L21544_a10f834d8c22.edges	lns free-space ruin-recreate from 4103/4389/4298 b_near5_4462.edges
2026-12-22T05:57:32	1	5	4468	3506	1444	1478	1546	28	242	0	73c16ba541268155cf79dcf90b13a9b3e006af385fac8bfea3bc92548a8f57c5	S004468_C3506_L11478_L21546_73c16ba54126.edges	lns free-space ruin-recreate from 4103/4389/4298 b_near4_4468.edges
2026-12-22T05:57:32	1	5	4470	3508	1442	1478	1550	28	242	0	77ee09579402bf20b9d5bca13dcfcb13d9e43b6de7c932517945a54bb868c7c3	S004470_C3508_L11478_L21550_77ee09579402.edges	lns free-space ruin-recreate from 4103/4389/4298 b_near3_4470.edges
2026-12-22T05:57:32	1	5	4484	3506	1444	1482	1558	28	242	0	da700696633b2f0a1fad3a9a07cd537d99d54e55f903511d497fd59bc326bdce	S004484_C3506_L11482_L21558_da700696633b.edges	lns free-space ruin-recreate from 4103/4389/4298 b_near2_4484.edges
2026-12-22T05:57:32	1	5	4487	3501	1449	1484	1554	27	244	0	2eae40a6643eb44f53259a8406e54a56bd76dddb7d99a7b4145cc617d2afd9cc	S004487_C3501_L11484_L21554_2eae40a6643e.edges	lns free-space ruin-recreate from 4103/4389/4298 b_near1_4487.edges
2026-12-22T05:57:32	1	5	4506	3712	1238	1430	1838	31	246	35	97d83347c0e4e5fba6a272ce086ecdc77799e87209dba5715d5578f2509e45a3	S004506_C3712_L11430_L21838_97d83347c0e4.edges	lns free-space ruin-recreate from 4103/4389/4298 c_near0_4506.edges
2026-12-22T06:06:51	1	6	4536	3438	1512	1512	1512	28	231	1	3a434288011469e18b69882017c967362b8aacc8e8a899db591d5d1516f817f8	S004536_C3438_L11512_L21512_3a4342880114.edges	gsa local frame + signed-permutation group g42b_L1.edges
2026-12-22T06:52:22	1	10	4074	3648	1302	1344	1428	31	273	1	425f6ebd488662682b9ebcf71a2dd0703aa9e6edcbff4910b2a998d4c5bbb36e	S004074_C3648_L11344_L21428_425f6ebd4886.edges	parallel tempering, local frame + g42b group
2026-12-22T07:10:46	1	11	4074	3648	1302	1344	1428	16	245	15	0a5cb4d62b3ffb25ba5999b53a2764753697dfecb0390a138a6c00a7f63704eb	S004074_C3648_L11344_L21428_0a5cb4d62b3f.edges	exploit 4074 g42b_nofix_pool001_4074.edges
2026-12-22T07:10:46	1	11	4074	3648	1302	1344	1428	13	245	15	bd1b6cd34132ca4150b88ca2fa1a0bd1ad97ed94b3939e42b67898d853b7a741	S004074_C3648_L11344_L21428_bd1b6cd34132.edges	exploit 4074 g42b_nofix_pool003_4074.edges
2026-12-22T07:10:46	1	11	4150	3628	1322	1368	1460	31	273	1	6075e4c95c1625891eb5fedd5fb8b4deb8384470229f692e05de6d6169fcaa5a	S004150_C3628_L11368_L21460_6075e4c95c16.edges	exploit 4074 lns_cur.edges
2026-12-22T07:10:46	1	11	4160	3622	1328	1372	1460	31	271	1	77163da048bd64f0219d65b0cb85297014e8be362e6c19e4bc5275b8ac063059	S004160_C3622_L11372_L21460_77163da048bd.edges	exploit 4074 lns_near4_4160.edges
2026-12-22T07:10:46	1	11	4179	3617	1333	1378	1468	31	271	1	9caeacc2a246c59b8bd28885d5b11a82c7e32853d336720e9dc89000458b3ecc	S004179_C3617_L11378_L21468_9caeacc2a246.edges	exploit 4074 lns_near3_4179.edges
2026-12-22T07:10:46	1	11	4200	3774	1176	1344	1680	21	273	15	5ba84c8c818a35e55b881309e3656c6c55bbe5035fdf5c1a40cb9561fde72aff	S004200_C3774_L11344_L21680_5ba84c8c818a.edges	exploit 4074 g42b_nofix_C.edges
2026-12-22T07:10:46	1	11	4221	3603	1347	1392	1482	31	274	1	0126474ec5d5c797fad5f431f21dce00a60228d46cf76ce16353aa30c15485f3	S004221_C3603_L11392_L21482_0126474ec5d5.edges	exploit 4074 lns_near2_4221.edges
2026-12-22T07:10:46	1	11	4251	3593	1357	1402	1492	30	273	1	b8ee728d58b05c61e60b36171fd1309b42b33a19a834832e5031f619c1ab160c	S004251_C3593_L11402_L21492_b8ee728d58b0.edges	exploit 4074 lns_near1_4251.edges
2026-12-22T07:10:47	1	11	4282	3590	1360	1410	1512	31	273	1	878db004760f8c2dcf40bd2a954cd6db12c7713c6d6efd6c2c1379c6dd060290	S004282_C3590_L11410_L21512_878db004760f.edges	exploit 4074 lns_near0_4282.edges
2026-12-22T07:10:47	1	11	4326	3564	1386	1428	1512	20	203	15	becbca394bf195c5c27dee0540202724b1cc95fefd2363b183aa26b1b0db6d09	S004326_C3564_L11428_L21512_becbca394bf1.edges	exploit 4074 g42b_nofix_pool002_4326.edges
2026-12-22T07:10:47	1	11	4326	3564	1386	1428	1512	21	231	1	c6cebc435ff1bca987cee1e30e9643afad50993c07ed44ae06700ec935c6e663	S004326_C3564_L11428_L21512_c6cebc435ff1.edges	exploit 4074 g42b_pool000_4326.edges
2026-12-22T07:10:47	1	11	4473	3543	1407	1470	1596	30	269	1	a59373bd704f249734eb2e4470252f3ffafdb638505395d9e29c796cdc51902a	S004473_C3543_L11470_L21596_a59373bd704f.edges	exploit 4074 sub_z3_T30_pool001_4473.edges
2026-12-22T07:46:43	1	14	4452	3522	1428	1470	1554	28	266	8	d155139c23eba0d29fda4d0e64784b5c9ed9913bb848d7c4453c91e8afab48ee	S004452_C3522_L11470_L21554_d155139c23eb.edges	parallel tempering frame subgroups g21_C.edges
2026-12-22T12:26:49	1	906	4836	4134	816	1368	2652	23	323	0	c1920db3fd02455d119ee0c51b281aa98fcde8e81ef0b502e1f6e00c95d4d1a7	S004836_C4134_L11368_L22652_c1920db3fd02.edges	sprints_agy GLS-PT, Z/3xZ/12 (3+36+36+12+12), core=1, NEW ALL-TIME CAISc 4134
2026-12-22T12:31:00	1	0	4782	3996	954	1392	2436	23	311	0	23c72547ebe336c432fe703d09b1f2277cedb80bfdf3753de51946c296b5c350	S004782_C3996_L11392_L22436_23c72547ebe3.edges	imported from sprints_agy: agy006 tri36_fresh S4782 C3996
2026-12-22T12:31:00	1	0	4578	3480	1470	1512	1596	15	189	57	0dbba61cad912f9dd14de193999540cbd045d7116231d20c4466ce31aa984d00	S004578_C3480_L11512_L21596_0dbba61cad91.edges	imported from sprints_agy: agy001 g42c 57 perfect nbhds
2026-12-22T12:31:00	1	0	4884	3990	960	1440	2484	22	311	0	f02b62fa1c0a9d4e2a1061c5dd8d69c6a1d8daa4a694b8664310e2f111e346d2	S004884_C3990_L11440_L22484_f02b62fa1c0a.edges	imported from sprints_agy: agy005 tri36 C3990
````
<!-- END-FILE -->

### eq_z2e3z3e2_72-18-9_C.edges

<!-- BEGIN-GRAPH path="graphs/near_miss_99/agy_extra/eq_z2e3z3e2_72-18-9_C.edges" n="99" edges="693" sha256="972c114d2b1e93001d62aedd4c2554fd68f149f2a040e3b445f769bb81b10a44" -->
````
~?@bCOcaOcWD?W?BCDAB?_Bc?iOBC_????????????_??A???C???c???Q???C_??B????g???B?????W_???gO???WC????[_???DQ????WcAGP?CI@_K?A`AGP??i@AGO?SK_K@?@SPAGO?OgaGP??Ic`_K??`QQGP??ICcAGP`O?W?K@a`?D?AGPDO?W?GPASG?BC
_K@I_?DAGPAOg?B?aGP@S??BcK@_`O??iQGP@O_?BC_?`OPAG????SGK@_????DOPAG????A`GPA???_?Ic@_G??A?ADGPA???C?@SPAG???c?CIK@_???Q?@OpAG???CcI??PAG??B?SG?@_K???g?i??PAG??B?A`?@AGO???W`S?C@_G???gQD?@AGO???WCI_?PA
G????[cI?@_K????DQIC?PAG????Wc?`??`??`??`??S??S??S??S?_D??D??D??D?[?@C?@C?@C?@?O?_O?_O?_O?_C_@?_@?_@?_@?W_?G_?G_?G_?G?O?_O?_O?_O?_CC?GC?GC?GC?GBG?CG?CG?CG?Ccc??S??S??S??QQg??g??g??g??cf@C?@C?@C?@C?c_C
A?CA?CA?CA?QO`?_@?_@?_@?_CcW@C?@C?@C?@CCc??_O?_O?_O?_OQOC@?_@?_@?_@?_c_WG@?G@?G@?G@A?O?_C?_C?_C?_C@?GCG@?G@?G@?G@A?OB?G@?G@?G@?G@A?O_C?_C?_C?_C?_G@A_G@?G@?G@?G@A?OFG@?G@?G@?G@??OAc_C?_C?_C?_C??G@Qg@?G
@?G@?G@??OACw
````
<!-- END-GRAPH -->

### eq_z3z3z6_27-27-27-18_C.edges

<!-- BEGIN-GRAPH path="graphs/near_miss_99/agy_extra/eq_z3z3z6_27-27-27-18_C.edges" n="99" edges="693" sha256="aceffc80a05bf665b5033449e2deedf05fb033651183d8df0d928031607f23a4" -->
````
~?@bBjB\jW?_A?C_BODCB?_ZADgCZ?_?_O?OC?C?c?WAOD?C_W_?_ZO?OlC?CZ@@A??__G?@@A??@G?O?C_?G?@G?O??@I????cG???@I?????@@A?h?CC@?s?@@A?L??H?AGg?C_?KE??H?AGK??@I?h???C`?s???@I?L??A??GGUDGG?CC@WsA??GGQ`g?O?HEAGg
?G?cB@_o?O?HAaGKA???HUDG?G??C`Ws?A???HQ`g??O__???Q_?GOO???HO?OCC???QC??S_???OO_W@Q???@@AD?Oc???OOCWO?c???Q?CZG?Q???H?AlO?C_??Q??z??ACC_??AOC??GOQ???H?O?A?_c??AO?_??S_C??OS?W??IOA??GI?g??Oc?_?OO_W?A?C_
C?AOCBW?G?Q?O?H?Ol?A??c?_AO?bW__?A?Q_??C?COO?@?HO??A?ACC?A?QC???_?c_??AOO_??C_BQ???H@A???Q?gc??AOOC???cB?c?A?Q?C?C?CBWQ?@?H?A?A?ADgC_A?Q??_?_?bWOA?O?A?OA?G@?H?G@??G@?GC?_COA?O?A?OA?G@?IOA?O?A?OA?G@?MG
@?G?@?G@?_C?fOA?O?A?OA?G@?HoOA?OOA?O@?G@?_@?G@@?G@?_C?_A?OA?OOA?O@?G@?COOA?OOA?O@?G@?CoG@?GG@?GC?_C?AwOA?OOA?O@?G@??m?OA?OOA?O@?G@CC?@?G@@?G@?_C?_OO?OA?OOA?O@?G@?_a?OA?OOA?O@?G@?_e?G@?GG@?GC?_C?OV?OA?
OOA?O@?G@?CDo
````
<!-- END-GRAPH -->

### g90_z90_45-45-9_gls_S.edges

<!-- BEGIN-GRAPH path="graphs/near_miss_99/agy_extra/g90_z90_45-45-9_gls_S.edges" n="99" edges="693" sha256="d74a7533b53cdf5a7dff2427cfa9bde3349f6bc3769e21033996b453cf26924f" -->
````
~?@b??CA?_C?O?_?_?OOCA?_GA?OC?OC?GA?A?_?OC?@?O?A?_?A?_?@?O??OC??A?_??GA???OC???OCC??GA@??A?_G??OC?_?@?O@??A?_@??A?_?_?@?O?G??OCC@??A?_OC??GA?_G??OC?_G??OC?OC??GA?C@??A?_?HGs??I??cbO??g?@HE_?@O?@HE_?@O
??cbO??gO?HGs??GA?@HE_?@?g?CcY???@O?HGs??O@O?HGs??O?g?CcY??G?I?@HE_?A?@O?HGs??O?D??cbO?@??I?@HE_?A??I?@HE_?A??D??cbO?@??@O?HGsA?O??I?@HE_OA???g?CcY@?G??@O?HGsA?O??@O?HGsA?O???g?CcY`?G???I?@HEwOA?_?@O?
HGrA?OA??D??cbKG@?S??I?@HCWOA?s??I?@H?WOA?Y??D??ccKG@?E_?@O?HHBA?O?s??I?@HGWOA?bO??g?C_``?G@E_?@O?H@BA?O@E_?@O?H@BA?OCbO??g?C?``?G@Gs??I?@?GWOA?HE_?@O?G@BA?OCcY??D??_CKG@?HGs??I?@?GWOA?HGs??I?@?GWOA?C
cY??D??_CKG@?@HE_?@O?G@BA?O?HGs??I?@?GWOA??cbO??g?C?``?G?@HE_?@O?G@BA?OAGPAGPAG???????@CG`CG`C???????CPAGPAGP???????BAGPAGPAG???????[G`CG`CG???????@gPAGPAGO???????BGPAGPAGO???????BCG`CG`CG???????`pAGP
AGP????????WW
````
<!-- END-GRAPH -->

### tri36_fresh_L2.edges

<!-- BEGIN-GRAPH path="graphs/near_miss_99/agy_extra/tri36_fresh_L2.edges" n="99" edges="693" sha256="15a0b713c1dfe1103e82ddfa14ec14cb7dab729e0f3f0d407662ddaeeeadb274" -->
````
~?@bw???_GD?SAgAg@S?T??C??O??__??O?_C?G?_D?A?S?CAg?CAg?A@S??_T?C??C?O??O?_??_?__???OO?_?CC?G??__D??AA?S??CCAgC??CAgA??A@S?_??_TA?o?HACOBC?_GP?EG@?Oq?EG@_OQ?Bc?OGHO?h?CAAU?@G?_OQW?C_A@@Go?HAC?AOo?HAC?A
OW?C`AC@GE?@GO`?PAC?o?HC?GGOBC?_O?_O_EG@?_P_O?EG@?_POG?Bc??OGcAO?h??CAG_U?@G??_PA@W?C_?A@EC?o?H??CAIC?o?HC??AHA?W?Ca?C@CO_E?@G_@?S?HAC?o?CC?c?_GOB??OOAG@?O_E??__SG@_O?E_??_Sc?OG?BO??OIH?CAO?c??CA`G?_U
??_??_SC_A@W?A??A@OHAC?o?C??CA_HAC?o?CC??A_C`A?W?AA?C@O@GO_E??__@?OGAGAGAO?O?O??_G_G_H?@?@?CP?P?P?A?A?A?GP?P?P?A?A?A?GG_G_G_@?@?@?CAGAGAG?O?O?O@?P?P?P?A?A?ACG@C@C@C?G?G?GO_AGAGAG?O?O?O`?AGAGAG?O?O?O`C
@C@C@??G?G?GO`?P?P?Q?A?A?ACG?@?@?@AGAGAG?HC?C?C??G_G_Gc?_G?G?G??P?P?PG@?G?G?G??P?P?PG@?C?C?C?_G_G_Gc??@?@?@?GAGAGAH?O?G?G?G@?P?P?PGE??_?_?_C@C@C@C_w?@?@?@AGAGAG?H@o?@?@?@AGAGAG?H@o??_?_?`C@C@C?C_w??G?
G?GP?P?P?@GM?
````
<!-- END-GRAPH -->

### S004074_C3648_L11344_L21428_0a5cb4d62b3f.edges

<!-- BEGIN-GRAPH path="graphs/near_miss_99/archive/S004074_C3648_L11344_L21428_0a5cb4d62b3f.edges" n="99" edges="693" sha256="0262850b23356df516a1d4f9a61c25e4e102d127fcf1b56e5e0ceb4ed8c879cf" -->
````
~?@b{eCKA@_C?o?_@_?O?IG??o?C_@C?A?_??HA?CK@?O??I??AC??CA???D??A_?G?A@?A?OA@?@O?O??GG?C?CG?A_?c?@O?CC?A?A?G?GCC_?@_IB???WS@?C?OA?a??`I??K?WCpO@G?WQI_P?@GOO?_G??Cc@?A???SaG@???HK?OC??`A??A_a?@_??`@qg?G?
@?eRO@???@PC?GC??g?B??@G??_O?E??A?C?_?E?@??S??o?GO??AAOE_??C?@ASCAC?A_?HA_K?G@O?@@GEC??A??a??B@?ACg?BE????WCo?C`_???ECa?P???w?C`@?GAGGG@??C_C?K`ES???CGG@Q?eg???c?C@O@OG??`???I`??EG_?O??`BO@CFI_???OKI?
AMRO????DC_?EP?A???g?OGC?K??G?OG??OQ??E??_GO??_Q??@_C??SA?OA?B??O??AGA?P_??oOGQ??oOIaE???E@G?C_KT?E???EC_@C?OH_??M?QCAA?DCWIGGG??@?c??_A?QCXO??AO_?CC?C_Hi??C@@?_aWDO@O??G?G?H`@IQC??G_??OAC?@??s?O[i??G
C?_A?CI?Bcs??C?Dg?dGQ??P?????a?S?AA?P_?K?`O?G@G?OOIb_??W?_@?C_A?KT@_??W??PAA?C?OH_?B@G?__o@??DCWAAA???H?@_???_AC`E??ACG?E???CC@GAW?C?OOKG??_aWC?S???G?`EgS?@O?A?O??AK?AA???@G?CAm??WQ?@O???@G??pP_?EC?Oe
UA?GG??OG??C?
````
<!-- END-GRAPH -->

### S004074_C3648_L11344_L21428_425f6ebd4886.edges

<!-- BEGIN-GRAPH path="graphs/near_miss_99/archive/S004074_C3648_L11344_L21428_425f6ebd4886.edges" n="99" edges="693" sha256="5daf05204371b3527e3ce1c1f6c504d1d5db78e6685a7d4ea8e9584133cc1b3f" -->
````
~?@b{eCKA@_C?o?_@_?O?I_?Q??o?@O?AG?@A??H??@C??GG??OG?GGO?CCC??A?_?AOA??G_O?C@?O?CA?G?g@?AGG?G@@O?@?C@@?G?G__GO?G_A?G?S?@?C?D?C@?g?QACCC_?`K??K?OCa??S?GS_A?a??_W@?O_?OOK?AO?G?oG?P?@?WG?AAA@PA??CA?ACQ?G
AC?O?q?C@@?WGc???_G??GE?AC?`?gH??GGCGD?O_C?OC??OE?C?_A_B@??g?O?`_?OGG?A?OE?G@O??O@CK?_@@??g?_?E@GGO@G?C_Og`K??o?GOBS@G_?S@??E?`Q??G_D?`A?_W?@ACA?@GCCA?AOB??C__B??CO__Cc@?W??GGAC?B_SO_?CA?@W??GPGG?`??`
_?O?q@?CC?Q?KEAH???_H_?`???_?A@?K?HO@?gG?A?_O`AAA@OC?O?OD_@G??@??C?A_??_sG?@c_`?Q@_??_C_OGR??oW??@?`?K@G_@O??FAO?@aDG?AGO?T?D?`?GE?@AQG@?OG??CC??HCo?A?o??A?G?@CG?g___C_OE??GHSO??GO?_SO??OGQK???U??`?G?
GOR?_??`_C?GC?CEaG??@G?EAG???gH`????_q??QA?C`P??H_??@G?`G?KGG_CW???GOOC_?SPg????FC??GS??a?e??O?T@OG?_??O_CCiQG@CA??O??AO?ISSo?AK??G???P@E??G?ggG@@????gD@?OeC???__@G?@G_C`@P??W??C__??s?C_IAG@_??GS???SI
?_HE_???D??`?
````
<!-- END-GRAPH -->

### S004074_C3648_L11344_L21428_bd1b6cd34132.edges

<!-- BEGIN-GRAPH path="graphs/near_miss_99/archive/S004074_C3648_L11344_L21428_bd1b6cd34132.edges" n="99" edges="693" sha256="5e1c68d3d76ab629eea76b99349b35526ca76ae0879a4ec8c6eb99d6181027c9" -->
````
~?@b{eCKA@_C?o?_@_?O?G@G?__CC?AC?A@O?gO?S?_@AG@_?c@CA??a@?AO@A??EP?A?KO?O@AG??HG_?_OOGGS???GA_??@?O_G@O?Q?A`GCC?G??AA?C???`?CC`??QA?@??GG?OQ?@@?A@G??`?O?_@?_?S??O?IEIG?O?DEOP??a?OAA??G?WA???Oc?P???HI?
?G_??DH??c?O??HAA?@@d?_P?G_CA??SO@C?B??AAG@?A@i@?G_?GC_oGQOGGD???R?_?G?g??Cb??@?CGF?QCG@OG?O?H_SG?CGA?O?c??OQOC?ACG??_QC?_?P_g@?A?OG?C_??S?C??g@G?Paa@??D?C_AX@C?__C?AC?AA?A?@_I@K__??AO?PQC?G???a??AK_G
O???CO?AOOWp?C??CGE????OOESAP?AGAE?_cA?@C?CO@WC?Oo??G_H???A?GEgCG_?_@Ka_@?AW?_?A?_R??GO?c?C?OC@G_C?GO_?_?OApCCG?CW?C??CA?A?E?C_?D?O_?gC??_C_@aaOO?P?G@?@G@cCO_G@?C?E?AC?__G?@_??EGgCq_??cO@?C?OK`?A??A?G
?_G?BC_GO??@??AO??EP@bCC?@A@G?C?@?Ka_??eA??_Gg@g?R??C?G?OC@OOWO@G_?AC?AAC?_??_pCC?@E?OA@?W?@Q?A??@G?SOg?A@O?GC??@GEIOS?C?__@?G??QEOO`A?W?Ac?C???`AAG@G??WA?O?CKa_?GGGG??IO?g@gCo?O??OO?@@ACCECCa?A??AC??
WCA??ApCC?O@?
````
<!-- END-GRAPH -->

### S004103_C3839_L11298_L21694_2f38a0b8c8e6.edges

<!-- BEGIN-GRAPH path="graphs/near_miss_99/archive/S004103_C3839_L11298_L21694_2f38a0b8c8e6.edges" n="99" edges="693" sha256="b4bdf00b653b2bd1ffc2181ecdc920a72c4d56f517622be40203d7cf8cd92d7f" -->
````
~?@b??CE@_K?o@_@_?o?K?@_?E??K??K??E??@_??K???o??@_??@_???o???K???@_???E????K????K????E????@_????K?????o????@_????@__????oW????KB????@_K????E?W????K?W????K?K????E?g?aG??dd?CP??CaS?PC??QSg?aG??_Sg?aG??_
IS?PC??OQd?CP???ASg?aG???HQ_AG_???Qd?CP????Qd?CP????HQ_AG_???ASg?aG????Qd?CP????@IS?PC????ASg?aGC???ASg?aGK???@IS?PCE????Qd?CP@_???ASg?aGK????HQ_AG_o????Qd?CP@_?C??Qd?CP@_?A??HQ_AG_o??_?ASg?aGK??C??Qd
?CP@_?CO?@IS?OCE??G_?ASg?_GK??G_?ASg?gGK??CO?@IS?[CE??PC??Qd?B@@_?AG_?ASg?WGK??Ga??HQ_@__o??PC??Qd?B@@_??PC??Qd?B@@_??Ga??HQ_@__o??AG_?ASg?WGK???PC??Qd?B@@_??@CO?@IS?KCE???AG_?ASg?WGK??_AG_?AS_?WGK??O
@CO?@IO?KCE??S?PC??Q_?B@@_?A_AG_?AS??WGK??OO_`@AA?G?O?_@?_`@AACC?O?_@?A?_`@AACC?O?_@?A?OO_`@AA?G?O?_@QCCGGOO_?A?C?G?SO_`@AACG?O?_@??`AACCGGO_@?A?C?AACCGGOO`?A?C?G?CACCGGOO`?A?C?GAC@AACCGGO_@?A?C@AOO_`
@AA?G?O?_@?O_
````
<!-- END-GRAPH -->

### S004150_C3628_L11368_L21460_6075e4c95c16.edges

<!-- BEGIN-GRAPH path="graphs/near_miss_99/archive/S004150_C3628_L11368_L21460_6075e4c95c16.edges" n="99" edges="693" sha256="3eb3069f70b7c10cdb16a8677c7538ab26897065f8679d669c0cf828a6e71f7e" -->
````
~?@b{eCKA@_C?o?_@_?O?I_?I?@O?@O?AG?@A??H??@C??GG??OG?GGO?CCC??A?_?AOA??G_O?C@?O?CA?G?g@?AGG?G@@O?@?C@@?G?G__GO?G_A?G?S?@?C?D?C@?g?QACCC_?`K??K?OCa??S?GS_A?a??_W@?O_?OOK?AO?G?oG?P?@?WG?AAA@PA??CA?ACQ?G
AC?O?q?C@@?WGc???_G??GE?AC?`?gH??GGCGD?O_C?OC??OE?C?_A_B@??g?O?`_?OGG?A?OE?G@O??O@CK?_@@??g?_?E@GGO@G?C_Og`K??o?GOBS@G_?S@??E?`Q??G_D?`A?_W?@ACA?@GCCA?AOB??C__B??CO__Cc@?W??GGAC?B_SO_?CA?@W??GPGG?`??`
_?O?q@?CC?Q?KEAH???_H_?`???_?A@?K?HO@?gG?A?_O`AAA@OC?O?OD_@G??@??C?A_??_sG?@c_`?Q@_??_C_OGR??oW??@?`?K@G_@O??FAO?@aDG?AGO?T?D?`?GE?@AQG@?OG??CC??HCo?A?o??A?G?@CG?g___C_OE??GHSO??GO?_SO??OGQK???U??`?G?
GOR?_??`_C?GC?CEaG??@G?EAG???gH`????_q??QA?C`P??H_??@G?`G?KGG_CW???GOOC_?SPg????FC??GS??a?e??O?T@OG?_??O_CCiQG@CA??O??AO?ISSo?AK??G???P@E??G?ggG@@????gD@?OeC???__@G?@G_C`@P??W??C__??s?C_IAG@_??GS???SI
?_HE_???D??`?
````
<!-- END-GRAPH -->

### S004160_C3622_L11372_L21460_77163da048bd.edges

<!-- BEGIN-GRAPH path="graphs/near_miss_99/archive/S004160_C3622_L11372_L21460_77163da048bd.edges" n="99" edges="693" sha256="c03c18b3cca5f7b61162fb7224b7ad34687a7778467fac07b40956a1f47e8bac" -->
````
~?@b{eCKA@_C?o?_@_?O?I_?Q??o?@O?AG?@A??H??@C??GG??OG?GGO?CCC??A?_?AOA??G_O?C@?O?CA?G?g@?AGG?G@@O?@?C@@?G?G__GO?G_A?G?S?@?C?D?C@?g?QACCC_?`K??K?OCa??S?GS_A?a??_W@?O_?OOK?AO?G?oG?P?@?WG?AAA@PA??CA?ACQ?G
AC?O?q?C@@?WGc???_G??GE?AC?`?gH??GGCGD?O_C?OC??OE?C??I_B@??g?O?`_?OGG?A?OE?G@O??O@CK?_@@??g?_?E@GGO@G?C_Og`K??o?GOBS@G_?S@??E?`Q??G_D?`A?_W?@ACA?@GCCA?AOB??C__B??CO__Cc@?W??GGAC?B_SO_?CA?@W??GPGGC_??`
_?O?q@?CC?Q?KEAH???_H_?`???_?A@?K?HO@?gG?A?_O`AAA@OC?O?OD_@G??@??C?A_??_sG?@c_`?Q@_??_C_OGR??oW??@?`?K@G_@O??FAO?@aDG?AGO?T?D?`?GE?@AQG@?OG??CC??HCo?A?o??A?G?@CG?g___C_OE??GHSO??GO?_SO??OGQK???U??`?G?
GOR?_??`_C?GC?CEaG??@G?EAG???gH`????_q??QA?C`P??H_??@G?`G?KGG_CW???GOOC_?SPg????FC??GS??a?e??O?T@OG?_??O_CCiQG@CA??O??AO?ISSo?AK??G???P@E??G?ggG@@????gD@?OeC???__@G?@G_C`@P??W??C__??s?C_IAG@_??GS???SI
?_HE_???D??`?
````
<!-- END-GRAPH -->

### S004179_C3617_L11378_L21468_9caeacc2a246.edges

<!-- BEGIN-GRAPH path="graphs/near_miss_99/archive/S004179_C3617_L11378_L21468_9caeacc2a246.edges" n="99" edges="693" sha256="e53bc6693e496a89aa889314a6e1a9e83fdcd525cdfcc600f0c689a245c31cde" -->
````
~?@b{eCKA@_C?o?_@_?O?I_?Q??o?@O?AG?@A??H??@C??GG??OG?GGO?CCC??A?_?AOA??G_O?C@?O?CA?g?g@?AGG?G@@O?@?C@@?G?G__?O?G_A?G?S?@?C?D?C@?g?QACCC_?`K??K?OCa??S?GS_A?a??_W@?O_?OOK?AO?G?oG?P?@?WG?AAA@PA??CA?ACQ?G
AC?O?q?C@@?WGc???_G??GE?AC?`?gH??GGCGD?O_C?OC??OE?C?_A_B@??g?O?`_?OGG?A?OE?G@O??O@CK?_@@??g?_?E@GGO@G?C_Og`K??o?GOBS@G_?S@??E?`Q??G_D?`A?_W?@ACA?@GCCA?AOB??C__B??CO__Cc@?W??GGAC?B_SO_?CA?@W??GPGG?`??`
_?O?q@?CC?Q?KEAH???_H_?`???_?A@?K?HO@?gG?A?_O`AAA@OC?O?OD_@G??@??C?A???_{G?@c_`?Q@_??_C_OGR??oW??@?`?K@G_@O??FAO?@aDG?AGO?T?D?`?GE?@AQG@?OG??CC??HCo?A?o??A?G?@CG?g___C_OE??GHSO??GO?_SO??OGQK???U??`?G?
GOR?_??`_C?GC?CEaG??@G?EAG???gH`????_q??QA?C`P??H_??@G?`G?KGG_CW???GOOC_?SPg????FC??GS??a?e??O?T@OG?_??O_CCiQG@CA??O??AO?ISSo?AK??G???P@E??G?ggG@@????gD@?OeC???__@G?@G_C`@P??W??C__??s?C_IAG@_??GS???SI
?_HE_???D??`?
````
<!-- END-GRAPH -->

### S004197_C3799_L11332_L21714_59bd8e55b951.edges

<!-- BEGIN-GRAPH path="graphs/near_miss_99/archive/S004197_C3799_L11332_L21714_59bd8e55b951.edges" n="99" edges="693" sha256="7d9eb2dc5d2019c0213ac02f5213560dd96a267608cc799126e4ee39ee9d9305" -->
````
~?@b??CE@_K?o@_@_?o?K?@_?E??K??K??E??@_??K???o??@_??@_???o???K???@_???E????K????K????E????@_????K?????o????@_????@__????oW????KB????@_K????E?W????K?W????K?K????E?g?aG??dd?CP??CaS?PC??QSg?aG??_Sg?aG??_
IS?PC??OQd?CP???ASg?aG???HQ_AG_???Qd?CP????Qd?CP????HQ_AG_???ASg?aG????Qd?CP????@IS?PC????ASg?aGC???ASg?aGK???@IS?PCE????Qd?CP@_??C?Sg?aGK????HQ_AG_o????Qd?CP@_?C??Qd?CP@_?A??HQ_AG_o??_?ASg?aGK??C??Qd
?CP@_?CO?@IS?OCE??G_?ASg?_GK??G_?ASg?gGK??CO?@IS?[CE??PC??Qd?B@@_?AG_?ASg?WGK??Ga??HQ_@__o??PC??Qd?B@@_??PC??Qd?B@@_??Ga??HQ_@__o??AG_?ASg?WGK???PC??Qd?B@@_??@CO?@IS?KCE???AG_?ASg?WGK??_AG_?AS_?WGK??O
@CO?@IO?KCE??S?PC??Q_?B@@_?A_AG_?AS??WGK??OO_`@AA?G?O?_@?_`@AACC?O?_@?A?_`@AACC?O?_@?A?OO_`@AA?G?O?_@QCCGGOO_?A?C?G?SO?p@AACG?O?_@??`AACCGGO_@?A?C?AACCGGOO`?A?C?G?CACCGGOO`?A?C?GAC@AACCGGO_@?A?C@AOO_`
@AA?G?O?_@?O_
````
<!-- END-GRAPH -->

### S004200_C3774_L11344_L21680_5ba84c8c818a.edges

<!-- BEGIN-GRAPH path="graphs/near_miss_99/archive/S004200_C3774_L11344_L21680_5ba84c8c818a.edges" n="99" edges="693" sha256="4f7817657732ea5ac2fcea37132e4c13e6c96f7c0ab47ad0bb5a0a0d8380b0ab" -->
````
~?@b{eCKA@_C?o?_@_?O?G_@C?_GC?OA?GCgC_C?oA?CGSG?CCH?A_O_D?C?GA?@_ac?CHc??HW_?AODQA@?OA?o?@CIQ??AL@A?GC?G?O?PAGCCIGOOA?t?AC?_?Gc@G?H???@?GB??GA@@?_CAC?O_???A@OOP?g@GCE??C?KA?W?A?@AI?G_SE?@??_?CAOC@?AA_
CG?_GOD?H??_@??A??W?@?aacG@C??_@c@?AA?O?W_??c?G@CDQ?_OGO?[OA?K?A??@@CIC_C???_AL?O_Q?ABGC?@G??GACc??GO?o???B??OGCA???OG?AC??OC`A??@?_?_O?OOPI?C_??b@@_?O?K??P?g@_AA?O@?G?I?Gd?W??`F?O?G?OAO?G?OOC?I_@A?O?
G?_GPO?c?@G_oG?O?G??XCOO??CAacA?OC?@c??_X?C?GG??W_C@a???caI???_CDQ?C_CKG@?A?aO?AC??c??o???o?OG?@A?OG??OG?GO_BOG?C@CG??OG?g???_OCCCg?CoA_G??AH@_C??o`OO??CO_EA?_C@@??@?GA_AS?W???__AC[O?GC?H?B?@OA?D?OA_?
O_OG?gO?GGAD??c??@?CCaBG?OA?@GD?OCCKG??_H??`??@W??c?K??B?CA??GW?@ACA?@?_AC__GA_BO?@?O_?CA?A?Q?g??GCOOg_@?GO?OA_G??cECO?GO?_?`OO?@A?Y?G@?CAC@@??OAI?S?@G_?G?S@?CKG?Gc?GO?CIG?@W?H?o?A?OG??t??AE?CKA?O?AD?
?@AA?__BO?PA?
````
<!-- END-GRAPH -->

### S004220_C3804_L11336_L21738_3feffef1cb0b.edges

<!-- BEGIN-GRAPH path="graphs/near_miss_99/archive/S004220_C3804_L11336_L21738_3feffef1cb0b.edges" n="99" edges="693" sha256="1c082472d9d2b85f227841fc912540dc580bca0898db0214af709646385a49c7" -->
````
~?@b??CE@_K?o@_@_?o?K?@_?E??K??K??E??@_??K???o??@_??@_???o???K???@_???E????K????K????U????@_????K?????o????@_????@__????oW????KB????@_K????E?W????K?W????K?K????E?g?aG??dd?CP??CaS?PC??QSg?aG??_Sg?aG??_
IS?PC??OQd?CP???ASg?aG???HQ_AG_???Qd?CP????Qd?CP????HQ_AG_???ASg?aG????Qd?CP????@IS?PC????ASg?aGC???ASg?aGK???@IS?PCE????Qd?CP@_???ASg?aGK????HQ_AG_o????Qd?CP@_?C??Qd?CP@_?A??HQ_AG_o??_?ASg?aGK??C??Qd
?CP@_?CO?@IS?OCE??G_?ASg?_GK??G_??Sg?gGK??CO?@IS?[CE??PC??Qd?B@@_?AG_?ASg?WGK??Ga??HQ_@__o??PC??Qd?B@@_??PC??Qd?B@@_??Ga??HQ_@__o??AG_?ASg?WGK???PC??Ad?B@@__?@CO?@IS?KCE???AG_?ASg?WGK??_AG_?AS_?WGK??O
@CO?@IO?KCE??S?PC??Q_?B@@_?A_AG_?AS??WGK??OO_`@AA?G?O?_@?_`@AACC?O?_@?A?_`@AACC?O?_@?A?OO_`@AA?G?O?_@QCCGGOO_?A?C?G?SO_`@AACG?O?_@??`AACCGGO_@?A?C?AACCGGOO`?A?C?G?CACCGGOO`?A?C?GAC@AACCGGO_@?A?C@AOO_`
@AA?G?O?_@?O_
````
<!-- END-GRAPH -->

### S004221_C3603_L11392_L21482_0126474ec5d5.edges

<!-- BEGIN-GRAPH path="graphs/near_miss_99/archive/S004221_C3603_L11392_L21482_0126474ec5d5.edges" n="99" edges="693" sha256="e157bdbac030b12f9e8e7d286c897b97210b132f4ade66e5f6c02a6d9d0efa70" -->
````
~?@b{eCKA@_C?o?_@_?O?I_?Q??o?@O?AG?`A??H??@C??GG??OG?GGO?CCC??A?_?AOA??G_O?C@?O?CA?G?g@?AGG?G@@O?@?C@@?G?G__GO?G_A?G?S?@?C?D?C@?g?OACCC_?`K??K??Ca?OS?GS_A?a??_W@?O_?OOK?AO?G?oG?P?@?WG?AAA@PA??CA?ACQ?G
AC?O?q?C@@?WGc???_G??GE?AC?`?gH??GGCGD?O_C?OC??OE?C?_A_B@??g?O?`_?OGG?A?OE?G@O??O@CK?_@@??g?_?E@GGO@G?C_Og`K??o?GOBS@G_?S@??E?`Q??G_D?`A?_W?@ACA?@GCCA?AOB??C__B??CO__Cc@?W??GGAC?B_SO_?CA?@W??GPGG?`??`
_?O?q@?CC?Q?KEAH???_H_?`???_?A@?K?HO@?gG?A?_O`AAA@OC?O?OD_@G??@??C?A_??_sG?@c_`?Q@_??_C_OGR??oW??@?`?K@G_@O??FAO?@aDG?AGO?T?D?`?GE?@AQG@?OG??CC??HCo?A?o??A?G?@CG?g___C_OE??GHSO??GO?_SO??OGQK???U??`?G?
GOR?_??`_C?GC?CEaG??@G?EAG???gH`????_q??QA?C`P??H_??@G?`G?KGG_CW???GOOC_?SPg????FC??GS??a?e??O?T@OG?_??O_CCiQG@CA??O??AO?ISSo?AK??G???P@E??G?ggG@@????gD@?OeC???__@G?@G_C`@P??W??C__??s?C_IAG@_??GS???SI
?_HE_???D??`?
````
<!-- END-GRAPH -->

### S004251_C3593_L11402_L21492_b8ee728d58b0.edges

<!-- BEGIN-GRAPH path="graphs/near_miss_99/archive/S004251_C3593_L11402_L21492_b8ee728d58b0.edges" n="99" edges="693" sha256="1f12e464257c667e34f98a4b16d8e33c643f96ab134bbdae3474fc3da38e393a" -->
````
~?@b{eCKA@_C?o?_@_?O?I_?Q??o?@O?AG?@A??H??@C??GG??OG?GGO?CCC??A?_?AOA??G_O?C@?O?CA?G?g@?AGG?G@@O?@?C@@?G?G__GO?G_A?G?S?@?C?D?C@?g?QACCC_?`K??K?OCa??S?GS_A?a??_W@?O_?OOK?AO?G?oG?P?@?WG?AAA@PA??CA?AcQ??
AC?O?q?C@@?WGc???_G??GE?AC?`?GH?GGGCGD?O_C?OC??OE?C?_A_B@??g?O?`_?OGG?A?OE?G@O??O@CK?_@@??g?_?E@GGO@G?C_Og`K??o?GOBS@G_?S@??E?`Q??G_D?`A?_W?@ACA?@GCCA?AOB??C__B??CO__Cc@?W??GGAC?B_SO_?CA?@W??GPGG?`??`
_?O?q@?CC?Q?KEAH???_H_?`???_?A@?K?HO@?gG?A?_O`AAA@OC?O?OD_@G??@??C?A_??_sG?@c_`?Q@_??_C_OGR??oW??@?`?K@G_@O??FAO?@aDG?AGO?T?D?`?GE?@AQG@?OG??CC??HCo?A?o??A?G?@CG?g___C_OE??GHSO??GO?_SO??OGQK???U??`?G?
GOR?_??`_C?GC?CEaG??@G?EAG???gH`????_q??QA?C`P??H_??@G?`G?KGG_CW???GOOC_?SPg????FC??GS??a?e??O?T@OG?_??O_CCiQG@CA??O??AO?ISSo?AK??G???P@E??G?ggG@@????gD@?OeC???__@G?@G_C`@P??W??C__??s?C_IAG@_??GS???SI
?_HE_???D??`?
````
<!-- END-GRAPH -->

### S004257_C3787_L11350_L21744_1f22ffc9af65.edges

<!-- BEGIN-GRAPH path="graphs/near_miss_99/archive/S004257_C3787_L11350_L21744_1f22ffc9af65.edges" n="99" edges="693" sha256="c1aebb49e031f6eb4bf009a3cb09c0b7b45e771b27b0a9eff8c390f6fe825241" -->
````
~?@b??CE@_K?o@_@_?o?K?@_?E??K??K??E??@_??K???o??@_??@_???o???K???@_???E????K????K????E????@_????K?????o????@_????@__????oW????KB????@_K????E?W????K?W????K?[????E?g?aG??dd?CP??CaS?PC??QSg?aG??_Sg?aG??_
IS?PC???Qd?CP???ASg?aG???HQ_AG_???Qd?CP????Qd?CP????HQ_AG_???ASg?aG????Qd?CP????@IS?PC????ASg?aGC???ASg?aGK???@IS?PCE????Qd?CP@_???ASg?aGK????HQ_AG_o????Qd?CP@_?C??Qd?CP@_?A??HQ_AG_o??_?ASg?aGK??C??Qd
?CP@_?CO?@IS?OCE??G_?ASg?_GK??G_?ASg?gGK??CO?@IS?[CE??PC??Qd?B@@_?AG_?ASg?WGK??Ga??HQ_@__o??PC??Qd?B@@_??PC??Qd?B@@_??Ga??HQ_@__o??AG_?ASg?WGK???PC??Qd?B@@_??@CO?@IS?KCE???AG_?ASg?WGK??_AG_?AS_?WGK??O
@CO?@IO?KCE??S?PC??Q_?B@@_?A_AG_?AS??WGK??OO_`@AA?G?O?_@?_`@AACC?O?_@?A?_`@AACC?O?_@?A??O_`@AAAG?O?_@QCCGGOO_?A?C?G?SO_`@AACG?O?_@??`AACCGGO_@?A?C?AACCGGOO`?A?C?G?CACCGGOO`?A?C?GAC@AACCGGO_@?A?C@AOO_`
@AA?G?O?_@?O_
````
<!-- END-GRAPH -->

### S004282_C3590_L11410_L21512_878db004760f.edges

<!-- BEGIN-GRAPH path="graphs/near_miss_99/archive/S004282_C3590_L11410_L21512_878db004760f.edges" n="99" edges="693" sha256="ee6a68ed90b6a74361542ffb2d96171e07d985fb5316f01fba3eefba7e2fd7fb" -->
````
~?@b{eCKA@_C?o?_@_?O?I_?Q??o?@O?AG?@A??H??@C??GG??OG?GGO?CCC??A?_?AOA??G_O?C@?O?CA?G?g@?AGG?G@@O?@?C@@?G?G__GO?G_A???S?@?C?D?C@?g?QACCC_?`K??K?OCa??S?GS_A?a??_W@?O_?OOK?IO?G?oG?P?@?WG?AAA@PA??CA?ACQ?G
AC?O?qO?@@?WGc???_G??GE?AC?`?gH??GGCGD?O_C?OC??OE?C?_A_B@??g?O?`_?OGG?A?OE?G@O??O@CK?_@@??g?_?E@GGO@G?C_Og`K??o?GOBS@G_?S@??E?`Q??G_D?`A?_W?@ACA?@GCCA?AOB??C__B??CO__Cc@?W??GGAC?B_SO_?CA?@W??GPGG?`??`
_?O?q@?CC?Q?KEAH???_H_?`???_?A@?K?HO@?gG?A?_O`AAA@OC?O?OD_@G??@??C?A_??_sG?@c_`?Q@_??_C_OGR??oW??@?`?K@G_@O??FAO?@aDG?AGO?T?D?`?GE?@AQG@?OG??CC??HCo?A?o??A?G?@CG?g___C_OE??GHSO??GO?_SO??OGQK???U??`?G?
GOR?_??`_C?GC?CEaG??@G?EAG???gH`????_q??QA?C`P??H_??@G?`G?KGG_CW???GOOC_?SPg????FC??GS??a?e??O?T@OG?_??O_CCiQG@CA??O??AO?ISSo?AK??G???P@E??G?ggG@@????gD@?OeC???__@G?@G_C`@P??W??C__??s?C_IAG@_??GS???SI
?_HE_???D??`?
````
<!-- END-GRAPH -->

### S004282_C3780_L11358_L21754_fdae118b48ef.edges

<!-- BEGIN-GRAPH path="graphs/near_miss_99/archive/S004282_C3780_L11358_L21754_fdae118b48ef.edges" n="99" edges="693" sha256="db5a55b9c3df2a6ab72a11f6693d39a62c0b5fa8ad913aa7d63ada248897eb33" -->
````
~?@b??CE@_K?o@_@_?o?K?@_?E??K??K??E??@_??K???o??@_??@_???o???K???@_???E????K????K????E????@_????K?????o????@_????@__????oW??A?KB????@_K????E?W????K?W????K?K????E?g?aG??dd?CP??CaS?PC??QSg?aG??_Sg?aG??_
IS?PC??OQd?CP???ASg?aG???HQ_AG_???Qd?CP????Qd?CP????HQ_AG_???ASg?aG????Qd?CP????@IS?PC????ASg?aGC???ASg?aGK???@IO?PCE????Qd?CP@_???ASg?aGK????HQ_AG_o????Qd?CP@_?C??Qd?CP@_?A??HQ_AG_o??_?ASg?aGK??C??Qd
?CP@_?CO?@IS?OCE??G_?ASg?_GK??G_?ASg?gGK??CO?@IS?[CE??PC??Qd?B@@_?AG_?ASg?WGK??Ga??HQ_@__o??PC??Qd?B@@_??PC??Qd?B@@_??Ga??HQ_@__o??AG_?ASg?WGK???PC??Qd?B@@_??@CO?@IS?KCE???AG_?ASg?WGK??_AG_?AS_?WGK??O
@CO?@IO?KCE??S?PC??Q_?B@@_?A_AG_?AS??WGK??OO_`@AA?G?O?_@?_`@AACC?O?_@?A?_`@AACC?O?_@?A?OO_`@AA?G?O?_@QCCGGOO_?A?C?G?SO_`@AACG?O?_@??`AACCGGO_@?A?C?AACCGGOO`?A?C?G?CACCGGOO`?A?C?GAC@AACCG?O_@OA?C@AOO_`
@AA?G?O?_@?O_
````
<!-- END-GRAPH -->

### S004298_C3776_L11362_L21762_01bbc18972e6.edges

<!-- BEGIN-GRAPH path="graphs/near_miss_99/archive/S004298_C3776_L11362_L21762_01bbc18972e6.edges" n="99" edges="693" sha256="3aa27e6ff534ede3baf7b277be67ff686498fa68a14afdcb370047a984a14a67" -->
````
~?@b??CE@_K?o@_@`?o?K?@_?E??K??K??E??@_??K???o??@_??@_???o???K???@_???E????K????K????E????@_????K?????o????@_????@__????oW????KB????@_K????E?W????K?W????K?K????E?g?aG??dd?CP??CaS?PC??QSg?aG??_Sg?aG??_
IS?PC??OQd?CP???ASg?aG???HQ?AG_???Qd?CP????Qd?CP????HQ_AG_???ASg?aG????Qd?CP????@IS?PC????ASg?aGC???ASg?aGK???@IS?PCE????Qd?CP@_???ASg?aGK????HQ_AG_o????Qd?CP@_?C??Qd?CP@_?A??HQ_AG_o??_?ASg?aGK??C??Qd
?CP@_?CO?@IS?OCE??G_?ASg?_GK??G_?ASg?gGK??CO?@IS?[CE??PC??Qd?B@@_?AG_?ASg?WGK??Ga??HQ_@__o??PC??Qd?B@@_??PC??Qd?B@@_??Ga??HQ_@__o??AG_?ASg?WGK???PC??Qd?B@@_??@CO?@IS?KCE???AG_?ASg?WGK??_AG_?AS_?WGK??O
@CO?@IO?KCE??S?PC??Q_?B@@_?A_AG_?AS??WGK??OO_`@AA?G?O?_@?_`@AACC?O?_@?A?_`@AACC?O?_@?A?OO_`@AA?G?O?_@QC?GGOO_?I?C?G?SO_`@AACG?O?_@??`AACCGGO_@?A?C?AACCGGOO`?A?C?G?CACCGGOO`?A?C?GAC@AACCGGO_@?A?C@AOO_`
@AA?G?O?_@?O_
````
<!-- END-GRAPH -->

### S004312_C3762_L11370_L21754_96cd788e6e80.edges

<!-- BEGIN-GRAPH path="graphs/near_miss_99/archive/S004312_C3762_L11370_L21754_96cd788e6e80.edges" n="99" edges="693" sha256="9c876bea751e71bcdf1f8738c087edb58925fad122a480b8b04021e5f910ffc5" -->
````
~?@b??CE@_K?o@_@_?o?K?@_?E??K??K??E??@_??K???o??@_??@_???o???K???@_???E????K????K????E????@_????K?????o????@_????@__????oW????KB????@_K????E?W????K?W????K?K????E?GCaG??dd?CP??CaS?PC??QSg?aG??_Sg?aG??_
IS?PC??OQd?CP???ASg?aG???HQ_AG_???Qd?CP????Qd?CP????HQ_AG_???ASg?aG????Qd?CP????@IS?PC????ASg?aGC???ASg?aGK????IU?PCE????Qd?CP@_???ASg?aGK????HQ_AG_o????Qd?CP@_?C??Qd?CP@_?A??HQ_AG_o??_?ASg?aGK??C??Qd
?CP@_?CO?@IS?OCE??G_?ASg?_GK??G_?ASg?gGK??CO?@IS?[CE??PC??Qd?B@@_?AG_?ASg?WGK??Ga??HQ_@__o??PC??Qd?B@@_??PC??Qd?B@@_??Ga??HQ_@__o??AG_?ASg?WGK???PC??Qd?B@@_??@CO?@IS?KCE???AG_?ASg?WGK??_AG_?AS_?WGK??O
@CO?@IO?KCE??S?PC??Q_?B@@_?A_AG_?AS??WGK??OO_`@AA?G?O?_@?_`@AACC?O?_@?A?_`@AACC?O?_@?A?OO_`@AA?G?O?_@QCCGGOO_?A?C?G?SO_`@AACG?O?_@??`AACCGGO_@?A?C?AACCGGOO`?A?C?G?CACCGGOO`?A?C?GAC@AACCGGO_@?A?C@ASO__
@AA?G?O?_@?O_
````
<!-- END-GRAPH -->

### S004319_C3767_L11370_L21766_98d647b560ba.edges

<!-- BEGIN-GRAPH path="graphs/near_miss_99/archive/S004319_C3767_L11370_L21766_98d647b560ba.edges" n="99" edges="693" sha256="432defe9353af2d9f138f1f575991dca20ec00b23313b87918b71aa4e7897951" -->
````
~?@b??CE@_K?o@_@_?o?K?@_?E??K??K??E??@_??K???o??@_??@_???o???K???@_???E????K????K????E????@_????K?????o????@_????@__????oW????KB????@_K????E?W????K?W????K?K????E?g?aG??dd?CP??CaS?PC??QSg?aG??_Sg?aG??_
IS?PC??OQd?CP???ASg?aG???HQ_AG_???Qd?CP????Qd?CP????HQ_AG_???ASg?aG????Qd?CP????@IS?PC????ASg?aGC???ASg?aGK@??@IS?PCE????Qd?CP@_???ASg?aGK????HQ_AG_o????Qd?CP@_?C??Qd?CP@_?A??HQ_AG_o??_?ASg?aGK??C??Qd
?CP@_?CO?@IS?OCE??G_?ASg?_GK??G_?ASg?gGK??CO?@IS?[CE??PC??Qd?B@@_?AG_?ASg?WGG??Ga??HQ_@__o??PC??Qd?B@@_??PC??Qd?B@@_??Ga??HQ_@__o??AG_?ASg?WGK???PC??Qd?B@@_??@CO?@IS?CCE?_?AG_?ASg?WGK??_AG_?AS_?WGK??O
@CO?@IO?KCE??S?PC??Q_?B@@_?A_AG_?AS??WGK??OO_`@AA?G?O?_@?_`@AACC?O?_@?A?_`@AACC?O?_@?A?OO_`@AA?G?O?_@QCCGGOO_?A?C?G?SO_`@AACG?O?_@??`AACCGGO_@?A?C?AACCGGOO`?A?C?G?CACCGGOO`?A?C?GAC@AACCGGO_@?A?C@AOO_`
@AA?G?O?_@?O_
````
<!-- END-GRAPH -->

### S004326_C3564_L11428_L21512_becbca394bf1.edges

<!-- BEGIN-GRAPH path="graphs/near_miss_99/archive/S004326_C3564_L11428_L21512_becbca394bf1.edges" n="99" edges="693" sha256="cd0e68c43010461806245ce518eaaaba8abe643ae6b880ffa21bc9a15d776782" -->
````
~?@b{eCKA@_C?o?_@_?O?GE?OAC_O?H?G?QDG?@K????`_a@?O?HA??O`@@AA?OOGCOO_??Cc????_Ca?GC_?GC?B?EG?@G?XOGO?@`@_?@oG?OGG_W?GOCOFAO?GK@O@_A@W?C?_I??cGC@O?@?AO?WW?I?CC@CECQ?CQ?_@B?AGOC?@?G_G_E___QE?@?O?AT?O?A?
?CI__?@@?O_U?GA?OCA???@COCG??`???CH??@G????G@???Ga?G@Gg??@?GD??cc_O?EGG?QDGG??XOACS??G?@`?@_??@?GD_@?H???_I?@?_Q???OS???AO??G?@`_G_@W?_@C@C@@G??Ag@C_GCB???SOG`?O?OAW?CG_G_GGA@A_?O`_?P@?A?PGCs@?A?G@?G`
@I__?OO@A@OA?D_AG@GC?P?EC???CO@A?C`?_?`??@?c?GQ?O?Q???CGAG?E_???a?G?E?@g????O_UGO@?AQ`???A_D?_G?DHG???S???H?GS???A?EEHG?C@??W?_@?PC@G?OQ???I`C_@?K?GC_??DCaC?AC?_G??W?CGAG_cA?@??CI?@`_?OC?K_A??CQ@OCA?A
?S_@??G`?gG@@G@?G??_D?GD_A?Q?@?UCO?@g???A@AC@?@G`?AQO??ICOGG?GPG?DI??@O@?AAEa??GS????WGQ??@??C@?E?GC@C?Q?O?_?OQ??AcQ@?B?G?C?GC_?@QGO?`??G??_G?E?@_G_e????P?@WP?@g??G?`@Q??@?@GO?`??J@?aQ??A?AC_?Q??SH???
AG?GYG?GS??@G
````
<!-- END-GRAPH -->

### S004326_C3564_L11428_L21512_c6cebc435ff1.edges

<!-- BEGIN-GRAPH path="graphs/near_miss_99/archive/S004326_C3564_L11428_L21512_c6cebc435ff1.edges" n="99" edges="693" sha256="2ed93b34d596229c0dc301bfb3996e8e93aff960e35d4d1515d6ff61db8b835d" -->
````
~?@b{eCKA@_C?o?_@_?O?I_?Q??o?@O?AG?@A??H??@C??GG??OG?_GOC?CC??A?_??OA??G_O?C@?O??A?G?_@?A?CAG@??K@?C@??G?G_O?O?GA?OG?OO?AC?D?G??g??K?BC_?a_G?K?P@?O?S??B?K?a?P__O?O_@CF??AO?AMA??P?H_E??AA??KK??CAC?CCO_
AC?_?gc?@@??oB???_G?ASG??C?_DG?g?GGC?c_D?C?OC?Cg@???_AH?@_?_?O?`GGG?CAA?OQ@O??K?O@O_@_@???g@O?GG?o?@G??@JGa_G?o??ATKOOC?SA_?@O?K??G_???{P__O@A?A___P@o?AO@@O@?GwG?CO??BBH_E??GG?eO??BB??CAG?q?O?OO_?`@@C
_?_?h??CC@EG??K?o??_ICD_??HO??@?H`C@?DG??A?_U?G_GHG??O?OCQ`_??Q_???A_O?GES?A?B??QCc?@??@IGg??oQ_??_?HSOO?@OG?OEg??O?o?AGgO@????sWG?@AD??A?IA?P@_?HAA??OOS??b_?@CU??_??BAW@??GGIOO?AX??B???OGG?cA?K`?@?_?
GOCCG@@C_G?K??CCDI??CW_?K????gY?O@O?GD???K?CcE?PCc????Oa_?KB_?Gq_???AP@??SWOGGG?OI???B??a@W?_gO@???P_??OcA`GD???A_`C??AQ@OQAA??CD?AG??PA`@?U??_??H_???gOA_Pg@?O?HO???@K?`?CE?PH????a??o_Q??w?BI???CO??U?
@OH`?_G?Q_???
````
<!-- END-GRAPH -->

### S004373_C3757_L11386_L21794_ccb6a5a0105b.edges

<!-- BEGIN-GRAPH path="graphs/near_miss_99/archive/S004373_C3757_L11386_L21794_ccb6a5a0105b.edges" n="99" edges="693" sha256="825de04e365c2196ba3e3bbf0c384a694d40b285bd7b103b3d2d4145a214b8eb" -->
````
~?@b??CE@_K?oD_@_?o?K?@_?E??K??K??E??@_??K???o??@_??@_???o???K???@_???E????K????K????E????@_????K?????o????@_????@__????oW????KB????@_C????E?W????K?W????K?K????E?g?aG??ld?CP??CaS?PC??QSg?aG??_Sg?aG??_
IS?PC??OQd?CP???ASg?aG???HQ_AG_???Qd?CP????Qd?CP????HQ_AG_???ASg?aG????Qd?CP????@IS?PC????ASg?aG????ASg?aGK????IS?PCE?@??Qd?CP@_???ASg?aGK????HQ_AG_o????Qd?CP@_?C??Qd?CP@_?A??HQ_AG_o??_?ASg?aGK??C??Qd
?CP@_?CO?@IS?OCE??G_?ASg?_GK??G_?ASg?gGK??CO?@IS?[CE??PC??Qd?B@@_?AG_?ASg?WGK??Ga??HQ_@__o??PC??Qd?B@@_??PC??Qd?B@@_??Ga??HQ_@__o??AG_?ASg?WGK???PC??Qd?B@@_??@CO?@IS?KCE???AG_?ASg?WGK??_AG_?AS_?WGK??O
@CO?@IO?KCE??S?PC??Q_?B@@_?A_AG_?AS??WGK??OO_`@AA?G?O?_@?_`@AACC?O?_@?A?_`@AACC?O?_@?A?OO_`@AA?G?O?_@QCCGGOO_?A?C?G?SO_`@AACG?O?_@??`AACCGGO_@?A?C?AACCGGOO`?A?C?G?CACCGGOO`?A?C?GAC@AACCGGO_@?A?C@AOO_`
@AA?G?O?_@?O_
````
<!-- END-GRAPH -->

### S004389_C3531_L11452_L21518_b6ef9a5b5b74.edges

<!-- BEGIN-GRAPH path="graphs/near_miss_99/archive/S004389_C3531_L11452_L21518_b6ef9a5b5b74.edges" n="99" edges="693" sha256="541764c60e80fd213b26d4b160ce2e2638bfeaa11e6228fdff67ef9c0ff2ee63" -->
````
~?@b???C@?G?_@?@??_?G?@?_C@?G@?G?_C?G@?@?G?C?_?G@??G@??C?_?@?G??G@?_?_C@?@?G@?@?G?_?_C?G?G@?@?@?G?C?C?_?G?G@??G?G@?_C?C?_G@?@?G@?G?G@?C?_?_C?G@?@?G?G@?@?G?C?_?_C?_?CO?McC??a?@s_O?AG?FQO_?CO?M_O_?CO?M_
GO?AG?FOQC??a?@sAO_?CO?M_hA??P??qBQC??a?@CFQC??a??CBhA??P??A?yO_?CO??_FQC??a??C?\GO?AG??O?yO_?COC?_?yO_?COC?_?\GO?AGA?O?FQC??a?_C??yO_?COC?_?BhA??P?OA??FQC??a?_C??FQC??b?_CC?BhA??O_OA@??yO_?CGC?_G?FQC
??`?_C?_?\GO?ACA?OP??yO_??GC?_P??yO_??GC?_G_?\GO?GCA?OAG?FQC?A@?_C?P??yO_?OGC?_@C?BhA?@?_OA?AG?FQC?A@?_C?AG?FQC?A@?_C?@C?BhA?@?_OA??P??yO_?OGC?_?AG?FQC?A@?_C??G_?\GP?GCA?O??P??yOa?OGC?_??P??yOa?OGC?_?
?G_?\GP?GCA?OO?AG?FQ?OA@?_CA??P??yOA?OGC?__P?a@CA?C?G?O?`?a@CAGC?G?O?_@@?a@CAGC?G?O?_@?_P?a@CA?C?G?O?qGCOG_P?_@?A?C?CP?a@CAGC?G?O?_?`CAGCOG_O?_@?A?AAGCOG_P?_@?A?C?CAGCOG_P?_@?A?CAC@CAGCOG_O?_@?A@A?P?a
@CAGC?G?O?_O_
````
<!-- END-GRAPH -->

### S004401_C3751_L11394_L21808_ba7c165b3d81.edges

<!-- BEGIN-GRAPH path="graphs/near_miss_99/archive/S004401_C3751_L11394_L21808_ba7c165b3d81.edges" n="99" edges="693" sha256="984be24eab91edbb0b5c7f173356743bb0d88302e1915978e92a7794f3090524" -->
````
~?@b??CE@_K?o@_@`?o?K?@_?E??K??K??E??@_??K???o??@_??@_???o???K???@_???E????K????K????E????@_????K?????o????@_????@__????oW????KB????@_K????E?W????K?W????K?K????E?g?aG??dd?CP??CaS?PC??QSg?aG??_Sg?aG??_
IS?PC??OQd?CP???ASg?aG???HQ_AG_???Qd?CP????Qd?CP????HQ_AG_???ASg?aG????Qd?CP????@IS?PC????ACg?aGC???ASg?aGK????IS?PCE?@??Qd?CP@_???ASg?aKG????HQ_AG_o????Qd?CP@_?C??Qd?CP@_?A??HQ_AG_o??_?ASg?aGK??C??Qd
?CP@_?CO?@IS?OCE??G_?ASg?_GK??G_?ASg?gGK??CO?@IS?[CE??PC??Qd?B@@_?AG_?ASg?WGK??Ga??HQ_@__o??PC??Qd?B@@_??PC??Qd?B@@_??Ga??HQ_@__o??AG_?ASg?WGK???PC??Qd?B@@_??@CO?@IS?KCE???AG_?ASg?WGK??_AG_?AS_?WGK??O
@CO?@IO?KCE??S?PC??Q_?B@@_?A_AG_?AOC?WGK??OO_`@AA?G?O?_@?_`@AACC?O?_@?A?_`@AACC?O?_@?A?OO_`@AA?G?O?_@QCCGGOO_?A?C?G?SO_`@AACG?O?_@??`AACCGGO_@?A?C?AACCGGOO`?A?C?G?CACCGGOO`?A?C?GAC@AACCGGO_@?A?C@AOO_`
@AA?G?O?_@?O_
````
<!-- END-GRAPH -->

### S004404_C3738_L11398_L21794_cf419ec4b2f3.edges

<!-- BEGIN-GRAPH path="graphs/near_miss_99/archive/S004404_C3738_L11398_L21794_cf419ec4b2f3.edges" n="99" edges="693" sha256="14279b661b58a865d85e6cb6ab9d2f2c52accf3c78440d2b24cafc9c744a313b" -->
````
~?@b??CE@_K?o@_@`?o?K?@_?E??K??K??E??@_??K???o??@_??@_???o???K???@_???E????K????K????E????@_????K?????o????@_????@__????oW????KB????@_K????E?W????K?W????K?K????E?g?aG??dd?CP??CaS?PC??QSg?aG??_Sg?aG??_
IS?PC??OQd?CP???ASg?aG???HQ?AG_???Qd?CP????Qd?CP???C@Q_AG_???ASg?aG????Qd?CP????@IS?PC????ASg?aGC???ASg?aGK???@IS?PCE????Qd?CP@_???ASg?aGK????HQ_AG_o????Qd?CP@_?C??Qd?CP@_?A??HQ_AG_o??_?ASg?aGK??C??Qd
?CP@_??W?@IS?OCE??G_?ASg?_GK??G_?ASg?gGK??CO?@IS?[CE??PC??Qd?B@@_?AG_?ASg?WGK??Ga??HQ_@__o??PC??Qd?B@@_??PC??Qd?B@@_??Ga??HQ_@__o??AG_?ASg?WGK???PC??Qd?B@@_??@CO?@IS?KCE???AG_?ASg?WGK??_AG_?AS_?WGK??O
@CO?@IO?KCE??S?PC??Q_?B@@_?A_AG_?AS??WGK??OO_`@AA?G?O?_@?_`@AACC?O?_@?A?_`@AACC?O?_@?A?OO_`@AA?G?O?_@QC?GGOO_?I?C?G?SO_`@AACG?O?_@??`AACCGGO_@?A?C?AACCGGOO`?A?C?G?CACCGGOO`?A?C?GAC@AACCGGO_@?A?C@AOO_`
@AA?G?O?_@?O_
````
<!-- END-GRAPH -->

### S004424_C3734_L11404_L21804_a91d89d9319f.edges

<!-- BEGIN-GRAPH path="graphs/near_miss_99/archive/S004424_C3734_L11404_L21804_a91d89d9319f.edges" n="99" edges="693" sha256="f458c3e3e98f193a4bd13843a72ca423b5382fe3c95e98621e5f123ad7397979" -->
````
~?@b??CE@_M?o@_@`?o?K?@_?E??K??K??E??@_??K???o??@_??@_???o???K???@_???E????K????K????E????@_????K?????o????@_????@__????oW????KB????@_K????E?W????K?W????K?K????E?g?aG??dd?CP??CaS?PC??QSg?aG??_Sg?aG??_
IS?PC??OQd?CP???ASg?aG???HQ?AG_???Qd?CP????Ad?CP????HQ_AG_???ASg?aG????Qd?CP????@IS?PC?????Sg?aGC?O?ASg?aGK???@IS?PCE????Qd?CP@_???ASg?aGK????HQ_AG_o????Qd?CP@_?C??Qd?CP@_?A??HQ_AG_o??_?ASg?aGK??C??Qd
?CP@_?CO?@IS?OCE??G_?ASg?_GK??G_?ASg?gGK??CO?@IS?[CE??PC??Qd?B@@_?AG_?ASg?WGK??Ga??HQ_@__o??PC??Qd?B@@_??PC??Qd?B@@_??Ga??HQ_@__o??AG_?ASg?WGK???PC??Qd?B@@_??@CO?@IS?KCE???AG_?ASg?WGK??_AG_?AS_?WGK??O
@CO?@IO?KCE??S?PC??Q_?B@@_?A_AG_?AS??WGK??OO_`@AA?G?O?_@?_`@AACC?O?_@?A?_`@AACC?O?_@?A?OO_`@AA?G?O?_@QC?GGOO_?I?C?G?SO_`@AACG?O?_@??`AACCGGO_@?A?C?AACCGGOO`?A?C?G?CACCGGOO`?A?C?GAC@AACCGGO_@?A?C@AOO_`
@AA?G?O?_@?O_
````
<!-- END-GRAPH -->

### S004433_C3575_L11452_L21606_5a040e74b0cd.edges

<!-- BEGIN-GRAPH path="graphs/near_miss_99/archive/S004433_C3575_L11452_L21606_5a040e74b0cd.edges" n="99" edges="693" sha256="e44e0ba79c3737f4af2d13065f00908dd30b7fffb52830df3bebf3afdbfeca4e" -->
````
~?@b???C@?G?_@?@??_?G?@?_C@?G@?G?_C?G@?@?GCC?_GG@?GG@?CC?_@@?G?GG@?___C@@@?G@@@?G?___C?GGG@?@@@?G?CCC?_?GGG@??GGG@?_CCC?_G@@@?G@?GGG@?C?___C?G@@@?G?G@@@?G?C?___C?d??W??sCg?B??E_Q_?K??YOd??W??oOd??W??o
gQ_?K??OYCg?B??CBOd??W??_LAS?@_?A?YCg?B??C?YCg?B??C?LAS?@_?A?BOd??W??_?YCg?B??C?@gQ_?K??O?BOd??WC?_?BOd??WC?_?@gQ_?KA?O??YCg?B?_C??BOd??WC?_??LAS?@_OA???YCg?B?_CC??YCg?A?_CE??LAS???OA@_?BOd???C?_K??YC
g???_C?o?@gQ_??A?O@_?BOd???C?_@_?BOd???C?_?o?@gQ_G?A?O?K??YCgA??_C?@_?BOd?O?C?_?E??LAS@??OA??K??YCgA??_C??K??YCgA??_C??E??LAS@??OA??@_?BOd?O?C?__?K??YC_A??_CA??o?@gR?G?A?OS?@_?BOa?O?C?_S?@_?BOa?O?C?_I
??o?@gP?G?A?OQ_?K??Y?OA??_CAS?@_?BOA?O?C?_@?A?C?GCAGCOG_OA?C?G?OGCOG_P?gA?C?G?OGCOG_P?g@?A?C?HCAGCOG_C?O?_@?AP?a@CAG@?A?C?G?QGCOG_P?K?G?O?_?G_P?a@C?g?O?_@??P?a@CAG@G?O?_@??P?a@CAG@C?G?O?_?G_P?a@C?`?A?
C?GCAGCOG_P?G
````
<!-- END-GRAPH -->

### S004443_C3731_L11410_L21814_1a383d28040e.edges

<!-- BEGIN-GRAPH path="graphs/near_miss_99/archive/S004443_C3731_L11410_L21814_1a383d28040e.edges" n="99" edges="693" sha256="e15dcf6e69f3a68acb96606ea7a6bf99c9c586cfa53626540778511050f13315" -->
````
~?@b??CE@_K?o@_@_?o?K?@_?E??K??K??E??@_??K???o??@_??@_???o???K???@_???E????K????K????E????@_????K?????o????@_????@__????oW????KB????@_K????E?W????K?W????K?K????E?g?aG??dd?CP??CaS?PC??QSg?aG??_Sg?aG??_
GS?PC?OOQd?CP???ASg?aG???HQ_AG_???Qd?CP????Qd?CP????HQ_AG_???ASg?aG????Qd?CP????@IS?PC????ASg?aGC??AAOg?aGK???@IS?PCE????Qd?CP@_???ASg?aGK????HQ_AG_o????Qd?CP@_?C??Qd?CP@_?A??HQ_AG_o??_?ASg?aGK??C??Qd
?CP@_?CO?@IS?OCE??G_AAOg?_GK??G_?ASg?gGK??CO?@IS?[CE??PC??Qd?B@@_?AG_?ASg?WGK??Ga??HQ_@__o??PC??Qd?B@@_??PC??Qd?B@@_??Ga??HQ_@__o??AG_?ASg?WGK???PC??Qd?B@@_??@CO@@GS?KCE???AG_?ASg?WGK??_AG_?AS_?WGK??O
@CO?@IO?KCE??S?PC??Q_?B@@_?A_AG_?AS??WGK??OO_`@AA?G?O?_@?_`@AACC?O?_@?A?_`@AACC?O?_@?A?OO_`@AA?G?O?_@QCCGGOO_?A?C?G?SO_`@AACG?O?_@??`AACCGGO_@?A?C?AACCGGOO`?A?C?G?CACCGGOO`?A?C?GAC@AACCGGO_@?A?C@AOO_`
@AA?G?O?_@?O_
````
<!-- END-GRAPH -->

### S004452_C3522_L11470_L21554_d155139c23eb.edges

<!-- BEGIN-GRAPH path="graphs/near_miss_99/archive/S004452_C3522_L11470_L21554_d155139c23eb.edges" n="99" edges="693" sha256="46d1ef39a8447c6ced60bfb59ce60c836e119522071ce1a7b943e613dee05cbc" -->
````
~?@b{eCKA@_C?o?_@_?O?I_?Q??o?@O?AG?@A??H??@C?_GG?COGCCGO??CC?_A?_C?OA??G_O??@?OAAA?GOC@?AC?OG@?B?@?C@CGG?G?HCO?GPH?G?O_?OC?DA?C?g??g@?C_?oo_?K??C`??S?O`_??a?H?g??O_?gG?_AO?bA???P??CKG_AA?_?GOCCA???RCC
ACCA?k??@@?g@@?_?_G?_?kC?C?c@O?O?GGCD??`???OC?E?DAA?_AO@G_OC?O?q?OGC?OA?OW?E?B??O@@a?G@CG?g??Gk?A_C@G?O?DOoo_?o?CcC?@GO?S???DXAE??G_?CGGH?g?@A?aC?oIA??AO?C?CaKG??CO`?G@?CKG?GGHA?@G?A?OCAPG_???@KC?`??]
?CA?k??CC??YAI?OQ??_Ia@??A?AC?@?I?AaC@O??A?_QA?`@O?G???OCo?GO?W?AA?A_?_OQ?AJ?I??QE???WO?CKKG?o@?Q?_QOO@G?@OWG?_??@SGW?AG_@CC?CGAOI?@AK??GAGO?IA??HC_?@?@??Go_?@CC?O_`?G?@B_?GGW?CCcG?G??C?OGQ?OCQG???CC?
GOKG???]@?_G??CD@G???@gI?O_??gQ_G??_OO?a?g?CagG?E???C??oo?KA_B?@?Q?Cc?C_?S?w@?WG?_??O`??aGK?A_@C?@AH???O_@POK??GaC?g??AS?P?c_???O?b???P?D@_C?OgOA?C_??g@Q@@I?_?_O?GA?@G?B?IgG@_??O?o??o@C_?g?oC@GC_???SC
?OGB_CWG??@A?
````
<!-- END-GRAPH -->

### S004462_C3508_L11476_L21544_a10f834d8c22.edges

<!-- BEGIN-GRAPH path="graphs/near_miss_99/archive/S004462_C3508_L11476_L21544_a10f834d8c22.edges" n="99" edges="693" sha256="042033381b3f9aabeaf6316443b3cfc9e52f516cc66779c0ecd1769bf585274d" -->
````
~?@b???C@?G?_@?@??_?G?@?_C@GG@?G?_C?G@?@?G?C?_?G@??G@??C?_?@?G??G@?_?_C@?@?G@?@?G?_?_C?G?G@?@?@?G?C?C?_?G?G@??G?G@?_C?C?_G@?@?G@?G?G@?C?_?_C?G@?@?G?G@?@?G?C?_?_C?_?CO?McC??a?@s_O?AG?FQO_?CO?M_O_?CO?M_
GO?AG?FOQC??a?@sAO_?CO?M_hA??P??qBQC??a?@CFQC??a??CBhA??P??A?yO_?CO??_FQC??a??C?\GO?AG??O?yO_?COC?_?yO_?COC?_?\GO?AGA?O?FQC??a?_C??yO_?COC?_?BhA??P?OA??FQC??a?_C??FQC??b?_CC?BhA??O_OA@??yO_?CGC?_G?FQC
??`?_C?_?\GO?ACA?OP??yO_??GC?_P??yO_??GC?_G_?\GO?GCA?OAG?FQC?A@?_C?P??yO_?OGC?_@C?BhA?@?_OA?AG?FQC?A@?_C?AG?FQC?A@?_C?@C?BhA?@?_OA??P??yO_?OGC?_?AG?FQC?A@?_C??G_?\GP?GCA?O??P??yOa?OGC?_??P??yOa?OGC?_?
?G_?\GP?GCA?OO?AG?FQ?OA@?_CA??P??yOA?OGC?__P?a@CA?C?G?O?`?a@CAGC?G?O?_@@?a@CAGC?G?O?_@?_P?a@CA?C?G?O?qGCOG_P?_@?A?C?CP?a@CAGC?G?O?_?`CA?COG_O?_@?A?AAGCOG_P?_@?A?C?C?GCOG_P?_@?A?CAE@CAGCOG_O?_@?A@A?P?a
@CAGC?G?O?_O_
````
<!-- END-GRAPH -->

### S004468_C3506_L11478_L21546_73c16ba54126.edges

<!-- BEGIN-GRAPH path="graphs/near_miss_99/archive/S004468_C3506_L11478_L21546_73c16ba54126.edges" n="99" edges="693" sha256="3cf57e863b6ac5e979081f3f933214a207adc303c77ee5ff48906400354b2b3e" -->
````
~?@b???C@?G?_@?@??_?G?@?_C@?G@?G?_C?G@?@?G?C?_?G@??G@??C?_?@?G??G@?_?_C@?@?G@?@?G?_?_C?G?G@?@?@?G?C?C?_?G?G@??G?G@?_C?C?_G@?@?G@?G?G@?C?_?_C?G@?@?g?G@?@?G?C?_?_C?_?CO?McC??a?@s_O?AG?FQO_?CO?M_O_?CO?M_
GO?AG?FOQC??a?@sAO_?CO?M_hA??P??qBQC??a?@CFQC??a??CBhA??P??A?yO_?CO??_FQC??a??C?\GO?AG??O?yO_?COC?_?yO_?COC?_?\GO?AGA?O?FQC??a?_C??yO_?COC?_?BhA??P?OA??FQC??a?_C??FQC??b?_CC?BhA??O_OA@??yO_?CGC?_G?FQC
??`?_C?_?\GO?ACA?OP??yO_??GC?_P??yO_??GC?_G_?\GO?GCA?OAG?FQC?A@?_C?P??yO_?OGC?_@C?BhA?@?_OA?AG?FQC?A@?_C?AG?FQC?A@?_C?@C?BhA?@?_OA??P??yO_?OGC?_?AG?FQC?A@?_C??G_?\GP?GCA?O??P??yOa?OGC?_??P??yOa?OGC?_?
?G_?\GP?GCA?OO?AG?FQ?OA@?_CA??P??yOA?OGC?__P?a@CA?C?G?O?`?a@CAG??G?O?_@@?a@CAGC?G?O?_@?_P?a@CA?C?G?O?qGCOG_P?_@?A?C?CP?a@CAGC?G?O?_?`CAGCOG_O?_@?A?AAGCOG_P?_@?A?C?CAGCOG_P?_@?A?CAC@CAGCOG_O?_@?A@A?P?a
@?AGC?G?O?_o_
````
<!-- END-GRAPH -->

### S004470_C3508_L11478_L21550_77ee09579402.edges

<!-- BEGIN-GRAPH path="graphs/near_miss_99/archive/S004470_C3508_L11478_L21550_77ee09579402.edges" n="99" edges="693" sha256="b02d48cdd098ba4d4dd6e8addbb4c616381f77fc440e6c0d0db9125f7b64596d" -->
````
~?@b???C@?G?_@?@??_?G?@?_C@?G@?G?_C?G@?@?G?C?_?G@??G@??C?_?@?G??G@?_?_C@?@?G@?@?G?_?_C?G?G@?@?@?G?C?C?_?G?G@??G?G@?_C?C?_G@?@?G@?G?G@?C?_?_C?G@?@?G?G@?@?G?C?_?_C?_?CO?McC??a?@s_O?AG?FQO_?CO?M_O_?CO?M_
GO?AG?FOQC??a?@sAO_?CO?M_hA??P??qBQC??a?@CFQC??a??CBhA??P??A?yO_?CO??_FQC??a??C?\GO?AG??O?yO_?COC?_?yO_?COC?_?\GO?AGA?O?FQC??a?_C??yO_?COC?_?BhA??P?OA??FQC??a?_C??FQC??b?_CC?BhA??O_OA@??yO_?CGC?_G?FQC
??`?_C?_?\GO?ACA?OP??yO_??GC?_P??yO_??GC?_G_?\GO?GCA?OAG?FQC?A@?_C?P??yO_?OGC?_@??BhI?@?_OA?AG?FQC?A@?_C?AG?FQC?A@?_C?@C?BhA?@?_OA??P??yO_?OGC?_?AG?FQC?A@?_C??G_?\GP?GCA?O??P??yOa?OGC?_??P??yOa?OGC?_?
?G_?\GP?GCA?OO?AG?FQ?OA@?_CA??P??yOA?OGC?__P?a@CA?C?G?O?`?a@CAGC?G?O?_@@?a@CAGC?G?O?_@?_p?a?CA?C?G?O?qGCOG_P?_@?A?C?CP?a@CAGC?G?O?_?`CAGCOG_O?_@?A?AAGCOG_P?_@?A?C?CAGCOG_P?_@?A?CAC@CAGCOG_O?_@?A@A?P?a
@CAGC?G?O?_O_
````
<!-- END-GRAPH -->

### S004473_C3543_L11470_L21596_a59373bd704f.edges

<!-- BEGIN-GRAPH path="graphs/near_miss_99/archive/S004473_C3543_L11470_L21596_a59373bd704f.edges" n="99" edges="693" sha256="b93cb5db91614948e7cb505074f545aa5651c92b8d8e852da94608a3e7590edb" -->
````
~?@b{eCKA@_C?o?_@_?O?I_?Q??o?@O?AG?@A??H??@C??GW??OG?GGO?CCC??A?_?AOA??G_O?C@?O?CAOG?_@?AGG?G@@O?@?C@@?G@G_??O?G_A?G?S?@?C?D?C@?g?QACCC_?`K??K?OCa??S?GS_A?a??_W@?O_?OOK??O?G?oG?P?@?WG?AAA@PA??CA?ACQ?G
AC?O?q?C@@?WGc???_G??GE?AC?`?gH??GGCGD?O_C?OC??OE?C?_A_BB??_?O?`_?OGG?A?OE?G@O??O@CK?_@@??g?_?E@?GO@G?C_Og`K??o?GOBS@G_?S@??E?`Q??G_D?`AA_W?@ACA?@GCCA?AOB??C__B??CO__Cc@?W??GGAK?B?SO_?CA?@W??GPGG?`??`
_?O?q@?CC?Q?KEAH???_H_?`??__?A@?K?HO@?gG?A??O`AAA@SC?O?OD_@G??@??C?A_??_{G?@c?`?Q@_??_C_OGR??oW??@?`?K@G_@O??FAO?@aDG?AGO?T?D?`?GE?@AQG@?OG??CC??HCo?A?o??A?G?@CG?g___C_OE??GHSO??GO?_SO??OGQK???U??`?G?
GOR?_??`_C?GC?CEaG??@G?EAG???gH`??_??q??QA?C`P??H_??@G?`G?CGG_CW??CGOOC_?SPg????FC??GS??a?e??O_T@O??_??O_CCiQG@CA??O??AO?ISSo?AK??G???P@E??G?ggG@@????gD@?OeC???__@G?@G_C`@P??W??C__??s?C_IAG@_??GS???SI
?_HE_???D??`?
````
<!-- END-GRAPH -->

### S004484_C3506_L11482_L21558_da700696633b.edges

<!-- BEGIN-GRAPH path="graphs/near_miss_99/archive/S004484_C3506_L11482_L21558_da700696633b.edges" n="99" edges="693" sha256="76e962f0c03eb1408627ff0556705d2e0d9293fa4d5385b710678b1291e62b4e" -->
````
~?@b???C@?G?_@?@??_?G?@?_C@?G@?G?_C?G@?@?G?C?_?G@??G@??C?_?@?G??G@?_?_C@?@?G@?@?G?_?_C?G?G@?@?@?G?C?C?_?G?G@??G?G@?_C?C?_G@?@?G@?G?G@?C?_?_C?G@?@?G?G@?@?G?C?_?_C?_?CO?McC??a?@s_O?AG?FQO_?CO?M_O_?CO?M_
GO?AG?FOQC??a?@sAO_?CO?M_hA??P??qBQC??a?@CFQC??a??CBhA??P??A?yO_?CO??_FQC??a??C?\GO?AG??O?yO_?COC?_?yO_?COC?_?\GO?AGA?O?FQC??a?_C??yO_?COC?_?BhA??P?OA??FQC??a?_C??FQC??b?_CC?BhA??O_OA@??yO_?CGC?_G?FQC
??`?_C?_?\GO?ACA?OP??yO_??GC?_P??iQ_??GC?_G_?\GO?GCA?OAG?FQC?A@?_C?P??yO_?OGC?_@C?BhA?@?_OA?AG?FQC?A@?_C?AG?FQC?A@?_C?@C?BhA?@?_OA??P??yO_?OGC?_?AG?FQC?A@?_C??G_?\GP?GCA?O??P??yOa?OGC?_??P??yOa?OGC?_?
?G_?\GP?GCA?OO?AG?FQ?OA@?_CA??P??yOA?OGC?__P?a@CA?C?G?O?`?a@CAGC?G?O?_@@?a@CAGC?G?O?_@?_P?a@CA?C?G?O?qGCOG_P?_@?A?C?CP?a@CAGC?G?O?_?`CAGCOG_O?_@?A?AAGCOG_P?_@?A?C?CAGCOG_P?_@?A?CAC@CAGCOG_O?_@?A@A?P?i
?CAGC?G?O?_O_
````
<!-- END-GRAPH -->

### S004487_C3501_L11484_L21554_2eae40a6643e.edges

<!-- BEGIN-GRAPH path="graphs/near_miss_99/archive/S004487_C3501_L11484_L21554_2eae40a6643e.edges" n="99" edges="693" sha256="c03671b53d89ce3676e969c497e6a96e9be3dbdfa03a9122f924ddc88e30a5b9" -->
````
~?@b???C@?G?_@?@??_?G?@?_C@?G@?G?_C?G@?@?G?C?_?G@??G@??C?_?@?G??G@?_?_C@?@?G@?@?G?_?_C?G?G@?@?@?G?C?C?_?G?G@??G?G@?_C?C?_G@?@?G@?G?G@?C?_?_C?G@?@?G?G@?@?G?C?_?_C?_?CO?McC??a?@s_O?AG?FQO_?CO?M_O_?CO?M_
GO?AG?FOQC??a?@sAO_?CO?M_hA??P??qBQC??a?@CFQC??a??CBhA??P??A?yO_?CO??_FQC??a??C?\GO?AG??O?yO_?COC?_?yO_?COC?_?\GO?AGA?O?FQC??a?_C??yO_?COC?_?BhA??P?OA??FQC??a?_C??FQC??b?_CC?BhA??O_OA@??yO_?CGC?_G?FQC
??`?_C?_?\GO?ACA?OP??yO_??GC?_P??yO_??GC?_G_?\GO?GCA?OAG?FQC?A@?_C?P??yO_?OGC?_@C?BhA?@?_OA?AG?FQC?A@?_C?AG?FQC?A@?_C?@C?BhA?@?_OA??P??yO_?OGC?_?AG?FQC?A@?_C??G_?\GP?GCA?O??P??yOa?OGC?_??P??yOa?OGC?_?
?G_?\GP?GCA?OO?AG?FQ?OA@?_CA??P??yOA?OGC?__P?a@CA?C?G?O?`?a@CAGC?G?O?_@@?a@CAGC?G?O?_@?_P?a@CA?C?G?O?q?COGoP?_@?A?C?CR?a@?AGC?G?O?_?`CAGCOG_O?_@?A?AAGCOG_P?_@?A?C?CAGCOG_P?_@?A?CAC@CAGCOG_O?_@?A@A?P?a
@CAGC?G?O?_O_
````
<!-- END-GRAPH -->

### S004506_C3712_L11430_L21838_97d83347c0e4.edges

<!-- BEGIN-GRAPH path="graphs/near_miss_99/archive/S004506_C3712_L11430_L21838_97d83347c0e4.edges" n="99" edges="693" sha256="204dbfb1efc48f5136c33ff1c9c976de9c05b84234078016be787c18aa1b6d8c" -->
````
~?@b??CE@_K?o@_@`?o?K?@_?E??K??K??E??@_??[???o??@_??@_???o???K???@????E????K????K????E????@_????K?????o????@_????@__????oW????KB????@_K????E?W????K?W????K?K????E?g?aG??dd?CP??CaS?PC??QSg?aG??_Sg?aG??_
IS?PC??OQd?CP???ASg?aG???HQ?AG_???Qd?CP????Qd?CP????HQ_AG_???ASg?aG????Qd?CP????@IS?PC????ASg?aGC???ACgCaGK???@IS?PCE????Qd?CP@_???ASg?aGK????HQ_AG_o????Qd?CP@_?C??Qd?CP@_?A??HQ_AG_o??_?ASg?aGK??C??Qd
?CP@_?CO?@IS?OCE??G_?ASg?_GK??G_?ASg?gGK??CO?@IS?[CE??PC??Qd?B@@_?AG_?ASg?WGK??Ga??HQ_@__o??PC??Qd?B@@_??PC??Qd?B@@_??Ga??HQ_@__o??AG_?ASg?WGK???PC??Qd?B@@_??@CO?@IS?KCE???AG_?ASg?WGK??_AG_?AS_?WGK??O
@CO?@IO?KCE??S?PC??Q_?B@@_?A_AG_?AS??WGK??OO_`@AA?G?O?_@?_`@AACC?O?_@?A?_`@AACC?O?_@?A?OO_`@AA?G?O?_@QC?GGOO_?I?C?G?SO_`@AACG?O?_@??`AACCGGO_@?A?C?AACCGGOO`?A?C?G?CACCGGOO`?A?C?GAC@AACCGGO_@?A?C@AOO_`
@AA?G?O?_@?O_
````
<!-- END-GRAPH -->

### S004536_C3438_L11512_L21512_3a4342880114.edges

<!-- BEGIN-GRAPH path="graphs/near_miss_99/archive/S004536_C3438_L11512_L21512_3a4342880114.edges" n="99" edges="693" sha256="e587180c8d1a09f4cbcffb15aed91b2eb367a99b24b47033d7cb0aa78a805015" -->
````
~?@b{eCKA@_C?o?_@_?O?I_?Q??o?@O?AG?@A?QH?C`C??GG??OG?GGO?CCC??A?_WAOA?Q?_O@G@?OWCA?G??@?AGG?G@@O?@?C???G?G???O?G_A?G?S?@?C?C????g?OGCAC_?@?a_K???p@?S?G@_C?a?@?o@?O_??@_qAO???FC_P??_KG?AA?@HG??CA?OOB?G
AC?A_OGC@@?GO`???_G?_OIWAC?`@@G?Q?GCG?gO@G?OC@?GDWC?_A?D?_???O?_GOCgG?A?OO?`HO??O@?I@?????g@??i@?_O@G@C_@?@?a?oAGO?G?KO?S?_@D?_E??G_D??g@?o?@A?_GH???XGAOOC?O_??[_CO__@@?_K??GG?A?D?QQ??CAO?BG@@?GG?`?_C
Q?A_O@?CC?C?IACGO??_J?@@?A@?WA@?G@_A@@@GC_?_O?WOA?ICC_?OCo?g?C?_WC?A_??@QO?IcA@?QCBG?@C_??OG?oBC_?G`???K?@O??AcG?PQ?W?AG_EKCD??_OK?@APO@?A?__??Q?H?i?AC@?C??C_@CCEoA__@?GB??GGw?CW?G??QO??OGAI_C??qCC?G?
GOPD??_CQ?g?C?CF@?AW?O?ACG???gR@????@S?AOG?C_?G@cBG?PG?@??K?C?@bC_AGO??_?SGw????Aa?CG@??aHI??_EK@O?@???O_ODAPO@?_G??Q?AOGAAOi?B?O??C_?POd??CEoGG??_???gBQE@KC???@?@??@L?C@??G@?q@C_???q_?_G@??KQAGO???SK
GU?b_????_?_?
````
<!-- END-GRAPH -->

### S004578_C3480_L11512_L21596_0dbba61cad91.edges

<!-- BEGIN-GRAPH path="graphs/near_miss_99/archive/S004578_C3480_L11512_L21596_0dbba61cad91.edges" n="99" edges="693" sha256="6e6a30058dbba15dbbe555418d30c3cd2b011e6edb9c97fac0ac36e9094a1d49" -->
````
~?@b{eCKA@_C?o?_@_?O?GCCK??C?_AA?@O_c???Cb??I??P?P?CG?OG??A?G??O@a?GC@??O_Co?AG???S?C?CC_?A?O?_?_?A_?@?@@?@?OC?_?oGO?G??G?__?C@?@@??OGB??CQU?`??Q?CA?_?OqD??S?`BA_H???G@??@GA@ABA?A_??Y??COC_??PG@@@?G??
CA@G?DW?G_?[S?_?@C?@O_Oa?A@?G??P??CG?COACo??a`CK????D??@@GC?C@GL??J?A?C?G@]_??_??gC__??@?C@A?DO??@??o??AC?CQUACC??H?C_?A?_w@?O@BG??DO?A??`BG?cA@X?O?A??_@??DA?GCJA_?oGDO_??O??P?CA@@G?@CG@?oooCC?_?@?e_?
@XG?C??a?_OG?FD???@C??oaCDA@a??_Q??C?G??O??O`?G_?@C?R?G?_GCIACOo???OC?G?S_@S??C?K?Y?U??AC@C_ACOBK?o??_C_?GAI?C?M?O?CK@?@AgCBO?A?GO_?cGAY@GDc??A?Q?@A_???@O?_R?g??O?AoGDW???C?OOAb_?OG@G?PO_?C?__KKKOO???
OMg?Ce_??Q????a???QA@?_FD???C@GA?[?G?W?T???B?GO??Y?U??_CO?`AO??oBKC???QAA??I_@I?CB_C?O@O?U??@AgCC???`_?HG@??GAYA@X???C_?O_O@A_???OAB?I?Oo`??O?KA@_??CCA`KG?_G@?GA?C???oYQG?GO?E_???COA?_@G?c?@?Ks??CAA?O
G???i?I?Cw?@?
````
<!-- END-GRAPH -->

### S004782_C3996_L11392_L22436_23c72547ebe3.edges

<!-- BEGIN-GRAPH path="graphs/near_miss_99/archive/S004782_C3996_L11392_L22436_23c72547ebe3.edges" n="99" edges="693" sha256="6b56ada251e4775035bf9a8b7a4758cfacc2d514e9ec370c93424dac7203e0bf" -->
````
~?@byPAA`GTASIgQgPSGT@C?GO?__@?_@?O__CGG?d@?ASC?EgK?AgI?@SC_?TC?CC?_?OOA??__C_??_CO??OaC??CG__??dCA??ASOC??Eg_CC?Ag_AA?@SO?__?T?@G_O?E?Ca@??W?HCAO?o?HCAo?o_CA@W?WG@O_E?E@?IC?o?oc?GOB?B@G?O_E?E@G?O_ECE
?c?GOBEB?H?AC?p_o?E@G_O?C??WCa@??OO?_HCA??oo??HCA_?oW?_CA@O?WE?G@O_C?E?o@?IC?_?oB?c?GOA?B?E@G?O_C?E?E@G?O_CCE?B?c?GOAEB??oH?AC?`_o_O?E@GC??CA@??WC_O??OCAO?_H?_??oCAo??H?__?oA@W?_C?OO?WO_E?G@?CC?EAC?o@
?G?__?oGOB?c??AA?B?O_E@G??CC?E?O_E@GC??CCE?GOB?cA??AEB?AC?oH?_??`_o??????P?P?P???????@C@C@C???????AGAGAG???????AGAGAG???????@C@C@C_???????P?P?PG???????AGAGAH???????_G_G_GC??????@?P?P?QG??????@?P?P?QG?
??????_G_G_HC??????AGAGAG?P?G_G_G_??????gV?a?a?a??????E`W@C@C@C??????\A_@C@C@C??????|A_?a?a?a??????]`O?G_G_G_?????VgCC@C@C@??????A|?_OCOCOC??????JsA?_G_G_G??????VgC?_G_G_G??????VkCCOCOCO??????CJqA@C@C
@C??????@A{__
````
<!-- END-GRAPH -->

### S004836_C4134_L11368_L22652_c1920db3fd02.edges

<!-- BEGIN-GRAPH path="graphs/near_miss_99/archive/S004836_C4134_L11368_L22652_c1920db3fd02.edges" n="99" edges="693" sha256="4a4302a6fcd9ca0f5d644e24fac7bfcb1f245dc64288258c8121a516cd624f54" -->
````
~?@byPAA`GTASIgQgPSGT@C?GO?__@?_@?O__CGG?d@?ASC?EgK?AgI?@SC_?TC?CC?_?OOA??__C_??_CO??OaC??CG__??dCA??ASOC??Eg_CC?Ag_AA?@SO?__?T?@G_O?E?Ca@??W?HCAO?o?HCAo?o_CA@W?WG@O_E?E@?IC?o?oc?GOB?B@G?O_E?E@G?O_ECE
?c?GOBEB?H?AC?p_o?E@G_O?C??WCa@??OO?_HCA??oo??HCA_?oW?_CA@O?WE?G@O_C?E?o@?IC?_?oB?c?GOA?B?E@G?O_C?E?E@G?O_CCE?B?c?GOAEB??oH?AC?`_o_O?E@GC??CA@??WC_O??OCAO?_H?_??oCAo??H?__?oA@W?_C?OO?WO_E?G@?CC?EAC?o@
?G?__?oGOB?c??AA?B?O_E@G??CC?E?O_E@GC??CCE?GOB?cA??AEB?AC?oH?_??`_o??????P?P?P???????@C@C@C???????AGAGAG???????AGAGAG???????@C@C@C_???????P?P?PG???????AGAGAL???????_G_G_GS??????@?P?P?Qg??????@?P?P?Qg?
??????_G_G_HS??????AGAGAG?T?@C@C@C??????kE?COCOCO?????AoW?G_G_G_?????T___G_G_G??????t__OCOCOC??????YoOC@C@C@??????EkC?_G_G_G??????tc_a?a?a???????BUQ@C@C@C???????Ekc@C@C@C??????CEkc?a?a?a??????EBQQ?G_G
_G_?????@_sc_
````
<!-- END-GRAPH -->

### S004884_C3990_L11440_L22484_f02b62fa1c0a.edges

<!-- BEGIN-GRAPH path="graphs/near_miss_99/archive/S004884_C3990_L11440_L22484_f02b62fa1c0a.edges" n="99" edges="693" sha256="f3321c2092362eb8f9cb9ad891d053ba98b3d12ca60c6bc28d997058312cef2f" -->
````
~?@bw?OoWE?oB?ECEEB@_o@??C??GO?Go?CW?@E??Go_?B@??E@?CE?_EB?G@_o?O@??@?C??A?GO?A?Go?@?CWO??@EA???GoG?_?B?O@??E?O@?CE?G?_EB?A?G@_so?GOOAb??`@?IE?@AQ?CE?@AQ?CB??`H?a?oOGAOG_EA@?QDC?WGC@GSO?oOGAQg_?oOGAQg
_?[G?@HSQ?DAA?OTAOAo?GO?@P?J??`C?@Q?E?@AG?AQ?E?@AG?AH?B??`C?`AO?oOG@?GOQ?EA@?GDA@G?WGC?_SGAO?oOG@AgOAO?oOG@AgO@G?[G??`SI?Q?DA??GT@GOOAo?O??@G`@?J?@?C??`AQ?E?A?G?@@AQ?E?A?G?@?`H?B?@?C?_oGAO?o?O@?GI@?Q?
E?A?GD@GC@G?W?G?_SCOGAO?o?O@AgGOGAO?o?O@AgKG?@G?W?G?`SDAA?Q?E???GT???????G_G_G_???????a?a?a???????@C@C@C???????@C@C@C_???????a?a?aO???????G_G_Gs??????C@C@C@E_??????OCOCOCy???????_G_G_Hs???????_G_G_Ls?
?????COCOCOAy??????@C@C@C?m_COCOCO??????Oo?P?P?P??????@BC?a?a?a??????AEG?a?a?a??????AEG?P?P?P??????@BcOCOCOC??????OOhA?a?a?_?????EADGGAGAGA??????WGS_OCOCOC??????oQhCOCOCO???????oQhAGAGAG???????WHS_a?a
?a??????AEATG
````
<!-- END-GRAPH -->

### S005225_C3311_L11716_L21870_1082004b09b6.edges

<!-- BEGIN-GRAPH path="graphs/near_miss_99/archive/S005225_C3311_L11716_L21870_1082004b09b6.edges" n="99" edges="693" sha256="ca435f9626f32746e8e37cb52e910d4733dd1f9d465bee99166261d111c6ae70" -->
````
~?@bzKWWKB_]@_??@?@_?W?B??K??W??W??K?CB?@_[???G??@G??BC??@`???WG??B?_??K@???W@???W?_?OK?G?KB?@?????C???_?G??B??G??B??C??@_?@???W??G??B???_??K??@???W??@??_W???_?oK?_PYOA??DAHQ?O??SGdG@?O?gOIOA?O?gOIOA?
G?SGDG@?A?DB@O?O?OGgGI?A?@?a__k???A@DH@G???A@DH@G???@@?IG_c???OOAaGH???AA?ST@??C??G@PSC??G??PA_gG??G??PAcg???C??G`QS???@??AGSd????GG?PACg????__@CGQ_???@@?IG?d???DG@??CAIoK?Ac?_?A`DWC??h?G??gPu???DG@A?
DAEo???S_CG?SGZ????h?GO?gOu???_g?GO?gOu???OS?CGCS?Z???CD_?A@D?Eo??C_c??OGh?s???QAO?@?akB???@PCC_AA???oK?@PCC_AA??AoG??giA?@@??BW???II_g??O??u???`OSD??A??Eo??ADHOC??G??Z???CIQ_G??O??u???CIQ_G??O??u???a
CHOCC????Z???G`AS@@???GE_??DC?Q_GG??B?o???_@?A?C?G_OGa@?`?A?C?G?P?_PCA@@?A?C?G?P?_PCA@?_@?A?C?G_OGa@?_G?O?_@?AHC?GcO?@?A?C?G?PG_@CaA?C?G?O?_@Ca?CQGW?G?O?_@CA@COGCOo?G?O?_@CA@COGCOo?C?G?O?a@?aGCAGW?@?A
?C?G_OGa@?aE?
````
<!-- END-GRAPH -->

### S005511_C3487_L11738_L22310_8f37bd7c41a2.edges

<!-- BEGIN-GRAPH path="graphs/near_miss_99/archive/S005511_C3487_L11738_L22310_8f37bd7c41a2.edges" n="99" edges="693" sha256="ac533498a733ea65d45476754099f9f0c087e825d416ebdc19cede089250fb8c" -->
````
~?@bQGOOGA_Q@?????@??O?A??G??O??O??G?CA??_OQ???c???c?A?Q?@OC??Q?_?AGA??IO???QO???PG??OGQ??CA??C_????Q?????c?A???c?A?@?O?@??OC??O?A?_?A?@G???G?AO???O?AO??_O?@G??OH`e_??C?KKs???_?orO??A?P`E_??C?p_E_??CG
WoBO??ACEK?s???`?p_E_??DGBF?W???SaEI?o?O?HEEI?_?O?H??``oD?????KW[@????_@b@_G???A?EKU?????C?KWk????GC?KWk????GA?EKU????C?_`aD_???H?CKK?k???@G?OooAo???C_?``_D_???H??A?KKs@OG???@?EEY?gC????O@`e_i?????AAK
GsDO?????GWoBOT??C???Op_E_i??G???Op_E_i??G???GWoBOT??c???AEM?oDO?H??G?OpOF?g?@G??_BBD?SA_?Ca?g??@BB?@OG?E?_??@bA?@OG?B?O?O?p_?Ag??Ao??C?KW??i???U???_@b??DO?@@W??A?EK??T??CAo??C?KW??i??GAo??CCKO??i?@G@
W??AEE???T??c?U???``_?GD??H?Ao??CKK?@?g?@GAA__GIA?AA??GGAC@@GOCC?CC??OOAC@@GOCC?CC??OO@A?_cGAB??AC??GOOcG@AO_O??`??ACAC`?GQCA??CG??O_GQC?`GOG??O_?@AOOCH@?O_O??`??ACOOCH@?O_OO?@@?ACGGAC__GOGG??__@AAA__
GIA?AA??GG?O_
````
<!-- END-GRAPH -->

### S005613_C3811_L11634_L22840_e362866dacae.edges

<!-- BEGIN-GRAPH path="graphs/near_miss_99/archive/S005613_C3811_L11634_L22840_e362866dacae.edges" n="99" edges="693" sha256="f6e3a3aea72bc5db407d03da7385a7d5999dc7f72de83c3cc6f6acb50863b6df" -->
````
~?@b?`@C`GH?cI_I_DO@S?Ig?ia@PA@XD?c`OHGi?H?F_o?FB_?M@ooA@oW??^F?G@gM@?K_wF?H?wF?H?MF?C_F?w@G???@H????Cc????HI????HI???AC`????`GO???CHA???AO_G???C`?O???C`_O???QOOHGO???O?HA???A?Cc????G@HG????OAHG????OA
Cc????G@@H????A?SH?????OAOc????@?G`G????A_S`?????A_O?AC_?_@???C`??G?O???cG?@?A?O?AO_?C?G@??c_??G?OA??c_??G?OA??QO??C?G@??Cc??@?A?O??c_??G?OA?@AO???_@OG?AC_??@?A_O?GQ??_AI_I??CH??o?DOD??@AO?K?@S@Q?@GO?
@_?I_IO?C`??E@?g?h??HA??KA@W@A?@H???KI@G@A??c_??ED?s?@??HG??@dOD??O?@H???Ki?gCA??Cc???qgA_OG???AQ@O_AIa?????AQ@P_?Ia?????@H?go?DP?G???GQ?IK?@SOA???@AO@P_OIA?O???CH_CE@?gG@???@GP?GKI@?OA???@GT??KI@?OA?
???cI_?ET??G@???@H?g?@dO?A_O???HGD??Ki??SAGQ????i?gO@_@?AO_???@S@P_@?A?AO_???@S@P_@?A?PGO????i?go?_@?IQ????OI?IK?G?OAQO???A@W@@_@?A?PH????gC_CE?C?G@AQ???@OL??K?G?OAAQ???DOD??K?G?OA`G???AgA_?E?C?I@GQ??
??i?g?@_@?A_O
````
<!-- END-GRAPH -->

### S005665_C3795_L11650_L22860_1e4ddf00fd3d.edges

<!-- BEGIN-GRAPH path="graphs/near_miss_99/archive/S005665_C3795_L11650_L22860_1e4ddf00fd3d.edges" n="99" edges="693" sha256="72b6d488569e014496a49ca1326018a67dfc50858dfe085195981d6dab5051c1" -->
````
~?@b?`@C`GH?cI_I_DO@S?Ig?ia@PA@XD?c`OHGi?H?F?w?M@o?M@o_E?wW@?NF?G@g[@_C_wF?H?wF?H?[B_C_F?w@G???@H????Cc????HI????HI???AC`????`GO???CHA???AO_G???C`?O???C`_O???QOOHGO???O?HA???A?Cc????G@HG????OAHG????OA
Cc????G@@H????A?SH?????OAOc????@?G`G????A_S`?????A_O?AC_?_@???C`??G?O???cG?@?A?O?AO_?C?G@??c_??G?OA??c_??G?OA??QO??C?G@??Cc??@?A?O??c_??G?OA?@AO???_@OG?AC_??@?A_O?GQ??_AI_I??CH??o?DOD??@AO?K?@S@Q?@GO?
@_?I_IO?C`??E@?g?h??HA??KA@W@A?@H???KI@G@A??c_??ED?s?@??HG??@dOD??O?@H???Ki?gCA??Cc???qgA_OG???AQ@O_AIa?????AQ@P_?Ia?????@H?go?DP?G???GQ?IK?@SOA???@AO@P_OIA?O???CH_CE@?gG@???@GP?GKI@?OA???@GT??KI@?OA?
???cI_?ET??G@???@H?g?@dO?A_O???HGD??Ki??SAGQ????i?gO@_@?AO_???@S@P_@?A?AO_???@S@P_@?A?PGO????i?go?_@?IQ????OI?IK?G?OAQO???A@W@@_@?A?PH????gC_CE?C?G@AQ???@OL??K?G?OAAQ???DOD??K?G?OA`G???AgA_?E?C?I@GQ??
??i?g?@_@?A_O
````
<!-- END-GRAPH -->

### S006105_C3487_L11892_L22750_60c13215e5e1.edges

<!-- BEGIN-GRAPH path="graphs/near_miss_99/archive/S006105_C3487_L11892_L22750_60c13215e5e1.edges" n="99" edges="693" sha256="35bc5d061c512ee980ba47870679cf41cce45b170408ebf12f04c0d3f3d49bcc" -->
````
~?@b?AEB?oE?WA?A?@??O?A??H??U??UC?B@??oG?E???A???C???C?@????O???A?O??GB???OE???OE???GB???A?oC???O?O??@??_??A??_??A??O??@??C???Q??_??Ao?A???JA???G?EA???G?E@???C?B?COoOA_S?bEA?OAcACWG@?IGCGpOA?OGCGpOA?O
CACWgD??P?@EI@O?AGGG`OI??G`__D?g??PB@?I@O??PB@?I@O??gAGGKS???I?aABD???@OCOOWg???D?PP@A_???I?ba?D????J?`a?D???_C_Op?A_??G@GCKO?g??D?@?`a_C???S@C?EI?O???gAGGKS?????@OI?aEBB??C?_D?Pb?`_?@?G@WCGoGW??g@?H?
`E@B??A_C?cACWCK??D?g?GCGsGO??D?gAG?G{G???A_S@CCCUC????gD?PB@@`????D?gAGWGKG????SA_G`__o_??@@a_@OCO?@B??@@a_@OCO?@B???_pO?gAG??`_?AGGS?I?a??GW??p?A_@OCO?@B??BC?I?D_O?ACG??EG?T?H?_?KG???EG?T?H?_?KG???B
D?I_?_O?EC????pOAgAG??@`???CEI?D?P???KG???C??OO?@?EB??WK?G??__?A?KE??oW?G??__?A?KE??oW?CG??O_@?CBC?OK?@A??CG?o??r??BG?GO??`?E??EW??X??`??AC?W??X_?@c?@A??CG?oG?b?_BG_?AA??G?oW?B@_@GO?@@??C?WK?@_o?cC??O
O?@?EB??WK?H?
````
<!-- END-GRAPH -->

### S006413_C3817_L11760_L23520_c5b1c8f5b368.edges

<!-- BEGIN-GRAPH path="graphs/near_miss_99/archive/S006413_C3817_L11760_L23520_c5b1c8f5b368.edges" n="99" edges="693" sha256="db59bf8b295ff9c7db615358247288e5d973238fc2ba3cd9d280f68556e1e103" -->
````
~?@b?`@?aGP@CAGaGPCCP?aGAG_CP?CP?AG_?aG?CP??PC??aG??aG??PC??CP???aG??AG_??CP???CP???AGa???aGO??CP@???PCA???aGa???aGP???PCCO??CP?a???aGaG??AG`CO??CP@CO??CP?aG??AG_??GLC?h_?@@g_DA??CEa?SC??GLC?gc??GLC?_
Q??CEa?OS_?@@g_?Ac??GLC??IO??_sO??S_?@@g_??S_?@@g_??IO??_sO??Ac??GLC???S_?@@g_??@Q??CEa??OAc??GL???OAc??GLG??G@Q??CEc??A?S_?@@h??COAc??GKG??P?IO??_w_?Aa?S_?@@P??Ea?S_?@?P??BP?IO??_G_??sOAc??GaG??Ea?S_
?@CP???YG@Q??CPC???sOAc??GaG??_sOAc??GaG??OYG@Q??CPC??CEa?S_?@CP???_sOAc??GaG??ABP?IO??aG_??CEa?S_?@CP???CEa?S_?@CP???ABP?IO??aG_???_sOAc??GaG???CEa?S_?@CP????OYG@Q??CPC????_sOAc??GaG????_sOAc??GaG???
?OYG@Q??CPC????CEa?S_?@CP?????_sOAc??GaG?????????B?E?K?W????????E?K?W?oG???????E?K?W?oG???????B?E?K?WS????????o@_B?EL????????E?K?W?pg????????W?o@_BE_????????o@_B?FL???????G?o@_B?FL???????K?W?o@_@e_???
???B?E?K?W@Xg
````
<!-- END-GRAPH -->

### S007315_C3905_L11936_L24334_49250abd776d.edges

<!-- BEGIN-GRAPH path="graphs/near_miss_99/archive/S007315_C3905_L11936_L24334_49250abd776d.edges" n="99" edges="693" sha256="d75dffb0c751b71b78561a801231df38cd67f51ca712457fdec92c33dcbdef5d" -->
````
~?@b???????????_?O?C??_?a?@C?@C??a?AG_?PC?@CO?AG_?aG_?PCO?CPC??aG_?aGa?@CPC?@CPC??aGa?AGaG_?PCPC?@CPCO?AGaG_?AGaG_?@CPCO??PCPC??AGaG_??GaGa???PCPC???PCPC???GaGa??O_uAC??ACEoO_??GOZ@A???O_uAC???O_uAC?G
?GOZ@A?C?ACEoO_@??O_uAC?G?@ABWGOG_?ACEoO_P??ACEoO_P??@ABWGOG_??O_uACAG??ACEoO_P???GOZ@A@CO??O_uA?AGO??O_uA?AGG??GOZ@?@CA??ACEoO?P?O??O_uA?AG`??@ABW??G`A??ACEo??P@A??ACEo??P?`??@ABW??G_GO??O_u??AG@A??A
CEo??PCCG??GOY??@CWGO??O_o??AGWGO??O_o??AGkCG??GOO??@CZ@A??AC????PBWGO??O_???AGL_`??@A????G_Z@A??AC????P?Z@A??AC????P?L_`??@A????GaBWGO??O_???AGOZ@A??AC????P@@kCG??GO???@CABWGO??O_???AGABWGO??W_???AG`
@kCG??CO???@CGOZ@A??@C????P@ABWGO??G_???AG???????A_D?I?S????????D?I?S?gG???????D?I?S?gW???????A_D?I?SK????????g@OA_DB????????D?I?S?iW????????S?g@OAx_??????C?g@OA_Cr???????C?g@OA_Cr???????I?S?g@OAX_???
???A_D?I?S@eW
````
<!-- END-GRAPH -->

### S007414_C4070_L11672_L24862_aed05f56d897.edges

<!-- BEGIN-GRAPH path="graphs/near_miss_99/archive/S007414_C4070_L11672_L24862_aed05f56d897.edges" n="99" edges="693" sha256="87f341b40874a2f696ffdfa4f5be5320dde86dea5d97f6f7df914129cb41c888" -->
````
~?@b?`@?_G@?C?G?G?CO@A?GG?_O@?O@?G?_A?G?O@?@?C?A?G?A?G?@?C??O@??A?G??G?_??O@C??O@A??G?__?A?GC??O@?O?@?C?_?A?G?_?A?G?O?@?C?C??O@??_?A?G_A??G?`?C??O@@?C??O@?_A??G?`?@gC?E_G?L?_?s?_?sA?BO@?@gC?E_@?@gC?E_
?_?sA?BOOG?L?_?oA@?@gC?E?gC?E_O?OBOG?L?_??BOG?L?_@?@gC?E_O?_?Y@?@gC?G?BOG?L?_@??L?_?sA?C??Y@?@gC?G??Y@?@gCGG??L?_?sACC??BOG?L?`@???Y@?@gCGG??@gC?E_W__A?BOG?L?P@?A?BOG?L?P@?@?@gC?E_G__?O?Y@?@gaGG?A?BOG
?LCP@??G?L?_?sPCC??O?Y@?@gaGG?_O?Y@?@gaGG?OG?L?_?sPCC?SA?BOG?HCP@?E_O?Y@??GaGG?Y@?@gC??aG__?sA?BOG?@CP@??sA?BOG@@CP@??Y@?@gC?_aG__?E_O?Y@?GGaGG??sA?BOG@@CP@??BOG?L?_CCPCC??E_O?Y@?GGaGG??E_O?Y@?GGaGG??
BOG?L?_CCPCC???sA?BOG@@CP@?C?E_O?Y??GGaGG?AACCGGOO??????ACCGGOO_???????ICCGGOO_???????XAACCGGO???????KO_`@AAC???????BACCGGOO_??????AWGOO_`@A???????XoO_`@AA????????rOO_`@AA????????rGGOO_`@???????AXaACC
GGOO??????@eW
````
<!-- END-GRAPH -->

### S007766_C4070_L11760_L25126_94baea5f3c22.edges

<!-- BEGIN-GRAPH path="graphs/near_miss_99/archive/S007766_C4070_L11760_L25126_94baea5f3c22.edges" n="99" edges="693" sha256="ffafa109da0aac53bf9dd20909bf5f11ae78d63c7f0399b858f636d98c76e380" -->
````
~?@b????A?O@?A?A?@??O?A??G??OC?OA?G?_A?C?O?O@??_A??_A??O@?OC?OA?_A?GA?G?OC?O?OC?O?GA?G?A?_A??OC?O?@?O@??A?_A?_A?_A?O@?O@?C?OC?O?_A?_A?A?GA?G?C?OC?O?C?OC?O?A?GA?G@?@gC?E_G?L?_?s?_?sA?BO@?@gC?E_@?@gC?E_
?_?sA?BOOG?L?_?oA@?@gC?E?gC?E_O?OBOG?L?_??BOG?L?_@?@gC?E_O?_?Y@?@gC?G?BOG?L?_@??L?_?sA?C??Y@?@gC?G??Y@?@gCGG??L?_?sACC??BOG?L?`@???Y@?@gCGG??@gC?E_W__A?BOG?L?P@?A?BOG?L?P@?@?@gC?E_G__?O?Y@?@gaGG?A?BOG
?LCP@??G?L?_?sPCC??O?Y@?@gaGG?_O?Y@?@gaGG?OG?L?_?sPCC?SA?BOG?HCP@?E_O?Y@??GaGG?Y@?@gC??aG__?sA?BOG?@CP@??sA?BOG@@CP@??Y@?@gC?_aG__?E_O?Y@?GGaGG??sA?BOG@@CP@??BOG?L?_CCPCC??E_O?Y@?GGaGG??E_O?Y@?GGaGG??
BOG?L?_CCPCC???sA?BOG@@CP@?C?E_O?Y??GGaGG?AACCGGOO??????ACCGGOO_???????ICCGGOO_???????XAACCGGO???????KO_`@AAC???????BACCGGOO_??????AWGOO_`@A???????XoO_`@AA????????rOO_`@AA????????rGGOO_`@???????AXaACC
GGOO??????@eW
````
<!-- END-GRAPH -->

### S008822_C4070_L11936_L26006_4a8655cb0dc0.edges

<!-- BEGIN-GRAPH path="graphs/near_miss_99/archive/S008822_C4070_L11936_L26006_4a8655cb0dc0.edges" n="99" edges="693" sha256="516c9c7267828dbb23a87b1e875483a844c3971ec581f3d4bfe0fe5a351d9934" -->
````
~?@bQhPOiIPPDAIAI@D?POAI?Gg?PO?PO?Gg?AI??PO?@D??AI??AI??@D???PO??AI???Gg???PO???PO???Gg???AI????PO???@D????AI_???AIO???@DC????PO_???AIa????GhC????PTC????PQa????Gga?@QG?DcO?IP??aP??hC?ASa?@QG??Sa?@QG??
IP??hC??AcO?IP???Sa?@QG??@QG?DG_??AcO?IP???AcO?IP@??@QG?DG__??Sa?@QGG??AcO?IP@???IP??hCC???Sa?@QGG?_?Sa?@QGG?O?IP??hCC?C?AcO?IP@??_?Sa?@QGG?a?@QG?D?__@C?AcO?I@@?@C?AcO?I@@?Ca?@QG?C?__@G_?Sa?@?GG?hC?Ac
O??@@?AcO?IP???CC?DG_?Sa???GG?DG_?Sa?G?GG?AcO?IP?C?CC??hC?AcO@?@@??DG_?Sa?G?GG??Sa?@QG?_?__??hC?AcO@?@@???hC?AcP@?@@???Sa?@QG__?__??DG_?SaGG?GG???hC?AcP@?@@?C?AcO?IOCC?CC?G?DG_?S_GG?GG?G?DG_?S_GG?GG?C
?AcO?IOCC?CC?P??hC?A_@@?@@?AG?DG_?S?GG?GG????????E?K?W?o????????K?W?o@_????????K?W?o@_O???????E?K?W?oW???????@_B?E?KM????????K?W?o@`o????????o@_B?EF????????@_B?E?LM????????@_B?E?NM???????G?o@_B?Ff????
???E?K?W?o?xo
````
<!-- END-GRAPH -->

## III.3 The 30 benchmark triangle layers

Same content as `graphs/layers/bench.json` of the folder edition, written one layer per line. Each layer is (a, b, c, s) on 12 points as in Part I, Appendix A, with q, d, the component sizes of S and a flag for the deleted-rook pattern. Names: r = uniform random, q = at least 4 transverse triangles, d = one prism component, x = disconnected S without a prism. The positive-control layers built from 243-graphs are not embedded; `code/exhaustive_harness/make_pc.py` regenerates them from the control graphs (its source path must be pointed at the extracted `graphs/controls_243/`).

<!-- BEGIN-FILE path="graphs/layers/bench.json" sha256="9cfe118a287b1441d597aa41417bfa2a5fc2fafb40498134052c4a9b75fd7b85" -->
````json
{"seed": 20261223, "k": 14, "sampler": "harness/make_bench.py", "tries": {"r": {"wanted": 20, "found": 20, "draws": 23}, "q": {"wanted": 4, "found": 4, "draws": 88}, "d": {"wanted": 3, "found": 3, "draws": 5}, "x": {"wanted": 3, "found": 3, "draws": 8}},
 "layers": [
  {"name": "r01", "category": "r", "k": 14, "a": [9, 11, 3, 2, 5, 4, 7, 6, 10, 0, 8, 1], "b": [4, 10, 6, 8, 0, 11, 2, 9, 3, 7, 1, 5], "c": [8, 5, 4, 10, 2, 1, 9, 11, 0, 6, 3, 7], "s": [9, 5, 6, 2, 4, 11, 3, 8, 0, 7, 10, 1], "q": 2, "d": 0, "comp_sizes": [36], "rook_flag": false},
  {"name": "r02", "category": "r", "k": 14, "a": [7, 11, 9, 8, 10, 6, 5, 0, 3, 2, 4, 1], "b": [10, 4, 7, 6, 1, 8, 3, 2, 5, 11, 0, 9], "c": [9, 5, 4, 8, 2, 1, 11, 10, 3, 0, 7, 6], "s": [8, 4, 10, 1, 11, 9, 5, 2, 7, 0, 3, 6], "q": 0, "d": 0, "comp_sizes": [36], "rook_flag": false},
  {"name": "r03", "category": "r", "k": 14, "a": [6, 4, 3, 2, 1, 8, 0, 10, 5, 11, 7, 9], "b": [5, 9, 7, 8, 6, 0, 4, 2, 3, 1, 11, 10], "c": [3, 4, 5, 0, 1, 2, 7, 6, 11, 10, 9, 8], "s": [11, 3, 9, 10, 8, 0, 6, 4, 2, 1, 5, 7], "q": 1, "d": 0, "comp_sizes": [36], "rook_flag": false},
  {"name": "r04", "category": "r", "k": 14, "a": [9, 10, 6, 7, 11, 8, 2, 3, 5, 0, 1, 4], "b": [10, 9, 5, 11, 7, 2, 8, 4, 6, 1, 0, 3], "c": [7, 2, 1, 8, 9, 10, 11, 0, 3, 4, 5, 6], "s": [2, 11, 9, 8, 1, 10, 5, 7, 3, 6, 0, 4], "q": 1, "d": 0, "comp_sizes": [36], "rook_flag": false},
  {"name": "r05", "category": "r", "k": 14, "a": [7, 9, 6, 10, 5, 4, 2, 0, 11, 1, 3, 8], "b": [8, 2, 1, 6, 10, 11, 3, 9, 0, 7, 4, 5], "c": [2, 8, 0, 9, 7, 10, 11, 4, 1, 3, 5, 6], "s": [4, 6, 9, 11, 1, 2, 0, 7, 10, 3, 5, 8], "q": 1, "d": 0, "comp_sizes": [36], "rook_flag": false},
  {"name": "r06", "category": "r", "k": 14, "a": [3, 8, 11, 0, 5, 4, 7, 6, 1, 10, 9, 2], "b": [7, 3, 5, 1, 10, 2, 8, 0, 6, 11, 4, 9], "c": [5, 3, 10, 1, 11, 0, 7, 6, 9, 8, 2, 4], "s": [4, 5, 6, 2, 1, 9, 8, 3, 11, 10, 0, 7], "q": 0, "d": 0, "comp_sizes": [36], "rook_flag": false},
  {"name": "r07", "category": "r", "k": 14, "a": [1, 0, 3, 2, 7, 6, 5, 4, 11, 10, 9, 8], "b": [6, 5, 3, 2, 10, 1, 0, 9, 11, 7, 4, 8], "c": [8, 9, 4, 5, 2, 3, 10, 11, 0, 1, 6, 7], "s": [7, 4, 0, 3, 1, 5, 8, 11, 2, 6, 9, 10], "q": 2, "d": 0, "comp_sizes": [36], "rook_flag": false},
  {"name": "r08", "category": "r", "k": 14, "a": [11, 3, 10, 1, 5, 4, 9, 8, 7, 6, 2, 0], "b": [11, 9, 3, 2, 8, 10, 7, 6, 4, 1, 5, 0], "c": [9, 6, 11, 5, 8, 3, 1, 10, 4, 0, 7, 2], "s": [3, 8, 11, 4, 6, 9, 0, 5, 10, 1, 2, 7], "q": 0, "d": 0, "comp_sizes": [36], "rook_flag": false},
  {"name": "r09", "category": "r", "k": 14, "a": [3, 11, 4, 0, 2, 7, 10, 5, 9, 8, 6, 1], "b": [6, 4, 5, 10, 1, 2, 0, 9, 11, 7, 3, 8], "c": [9, 3, 7, 1, 6, 8, 4, 2, 5, 0, 11, 10], "s": [11, 7, 4, 9, 6, 0, 8, 5, 10, 3, 2, 1], "q": 0, "d": 0, "comp_sizes": [36], "rook_flag": false},
  {"name": "r10", "category": "r", "k": 14, "a": [8, 6, 5, 7, 10, 2, 1, 3, 0, 11, 4, 9], "b": [11, 4, 7, 9, 1, 6, 5, 2, 10, 3, 8, 0], "c": [3, 6, 8, 0, 5, 4, 1, 9, 2, 7, 11, 10], "s": [4, 3, 10, 1, 0, 5, 6, 2, 8, 7, 11, 9], "q": 3, "d": 0, "comp_sizes": [36], "rook_flag": false},
  {"name": "r11", "category": "r", "k": 14, "a": [7, 8, 4, 11, 2, 6, 5, 0, 1, 10, 9, 3], "b": [5, 7, 4, 6, 2, 0, 3, 1, 11, 10, 9, 8], "c": [11, 5, 10, 7, 6, 1, 4, 3, 9, 8, 2, 0], "s": [2, 6, 1, 4, 8, 9, 10, 5, 3, 7, 0, 11], "q": 1, "d": 0, "comp_sizes": [36], "rook_flag": false},
  {"name": "r12", "category": "r", "k": 14, "a": [7, 5, 8, 4, 3, 1, 10, 0, 2, 11, 6, 9], "b": [5, 4, 8, 6, 1, 0, 3, 11, 2, 10, 9, 7], "c": [11, 4, 7, 9, 1, 6, 5, 2, 10, 3, 8, 0], "s": [6, 3, 2, 5, 8, 7, 4, 0, 11, 9, 10, 1], "q": 3, "d": 0, "comp_sizes": [36], "rook_flag": false},
  {"name": "r13", "category": "r", "k": 14, "a": [9, 5, 10, 7, 8, 1, 11, 3, 4, 0, 2, 6], "b": [7, 11, 8, 5, 10, 3, 9, 0, 2, 6, 4, 1], "c": [9, 8, 4, 7, 2, 11, 10, 3, 1, 0, 6, 5], "s": [11, 6, 3, 4, 9, 7, 1, 0, 5, 2, 8, 10], "q": 0, "d": 0, "comp_sizes": [36], "rook_flag": false},
  {"name": "r14", "category": "r", "k": 14, "a": [4, 2, 1, 8, 0, 6, 5, 9, 3, 7, 11, 10], "b": [10, 5, 8, 4, 3, 1, 11, 9, 2, 7, 0, 6], "c": [8, 3, 5, 1, 10, 2, 7, 6, 0, 11, 4, 9], "s": [2, 8, 1, 10, 4, 11, 5, 0, 7, 6, 9, 3], "q": 1, "d": 0, "comp_sizes": [36], "rook_flag": false},
  {"name": "r15", "category": "r", "k": 14, "a": [3, 5, 10, 0, 9, 1, 11, 8, 7, 4, 2, 6], "b": [3, 11, 9, 0, 7, 6, 5, 4, 10, 2, 8, 1], "c": [6, 9, 8, 10, 7, 11, 0, 4, 2, 1, 3, 5], "s": [6, 1, 11, 2, 10, 4, 0, 7, 3, 9, 5, 8], "q": 3, "d": 0, "comp_sizes": [36], "rook_flag": false},
  {"name": "r16", "category": "r", "k": 14, "a": [10, 2, 1, 11, 9, 7, 8, 5, 6, 4, 0, 3], "b": [8, 4, 10, 9, 1, 6, 5, 11, 0, 3, 2, 7], "c": [5, 2, 1, 7, 10, 0, 9, 3, 11, 6, 4, 8], "s": [3, 11, 10, 2, 7, 5, 8, 0, 1, 4, 6, 9], "q": 1, "d": 0, "comp_sizes": [36], "rook_flag": false},
  {"name": "r17", "category": "r", "k": 14, "a": [1, 0, 10, 7, 6, 11, 4, 3, 9, 8, 2, 5], "b": [10, 6, 7, 8, 11, 9, 1, 2, 3, 5, 0, 4], "c": [6, 5, 11, 7, 9, 1, 0, 3, 10, 4, 8, 2], "s": [8, 2, 7, 5, 10, 0, 1, 4, 3, 9, 6, 11], "q": 2, "d": 0, "comp_sizes": [36], "rook_flag": false},
  {"name": "r18", "category": "r", "k": 14, "a": [10, 5, 7, 8, 6, 1, 4, 2, 3, 11, 0, 9], "b": [7, 5, 10, 6, 11, 1, 3, 0, 9, 8, 2, 4], "c": [9, 4, 6, 11, 1, 7, 2, 5, 10, 0, 8, 3], "s": [1, 10, 8, 9, 3, 2, 5, 11, 7, 6, 4, 0], "q": 0, "d": 0, "comp_sizes": [36], "rook_flag": false},
  {"name": "r19", "category": "r", "k": 14, "a": [8, 5, 6, 4, 3, 1, 2, 11, 0, 10, 9, 7], "b": [3, 5, 11, 0, 10, 1, 8, 9, 6, 7, 4, 2], "c": [1, 0, 11, 10, 5, 4, 7, 6, 9, 8, 3, 2], "s": [9, 3, 10, 0, 2, 8, 6, 1, 11, 7, 4, 5], "q": 1, "d": 0, "comp_sizes": [36], "rook_flag": false},
  {"name": "r20", "category": "r", "k": 14, "a": [7, 2, 1, 10, 9, 6, 5, 0, 11, 4, 3, 8], "b": [10, 7, 4, 11, 2, 9, 8, 1, 6, 5, 0, 3], "c": [4, 6, 11, 5, 0, 3, 1, 8, 7, 10, 9, 2], "s": [3, 6, 1, 4, 11, 2, 8, 5, 10, 9, 7, 0], "q": 1, "d": 0, "comp_sizes": [36], "rook_flag": false},
  {"name": "q01", "category": "q", "k": 14, "a": [4, 10, 8, 11, 0, 9, 7, 6, 2, 5, 1, 3], "b": [9, 5, 6, 10, 7, 1, 2, 4, 11, 0, 3, 8], "c": [4, 6, 3, 2, 0, 8, 1, 11, 5, 10, 9, 7], "s": [3, 7, 2, 1, 4, 0, 5, 10, 8, 6, 9, 11], "q": 4, "d": 0, "comp_sizes": [36], "rook_flag": false},
  {"name": "q02", "category": "q", "k": 14, "a": [9, 8, 5, 6, 10, 2, 3, 11, 1, 0, 4, 7], "b": [2, 4, 0, 8, 1, 11, 7, 6, 3, 10, 9, 5], "c": [1, 0, 4, 10, 2, 6, 5, 8, 7, 11, 3, 9], "s": [0, 7, 1, 11, 4, 10, 6, 9, 8, 5, 3, 2], "q": 4, "d": 0, "comp_sizes": [36], "rook_flag": false},
  {"name": "q03", "category": "q", "k": 14, "a": [6, 3, 10, 1, 5, 4, 0, 11, 9, 8, 2, 7], "b": [7, 11, 3, 2, 10, 9, 8, 0, 6, 5, 4, 1], "c": [10, 5, 8, 9, 6, 1, 4, 11, 2, 3, 0, 7], "s": [9, 1, 11, 0, 3, 5, 7, 6, 8, 4, 10, 2], "q": 4, "d": 0, "comp_sizes": [36], "rook_flag": false},
  {"name": "q04", "category": "q", "k": 14, "a": [9, 3, 8, 1, 6, 11, 4, 10, 2, 0, 7, 5], "b": [2, 8, 0, 4, 3, 10, 9, 11, 1, 6, 5, 7], "c": [8, 2, 1, 4, 3, 9, 11, 10, 0, 5, 7, 6], "s": [0, 11, 8, 3, 4, 5, 7, 1, 2, 6, 10, 9], "q": 5, "d": 0, "comp_sizes": [36], "rook_flag": true},
  {"name": "d01", "category": "d", "k": 14, "a": [2, 9, 0, 10, 8, 11, 7, 6, 4, 1, 3, 5], "b": [3, 2, 1, 0, 5, 4, 7, 6, 9, 8, 11, 10], "c": [1, 0, 3, 2, 10, 8, 7, 6, 5, 11, 4, 9], "s": [9, 2, 4, 11, 8, 0, 6, 7, 1, 5, 10, 3], "q": 3, "d": 1, "comp_sizes": [30, 6], "rook_flag": false},
  {"name": "d02", "category": "d", "k": 14, "a": [5, 3, 11, 1, 10, 0, 9, 8, 7, 6, 4, 2], "b": [7, 8, 4, 10, 2, 11, 9, 0, 1, 6, 3, 5], "c": [7, 10, 3, 2, 11, 8, 9, 0, 5, 6, 1, 4], "s": [10, 1, 7, 5, 0, 8, 6, 2, 4, 9, 11, 3], "q": 3, "d": 1, "comp_sizes": [30, 6], "rook_flag": false},
  {"name": "d03", "category": "d", "k": 14, "a": [4, 8, 10, 7, 0, 9, 11, 3, 1, 5, 2, 6], "b": [6, 5, 10, 7, 8, 1, 0, 3, 4, 11, 2, 9], "c": [8, 2, 1, 7, 9, 11, 10, 3, 0, 4, 6, 5], "s": [2, 0, 4, 3, 11, 6, 8, 7, 9, 10, 1, 5], "q": 2, "d": 1, "comp_sizes": [30, 6], "rook_flag": false},
  {"name": "x01", "category": "x", "k": 14, "a": [10, 4, 11, 9, 1, 7, 8, 5, 6, 3, 0, 2], "b": [5, 11, 4, 6, 2, 0, 3, 8, 7, 10, 9, 1], "c": [9, 11, 4, 8, 2, 7, 10, 5, 3, 0, 6, 1], "s": [6, 2, 1, 9, 11, 8, 7, 3, 0, 5, 10, 4], "q": 1, "d": 0, "comp_sizes": [24, 12], "rook_flag": false},
  {"name": "x02", "category": "x", "k": 14, "a": [1, 0, 7, 9, 11, 8, 10, 2, 5, 3, 6, 4], "b": [11, 4, 9, 5, 1, 3, 10, 8, 7, 2, 6, 0], "c": [1, 0, 5, 8, 10, 2, 11, 9, 3, 7, 4, 6], "s": [10, 6, 3, 5, 0, 9, 1, 2, 7, 8, 11, 4], "q": 0, "d": 0, "comp_sizes": [18, 18], "rook_flag": false},
  {"name": "x03", "category": "x", "k": 14, "a": [1, 0, 5, 4, 3, 2, 7, 6, 10, 11, 8, 9], "b": [9, 5, 3, 2, 11, 1, 10, 8, 7, 0, 6, 4], "c": [3, 5, 11, 0, 9, 1, 8, 10, 6, 4, 7, 2], "s": [2, 11, 4, 3, 0, 1, 7, 6, 8, 9, 10, 5], "q": 4, "d": 0, "comp_sizes": [24, 12], "rook_flag": false}
 ]}
````
<!-- END-FILE -->

---

# Part IV. Code

Our own source files, exactly as in the folder edition, under their folder paths. The extractor of Part V writes them back. Some scripts contain absolute paths into the original working tree and need those paths adjusted. Not embedded for size: the near-miss search engines, the exact-cover and SAT lines of the decider loop, the RRR and structural-probe programs, and the second agent's C engine (2,011 lines) with its validation script. They are in the companion archive of the folder edition. Third-party code is never included.

## IV.1 Graph checker

### `tools/check_graph.py`

<!-- BEGIN-FILE path="tools/check_graph.py" sha256="4939e72b24806501881ea28fc6e472e01cf20d121b0db74d761522f8cb385c57" -->
````python
#!/usr/bin/env python3
"""Standalone graph checker for the Conway 99 handoff folder. Python 3 standard library only
(numpy is used for eigenvalue counts if it happens to be installed; everything else is exact integers).

Usage:
  python3 check_graph.py FILE [FILE ...]          one JSON line per file
  python3 check_graph.py --table FILE [FILE ...]  a Markdown table

Input: edge list, one edge "u v" per line ('#' comments, commas allowed). Vertices may be 0-based or 1-based.

Reported for every graph: n, edges, degree range, whether it is strongly regular and with which (k, lambda, mu).
For lambda = 1, mu = 2 graphs also: triangles, and the numbers of unordered disjoint triangle pairs joined by
0, 1, 2, 3 edges (N0, N1, N2, N3; N3 = induced prisms P), with the identity N2 + 3 N3 = t(3(k-2))/2 checked.
For 99-vertex graphs also the near-miss metrics used in this project (see code/verifier/METRIC.md):
  CAISc = satisfied constraints out of 4950 (99 degree constraints + 4851 pair constraints)
  L1    = sum over pairs |cn(i,j) - target| + sum |deg - 14|     (target 1 if adjacent, 2 if not)
  L2SQ  = same with squares;  SCORE = (4950 - CAISc) + L1 + L2SQ  (0 exactly for srg(99,14,1,2))
  lam_ok / mu_ok = adjacent / non-adjacent pairs with the right number of common neighbours (of 693 / 4158
  when the graph has 693 edges), nb7K2 = vertices whose neighbourhood induces 7 disjoint edges,
  tri = triangles, eig_gt3 = eigenvalues above 3 (a true graph has exactly 1).
"""
import sys, re, json

DIG = re.compile(r"[0-9]+")


def load(path):
    E = set()
    for line in open(path):
        t = DIG.findall(line.split('#')[0])
        if len(t) >= 2:
            a, b = int(t[0]), int(t[1])
            if a == b:
                raise ValueError('loop in ' + path)
            E.add((min(a, b), max(a, b)))
    vs = sorted({x for e in E for x in e})
    idx = {v: i for i, v in enumerate(vs)}
    n = len(vs)
    adj = [0] * n
    for a, b in E:
        adj[idx[a]] |= 1 << idx[b]
        adj[idx[b]] |= 1 << idx[a]
    return n, adj, len(E)


def pc(x):
    return bin(x).count('1')


def analyse(path):
    n, adj, m = load(path)
    deg = [pc(r) for r in adj]
    out = {'file': path.split('/')[-1], 'n': n, 'edges': m, 'deg_min': min(deg), 'deg_max': max(deg)}
    lam, mu = set(), set()
    cn = {}
    for i in range(n):
        for j in range(i + 1, n):
            c = pc(adj[i] & adj[j])
            cn[i, j] = c
            (lam if adj[i] >> j & 1 else mu).add(c)
    srg = len(set(deg)) == 1 and len(lam) == 1 and len(mu) == 1
    out['srg'] = [n, deg[0], lam.pop(), mu.pop()] if srg else None
    tri = [(i, j, k) for i in range(n) for j in range(i + 1, n) if adj[i] >> j & 1
           for k in range(j + 1, n) if adj[i] >> k & 1 and adj[j] >> k & 1]
    out['tri'] = len(tri)
    if srg and out['srg'][2:] == [1, 2]:
        masks = [(1 << a) | (1 << b) | (1 << c) for a, b, c in tri]
        nb = [adj[a] | adj[b] | adj[c] for a, b, c in tri]
        N = [0, 0, 0, 0]
        for x in range(len(tri)):
            for y in range(x + 1, len(tri)):
                if masks[x] & masks[y]:
                    continue
                N[sum(pc(adj[v] & masks[y]) for v in tri[x])] += 1
        out['N0_N1_N2_N3'] = N
        k = out['srg'][1]
        out['identity_N2_plus_3N3'] = [N[2] + 3 * N[3], len(tri) * 3 * (k - 2) // 2]
    if n == 99:
        e_all = []
        lam_ok = mu_ok = 0
        for (i, j), c in cn.items():
            a = adj[i] >> j & 1
            e = c - (1 if a else 2)
            e_all.append(e)
            if e == 0:
                lam_ok += a
                mu_ok += 1 - a
        d = [x - 14 for x in deg]
        caisc = sum(x == 0 for x in d) + lam_ok + mu_ok
        L1 = sum(abs(e) for e in e_all) + sum(abs(x) for x in d)
        L2 = sum(e * e for e in e_all) + sum(x * x for x in d)
        nb7 = 0
        for v in range(n):
            if deg[v] == 14 and all(pc(adj[u] & adj[v]) == 1 for u in range(n) if adj[v] >> u & 1):
                nb7 += 1
        out.update(CAISc=caisc, L1=L1, L2SQ=L2, SCORE=4950 - caisc + L1 + L2, lam_ok=lam_ok, mu_ok=mu_ok,
                   nb7K2=nb7, max_abs_e=max(abs(e) for e in e_all))
        try:
            import numpy as np
            A = np.array([[adj[i] >> j & 1 for j in range(n)] for i in range(n)], dtype=float)
            out['eig_gt3'] = int((np.linalg.eigvalsh(A) > 3 + 1e-6).sum())
        except ImportError:
            out['eig_gt3'] = None
    return out


if __name__ == '__main__':
    args = sys.argv[1:]
    table = args and args[0] == '--table'
    files = args[1:] if table else args
    rows = [analyse(f) for f in files]
    if not table:
        for r in rows:
            print(json.dumps(r))
    elif rows and rows[0]['n'] == 99:
        cols = ['file', 'CAISc', 'L1', 'L2SQ', 'SCORE', 'lam_ok', 'mu_ok', 'max_abs_e', 'tri', 'nb7K2', 'eig_gt3', 'deg_min', 'deg_max']
        print('| ' + ' | '.join(cols) + ' |')
        print('|' + '---|' * len(cols))
        for r in rows:
            print('| ' + ' | '.join(str(r.get(c)) for c in cols) + ' |')
    else:
        cols = ['file', 'n', 'edges', 'srg', 'tri', 'N0_N1_N2_N3', 'identity_N2_plus_3N3']
        print('| ' + ' | '.join(cols) + ' |')
        print('|' + '---|' * len(cols))
        for r in rows:
            print('| ' + ' | '.join(str(r.get(c)) for c in cols) + ' |')
````
<!-- END-FILE -->

## IV.2 Metric definition for near-miss graphs

### `code/verifier/METRIC.md`

<!-- BEGIN-FILE path="code/verifier/METRIC.md" sha256="d46c498e17d0aa4771483e60cf7bef377b42e82a208da30881c8f4c1f31c1a99" -->
````markdown
# Metric (version 1, frozen 22 Dec 2026)

For a 99-vertex graph with adjacency A and C = A^2, let e_ij = C_ij - target_ij for the 4851 pairs i<j
(target 1 if adjacent, 2 if not) and d_i = deg_i - 14.

- CAISc = number of satisfied constraints out of 4950 (99 degrees + 4851 pairs); B = 4950 - CAISc.
- L1 = sum |e_ij| + sum |d_i| (Bouchet's suggestion).
- L2SQ = sum e_ij^2 + sum d_i^2. For a 14-regular graph, 2*L2SQ = ||A^2 + A - 12I - 2J||_F^2
  = sum over the 98 eigenvalues t orthogonal to the all-ones vector of ((t-3)(t+4))^2.
  So L2SQ is an exact spectral distance to the Conway spectrum {14, 3^54, (-4)^44}.

Primary objective: SCORE = B + L1 + L2SQ, lower is better, 0 exactly for srg(99,14,1,2).
Per pair it costs 0, 3, 7, 13, 21 for |e| = 0, 1, 2, 3, 4. This is convex, so it never pays to pile
errors onto one pair to make other pairs exact (the user's J = B + L1 + 0.1*L2SQ is not convex: two errors
of 1 cost 4.2 but one error of 2 costs 3.4). Chosen by us and an independent reviewer.

Only 14-regular graphs are leaderboard-eligible. The board also keeps the Pareto front on (B, L1, L2SQ)
and the best graph by each single metric. The eigenvalue count above 3 is reported but not scored (it is
discontinuous at a true solution, where 54 eigenvalues sit exactly at 3).

Search programs may optimise any surrogate they like (weighted, smoothed, partial), but results count only
by this metric as computed by verifier/verify.py.
````
<!-- END-FILE -->

## IV.3 Layer equations on real graphs, and the stage-1 CP-SAT pilot

### `code/exhaustive_pilot/identities.py`

<!-- BEGIN-FILE path="code/exhaustive_pilot/identities.py" sha256="6eec9e042c3c98a645e4e68da8745ac98d5c38f82b597b02a6e7bbbbce6982a0" -->
````python
# Check the layer equations on real lambda=1, mu=2 graphs (positive control), for any k:
#   M = B B^T is fixed by the inner layer; within a branch, non-mate pairs have M = 1 (so outer vertices <-> pairs);
#   B Wm = 2J - (S + I) B;  Wm^2 + Wm = (k-2) I + 2J - B^T B.
import sys, numpy as np, itertools, random
def load(p):
    E = [tuple(map(int, l.split()[:2])) for l in open(p) if l.strip() and l[0] != '#']; m = min(map(min, E)); n = max(map(max, E)) - m + 1
    A = np.zeros((n, n), np.int64)
    for a, b in E: A[a - m, b - m] = A[b - m, a - m] = 1
    return A
def layer(A, T):
    n = len(A); k = int(A[0].sum()); a, b, c = T
    br = [[x for x in range(n) if A[r, x] and x not in T] for r in T]
    inner = br[0] + br[1] + br[2]; outer = [x for x in range(n) if x not in T and x not in inner]
    S = A[np.ix_(inner, inner)]; B = A[np.ix_(inner, outer)]; W = A[np.ix_(outer, outer)]
    lab = np.repeat([0, 1, 2], len(br[0]))
    same = (lab[:, None] == lab[None, :]).astype(np.int64)
    M = 2 - S - same - S @ S; np.fill_diagonal(M, k - 4)
    return k, lab, S, B, W, M
ok = True
for p in sys.argv[1:]:
    A = load(p); n = len(A); k = int(A[0].sum())
    assert (A @ A + A == (k - 2) * np.eye(n, dtype=int) + 2).all(), 'not srg(v,k,1,2)'
    tri = [(x, y, z) for x in range(n) for y in range(x + 1, n) if A[x, y] for z in range(y + 1, n) if A[x, z] and A[y, z]]
    for T in random.Random(0).sample(tri, 5):
        k, lab, S, B, W, M = layer(A, T); I = np.eye(len(S), dtype=int); J1 = np.ones(B.shape, int)
        r = [(B @ B.T == M).all(), (S.sum(1) == 3).all(), (B.sum(0) == 6).all(),
             all((B[lab == g].sum(0) == 2).all() for g in range(3)),
             (B @ W == 2 * J1 - (S + I) @ B).all(),
             (W @ W + W == (k - 2) * np.eye(len(W), dtype=int) + 2 - B.T @ B).all()]
        # within a branch, non-mate pairs covered exactly once
        r.append(all(M[u, v] == (0 if S[u, v] else 1) for u in range(len(S)) for v in range(u + 1, len(S)) if lab[u] == lab[v]))
        ok &= all(r)
    print(p.split('/')[-1], 'k', k, 'inner', len(S), 'outer', len(W), 'checks', r)
print('ALL OK' if ok else 'FAIL')
````
<!-- END-FILE -->

### `code/exhaustive_pilot/stage1_cpsat.py`

<!-- BEGIN-FILE path="code/exhaustive_pilot/stage1_cpsat.py" sha256="8b7e2608289902d79f6d6cd80e02a9a18b2727b9c63cad454c7c28418aa23d45" -->
````python
# Pilot of stage 1 (outer columns) on random named inner layers of srg(99,14,1,2).
# Layer: (a,b,c,s) in S_12; V_A <-> V_B and V_A <-> V_C identity matchings, V_B <-> V_C by s.
# Outer vertex = triple (pA, pB, pC) of non-mate pairs, one per branch; each non-mate pair is used exactly once;
# for u, v in different branches, #outer vertices containing both = M_uv = 2 - S_uv - (S^2)_uv;
# and three inner vertices (one per branch) lie in at most one outer column (mu, lambda <= 2 shared).
# usage: stage1_cpsat.py seed nlayers secs_per_layer [stage2_secs]
import sys, random, itertools, time, numpy as np
from ortools.sat.python import cp_model
seed, nl, sec = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3]); s2sec = float(sys.argv[4]) if len(sys.argv) > 4 else 0
rng = random.Random(seed)
PSD = True
WK = int(sys.argv[5]) if len(sys.argv) > 5 else 1
def inv():
    p = list(range(12)); rng.shuffle(p); a = [0] * 12
    for i in range(0, 12, 2): a[p[i]] = p[i + 1]; a[p[i + 1]] = p[i]
    return a
def make():
    a, b, c = inv(), inv(), inv(); s = list(range(12)); rng.shuffle(s)
    S = np.zeros((36, 36), int)
    for i in range(12):
        S[i, a[i]] = S[12 + i, 12 + b[i]] = S[24 + i, 24 + c[i]] = 1
        for x, y in ((i, 12 + i), (i, 24 + i), (12 + i, 24 + s[i])): S[x, y] = S[y, x] = 1
    lab = np.repeat([0, 1, 2], 12); same = (lab[:, None] == lab[None, :]).astype(int)
    M = 2 - S - same - S @ S; np.fill_diagonal(M, 10)
    return (a, b, c, s), S, M, lab
def stage1(S, M, lab):
    pairs = [[(u, v) for u in range(12 * g, 12 * g + 12) for v in range(u + 1, 12 * g + 12) if not S[u, v]] for g in range(3)]
    trip = [t for t in itertools.product(*pairs)
            if all(M[x, y] >= 1 for g, h in ((0, 1), (0, 2), (1, 2)) for x in t[g] for y in t[h])]
    # single-column PSD filter on T + N(T) + y (40 vertices), both projections, numeric with tolerance
    n0 = len(trip)
    if PSD:
        A39 = np.zeros((39, 39)); A39[3:, 3:] = S
        for g in range(3):
            A39[g, [h for h in range(3) if h != g]] = 1; A39[g, 3 + 12 * g: 15 + 12 * g] = 1; A39[3 + 12 * g: 15 + 12 * g, g] = 1
        A40 = np.zeros((len(trip), 40, 40)); A40[:, :39, :39] = A39
        for j, t in enumerate(trip):
            for p in t:
                for x in p: A40[j, 39, 3 + x] = A40[j, 3 + x, 39] = 1
        I = np.eye(40); keep = np.ones(len(trip), bool)
        for lo in range(0, len(trip), 20000):
            Ab = A40[lo:lo + 20000]
            e1 = np.linalg.eigvalsh(27 * I - 9 * Ab + 1).min(1); e2 = np.linalg.eigvalsh(44 * I + 11 * Ab - 2).min(1)
            keep[lo:lo + 20000] = (e1 > -1e-7) & (e2 > -1e-7)
        trip = [t for t, k in zip(trip, keep) if k]
    print('   columns', n0, '-> PSD-valid', len(trip), flush=True)
    m = cp_model.CpModel(); X = [m.NewBoolVar('') for _ in trip]
    for g in range(3):
        idx = {p: i for i, p in enumerate(pairs[g])}; L = [[] for _ in pairs[g]]
        for j, t in enumerate(trip): L[idx[t[g]]].append(X[j])
        for l in L: m.AddExactlyOne(l) if l else m.AddBoolOr([])
    cross = {}; triple3 = {}
    for j, t in enumerate(trip):
        for g, h in ((0, 1), (0, 2), (1, 2)):
            for x in t[g]:
                for y in t[h]: cross.setdefault((x, y), []).append(X[j])
        for x, y, z in itertools.product(*t): triple3.setdefault((x, y, z), []).append(X[j])
    for x in range(36):
        for y in range(x + 1, 36):
            if lab[x] != lab[y]:
                l = cross.get((x, y), [])
                if M[x, y] > len(l): return 'infeasible-count', len(trip), None
                m.Add(sum(l) == int(M[x, y]))
    for l in triple3.values():
        if len(l) > 1: m.AddAtMostOne(l)
    sv = cp_model.CpSolver(); sv.parameters.max_time_in_seconds = sec; sv.parameters.num_workers = WK; sv.parameters.random_seed = seed
    st = sv.Solve(m)
    B = None
    if st in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        cols = [trip[j] for j in range(len(trip)) if sv.Value(X[j])]; B = np.zeros((36, 60), int)
        for k, t in enumerate(cols):
            for p in t: B[list(p), k] = 1
    return sv.StatusName(st), len(trip), B
def stage2(S, B):
    m = cp_model.CpModel(); W = {}
    for i in range(60):
        for j in range(i + 1, 60):
            W[i, j] = W[j, i] = m.NewBoolVar('')
    R = 2 - (S + np.eye(36, dtype=int)) @ B
    for x in range(36):
        for y in range(60):
            m.Add(sum(W[z, y] for z in range(60) if z != y and B[x, z]) == int(R[x, y]))
    for i in range(60): m.Add(sum(W[i, j] for j in range(60) if j != i) == 8)
    sv = cp_model.CpSolver(); sv.parameters.max_time_in_seconds = s2sec; sv.parameters.num_workers = 1
    return sv.StatusName(sv.Solve(m))
tot = {}
for it in range(nl):
    t0 = time.time(); L, S, M, lab = make()
    if (M < 0).any(): r = ('quota-fail', 0, None)
    else: r = stage1(S, M, lab)
    q = sum(1 for i in range(12) if L[3][i] == i)
    extra = stage2(S, r[2]) if (s2sec and r[2] is not None) else ''
    tot[r[0]] = tot.get(r[0], 0) + 1
    print(f'layer {it} q={q} stage1={r[0]} triples={r[1]} {extra} t={time.time() - t0:.1f}s', flush=True)
print('summary', tot)
````
<!-- END-FILE -->

## IV.4 Structural analysis of a layer (validated extension tests, tree estimates, controls)

### `code/exhaustive_structure/ext_core.py`

<!-- BEGIN-FILE path="code/exhaustive_structure/ext_core.py" sha256="b2e0f7faa3de19f75d48a9a67e00cdf5b936d6540abf0c20a0751e2736906b0d" -->
````python
# Shared tests for extending a triangle layer by outer vertices, for any srg(v,k,1,2) (k = 14 or 22).
# Used by knuth99.py (tree estimate) and replay243.py (positive control on true graphs).
import numpy as np, math
USE_H = False  # H-side float tests off: false kills seen in the 243 control
PARAMS = {14: dict(v=99, r=3, s=-4, f=54, g=44, p=7), 22: dict(v=243, r=4, s=-5, f=132, g=110, p=3)}
def ginv_mod(Q, p):
    # generalized inverse K of a square matrix mod p (Q K Q = Q) and its rank, by Gauss-Jordan on [Q | I]
    n = len(Q); A = np.concatenate([Q % p, np.eye(n, dtype=np.int64)], 1); r = 0; piv = []
    for c in range(n):
        pr = next((i for i in range(r, n) if A[i, c]), None)
        if pr is None: continue
        A[[r, pr]] = A[[pr, r]]; A[r] = (A[r] * pow(int(A[r, c]), p - 2, p)) % p
        nz = np.nonzero(A[:, c])[0]
        for i in nz:
            if i != r: A[i] = (A[i] - A[i, c] * A[r]) % p
        piv.append(c); r += 1
    # rows 0..r-1 of the left block are in reduced row echelon form E = U Q; K = (selection) gives Q K Q = Q:
    U = A[:, n:]; K = np.zeros((n, n), np.int64)
    for i, c in enumerate(piv): K[c] = U[i]
    return K % p, r
class Layer:
    def __init__(self, k, S):
        p = PARAMS[k]; self.k = k; v, r, s = p['v'], p['r'], p['s']
        m = k - 2; self.m = m; self.nin = 3 * m; self.nout = v - 3 - 3 * m; self.dout = k - 6
        self.S = S; lab = np.repeat([0, 1, 2], m); self.lab = lab
        D = v // math.gcd(v, k - r); Dp = v // math.gcd(v, k - s)
        self.gd, self.ga, self.gn = D * r + D * (k - r) // v, -D + D * (k - r) // v, D * (k - r) // v      # G = D(rI - A) + c J
        self.hd, self.ha, self.hn = -Dp * s - Dp * (k - s) // v, Dp - Dp * (k - s) // v, -Dp * (k - s) // v  # H = D'(A - sI) - c' J
        assert D * (k - r) % v == 0 and Dp * (k - s) % v == 0
        AL = np.zeros((3 + 3 * m, 3 + 3 * m), int); AL[3:, 3:] = S
        for a in range(3):
            for b in range(3):
                if a != b: AL[a, b] = 1
            AL[a, 3 + m * a: 3 + m * (a + 1)] = 1; AL[3 + m * a: 3 + m * (a + 1), a] = 1
        n = len(AL); I = np.eye(n)
        self.GL = self.gn + (self.gd - self.gn) * I + (self.ga - self.gn) * AL - (self.ga - self.gn) * 0
        self.GL = np.where(AL == 1, self.ga, self.gn).astype(float); np.fill_diagonal(self.GL, self.gd)
        self.HL = np.where(AL == 1, self.ha, self.hn).astype(float); np.fill_diagonal(self.HL, self.hd)
        self.Gi = np.linalg.pinv(self.GL); self.Hi = np.linalg.pinv(self.HL)
        self.capG = p['g'] - np.linalg.matrix_rank(self.GL, tol=1e-8); self.capH = p['f'] - np.linalg.matrix_rank(self.HL, tol=1e-8)
        same = (lab[:, None] == lab[None, :]).astype(int)
        self.M = 2 - S - same - S @ S; np.fill_diagonal(self.M, k - 4)
        self.cross = lab[:, None] != lab[None, :]
        self.p = p['p']; self.rcap = None  # set rcap to a rank bound to use the modular test
        self.QL = np.where(AL == 1, 1, -1).astype(np.int64); np.fill_diagonal(self.QL, 0); self.QL %= self.p  # Q = I + 2A - J has zero diagonal
    def colvec(self, cols):  # cols: (n, nin) 0/1 -> g, h vectors on L (outer vertex not adjacent to T)
        z = np.zeros((len(cols), 3))
        bl = np.c_[z, cols]
        g = np.where(bl == 1, self.ga, self.gn).astype(float); h = np.where(bl == 1, self.ha, self.hn).astype(float)
        return g, h
    def single(self, cols):
        g, h = self.colvec(cols); Lg = g @ self.Gi; Lh = h @ self.Hi
        rho = self.gd - (Lg * g).sum(1); rhoH = self.hd - (Lh * h).sum(1)
        nS = cols @ self.S; tgt = 2 - cols - nS
        return g, h, Lg, Lh, rho, rhoH, tgt
class State:
    def __init__(self, L):
        self.L = L; n = L.nout
        self.cols = []; self.g = []; self.h = []; self.Lg = []; self.Lh = []; self.rho = []; self.rhoH = []; self.tgt = []
        self.adj = np.zeros((n, n), np.int8); self.deg = np.zeros(n, int); self.cio = np.zeros((n, L.nin), int)
        self.cnt = np.zeros((L.nin, L.nin), int)
        self.Z = np.zeros((n, L.capG)); self.ZH = np.zeros((n, L.capH)); self.kG = 0; self.kH = 0
        self.Q = L.QL.copy(); self.K, self.qrank = ginv_mod(self.Q, L.p)
    def test(self, col, g, h, Lg, Lh, rho, rhoH, tgt, av, tol=1e-5):
        """Return None if the child passes, else the name of the first failing test."""
        L = self.L; t = len(self.cols); ci = np.nonzero(col)[0]
        if (tgt < 0).any(): return 'single-budget'
        if rho < -tol or rhoH < -tol: return 'single-psd'
        sub = self.cnt[np.ix_(ci, ci)] + L.cross[np.ix_(ci, ci)]
        if (sub > L.M[np.ix_(ci, ci)]).any(): return 'cross-count'
        if t == 0: return None
        C = np.array(self.cols); share = C @ col
        if (share > np.where(av == 1, 1, 2)).any(): return 'share'
        if av.sum() > L.dout or (self.deg[:t][av == 1] >= L.dout).any(): return 'degree'
        nb = np.nonzero(av)[0]
        if len(nb) and (C[nb].sum(0) > tgt).any(): return 'io-new'
        if len(nb) and ((self.cio[nb] + col[None, :]) > np.array(self.tgt)[nb]).any(): return 'io-old'
        comm = share + (self.adj[:t][:, nb].sum(1) if len(nb) else 0)
        if (comm > np.where(av == 1, 1, 2)).any(): return 'outer-common'
        vG = np.where(av == 1, L.ga, L.gn) - np.array(self.g) @ Lg
        vH = np.where(av == 1, L.ha, L.hn) - np.array(self.h) @ Lh
        for v, Z, k, cap, nrm, nm in (((vG, self.Z, self.kG, L.capG, rho, 'G'),) + (((vH, self.ZH, self.kH, L.capH, rhoH, 'H'),) if USE_H else ())):
            if k:
                w = np.linalg.lstsq(Z[:t, :k], v, rcond=None)[0]
                if np.abs(Z[:t, :k] @ w - v).max() > tol * 10: return 'range-' + nm
            else:
                w = np.zeros(0)
                if np.abs(v).max() > tol * 10: return 'range-' + nm
            h2 = nrm - w @ w
            if h2 < -tol * 10: return 'psd-' + nm
            if k == cap and abs(h2) > tol * 10: return 'rank-' + nm
        return self.modtest(col, av)
    def qrow(self, col, av):
        L = self.L; t = len(self.cols)
        q = np.r_[-np.ones(3, np.int64), np.where(col == 1, 1, -1), np.where(av == 1, 1, -1) if t else np.zeros(0, np.int64)]
        return q % L.p
    def modtest(self, col, av):
        L = self.L
        if L.rcap is None: return None
        q = self.qrow(col, av); p = L.p
        inspan = ((self.Q @ (self.K @ q)) % p == q % p).all()
        if not inspan: d = 2
        else: d = 0 if int(q @ self.K @ q) % p == 0 else 1
        return None if self.qrank + d <= L.rcap else 'modrank'
    def apply(self, col, g, h, Lg, Lh, rho, rhoH, tgt, av, tol=1e-5):
        L = self.L; t = len(self.cols); ci = np.nonzero(col)[0]
        self.cnt[np.ix_(ci, ci)] += L.cross[np.ix_(ci, ci)]
        nb = np.nonzero(av)[0] if t else np.zeros(0, int)
        for i in nb:
            self.adj[i, t] = self.adj[t, i] = 1; self.deg[i] += 1; self.cio[i] += col; self.cio[t] += self.cols[i]
        self.deg[t] = len(nb)
        for v, Zn, kn, cap, nrm, base in (('G', 'Z', 'kG', L.capG, rho, (L.ga, L.gn)), ('H', 'ZH', 'kH', L.capH, rhoH, (L.ha, L.hn))):
            Z = getattr(self, Zn); k = getattr(self, kn)
            if t:
                gg = np.array(self.g if v == 'G' else self.h); LL = Lg if v == 'G' else Lh
                vec = np.where(av == 1, base[0], base[1]) - gg @ LL
                w = np.linalg.lstsq(Z[:t, :k], vec, rcond=None)[0] if k else np.zeros(0)
            else:
                w = np.zeros(0)
            Z[t, :k] = w; h2 = nrm - w @ w
            if h2 > tol * 10 and k < cap: Z[t, k] = math.sqrt(h2); setattr(self, kn, k + 1)
        if L.rcap is not None:
            q = self.qrow(col, av); n0 = len(self.Q)
            Qn = np.zeros((n0 + 1, n0 + 1), np.int64); Qn[:n0, :n0] = self.Q; Qn[n0, :n0] = q; Qn[:n0, n0] = q; Qn[n0, n0] = 0
            self.Q = Qn; self.K, self.qrank = ginv_mod(Qn, L.p)
        self.cols.append(col); self.g.append(g); self.h.append(h); self.Lg.append(Lg); self.Lh.append(Lh)
        self.rho.append(rho); self.rhoH.append(rhoH); self.tgt.append(tgt)
````
<!-- END-FILE -->

### `code/exhaustive_structure/knuth99.py`

<!-- BEGIN-FILE path="code/exhaustive_structure/knuth99.py" sha256="d4816e3123e4dd20b43031b67e4cd5c4353370af0ccdf11e73751e336f42aca1" -->
````python
# Knuth random-probe estimate of the extension tree below random srg(99,14,1,2) inner layers, using ext_core
# (the same tests that passed the 243 positive control). Outer vertices placed in a fixed order of V_A non-mate pairs.
# usage: knuth99.py layer_seed probes secs [nlayers]
import sys, random, itertools, time, numpy as np
sys.dont_write_bytecode = True; sys.path.insert(0, '.')
from ext_core import Layer, State
import ext_core
lseed, probes, secs = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3]); nlayers = int(sys.argv[4]) if len(sys.argv) > 4 else 1
rng = random.Random(lseed)
DYN = int(sys.argv[5]) if len(sys.argv) > 5 else 1
RCAP = int(sys.argv[6]) if len(sys.argv) > 6 else None
def inv():
    p = list(range(12)); rng.shuffle(p); a = [0] * 12
    for i in range(0, 12, 2): a[p[i]] = p[i + 1]; a[p[i + 1]] = p[i]
    return a
def layer():
    while True:
        a, b, c = inv(), inv(), inv(); s = list(range(12)); rng.shuffle(s)
        S = np.zeros((36, 36), int)
        for i in range(12):
            S[i, a[i]] = S[12 + i, 12 + b[i]] = S[24 + i, 24 + c[i]] = 1
            for x, y in ((i, 12 + i), (i, 24 + i), (12 + i, 24 + s[i])): S[x, y] = S[y, x] = 1
        L = Layer(14, S)
        if not (L.M < 0).any(): return L, sum(1 for i in range(12) if s[i] == i)
for li in range(nlayers):
    L, q = layer(); S = L.S; L.rcap = RCAP
    pairs = [[(u, v) for u in range(12 * g, 12 * g + 12) for v in range(u + 1, 12 * g + 12) if not S[u, v]] for g in range(3)]
    trip = [t for t in itertools.product(*pairs) if all(L.M[x, y] >= 1 for g, h in ((0, 1), (0, 2), (1, 2)) for x in t[g] for y in t[h])]
    cols = np.zeros((len(trip), 36), int)
    for j, t in enumerate(trip):
        for p in t: cols[j, list(p)] = 1
    g, h, Lg, Lh, rho, rhoH, tgt = L.single(cols)
    keep = (rho > -1e-5) & (rhoH > -1e-5) & (tgt >= 0).all(1)
    cols, g, h, Lg, Lh, rho, rhoH, tgt = cols[keep], g[keep], h[keep], Lg[keep], Lh[keep], rho[keep], rhoH[keep], tgt[keep]
    trip = [t for t, kk in zip(trip, keep) if kk]
    pid = [{p: i for i, p in enumerate(pairs[gg])} for gg in range(3)]
    PA = np.array([[pid[gg][t[gg]] for gg in range(3)] for t in trip]); byA = [np.nonzero(PA[:, 0] == i)[0] for i in range(60)]
    print(f'layer {li} (seed {lseed}) rcap={RCAP} q={q} capG={L.capG} capH={L.capH} candidates {len(trip)}', flush=True)
    prng = random.Random(lseed * 7919 + li); t0 = time.time(); depths = []; sums = np.zeros(61); fails_all = {}; np_ = 0
    while np_ < probes and time.time() - t0 < secs:
        st = State(L); usedB = np.zeros(60, bool); usedC = np.zeros(60, bool); est = 1.0; d = 0
        usedA = np.zeros(60, bool)
        for d in range(60):
            t = len(st.cols); kids = []
            # dynamic ordering: branch on the uncovered pair (any branch) with the fewest prefiltered candidates
            live = ~usedA[PA[:, 0]] & ~usedB[PA[:, 1]] & ~usedC[PA[:, 2]]
            cidx = np.nonzero(live)[0]
            if t:
                C = np.array(st.cols); G0 = np.array(st.g); H0 = np.array(st.h)
                sh = cols[cidx] @ C.T; lGa = Lg[cidx] @ G0.T; lHa = Lh[cidx] @ H0.T
                rra = np.outer(rho[cidx], st.rho); rha = np.outer(rhoH[cidx], st.rhoH)
                c1 = (sh <= 1) & ((L.ga - lGa) ** 2 <= rra + 1e-5) & (((L.ha - lHa) ** 2 <= rha + 1e-5) | (not ext_core.USE_H))
                c0 = (sh <= 2) & ((L.gn - lGa) ** 2 <= rra + 1e-5) & (((L.hn - lHa) ** 2 <= rha + 1e-5) | (not ext_core.USE_H))
                cidx = cidx[(c0 | c1).all(1)]
            if DYN:
                best = None
                for br, used in ((0, usedA), (1, usedB), (2, usedC)):
                    cnts = np.bincount(PA[cidx, br], minlength=60).astype(float); cnts[used] = np.inf
                    pmin = int(np.argmin(cnts))
                    if best is None or cnts[pmin] < best[0]: best = (cnts[pmin], br, pmin)
                if best[0] == 0 or not np.isfinite(best[0]): break
                cand = cidx[PA[cidx, best[1]] == best[2]]
            else:
                cand = byA[d]; cand = cand[~usedB[PA[cand, 1]] & ~usedC[PA[cand, 2]]]
            if t:
                C = np.array(st.cols); G0 = np.array(st.g); H0 = np.array(st.h)
                share = cols[cand] @ C.T; lG = Lg[cand] @ G0.T; lH = Lh[cand] @ H0.T
                rr = np.outer(rho[cand], st.rho); rh = np.outer(rhoH[cand], st.rhoH)
                can1 = (share <= 1) & ((L.ga - lG) ** 2 <= rr + 1e-5) & (((L.ha - lH) ** 2 <= rh + 1e-5) | (not ext_core.USE_H))
                can0 = (share <= 2) & ((L.gn - lG) ** 2 <= rr + 1e-5) & (((L.hn - lH) ** 2 <= rh + 1e-5) | (not ext_core.USE_H))
                alive = (can0 | can1).all(1)
            else:
                alive = np.ones(len(cand), bool)
            for jj in np.nonzero(alive)[0]:
                j = cand[jj]
                if t:
                    opens = np.nonzero(can0[jj] & can1[jj])[0][:10]; f1 = (can1[jj] & ~can0[jj]).astype(np.int8)
                    pats = []
                    for bits in itertools.product((0, 1), repeat=len(opens)):
                        av = f1.copy(); av[opens] = bits; pats.append(av)
                else:
                    pats = [np.zeros(0, np.int8)]
                for av in pats:
                    why = st.test(cols[j], g[j], h[j], Lg[j], Lh[j], rho[j], rhoH[j], tgt[j], av)
                    if why is None: kids.append((j, av))
                    else: fails_all[why] = fails_all.get(why, 0) + 1
            if not kids: break
            est *= len(kids); sums[d + 1] += est
            j, av = kids[prng.randrange(len(kids))]
            st.apply(cols[j], g[j], h[j], Lg[j], Lh[j], rho[j], rhoH[j], tgt[j], av)
            usedA[PA[j, 0]] = usedB[PA[j, 1]] = usedC[PA[j, 2]] = True
        else:
            d = 60; print('!!! reached depth 60: full candidate graph found; verify it', flush=True)
        depths.append(d); np_ += 1
    avg = sums / max(np_, 1)
    print(f'  probes {np_} in {time.time() - t0:.0f}s | depth died: min {min(depths)} median {int(np.median(depths))} max {max(depths)}')
    print('  log10 est. nodes at depth: ' + ' '.join(f'{dd}:{np.log10(avg[dd]):.1f}' for dd in range(1, 61) if avg[dd] > 0))
    print(f'  log10 est. total nodes: {np.log10(avg.sum()):.2f} | rejections by test: {dict(sorted(fails_all.items(), key=lambda x: -x[1]))}', flush=True)
````
<!-- END-FILE -->

### `code/exhaustive_structure/replay243.py`

<!-- BEGIN-FILE path="code/exhaustive_structure/replay243.py" sha256="16ef79a623f9f4d2fe754947e196a3496cdf96583583ea5a188b8b217a5a9bf6" -->
````python
# Positive control: replay the TRUE completion of a known srg(243,22,1,2) layer through ext_core's tests.
# Every step must pass; otherwise a test (or its constants) is wrong and would also kill a real Conway graph.
import sys, random, numpy as np
sys.dont_write_bytecode = True; sys.path.insert(0, '.')
from ext_core import Layer, State
def load(p):
    E = [tuple(map(int, l.split()[:2])) for l in open(p) if l.strip() and l[0] != '#']; m = min(map(min, E)); n = max(map(max, E)) - m + 1
    A = np.zeros((n, n), int)
    for a, b in E: A[a - m, b - m] = A[b - m, a - m] = 1
    return A
bad = 0
for path in sys.argv[2:]:
    A = load(path); n = len(A); k = int(A[0].sum()); rng = random.Random(int(sys.argv[1]))
    tri = [(x, y, z) for x in range(n) for y in range(x + 1, n) if A[x, y] for z in range(y + 1, n) if A[x, z] and A[y, z]]
    for T in rng.sample(tri, 2):
        br = [[x for x in range(n) if A[r, x] and x not in T] for r in T]
        inner = br[0] + br[1] + br[2]; outer = [x for x in range(n) if x not in T and x not in inner]
        S = A[np.ix_(inner, inner)]; B = A[np.ix_(inner, outer)]; W = A[np.ix_(outer, outer)]
        L = Layer(k, S)
        from ext_core import ginv_mod
        Qf = np.where(A == 1, 1, -1).astype(np.int64); np.fill_diagonal(Qf, 0)
        L.rcap = ginv_mod(Qf, L.p)[1]
        st = State(L)
        order = list(range(len(outer))); rng.shuffle(order)
        fails = {}
        for t, y in enumerate(order):
            col = B[:, y].astype(int)
            g, h, Lg, Lh, rho, rhoH, tgt = [z[0] for z in L.single(col[None, :])]
            av = np.array([W[y, order[i]] for i in range(t)], np.int8)
            why = st.test(col, g, h, Lg, Lh, rho, rhoH, tgt, av)
            if why: fails[why] = fails.get(why, 0) + 1
            st.apply(col, g, h, Lg, Lh, rho, rhoH, tgt, av)
        print(f'{path.split("/")[-1]} rcap={L.rcap} final modrank {st.qrank} T={T} capG={L.capG} capH={L.capH} final ranks G {st.kG} H {st.kH} | failing steps: {fails or "none"}', flush=True)
        bad += sum(fails.values())
print('POSITIVE CONTROL', 'PASSED' if bad == 0 else 'FAILED')
````
<!-- END-FILE -->

### `code/exhaustive_structure/residual.py`

<!-- BEGIN-FILE path="code/exhaustive_structure/residual.py" sha256="4a09c7496edbd98e489d59bec6a98b7aa04fa662237133e588844d35806943d8" -->
````python
# Residual geometry of outer vertices for random named layers (numeric survey; exact checks of key identities).
import sys, random, itertools, numpy as np
sys.path.insert(0, '../pilot'); sys.dont_write_bytecode = True
seed, nl = int(sys.argv[1]), int(sys.argv[2]); rng = random.Random(seed)
def inv():
    p = list(range(12)); rng.shuffle(p); a = [0] * 12
    for i in range(0, 12, 2): a[p[i]] = p[i + 1]; a[p[i + 1]] = p[i]
    return a
def make():
    a, b, c = inv(), inv(), inv(); s = list(range(12)); rng.shuffle(s)
    S = np.zeros((36, 36), int)
    for i in range(12):
        S[i, a[i]] = S[12 + i, 12 + b[i]] = S[24 + i, 24 + c[i]] = 1
        for x, y in ((i, 12 + i), (i, 24 + i), (12 + i, 24 + s[i])): S[x, y] = S[y, x] = 1
    lab = np.repeat([0, 1, 2], 12); same = (lab[:, None] == lab[None, :]).astype(int)
    M = 2 - S - same - S @ S; np.fill_diagonal(M, 10)
    return s, S, M, lab
done = 0
while done < nl:
    s, S, M, lab = make()
    if (M < 0).any(): continue
    done += 1; q = sum(1 for i in range(12) if s[i] == i)
    AL = np.zeros((39, 39), int); AL[3:, 3:] = S
    for g in range(3):
        for h in range(3):
            if g != h: AL[g, h] = 1
        AL[g, 3 + 12 * g: 15 + 12 * g] = 1; AL[3 + 12 * g: 15 + 12 * g, g] = 1
    GL = 27 * np.eye(39) - 9 * AL + 1; HL = 44 * np.eye(39) + 11 * AL - 2
    rG = np.linalg.matrix_rank(GL, tol=1e-8); rH = np.linalg.matrix_rank(HL, tol=1e-8)
    pairs = [[(u, v) for u in range(12 * g, 12 * g + 12) for v in range(u + 1, 12 * g + 12) if not S[u, v]] for g in range(3)]
    trip = [t for t in itertools.product(*pairs) if all(M[x, y] >= 1 for g, h in ((0, 1), (0, 2), (1, 2)) for x in t[g] for y in t[h])]
    Bc = np.zeros((len(trip), 39))
    for j, t in enumerate(trip):
        for p in t: Bc[j, [3 + x for x in p]] = 1
    gG = 1 - 9 * Bc; gH = -2 + 11 * Bc
    Gi = np.linalg.pinv(GL); Hi = np.linalg.pinv(HL)
    rho = 28 - np.einsum('ij,jk,ik->i', gG, Gi, gG); rhoH = 44 - np.einsum('ij,jk,ik->i', gH, Hi, gH)
    ok = (rho > -1e-7) & (rhoH > -1e-7)
    # predicted totals over the 60 outer vertices, using B B^T = M (fixed): sum g g^T = 60 J - 9 (1 s^T + s 1^T) + 81 M_ext
    sv = np.zeros(39); sv[3:] = 10; Me = np.zeros((39, 39)); Me[3:, 3:] = M
    SgG = 60 - 9 * (sv[:, None] + sv[None, :]) + 81 * Me
    SgH = 4 * 60 - 22 * (sv[:, None] + sv[None, :]) + 121 * Me
    tG = 60 * 28 - np.trace(Gi @ SgG); tH = 60 * 44 - np.trace(Hi @ SgH)
    r = rho[ok]; rH = rhoH[ok]
    print(f'q={q} rank G_L={rG} (resid dim {44 - rG}) rank H_L={rH} (resid dim {54 - rH}) | cols {len(trip)} psd-ok {ok.sum()} | '
          f'sum rho over outer must be {tG:.3f} vs 63*dim={63 * (44 - rG)}; sumH {tH:.3f} vs 77*dim={77 * (54 - rH)} | '
          f'rho: min {r.min():.3f} med {np.median(r):.2f} max {r.max():.2f}, #rho<0.5: {(r < 0.5).sum()}, #rho~0: {(r < 1e-6).sum()}', flush=True)
    np.save(f'rho_{seed}_{done}.npy', np.c_[r, rH])
````
<!-- END-FILE -->

### `code/exhaustive_structure/pairs.py`

<!-- BEGIN-FILE path="code/exhaustive_structure/pairs.py" sha256="80ab553ab9f7696d7488c6263a035bd87053fd064ab7da4141f4bc479dd5d9b3" -->
````python
# Pair compatibility of outer columns under the residual geometry (both eigenspaces) on random layers.
# Columns c, c' at outer vertices y, y': residual 2x2 Grams must be PSD for one adjacency choice a in {0,1}:
#   -4 side: (G - l)^2 <= rho rho', G = -8 if adjacent else 1;  3 side: (H - l')^2 <= rho' rho'', H = 9 if adjacent else -2.
# Combinatorial side conditions: adjacent outer vertices share <= 1 inner neighbour, non-adjacent share <= 2.
import sys, random, itertools, numpy as np
seed, nl, npairs = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]); rng = random.Random(seed); nrng = np.random.default_rng(seed)
def inv():
    p = list(range(12)); rng.shuffle(p); a = [0] * 12
    for i in range(0, 12, 2): a[p[i]] = p[i + 1]; a[p[i + 1]] = p[i]
    return a
done = 0
while done < nl:
    a, b, c = inv(), inv(), inv(); s = list(range(12)); rng.shuffle(s)
    S = np.zeros((36, 36), int)
    for i in range(12):
        S[i, a[i]] = S[12 + i, 12 + b[i]] = S[24 + i, 24 + c[i]] = 1
        for x, y in ((i, 12 + i), (i, 24 + i), (12 + i, 24 + s[i])): S[x, y] = S[y, x] = 1
    lab = np.repeat([0, 1, 2], 12); same = (lab[:, None] == lab[None, :]).astype(int)
    M = 2 - S - same - S @ S; np.fill_diagonal(M, 10)
    if (M < 0).any(): continue
    done += 1; q = sum(1 for i in range(12) if s[i] == i)
    AL = np.zeros((39, 39), int); AL[3:, 3:] = S
    for g in range(3):
        for h in range(3):
            if g != h: AL[g, h] = 1
        AL[g, 3 + 12 * g: 15 + 12 * g] = 1; AL[3 + 12 * g: 15 + 12 * g, g] = 1
    GL = 27 * np.eye(39) - 9 * AL + 1; HL = 44 * np.eye(39) + 11 * AL - 2
    Gi = np.linalg.pinv(GL); Hi = np.linalg.pinv(HL)
    pairs = [[(u, v) for u in range(12 * g, 12 * g + 12) for v in range(u + 1, 12 * g + 12) if not S[u, v]] for g in range(3)]
    trip = [t for t in itertools.product(*pairs) if all(M[x, y] >= 1 for g, h in ((0, 1), (0, 2), (1, 2)) for x in t[g] for y in t[h])]
    Bc = np.zeros((len(trip), 39))
    for j, t in enumerate(trip):
        for p in t: Bc[j, [3 + x for x in p]] = 1
    gG = 1 - 9 * Bc; gH = -2 + 11 * Bc
    rho = 28 - np.einsum('ij,jk,ik->i', gG, Gi, gG); rhoH = 44 - np.einsum('ij,jk,ik->i', gH, Hi, gH)
    ok = np.nonzero((rho > -1e-7) & (rhoH > -1e-7))[0]
    i = nrng.choice(ok, npairs); j = nrng.choice(ok, npairs); keep = i != j; i, j = i[keep], j[keep]
    share = (Bc[i] * Bc[j]).sum(1)
    lG = np.einsum('ij,jk,ik->i', gG[i], Gi, gG[j]); lH = np.einsum('ij,jk,ik->i', gH[i], Hi, gH[j])
    eps = 1e-7
    adj_ok = (share <= 1) & ((-8 - lG) ** 2 <= rho[i] * rho[j] + eps) & ((9 - lH) ** 2 <= rhoH[i] * rhoH[j] + eps)
    non_ok = (share <= 2) & ((1 - lG) ** 2 <= rho[i] * rho[j] + eps) & ((-2 - lH) ** 2 <= rhoH[i] * rhoH[j] + eps)
    both = adj_ok & non_ok; either = adj_ok | non_ok
    print(f'q={q} cols {len(ok)} | pairs {len(i)}: compatible {either.mean():.4f}  forced-adjacent {(adj_ok & ~non_ok).mean():.4f} '
          f'forced-nonadjacent {(non_ok & ~adj_ok).mean():.4f} both-open {both.mean():.4f} | share>=3: {(share >= 3).mean():.4f}', flush=True)
````
<!-- END-FILE -->

### `code/exhaustive_structure/f7rank.py`

<!-- BEGIN-FILE path="code/exhaustive_structure/f7rank.py" sha256="00d9cb42c2c38375938523c452a66548b4b56aa803d9bcd5585c9dab6898b94f" -->
````python
# F7 rank of Q = I + 2A - J on the 39-vertex closure L of random layers (r <= 42 is Lean-checked, so the
# 60 outer vertices can add at most 42 - rank(Q_L) dimensions over F7). Also on the 243 control (prime 3? no: skip).
import sys, random, numpy as np
sys.dont_write_bytecode = True; sys.path.insert(0, '.')
from ext_core import Layer
def rank_mod(Mx, p):
    A = Mx.copy() % p; n, m = A.shape; r = 0
    for c in range(m):
        piv = next((i for i in range(r, n) if A[i, c]), None)
        if piv is None: continue
        A[[r, piv]] = A[[piv, r]]; A[r] = (A[r] * pow(int(A[r, c]), p - 2, p)) % p
        for i in range(n):
            if i != r and A[i, c]: A[i] = (A[i] - A[i, c] * A[r]) % p
        r += 1
    return r
if __name__ != '__main__': raise SystemExit
rng = random.Random(int(sys.argv[1])); hist = {}
def inv():
    p = list(range(12)); rng.shuffle(p); a = [0] * 12
    for i in range(0, 12, 2): a[p[i]] = p[i + 1]; a[p[i + 1]] = p[i]
    return a
done = 0
while done < int(sys.argv[2]):
    a, b, c = inv(), inv(), inv(); s = list(range(12)); rng.shuffle(s)
    S = np.zeros((36, 36), int)
    for i in range(12):
        S[i, a[i]] = S[12 + i, 12 + b[i]] = S[24 + i, 24 + c[i]] = 1
        for x, y in ((i, 12 + i), (i, 24 + i), (12 + i, 24 + s[i])): S[x, y] = S[y, x] = 1
    L = Layer(14, S)
    if (L.M < 0).any(): continue
    done += 1
    AL = (L.GL == L.ga).astype(int)  # adjacency on L recovered from the Gram pattern
    Q = 2 * AL - 1; np.fill_diagonal(Q, 0)  # I + 2A - J: zero diagonal
    r7 = rank_mod(Q, 7); hist[r7] = hist.get(r7, 0) + 1
print('F7 rank of Q_L over', done, 'layers:', dict(sorted(hist.items())), '-> outer vertices can add at most 42 - that')
````
<!-- END-FILE -->

### `code/exhaustive_structure/hermite.py`

<!-- BEGIN-FILE path="code/exhaustive_structure/hermite.py" sha256="4ed8e6244ec79dfbede7248f11d05fa7e66862862d9a5ce1386ee76c8d82c477" -->
````python
# Lattice test per layer. Lambda_T = integer -4 eigenvectors of A vanishing on L = T + N(T) (rank 8 when rank G_L = 36).
# det(Lambda_T) = det(M) * det(K), M = -4 eigenlattice (det 9 * 7^(44-r)), K = saturation in M* of N_L = span{P e_x : x in L}.
# det(N_L) = pdet(G_L) / (det(Kb^T Kb) * 63^36) with Kb the saturated integer kernel of G_L. det(K) = det(N_L) / idx^2 <= det(N_L).
# If min(M) >= 14, Hermite (gamma_8 = 2) needs det(Lambda_T) >= 7^8, i.e. det(N_L) >= 7^8 / (9 * 7^(44-r)) * idx^2.
import sys, random, numpy as np, math
seed, nl = int(sys.argv[1]), int(sys.argv[2]); rng = random.Random(seed)
def inv():
    p = list(range(12)); rng.shuffle(p); a = [0] * 12
    for i in range(0, 12, 2): a[p[i]] = p[i + 1]; a[p[i + 1]] = p[i]
    return a
done = 0
while done < nl:
    a, b, c = inv(), inv(), inv(); s = list(range(12)); rng.shuffle(s)
    S = np.zeros((36, 36), int)
    for i in range(12):
        S[i, a[i]] = S[12 + i, 12 + b[i]] = S[24 + i, 24 + c[i]] = 1
        for x, y in ((i, 12 + i), (i, 24 + i), (12 + i, 24 + s[i])): S[x, y] = S[y, x] = 1
    lab = np.repeat([0, 1, 2], 12); same = (lab[:, None] == lab[None, :]).astype(int)
    M = 2 - S - same - S @ S
    np.fill_diagonal(M, 10)
    if (M < 0).any(): continue
    done += 1; q = sum(1 for i in range(12) if s[i] == i)
    AL = np.zeros((39, 39), int); AL[3:, 3:] = S
    for g in range(3):
        for h in range(3):
            if g != h: AL[g, h] = 1
        AL[g, 3 + 12 * g: 15 + 12 * g] = 1; AL[3 + 12 * g: 15 + 12 * g, g] = 1
    GL = 27 * np.eye(39) - 9 * AL + 1
    ev = np.linalg.eigvalsh(GL); nz = ev[ev > 1e-6]; assert len(nz) == 36, len(nz)
    Kb = np.zeros((39, 3))
    for g in range(3):
        Kb[g, g] = 4; Kb[[h for h in range(3) if h != g], g] = 1; Kb[3 + 12 * g: 15 + 12 * g, g] = 1
    assert np.abs(GL @ Kb).max() < 1e-9
    log7 = math.log(7)
    logdetNL = np.log(nz).sum() - math.log(np.linalg.det(Kb.T @ Kb)) - 36 * math.log(63)
    # need for each r: 9 * 7^(44-r) * det(N_L) >= 7^8  <=>  logdetNL >= (8 - 44 + r) log7 - log 9
    need = {r: (r - 36) * log7 - math.log(9) for r in (34, 36, 38, 40, 42)}
    status = ' '.join(f'r{r}:{"ok" if logdetNL >= need[r] else "KILL"}' for r in need)
    print(f'q={q} log7 det(N_L) = {logdetNL / log7:.3f}  (det = 7^that) | Hermite with idx=1: {status}', flush=True)
````
<!-- END-FILE -->

### `code/exhaustive_structure/field_supports.py`

<!-- BEGIN-FILE path="code/exhaustive_structure/field_supports.py" sha256="8862422fd539beb96aa038ab1abd6a1ad95fb122ce32ac9f668d0ada73565033" -->
````python
# Count 4-regular bipartite graphs on r + r vertices where any two vertices on the same side share <= 2 neighbours
# (field supports of norm 2r, ibenarb Lemma 2.2 for r <= 9), up to isomorphism (sides may be swapped).
# Rows (vertices of P) choose 4-subsets of Q in strictly increasing order; prune on column degree and codegrees.
import sys, itertools, time, pynauty
r = int(sys.argv[1]); cap = float(sys.argv[2])
subs = [frozenset(c) for c in itertools.combinations(range(r), 4)]
seen = set(); labeled = 0; t0 = time.time(); timed_out = False
def canon(rows):
    adj = {i: [r + q for q in rows[i]] for i in range(r)}
    for q in range(r): adj[r + q] = [i for i in range(r) if q in rows[i]]
    g1 = pynauty.Graph(2 * r, adjacency_dict=adj, vertex_coloring=[set(range(r)), set(range(r, 2 * r))])
    c1 = pynauty.certificate(g1)
    cols = [frozenset(i for i in range(r) if q in rows[i]) for q in range(r)]
    adj2 = {i: [r + q for q in cols[i]] for i in range(r)}
    for q in range(r): adj2[r + q] = [i for i in range(r) if q in cols[i]]
    g2 = pynauty.Graph(2 * r, adjacency_dict=adj2, vertex_coloring=[set(range(r)), set(range(r, 2 * r))])
    return min(c1, pynauty.certificate(g2))
def dfs(rows, start, coldeg, colpair):
    global labeled, timed_out
    if time.time() - t0 > cap: timed_out = True; return
    if len(rows) == r:
        if all(d == 4 for d in coldeg): labeled += 1; seen.add(canon(rows))
        return
    left = r - len(rows)
    if any(4 - d > left for d in coldeg): return
    for k in range(start, len(subs)):
        s = subs[k]
        if any(coldeg[q] >= 4 for q in s): continue
        if any(len(s & t) > 2 for t in rows): continue
        if any(colpair[a][b] >= 2 for a, b in itertools.combinations(sorted(s), 2)): continue
        for q in s: coldeg[q] += 1
        for a, b in itertools.combinations(sorted(s), 2): colpair[a][b] += 1
        dfs(rows + [s], k + 1, coldeg, colpair)
        for q in s: coldeg[q] -= 1
        for a, b in itertools.combinations(sorted(s), 2): colpair[a][b] -= 1
        if timed_out: return
# symmetry: first row fixed to {0,1,2,3}
first = subs[0]; cd = [0] * r; cp = [[0] * r for _ in range(r)]
for q in first: cd[q] += 1
for a, b in itertools.combinations(sorted(first), 2): cp[a][b] += 1
dfs([first], 1, cd, cp)
print(f'r={r} (norm {2 * r}): {len(seen)} types up to isomorphism ({labeled} row-ordered labelled) in {time.time() - t0:.0f}s{" TIMED OUT (lower bound)" if timed_out else ""}', flush=True)
````
<!-- END-FILE -->

### `code/exhaustive_structure/r38_exact.py`

<!-- BEGIN-FILE path="code/exhaustive_structure/r38_exact.py" sha256="2b0199698f72cf96b75912f2610faca5f3ab9803bc3511cf799212719d9f1e0c" -->
````python
# Exact decider sketch for one inner layer under F7 rank r <= RCAP (default 38), no floating point.
# Q = I + 2A - J mod 7 (zero diagonal). S0 = Q on the 39-vertex closure L (rank rho, usually 36).
# Outer vertices are placed in a fixed order of V_A non-mate pairs. While rank(Q on L + placed) < RCAP we branch on the
# next pair's candidates (generic modular test). Once the rank equals RCAP, every further outer vertex (column c, adjacency
# signs s to the placed ones) must satisfy w = (q_c, s) in col(Qcur) and w^T K w = 0 (K a generalized inverse), and any
# two such vertices y, z have Q_yz = w_y^T K w_z, which must be 1 (adjacent) or 6 (non-adjacent). Those survivors then go
# to a small exact search with the combinatorial rules (pairs used once, cross counts <= M and = M at the end, shared
# inner neighbours <= 1 if adjacent else <= 2, outer degree <= 8, inner-outer budgets).
# usage: r38_exact.py layer_seed max_seconds [rcap] [xcheck]
import sys, random, itertools, time, numpy as np
sys.dont_write_bytecode = True; sys.path.insert(0, '.')
from ext_core import Layer, ginv_mod
P = 7
lseed, maxsec = int(sys.argv[1]), float(sys.argv[2]); RCAP = int(sys.argv[3]) if len(sys.argv) > 3 else 38
XCHECK = int(sys.argv[4]) if len(sys.argv) > 4 else 0
rng = random.Random(lseed)
def inv():
    p = list(range(12)); rng.shuffle(p); a = [0] * 12
    for i in range(0, 12, 2): a[p[i]] = p[i + 1]; a[p[i + 1]] = p[i]
    return a
while True:
    a, b, c = inv(), inv(), inv(); s = list(range(12)); rng.shuffle(s)
    S = np.zeros((36, 36), int)
    for i in range(12):
        S[i, a[i]] = S[12 + i, 12 + b[i]] = S[24 + i, 24 + c[i]] = 1
        for x, y in ((i, 12 + i), (i, 24 + i), (12 + i, 24 + s[i])): S[x, y] = S[y, x] = 1
    L = Layer(14, S)
    if not (L.M < 0).any(): break
q = sum(1 for i in range(12) if s[i] == i)
pairs = [[(u, v) for u in range(12 * g, 12 * g + 12) for v in range(u + 1, 12 * g + 12) if not S[u, v]] for g in range(3)]
trip = [t for t in itertools.product(*pairs) if all(L.M[x, y] >= 1 for g, h in ((0, 1), (0, 2), (1, 2)) for x in t[g] for y in t[h])]
cols = np.zeros((len(trip), 36), np.int64)
for j, t in enumerate(trip):
    for pp in t: cols[j, list(pp)] = 1
tgt = 2 - cols - cols @ S
keep = (tgt >= 0).all(1); cols, tgt = cols[keep], tgt[keep]; trip = [t for t, k in zip(trip, keep) if k]
pid = [{pp: i for i, pp in enumerate(pairs[g])} for g in range(3)]
PA = np.array([[pid[g][t[g]] for g in range(3)] for t in trip]); n = len(trip)
qL = np.c_[np.full((n, 3), P - 1), np.where(cols == 1, 1, P - 1)].astype(np.int64)  # Q entries from an outer vertex to L
S0 = L.QL.astype(np.int64) % P
K0, rho = ginv_mod(S0, P)
print(f'layer seed {lseed} q={q} exact candidates {n} rank_F7(Q_L) = {rho} cap {RCAP}', flush=True)
def kernel_mod(Mx):
    # basis of {k : Mx k = 0} mod P
    A = Mx.copy() % P; m, nn = A.shape; piv = []; r = 0
    for cc in range(nn):
        pr = next((i for i in range(r, m) if A[i, cc]), None)
        if pr is None: continue
        A[[r, pr]] = A[[pr, r]]; A[r] = (A[r] * pow(int(A[r, cc]), P - 2, P)) % P
        for i in range(m):
            if i != r and A[i, cc]: A[i] = (A[i] - A[i, cc] * A[r]) % P
        piv.append(cc); r += 1
    free = [cc for cc in range(nn) if cc not in piv]; ks = []
    for f in free:
        k = np.zeros(nn, np.int64); k[f] = 1
        for i, pc in enumerate(piv): k[pc] = (-A[i, f]) % P
        ks.append(k)
    return np.array(ks).reshape(len(ks), nn)
order = list(range(60))
stats = dict(sat_states=0, subproblems=0, survivors=0, dfs_nodes=0, found=0, unsat_sub=0, xcheck_bad=0, xcheck_n=0)
t0 = time.time()
def solve_saturated(placed, Qcur):
    """placed: list of candidate indices with adjacency matrix; Qcur: principal Q on L + placed (rank RCAP)."""
    stats['sat_states'] += 1
    t = len(placed); K, rk = ginv_mod(Qcur, P); assert rk == RCAP
    ker = kernel_mod(Qcur)  # rows k with Qcur k = 0, dimension size - RCAP
    usedA = set(PA[j, 0] for j in placed); usedB = set(PA[j, 1] for j in placed); usedC = set(PA[j, 2] for j in placed)
    live = np.array([j for j in range(n) if PA[j, 0] not in usedA and PA[j, 1] not in usedB and PA[j, 2] not in usedC])
    surv = []
    for sv in itertools.product((1, P - 1), repeat=t):  # Q entries to placed: 1 adjacent, 6 non-adjacent
        W = np.c_[qL[live], np.tile(np.array(sv, np.int64), (len(live), 1))] % P
        ok = ((W @ ker.T) % P == 0).all(1) if len(ker) else np.ones(len(live), bool)
        Wk = W[ok]; quad = np.einsum('ij,jk,ik->i', Wk, K, Wk) % P
        good = live[ok][quad == 0]
        for j, w in zip(good, Wk[quad == 0]):
            share = [int(cols[j] @ cols[i]) for i in placed]
            if all(sh <= (1 if e == 1 else 2) for sh, e in zip(share, sv)): surv.append((j, w))
    stats['survivors'] += len(surv)
    if stats['sat_states'] <= 3: print(f'   sat state {stats["sat_states"]}: placed {len(placed)} size {len(Qcur)} ker dim {len(ker)} live {len(live)} survivors {len(surv)}', flush=True)
    if len(surv) > 20000: print('   too many survivors; abort for debugging', flush=True); raise TimeoutError
    if XCHECK and surv:  # cross-check a few survivors and non-survivors with the generic rank computation
        for _ in range(3):
            j = int(rng.choice(live)); sv = tuple(rng.choice((1, P - 1)) for _ in range(t))
            w = np.r_[qL[j], np.array(sv, np.int64)] % P
            Qn = np.zeros((len(Qcur) + 1,) * 2, np.int64); Qn[:-1, :-1] = Qcur; Qn[-1, :-1] = w; Qn[:-1, -1] = w
            generic = ginv_mod(Qn, P)[1] <= RCAP
            fast = (((w @ ker.T) % P == 0).all() if len(ker) else True) and int(w @ K @ w) % P == 0
            stats['xcheck_n'] += 1; stats['xcheck_bad'] += int(generic != fast)
    # exact search over the remaining A-pairs using survivors only
    byA = {}
    for idx, (j, w) in enumerate(surv): byA.setdefault(PA[j, 0], []).append(idx)
    need = [p for p in range(60) if p not in usedA]
    if any(p not in byA for p in need): stats['unsat_sub'] += 1; return False
    W = np.array([w for _, w in surv]) if surv else np.zeros((0, 39 + t), np.int64)
    G = (W @ K @ W.T) % P  # forced Q entries between survivors
    J = np.array([j for j, _ in surv])
    sh = cols[J] @ cols[J].T
    compat = ((G == 1) & (sh <= 1)) | ((G == P - 1) & (sh <= 2)); np.fill_diagonal(compat, False)
    same = (PA[J, 1][:, None] == PA[J, 1][None, :]) | (PA[J, 2][:, None] == PA[J, 2][None, :]); compat &= ~same
    adjS = (G == 1)
    cnt = np.zeros((36, 36), int)
    for i in placed:
        ci = np.nonzero(cols[i])[0]; cnt[np.ix_(ci, ci)] += L.cross[np.ix_(ci, ci)]
    deg0 = [sum(1 for (j, w) in []) for _ in placed]
    chosen = []
    def dfs(rem, alive):
        stats['dfs_nodes'] += 1
        if time.time() - t0 > maxsec: raise TimeoutError
        if not rem:
            # final exact checks: cross counts must equal M
            return (cnt[L.cross] == L.M[L.cross]).all()
        best = min(rem, key=lambda p: sum(1 for x in byA[p] if alive[x]))
        opts = [x for x in byA[best] if alive[x]]
        for x in opts:
            j = J[x]; cj = np.nonzero(cols[j])[0]
            sub = cnt[np.ix_(cj, cj)] + L.cross[np.ix_(cj, cj)]
            if (sub > L.M[np.ix_(cj, cj)]).any(): continue
            if adjS[x][chosen].sum() + 0 > 8 if chosen else False: continue
            cnt[np.ix_(cj, cj)] += L.cross[np.ix_(cj, cj)]; chosen.append(x)
            na = alive & compat[x]
            if dfs([p for p in rem if p != best], na): return True
            chosen.pop(); cnt[np.ix_(cj, cj)] -= L.cross[np.ix_(cj, cj)]
        return False
    alive = np.ones(len(surv), bool)
    try:
        res = dfs(need, alive)
    except TimeoutError:
        raise
    if res: stats['found'] += 1
    else: stats['unsat_sub'] += 1
    return res
def place(depth, placed, Qcur, adjv):
    """generic branching until the rank reaches RCAP"""
    if time.time() - t0 > maxsec: raise TimeoutError
    p = order[depth]
    usedB = set(PA[j, 1] for j in placed); usedC = set(PA[j, 2] for j in placed)
    cand = [j for j in np.nonzero(PA[:, 0] == p)[0] if PA[j, 1] not in usedB and PA[j, 2] not in usedC]
    t = len(placed)
    for j in cand:
        for sv in (itertools.product((1, P - 1), repeat=t) if t else [()]):
            share = [int(cols[j] @ cols[i]) for i in placed]
            if not all(sh <= (1 if e == 1 else 2) for sh, e in zip(share, sv)): continue
            w = np.r_[qL[j], np.array(sv, np.int64)] % P
            Qn = np.zeros((len(Qcur) + 1,) * 2, np.int64); Qn[:-1, :-1] = Qcur; Qn[-1, :-1] = w; Qn[:-1, -1] = w
            rk = ginv_mod(Qn, P)[1]
            if rk > RCAP: continue
            stats['subproblems'] += 1
            if rk == RCAP:
                if solve_saturated(placed + [j], Qn): return True
            else:
                if place(depth + 1, placed + [j], Qn, adjv): return True
    return False
try:
    found = place(0, [], S0, None); status = 'SAT-candidate' if found else 'UNSAT (exact, under rank cap)'
except TimeoutError:
    status = 'TIMEOUT'
el = time.time() - t0
print(f'status {status} in {el:.1f}s | ' + ' '.join(f'{k}={v}' for k, v in stats.items()), flush=True)
````
<!-- END-FILE -->

## IV.5 Frozen harness of the decider loop (exact layer library, benchmark and control builders, reference checker)

### `code/exhaustive_harness/README.md`

<!-- BEGIN-FILE path="code/exhaustive_harness/README.md" sha256="32a3009e4db1ade48f0b0711829c5d2bc290615fd0dbaad030ebb70fdb31dcce" -->
````markdown
# Frozen harness (built and frozen 23 Dec 2026)

Everything here is exact (Python ints and Fractions; numpy int64 only for small 0/1 products in check_full).
Do not edit. Bugs go to STATE.md "harness issues" and a fixed copy in harness_v2/.

## Files
- layerlib.py: layer construction, M, closure adjacency, exact rank / inverse / PSD (with integer witness), Schur data,
  exact column universe. General k (k = 14 for the 99-graph, k = 22 for the 243 positive control).
- make_bench.py -> bench.json: 30 layers, seed 20261223: r01..r20 plain uniform labelled, q01..q04 with q >= 4,
  d01..d03 with a prism component (d = 1), x01..x03 with S disconnected and no prism. All pass quota (M >= 0).
  Each record: name, category, k, a, b, c, s, q, d, comp_sizes, rook_flag (deleted-rook pattern present; flag only).
- make_pc.py -> pc/: positive control from twin243, gamma3_aut864, gamma4_aut3888 (seed 243), root triangle drawn
  among those with minimum q (q = 2, 4, 8). pc_<graph>_f<free>.json is a k = 22 layer with fixed_columns (all but
  `free` true columns) and fixed_W (true adjacency among the fixed outer vertices, indices into fixed_columns).
  Levels 12 and 24 are required, 60 is calibration. truth_<graph>.json holds the true B and W.
- check.py: reference checker. runner.py: launcher (memcap 2 GB, RLIMIT_CPU = cap + 10 s, wall cap max(3 cap, cap+60),
  at most 3 at once, CPU time from wait4 of the memcap tree). run_bench.py, positive_control.py, crossval.py.

## Conventions
Layer (a,b,c,s), n = k - 2. Inner ids: A = i, B = n+i, C = 2n+i. Edges a_i a_a(i), b_i b_b(i), c_i c_c(i), a_i b_i,
a_i c_i, b_i c_s(i). Closure L (39 vertices for k = 14): roots 0,1,2 then inner u at index 3+u.
M = (k-2)I + 2J - A_S - A_S^2 - J_branch (diagonal k-4). Gram matrices G = 27I - 9A + J (rank 44) and
H = 44I + 11A - 2J (rank 54) for k = 14 (general k: layerlib.params). Note rank G_L = rank H_L = 36 on a typical
layer: each root x gives kernel vectors 4e_x + sum_{y~x} e_y (G) and -3e_x + sum_{y~x} e_y (H).

## Solver interface
Command template with {layer} (path of a layer JSON as above; may contain fixed_columns / fixed_W), {out} (result
path), {cap} (CPU seconds). The solver writes {out}:
{"status": "SAT" | "SAT1" | "UNSAT" | "UNSAT1" | "UNKNOWN",
 "B": [[6 inner ids], ...]          (SAT, SAT1; n(n-2)/2 columns)
 "W": [[i, j], ...]                 (SAT: outer edges, indices into B)
 "certificate": {...}               (UNSAT*; optional)
 "basis": "stage1" | "full" | ...,  "engine": "<name>", "stats": {...}}
SAT = full completion. SAT1 = stage-1 B only (does not decide). UNSAT = no completion exists; basis "stage1" means the
claim is an exact refutation of stage 1 over a superset of the exact column universe (this also refutes the layer,
but run_bench counts these separately as unsat_stage1_basis). UNSAT1 = same as UNSAT with basis stage1.

## Checks (check.py result LAYER RESULT)
- SAT1: B has n(n-2)/2 columns, 2 per branch, B B^T = M exactly, two columns share <= 2 rows, fixed columns present;
  strict mode (default) also: each column meets lambda/mu with every inner vertex, exact one-vertex Schur tests for
  G and H. SAT: also the assembled graph satisfies A^2 + A = (k-2)I + 2J; for k = 14 this writes ../STOP.
- UNSAT certificates (verdict *_VERIFIED only if the certificate checks):
  - layer_psd {"type":"layer_psd","X":"G"|"H","b":[39 ints]}: b^T X_L b < 0.
  - count {"type":"count","pair":[u,v]}: fewer universe columns contain u,v than M_uv.
  - farkas {"type":"farkas","y":{"p:u,v": int}}: equations sum_{c contains u,v} x_c = M_uv over inner pairs u <= v
    (u = v: degree row), 0 <= x_c <= 1 over the universe; valid if y.m < sum_c min(0, y.a_c).
  - tree {"type":"tree","root":node}: a case split.
    node = {"split":"pair","item":[u,v],"sub":{"x1,..,x6": node}}: u,v a within-branch non-mate pair not yet
      covered; the checker enumerates EVERY universe column containing u,v; a column not listed in sub must be killed
      automatically (conflict with chosen columns: shared within pair, > 2 shared rows, cross pair over M; or for some
      chosen vertex both adjacency values fail the exact 2-vertex test: lambda on shared rows and the 2x2 residual
      Schur PSD test for G and H). Adding a column forces every adjacency for which only one value passes.
    | {"split":"adj","i":i,"j":j,"sub":[node_nonadjacent, node_adjacent]} (chosen-vertex indices in order of choice;
      a child may be null only if the checker kills it by the 2-vertex test or it contradicts a forced value)
    | {"leaf":"psd","X":"G"|"H","b":{"L<idx>":int,"O<i>":int}} (support adjacencies must be decided; b^T X b < 0)
    | {"leaf":"rank","X":..,"verts":[rank+1 keys]} (principal minor nonzero mod 2^61-1, so rank > 44 resp. 54)
    | {"leaf":"comb"} (degree > 8 in W, or lambda/mu exceeded among decided adjacencies, inner or outer)
    | {"leaf":"farkas","y":...} (Farkas as above over universe columns not chosen and not in conflict).
  The universe = all 2-per-branch non-mate 6-sets with every cross pair M >= 1, lambda/mu against every inner
  vertex, and exact one-vertex Schur tests for G and H. Universe certificates are implemented for k = 14 only.

## Score (run_bench.py)
decided_verified = SAT_VERIFIED + UNSAT*_VERIFIED; unsat_unverified = UNSAT claims without a valid certificate;
decided_crossval = crossval.py over run directories of two different engines. Primary score =
decided_verified + 0.5 decided_crossval, ties by CPU. SAT1 counts are reported as stage-1 results.

## Tests run before freezing
check.py accepts the true layer, true B (strict) and full graph for all three 243 roots; rejects 25/25, 27/27, 27/27
random within-branch swaps, a changed entry, and a removed W edge. Oracle solver passes positive_control, a dummy
fails it. Certificate mechanics: bogus layer_psd rejected, synthetic count/Farkas accepted on a truncated universe and
rejected on the real one, a tree with unkilled children rejected.
````
<!-- END-FILE -->

### `code/exhaustive_harness/layerlib.py`

<!-- BEGIN-FILE path="code/exhaustive_harness/layerlib.py" sha256="976c7b5cae3542bf0e8f15e403ac18746b1be268e34680217911233fcd6ff789" -->
````python
# Exact layer library for srg(v,k,1,2) inner layers (reference code for check.py; integers and Fractions only).
# Layer (a,b,c,s): a, b, c fixed-point-free involutions on n = k-2 indices, s a permutation.
# Inner vertex ids 0..3n-1: branch A = i, B = n+i, C = 2n+i.  Edges: a_i a_a(i), b_i b_b(i), c_i c_c(i),
# a_i b_i, a_i c_i, b_i c_s(i).  Closure L = T + N(T): roots 0,1,2 then inner u at 3+u.
# Gram matrices (integer multiples of the two eigenprojections of a hypothetical srg):
#   G = v(rI - A) + (k-r)J  (scaled by gcd), rank must be m_s;  H = v(A - sI) - (k-s)J (scaled), rank m_r.
#   k=14: G = 27I - 9A + J (rank 44), H = 44I + 11A - 2J (rank 54).
from fractions import Fraction
from math import gcd, isqrt
import itertools


def params(k):
    v = 1 + k + k * (k - 2) // 2
    d = 1 + 4 * (k - 2)
    sq = isqrt(d)
    assert sq * sq == d, 'no integral eigenvalues'
    r, s = (-1 + sq) // 2, (-1 - sq) // 2
    # multiplicities: f + g = v - 1, k + f r + g s = 0
    g_ = (k + r * (v - 1)) // (r - s)
    f_ = v - 1 - g_
    assert k + f_ * r + g_ * s == 0
    def scaled(alpha, beta, gamma):
        h = gcd(gcd(abs(alpha), abs(beta)), abs(gamma))
        return alpha // h, beta // h, gamma // h
    G = scaled(v * r, -v, k - r)          # alpha I + beta A + gamma J
    H = scaled(-v * s, v, -(k - s))
    return dict(v=v, k=k, n=k - 2, r=r, s=s, rankG=g_, rankH=f_, G=G, H=H)


def check_perms(L, n):
    a, b, c, s = L['a'], L['b'], L['c'], L['s']
    for p in (a, b, c):
        if sorted(p) != list(range(n)): return 'not a permutation'
        if any(p[i] == i or p[p[i]] != i for i in range(n)): return 'not a fixed-point-free involution'
    if sorted(s) != list(range(n)): return 's not a permutation'
    return None


def inner_adj(L):
    a, b, c, s = L['a'], L['b'], L['c'], L['s']
    n = len(a)
    N = [set() for _ in range(3 * n)]
    def e(x, y):
        N[x].add(y); N[y].add(x)
    for i in range(n):
        e(i, a[i]); e(n + i, n + b[i]); e(2 * n + i, 2 * n + c[i])
        e(i, n + i); e(i, 2 * n + i); e(n + i, 2 * n + s[i])
    return N


def branch(u, n):
    return u // n


def M_matrix(L, k):
    n = k - 2
    N = inner_adj(L)
    m = 3 * n
    M = [[0] * m for _ in range(m)]
    for u in range(m):
        for v in range(m):
            if u == v:
                M[u][v] = k - 4
            else:
                M[u][v] = 2 - (v in N[u]) - len(N[u] & N[v]) - (branch(u, n) == branch(v, n))
    return M


def closure_adj(L, k):
    n = k - 2
    N = inner_adj(L)
    m = 3 + 3 * n
    A = [[0] * m for _ in range(m)]
    for g in range(3):
        for h in range(3):
            if g != h: A[g][h] = 1
        for i in range(n):
            u = 3 + g * n + i
            A[g][u] = A[u][g] = 1
    for u in range(3 * n):
        for w in N[u]:
            A[3 + u][3 + w] = 1
    return A


def layer_info(L, k):
    n = k - 2
    err = check_perms(L, n)
    if err: return dict(valid=False, reason=err)
    M = M_matrix(L, k)
    m = 3 * n
    neg = [(u, v) for u in range(m) for v in range(u + 1, m) if M[u][v] < 0]
    a, b, c, s = L['a'], L['b'], L['c'], L['s']
    q = sum(1 for i in range(n) if s[i] == i)
    # components of <a,b,c,s> on indices = components of S
    par = list(range(n))
    def f(x):
        while par[x] != x:
            par[x] = par[par[x]]; x = par[x]
        return x
    for p in (a, b, c, s):
        for i in range(n): par[f(i)] = f(p[i])
    comps = {}
    for i in range(n): comps.setdefault(f(i), []).append(i)
    comps = sorted(comps.values())
    d = sum(1 for C in comps if len(C) == 2 and a[C[0]] == b[C[0]] == c[C[0]] == C[1] and s[C[0]] == C[0] and s[C[1]] == C[1])
    # deleted rook graph patterns (flags only; rests on the norm-14 lemma)
    tips = [i for i in range(n) if s[i] == i and sum([a[i] == b[i], a[i] == c[i], s[b[i]] == c[i]]) == 2]
    fix = [i for i in range(n) if s[i] == i]
    doubles = [(i, j) for i in fix for j in fix if i < j and sum([a[i] == j, b[i] == j, c[i] == j]) == 2]
    return dict(valid=not neg, reason=('quota violated at %s' % (neg[:3],)) if neg else 'ok', n=n, q=q, d=d,
                comp_sizes=[3 * len(C) for C in comps], rook_tips=tips, rook_doubles=doubles)


# ---------------------------------------------------------------- exact linear algebra
def exact_rank_pivots(X):
    """Gaussian elimination over Q. Returns (rank, pivot column list, kernel basis as integer vectors)."""
    m = len(X); ncol = len(X[0])
    R = [[Fraction(x) for x in row] for row in X]
    piv = []; r = 0
    for c in range(ncol):
        p = next((i for i in range(r, m) if R[i][c] != 0), None)
        if p is None: continue
        R[r], R[p] = R[p], R[r]
        inv = 1 / R[r][c]
        R[r] = [x * inv for x in R[r]]
        for i in range(m):
            if i != r and R[i][c] != 0:
                f_ = R[i][c]
                R[i] = [x - f_ * y for x, y in zip(R[i], R[r])]
        piv.append(c); r += 1
        if r == m: break
    free = [c for c in range(ncol) if c not in piv]
    ker = []
    for fc in free:
        z = [Fraction(0)] * ncol; z[fc] = Fraction(1)
        for i, pc in enumerate(piv): z[pc] = -R[i][fc]
        den = 1
        for x in z: den = den * x.denominator // gcd(den, x.denominator)
        ker.append([int(x * den) for x in z])
    return r, piv, ker


def exact_inverse(X):
    m = len(X)
    R = [[Fraction(x) for x in row] + [Fraction(int(i == j)) for j in range(m)] for i, row in enumerate(X)]
    for c in range(m):
        p = next(i for i in range(c, m) if R[i][c] != 0)
        R[c], R[p] = R[p], R[c]
        inv = 1 / R[c][c]
        R[c] = [x * inv for x in R[c]]
        for i in range(m):
            if i != c and R[i][c] != 0:
                f_ = R[i][c]
                R[i] = [x - f_ * y for x, y in zip(R[i], R[c])]
    return [row[m:] for row in R]


def is_psd_exact(X):
    """Exact PSD test by symmetric Gaussian elimination (LDL^T with zero-pivot handling). Returns (bool, witness or None).
    Witness: integer vector b with b^T X b < 0."""
    m = len(X)
    R = [[Fraction(x) for x in row] for row in X]
    # track transform: we eliminate in order; keep basis vectors to build a witness
    E = [[Fraction(int(i == j)) for j in range(m)] for i in range(m)]  # rows of E: current combination for each index
    alive = list(range(m))
    for c in range(m):
        d = R[c][c]
        if d < 0:
            return False, _intvec(E[c])
        if d == 0:
            for j in range(c + 1, m):
                if R[c][j] != 0:
                    # 2x2 [[0, x],[x, y]] is indefinite: witness e_c * t + e_j with t chosen
                    x = R[c][j]; y = R[j][j]
                    # (t e_c + e_j)^T R (t e_c + e_j) = 2 t x + y; pick t = -(abs(y)+1)/x
                    t = -(abs(y) + 1) / x
                    vec = [t * E[c][i] + E[j][i] for i in range(m)]
                    return False, _intvec(vec)
            continue
        for j in range(c + 1, m):
            if R[j][c] != 0:
                f_ = R[j][c] / d
                R[j] = [x - f_ * y for x, y in zip(R[j], R[c])]
                E[j] = [x - f_ * y for x, y in zip(E[j], E[c])]
        for j in range(c + 1, m): R[c][j] = Fraction(0)
    return True, None


def _intvec(vec):
    den = 1
    for x in vec: den = den * x.denominator // gcd(den, x.denominator)
    return [int(x * den) for x in vec]


def quad(X, b):
    return sum(b[i] * X[i][j] * b[j] for i in range(len(b)) if b[i] for j in range(len(b)) if b[j])


def gram(Aadj, coef):
    al, be, ga = coef
    m = len(Aadj)
    return [[al * (i == j) + be * Aadj[i][j] + ga for j in range(m)] for i in range(m)]


def det_mod_p(X, p=(1 << 61) - 1):
    m = len(X)
    R = [[x % p for x in row] for row in X]
    det = 1
    for c in range(m):
        piv = next((i for i in range(c, m) if R[i][c]), None)
        if piv is None: return 0
        if piv != c:
            R[c], R[piv] = R[piv], R[c]; det = -det
        det = det * R[c][c] % p
        inv = pow(R[c][c], p - 2, p)
        for i in range(c + 1, m):
            if R[i][c]:
                f_ = R[i][c] * inv % p
                R[i] = [(x - f_ * y) % p for x, y in zip(R[i], R[c])]
    return det % p


# ---------------------------------------------------------------- Schur data for one Gram type on the closure
class Schur:
    """Exact Schur data of X_L (X = G or H restricted to the closure L).  For a vertex y outside L with column
    (inner neighbour set) col, x_y = gamma*1 + beta*ind(col).  PSD of X on L+{y} iff X_L PSD, x_y in range(X_L),
    and rho = (alpha+gamma) - x_P^T X_P^-1 x_P >= 0."""
    def __init__(self, Aclos, coef):
        self.coef = coef
        al, be, ga = coef
        X = gram(Aclos, coef)
        self.X = X
        self.psd, self.witness = is_psd_exact(X)
        self.rank, piv, ker = exact_rank_pivots(X)
        self.piv = piv; self.ker = ker
        XP = [[X[i][j] for j in piv] for i in piv]
        Q = exact_inverse(XP)
        den = 1
        for row in Q:
            for x in row: den = den * x.denominator // gcd(den, x.denominator)
        self.D = den
        self.pos = {v: t for t, v in enumerate(piv)}
        self.Qi = [[int(x * den) for x in row] for row in Q]
        self.w = [sum(row) for row in self.Qi]        # D * Q 1
        self.s1 = sum(self.w)                         # D * 1^T Q 1
        self.kz = [sum(z) for z in ker]

    def vec_ok(self, col):
        """range condition for a column (list of L indices)."""
        al, be, ga = self.coef
        return all(ga * kz + be * sum(z[x] for x in col) == 0 for z, kz in zip(self.ker, self.kz))

    def form(self, c1, c2):
        """D * x1_P^T Q x2_P for columns c1, c2 (lists of L indices)."""
        al, be, ga = self.coef
        p1 = [self.pos[x] for x in c1 if x in self.pos]
        p2 = [self.pos[x] for x in c2 if x in self.pos]
        t = ga * ga * self.s1
        t += ga * be * (sum(self.w[i] for i in p1) + sum(self.w[j] for j in p2))
        t += be * be * sum(self.Qi[i][j] for i in p1 for j in p2)
        return t

    def rho(self, col):
        """exact Fraction residual norm, or None if the range condition fails."""
        if not self.vec_ok(col): return None
        al, be, ga = self.coef
        return Fraction((al + ga) * self.D - self.form(col, col), self.D)

    def cross(self, c1, c2, adj):
        al, be, ga = self.coef
        return Fraction((be * adj + ga) * self.D - self.form(c1, c2), self.D)


def column_universe(L, k, exact_schur=True, verbose=False):
    """All admissible outer columns (sorted tuples of 6 inner ids, 2 per branch), by ELEM rules:
    U1 cross pairs have M >= 1 (and within-branch pairs are non-mates); U2 x in col has <= 1 S-neighbour in col,
    x not in col has <= 2; U3 exact single-vertex Schur test for G and H on L + {y}.  Returns list and Schur objects."""
    n = k - 2
    M = M_matrix(L, k)
    N = inner_adj(L)
    P = params(k)
    pairs = [[(u, v) for u in range(g * n, g * n + n) for v in range(u + 1, g * n + n) if v not in N[u]] for g in range(3)]
    cols = []
    for pa in pairs[0]:
        for pb in pairs[1]:
            if any(M[x][y] < 1 for x in pa for y in pb): continue
            for pc in pairs[2]:
                if any(M[x][y] < 1 for x in pa + pb for y in pc): continue
                col = pa + pb + pc
                cs = set(col)
                ok = True
                for x in range(3 * n):
                    t = len(N[x] & cs)
                    if (x in cs and t > 1) or t > 2:
                        ok = False; break
                if ok: cols.append(col)
    n0 = len(cols)
    Ac = closure_adj(L, k)
    SG = Schur(Ac, P['G']); SH = Schur(Ac, P['H'])
    if exact_schur:
        keep = []
        for col in cols:
            lc = [3 + x for x in col]
            rg = SG.rho(lc)
            if rg is None or rg < 0: continue
            rh = SH.rho(lc)
            if rh is None or rh < 0: continue
            keep.append(col)
        cols = keep
    if verbose: print('universe', n0, '->', len(cols))
    return cols, SG, SH
````
<!-- END-FILE -->

### `code/exhaustive_harness/check.py`

<!-- BEGIN-FILE path="code/exhaustive_harness/check.py" sha256="78b886314d7342d054cf5a00940a9675c00101cc37b033833df5e5ebda3b1e9b" -->
````python
#!/usr/bin/env python3
# Reference checker (exact integers / Fractions only).  See harness/README.md for formats.
#   check.py layer LAYER.json                      layer validity and invariants
#   check.py result LAYER.json RESULT.json [--fixed FIXED.json] [--loose]
# LAYER.json: {"k":14,"a":[..],"b":[..],"c":[..],"s":[..]} (extra keys ignored).  A bench name can be given as
# bench:<name> instead of a path.
import sys, os, json, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from layerlib import (params, layer_info, M_matrix, inner_adj, closure_adj, gram, Schur, column_universe,
                      is_psd_exact, det_mod_p, quad)

HERE = os.path.dirname(os.path.abspath(__file__))


def load_layer(p):
    if p.startswith('bench:'):
        nm = p[6:]
        for L in json.load(open(os.path.join(HERE, 'bench.json')))['layers']:
            if L['name'] == nm: return L
        raise SystemExit('no bench layer ' + nm)
    return json.load(open(p))


# ------------------------------------------------------------------ stage 1
def check_stage1(L, k, B, strict=True, fixed=None):
    n = k - 2
    msgs = []
    ncol = n * (n - 2) // 2
    if len(B) != ncol: return False, ['expected %d columns, got %d' % (ncol, len(B))]
    cols = []
    for c in B:
        c = sorted(int(x) for x in c)
        if len(c) != 6 or len(set(c)) != 6 or any(x < 0 or x >= 3 * n for x in c):
            return False, ['bad column %s' % c]
        if [sum(1 for x in c if x // n == g) for g in range(3)] != [2, 2, 2]:
            return False, ['column not 2 per branch %s' % c]
        cols.append(c)
    M = M_matrix(L, k)
    cnt = [[0] * (3 * n) for _ in range(3 * n)]
    for c in cols:
        for x in c:
            for y in c: cnt[x][y] += 1
    bad = [(u, v) for u in range(3 * n) for v in range(3 * n) if cnt[u][v] != M[u][v]]
    if bad: return False, ['B B^T != M at %d entries, e.g. %s' % (len(bad), bad[:3])]
    sets = [set(c) for c in cols]
    for i in range(len(sets)):
        for j in range(i + 1, len(sets)):
            if len(sets[i] & sets[j]) > 2: return False, ['columns %d,%d share > 2 rows' % (i, j)]
    if fixed is not None:
        have = set(tuple(c) for c in cols)
        miss = [f for f in fixed if tuple(sorted(f)) not in have]
        if miss: return False, ['%d fixed columns missing' % len(miss)]
    if strict:
        N = inner_adj(L)
        for c in cols:
            cs = set(c)
            for x in range(3 * n):
                t = len(N[x] & cs)
                if (x in cs and t > 1) or t > 2: return False, ['column %s breaks lambda/mu with inner %d' % (c, x)]
        P = params(k)
        Ac = closure_adj(L, k)
        for name in ('G', 'H'):
            S = Schur(Ac, P[name])
            if not S.psd: return False, ['%s_L not PSD: layer is dead (witness %s)' % (name, S.witness)]
            for c in cols:
                r = S.rho([3 + x for x in c])
                if r is None or r < 0: return False, ['column %s fails exact %s Schur test' % (c, name)]
        msgs.append('strict column tests passed')
    return True, msgs + ['stage-1 B valid']


# ------------------------------------------------------------------ full completion
def check_full(L, k, B, W):
    import numpy as np
    P = params(k)
    n = k - 2; v = P['v']
    Ac = closure_adj(L, k)
    m = len(Ac)
    if m + len(B) != v: return False, ['wrong vertex count']
    A = np.zeros((v, v), dtype=np.int64)
    A[:m, :m] = np.array(Ac, dtype=np.int64)
    for j, c in enumerate(B):
        for x in c: A[3 + x, m + j] = A[m + j, 3 + x] = 1
    for e in W:
        i, j = int(e[0]), int(e[1])
        if i == j: return False, ['loop in W']
        A[m + i, m + j] = A[m + j, m + i] = 1
    lhs = A @ A + A
    rhs = (k - 2) * np.eye(v, dtype=np.int64) + 2
    if not (A == A.T).all() or not (lhs == rhs).all():
        return False, ['not an srg(%d,%d,1,2): %d bad entries' % (v, k, int((lhs != rhs).sum()))]
    return True, ['FULL srg(%d,%d,1,2) VERIFIED' % (v, k)]


# ------------------------------------------------------------------ certificates
class Ctx:
    """Per-layer exact data for certificate checking (k = 14 universe)."""
    def __init__(self, L, k):
        self.L, self.k, self.n = L, k, k - 2
        self.P = params(k)
        self.M = M_matrix(L, k)
        self.N = inner_adj(L)
        self.Ac = closure_adj(L, k)
        self.univ, self.SG, self.SH = column_universe(L, k)
        self.uidx = {tuple(c): i for i, c in enumerate(self.univ)}
        self.bypair = {}
        for i, c in enumerate(self.univ):
            for g in range(3): self.bypair.setdefault((c[2 * g], c[2 * g + 1]), []).append(i)
        self.qcache = {}
        self.rho = {}

    def qvec(self, S, ci):
        key = (id(S), ci)
        if key not in self.qcache:
            al, be, ga = S.coef
            col = [S.pos[3 + x] for x in self.univ[ci] if 3 + x in S.pos]
            q = [ga * S.w[r] + be * sum(S.Qi[r][p] for p in col) for r in range(len(S.piv))]
            self.qcache[key] = (q, sum(q))
        return self.qcache[key]

    def form(self, S, c1, c2):
        al, be, ga = S.coef
        q, sq = self.qvec(S, c2)
        return ga * sq + be * sum(q[S.pos[3 + x]] for x in self.univ[c1] if 3 + x in S.pos)

    def rhoD(self, S, ci):
        key = (id(S), ci)
        if key not in self.rho:
            al, be, ga = S.coef
            self.rho[key] = (al + ga) * S.D - self.form(S, ci, ci)
        return self.rho[key]

    def pair_ok(self, ci, cj, e):
        """exact 2-vertex test for outer vertices with universe columns ci, cj and adjacency e."""
        sh = len(set(self.univ[ci]) & set(self.univ[cj]))
        if sh > 2 or (e == 1 and sh > 1): return False
        for S in (self.SG, self.SH):
            al, be, ga = S.coef
            tD = (be * e + ga) * S.D - self.form(S, ci, cj)
            if tD * tD > self.rhoD(S, ci) * self.rhoD(S, cj): return False
        return True


class State:
    def __init__(self, ctx):
        self.ctx = ctx; self.cols = []; self.adj = {}; self.cnt = {}; self.within = set()

    def copy(self):
        s = State(self.ctx); s.cols = self.cols[:]; s.adj = dict(self.adj); s.cnt = dict(self.cnt); s.within = set(self.within)
        return s

    def conflict(self, ci):
        ctx = self.ctx; c = ctx.univ[ci]; n = ctx.n
        for g in range(3):
            if (c[2 * g], c[2 * g + 1]) in self.within: return True
        for x, y in itertools.combinations(c, 2):
            if x // n != y // n and self.cnt.get((x, y), 0) + 1 > ctx.M[x][y]: return True
        cs = set(c)
        return any(len(cs & set(ctx.univ[cj])) > 2 for cj in self.cols)

    def add(self, ci):
        """returns new state with forced adjacencies, or None if auto-killed."""
        if ci in self.cols or self.conflict(ci): return None
        ctx = self.ctx
        forced = {}
        for i, cj in enumerate(self.cols):
            o = [e for e in (0, 1) if ctx.pair_ok(cj, ci, e)]
            if not o: return None
            if len(o) == 1: forced[i] = o[0]
        s = self.copy(); j = len(s.cols); s.cols.append(ci)
        c = ctx.univ[ci]; n = ctx.n
        for g in range(3): s.within.add((c[2 * g], c[2 * g + 1]))
        for x, y in itertools.combinations(c, 2):
            if x // n != y // n: s.cnt[(x, y)] = s.cnt.get((x, y), 0) + 1
        for i, e in forced.items(): s.adj[(i, j)] = e
        return s

    def decided(self, i, j):
        return (min(i, j), max(i, j)) in self.adj

    def comb_violation(self):
        """lambda / mu / degree violations among decided adjacencies (inner + decided outer)."""
        ctx = self.ctx; m = len(self.cols)
        nb = [set() for _ in range(m)]
        for (i, j), e in self.adj.items():
            if e: nb[i].add(j); nb[j].add(i)
        if any(len(x) > 8 for x in nb): return 'outer degree > 8'
        sets = [set(ctx.univ[c]) for c in self.cols]
        for i in range(m):           # inner x versus outer y_i: common neighbours <= 1 if adjacent, <= 2 if not
            for x in range(3 * ctx.n):
                common = len(ctx.N[x] & sets[i]) + sum(1 for j in nb[i] if x in sets[j])
                if common > (1 if x in sets[i] else 2): return 'lambda/mu violated at inner %d, outer %d' % (x, i)
        for i in range(m):
            for j in range(i + 1, m):
                if not self.decided(i, j): continue
                e = self.adj[(i, j)]
                common = len(sets[i] & sets[j]) + len(nb[i] & nb[j])
                if common > (1 if e else 2): return 'lambda/mu violated at outer %d,%d' % (i, j)
        return None


def vkey_index(st, key):
    if key[0] == 'L': return ('L', int(key[1:]))
    return ('O', int(key[1:]))


def gram_entry(st, X, a, b):
    """entry of X (coef tuple) for two vertices of L + chosen outer, adjacency must be decided."""
    ctx = st.ctx; al, be, ga = X
    if a == b: return al + ga
    (ta, ia), (tb, ib) = a, b
    if ta == 'L' and tb == 'L': adj = ctx.Ac[ia][ib]
    elif ta == 'O' and tb == 'O':
        kk = (min(ia, ib), max(ia, ib))
        if kk not in st.adj: raise ValueError('undecided adjacency in leaf support')
        adj = st.adj[kk]
    else:
        li, oi = (ia, ib) if ta == 'L' else (ib, ia)
        adj = int(li >= 3 and (li - 3) in ctx.univ[st.cols[oi]])
    return be * adj + ga


def check_leaf(st, node):
    ctx = st.ctx
    kind = node['leaf']
    if kind == 'comb':
        return st.comb_violation() is not None
    if kind in ('psd', 'rank'):
        try:
            return _check_psd_rank(st, node, kind)
        except (ValueError, KeyError, IndexError):
            return False
    if kind == 'farkas':
        return check_farkas(ctx, node['y'], st)
    return False


def _check_psd_rank(st, node, kind):
    ctx = st.ctx
    if True:
        X = ctx.P['G'] if node['X'] == 'G' else ctx.P['H']
        if kind == 'psd':
            items = [(vkey_index(st, kk), int(vv)) for kk, vv in node['b'].items() if int(vv) != 0]
            tot = 0
            for (a, x) in items:
                for (b, y) in items: tot += x * y * gram_entry(st, X, a, b)
            return tot < 0
        verts = [vkey_index(st, kk) for kk in node['verts']]
        need = (ctx.P['rankG'] if node['X'] == 'G' else ctx.P['rankH']) + 1
        if len(set(verts)) != need: return False
        Mx = [[gram_entry(st, X, a, b) for b in verts] for a in verts]
        return det_mod_p(Mx) != 0


def check_tree(ctx, root, limit=10 ** 7):
    stats = dict(nodes=0, auto=0, leaves=0)
    stack = [(State(ctx), root)]
    while stack:
        st, node = stack.pop()
        stats['nodes'] += 1
        if stats['nodes'] > limit: return False, 'tree too large', stats
        if node is None or node == 'auto':
            stats['auto'] += 1
            if st is None: continue
            return False, 'auto leaf on a live state', stats
        if 'leaf' in node:
            stats['leaves'] += 1
            if not check_leaf(st, node): return False, 'leaf failed: %s' % node.get('leaf'), stats
            continue
        if node.get('split') == 'pair':
            u, v = sorted(int(x) for x in node['item'])
            if (u, v) in st.within: return False, 'split on covered pair', stats
            if (u, v) not in ctx.bypair and not (u // ctx.n == v // ctx.n and v not in ctx.N[u]):
                return False, 'split item is not a within-branch non-mate pair', stats
            sub = node.get('sub', {})
            for ci in ctx.bypair.get((u, v), []):
                key = ','.join(map(str, ctx.univ[ci]))
                ns = st.add(ci)
                if key in sub:
                    if ns is None: stats['auto'] += 1; continue
                    stack.append((ns, sub[key]))
                else:
                    if ns is not None: return False, 'child %s not killed automatically' % key, stats
                    stats['auto'] += 1
            continue
        if node.get('split') == 'adj':
            i, j = sorted((int(node['i']), int(node['j'])))
            if j >= len(st.cols): return False, 'adj split on unknown vertex', stats
            for e in (0, 1):
                child = node['sub'][e]
                if st.decided(i, j):
                    if st.adj[(i, j)] != e: continue
                    ns = st
                else:
                    if not ctx.pair_ok(st.cols[i], st.cols[j], e): ns = None
                    else:
                        ns = st.copy(); ns.adj[(i, j)] = e
                if ns is None:
                    stats['auto'] += 1; continue
                if child is None or child == 'auto':
                    return False, 'adj child not killed automatically', stats
                stack.append((ns, child))
            continue
        return False, 'unknown node', stats
    return True, 'tree ok', stats


def check_farkas(ctx, y, st=None):
    """y: {"p:u,v": int} multipliers for the equations  sum_{c contains u and v} x_c = M_uv - (covered by chosen
    columns)  over inner pairs u <= v (u == v: vertex degree row, M_uu = k-4), with 0 <= x_c <= 1 for every universe
    column not chosen and not in conflict with the chosen ones.  Infeasible if y.m < sum_c min(0, y.a_c)."""
    yy = {}
    for kk, vv in y.items():
        u, v = sorted(int(t) for t in kk.split(':')[1].split(','))
        yy[(u, v)] = yy.get((u, v), 0) + int(vv)
    chosen = [ctx.univ[c] for c in st.cols] if st is not None else []
    rhs = 0
    for (u, v), w in yy.items():
        cov = sum(1 for c in chosen if u in c and v in c)
        rhs += w * (ctx.M[u][v] - cov)
    tot = 0
    for ci, c in enumerate(ctx.univ):
        if st is not None and (ci in st.cols or st.conflict(ci)): continue
        s = 0
        for t1 in range(6):
            for t2 in range(t1, 6):
                s += yy.get((c[t1], c[t2]), 0)
        if s < 0: tot += s
    return rhs < tot


def check_unsat_cert(L, k, cert):
    t = cert.get('type')
    P = params(k)
    if t == 'layer_psd':
        Ac = closure_adj(L, k)
        X = gram(Ac, P[cert['X']])
        b = [int(x) for x in cert['b']]
        return quad(X, b) < 0, 'layer_psd'
    if k != 14: return False, 'universe-based certificates only for k=14'
    ctx = Ctx(L, k)
    if t == 'count':
        u, v = sorted(int(x) for x in cert['pair'])
        have = sum(1 for c in ctx.univ if u in c and v in c)
        return have < ctx.M[u][v], 'count %d < %d' % (have, ctx.M[u][v])
    if t == 'farkas':
        return check_farkas(ctx, cert['y']), 'farkas'
    if t == 'tree':
        ok, msg, stats = check_tree(ctx, cert['root'])
        return ok, '%s %s' % (msg, stats)
    return False, 'unknown certificate type'


def check_result(L, k, R, fixed=None, strict=True):
    st = R.get('status', 'UNKNOWN')
    if st in ('SAT1', 'SAT'):
        ok, msgs = check_stage1(L, k, R['B'], strict=strict, fixed=fixed)
        if not ok: return 'INVALID', msgs
        if st == 'SAT':
            ok2, m2 = check_full(L, k, R['B'], R.get('W', []))
            return ('SAT_VERIFIED' if ok2 else 'INVALID'), msgs + m2
        return 'SAT1_VERIFIED', msgs
    if st in ('UNSAT', 'UNSAT1'):
        cert = R.get('certificate')
        if not cert: return st + '_UNVERIFIED', ['no certificate']
        ok, msg = check_unsat_cert(L, k, cert)
        return (st + '_VERIFIED' if ok else st + '_CERT_INVALID'), [msg]
    return 'UNKNOWN', []


def main():
    if len(sys.argv) < 3: raise SystemExit(__doc__ if __doc__ else 'usage: see harness/README.md')
    mode = sys.argv[1]
    L = load_layer(sys.argv[2]); k = int(L.get('k', 14))
    if mode == 'layer':
        print(json.dumps(layer_info(L, k)))
        return
    R = json.load(open(sys.argv[3]))
    fixed = L.get('fixed_columns')
    if '--fixed' in sys.argv:
        fixed = json.load(open(sys.argv[sys.argv.index('--fixed') + 1]))['fixed_columns']
    verdict, msgs = check_result(L, k, R, fixed=fixed, strict='--loose' not in sys.argv)
    print(json.dumps(dict(verdict=verdict, messages=msgs)))
    if verdict == 'SAT_VERIFIED' and k == 14:
        open(os.path.join(os.path.dirname(HERE), 'STOP'), 'w').write('FULL COMPLETION FOUND: %s\n' % sys.argv[3])


if __name__ == '__main__':
    main()
````
<!-- END-FILE -->

### `code/exhaustive_harness/make_bench.py`

<!-- BEGIN-FILE path="code/exhaustive_harness/make_bench.py" sha256="1bc0d5a177f73e3e16e694096babac13b92393e9665f2230b6c0bbfe14659307" -->
````python
# Seeded sampler for the frozen benchmark (run once; output harness/bench.json).
# 20 plain uniform labelled layers, 4 with q >= 4, 3 with d >= 1, 3 with S disconnected (no prism components).
# Every layer passes the exact quota rule M >= 0.  Uniform labelled: a, b, c uniform fixed-point-free involutions,
# s uniform; the conditioned classes use the constructions below (seeded, recorded).
import json, random, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from layerlib import layer_info

SEED = 20261223
K = 14
N = 12


def inv_on(rng, idx):
    idx = list(idx); rng.shuffle(idx); a = {}
    for i in range(0, len(idx), 2):
        a[idx[i]] = idx[i + 1]; a[idx[i + 1]] = idx[i]
    return a


def perm_on(rng, idx):
    idx = list(idx); im = idx[:]; rng.shuffle(im)
    return dict(zip(idx, im))


def tolist(dct):
    return [dct[i] for i in range(N)]


def plain(rng):
    I = range(N)
    return dict(a=tolist(inv_on(rng, I)), b=tolist(inv_on(rng, I)), c=tolist(inv_on(rng, I)), s=tolist(perm_on(rng, I)))


def prism(rng):
    i, j = rng.sample(range(N), 2)
    rest = [x for x in range(N) if x not in (i, j)]
    a, b, c, s = (inv_on(rng, rest), inv_on(rng, rest), inv_on(rng, rest), perm_on(rng, rest))
    for p in (a, b, c):
        p[i] = j; p[j] = i
    s[i] = i; s[j] = j
    return dict(a=tolist(a), b=tolist(b), c=tolist(c), s=tolist(s))


def split(rng):
    size = rng.choice([4, 6])
    X = rng.sample(range(N), size); Y = [x for x in range(N) if x not in X]
    out = {}
    for key, f in (('a', inv_on), ('b', inv_on), ('c', inv_on), ('s', perm_on)):
        d = f(rng, X); d.update(f(rng, Y)); out[key] = tolist(d)
    return out


def main():
    rng = random.Random(SEED)
    bench = []; tries = {}
    def take(cat, gen, cond, count, budget):
        got = 0; t = 0
        while got < count and t < budget:
            t += 1
            L = gen(rng)
            info = layer_info(L, K)
            if not info['valid'] or not cond(info): continue
            got += 1
            name = '%s%02d' % (cat, got)
            bench.append(dict(name=name, category=cat, k=K, a=L['a'], b=L['b'], c=L['c'], s=L['s'],
                              q=info['q'], d=info['d'], comp_sizes=info['comp_sizes'],
                              rook_flag=bool(info['rook_tips'] or info['rook_doubles'])))
        tries[cat] = dict(wanted=count, found=got, draws=t)
    take('r', plain, lambda i: True, 20, 10 ** 6)
    take('q', plain, lambda i: i['q'] >= 4, 4, 10 ** 6)
    take('d', prism, lambda i: i['d'] >= 1, 3, 10 ** 6)
    take('x', split, lambda i: len(i['comp_sizes']) >= 2 and i['d'] == 0, 3, 10 ** 6)
    out = dict(seed=SEED, k=K, sampler='harness/make_bench.py', tries=tries, layers=bench)
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bench.json'), 'w'), indent=1)
    print(json.dumps(tries))
    for L in bench: print(L['name'], 'q', L['q'], 'd', L['d'], L['comp_sizes'], 'rook' if L['rook_flag'] else '')


if __name__ == '__main__':
    main()
````
<!-- END-FILE -->

### `code/exhaustive_harness/make_pc.py`

<!-- BEGIN-FILE path="code/exhaustive_harness/make_pc.py" sha256="4995d94a93cbd7719fb6034f7c9590d6fe7a3642c84486c399e36c35a200c3e3" -->
````python
# Build positive-control instances from known srg(243,22,1,2) graphs (run once; output harness/pc/).
# For each graph: a seeded root triangle among those with minimum q (least degenerate), the layer (a,b,c,s) with n = 20, the true B and W, and for each level
# `free` in LEVELS a layer file with all but `free` true columns given as fixed_columns (plus fixed_W among them).
import json, os, sys, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from layerlib import closure_adj, layer_info

SEED = 243
SRC = 'repos/amazing-source-srg/results/srg243_family'
GRAPHS = ['twin243', 'gamma3_aut864', 'gamma4_aut3888']
LEVELS = [12, 24, 60]
HERE = os.path.dirname(os.path.abspath(__file__))


def load(p):
    E = [tuple(map(int, l.split()[:2])) for l in open(p) if l.strip() and l[0] != '#']
    m = min(min(e) for e in E); n = max(max(e) for e in E) - m + 1
    N = [set() for _ in range(n)]
    for a, b in E: N[a - m].add(b - m); N[b - m].add(a - m)
    return N


def extract(N, T):
    A, B, C = T
    k = len(N[0]); n = k - 2
    VA = sorted(N[A] - {B, C}); VB = sorted(N[B] - {A, C}); VC = sorted(N[C] - {A, B})
    one = lambda x, S: [y for y in N[x] if y in S]
    sB, sC = set(VB), set(VC)
    bmap = [one(x, sB)[0] for x in VA]; cmap = [one(x, sC)[0] for x in VA]
    ib = {x: i for i, x in enumerate(bmap)}; ic = {x: i for i, x in enumerate(cmap)}; ia = {x: i for i, x in enumerate(VA)}
    a = [ia[one(x, set(VA))[0]] for x in VA]
    b = [ib[one(x, sB)[0]] for x in bmap]
    c = [ic[one(x, sC)[0]] for x in cmap]
    s = [ic[one(x, sC)[0]] for x in bmap]
    inner = VA + bmap + cmap                       # inner id u -> graph vertex
    gid = {x: u for u, x in enumerate(inner)}
    outer = [x for x in range(len(N)) if x not in T and x not in gid]
    cols = [sorted(gid[y] for y in N[x] if y in gid) for x in outer]
    oid = {x: j for j, x in enumerate(outer)}
    W = sorted((oid[x], oid[y]) for x in outer for y in N[x] if y in oid and oid[x] < oid[y])
    L = dict(k=k, a=a, b=b, c=c, s=s)
    # verify the closure relabelling
    Ac = closure_adj(L, k)
    order = [A, B, C] + inner
    for i, x in enumerate(order):
        for j, y in enumerate(order):
            assert Ac[i][j] == int(y in N[x]), 'relabel mismatch'
    return L, cols, W


def main():
    rng = random.Random(SEED)
    os.makedirs(os.path.join(HERE, 'pc'), exist_ok=True)
    index = []
    for gname in GRAPHS:
        N = load(os.path.join(SRC, gname + '.edges'))
        tri = [(x, y, z) for x in range(len(N)) for y in N[x] if y > x for z in N[x] & N[y] if z > y]
        qs = {t: layer_info(extract(N, t)[0], 22)['q'] for t in tri}
        qmin = min(qs.values())
        T = rng.choice([t for t in tri if qs[t] == qmin])   # least degenerate root type
        L, cols, W = extract(N, T)
        info = layer_info(L, 22)
        json.dump(dict(graph=gname, root=T, layer=L, B=cols, W=W, info=info),
                  open(os.path.join(HERE, 'pc', 'truth_%s.json' % gname), 'w'))
        perm = list(range(len(cols))); rng.shuffle(perm)
        for free in LEVELS:
            keep = sorted(perm[free:])
            pos = {j: t for t, j in enumerate(keep)}
            fW = [(pos[i], pos[j]) for i, j in W if i in pos and j in pos]
            inst = dict(L, name='%s_f%d' % (gname, free), fixed_columns=[cols[j] for j in keep], fixed_W=fW, free=free)
            fn = 'pc_%s_f%d.json' % (gname, free)
            json.dump(inst, open(os.path.join(HERE, 'pc', fn), 'w'))
            index.append(dict(file=fn, graph=gname, free=free, required=free <= 24))
        print(gname, 'root', T, 'q', info['q'], 'd', info['d'], 'comps', info['comp_sizes'], 'outer', len(cols), 'W edges', len(W))
    json.dump(dict(seed=SEED, instances=index), open(os.path.join(HERE, 'pc', 'index.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
````
<!-- END-FILE -->

### `code/exhaustive_harness/positive_control.py`

<!-- BEGIN-FILE path="code/exhaustive_harness/positive_control.py" sha256="1424d9f7314ac08d33adc8ffaa2256589ddfbb7f00f847ad19fed1580eddb36a" -->
````python
#!/usr/bin/env python3
# Positive control: a solver, parametrised by k, must complete srg(243,22,1,2) layers given part of the true B.
#   positive_control.py --cmd "<template with {layer} {out} {cap}>" --out DIR [--cap 60] [--levels 12,24] [--procs 3]
# Each instance file is a layer JSON (k = 22) with "fixed_columns" (true columns that must appear in the answer)
# and "fixed_W" (true adjacency among them, usable by full-completion solvers).  A SAT1 answer passes if it is a valid
# stage-1 B (strict column tests) containing every fixed column; a SAT answer must also be a full srg(243,22,1,2).
# PASS = every required instance (levels <= 24 by default) verified.  A variant that fails scores 0.
import os, sys, json, argparse, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from runner import run_jobs, read_result
from check import check_result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--cmd', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--cap', type=float, default=60); ap.add_argument('--levels', default='12,24')
    ap.add_argument('--procs', type=int, default=3)
    a = ap.parse_args()
    assert a.cap <= 60 and a.procs <= 3
    levels = [int(x) for x in a.levels.split(',')]
    idx = json.load(open(os.path.join(HERE, 'pc', 'index.json')))['instances']
    os.makedirs(a.out, exist_ok=True); out = os.path.abspath(a.out)
    jobs = []
    for it in idx:
        if it['free'] not in levels: continue
        nm = it['file'][:-5]
        lp = os.path.join(out, nm + '.layer.json')
        shutil.copy(os.path.join(HERE, 'pc', it['file']), lp)
        jobs.append((nm, lp, os.path.join(out, nm + '.result.json'), os.path.join(out, nm + '.log')))
    res = run_jobs(jobs, a.cmd, a.cap, a.procs, pidfile=os.path.join(out, 'pids.txt'))
    ok_all = True; rows = []
    for nm, lp, op, _ in jobs:
        L = json.load(open(lp))
        R = read_result(op)
        verdict, msgs = check_result(L, 22, R, fixed=L['fixed_columns'])
        good = verdict in ('SAT1_VERIFIED', 'SAT_VERIFIED')
        required = L['free'] <= 24
        if required and not good: ok_all = False
        rows.append(dict(name=nm, verdict=verdict, required=required, messages=msgs, **res.get(nm, {})))
        print('%-28s %-16s req=%d cpu %.1f %s' % (nm, verdict, required, res.get(nm, {}).get('cpu_s', 0), '; '.join(msgs)[:100]))
    json.dump(dict(cmd=a.cmd, levels=levels, passed=ok_all, rows=rows), open(os.path.join(out, 'pc_summary.json'), 'w'), indent=1)
    print('POSITIVE_CONTROL', 'PASS' if ok_all else 'FAIL')


if __name__ == '__main__':
    main()
````
<!-- END-FILE -->

### `code/exhaustive_harness/run_bench.py`

<!-- BEGIN-FILE path="code/exhaustive_harness/run_bench.py" sha256="56c43264d723a4be562e52b15e58cb1f0fb72b0564d93f241750de17bb47f896" -->
````python
#!/usr/bin/env python3
# Evaluate a solver on benchmark layers.  Usage:
#   run_bench.py --cmd "<template with {layer} {out} {cap}>" --layers r01,r02|all --out DIR [--cap 60] [--procs 3]
#                [--engine NAME] [--no-check-unsat]
# Writes DIR/<name>.layer.json, <name>.result.json, <name>.log, DIR/summary.json and prints a one-line score.
import os, sys, json, argparse, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from runner import run_jobs, read_result
from check import check_result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--cmd', required=True); ap.add_argument('--layers', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--cap', type=float, default=60); ap.add_argument('--procs', type=int, default=3)
    ap.add_argument('--engine', default='')
    a = ap.parse_args()
    assert a.cap <= 60 and a.procs <= 3, 'rules: per-layer CPU cap <= 60 s, <= 3 processes'
    bench = json.load(open(os.path.join(HERE, 'bench.json')))['layers']
    names = [L['name'] for L in bench] if a.layers == 'all' else a.layers.split(',')
    byname = {L['name']: L for L in bench}
    os.makedirs(a.out, exist_ok=True)
    out = os.path.abspath(a.out)
    jobs = []
    for nm in names:
        lp = os.path.join(out, nm + '.layer.json')
        json.dump(byname[nm], open(lp, 'w'))
        jobs.append((nm, lp, os.path.join(out, nm + '.result.json'), os.path.join(out, nm + '.log')))
    t0 = time.time()
    res = run_jobs(jobs, a.cmd, a.cap, a.procs, pidfile=os.path.join(out, 'pids.txt'))
    rows = []
    tot = dict(decided_verified=0, unsat_unverified=0, unsat_stage1_basis=0, sat1_verified=0, invalid=0, unknown=0, cpu_s=0.0)
    for nm in names:
        R = read_result(os.path.join(out, nm + '.result.json'))
        L = byname[nm]
        verdict, msgs = check_result(L, 14, R)
        r = dict(name=nm, claimed=R.get('status', 'UNKNOWN'), verdict=verdict, messages=msgs, basis=R.get('basis', ''),
                 engine=R.get('engine', a.engine), stats=R.get('stats', {}), **res.get(nm, {}))
        rows.append(r)
        tot['cpu_s'] += r.get('cpu_s', 0)
        if verdict.startswith('UNSAT') and (r['claimed'] == 'UNSAT1' or r['basis'] == 'stage1'): tot['unsat_stage1_basis'] += 1
        if verdict in ('SAT_VERIFIED', 'UNSAT_VERIFIED', 'UNSAT1_VERIFIED'): tot['decided_verified'] += 1
        elif verdict.startswith('UNSAT'): tot['unsat_unverified'] += 1
        elif verdict == 'SAT1_VERIFIED': tot['sat1_verified'] += 1
        elif verdict == 'INVALID': tot['invalid'] += 1
        else: tot['unknown'] += 1
        if verdict == 'SAT_VERIFIED':
            open(os.path.join(os.path.dirname(HERE), 'STOP'), 'w').write('FULL COMPLETION FOUND: %s\n' % nm)
    tot['cpu_s'] = round(tot['cpu_s'], 1); tot['wall_s'] = round(time.time() - t0, 1)
    json.dump(dict(cmd=a.cmd, cap=a.cap, layers=names, totals=tot, rows=rows), open(os.path.join(out, 'summary.json'), 'w'), indent=1)
    for r in rows:
        print('%-4s %-8s %-22s cpu %6.1f  %s' % (r['name'], r['claimed'], r['verdict'], r.get('cpu_s', 0), json.dumps(r['stats'])[:150]))
    print('SCORE', json.dumps(tot))


if __name__ == '__main__':
    main()
````
<!-- END-FILE -->

### `code/exhaustive_harness/runner.py`

<!-- BEGIN-FILE path="code/exhaustive_harness/runner.py" sha256="b01f70ed9a8538685f3394e0059d37256c21c8c0c89097f8a15b94225eba602b" -->
````python
# Shared launcher: runs solver commands through memcap with a CPU cap, at most `procs` at once, and checks results.
import os, sys, json, time, shlex, subprocess, resource, signal
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
MEMCAP = '<memcap.sh>'
PY = 'python3'


def launch(cmd_template, layer_path, out_path, cap, log_path, mem_gb=2):
    cmd = cmd_template.format(layer=layer_path, out=out_path, cap=cap)
    argv = [MEMCAP, str(mem_gb), '--'] + shlex.split(cmd)
    def pre():
        os.setsid()
        resource.setrlimit(resource.RLIMIT_CPU, (int(cap) + 10, int(cap) + 15))
    log = open(log_path, 'w')
    p = subprocess.Popen(argv, stdout=log, stderr=subprocess.STDOUT, preexec_fn=pre)
    return p, log


def run_jobs(jobs, cmd_template, cap, procs=3, mem_gb=2, pidfile=None):
    """jobs: list of (name, layer_path, out_path, log_path).  Returns {name: dict(cpu_s, wall_s, rc)}."""
    pending = list(jobs); running = {}; res = {}
    wall_cap = max(3 * cap, cap + 60)
    while pending or running:
        while pending and len(running) < procs:
            name, lp, op, logp = pending.pop(0)
            if os.path.exists(op): os.remove(op)
            p, log = launch(cmd_template, lp, op, cap, logp, mem_gb)
            running[p.pid] = (name, p, log, time.time())
            if pidfile: open(pidfile, 'a').write('%d %s\n' % (p.pid, name))
        try:
            pid, status, ru = os.wait4(-1, os.WNOHANG)
        except ChildProcessError:
            pid = 0
        if pid and pid in running:
            name, p, log, t0 = running.pop(pid)
            p.returncode = os.waitstatus_to_exitcode(status)
            log.close()
            res[name] = dict(cpu_s=round(ru.ru_utime + ru.ru_stime, 2), wall_s=round(time.time() - t0, 2), rc=p.returncode)
            continue
        now = time.time()
        for pid_, (name, p, log, t0) in list(running.items()):
            if now - t0 > wall_cap:
                try: os.killpg(pid_, signal.SIGKILL)
                except ProcessLookupError: pass
        time.sleep(0.05)
    return res


def read_result(path):
    try:
        return json.load(open(path))
    except Exception:
        return dict(status='UNKNOWN', error='no or unreadable result file')
````
<!-- END-FILE -->

### `code/exhaustive_harness/crossval.py`

<!-- BEGIN-FILE path="code/exhaustive_harness/crossval.py" sha256="63cf5ca8e63e850790d84175334761c8871ce0bb026b4d4f996b7d310b76a3bd" -->
````python
#!/usr/bin/env python3
# decided_crossval: layers where two run directories (from different lines / engines) both claim UNSAT and neither
# result was certificate-verified.  Usage: crossval.py DIR1 DIR2 [DIR3 ...]
import sys, json, os, itertools


def load(d):
    s = json.load(open(os.path.join(d, 'summary.json')))
    return {r['name']: r for r in s['rows']}


def main():
    runs = [(d, load(d)) for d in sys.argv[1:]]
    cross = {}
    for (d1, r1), (d2, r2) in itertools.combinations(runs, 2):
        for nm in set(r1) & set(r2):
            a, b = r1[nm], r2[nm]
            if a['verdict'].startswith('UNSAT') and b['verdict'].startswith('UNSAT') and a['engine'] != b['engine'] \
                    and a['engine'] and b['engine'] and not a['verdict'].endswith('_VERIFIED') and not b['verdict'].endswith('_VERIFIED'):
                cross.setdefault(nm, []).append((a['engine'], b['engine']))
            if (a['verdict'].startswith('UNSAT') and b['verdict'].startswith('SAT')) or (b['verdict'].startswith('UNSAT') and a['verdict'].startswith('SAT')):
                print('CONFLICT on', nm, d1, a['verdict'], d2, b['verdict'])
    print(json.dumps(dict(decided_crossval=len(cross), layers=cross)))


if __name__ == '__main__':
    main()
````
<!-- END-FILE -->

## IV.6 Decider loop: shared front end and the final "extend" solver with the F7 rank cap

### `code/exhaustive_lines/common/lay.py`

<!-- BEGIN-FILE path="code/exhaustive_lines/common/lay.py" sha256="b51ac1b691552420689feb1757fec4d9f0fbb37aec3fca8d0bc4dd94dc700e1f" -->
````python
# Shared solver front end: read a layer JSON, build S, M, the candidate columns (a SUPERSET of the exact universe:
# float Schur tests keep borderline columns), honouring fixed_columns (positive control).  Any k.
import json, time, itertools, sys, os
import numpy as np


def read_layer(path):
    L = json.load(open(path))
    k = int(L.get('k', 14)); n = k - 2
    a, b, c, s = L['a'], L['b'], L['c'], L['s']
    m = 3 * n
    S = np.zeros((m, m), np.int64)
    for i in range(n):
        for x, y in ((i, a[i]), (n + i, n + b[i]), (2 * n + i, 2 * n + c[i]), (i, n + i), (i, 2 * n + i), (n + i, 2 * n + s[i])):
            S[x, y] = S[y, x] = 1
    lab = np.repeat([0, 1, 2], n)
    same = (lab[:, None] == lab[None, :]).astype(np.int64)
    M = 2 - S - same - S @ S
    np.fill_diagonal(M, k - 4)
    fixed = [tuple(sorted(x)) for x in L.get('fixed_columns', [])]
    return dict(L=L, k=k, n=n, m=m, S=S, M=M, lab=lab, fixed=fixed, fixed_W=L.get('fixed_W', []))


def params(k):
    v = 1 + k + k * (k - 2) // 2
    sq = int(round((1 + 4 * (k - 2)) ** 0.5)); r, s = (-1 + sq) // 2, (-1 - sq) // 2
    g_ = (k + r * (v - 1)) // (r - s); f_ = v - 1 - g_
    from math import gcd
    def sc(al, be, ga):
        h = gcd(gcd(abs(al), abs(be)), abs(ga)); return (al // h, be // h, ga // h)
    return dict(v=v, r=r, s=s, rankG=g_, rankH=f_, G=sc(v * r, -v, k - r), H=sc(-v * s, v, -(k - s)))


def closure(D):
    n, m, S = D['n'], D['m'], D['S']
    A = np.zeros((m + 3, m + 3), np.int64)
    A[3:, 3:] = S
    for g in range(3):
        for h in range(3):
            if g != h: A[g, h] = 1
        A[g, 3 + g * n: 3 + g * n + n] = 1; A[3 + g * n: 3 + g * n + n, g] = 1
    return A


class FSchur:
    """float Schur data of X_L: rho(col) and cross terms; pinv on the range."""
    def __init__(self, Acl, coef):
        al, be, ga = coef
        self.coef = coef
        mm = len(Acl)
        X = al * np.eye(mm) + be * Acl + ga
        w, V = np.linalg.eigh(X)
        self.minev = w.min()
        keep = w > 1e-8
        self.rank = int(keep.sum())
        self.Qp = (V[:, keep] / w[keep]) @ V[:, keep].T
        self.Kp = V[:, ~keep]                      # kernel basis (float)
        self.X = X

    def vecs(self, ind):
        """ind: (N, 3+m) 0/1 indicator on the closure; returns x vectors."""
        al, be, ga = self.coef
        return ga + be * ind

    def rho(self, ind):
        al, be, ga = self.coef
        x = self.vecs(ind)
        return (al + ga) - np.einsum('ij,jk,ik->i', x, self.Qp, x), np.abs(x @ self.Kp).max(1) if self.Kp.shape[1] else np.zeros(len(x))


def candidates(D, schur=True, tol=1e-7, verbose=False):
    """Returns dict with cols (N,6) int array (sorted inner ids, 2 per branch, pair order A,B,C), pair index arrays,
    free pairs per branch, residual R = M - fixed coverage, and float rho for G and H."""
    t0 = time.time()
    n, m, S, M, k = D['n'], D['m'], D['S'], D['M'], D['k']
    R = M.copy()
    usedpair = set()
    for c in D['fixed']:
        for x in c:
            for y in c: R[x, y] -= 1
        cc = sorted(c)
        for g in range(3):
            usedpair.add(tuple(x for x in cc if x // n == g))
    pairs = []
    for g in range(3):
        P = [(u, v) for u in range(g * n, g * n + n) for v in range(u + 1, g * n + n) if not S[u, v] and (u, v) not in usedpair]
        pairs.append(np.array(P, np.int64).reshape(-1, 2))
    def ok(P1, P2):
        o = np.ones((len(P1), len(P2)), bool)
        for i in range(2):
            for j in range(2):
                o &= R[P1[:, i][:, None], P2[:, j][None, :]] >= 1
        return o
    oAB, oAC, oBC = ok(pairs[0], pairs[1]), ok(pairs[0], pairs[2]), ok(pairs[1], pairs[2])
    trip = []
    for i in range(len(pairs[0])):
        J = np.nonzero(oAB[i])[0]
        if not len(J): continue
        K = oAC[i][None, :] & oBC[J, :]
        jj, kk = np.nonzero(K)
        if len(jj): trip.append(np.stack([np.full(len(jj), i), J[jj], kk], 1))
    T = np.concatenate(trip) if trip else np.zeros((0, 3), np.int64)
    cols = np.concatenate([pairs[0][T[:, 0]], pairs[1][T[:, 1]], pairs[2][T[:, 2]]], 1)
    n0 = len(cols)
    # lambda/mu against inner vertices
    ind = np.zeros((len(cols), m), np.int8)
    np.put_along_axis(ind, cols, 1, axis=1)
    keep = np.ones(len(cols), bool)
    for lo in range(0, len(cols), 50000):
        blk = ind[lo:lo + 50000].astype(np.int32)
        cnt = blk @ S.astype(np.int32)
        keep[lo:lo + 50000] = ~((cnt > 2).any(1) | ((cnt > 1) & (blk == 1)).any(1))
    cols, T, ind = cols[keep], T[keep], ind[keep]
    n1 = len(cols)
    out = dict(cols=cols, T=T, pairs=pairs, R=R, n_raw=n0, n_lm=n1)
    if schur:
        Acl = closure(D); P = params(k)
        SG, SH = FSchur(Acl, P['G']), FSchur(Acl, P['H'])
        full = np.zeros((len(cols), m + 3)); full[:, 3:] = ind
        rg, kg = SG.rho(full); rh, kh = SH.rho(full)
        keep = (rg > -tol) & (rh > -tol) & (kg < 1e-6) & (kh < 1e-6)
        out.update(cols=cols[keep], T=T[keep], rhoG=rg[keep], rhoH=rh[keep], SG=SG, SH=SH, minevG=SG.minev, minevH=SH.minev)
        out['n_schur'] = int(keep.sum())
    out['gen_s'] = time.time() - t0
    if verbose: print('candidates raw %d lm %d schur %s %.1fs' % (n0, n1, out.get('n_schur'), out['gen_s']), file=sys.stderr)
    return out


def write_result(path, **kw):
    def conv(o):
        if isinstance(o, (np.integer,)): return int(o)
        if isinstance(o, np.ndarray): return o.tolist()
        raise TypeError(type(o))
    json.dump(kw, open(path, 'w'), default=conv)


def B_from(D, chosen_cols):
    """chosen_cols: iterable of 6-tuples for the free part; returns full column list (fixed first)."""
    return [list(c) for c in D['fixed']] + [sorted(int(x) for x in c) for c in chosen_cols]
````
<!-- END-FILE -->

### `code/exhaustive_lines/sprint_005_extend_f7cap/solve.py`

<!-- BEGIN-FILE path="code/exhaustive_lines/sprint_005_extend_f7cap/solve.py" sha256="f3fb947f0c3bca47811b3d4f192adb23b28b85558a985cfec0e4b06c33189d8a" -->
````python
# extend line, baseline: vertex-by-vertex outer extension with residual geometry (float, so UNSAT is never claimed).
# State = chosen outer vertices (columns) with ALL mutual adjacencies decided, residual coordinates for G and H in an
# incrementally built orthonormal basis (rank caps rankG - rank G_L and rankH - rank H_L, i.e. 8 and 18 for k = 14).
# Branch: uncovered within pair with fewest live columns (live = stage-1 compatible and passing the 2-vertex test
# against every chosen vertex).  Child = (column, adjacency vector) from rigid placement: forced adjacencies give
# linear equations for the new residual; once they span, free adjacencies are read off <r, r_i>.
# Usage: solve.py LAYER OUT CAP
import sys, os, time, itertools
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'lines', 'common'))
from lay import read_layer, candidates, write_result, B_from, closure, params, FSchur
import numpy as np

TOL = 1e-6


PMOD = 7


def factor_modp(Q, p=PMOD):
    """Gaussian elimination of [Q | I] mod p.  Returns (T, piv, rank) with T Q = E in reduced row echelon form,
    E[i, piv[i]] = 1 for i < rank."""
    n_ = len(Q)
    Mx = np.concatenate([Q % p, np.eye(n_, dtype=np.int64)], 1)
    piv = []; r = 0
    inv = [0] + [pow(i, p - 2, p) for i in range(1, p)]
    for c in range(n_):
        rows = np.nonzero(Mx[r:, c])[0]
        if not len(rows): continue
        i = r + rows[0]
        if i != r: Mx[[r, i]] = Mx[[i, r]]
        Mx[r] = (Mx[r] * inv[Mx[r, c]]) % p
        col = Mx[:, c].copy(); col[r] = 0
        nz = np.nonzero(col)[0]
        if len(nz): Mx[nz] = (Mx[nz] - np.outer(col[nz], Mx[r])) % p
        piv.append(c); r += 1
        if r == n_: break
    return Mx[:, n_:], piv, r


def rank_delta(fac, q, p=PMOD):
    """rank increase when bordering symmetric Q_U (factored) by row q and diagonal 0."""
    T, piv, r = fac
    v = (T @ q) % p
    if v[r:].any(): return 2
    z = np.zeros(len(q), np.int64); z[piv] = v[:r]
    return int((z @ q) % p != 0)


class Geo:
    def __init__(self, coef, Qp, ind, maxdim):
        al, be, ga = coef
        self.al, self.be, self.ga = al, be, ga
        self.X = ga + be * ind                       # (N, 3+m)
        self.QX = self.X @ Qp
        self.rho = (al + ga) - np.einsum('ij,ij->i', self.X, self.QX)
        self.maxdim = maxdim

    def t0(self, c, others):
        return self.ga - self.QX[others] @ self.X[c]


def main():
    lp, op, cap = sys.argv[1], sys.argv[2], float(sys.argv[3])
    PROBES = int(sys.argv[4]) if len(sys.argv) > 4 else 0
    RCAP = int(sys.argv[5]) if len(sys.argv) > 5 else 0      # F7 rank cap on Q = I + 2A - J (0 = off)
    D = read_layer(lp); C = candidates(D)
    n, m, k = D['n'], D['m'], D['k']
    P = params(k)
    cols = C['cols']
    fixed = D['fixed']
    allc = np.concatenate([np.array(fixed, np.int64).reshape(-1, 6), cols]) if fixed else cols
    NF = len(fixed); N = len(allc)
    ind = np.zeros((N, m + 3));
    for j in range(N): ind[j, 3 + allc[j]] = 1
    Acl = closure(D)
    SG, SH = C['SG'], C['SH']
    dG = P['rankG'] - SG.rank; dH = P['rankH'] - SH.rank
    gG = Geo(P['G'], SG.Qp, ind, dG); gH = Geo(P['H'], SH.Qp, ind, dH)
    inner = ind[:, 3:].astype(np.int64)
    S = D['S']
    pairid = np.zeros((N, 3), np.int64)
    pindex = {}
    for g in range(3):          # every within-branch non-mate pair is an item, even with no candidate
        for u in range(g * n, g * n + n):
            for v in range(u + 1, g * n + n):
                if not S[u, v]: pindex[(u, v)] = len(pindex)
    for g in range(3):
        for j in range(N):
            key = (int(allc[j, 2 * g]), int(allc[j, 2 * g + 1]))
            if key not in pindex: pindex[key] = len(pindex)
            pairid[j, g] = pindex[key]
    npair = len(pindex)
    crossidx = {}
    cross = np.zeros((N, 12), np.int64)
    for j in range(N):
        t = 0
        for a_ in range(6):
            for b_ in range(a_ + 1, 6):
                x, y = int(allc[j, a_]), int(allc[j, b_])
                if x // n != y // n:
                    cross[j, t] = crossidx.setdefault((x, y), len(crossidx)); t += 1
    need = np.zeros(len(crossidx), np.int64)
    for (x, y), i in crossidx.items(): need[i] = D['M'][x, y]
    t_start = time.process_time()
    budget = cap - t_start - 2
    stats = dict(ncand=len(cols), nodes=0, placements=0, maxdepth=0, dG=dG, dH=dH)

    # ---- state
    chosen = []; adj = np.zeros((0, 0), np.int8)
    VG = np.zeros((0, 0)); VH = np.zeros((0, 0))
    covered = np.zeros(npair, bool); have = np.zeros(len(crossidx), np.int64)
    live = np.ones(N, bool); live[:NF] = False
    tripused = set()
    Acl_ = closure(D)
    QL = (2 * Acl_ - 1) % PMOD; np.fill_diagonal(QL, 0)
    f7 = dict(Q=QL.astype(np.int64), fac=factor_modp(QL.astype(np.int64)))
    f7['rank'] = f7['fac'][2]; stats['rankF7_L'] = f7['rank']; stats['rcap'] = RCAP
    def qrow(c, e):
        lv = np.full(m + 3, PMOD - 1, np.int64); lv[3 + allc[c]] = 1          # Q to L: adjacent 1, else -1
        ov = np.where(np.asarray(e) == 1, 1, PMOD - 1).astype(np.int64)
        return np.concatenate([lv, ov])

    def pair_allowed(c, others):
        """allowed adjacency (2 bools) of candidate c against chosen list others."""
        sh = inner[others] @ inner[c]
        res = []
        for e in (0, 1):
            ok = sh <= (1 if e else 2)
            for g in (gG, gH):
                t = g.t0(c, others) + g.be * e
                ok &= t * t <= g.rho[others] * g.rho[c] + TOL
            res.append(ok)
        return res

    def place(c):
        """all consistent adjacency vectors for candidate c against current chosen set, with new coordinates."""
        k_ = len(chosen)
        if k_ == 0:
            out = []
            rg = np.sqrt(max(gG.rho[c], 0)); rh = np.sqrt(max(gH.rho[c], 0))
            if (rg > TOL) > dG or (rh > TOL) > dH: return []
            return [(np.zeros(0, np.int8), np.array([rg]) if rg > TOL else np.zeros(0), np.array([rh]) if rh > TOL else np.zeros(0))]
        ok0, ok1 = pair_allowed(c, chosen)
        if not (ok0 | ok1).all(): return []
        t0G = gG.t0(c, chosen); t0H = gH.t0(c, chosen)
        results = []
        geos = ((gG, VG, t0G), (gH, VH, t0H))
        def cond(F, e):
            """min-norm residuals from decided equations; returns (ok, list of (center, radius) arrays, r list)."""
            Fi = np.nonzero(F)[0]
            out = []
            for g, V, t0 in geos:
                d = V.shape[1]
                if d == 0:
                    if len(Fi) and np.abs(t0[Fi] + g.be * e[Fi]).max() > 1e-5: return None
                    out.append((np.zeros(len(F)), np.zeros(len(F)), np.zeros(0), g.rho[c])); continue
                if len(Fi):
                    A = V[Fi]; b = t0[Fi] + g.be * e[Fi]
                    U, sv, Vt = np.linalg.svd(A, full_matrices=False)
                    rk = int((sv > 1e-7 * max(1.0, sv[0])).sum())
                    Ur, Vr = U[:, :rk], Vt[:rk]
                    r = Vr.T @ ((Ur.T @ b) / sv[:rk])
                    if np.abs(A @ r - b).max() > 1e-5: return None
                    perp = V - (V @ Vr.T) @ Vr
                else:
                    r = np.zeros(d); perp = V
                rem = g.rho[c] - r @ r
                if rem < -1e-5: return None
                rad = np.sqrt((perp * perp).sum(1)) * np.sqrt(max(rem, 0.0))
                out.append((V @ r, rad, r, rem))
            return out
        def solve(F, e):
            stats['place_calls'] = stats.get('place_calls', 0) + 1
            while True:
                cd = cond(F, e)
                if cd is None: return
                free = np.nonzero(~F)[0]
                if not len(free): break
                feas = np.ones((len(free), 2), bool)
                for (g, V, t0), (cen, rad, r, rem) in zip(geos, cd):
                    for ee in (0, 1):
                        feas[:, ee] &= np.abs(t0[free] + g.be * ee - cen[free]) <= rad[free] + 1e-5
                feas[:, 0] &= ok0[free]; feas[:, 1] &= ok1[free]
                nf = feas.sum(1)
                if (nf == 0).any(): return
                one = nf == 1
                if one.any():
                    idx = free[one]; F[idx] = True; e[idx] = np.where(feas[one, 1], 1, 0)
                    continue
                i = free[int(np.argmax(cd[0][1][free]))]
                for ee in (0, 1):
                    e2 = e.copy(); e2[i] = ee; F2 = F.copy(); F2[i] = True
                    solve(F2, e2)
                return
            e2 = e
            (cenG, radG, r, extra), (cenH, radH, rH, exH) = cd
            newG = np.concatenate([r, [np.sqrt(extra)]]) if extra > 1e-5 else r
            if len(newG) > dG: return
            newH = np.concatenate([rH, [np.sqrt(exH)]]) if exH > 1e-5 else rH
            if len(newH) > dH: return
            # combinatorial: degrees and lambda/mu
            deg = adj.sum(1) + e2
            if e2.sum() > 8 + (k - 14) or (deg > k - 6).any(): return
            nbr = np.nonzero(e2)[0]
            # outer pairs: common nbrs (inner shared + outer common)
            sh = inner[chosen] @ inner[c]
            com = sh + adj[:, nbr].sum(1)
            if (com > np.where(e2 == 1, 1, 2)).any(): return
            # inner x vs new vertex: |N_S(x) cap c| + #{outer nbrs containing x}
            cx = S @ inner[c] + inner[[chosen[i] for i in nbr]].sum(0) if len(nbr) else S @ inner[c]
            if (cx > np.where(inner[c] == 1, 1, 2)).any(): return
            # inner x vs chosen vertex i that becomes adjacent to c: add inner[c] to its count
            for i in nbr:
                ci = chosen[i]
                cnt = S @ inner[ci] + inner[[chosen[j] for j in np.nonzero(adj[i])[0]]].sum(0) + inner[c] if adj[i].any() else S @ inner[ci] + inner[c]
                if (cnt > np.where(inner[ci] == 1, 1, 2)).any(): return
            if RCAP:
                if f7['rank'] + rank_delta(f7['fac'], qrow(c, e2)) > RCAP:
                    stats['f7kills'] = stats.get('f7kills', 0) + 1; return
            results.append((e2.astype(np.int8), newG, newH))
        F0 = ok0 ^ ok1
        e0 = np.where(ok1 & ~ok0, 1, 0).astype(np.int64)
        solve(F0.copy(), e0)
        return results

    def push(c, e, newG, newH):
        nonlocal adj, VG, VH
        k_ = len(chosen)
        if RCAP:
            q = qrow(c, e); Qn = np.zeros((len(q) + 1, len(q) + 1), np.int64)
            Qn[:-1, :-1] = f7['Q']; Qn[-1, :-1] = q; Qn[:-1, -1] = q
            f7['Q'] = Qn; f7['fac'] = factor_modp(Qn); f7['rank'] = f7['fac'][2]
        chosen.append(c)
        A2 = np.zeros((k_ + 1, k_ + 1), np.int8); A2[:k_, :k_] = adj; A2[k_, :k_] = e; A2[:k_, k_] = e; adj = A2
        for name in ('G', 'H'):
            V = VG if name == 'G' else VH; new = newG if name == 'G' else newH
            if len(new) > V.shape[1]:
                V = np.hstack([V, np.zeros((V.shape[0], 1))])
            V = np.vstack([V, new.reshape(1, -1)]) if V.shape[1] else np.zeros((k_ + 1, 0))
            if name == 'G': VG = V
            else: VH = V

    def stage1_kill(c):
        """kill candidates in stage-1 conflict with newly chosen c; returns list of killed indices."""
        covered[pairid[c]] = True
        have[cross[c]] += 1
        sat = cross[c][have[cross[c]] >= need[cross[c]]]
        kill = live & (covered[pairid].any(1) | np.isin(cross, sat).any(1) | ((inner @ inner[c]) > 2))
        return kill

    # initial: fixed vertices with fixed adjacency
    if NF:
        FW = np.zeros((NF, NF), np.int8)
        for i, j in D['fixed_W']: FW[i, j] = FW[j, i] = 1
        for j in range(NF):
            # place with known adjacency: solve directly
            k_ = len(chosen)
            e = FW[j, :k_].astype(np.int64)
            out = []
            t0G = gG.t0(j, chosen) + gG.be * e if k_ else np.zeros(0)
            t0H = gH.t0(j, chosen) + gH.be * e if k_ else np.zeros(0)
            def coords(V, t, rho):
                if V.shape[1]:
                    r = np.linalg.lstsq(V, t, rcond=None)[0]
                else:
                    r = np.zeros(0)
                ex = rho - r @ r
                return np.concatenate([r, [np.sqrt(ex)]]) if ex > 1e-5 else r
            push(j, e.astype(np.int8), coords(VG, t0G, gG.rho[j]), coords(VH, t0H, gH.rho[j]))
            live &= ~stage1_kill(j)
        # pair test of all candidates against fixed vertices
        for c in np.nonzero(live)[0]:
            o0, o1 = pair_allowed(c, chosen)
            if not (o0 | o1).all(): live[c] = False

    found = [None]
    timed = [False]

    def dfs():
        nonlocal live, adj, VG, VH
        stats['nodes'] += 1
        stats['maxdepth'] = max(stats['maxdepth'], len(chosen) - NF)
        if time.process_time() - t_start > budget: timed[0] = True; return False
        if covered.all():
            found[0] = (list(chosen), adj.copy()); return True
        cnt = np.bincount(pairid[live].ravel(), minlength=npair)
        cnt = np.where(covered, 1 << 30, cnt)
        p = int(cnt.argmin())
        if cnt[p] == 0: return False
        cands = np.nonzero(live & (pairid == p).any(1))[0]
        for c in cands:
            if not live[c]: continue
            for e, newG, newH in place(c):
                stats['placements'] += 1
                snap = (live.copy(), covered.copy(), have.copy(), adj.copy(), VG.copy(), VH.copy())
                f7snap = dict(f7)
                push(c, e, newG, newH)
                live &= ~stage1_kill(c)
                # pair test vs new vertex for all live candidates
                L_ = np.nonzero(live)[0]
                if len(L_):
                    sh = inner[L_] @ inner[c]
                    okany = np.zeros(len(L_), bool)
                    for ee in (0, 1):
                        ok = sh <= (1 if ee else 2)
                        for g in (gG, gH):
                            t = (g.ga - g.QX[L_] @ g.X[c]) + g.be * ee
                            ok &= t * t <= g.rho[L_] * g.rho[c] + TOL
                        okany |= ok
                    live[L_[~okany]] = False
                if dfs(): return True
                chosen.pop()
                f7.clear(); f7.update(f7snap)
                live[:], covered[:], have[:] = snap[0], snap[1], snap[2]
                adj, VG, VH = snap[3], snap[4], snap[5]
                if timed[0]: return False
            live[c] = False          # c excluded for later siblings
        return False

    def after_push(c):
        nonlocal live
        live &= ~stage1_kill(c)
        L_ = np.nonzero(live)[0]
        if len(L_):
            sh = inner[L_] @ inner[c]
            okany = np.zeros(len(L_), bool)
            for ee in (0, 1):
                ok = sh <= (1 if ee else 2)
                for g in (gG, gH):
                    t = (g.ga - g.QX[L_] @ g.X[c]) + g.be * ee
                    ok &= t * t <= g.rho[L_] * g.rho[c] + TOL
                okany |= ok
            live[L_[~okany]] = False

    def probe_once(rng):
        """Knuth estimator path: children of a node = all placements of all live candidates of the MRV pair."""
        nonlocal live, adj, VG, VH
        snap = (live.copy(), covered.copy(), have.copy(), adj.copy(), VG.copy(), VH.copy(), list(chosen))
        f7snap = dict(f7)
        est, prod, depth, bfs = 1.0, 1.0, 0, []
        while True:
            if covered.all(): stats['probe_solution'] = True; break
            cnt = np.bincount(pairid[live].ravel(), minlength=npair)
            cnt = np.where(covered, 1 << 30, cnt)
            p = int(cnt.argmin())
            if cnt[p] == 0: break
            kids = []
            for c in np.nonzero(live & (pairid == p).any(1))[0]:
                for pl in place(c): kids.append((c, pl))
            bfs.append(len(kids))
            if not kids: break
            prod *= len(kids); est += prod
            c, (e, nG, nH) = kids[rng.randrange(len(kids))]
            push(c, e, nG, nH); after_push(c); depth += 1
        live[:], covered[:], have[:] = snap[0], snap[1], snap[2]
        adj, VG, VH = snap[3], snap[4], snap[5]
        chosen[:] = snap[6]
        f7.clear(); f7.update(f7snap)
        return est, depth, bfs

    if PROBES:
        import random, math
        rng = random.Random(1); ests = []; depths = []; allbf = []
        while len(ests) < PROBES and time.process_time() - t_start < budget:
            e_, d_, bf = probe_once(rng); ests.append(e_); depths.append(d_); allbf.append(bf)
        stats.update(probes=len(ests), mean_log10=round(sum(math.log10(x) for x in ests) / len(ests), 3),
                     log10_mean=round(math.log10(sum(ests) / len(ests)), 3), mean_depth=round(sum(depths) / len(depths), 2),
                     bf_first=allbf[0][:16], cpu=round(time.process_time(), 1))
        write_result(op, status='UNKNOWN', engine='extend', stats=stats)
        return
    snap0 = live.copy()
    r = dfs()
    stats['cpu'] = round(time.process_time(), 1)
    if found[0]:
        ch, A = found[0]
        B = [sorted(int(x) for x in allc[j]) for j in ch]
        W = [(i, j) for i in range(len(ch)) for j in range(i + 1, len(ch)) if A[i, j]]
        write_result(op, status='SAT', B=B, W=W, engine='extend', basis='full', stats=stats)
    else:
        stats['float_exhausted'] = not timed[0]
        write_result(op, status='UNKNOWN', engine='extend', stats=stats)


if __name__ == '__main__':
    main()
````
<!-- END-FILE -->

## IV.7 Triangle-code SDP

### `code/triangle_sdp/delsarte.py`

<!-- BEGIN-FILE path="code/triangle_sdp/delsarte.py" sha256="87c0d79f090db7f78cfc3bedf6ae757bfdaf21d829c4c742c128eada7e54b840" -->
````python
"""2-point Delsarte check for the 231 triangle vectors w_t in R^44.
w_t = sqrt7 * E_{-4} (sum of the 3 vertex indicators), Gram = 4I - Z,
Z = -5I - 3L + E - J  (L = line graph, E = edge counts). Entries of 4I-Z:
4 on the diagonal, 0 for intersecting pairs, 1-k for disjoint pairs with k edges between.
Per triangle with p prisms: n0=32-p (+1/4), n1=144+3p and 18 intersecting (0), n2=36-3p (-1/4), n3=p (-1/2).
Exact rational Gegenbauer sums; P = total prisms, average p = 2P/231."""
from fractions import Fraction as F
n = 44
def geg(K, t):
    P = [F(1), t]
    for k in range(1, K):
        P.append(((2*k + n - 2)*t*P[k] - k*P[k-1]) / (k + n - 2))
    return P
K = 60
G = {c: geg(K, c) for c in (F(1), F(1,4), F(0), F(-1,4), F(-1,2))}
def fk(pbar):
    d = {F(1): 1, F(1,4): 32 - pbar, F(0): 162 + 3*pbar, F(-1,4): 36 - 3*pbar, F(-1,2): pbar}
    return [sum(m*G[c][k] for c, m in d.items()) for k in range(K+1)]
# sanity: sum of multiplicities 231
f0 = fk(F(0))
print("P=0: f_k for k=0..12:", [float(x) for x in f0[:13]])
neg = [k for k, x in enumerate(f0) if x < 0]
print("P=0 negative k:", neg, " min f_k (k>=3):", float(min(f0[3:])))
# scan P: which P make some f_k negative?
bad = []
for P in range(0, 1387):
    f = fk(F(2*P, 231))
    if any(x < 0 for x in f):
        bad.append(P)
print("P values (0..1386) with a negative Gegenbauer sum:", bad[:20], "count", len(bad))
````
<!-- END-FILE -->

### `code/triangle_sdp/bvcore.py`

<!-- BEGIN-FILE path="code/triangle_sdp/bvcore.py" sha256="36cfc97ca970811a87ea7b5b11e838fd56f747f50179d3cbeb1728e87e907c78" -->
````python
"""Shared Bachoc-Vallentin machinery (float polynomials from exact coefficients)."""
import itertools
from fractions import Fraction as F
import numpy as np
def gegcoef(m, K):
    P = [[F(1)], [F(0), F(1)]]
    for k in range(1, K):
        a = [F(0)] + [c*(2*k+m-2) for c in P[k]]
        b = P[k-1] + [F(0)]*(len(a)-len(P[k-1]))
        P.append([(x - k*y)/(k+m-2) for x, y in zip(a, b)])
    return [[float(c) for c in p] for p in P]
def Qk(k, u, v, t, G):
    c = G[k]; w = (1-u*u)*(1-v*v); s = t - u*v
    return sum(c[e]*s**e*w**((k-e)//2) for e in range(len(c)) if c[e] != 0)
def Sk(k, d, u, v, t, G):
    m = d - k + 1
    out = np.zeros((m, m)); ii = np.arange(m)
    for (a, b, c) in itertools.permutations((u, v, t)):
        out += np.outer(a**ii, b**ii) * Qk(k, a, b, c, G) / 6
    return out
def Sk_vec(k, d, U, V, T, G):
    """sum over arrays of triples (vectorised), returns m x m"""
    m = d - k + 1; ii = np.arange(m); out = np.zeros((m, m))
    for (a, b, c) in itertools.permutations((U, V, T)):
        q = Qk(k, a, b, c, G)
        out += (a[:, None]**ii * q[:, None]).T @ (b[:, None]**ii) / 6
    return out
````
<!-- END-FILE -->

### `code/triangle_sdp/bvsolve.py`

<!-- BEGIN-FILE path="code/triangle_sdp/bvsolve.py" sha256="8b8a0deff812eb308c8454748f972735fb90f6f50f3b5fec75ba49ae8004c1f4" -->
````python
"""Robust BV 3-point feasibility: minimize t s.t. D_k (B_k(y)) D_k + t I >= 0 for every k,
with y >= 0 meeting the marginal equalities. Rows forced to zero (diagonal entry identically 0
on the marginal polytope, checked by LP) are removed. Rows scaled by c^i, c = 1/max|v|.
Returns t*: <= ~0 means feasible, clearly > 0 means infeasible at this degree."""
import itertools
import numpy as np, cvxpy as cp
from bvcore import gegcoef, Sk
def solve(dim, N, Vf, margT, nm, d, extra=None, verbose=False):
    nv = len(Vf); G = gegcoef(dim-1, d)
    classes = sorted(set(tuple(sorted(c)) for c in itertools.product(range(nv), repeat=3)))
    y = cp.Variable(len(classes), nonneg=True); ci = {c: i for i, c in enumerate(classes)}
    cons = []
    for i in range(nv):
        for j in range(nv):
            cons.append(sum(y[ci[tuple(sorted((i, j, l)))]] for l in range(nv)) == float(margT[i][j])/N**2)
    if extra:
        for (c, lo) in extra: cons.append(y[ci[c]] >= lo/N**2)
    c0 = 1.0/max(abs(v) for v in Vf)
    blocks = []
    for k in range(d+1):
        m = d - k + 1
        const = N*Sk(k, d, 1.0, 1.0, 1.0, G)
        for i in range(nv): const = const + 3*nm[i]*Sk(k, d, 1.0, Vf[i], Vf[i], G)
        coefs = [sum(Sk(k, d, Vf[a], Vf[b], Vf[e], G) for (a, b, e) in set(itertools.permutations(c))) for c in classes]
        sc = c0**np.arange(m); S = np.outer(sc, sc) / N**2
        const = const*S; coefs = [C*S*N**2 for C in coefs]
        blocks.append((k, const, coefs))
    # forced-zero rows: LP max of each diagonal entry
    keep = {}
    for (k, const, coefs) in blocks:
        m = const.shape[0]; kp = []
        for i in range(m):
            diag = const[i, i] + sum(y[j]*coefs[j][i, i] for j in range(len(classes)))
            p = cp.Problem(cp.Maximize(diag), cons); p.solve(solver=cp.CLARABEL)
            mx = p.value if p.status.startswith('optimal') else np.inf
            scale = max(abs(const[i, i]), max(abs(C[i, i]) for C in coefs) * (np.abs(np.array([float(r) for row in margT for r in row])).max())/N**2, 1e-300)
            if mx > 1e-9*scale: kp.append(i)
        keep[k] = kp
    t = cp.Variable()
    sdp = list(cons)
    for (k, const, coefs) in blocks:
        kp = keep[k]
        if not kp: continue
        M = const[np.ix_(kp, kp)] + sum(y[j]*coefs[j][np.ix_(kp, kp)] for j in range(len(classes)))
        nrm = np.abs(const[np.ix_(kp, kp)]).max() + 1e-30
        sdp.append((M + M.T)/2/nrm + t*np.eye(len(kp)) >> 0)
    pr = cp.Problem(cp.Minimize(t), sdp + [t >= -1])
    pr.solve(solver=cp.CLARABEL, verbose=verbose)
    return pr.status, t.value, {k: len(v) for k, v in keep.items()}, dict(zip(classes, N**2*y.value if y.value is not None else [None]*len(classes)))

def ranges(dim, N, Vf, margT, nm, d, extra=None, tau=1e-7, targets=None):
    """min/max of each class count (per ordered tuple) over the BV region relaxed by tau."""
    nv = len(Vf); G = gegcoef(dim-1, d)
    classes = sorted(set(tuple(sorted(c)) for c in itertools.product(range(nv), repeat=3)))
    y = cp.Variable(len(classes), nonneg=True); ci = {c: i for i, c in enumerate(classes)}
    cons = [sum(y[ci[tuple(sorted((i, j, l)))]] for l in range(nv)) == float(margT[i][j])/N**2
            for i in range(nv) for j in range(nv)]
    if extra:
        for (c, lo) in extra: cons.append(y[ci[c]] >= lo/N**2)
    c0 = 1.0/max(abs(v) for v in Vf)
    for k in range(d+1):
        m = d - k + 1
        const = N*Sk(k, d, 1.0, 1.0, 1.0, G)
        for i in range(nv): const = const + 3*nm[i]*Sk(k, d, 1.0, Vf[i], Vf[i], G)
        coefs = [sum(Sk(k, d, Vf[a], Vf[b], Vf[e], G) for (a, b, e) in set(itertools.permutations(c))) for c in classes]
        sc = c0**np.arange(m); S = np.outer(sc, sc)/N**2
        M = const*S + sum(y[j]*(coefs[j]*S*N**2) for j in range(len(classes)))
        nrm = np.abs(const*S).max() + 1e-30
        cons.append((M + M.T)/2/nrm + tau*np.eye(m) >> 0)
    out = {}
    for c in (targets or classes):
        lo = cp.Problem(cp.Minimize(y[ci[c]]), cons); lo.solve(solver=cp.CLARABEL)
        hi = cp.Problem(cp.Maximize(y[ci[c]]), cons); hi.solve(solver=cp.CLARABEL)
        out[c] = (lo.status, None if lo.value is None else lo.value*N**2, hi.status, None if hi.value is None else hi.value*N**2)
    return out
````
<!-- END-FILE -->

### `code/triangle_sdp/run99.py`

<!-- BEGIN-FILE path="code/triangle_sdp/run99.py" sha256="f86ca81cc22b85be806732270a2a9e4d20ec8b193a2a2db9a2a41ea6b90a402d" -->
````python
"""Conway 99 triangle code, BV 3-point SDP. mode P0: inner products 1/4, 0, -1/4 with fixed
per-triangle counts 32, 162, 36 (P=0). mode P <P>: adds -1/2; marginals depend on S2=sum p_a^2,
scanned over its range [ (2P)^2/231 , 11*2P ]."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from bvsolve import solve
N, dim = 231, 44
def marg(V, alpha, beta, twoP, S2):
    nv = len(V)
    M = [[N*alpha[u]*alpha[v] + (alpha[u]*beta[v] + alpha[v]*beta[u])*twoP + beta[u]*beta[v]*S2
          - ((N*alpha[u] + beta[u]*twoP) if u == v else 0) for v in range(nv)] for u in range(nv)]
    nm = [N*alpha[u] + beta[u]*twoP for u in range(nv)]
    return M, nm
mode = sys.argv[1]
if mode == 'P0':
    V = [0.25, 0.0, -0.25]; alpha = [32, 162, 36]; beta = [0, 0, 0]
    M, nm = marg(V, alpha, beta, 0, 0)
    for d in [int(x) for x in sys.argv[2:]]:
        st, t, kept, y = solve(dim, N, V, M, nm, d, extra=[((1, 1, 1), 20790)])
        print(f'P=0 d={d}: {st} t*={t:.3e} kept {kept}', flush=True)
        print('   y:', {k: round(float(v)) for k, v in y.items()}, flush=True)
else:
    d = int(sys.argv[2])
    V = [0.25, 0.0, -0.25, -0.5]; alpha = [32, 162, 36, 0]; beta = [-1, 3, -3, 1]
    for P in [int(x) for x in sys.argv[3:]]:
        lo, hi = (2*P)**2/N, 11*2*P
        for S2 in sorted(set([lo, (lo+hi)/2, hi])):
            M, nm = marg(V, alpha, beta, 2*P, S2)
            st, t, kept, y = solve(dim, N, V, M, nm, d)
            print(f'P={P} S2={S2:.1f} d={d}: {st} t*={t:.3e}', flush=True)
````
<!-- END-FILE -->

### `code/triangle_sdp/ranges99.py`

<!-- BEGIN-FILE path="code/triangle_sdp/ranges99.py" sha256="db05cfc96707bf550dd40e57341ff0826f3236058b7b7b48a3058cd9e17643e4" -->
````python
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bvsolve import ranges
N, dim = 231, 44
V = [0.25, 0.0, -0.25]; alpha = [32, 162, 36]
M = [[N*alpha[u]*alpha[v] - (N*alpha[u] if u == v else 0) for v in range(3)] for u in range(3)]
nm = [N*a for a in alpha]
name = {0: '+', 1: '0', 2: '-'}
for d in [int(x) for x in sys.argv[1:]]:
    # also the LP-only range (d=0 means marginals only)
    r = ranges(dim, N, V, M, nm, d)
    print(f'--- P=0 BV degree {d} (ordered-tuple counts; + = 1/4, - = -1/4)', flush=True)
    for c, (s1, lo, s2, hi) in r.items():
        print(f'  ({name[c[0]]},{name[c[1]]},{name[c[2]]}): [{lo:12.0f}, {hi:12.0f}]  {s1[:8]} {s2[:8]}', flush=True)
````
<!-- END-FILE -->

### `code/triangle_sdp/refined.py`

<!-- BEGIN-FILE path="code/triangle_sdp/refined.py" sha256="266d760a9e1715db6ca3cf9e302eb6bb58471ca15c97ba8b1018557af9b59e5b" -->
````python
"""Refined triangle 3-point SDP at P=0 (Conway 99), or for a real srg(v,k,1,2) control.
Relation types between distinct triangles: I (share a point), D0, D1, D2, D3 (disjoint, k edges).
Unnormalised Gram g: Conway: I:0, Dk:1-k, self 4. ip = g/4.
Exact per-pair identities (hold for every pair, so they hold summed over each pair type):
  (L G)_{ab} = 0                    (L = I-relation adjacency)
  (G G)_{ab} = (N/dim) g_ab         (Gram = (N/dim) x projection)
  (E G)_{ab} = theta*conj g_ab      with E = N^T A N (ordered edge counts) -> derived below generally
and the exact counts x(I,I,.) from the point stars. PSD: BV blocks on ip-aggregated counts."""
import sys, os, itertools; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cvxpy as cp
from bvcore import gegcoef, Sk
def build(types, g, g0, n_per, N, dim, d, exact, edges, lam_E, tau=None, objective=None, verbose=False, lam_L=0, margT=None, nm=None):
    """types: list of names; g: dict type->unnormalised Gram; g0 self Gram; n_per: per-point counts
    (assumed constant over points); exact: dict class->count; edges: dict type->ordered edge count e(a,b)
    (self has e=6); lam_E: eigenvalue so that E G = lam_E G."""
    T = len(types); ix = {t: i for i, t in enumerate(types)}
    classes = sorted(set(tuple(sorted(c)) for c in itertools.product(range(T), repeat=3)))
    ci = {c: i for i, c in enumerate(classes)}
    y = cp.Variable(len(classes), nonneg=True)
    X = lambda a, b, c: y[ci[tuple(sorted((a, b, c)))]]
    s = N**2   # y stores count / N^2
    cons = []
    for a in range(T):
        for b in range(T):
            mv = margT[a][b] if margT is not None else N*n_per[a]*n_per[b] - (N*n_per[a] if a == b else 0)
            cons.append(sum(X(a, b, c) for c in range(T)) == mv/s)
    if nm is None: nm = [N*n_per[i] for i in range(T)]
    gv = [g[t] for t in types]; eL = [1 if t == 'I' else 0 for t in types]; ev = [edges[t] for t in types]
    for a in range(T):     # pair (p,q) of type a; c over all other triangles
        npairs = nm[a]
        # L G = 0: sum_{c: rel(p,c)=I} g(c,q) + [type a is I]*g0 = 0
        cons.append(sum(X(a, ix['I'], c)*gv[c] for c in range(T)) + (g0*npairs/s if types[a] == 'I' else 0) == lam_L*gv[a]*npairs/s)
        # G G = (N g0/dim) G: sum_c g(p,c) g(c,q) + 2 g0 g(p,q) = (N/dim) g(p,q)
        cons.append(sum(X(a, b, c)*gv[b]*gv[c] for b in range(T) for c in range(T)) + 2*g0*gv[a]*npairs/s == (N*g0/dim)*gv[a]*npairs/s)
        # E G = lam_E G: sum_c e(p,c) g(c,q) + e_self*g(p,q) + e(p,q)*g0 = lam_E g(p,q)
        cons.append(sum(X(a, b, c)*ev[b]*gv[c] for b in range(T) for c in range(T)) + (6*gv[a] + ev[a]*g0)*npairs/s == lam_E*gv[a]*npairs/s)
    for cls, val in exact.items():
        cons.append(y[ci[tuple(sorted(ix[t] for t in cls))]] == val/s)
    # BV blocks on inner products
    ip = [gv[i]/g0 for i in range(T)]
    G = gegcoef(dim-1, d); c0 = 1.0/max(abs(v) for v in ip if v != 0)
    tvar = cp.Variable()
    for k in range(d+1):
        m = d - k + 1
        const = N*Sk(k, d, 1.0, 1.0, 1.0, G)
        for i in range(T): const = const + 3*nm[i]*Sk(k, d, 1.0, ip[i], ip[i], G)
        sc = c0**np.arange(m); S = np.outer(sc, sc)/N**2
        M = const*S + sum(y[j]*(sum(Sk(k, d, ip[a], ip[b], ip[e], G) for (a, b, e) in set(itertools.permutations(c)))*S*N**2) for j, c in enumerate(classes))
        nrm = np.abs(const*S).max() + 1e-30
        cons.append((M + M.T)/2/nrm + (tvar if tau is None else tau)*np.eye(m) >> 0)
    if tau is None:
        pr = cp.Problem(cp.Minimize(tvar), cons + [tvar >= -1]); pr.solve(solver=cp.CLARABEL, verbose=verbose)
        return pr.status, tvar.value, classes, (None if y.value is None else y.value*s)
    out = {}
    for c in (objective or classes):
        r = []
        for sense in (cp.Minimize, cp.Maximize):
            pr = cp.Problem(sense(y[ci[c]]), cons); pr.solve(solver=cp.CLARABEL)
            r.append((pr.status, None if pr.value is None else pr.value*s))
        out[c] = r
    return out
if __name__ == '__main__':
    types = ['I', 'D0', 'D1', 'D2']
    g = {'I': 0, 'D0': 1, 'D1': 0, 'D2': -1}
    n_per = [18, 32, 144, 36]
    edges = {'I': 4, 'D0': 0, 'D1': 1, 'D2': 2}
    exact = {('I', 'I', 'I'): 20790, ('I', 'I', 'D0'): 0, ('I', 'I', 'D1'): 33264, ('I', 'I', 'D2'): 16632}
    d = int(sys.argv[1]); mode = sys.argv[2] if len(sys.argv) > 2 else 't'
    if mode == 't':
        st, t, classes, yv = build(types, g, 4, n_per, 231, 44, d, exact, edges, -12)
        print(f'refined P=0 d={d}: {st} t*={t}')
        if yv is not None:
            for c, v in zip(classes, yv): print('  ', tuple(types[i] for i in c), round(v))
    else:
        out = build(types, g, 4, n_per, 231, 44, d, exact, edges, -12, tau=1e-7)
        for c, ((s1, lo), (s2, hi)) in out.items():
            print(f'  {tuple(types[i] for i in c)}: [{lo if lo is None else round(lo)}, {hi if hi is None else round(hi)}] {s1[:8]} {s2[:8]}', flush=True)
````
<!-- END-FILE -->

### `code/triangle_sdp/control243.py`

<!-- BEGIN-FILE path="code/triangle_sdp/control243.py" sha256="533348390e7be5cc50101f91ad5601680a12d9ede0a45f88dd0e590dbe645560" -->
````python
"""Positive control. (1) random points: direct BV sums PSD (implementation check).
(2) srg(243,22,1,2): triangle vectors in the -5 eigenspace (dim 110); true inner products,
direct BV sums over all ordered triples via counts; SDP with the true marginals must be feasible."""
import sys, os, itertools, collections; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cvxpy as cp
from bvcore import gegcoef, Sk, Sk_vec
d = int(sys.argv[2]) if len(sys.argv) > 2 else 6
# (1) random points
rng = np.random.default_rng(0)
for n in (5, 44):
    X = rng.standard_normal((25, n)); X /= np.linalg.norm(X, axis=1)[:, None]
    G = gegcoef(n-1, d); Gm = X @ X.T; Gm = np.clip(Gm, -1, 1)
    idx = np.array(list(itertools.product(range(25), repeat=3)))
    U, V, T = Gm[idx[:, 0], idx[:, 1]], Gm[idx[:, 0], idx[:, 2]], Gm[idx[:, 1], idx[:, 2]]
    mins = [np.linalg.eigvalsh(Sk_vec(k, d, U, V, T, G)).min() / np.abs(np.linalg.eigvalsh(Sk_vec(k, d, U, V, T, G))).max() for k in range(d+1)]
    print(f'random n={n}: min relative eigenvalue per k', np.round(mins, 6))
# (2) srg243
def load(p):
    E = [tuple(map(int, l.split()[:2])) for l in open(p) if l.strip() and l[0] != '#']
    m = min(map(min, E)); n = max(map(max, E)) - m + 1
    A = np.zeros((n, n), dtype=np.int64)
    for a, b in E: A[a-m, b-m] = A[b-m, a-m] = 1
    return A
A = load(sys.argv[1]); v = len(A); k = int(A[0].sum())
assert (A @ A + A == (k-2)*np.eye(v, dtype=int) + 2).all()
tri = [(x, y, z) for x in range(v) for y in range(x+1, v) if A[x, y] for z in range(y+1, v) if A[x, z] and A[y, z]]
N = len(tri); Nt = np.zeros((v, N), dtype=np.int64)
for j, t in enumerate(tri): Nt[list(t), j] = 1
ev = np.linalg.eigvalsh(A.astype(float)); s = round(ev.min()); r = round(sorted(set(np.round(ev)))[-2])
E = (A - r*np.eye(v)) @ (A - k*np.eye(v))   # proportional to E_s, positive multiple
Gr = Nt.T @ E @ Nt                           # integer Gram (unnormalised)
Gr = np.rint(Gr).astype(np.int64); g0 = Gr[0, 0]; assert (np.diag(Gr) == g0).all()
dim = int(np.sum(np.isclose(ev, s)))
vals = sorted(set(Gr[np.triu_indices(N, 1)].tolist()))
print(f'{sys.argv[1].split("/")[-1]}: N={N} triangles, dim={dim}, inner products (x/{g0}):', vals)
code = {x: i for i, x in enumerate(vals)}; C = np.vectorize(code.get)(Gr); np.fill_diagonal(C, -1)
nv = len(vals); Vf = [x/g0 for x in vals]
# per-point counts and true triple counts
cnt = np.stack([(C == i).sum(1) for i in range(nv)], 1)   # N x nv
trip = np.zeros((nv, nv, nv))
for a in range(N):
    ca = C[a]; others = np.flatnonzero(ca >= 0)
    sub = C[np.ix_(others, others)]
    for i in range(nv):
        bi = others[ca[others] == i]
        if len(bi) == 0: continue
        rows = C[np.ix_(bi, others)]            # <b,c> codes, b with <a,b>=i
        cv = ca[others]
        for j in range(nv):
            mask = cv == j
            rj = rows[:, mask]
            for l in range(nv): trip[i, j, l] += (rj == l).sum()
# BV direct from true counts
G = gegcoef(dim-1, d)
def bvsum(kk, trip_, nm):
    M = N*Sk(kk, d, 1.0, 1.0, 1.0, G)
    for i in range(nv): M += 3*nm[i]*Sk(kk, d, 1.0, Vf[i], Vf[i], G)
    for i, j, l in itertools.product(range(nv), repeat=3):
        if trip_[i, j, l]: M += trip_[i, j, l]*Sk(kk, d, Vf[i], Vf[j], Vf[l], G)
    return (M + M.T)/2
nm = cnt.sum(0)
print('true data, min relative eigenvalue per k:', [round(np.linalg.eigvalsh(bvsum(kk, trip, nm)).min()/np.abs(np.linalg.eigvalsh(bvsum(kk, trip, nm))).max(), 8) for kk in range(d+1)])
# SDP with true marginals
classes = sorted(set(tuple(sorted(c)) for c in itertools.product(range(nv), repeat=3)))
y = {c: cp.Variable(nonneg=True) for c in classes}
cons = []
margT = cnt.T @ cnt - np.diag(nm)
for i in range(nv):
    for j in range(nv):
        cons.append(sum(y[tuple(sorted((i, j, l)))] for l in range(nv)) == float(margT[i, j]))
for kk in range(d+1):
    M = N*Sk(kk, d, 1.0, 1.0, 1.0, G)
    for i in range(nv): M = M + 3*nm[i]*Sk(kk, d, 1.0, Vf[i], Vf[i], G)
    ex = M
    for c in classes:
        ex = ex + y[c]*sum(Sk(kk, d, Vf[a], Vf[b], Vf[e], G) for (a, b, e) in set(itertools.permutations(c)))
    cons.append(((ex + ex.T)/2)/N**2 >> 0)
from bvsolve import solve
st, tv, kept, _ = solve(dim, N, Vf, margT.tolist(), nm.tolist(), d)
print(f'robust solve with true marginals: {st} t*={tv:.3e} kept rows per k {kept}')
````
<!-- END-FILE -->

### `code/triangle_sdp/refined_control.py`

<!-- BEGIN-FILE path="code/triangle_sdp/refined_control.py" sha256="45722839fff69e8bc066589fccdd14a729100b134e5af506c3ba5fd52f6ce6be" -->
````python
"""Check refined identities on a real srg(v,k,1,2): compute true refined triple counts, test
each linear identity, BV PSD, and run refined.build with true per-type counts (exact = true x(I,I,.))."""
import sys, os, itertools; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from refined import build
def load(p):
    E = [tuple(map(int, l.split()[:2])) for l in open(p) if l.strip() and l[0] != '#']
    m = min(map(min, E)); n = max(map(max, E)) - m + 1
    A = np.zeros((n, n), dtype=np.int64)
    for a, b in E: A[a-m, b-m] = A[b-m, a-m] = 1
    return A
A = load(sys.argv[1]); v = len(A); k = int(A[0].sum()); d = int(sys.argv[2])
tri = [(x, y, z) for x in range(v) for y in range(x+1, v) if A[x, y] for z in range(y+1, v) if A[x, z] and A[y, z]]
N = len(tri); Nt = np.zeros((v, N), dtype=np.int64)
for j, t in enumerate(tri): Nt[list(t), j] = 1
ev = np.linalg.eigvalsh(A.astype(float)); s_ = round(ev.min()); r_ = round(sorted(set(np.round(ev)))[-2])
dim = int(np.sum(np.isclose(ev, s_)))
Gr = np.rint(Nt.T @ ((A - r_*np.eye(v)) @ (A - k*np.eye(v))) @ Nt).astype(np.int64)
c = np.gcd.reduce(Gr.ravel()); Gr //= c; g0 = int(Gr[0, 0])
Lm = Nt.T @ Nt; E = Nt.T @ A @ Nt
typ = np.full((N, N), -1)
inter = (Lm == 1); typ[inter] = 0
for kk in range(4): typ[(Lm == 0) & (E == kk)] = 1 + kk
np.fill_diagonal(typ, -1)
types = ['I', 'D0', 'D1', 'D2', 'D3']
present = [t for t in range(5) if (typ == t).any()]
cnt = np.stack([(typ == t).sum(1) for t in range(5)], 1)
print('per-point type counts constant?', [(types[t], int(cnt[:, t].min()), int(cnt[:, t].max())) for t in range(5)])
g = {types[t]: int(Gr[typ == t][0]) for t in present}
print('N', N, 'dim', dim, 'g0', g0, 'g per type', g, 'checks uniform:', all((Gr[typ == t] == g[types[t]]).all() for t in present))
# true refined triple counts
x = np.zeros((5, 5, 5))
for a in range(N):
    ta = typ[a]
    for i in present:
        B = np.flatnonzero(ta == i)
        for j in present:
            C = np.flatnonzero(ta == j)
            sub = typ[np.ix_(B, C)]
            for l in present: x[i, j, l] += (sub == l).sum()
# identities
lamE = None
GG = Gr @ Gr; print('G^2 = c G with c =', GG[0, 1] / Gr[0, 1] if Gr[0, 1] else GG[0, 2]/Gr[0, 2], ' predicted N*g0/dim =', N*g0/dim)
EG = E @ Gr; idx = np.argwhere(Gr != 0)[1]; lamE = EG[idx[0], idx[1]] / Gr[idx[0], idx[1]]
print('E G = lam G, lam =', lamE, ' max deviation', np.abs(EG - lamE*Gr).max())
LG = (Lm - 3*np.eye(N)) @ Gr; print('L G max abs', np.abs(LG).max())
xII = {('I', 'I', types[l]): x[0, 0, l] for l in present}
print('true x(I,I,.):', xII)
# run build with true per-point counts (requires constant per-point counts)
T = [types[t] for t in present]
margT = [[float(cnt[:, i] @ cnt[:, j] - (cnt[:, i].sum() if i == j else 0)) for j in present] for i in present]
nmv = [float(cnt[:, i].sum()) for i in present]
lamL = (LG[idx[0], idx[1]] / Gr[idx[0], idx[1]])
st, t, classes, yv = build(T, g, g0, [0]*len(T), N, dim, d, xII, {types[t]: int(E[typ == t][0]) for t in present}, lamE, lam_L=lamL, margT=margT, nm=nmv)
print('refined build end-to-end on true marginals (lam_L=%s):' % lamL, st, t)
if False:
    T = [types[t] for t in present]
    st, t, classes, yv = build(T, g, g0, [int(cnt[0, t]) for t in present], N, dim, d, xII, {types[t]: int(E[typ == t][0]) for t in present}, lamE)
    print('refined build on true data:', st, t)
else:
    print('per-point counts vary (prisms); build() assumes constant counts, testing identities only')
    # check identities in aggregated form with the true x, per pair type a
    gv = [g.get(types[t], 0) for t in range(5)]; ev_ = [int(E[typ == t][0]) if (typ == t).any() else 0 for t in range(5)]
    for a in present:
        npairs = (typ == a).sum()
        l1 = sum(x[a, 0, c]*gv[c] for c in present) + (g0*npairs if a == 0 else 0)
        l2 = sum(x[a, b, c]*gv[b]*gv[c] for b in present for c in present) + 2*g0*gv[a]*npairs - (N*g0/dim)*gv[a]*npairs
        l3 = sum(x[a, b, c]*ev_[b]*gv[c] for b in present for c in present) + (6*gv[a] + ev_[a]*g0)*npairs - lamE*gv[a]*npairs
        print(f'  type {types[a]}: LG resid {l1:.1f}  GG resid {l2:.1f}  EG resid {l3:.1f}')
````
<!-- END-FILE -->

## IV.8 Harmonic theta run: launcher, source commit of the third-party scripts, and the four logs

### `code/harmonic_run/launch.py`

<!-- BEGIN-FILE path="code/harmonic_run/launch.py" sha256="e497b8bb884fbe0c66c1b9980132d7ff55616972340addcb052ef95a4a948d46" -->
````python
# Runs the copied third-party harmonic_theta.py (1337isnot1337/conway-99, commit in third_party/SOURCE_COMMIT)
import sys, os, runpy
tp = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'third_party')
sys.path.insert(0, tp); os.chdir(tp)
sys.argv = ['harmonic_theta.py'] + sys.argv[1:]
runpy.run_path(os.path.join(tp, 'harmonic_theta.py'), run_name='__main__')
````
<!-- END-FILE -->

### `code/harmonic_run/SOURCE_COMMIT`

<!-- BEGIN-FILE path="code/harmonic_run/SOURCE_COMMIT" sha256="aa9cd1db3d7404dd3b547db445ef0c63893943c9de18bd384a213920fbe2d009" -->
````text
a85f9b8a864347487d30a29f00897fc5520cda18
````
<!-- END-FILE -->

### `code/harmonic_run/r32_deg4_tri.log`

<!-- BEGIN-FILE path="code/harmonic_run/r32_deg4_tri.log" sha256="288c56a25ae99607410749bdeb3ab60b93f381be8d19bc9e5563f726ea630f26" -->
````text
catalog order 1 types 1
catalog order 2 types 2
catalog order 3 types 4
catalog order 4 types 9
catalog order 5 types 21
built 32 16 4 ['triangle']
rank 32 order 16 harmonic degree 4 families ['triangle'] unsat
memcap: peak 145 MB, exit 0
````
<!-- END-FILE -->

### `code/harmonic_run/rall_deg4_tri.log`

<!-- BEGIN-FILE path="code/harmonic_run/rall_deg4_tri.log" sha256="80c273add06d3814a5363d1bb491a925d35d7b2e69749050f6295785afe80894" -->
````text
catalog order 1 types 1
catalog order 2 types 2
catalog order 3 types 4
catalog order 4 types 9
catalog order 5 types 21
built 34 16 4 ['triangle']
rank 34 order 16 harmonic degree 4 families ['triangle'] sat
catalog order 1 types 1
catalog order 2 types 2
catalog order 3 types 4
catalog order 4 types 9
catalog order 5 types 21
built 36 16 4 ['triangle']
rank 36 order 16 harmonic degree 4 families ['triangle'] sat
catalog order 1 types 1
catalog order 2 types 2
catalog order 3 types 4
catalog order 4 types 9
catalog order 5 types 21
built 38 16 4 ['triangle']
rank 38 order 16 harmonic degree 4 families ['triangle'] sat
catalog order 1 types 1
catalog order 2 types 2
catalog order 3 types 4
catalog order 4 types 9
catalog order 5 types 21
built 40 16 4 ['triangle']
rank 40 order 16 harmonic degree 4 families ['triangle'] sat
catalog order 1 types 1
catalog order 2 types 2
catalog order 3 types 4
catalog order 4 types 9
catalog order 5 types 21
built 42 16 4 ['triangle']
rank 42 order 16 harmonic degree 4 families ['triangle'] sat
memcap: peak 27 MB, exit 0
````
<!-- END-FILE -->

### `code/harmonic_run/r38_42_deg10_all.log`

<!-- BEGIN-FILE path="code/harmonic_run/r38_42_deg10_all.log" sha256="ae51c70961591cd5eecb464be4bc9c8608de159bfde3458cdad3fd2435e314f2" -->
````text
catalog order 1 types 1
catalog order 2 types 2
catalog order 3 types 4
catalog order 4 types 9
catalog order 5 types 21
built 38 16 10 ['triangle', 'point', 'edge', 'nonedge']
rank 38 order 16 harmonic degree 10 families ['triangle', 'point', 'edge', 'nonedge'] sat
catalog order 1 types 1
catalog order 2 types 2
catalog order 3 types 4
catalog order 4 types 9
catalog order 5 types 21
built 40 16 10 ['triangle', 'point', 'edge', 'nonedge']
rank 40 order 16 harmonic degree 10 families ['triangle', 'point', 'edge', 'nonedge'] sat
catalog order 1 types 1
catalog order 2 types 2
catalog order 3 types 4
catalog order 4 types 9
catalog order 5 types 21
built 42 16 10 ['triangle', 'point', 'edge', 'nonedge']
rank 42 order 16 harmonic degree 10 families ['triangle', 'point', 'edge', 'nonedge'] sat
memcap: peak 253 MB, exit 0
````
<!-- END-FILE -->

### `code/harmonic_run/r38_ord24_deg10_all.log`

<!-- BEGIN-FILE path="code/harmonic_run/r38_ord24_deg10_all.log" sha256="5e4db0c66450f86617be3f7d0eff102d9ab4e938d9a75f50337266d4183aca14" -->
````text
catalog order 1 types 1
catalog order 2 types 2
catalog order 3 types 4
catalog order 4 types 9
catalog order 5 types 21
built 38 24 10 ['triangle', 'point', 'edge', 'nonedge']
rank 38 order 24 harmonic degree 10 families ['triangle', 'point', 'edge', 'nonedge'] sat
memcap: peak 270 MB, exit 0
````
<!-- END-FILE -->

## IV.9 Operator identity checks

### `code/identity_check/check.py`

<!-- BEGIN-FILE path="code/identity_check/check.py" sha256="8ac3776f16a39e2845c17a9c02e9f4a458e2d59b192dd154b354521b89d8560f" -->
````python
import numpy as np, itertools, glob, os, json
D_="repos/amazing-source-srg/papers/srg243_eight/supplement/graphs/"
def rook():
    V=list(itertools.product(range(3),range(3)))
    return np.array([[int(a!=b and (a[0]==b[0] or a[1]==b[1])) for b in V] for a in V],float)
def load(f):
    E=[]
    for line in open(f):
        p=line.replace(',',' ').split()
        if not p or p[0].startswith('#'): continue
        E.append((int(p[0]),int(p[1])))
    lo=min(min(e) for e in E); n=max(max(e) for e in E)-lo+1
    A=np.zeros((n,n))
    for a,b in E: A[a-lo,b-lo]=A[b-lo,a-lo]=1
    return A
def rank_mod(M,p):
    M=np.array(np.rint(M),dtype=np.int64)%p; r=0; m,n=M.shape
    for c in range(n):
        piv=np.nonzero(M[r:,c])[0]
        if not len(piv): continue
        i=r+piv[0]; M[[r,i]]=M[[i,r]]
        M[r]=(M[r]*pow(int(M[r,c]),-1,p))%p
        nz=np.nonzero(M[r+1:,c])[0]+r+1
        M[nz]=(M[nz]-np.outer(M[nz,c],M[r]))%p
        r+=1
        if r==m: break
    return r
def spec(M):
    w=np.linalg.eigvalsh(M); out={}
    for x in w:
        key=round(float(x),6)+0.0; out[key]=out.get(key,0)+1
    return out
def isint(x): assert abs(x-round(x))<1e-4,x; return int(round(x))
graphs=[("rook9",rook())]+[(os.path.basename(f)[:-6],load(f)) for f in sorted(glob.glob(D_+"*.edges"))]
res={}
for name,A in graphs:
    v=len(A); k=int(A[0].sum()); I=np.eye(v); J=np.ones((v,v))
    assert np.array_equal(A,A.T) and np.all(np.diag(A)==0) and np.all(A.sum(1)==k)
    assert np.array_equal(A@A,k*I+A*1+2*(J-I-A))
    disc=np.sqrt(1+4*(k-2)); r=isint((-1+disc)/2); s=-1-r
    nb=[set(np.nonzero(A[i])[0].tolist()) for i in range(v)]
    edges=[(a,b) for a in range(v) for b in sorted(nb[a]) if a<b]
    third={}
    for a,b in edges:
        c=nb[a]&nb[b]; assert len(c)==1; third[(a,b)]=third[(b,a)]=c.pop()
    tris=sorted({tuple(sorted((a,b,third[(a,b)]))) for a,b in edges}); t=len(tris); assert t==v*k//6
    N=np.zeros((v,t))
    for j,T in enumerate(tris): N[list(T),j]=1
    G=N.T@N; It=np.eye(t); Jt=np.ones((t,t)); K=G-3*It
    NAN=N.T@A@N
    E=np.where(G==0,NAN,-1).astype(int)   # cross edges of disjoint pairs
    Ai=[(E==i).astype(float) for i in range(4)]; assert (E.max()<=3)
    M=Ai[1]+2*Ai[2]+3*Ai[3]
    assert np.array_equal(M,NAN-6*It-4*K)
    assert np.array_equal(M,G@G-(k/2+4)*G+6*It)
    Z=NAN-3*G+4*It-Jt
    assert np.array_equal(Z,2*Ai[3]+Ai[2]-Ai[0])
    cnt=np.stack([Ai[i].sum(1) for i in range(4)]); PT=cnt[3]; P=isint(PT.sum()/2)
    Dt=t-1-3*(k//2-1)
    assert np.all(cnt[2]+3*PT==3*(k-2))
    assert np.all(cnt[1]==3*(k-2)*(k//2-3)+3*PT)
    assert np.all(cnt[0]==Dt-3*(k-2)*(k//2-2)-PT)
    # induced C4 per edge
    for a,b in edges:
        c4=sum(1 for x in nb[a]-{b,third[(a,b)]} for y in nb[x]&(nb[b]-{a,third[(a,b)]}))
        assert c4==k-2
    # rook grids: prism extended by a third triangle
    grids=set()
    idx=np.argwhere(np.triu(Ai[3])>0)
    for i,j in idx:
        both=np.nonzero(Ai[3][i]*Ai[3][j])[0]
        for l in both:
            vs=set(tris[i])|set(tris[j])|set(tris[l])
            sub=sorted(vs)
            if len(sub)==9 and np.all(A[np.ix_(sub,sub)].sum(1)==4): grids.add(tuple(sub))
    ng=len(grids)
    # edge operator
    m=len(edges); eid={e:i for i,e in enumerate(edges)}
    D=np.zeros((v,m)); S=np.zeros((m,m))
    for i,(a,b) in enumerate(edges):
        D[a,i]=-1; D[b,i]=1
        w=third[(a,b)]
        for d in nb[a]-{b,w}:
            (c,)=nb[d]&(nb[b]-{a,w})
            f=(min(c,d),max(c,d))
            S[i,eid[f]]=1 if d<c else -1
    assert np.array_equal(S,S.T) and np.all(np.abs(S).sum(1)==k-2)
    assert np.array_equal(D@S,(A+I)@D)
    assert np.array_equal(D@D.T,k*I-A)
    S2=S@S; S3=S2@S
    tr1=np.trace(S);tr2=np.trace(S2); tr3=isint(np.trace(S3)); tr4=isint((S2*S2).sum()); tr5=isint((S2*S3).sum()); tr6=isint((S3*S3).sum())
    # random reorientation invariance
    sg=np.random.default_rng(1).choice([-1.,1.],m); S_=S*np.outer(sg,sg); Q=S_@S_
    assert isint(np.trace(Q@S_))==tr3 and isint((Q*Q).sum())==tr4
    aS=np.abs(S); a2=aS@aS; utr4=isint((a2*a2).sum()); utr3=isint((a2*aS).sum())
    C4diff=(tr4-m*(k-2)*(2*(k-2)-1))/8; C4sum=(utr4-m*(k-2)*(2*(k-2)-1))/8
    wS=np.linalg.eigvalsh(S)
    # ker D spectrum
    U,sv,Vt=np.linalg.svd(D); Bk=Vt[v-1:].T; Sk=Bk.T@S@Bk
    wk=np.linalg.eigvalsh(Sk); mom=[len(wk)]+[isint((wk**p).sum()) for p in (1,2,3,4)]
    # triangle cycles
    C=np.zeros((m,t))
    for j,(a,b,c) in enumerate(tris):
        C[eid[(a,b)],j]=1; C[eid[(b,c)],j]=1; C[eid[(a,c)],j]=-1
    assert np.all(D@C==0)
    QT=C.T@S@C
    assert np.array_equal(np.abs(QT),Ai[2]+3*Ai[3])
    leak=np.linalg.norm(S@C-C@(C.T@S@C)/3)
    # eigen map on D^T V_theta
    w,V=np.linalg.eigh(A)
    for th in (r,s):
        X=D.T@V[:,np.abs(w-th)<1e-6]; assert np.abs(S@X-(th+1)*X).max()<1e-8
    # projectors
    Ps=(r*I-A+(k-r)/v*J)/(r-s); Pr=(A-s*I-(k-s)/v*J)/(r-s)
    for Pm in (Ps,Pr): assert np.abs(Pm@Pm-Pm).max()<1e-9
    gr=k/2+r; c=9*(k-r)/v
    F=G@G-gr*G-c*Jt
    # Seidel switching
    Sd=J-I-2*A; sgn=np.random.default_rng(2).choice([-1.,1.],v); X=Sd*np.outer(sgn,sgn)
    ws,Vs=np.linalg.eigh(X); rho=v-1-2*k; i0=np.argmin(np.abs(ws-rho))
    assert np.sum(np.abs(ws-rho)<1e-6)==1
    u=Vs[:,i0]; assert np.allclose(u**2,1/v)
    Y=X*np.outer(np.sign(u),np.sign(u)); assert np.array_equal((J-I-Y)/2,A)
    # ranks
    p=3 if v!=99 else 7
    ranks=dict(rankA_r=rank_mod(A-r*I,(2*r+1) if (2*r+1) in(3,7) else 3), F3N=rank_mod(N,3), F2Z=rank_mod(Z,2), F3A=rank_mod(A-r*I,3))
    res[name]=dict(v=v,k=k,P=P,grids=ng,trS=[isint(tr1),isint(tr2),tr3,tr4,tr5,tr6],utr3=utr3,utr4=utr4,C4plus=(C4sum+C4diff)/2,C4minus=(C4sum-C4diff)/2,
      PTdist={int(a):int(b) for a,b in zip(*np.unique(PT,return_counts=True))},
      specZ=spec(Z),specM=spec(M),specF=spec(F),specSd=spec(Sd),specSk=spec(Sk),kermom=mom,leak=leak,ranks=ranks,
      cube=isint(((4*It-Z)**3).sum()))
    print(name,"v",v,"k",k,"P",P,"grids",ng,"tr",res[name]["trS"],"C4+-",res[name]["C4plus"],res[name]["C4minus"],ranks,"leak",round(leak,3),flush=True)
    print(" PT",res[name]["PTdist"],"mom",mom,"cube",res[name]["cube"])
    print(" specZ",res[name]["specZ"]); print(" specM",res[name]["specM"]); print(" specF",res[name]["specF"]); print(" Sd",res[name]["specSd"])
    print(" nSk distinct",len(res[name]["specSk"]), res[name]["specSk"] if len(res[name]["specSk"])<14 else "")
json.dump(res,open("res.json","w"))
````
<!-- END-FILE -->

### `code/identity_check/post.py`

<!-- BEGIN-FILE path="code/identity_check/post.py" sha256="5b59e2159ed5d8fb2c622c853b519fcb05647e807c80327dbeaa93142cbbfeae" -->
````python
import json, numpy as np
from scipy.special import eval_gegenbauer as g
from fractions import Fraction
R=json.load(open("res.json"))
names=[n for n in R if n!="rook9"]
y=np.array([R[n]["trS"][3] for n in names],float)
P=np.array([R[n]["P"] for n in names],float);G=np.array([R[n]["grids"] for n in names],float)
r3=np.array([R[n]["ranks"]["F3A"] for n in names],float); rN=np.array([R[n]["ranks"]["F3N"] for n in names],float)
for lab,cols in [("1,P",[P]),("1,P,G",[P,G]),("1,P,G,rA",[P,G,r3]),("1,P,G,rA,rN",[P,G,r3,rN])]:
    X=np.column_stack([np.ones(8)]+cols); c=np.linalg.lstsq(X,y,rcond=None)[0]; res=y-X@c
    print(lab,"max resid",np.abs(res).max(),"rank",np.linalg.matrix_rank(X))
for n in names: print(n,R[n]["P"],R[n]["grids"],R[n]["trS"][3],R[n]["ranks"],R[n]["C4plus"],R[n]["C4minus"])
print(R["rook9"]["ranks"])
# 99 moment bound
for P in (0,852):
    m=[595,-84,7056,6*P-2268]
    H=np.array([[m[0],m[1]],[m[1],m[2]]],float); b=np.array([m[2],m[3]],float)
    m4=b@np.linalg.solve(H,b); tr=m4+54*256+44*81; print("P",P,"m4>=",m4,"trS4>=",tr,"Delta>=",(tr-693*12*23)/8)
print(54*256+44*81, 693*12*23)
# Delsarte on 231 triangle code, S^43
for l in range(1,41):
    def val(p):
        d={1.0:1,0.25:32-p,0.0:162+3*p,-0.25:36-3*p,-0.5:p}
        return sum(n*g(l,21,x)/g(l,21,1) for x,n in d.items())
    a,b=val(0),val(1)-val(0)
    if a<-1e-12: print("P=0 violates degree",l,a)
    if b<0 and -a/b*231/2<3000: print("l",l,"P<=",-a/b*231/2)
    if b>0 and -a/b*231/2>0: print("l",l,"P>=",-a/b*231/2)
````
<!-- END-FILE -->

## IV.10 Trades at 243: SAT engine and the outer-layer experiment with its log

### `code/srg243_trades/common.py`

<!-- BEGIN-FILE path="code/srg243_trades/common.py" sha256="14261b6b0e9e9cdeb95dfe26d33a2e0b23dcc7857e07d0d4138ce179dfb80434" -->
````python
import os, sys, itertools, hashlib, random
import numpy as np
import pynauty
SUP='repos/amazing-source-srg/papers/srg243_eight/supplement'
NAMES=['bvls243','twin243','gamma3_aut864','gamma4_aut3888','new243_tricayley_Z3x4_grids25',
       'new243_trade_aut108','new243_trade_aut162','new243_trade_aut108_b']
N=243
def load(path):
    A=np.zeros((N,N),np.int8)
    for l in open(path):
        if l.strip():
            a,b=map(int,l.split()); A[a,b]=A[b,a]=1
    return A
def orig(n): return load(f'{SUP}/graphs/{n}.edges')
def is_srg(A):
    A=A.astype(np.int64)
    if not ((A==A.T).all() and (np.diag(A)==0).all() and ((A==0)|(A==1)).all()): return False
    return (A@A == 20*np.eye(N,dtype=np.int64) - A + 2).all()
def nb(A): return {i:[int(j) for j in np.nonzero(A[i])[0]] for i in range(len(A))}
def pg(A): return pynauty.Graph(N, adjacency_dict=nb(A))
def cert(A): return hashlib.sha256(pynauty.certificate(pg(A))).hexdigest()[:16]
def autgrp(A):
    gens,m,e,orb,no = pynauty.autgrp(pg(A))
    return [tuple(g) for g in gens], int(round(m*10**e))
def lines(A):
    L=[]
    for i in range(N):
        for j in np.nonzero(A[i])[0]:
            if j>i:
                k=np.nonzero(A[i]&A[j])[0][0]
                if k>j: L.append((i,int(j),int(k)))
    return L
def prisms(A):
    L=lines(A); M=np.zeros((len(L),N),np.int16)
    for t,l in enumerate(L): M[t,list(l)]=1
    B=M@A.astype(np.int16)@M.T
    disj=(M@M.T)==0
    f=((B==3)&disj).sum(1)
    return int(f.sum())//2, f, L
````
<!-- END-FILE -->

### `code/srg243_trades/engine.py`

<!-- BEGIN-FILE path="code/srg243_trades/engine.py" sha256="5f0d962cc1da8b688b96a148384a93e25a7f170f58af3ffd7dffc32c8cab55a5" -->
````python
from common import *
import time, threading
from pysat.solvers import Solver
from pysat.card import CardEnc, EncType

def orbits_of_pairs(gens):
    """index of the orbit of each unordered pair under <gens>"""
    idx=-np.ones((N,N),np.int32); reps=[]; mem=[]
    for i in range(N):
        for j in range(i+1,N):
            if idx[i,j]<0:
                o=len(reps); st=[(i,j)]; idx[i,j]=idx[j,i]=o; m=[(i,j)]
                while st:
                    a,b=st.pop()
                    for g in gens:
                        c,d=g[a],g[b]
                        if idx[c,d]<0:
                            idx[c,d]=idx[d,c]=o; st.append((c,d)); m.append((c,d))
                reps.append((i,j)); mem.append(m)
    return idx,reps,mem

def trade(A, freemask, gens=(), maxsol=8, budget=200000, seed=0, tlimit=60, orb=None, info=None, sym=()):
    """All (up to maxsol) H-invariant srg completions of A on the pairs in freemask.
    A: known solution (used only for the fixed pairs). Yields adjacency matrices other than A."""
    idx,reps,mem = orb if orb else orbits_of_pairs(gens)
    n=len(reps)
    free=np.zeros(n,bool)
    I,J=np.nonzero(np.triu(freemask,1)); free[idx[I,J]]=True
    var=-np.ones(n,np.int64); fv=np.nonzero(free)[0]
    var[fv]=np.arange(1,len(fv)+1); top=len(fv)
    val=np.array([A[r] for r in reps],np.int8)
    V=np.zeros((N,N),np.int64); C=A.copy()
    m=idx>=0
    V[m]=np.where(free[idx[m]],var[idx[m]],0); C[m]=np.where(free[idx[m]],0,val[idx[m]])
    np.fill_diagonal(C,0)
    clauses=[]; ands={}
    def AND(a,b):
        nonlocal top
        if a==b: return a
        k=(a,b) if a<b else (b,a)
        t=ands.get(k)
        if t is None:
            top+=1; t=ands[k]=top
            clauses.extend(([-t,a],[-t,b],[t,-a,-b]))
        return t
    def card(lits,k):
        nonlocal top
        if k<0 or k>len(lits): clauses.append([]); return
        if k==0: clauses.extend([-l] for l in lits); return
        if k==len(lits): clauses.extend([l] for l in lits); return
        seen=set(); ls=[]
        for l in lits:
            if l in seen:
                top+=1; clauses.extend(([-top,l],[top,-l])); l=top
            seen.add(l); ls.append(l)
        enc=CardEnc.equals(lits=ls,bound=k,top_id=top,encoding=EncType.kmtotalizer if k>4 else EncType.seqcounter)
        top=max(top,enc.nv); clauses.extend(enc.clauses)
    CL=C.tolist(); VL=V.tolist()
    hasfree=(V>0).any(1)
    for o,(x,y) in enumerate(reps):
        e=CL[x][y]; ev=VL[x][y]
        if not (ev or hasfree[x] or hasfree[y]): continue
        cx,vx,cy,vy=CL[x],VL[x],CL[y],VL[y]
        k=2-e; lits=[ev] if ev else []
        for z in range(N):
            a1=cx[z]; a=vx[z]
            if not (a1 or a): continue
            b1=cy[z]; b=vy[z]
            if a1:
                if b1: k-=1
                elif b: lits.append(b)
            else:
                if b1: lits.append(a)
                elif b: lits.append(AND(a,b))
        card(lits,k)
        if len(clauses)>4_000_000: raise MemoryError('too big')
    done=set()
    for x in range(N):
        if not hasfree[x]: continue
        lits=[v for v in VL[x] if v]
        key=(tuple(sorted(lits)),22-sum(CL[x]))
        if key not in done: done.add(key); card(lits,key[1])
    cur=[int(var[o]) if val[o] else -int(var[o]) for o in fv]
    with Solver(name='g4',bootstrap_with=clauses) as s:
        if info is not None: info.update(nvar=len(fv),ncl=len(clauses))
        s.add_clause([-l for l in cur])
        rnd=random.Random(seed)
        try: s.set_phases([v if rnd.random()<0.3 else -v for v in range(1,len(fv)+1)])
        except Exception: pass
        t0=time.time(); found=0
        status='cap'
        while found<maxsol:
            left=tlimit-(time.time()-t0)
            if left<=0: status='timeout'; break
            s.clear_interrupt()
            tm=threading.Timer(left,lambda:s.interrupt()); tm.start()
            r=s.solve_limited(expect_interrupt=True); tm.cancel()
            if r is None: status='timeout'; break
            if not r: status='exhausted'; break
            mdl=s.get_model()
            B=C.copy()
            mm=V>0
            tv=np.array([0]+[1 if mdl[i]>0 else 0 for i in range(len(fv))],np.int8)
            B[mm]=tv[V[mm]]
            s.add_clause([-mdl[i] for i in range(len(fv))])
            assert is_srg(B)
            for sg in sym:
                B2=B[np.ix_(sg,sg)]
                s.add_clause([-int(var[o]) if B2[reps[o]] else int(var[o]) for o in fv])
            found+=1
            yield B
        if info is not None: info['status']=status; info['time']=time.time()-t0
````
<!-- END-FILE -->

### `code/srg243_trades/far.py`

<!-- BEGIN-FILE path="code/srg243_trades/far.py" sha256="55eb399b0e2a385384e12905bb5bd79d4977e06705344a10b462badcdde72674" -->
````python
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from engine import *
from pysat.solvers import Solver
from pysat.card import CardEnc, EncType
import time
T0=time.time()
import subprocess
mc=subprocess.Popen([os.path.join(os.path.dirname(os.path.abspath(__file__)),'mc')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
known={cert(orig(n)):n for n in NAMES}
def line_orbits(A):
    gens,o=autgrp(A); L=lines(A); S={frozenset(l):i for i,l in enumerate(L)}
    seen=set(); reps=[]
    for i,l in enumerate(L):
        if i in seen: continue
        reps.append(l); st=[frozenset(l)]; seen.add(i); sz=1
        while st:
            s=st.pop()
            for g in gens:
                t=frozenset(g[x] for x in s); j=S[t]
                if j not in seen: seen.add(j); st.append(t)
    return reps
idorb=None
for n in NAMES:
    A=orig(n); reps=line_orbits(A)
    print(n,'line orbits',len(reps),flush=True)
    for t,T in enumerate(reps):
        if time.time()-T0>float(sys.argv[1]): sys.exit()
        far=np.nonzero(A[list(T)].sum(0)==0)[0]
        far=np.array([v for v in far if v not in T]); assert len(far)==180
        F=np.zeros((N,N),bool); nopt=[]; poss=np.zeros((N,N),bool); must=np.zeros((N,N),bool)
        out=[u for u in range(N) if u not in set(far.tolist()) and u not in T]
        M=A[np.ix_(out,far)].astype(int); AA=A.astype(int)
        for wi,w in enumerate(far):
            rows=M
            need=2-AA[out,w]-(AA[np.ix_(out,out)]@AA[out,w])
            elig=[i for i in range(180) if i!=wi and not (M[:,i]>need).any() and need.min()>=0]
            masks=[sum(1<<int(r) for r in np.nonzero(M[:,i])[0]) for i in elig]
            mc.stdin.write(f"{len(elig)} {len(out)} 200\n"+" ".join(map(str,need.tolist()))+"\n"+" ".join(map(str,masks))+"\n"); mc.stdin.flush()
            opts=[]
            while True:
                l=mc.stdout.readline().split()
                if l[0]=='END': trunc=int(l[1]); break
                opts.append({far[elig[int(x)]] for x in l})
            assert trunc or set(far[AA[w,far]==1]) in opts
            if trunc: opts+= [set(v for v in far if v!=w)]*200; 
            opts=opts[:200]
            nopt.append(len(opts))
            U=set().union(*opts); I=set.intersection(*opts)
            poss[w,list(U)]=True
            if len(opts)<200: must[w,list(I)]=True
        ev=(poss&poss.T)&~(must|must.T)
        hist={k:nopt.count(k) for k in set(nopt)}
        if not ev.any():
            print(n,t,T,'options',hist,'-> forced, only itself',flush=True); continue
        print(n,t,T,'options',hist,'free edges',int(ev.sum())//2,flush=True)
        F=ev
        info={}; res=[]
        for B in trade(A,F,maxsol=20,tlimit=40,info=info):
            c=cert(B); P=prisms(B)[0]; res.append((c,P))
            if c not in known:
                known[c]=f'new_{c}'
                np.save(f'graphs/{c}.npy',B); print('NEW',c,P,flush=True)
        print(n,t,T,info.get('status'),round(info.get('time',0),1),info.get('nvar'),[(known[c],P) for c,P in res],flush=True)
````
<!-- END-FILE -->

### `code/srg243_trades/far.log`

<!-- BEGIN-FILE path="code/srg243_trades/far.log" sha256="5417aa9c32bd0857a965fdc2f0cb0beca914d5195e1906d0d7abba88a6d3dd97" -->
````text
bvls243 line orbits 1
bvls243 0 (0, 1, 2) options {2: 180} free edges 1440
bvls243 0 (0, 1, 2) exhausted 0.2 1440 [('twin243', 2430)]
twin243 line orbits 6
twin243 0 (0, 1, 2) options {2: 180} free edges 1440
twin243 0 (0, 1, 2) exhausted 0.2 1440 [('bvls243', 8910)]
twin243 1 (0, 3, 6) options {1: 180} -> forced, only itself
twin243 2 (3, 4, 5) options {1: 72, 4: 108} free edges 648
twin243 2 (3, 4, 5) exhausted 0.0 648 []
twin243 3 (3, 12, 21) options {1: 180} -> forced, only itself
twin243 4 (12, 13, 14) options {1: 174, 2: 6} -> forced, only itself
twin243 5 (12, 34, 74) options {1: 177, 4: 3} -> forced, only itself
gamma3_aut864 line orbits 7
gamma3_aut864 0 (0, 1, 2) options {1: 168, 2: 12} -> forced, only itself
gamma3_aut864 1 (0, 5, 7) options {1: 180} -> forced, only itself
gamma3_aut864 2 (0, 9, 18) options {1: 180} -> forced, only itself
gamma3_aut864 3 (0, 106, 176) options {1: 180} -> forced, only itself
gamma3_aut864 4 (3, 4, 5) options {1: 168, 2: 12} -> forced, only itself
gamma3_aut864 5 (3, 51, 63) options {1: 180} -> forced, only itself
gamma3_aut864 6 (18, 19, 20) options {1: 168, 2: 12} -> forced, only itself
gamma4_aut3888 line orbits 5
gamma4_aut3888 0 (0, 1, 2) options {1: 120, 2: 60} free edges 288
gamma4_aut3888 0 (0, 1, 2) exhausted 0.0 288 []
gamma4_aut3888 1 (0, 3, 6) options {1: 180} -> forced, only itself
gamma4_aut3888 2 (0, 29, 55) options {1: 174, 2: 3, 4: 3} -> forced, only itself
gamma4_aut3888 3 (3, 4, 5) options {1: 156, 2: 24} -> forced, only itself
gamma4_aut3888 4 (3, 30, 57) options {1: 174, 6: 6} -> forced, only itself
new243_tricayley_Z3x4_grids25 line orbits 3
new243_tricayley_Z3x4_grids25 0 (0, 1, 2) options {1: 174, 2: 3, 4: 3} -> forced, only itself
new243_tricayley_Z3x4_grids25 1 (0, 9, 18) options {1: 171, 2: 3, 4: 6} -> forced, only itself
new243_tricayley_Z3x4_grids25 2 (0, 81, 176) options {1: 180} -> forced, only itself
new243_trade_aut108 line orbits 14
new243_trade_aut108 0 (0, 1, 2) options {1: 174, 2: 3, 4: 3} -> forced, only itself
new243_trade_aut108 1 (0, 3, 6) options {1: 180} -> forced, only itself
new243_trade_aut108 2 (0, 9, 18) options {1: 180} -> forced, only itself
new243_trade_aut108 3 (0, 27, 54) options {1: 180} -> forced, only itself
new243_trade_aut108 4 (0, 81, 176) options {1: 180} -> forced, only itself
new243_trade_aut108 5 (0, 116, 231) options {1: 180} -> forced, only itself
new243_trade_aut108 6 (0, 127, 156) options {1: 180} -> forced, only itself
new243_trade_aut108 7 (0, 209, 238) options {1: 180} -> forced, only itself
new243_trade_aut108 8 (3, 4, 5) options {1: 174, 2: 3, 4: 3} -> forced, only itself
new243_trade_aut108 9 (3, 84, 179) options {1: 180} -> forced, only itself
new243_trade_aut108 10 (81, 114, 138) options {1: 171, 2: 3, 4: 6} -> forced, only itself
new243_trade_aut108 11 (81, 126, 226) options {1: 180} -> forced, only itself
new243_trade_aut108 12 (81, 135, 190) options {1: 180} -> forced, only itself
new243_trade_aut108 13 (165, 189, 222) options {1: 171, 2: 3, 4: 6} -> forced, only itself
new243_trade_aut162 line orbits 12
new243_trade_aut162 0 (0, 40, 80) options {1: 180} -> forced, only itself
new243_trade_aut162 1 (0, 41, 79) options {1: 180} -> forced, only itself
new243_trade_aut162 2 (0, 49, 71) options {1: 174, 4: 6} -> forced, only itself
new243_trade_aut162 3 (0, 81, 176) options {1: 180} -> forced, only itself
new243_trade_aut162 4 (0, 95, 162) options {1: 180} -> forced, only itself
new243_trade_aut162 5 (0, 127, 156) options {1: 180} -> forced, only itself
new243_trade_aut162 6 (3, 52, 65) options {1: 174, 4: 6} -> forced, only itself
new243_trade_aut162 7 (3, 84, 179) options {1: 180} -> forced, only itself
new243_trade_aut162 8 (3, 98, 165) options {1: 180} -> forced, only itself
new243_trade_aut162 9 (6, 46, 68) options {1: 174, 4: 6} -> forced, only itself
new243_trade_aut162 10 (6, 87, 173) options {1: 180} -> forced, only itself
new243_trade_aut162 11 (6, 92, 168) options {1: 177, 2: 3} -> forced, only itself
new243_trade_aut108_b line orbits 16
new243_trade_aut108_b 0 (0, 27, 54) options {1: 180} -> forced, only itself
new243_trade_aut108_b 1 (0, 29, 55) options {1: 180} -> forced, only itself
new243_trade_aut108_b 2 (0, 33, 57) options {1: 174, 2: 3, 4: 3} -> forced, only itself
new243_trade_aut108_b 3 (0, 45, 63) options {1: 180} -> forced, only itself
new243_trade_aut108_b 4 (0, 81, 176) options {1: 180} -> forced, only itself
new243_trade_aut108_b 5 (0, 95, 162) options {1: 180} -> forced, only itself
new243_trade_aut108_b 6 (0, 127, 156) options {1: 180} -> forced, only itself
new243_trade_aut108_b 7 (0, 209, 238) options {1: 180} -> forced, only itself
new243_trade_aut108_b 8 (3, 27, 60) options {1: 174, 2: 3, 4: 3} -> forced, only itself
new243_trade_aut108_b 9 (3, 84, 179) options {1: 180} -> forced, only itself
new243_trade_aut108_b 10 (3, 98, 165) options {1: 180} -> forced, only itself
new243_trade_aut108_b 11 (84, 85, 86) options {1: 174, 5: 6} -> forced, only itself
new243_trade_aut108_b 12 (84, 164, 168) options {1: 180} -> forced, only itself
new243_trade_aut108_b 13 (84, 174, 185) options {1: 180} -> forced, only itself
new243_trade_aut108_b 14 (84, 192, 221) options {1: 180} -> forced, only itself
new243_trade_aut108_b 15 (162, 163, 164) options {1: 174, 4: 6} -> forced, only itself
memcap: peak 100 MB, exit 0
````
<!-- END-FILE -->

## IV.11 L1 test: exact block enumeration

### `code/l1_test/enum_block.py`

<!-- BEGIN-FILE path="code/l1_test/enum_block.py" sha256="c0db6393279bb257827244460629c8b923a2a4e944f906953abc7ffc5612f3db" -->
````python
# Exhaustive: all Z/22-invariant rewirings of the edges touching the last 11 vertices, everything else fixed.
# Labels of the 11-block can be shifted (commutes with the group), so the first chosen pair is taken up to shift.
# usage: enum_block.py LANE LANES
import sys, itertools, numpy as np
from collections import Counter
lane, lanes = int(sys.argv[1]), int(sys.argv[2]); N = 99
g = list(map(int, open('gens/z22.gens').read().split())); assert len(g) == 99
L = [tuple(map(int, l.split()[:2])) for l in open('gens/seed1298.edges') if l.strip() and l[0] != '#']; m = min(map(min, L))
A0 = np.zeros((N, N), np.float32)
for a, b in L: A0[a - m, b - m] = A0[b - m, a - m] = 1
assert (A0[g][:, g] == A0).all()
def orbit(x, y):
    M = np.zeros((N, N), np.float32); s = (x, y)
    while True:
        M[x, y] = M[y, x] = 1; x, y = g[x], g[y]
        if M[x, y] and (x, y) in (s, s[::-1]): return M
iu = np.triu_indices(N, 1)
def l1(A): C = A @ A; return int(np.abs(C - 2 + A)[iu].sum())
assert l1(A0) == 1298
base = A0.copy(); base[88:, :] = 0; base[:, 88:] = 0
halves = []; seen = set()
for r in range(88):
    if r in seen: continue
    x = r
    while x not in seen: seen.add(x); x = g[x]
    halves.append((r, 14 - int(base[r].sum())))
print('halves and free degree', halves, flush=True)
inner = []; T = np.zeros((N, N))
for y in range(89, 99):
    if not T[88, y]: M = orbit(88, y); T += M; inner.append(M)
need = 14 - sum(2 * d for _, d in halves); assert need == 2 and len(inner) == 5
opts = []
for r, d in halves: opts.append([sum(orbit(r, 88 + z) for z in c) for c in itertools.combinations(range(11), d)])
sh = lambda c: min(tuple(sorted((z + s) % 11 for z in c)) for s in range(11))
# translation of the 11-block that commutes with g on it
cyc = [88]; 
while g[cyc[-1]] != 88: cyc.append(g[cyc[-1]])
assert len(cyc) == 11; idx = {v: i for i, v in enumerate(cyc)}
r0, d0 = halves[0]; first = [i for i, c in enumerate(itertools.combinations(range(11), d0)) if (lambda k: k == sh(k))(tuple(sorted(idx[88 + z] for z in c)))]
hist = Counter(); n = 0; jobs = [(i, f, j) for i in range(5) for f in first for j in range(len(opts[1]))]
for i, f, j in jobs[lane::lanes]:
    P = base + inner[i] + opts[0][f] + opts[1][j]
    for u in opts[2]:
        Q = P + u; B = np.stack([Q + w for w in opts[3]])
        C = B @ B; e = np.abs(C - 2 + B); v = (e.sum((1, 2)) - np.trace(e, axis1=1, axis2=2)) / 2
        for x in v: hist[int(x)] += 1
        n += len(B)
assert (B.sum(1) == 14).all()
print('lane', lane, 'checked', n, 'lowest', sorted(hist.items())[:4], flush=True)
````
<!-- END-FILE -->

### `code/l1_test/block_proof.py`

<!-- BEGIN-FILE path="code/l1_test/block_proof.py" sha256="e36c8821ebad45362b775ccd63945f12111110b81a330060be307cc710cf6a7d" -->
````python
# Free ALL edge orbits touching the last 11 vertices (plus optional extra set), fix the rest, demand L1 <= 1296.
# INFEASIBLE = proof that no such rewiring beats 1298 within this symmetry.
# usage: block_proof.py GENS INIT secs workers extra   (extra: none | B0 | B1 = also free orbits inside that 44-block)
import sys, os, time
gname, init, secs, wk, extra = sys.argv[1:6]
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cplns_l1.py')).read().split('best = c0; seen')[0]
sys.argv = ["x", gname, init, 'out/bp', '1', '10', '1', secs, wk]
exec(src)
free = {o for o in use if max(orbits[o][0]) >= 88}
blk = lambda x: 0 if x < 44 else 1 if x < 88 else 2
if extra in ('B0', 'B1'): free |= {o for o in use if blk(orbits[o][0][0]) == blk(orbits[o][0][1]) == int(extra[1])}
t = time.time(); st, ob, new = solve(free, cur, 1296, differ=False)
print(os.path.basename(gname), 'free', len(free), 'extra', extra, cp_model.CpSolver().StatusName(st), ob, round(time.time() - t, 1), 's', flush=True)
if new: l1, A, C = evaluate(new); print('L1', l1); save(A, f'out/bp_{os.path.basename(gname)}_{extra}_{l1}.edges')
````
<!-- END-FILE -->

---

# Part V. The extractor

Copy the block below into a file named `extract_handoff.py` (it is also shipped next to this document) and run `python3 extract_handoff.py CONWAY99_HANDOFF_FULL.md out` to write every embedded graph, layer file and source file under `out/`, with checksums verified. `--list` in place of the output folder lists the embedded files without writing.

<!-- BEGIN-FILE path="tools/extract_handoff.py" sha256="af93b3a427298445e8d82c66de65822f9ab800311dd083b28658e59b7c8722b5" -->
````python
#!/usr/bin/env python3
"""Extract the files embedded in the single-file Conway 99 handoff (Python 3 standard library only).

Usage:
  python3 extract_handoff.py CONWAY99_HANDOFF_FULL.md OUTDIR     write every embedded file under OUTDIR
  python3 extract_handoff.py CONWAY99_HANDOFF_FULL.md --list     list embedded files, write nothing

Embedded items are delimited by marker lines, which are HTML comments and so invisible when the Markdown is
rendered. An item is: a line "BEGIN-FILE" or "BEGIN-GRAPH" inside an HTML comment, carrying attributes
(path and sha256; for graphs also n and edges); then a fenced block; then a line "END-FILE" or "END-GRAPH"
inside an HTML comment. For a graph the fenced block holds a graph6 string wrapped over several lines.

The content is everything between the line after BEGIN (the opening fence) and the line before END (the
closing fence). Text files are written back byte for byte. Graphs are stored in graph6 (the nauty format)
and written as edge lists: one edge "u v" per line, vertices 0-based, u < v, sorted. Each sha256 is the hash
of the file as written, and is checked.
"""
import sys, os, re, hashlib

BEGIN = re.compile('^<!-- ' + r'BEGIN-(FILE|GRAPH) (.*) -->\s*$')
END = re.compile('^<!-- ' + r'END-(FILE|GRAPH) -->\s*$')
ATTR = re.compile(r'(\w+)="([^"]*)"')


def graph6_decode(s):
    """graph6 string -> (n, sorted list of edges (u, v) with u < v)."""
    data = [ord(c) - 63 for c in s]
    if data[0] <= 62:
        n, data = data[0], data[1:]
    elif data[1] <= 62:
        n, data = (data[1] << 12) | (data[2] << 6) | data[3], data[4:]
    else:
        raise ValueError('graphs with more than 258047 vertices are not supported')
    bits = []
    for d in data:
        if not 0 <= d <= 63:
            raise ValueError('bad graph6 character')
        bits.extend((d >> k) & 1 for k in (5, 4, 3, 2, 1, 0))
    edges, t = [], 0
    for j in range(1, n):
        for i in range(j):
            if bits[t]:
                edges.append((i, j))
            t += 1
    return n, sorted(edges)


def graph6_encode(n, edges):
    """inverse of graph6_decode (used by the builder and by the self-test)."""
    es = set((min(a, b), max(a, b)) for a, b in edges)
    head = [n] if n <= 62 else [63, (n >> 12) & 63, (n >> 6) & 63, n & 63]
    bits = [1 if (i, j) in es else 0 for j in range(1, n) for i in range(j)]
    bits += [0] * (-len(bits) % 6)
    body = [sum(bits[k + m] << (5 - m) for m in range(6)) for k in range(0, len(bits), 6)]
    return ''.join(chr(63 + x) for x in head + body)


def items(lines):
    i = 0
    while i < len(lines):
        m = BEGIN.match(lines[i])
        if not m:
            i += 1
            continue
        kind, attrs = m.group(1), dict(ATTR.findall(m.group(2)))
        j = i + 1
        while j < len(lines) and not END.match(lines[j]):
            j += 1
        if j == len(lines):
            raise ValueError('no END marker for ' + attrs.get('path', '?'))
        body = lines[i + 2:j - 1]          # drop the opening and closing fence lines
        yield kind, attrs, body
        i = j + 1


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    src, out = sys.argv[1], sys.argv[2]
    lines = open(src, encoding='utf-8').read().split('\n')
    n_ok = n_bad = 0
    for kind, a, body in items(lines):
        if kind == 'FILE':
            text = '\n'.join(body) + '\n'
        else:
            n, edges = graph6_decode(''.join(x.strip() for x in body))
            assert n == int(a['n']) and len(edges) == int(a['edges']), 'graph header mismatch: ' + a['path']
            text = ''.join('%d %d\n' % e for e in edges)
        ok = hashlib.sha256(text.encode('utf-8')).hexdigest() == a['sha256']
        n_ok += ok
        n_bad += not ok
        if out == '--list':
            print(('ok   ' if ok else 'BAD  ') + kind.lower().ljust(6) + a['path'])
            continue
        if not ok:
            print('checksum mismatch, not written: ' + a['path'])
            continue
        path = os.path.join(out, a['path'])
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w', encoding='utf-8', newline='') as f:
            f.write(text)
    print('%d embedded files verified, %d failed' % (n_ok, n_bad))
    sys.exit(1 if n_bad else 0)


if __name__ == '__main__':
    main()
````
<!-- END-FILE -->

---
