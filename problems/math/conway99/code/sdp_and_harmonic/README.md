# SDP, Modular Forms, Grassmannian & Structural Analysis Scripts

Exact computer checks of the full-problem obstructions and external review proposals (December 2026).

## Subfolders

- **`triangle_sdp/`** — 2-point Delsarte (`delsarte.py`), Bachoc–Vallentin 3-point SDP (`bvcore.py`, `bvsolve.py`, `bv3.py`, `run99.py`, `ranges99.py`), refined identity SDP (`refined.py`), and simultaneous 3-eigenspace SDP (`refined_multi.py`) with `srg(243)` positive controls (`control243.py`, `refined_control.py`).
- **`harmonic/`** — `review_test.py` running `r = 42` dual-side checks (`y_1 = 0`, Lemma 3 / flat caps) on top of Cinna Davis's `harmonic_theta.py` (`1337isnot1337/conway-99`, commit pinned in `third_party/SOURCE_COMMIT`; see [`harmonic/README.md`](harmonic/README.md) to fetch the upstream files, which are not redistributed under MIT).
- **`review2_checks/`** — Exact rational basis and `z3` LP for the tensor-product Siegel pullback $K \otimes A_2 \in M_{44}(\Gamma_0(21))^{+_3}$ (`tensor_theta_basis.py` generates `basis.pkl` in CWD, then `tensor_theta_lp.py` and `tensor_theta_joint.py` load it), plus smooth Riemannian L-BFGS / annealed Langevin / RRR optimization on the rooted Grassmannian $\mathrm{Gr}(30, 70)$ (`rooted_grassmann.py`, `rooted_variants.py`).
- **`structure/`** — Exact closure spectrum, residual ranks, $\mathbb{F}_7$ rank-38 squeeze analysis, Hermite bounds, and `srg(243)` replay (`f7rank.py`, `r38_exact.py`, `residual.py`, `hermite.py`, `field_supports.py`, `ext_core.py`, `pairs.py`, `replay243.py`, `identities.py`). Note: `srg(243,22,1,2)` `.edges` control graphs for `replay243.py`, `control243.py`, and `refined_multi.py control` are passed via CLI and not bundled here.

Dependencies: `numpy`, `scipy`, `cvxpy`/`scs` (or `clarabel`), `z3-solver`, `python-flint`, `pynauty`.
