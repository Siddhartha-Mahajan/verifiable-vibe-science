# Long-Legged A's (`OEIS A397182`)

**Status:** Solved, published on OEIS & unconditional Lean 4 formalization verified  
**Dedicated Repository (full Lean 4 proof & `b397182.txt`):** https://github.com/Siddhartha-Mahajan/a397182-full-formalization

---

## Problem & Exact Formula

A **constrained long-legged A** consists of an apex $P \in \mathbb{R}^2$, two equal-length positively oriented leg rays $\{P + t u : t \ge 0\}$ and $\{P + t v : t \ge 0\}$ ($\|u\| = \|v\|$, $\det(u, v) > 0$), and the crossbar segment joining $P + s u$ to $P + s v$ ($s > 0$). `OEIS A397182` asks for the maximum number of planar regions formed by $n$ such shapes.

For every natural number $n \ge 0$, the exact maximum (Siddhartha Mahajan & Paras Chopra) is:

$$a(n) = 7\binom{n}{2} + \left\lfloor \frac{n^2}{4} \right\rfloor + 2n + 1 = \left\lfloor \frac{15n^2 - 6n + 4}{4} \right\rfloor.$$

---

## Proof Architecture & Formal Verification

1. **Local eight-crossing geometry (`Proposition 2.2`):** Proves in exact affine coordinates (transporting the equal-leg condition through the Gram matrix $\begin{pmatrix}1 & g \\ g & 1\end{pmatrix}$) that any two constrained A's cross at most 8 times, and that an 8-crossing pair always omits one mixed (leg–crossbar) incidence.
2. **Three-object triangle obstruction:** Converts each mixed missing incidence into an oriented cotangent interval for the two symmetry axes; an exact three-vector cotangent identity rules out any triangle of pairwise 8-crossing A's, capping the 8-crossing pairs at Mantel's bound $\lfloor n^2/4 \rfloor$.
3. **Explicit rational lower construction:** Splits $n$ A's into a narrow family and a wide nested family (8 crossings across families, 7 within each family), proved via exact rational tangent-half-angle charts and open-chamber perturbation — zero floating-point evidence.
4. **Unconditional degenerate upper bound:** Unlike proofs that assume any degenerate arrangement can be perturbed generically without losing regions, the Lean upper bound works directly on connected components of actual carrier intersections in $\mathbb{R}^2$ (`A397182.Manuscript.Theorem_1_1.proof`).
5. **Scale & audit:** **185 Lean 4 modules** (~**77,580 lines of Lean**, 3,403 `lake` build jobs), self-contained with **zero `sorry`, `admit`, or custom axioms** — strictly `[propext, Classical.choice, Quot.sound]`.

---

## Recognition & Links

- **OEIS Sequence:** [`A397182`](https://oeis.org/A397182) (approved & published Oct 28, 2026; `b397182.txt` through `9999`)
- **OEIS Wiki:** Featured on [`A400K Winners`](https://oeis.org/wiki/A400K_Winners)
- **Wolfram Community Staff Picks:** Highlighted (*Honorable Mention*) in *Winners of the OEIS 400K milestone contest* ([Wolfram Cloud notebook](https://www.wolframcloud.com/obj/12e18cbc-164e-4c01-9b5f-3b2f3fd9b3c5)).
