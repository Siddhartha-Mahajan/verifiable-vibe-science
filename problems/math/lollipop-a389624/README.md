# The Lollipop Problem (`OEIS A389624`)

**Status:** Solved, published preprint & Lean 4 formalization verified  
**Dedicated Repository (paper, ancillary checks & full Lean 4 proof):** https://github.com/Siddhartha-Mahajan/lollipop-problem-formalization

---

## Problem & Exact Formula

A **lollipop** is a circle in the plane together with a single outward radial ray starting at one point of the circle. The problem (`OEIS A389624`) asks for the maximum number of planar regions $a(n)$ formed by an arrangement of $n$ lollipops.

In *The Maximum Number of Regions Formed by $n$ Lollipops* (Siddhartha Mahajan & Paras Chopra, [`arXiv:2606.06064`](https://arxiv.org/abs/2606.06064)), we prove that for every integer $n \ge 0$:

$$a(n) = 4\binom{n}{2} + S(n) + n + 1 = \left\lfloor \frac{97 n^2}{32} \right\rfloor - n + 1 - \chi(n), \qquad S(n) = \left\lfloor \frac{33 n^2}{32} \right\rfloor - \chi(n),$$

where $\chi(n) = 1$ if $n \bmod 16 \in \{1, 2, 8, 14, 15\}$ and $\chi(n) = 0$ otherwise — proving that the perturbed cluster construction built from Karlsson's 4-lollipop configuration is exact for every $n$.

---

## Proof Architecture & Formal Verification

1. **Planar topology & Euler-type region decomposition:** Compactifying at $\infty$ bounds the region count by $n + 1 + \sum_{i < j} q(L_i, L_j)$ (counting connected components of compactified pair intersections not containing $\infty$), with equality for generic arrangements, formalized cleanly over a bundled `JordanCurveTheorem/` library.
2. **Pair geometry & forced obstructions:** Two geometric relations — *close* pairs (which no 4 lollipops can pairwise avoid) and *intriguing* pairs (introduced by Paulsen; no 5 lollipops can pairwise avoid) — govern the exact savings in $q(L_i, L_j)$ per pair.
3. **Extremal graph optimization:** Combining the two forbidden-clique obstructions reduces maximizing $\sum q$ to a Turán/weighted-graph optimization problem whose exact maximum matches the cluster lower bound $S(n)$ for every residue mod 16.
4. **End-to-end Lean 4 formalization:** All **19 numbered results** of the paper are formalized in `Lollipop/` and checked by `Lollipop/NumberedAxiomAudit.lean` with **zero `sorry`, `admit`, or custom axioms** — every result depends strictly on `[propext, Classical.choice, Quot.sound]`.

---

## Publications, Registries & Recognition

- **Preprint:** [`arXiv:2606.06064`](https://arxiv.org/abs/2606.06064) (Siddhartha Mahajan & Paras Chopra)
- **OEIS Sequence:** [`A389624`](https://oeis.org/A389624) (updated by N. J. A. Sloane, Dec 14, 2026)
- **Wolfram MathWorld:** [Lollipop Problem](https://mathworld.wolfram.com/LollipopProblem.html)
- **Journal of Integer Sequences:** Credited in Vol. 29 ([`arXiv:2511.15864`](https://arxiv.org/abs/2511.15864))
- **Palomar Registry:** Cited as both mathematical source and related formalization in [`PALOMAR-2026-12-12-000018`](https://palomar-registry.org/entry.html?id=PALOMAR-2026-12-12-000018&version=1) (`vltanh/lean4-lollipop`).
