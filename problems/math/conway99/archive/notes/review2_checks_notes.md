# Checks of the reviewer's second reply (24 Dec 2026)

Reply: `reviews/REVIEW_2026-12-24b_reply_new_ideas.md`. It answers `reviews/FOLLOWUP_2026-12-24_request_for_new_ideas.md`.
All runs on the laptop, at most 4 processes. Exact arithmetic wherever a result is stated as feasible or infeasible.

## Idea 1: theta series of K (x) A_2 in M_44(Gamma_0(21))

Hand checks of Lemma 1, all correct:
- K is even, K (x) A_2 has level 21, determinant 3^44 7^(2(44-r)), Fricke factor 3^22 7^r.
- dim M_44(Gamma_0(21)) = 116 (index 32, 4 cusps, 2 elliptic points of order 3, genus 1).
- 16 dual zeros (exponents 1..13, 15, 17, 19) from min H >= 14.
- Triangle pair counts per ordered pair: D0 = 7392 - 2P, D1 = 33264 + 6P, D2 = 8316 - 6P, I = 4158.
- Floors at q^4, q^6, q^7, q^8, q^9: 1386; 74844 + 4P; 94248 - 48P; 3|K(8)| + 648648 + 72P; 6669432.
  The q^6 floor undercounts (a prism gives 12 pairs, the reply counts 4). It stays a valid floor.
- Inner product used throughout: <w_b, w_b'> = 3 b.b' - b^T A b' + s s', with sum(b) = 3s. This is 7 P_{-4} = 3I - A + J/9.

Basis (`tensor_theta_basis.py`). No modular forms library on this machine, so the space is built by hand:
- Products of a = theta(A_2) and b = theta([2,1;1,4]) at t, 7t, 3t span only 88 of 116 dimensions.
  Reason: both vanish at the two elliptic points, so their degree-44 products vanish there to order 44.
- Adding weight-3 generators w = b^3 - c^3 (level 3), s = eta(t)^3 eta(7t)^3 and m = eta(t)^7/eta(7t) - 49 eta(7t)^7/eta(t) (level 7) gives rank 116.
- W_3 = +1 part: dimension 59 (the reply guessed 58). W_3 = -1 part: 57.
- Checks: a^3 = b^3 + c^3; b^3 = v + 13 s + 49 v'; Coxeter-Todd theta 1, 0, 756, 4032; A_6 theta 1, 42, 210 and its dual 1, 0, 0, 14.
- Control lattice: 22 copies of [2,1;1,4] (r = 22). Its theta series lies in the + space and the Fricke image reproduces it exactly.

Reviewer's LP (`tensor_theta_lp.py`, z3 exact rationals, unknowns A_0..A_58, y1 = 0, P = 0, nonnegativity to q^119, model checked to q^319):

| r | 4 | 8 | 12 | 16 | 18 | 20 | 24 | 28 | 32 | 34 | 36 | 38 | 40 | 42 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| result | unsat | unsat | unsat | unsat | sat | sat | sat | sat | sat | sat | sat | sat | sat | sat |

