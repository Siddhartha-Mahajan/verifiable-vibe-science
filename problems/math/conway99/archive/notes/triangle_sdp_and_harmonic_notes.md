# Triangle-code SDP and harmonic theta checks (23 Dec 2026)

These are the two "bounded falsification" tests suggested in the agy review. Neither one rules anything out.

## Setup

w_t = sqrt7 * E_{-4} * 1_t for each of the 231 triangles. The Gram is 4I - Z, where Z = 2A3 + A2 - A0 (A_k marks disjoint pairs with k edges between them). The Gram equals 21 times a rank-44 projection. Entries: 4 on the diagonal, 0 for intersecting pairs, 1-k for disjoint pairs with k edges between them. Each triangle has 18 intersecting, 32-p D0, 144+3p D1, 36-3p D2 and p D3 (prism) partners. At P=0 the vectors form a 3-distance set (cosines 1/4, 0, -1/4) and a spherical 2-design in R^44. It is not "tight".

## Results

1. 2-point Delsarte, exact (delsarte.py). At P=0 every Gegenbauer sum for k>=3 is about 1, which is what random points give. The check only excludes P>=1156, and n3+3P=4158 with n3>=708 already gives P<=1150.
2. Bachoc-Vallentin 3-point SDP (bvcore.py, bvsolve.py, run99.py, ranges99.py). Feasible at P=0 for degrees 6-14 (slack t* about 1e-8). The feasible ranges of all 10 triple classes are identical at degrees 10 and 14, so the hierarchy saturates.
3. Refined SDP (refined.py). Relation types I/D0/D1/D2. It adds the exact per-pair identities L G = 0, G^2 = 21 G and E G = -12 G (E = N^T A N), plus the exact counts x(I,I,I)=20790, x(I,I,D0)=0, x(I,I,D1)=33264, x(I,I,D2)=16632 (from the point stars, with P=0). Feasible at degrees 10 and 16 (t* about 1e-9).

Controls: random point sets give PSD BV blocks. On twin243 (srg(243,22,1,2), 891 triangles in the 110-dim -5 eigenspace), the true triple counts give PSD blocks. The G^2 and E G identities hold exactly, and L G = 3G there (the general form is L G = (t+s-3) G, which is 0 for Conway). The full refined pipeline on the true marginals returns feasible (t* = 1e-8). Bug found and fixed on the way: the unnormalised identity is G^2 = (N g0/dim) G, not (N/dim) G.

## Harmonic theta (../harmonic_run)

This used 1337isnot1337's harmonic_theta.py, copied unchanged (commit in third_party/SOURCE_COMMIT). Per shell, it has nonnegative counts of frame-vector/lattice-vector inner products. Their zonal sums of degree h must match cusp forms of weight 22+h on Gamma0(7) at both cusps, together with the scalar level-7 constraints. The control r=32 is unsat, as it must be. Degree 4 (weight 26) with the triangle family is sat at r=34, 36, 38, 40, 42. Degrees 4-10 with all four families (triangle, point, edge, nonedge; order 16) are sat at r=38, 40, 42. Order 24 at r=38 is also sat. So harmonic theta in this form does not get past the Healy-Gardner barrier.

Not run: Venkov / genus-2 Siegel forms, and vector-valued forms on the det-126 lattice. Each of those is a separate project, not a quick check.

## Checks of the external review (24 Dec 2026)

Review text: `../../reviews/REVIEW_2026-12-24_of_handoff.md`. What was checked, and what came out.

1. Review item 3a, the "1-hour kill test" (refined_multi.py). The same triple counts must give PSD Bachoc-Vallentin blocks in all three eigenspaces of N^T N: V_{-4} (dim 44), V_3 (dim 54) and ker N (dim 132). The review's inner products are right: V_3 gives (I, D0, D1, D2) = (70, -18, -7, 4)/180, ker N gives (-1/6, -1/20, 1/120, 1/15). Control: on twin243 the closed forms match the numeric projectors to 1e-15, the true triple counts pass (t* = 1e-9), free feasibility t* = 1e-7. Conway at P=0 with all three blocks: feasible at degrees 4, 6, 10, 14 (t* between 7e-11 and 2e-9), and for every subset of the three blocks at degree 10. So this test rules nothing out.
2. Review section 2, closure rank over F7. The formula dim ker_F7(Q_L) = 2 + dim ker_F7(3I - S) holds on all 30 benchmark layers. The four connected layers of rank 35 (r02, r08, r09, q02) are exactly the connected ones with 7 dividing the number of spanning trees of S. This replaces our empirical remark in ../structure/NOTES.md item 11 by a proved statement.
3. Review lemmas 1 and 2 (norm at least 22 in H outside L; coordinates of norm-28 fields at most 2 in absolute value, of norm-42 fields at most 3): proofs checked by hand, correct. Healy-Gardner Theorem 4.2 (32 y1 + y2(0) >= 238 at r = 42) is in the paper as quoted. It is a lower bound, it is unrefereed, and it uses Beckmann's unrefereed lemma U >= 0.
4. Review idea 1 inside the harmonic system we have (../harmonic_run/review_test.py, patches applied in memory to the unchanged third-party script; r = 42, order 16, degrees 4-10, all four frames):
   - baseline: sat, and the model found already has y1 = 0, prism count 0, and every class-0 norm-4 vector flat (no coordinate +-2). So the review's type classification (its lemma 3, even in the strongest "all flat" form) cannot make this system infeasible.
   - y1 = 0 and no class-0 norm-4 vectors at all: sat. This system does not force the norm-28 fields. It does force 1000 norm-4 vectors in K in total (462 triangles plus 538 others), matching Healy-Gardner Corollary 4.4, but they can all sit in the classes +-1.
   The 238 floor therefore rests on the five-glue system of Healy-Gardner and Beckmann, which we have not reproduced. Even if it holds, the review gives no upper bound to set against it. A packing bound cannot supply one: thousands of norm-4 vectors with inner products in {0, +-1, +-2} fit in 44 dimensions.

Not checked: the review's lemma 3 case analysis in detail, the S_opp trace formulas (3c), the anchor table counts for non-edges and 4-cycles.
