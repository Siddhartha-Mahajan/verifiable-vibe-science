# Long-Legged A's (`OEIS A397182`)

**Status:** Solved, published on OEIS, and unconditional Lean 4 formalization verified  
**Dedicated Repository (full Lean 4 proof & `b397182.txt`):** https://github.com/Siddhartha-Mahajan/a397182-full-formalization

---

## Problem & Exact Formula

A **constrained long-legged A** consists of an apex $P \in \mathbb{R}^2$, two equal-length positively oriented leg rays $\{P + t u : t \ge 0\}$ and $\{P + t v : t \ge 0\}$ ($\|u\| = \|v\|$, $\det(u, v) > 0$), and the crossbar segment joining $P + s u$ to $P + s v$ ($s > 0$). `OEIS A397182` asks for the maximum number of planar regions formed by $n$ such shapes.

For every natural number $n \ge 0$, the exact maximum is:

$$a(n) = 7\binom{n}{2} + \left\lfloor \frac{n^2}{4} \right\rfloor + 2n + 1 = \left\lfloor \frac{15n^2 - 6n + 4}{4} \right\rfloor.$$

---

## How It Played Out

I ran into this problem through the same Numberphile / pancake-cutting YouTube videos and Cutler, Karlsson, and Sloane paper (*Cutting a Pancake with an Exotic Knife*, [`arXiv:2511.15864`](https://arxiv.org/abs/2511.15864), Table 6) that got me started on lollipops. When Neil Sloane added `OEIS A397182` on July 4, 2026, only $a(0) \dots a(3)$ were exact, with $54 \le a(4) \le 55$ and $85 \le a(5) \le 87$ still open.

Pushing on it with AI right after the lollipop bounds, the models found the core structure quickly: two constrained A's cross at most 8 times, no three can pairwise cross 8 times (giving Mantel's bound $\lfloor n^2/4 \rfloor$), and a balanced narrow-plus-wide rational family hits that bound for every $n$. The hard part was pushing the **Lean 4** formalization to be genuinely unconditional. Early finite Jordan-cycle attempts broke down on unbounded A-carriers (cycles through infinity) and degenerate contacts (overlapping segments, parallel legs, endpoint hits), and instead of assuming degenerate arrangements could be generically perturbed without losing regions, the AI came up with a direct connected-components carrier-intersection upper bound that closed every case in 185 Lean modules (~77,580 lines) by late July.

I submitted the formula, proof (manuscript with Paras Chopra), and `b397182.txt` (to $n = 9999$) to OEIS in August 2026. It was published on Oct 28, 2026, picked for the OEIS `A400K Winners` list, and featured in Wolfram Community Staff Picks.

---

## Proof Architecture & Formal Verification

1. **Local eight-crossing geometry (`Proposition 2.2`):** Proves in exact affine coordinates (transporting the equal-leg condition through the Gram matrix $\begin{pmatrix}1 & g \\ g & 1\end{pmatrix}$) that any two constrained A's cross at most 8 times, and that an 8-crossing pair always omits one mixed (leg-crossbar) incidence.
2. **Three-object triangle obstruction:** Converts each mixed missing incidence into an oriented cotangent interval for the two symmetry axes; an exact three-vector cotangent identity rules out any triangle of pairwise 8-crossing A's, capping the 8-crossing pairs at Mantel's bound $\lfloor n^2/4 \rfloor$.
3. **Explicit rational lower construction:** Splits $n$ A's into a narrow family and a wide nested family (8 crossings across families, 7 within each family), proved via exact rational tangent-half-angle charts and open-chamber perturbation, with zero floating-point evidence.
4. **Unconditional degenerate upper bound:** Instead of assuming an arbitrary degenerate arrangement can be perturbed generically without losing regions, the Lean upper bound works directly on connected components of actual carrier intersections in $\mathbb{R}^2$ (`A397182.Manuscript.Theorem_1_1.proof`).
5. **Scale & audit:** **185 Lean 4 modules** (~**77,580 lines of Lean**, 3,403 `lake` build jobs), self-contained with **zero `sorry`, `admit`, or custom axioms**, depending strictly on `[propext, Classical.choice, Quot.sound]`.

---

## Recognition & Links

- **OEIS Sequence:** [`A397182`](https://oeis.org/A397182) (approved and published Oct 28, 2026; `b397182.txt` through `9999`)
- **Manuscript & Certificates:** [The Exact Region Formula for Arrangements of Constrained Long-Legged A's](https://siddhartha-mahajan.github.io/math/a397182-long-legged-a/) (with Paras Chopra)
- **OEIS Wiki:** Featured on [`A400K Winners`](https://oeis.org/wiki/A400K_Winners)
- **Wolfram Community Staff Picks:** Highlighted (*Honorable Mention*) in *Winners of the OEIS 400K milestone contest* ([Wolfram Cloud notebook](https://www.wolframcloud.com/obj/12e18cbc-164e-4c01-9b5f-3b2f3fd9b3c5))
- **Origin Paper:** Cutler, Karlsson, and Sloane, *Cutting a Pancake with an Exotic Knife* ([`arXiv:2511.15864`](https://arxiv.org/abs/2511.15864)).
