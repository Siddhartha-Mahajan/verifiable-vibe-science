# The Lollipop Problem (`OEIS A389624`)

**Status:** Solved, preprint published, and full Lean 4 formalization verified  
**Dedicated Repository (paper, ancillary checks, and Lean 4 proof):** https://github.com/Siddhartha-Mahajan/lollipop-problem-formalization

---

## Problem & Exact Formula

A **lollipop** (or qoppa) is a circle in the plane together with a single outward radial ray starting at one point of the circle. `OEIS A389624` asks for the maximum number of planar regions $a(n)$ formed by an arrangement of $n$ lollipops of arbitrary sizes and orientations.

For every integer $n \ge 0$, the exact maximum is:

$$a(n) = 4\binom{n}{2} + S(n) + n + 1 = \left\lfloor \frac{97 n^2}{32} \right\rfloor - n + 1 - \chi(n), \qquad S(n) = \left\lfloor \frac{33 n^2}{32} \right\rfloor - \chi(n),$$

where $\chi(n) = 1$ if $n \bmod 16 \in \{1, 2, 8, 14, 15\}$ and $\chi(n) = 0$ otherwise. This proves that the perturbed four-cluster construction built from Jonas Karlsson's 4-lollipop arrangement is optimal for every $n$.

---

## How It Played Out

I first saw the lollipop problem in Brady Haran and Neil J. A. Sloane's Numberphile YouTube video ([*The Unsolved Lollipop Problem*](https://www.youtube.com/watch?v=v8e-tYey7ts)) and the companion Cutler, Karlsson, and Sloane paper (*Cutting a Pancake with an Exotic Knife*, [`arXiv:2511.15864`](https://arxiv.org/abs/2511.15864)), where only $a(0) \dots a(4)$ were known.

I started pushing on the small-n bounds with AI and sent the first improvements to **Neil Sloane**. He wrote back and told me about **Matthias Paulsen's** human proof ([`math.mp42.de/lollipop/`](https://math.mp42.de/lollipop/)), which introduced *intriguing* pairs and had already pinned down $a(5), a(6), a(7)$, and $a(10)$. Steering the AI with Paulsen's obstruction produced a two-graph refinement (`arXiv:2606.06064`, with Paras Chopra, June 2026) that settled $a(8), a(9), a(11) \dots a(17)$ and $a(19) = 1076$, which Paulsen added to `OEIS A389624`.

Pushing a bit further gave the exact formula for every $n \ge 0$ in a full paper (*The Maximum Number of Regions Formed by $n$ Lollipops*, with Paras Chopra). Turning that into an unconditional **Lean 4** proof took much longer: early runs closed the combinatorial and algebraic core quickly, but could not get through the planar topology, Jordan curve, and carrier-cutting layers, leaving geometric assumptions open. Coming back to it in October 2026, later runs finally closed the topology pipeline unconditionally (collars, local sides, sphere/hat arcs, and exact split chains), and in December we cleaned up and shortened the Jordan curve development and numbered proof tree after two referee reports. Neil Sloane linked the completed formalization on `OEIS A389624` on Dec 14, 2026.

---

## Proof Architecture & Formal Verification

1. **Planar topology & region decomposition:** Compactifying at $\infty$ bounds the region count by $n + 1 + \sum_{i < j} q(L_i, L_j)$ (counting connected components of compactified pair intersections not containing $\infty$), with equality for generic arrangements, formalized over a bundled `JordanCurveTheorem/` library.
2. **Pair geometry & forced obstructions:** Two geometric relations, *close* pairs (no 4 lollipops can pairwise avoid them) and *intriguing* pairs (Paulsen; no 5 lollipops can pairwise avoid them), control the exact savings in $q(L_i, L_j)$.
3. **Weighted extremal optimization:** Combining the two forbidden-clique obstructions reduces maximizing $\sum q$ to a weighted Turán / Zykov-compression problem whose exact optimum matches the cluster lower bound $S(n)$ for every $n$.
4. **End-to-end Lean 4 audit:** All **19 numbered results** in `Lollipop/` are checked by `Lollipop/NumberedAxiomAudit.lean` with **zero `sorry`, `admit`, or custom axioms**, depending strictly on `[propext, Classical.choice, Quot.sound]`.

---

## Publications, Registries & Recognition

- **Numberphile Video:** Brady Haran & N. J. A. Sloane, [*The Unsolved Lollipop Problem*](https://www.youtube.com/watch?v=v8e-tYey7ts) (YouTube, June 2026)
- **Preprint:** [`arXiv:2606.06064`](https://arxiv.org/abs/2606.06064) (*A Two-Graph Refinement of Paulsen's Lollipop Bounds*, with Paras Chopra)
- **Matthias Paulsen's page:** https://math.mp42.de/lollipop/
- **OEIS Sequence:** [`A389624`](https://oeis.org/A389624) (updated by N. J. A. Sloane, Dec 14, 2026)
- **Wolfram MathWorld:** [Lollipop Problem](https://mathworld.wolfram.com/LollipopProblem.html)
- **Journal of Integer Sequences:** Credited in Vol. 29, Article 26.4.5 ([`arXiv:2511.15864`](https://arxiv.org/abs/2511.15864))
- **Palomar Registry:** Cited as both mathematical source and related formalization in [`PALOMAR-2026-12-12-000018`](https://palomar-registry.org/entry.html?id=PALOMAR-2026-12-12-000018&version=1) (`vltanh/lean4-lollipop`).
