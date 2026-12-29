# Condensed Summary of External Mathematical Reviews (Dec 22 & Dec 24, 2026)

During this investigation, we circulated detailed handoffs to external review models on **22 Dec 2026** (two independent reviews) and **24 Dec 2026** (review of the full handoff + a follow-up asking for new ideas after our tests). Full verbatim texts are preserved in [`archive/reviews/`](archive/reviews/); below are the main structural conclusions and what our computer checks actually confirmed or falsified.

---

## 1. Core Diagnosis (Consensus Across All Reviews)

1. **Why every local, SDP, and scalar modular-form method stalls:** The pseudorandom parameter regime `(r = 42, P = 0, G = 0, |Aut| = 1)` behaves like a generic tree-like locally linear graph and satisfies every known low-order moment relaxation, mirroring how Djematene's asymmetric `srg(243,22,1,2)` graphs lose prisms and climb toward maximal modular rank.
2. **Why scalar theta series hit a brick wall at `r >= 38`:** For the glued $(-4)$-eigenlattice $H = E_{-4} \cap (\mathbb{Z}^{99} + \frac{1}{3}\mathbb{Z}\mathbf{1})$ ($\det H = 7^r$) and dual-rescaled lattice $K = \sqrt{7} H^*$ ($\det K = 7^{44-r}$), increasing $r$ by $2$ divides $\det K$ by $49$ and shrinks the Fricke scaling factor in $\Theta_H(-1/(7\tau)) = -7^{(44-r)/2}\tau^{22}\Theta_K(\tau)$ by $7\times$ per step (`343, 49, 7` for `r = 38, 40, 42`). At `r = 42`, $\det K = 49$ (or `441 = 9 · 49` for the unglued lattice dual $\sqrt{7} L_{-4}^*$) is tiny for rank 44, so the Eisenstein volume term swamps combinatorially forced short vectors.
3. **Why local-anchor enumeration obeys a conservation law:** Enlarging the pinned local anchor shrinks residual dimension while exploding the number of anchor isomorphism classes by roughly the same factor, holding total work near $\sim 10^{23}$ at `r = 40, 42`.
4. **Why the "floors, no ceilings" wall blocks `r = 42`:** Every graph-combinatorial input enters modular-form LPs as a *lower bound* (floor) on shell counts; without an upper bound (ceiling) on non-triangle norm-4 vectors in $K$ to meet Healy–Gardner's floor, the LP satisfies any floor by adding extra short vectors.

---

## 2. Specific Proposals & Exact Outcome of Our Checks

| Proposal (Source Review) | Claimed Leverage | Verification Outcome (Exact) |
|---|---|---|
| **3-eigenspace Bachoc–Vallentin SDP on 231 triangles at `P = 0`** *(Dec 22 & Dec 24 #3a)* | Simultaneous PSD blocks in `V_{-4}` (44), `V_3` (54), `ker N` (132) might kill `P = 0`. | **Checked & falsified** (`refined_multi.py`): closed forms match `twin243` to `1e-15`, but Conway 99 at `P = 0` stays feasible through degree `14` (`t* ~ 1e-9`). |
| **Degree 4–10 harmonic theta series on `Gamma_0(7)`** *(Dec 22)* | Pure cusp forms cancel the Eisenstein volume term. | **Checked & falsified** (`harmonic/review_test.py`): control `r = 32` is `UNSAT`, but `r = 38, 40, 42` stay `SAT` with all 4 frames through degree `10`, order `24`. |
| **Exact closure $\mathbb{F}_7$-rank formula & Schur equations** *(Dec 24 #2)* | $\dim\ker_{\mathbb{F}_7}(Q_L) = 2 + \dim\ker_{\mathbb{F}_7}(3I - S)$; 5 global Schur-complement equations on $R = U \Lambda U^\top$. | **Confirmed** across all 30 benchmark layers (`r02, r08, r09, q02` are exactly the connected layers with `7 \| tau(S)`). Still does not break the `1.4 × 10^11` census. |
| **Dual-side attack at `r = 42` on `L_{0,18}` (`32 y_1 + y_2^(0) >= 238`, so `y_2^(0) >= 238` when `y_1 = 0`)** *(Dec 24 #1)* | Lemmas 1–2 (`min(H \ L) >= 22`, `max|z_i| <= 2` on norm-28 fields) + 3-type classification of `L_{0,18}` (Types 0, 1, 2). | **Lemmas 1–2 confirmed by hand.** Inside our harmonic system (`review_test.py`), `r = 42` stays `SAT` even with `y_1 = 0` and zero class-0 norm-4 vectors (`538` extra norm-4 vectors sit in `±1` classes). Missing ingredient remains an upper bound `< 269` pairs on non-triangle norm-4 vectors. |
| **Tensor-product Siegel pullback `K ⊗ A_2` in `M_44(Gamma_0(21))^{+_3}`** *(Dec 24b Idea 1)* | Squared Fricke factor `7^(44-r)` + 16 dual zeros + quadratic pair floors might kill `r = 34, 36, 38, 40`. | **Checked & falsified** (`tensor_theta_*.py`): exact lemmas hold (actual `W_3 = +1` dim is `59`, not `58`), but exact `z3` LP is `SAT` from `r = 18` alone and `SAT` from `r = 28` coupled (`r = 38, 40, 42` models verified to `q^317`). Fails its own `r = 32` control. |
| **Smooth quartic minimization on rooted `Gr(30, 70)`** *(Dec 24b Idea 2)* | Exact spectral & rooted-incidence manifold (dim `1,200`) avoids 2-switch traps and eigendecompositions. | **Checked & stalled** (`rooted_grassmann.py`): Lemma 2 is exact; L-BFGS solves Hoffman–Singleton (`9/200`) and once Gewirtz (`1/20,000`, actual `Gr(10,35)` not `Gr(11,35)`), but gets `0/8` on `srg(243)` (`F = 224–226`) and `0/300` on Conway 99 (`F = 45.1–48.4`). *(Also corrected review's Brouwer–Haemers `srg(81)` control, which has dim 0 once `N_0` is fixed.)* |

---

## 3. Genuine Open Mathematical Gates Remaining

1. **A ceiling on short dual vectors in `K` at `r = 42`:** Turning Healy–Gardner's lower bound (`32 y_1 + y_2^(0) >= 238`, itself depending on unrefereed Beckmann `U >= 0`) into a contradiction requires a combinatorial *upper bound* on non-triangle norm-4 vectors in `K` (the single missing statement identified by the Dec 24b review).
2. **Untested modular / cohomological lanes:**
   - Venkov harmonic identities & genus-2 Siegel forms on `harrisonpedrero`'s rank-32 unimodular gluing $\Lambda_{32}$ ($\dim M_{16}(\mathrm{Sp}_4(\mathbb{Z})) = 4$), and Borcherds vector-valued forms on the `det = 126` extension $\tilde{H}$.
   - 4th-moment / frustration analysis of the signed 693-edge opposite-in-4-cycle operator $S_{\mathrm{opp}}$ (review formula $\mathrm{tr}(S_{\mathrm{opp}}^3) = 6P$, unchecked by us, implying $P = 0 \iff G_{\mathrm{opp}}$ is triangle-free).
3. **Separating `v = 99` from `v = 243`:** Any new relaxation must inject structure that genuinely distinguishes `srg(99, 14, 1, 2)` from the existing `srg(243, 22, 1, 2)` family; otherwise averaged relaxations remain feasible by design.
