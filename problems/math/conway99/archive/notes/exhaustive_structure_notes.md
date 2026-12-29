# Structural notes (coordinator), 23 Dec 2026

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