- The reply's own control, "r = 32 must return UNSAT", comes back SAT.
- At r = 16 it is unsat with y1 and P free too. Without the floors it is sat at r = 16, so the floors do bite, but only 22 ranks below where it matters.
- Models are far from the floors: at r = 38, A_4 = 108,510 (floor 1,386), A_8 = 3.9e10 (floor 6.5e5; Davis's floor would be 4.8e6). The r = 38 model has B_14..B_23 = 0, so it already sits on the face min H >= 22.

Ordinary theta series alone (`tensor_theta_joint.py --only1`, M_22(Gamma_0(7)), dim 15, six dual zeros, floors 462, 24948, 1386): unsat for r <= 26, sat from r = 28.

Coupled system (`tensor_theta_joint.py`): both series, with the exact links A_n >= 3 N_K(n), B_n >= 3 N_H(n), B_n = 3 N_H(n) for n = 14..20, A_4 = 3 N_K(4).
A first run reported unsat everywhere in 0.1 s. That was my bug (the link was also imposed at n = 0). Results after the fix:

| r | 38 | 40 | 42 |
|---|---|---|---|
| result | sat | sat | sat |
| time | 806 s | 768 s | 696 s |
| model: norm-4 vectors in K | 30,655 | 47,184 | 1,392 |

All three models pass the exact check to q^317.

Lower ranks of the coupled system: unsat at r = 26, sat at r = 28, 30, 32, 34, 36 (each model checked exactly to q^317). The coupled system starts excluding at exactly the same rank as the ordinary theta series alone (unsat up to 26, sat from 28), so the coupling adds no rank.

Conclusion: the pair information in K (x) A_2 adds nothing at ranks 38, 40, 42, alone or coupled. Every graph input enters as a floor, and the system meets floors by adding short vectors. Alone it excludes r <= 16, weaker than the ordinary theta series (r <= 26). The D_4 version has the same shape (floors and dual zeros in a space twice as large) and was not run.

## Idea 2: rooted search on Gr(30,70)

Hand checks of Lemma 2, correct:
- Spectrum of the non-neighbour graph: 12, 0^7, -2^6, -4^30, 3^40. Matches the subconstituent rule (local eigenvalue x gives r + s - x).
- Bbase computed numerically from No has exactly the six entries in the reply: 5/2, 0, -1/4, -1/8, 1/8, 1/4.
- Dimension 30 * 40 = 1200.

Errors in the reply's control list:
- Gewirtz: the -4 multiplicity in the non-neighbour graph is 20 - 10 = 10, so the manifold is Gr(10,35), dimension 250 (reply: Gr(11,35), 264).
- Brouwer-Haemers srg(81,20,1,6): the -7 multiplicity is 20 - 20 = 0. Given No, the non-neighbour graph is forced and there is nothing to optimise (reply: Gr(10,40), dimension 300). It is not a test.
- srg(35,16,6,8) and Brouwer-Haemers need No taken from a known graph. Fair controls are the ones where No is forced by the parameters, as at 99: Hoffman-Singleton, Gewirtz, and srg(243,22,1,2).

Runs (`rooted_grassmann.py`: L-BFGS from random starts; `rooted_variants.py`: annealed Langevin, and reflect-reflect on the same two sets):

| graph | manifold | solutions with this root | L-BFGS | annealed | reflect-reflect |
|---|---|---|---|---|---|
| Petersen | Gr(1,3) | | 20 of 20 | | |
| Hoffman-Singleton | Gr(14,35), dim 294 | 720^7, about 1e20 | 9 of 200 | 8 of 180 | 0 of 40 |
| Gewirtz | Gr(10,35), dim 250 | 2,520 | 1 of 20,000 | 0 of 300 | 0 of 20 |
| srg(243,22,1,2) | Gr(88,198), dim 9680 | | 0 of 8, final F 224 to 226 | | |
| Conway 99 | Gr(30,70), dim 1200 | at most 645,120 per graph and root | 0 of 300, final F 45.1 to 48.4 | | |

- The method is real: it finds Hoffman-Singleton and, once, Gewirtz. Gradient descent on the manifold beats reflect-reflect here, as the reply claimed.
- The success rate falls with the number of solutions: 4.5 percent with 1e20 solutions, 5e-5 with 2,520.
- At 243, where graphs exist, every start ends in the same narrow band of F, far from zero. The same happens at 99. So a failed search at 99 says nothing, and nothing here suggests a search would succeed.
- By the reply's own rule (must pass the controls before compute is spent at 99) this stops here.

## Other statements in the reply

- Tensor norm: sum over ordered triangle pairs of the permanent of the 3x3 block of 63 P_{-4} is 7,442,820 - 1,458 P. Recomputed by hand (permanents 26304, 312, 6, -12, 51, -534 for same, I, D0, D1, D2, prism). Gives P <= 5104. Correct and weak.
- Flattening rank 99 over every field: correct (every vertex is the third vertex of some edge's triangle).
- dim M_16(Sp_4(Z)) = 4: correct by Igusa's generators.
- Not checked: the shift formula for f on H_1, the Z/49 middle-space involution, the Akiyama comparison, the edge-residual determinant factors 23, 41, 47.
- "Single missing statement": an upper bound below 269 pairs on non-triangle norm-4 vectors of K at r = 42. This is the same gap as in the first review (a ceiling to meet the Healy-Gardner floor). The reply does not supply it.
- The reply does not mention arithmetic tensor geometry (section 8 of our brief).
