# Connected Still Life (`OEIS A398723`)

**Status:** Completely solved for every positive integer $n \in \mathbb{N}$  
**Dedicated Repository (full proofs, boards, verifiers & manuscript):** https://github.com/Siddhartha-Mahajan/connected-still-life

---

## Problem

Let $C(n)$ be the maximum number of live cells in a Conway's Game of Life (`B3/S23`) still life fitting inside an $n \times n$ box (with an infinite dead exterior) such that all live cells form a **single 8-connected (Moore / king-move) component**, with convention $C(1) = 0$.

Unlike the unrestricted still-life problem (`OEIS A055397`, solved asymptotically by Elkies 1998 and completely by Chu & Stuckey 2012), requiring connectivity forbids isolated $2 \times 2$ blocks and breaks Chu–Stuckey's optimal period-54 construction into quadratically many disconnected pieces.

Siddhartha Mahajan found the problem on the [2013 Fourth ASP Competition page](https://www.mat.unical.it/aspcomp2013/ConnectedMaximumDensityStillLife), recognized it as a missing integer sequence, curated it for the [CAISc 2026 Verifiable Problems Track](https://caisc2026.github.io/verifiable-problems/?problem=connected-still-life) (reviewed by Dr. Ankan Pal), and published **`OEIS A398723`** in September 2026.

---

## Complete All-$n$ Solution

The proven consecutive exact values for $n = 1 \dots 50$ are:

```text
0, 4, 6, 8, 11, 18, 28, 32, 43, 53, 63, 76, 88, 102, 119, 134, 151, 170, 188, 210, 230, 251, 276, 299, 325,
351, 377, 406, 435, 465, 497, 528, 562, 596, 631, 668, 704, 742, 782, 821, 863, 906, 948, 993, 1037, 1083, 1131, 1178, 1228, 1279
```

For **every integer $n \ge 35$** (and this threshold is **sharp**, since $C(34) = 596 < 597 = U(34)$):

$$C(n) = \left\lfloor \frac{4n^2 + 5n - d_{n \bmod 8}}{8} \right\rfloor, \qquad d = (26, 23, 18, 23, 20, 23, 26, 19),$$

giving exact second-order asymptotics $C(n) = \frac{1}{2}n^2 + \frac{5}{8}n + O(1)$ and exact recurrence $C(n+8) - C(n) = 8n + 37$ for all $n \ge 35$.

![All 25 proven optima for n = 1..25](images/optima_1_25.svg)

![Optimal connected still lifes at the sharp threshold n = 35 (631 cells) and n = 50 (1,279 cells)](images/period16_optima_n35_n50.svg)

---

## How Slowly the Search Crawled — and Who Finally Broke Through

Solving $C(n)$ for all $n$ took seven months (May–December 2026) and hundreds of search sprints, crawling a few sizes at a time before finally snapping closed:

| Phase & Dates | Exact Prefix / Coverage | What Happened | AI Agent(s) |
|---|---|---|---|
| **CAISc 2026 Baseline** *(May–Jun 2026)* | Scattered small $n$ | Problem placed on the CAISc 2026 track. Seven accepted submissions (Collier, Jaswal, Menta, Reddy, Rushdi, Sodha, Sridhar) built lower-bound boards up to $n = 32$, but even $n = 13, 14, 16, 17, 18, \dots$ remained open. | Community + early runs |
| **SAT / DRUP Crawl** *(Jul 2026)* | $n = 1 \dots 12$ (+ isolated $15$) | Portable SAT/DRUP proofs closed $n = 1 \dots 10$, solver-optimal $n = 11$, and unrestricted-bound matches $n = 12, 15$. Universal `brick8` construction proved asymptotic density $1/2$, while Chu–Stuckey's period-54 construction stayed stubbornly disconnected along four boundary tracks. | OpenAI ChatGPT (`Sol 5.6` & `6 Astra`) |
| **Min-Plus Boundary Automata** *(Jul–Aug 2026)* | $n = 1 \dots 17$ (+ $20, 21$) $\to$ $1 \dots 18$ (+ $25, 33$) $\to$ $1 \dots 25$ (+ $31, 32, 33, 39$) | Across `160+` sprints, replacing brute-force full-board SAT with **block-free row DP** and **min-plus boundary-charge ring automata** (depths 4–6) produced the first general upper formula $U(n)$ with our earlier residue-7 constant $d_7 = 11$, slowly closing one size at a time ($n = 13, 14, 16, 17, 18, 19, 22, 23, 24, 25$). | OpenAI ChatGPT (`Sol 5.6` & `6 Astra`) |
| **OEIS `A398723` Launch & All-$n$ Stall** *(Sep–Oct 2026)* | $n = 1 \dots 25$ (+ isolated $29, 31, 32, 33, 37, 39, 41, 45, 49, 53, 57, 65$) | Published **`OEIS A398723`** (Sep 10, 2026) with our proven $n = 1 \dots 25$ prefix and earlier $d_7 = 11$ bound, plus period-8 lower-bound bands ($C(n) \ge n(n+1)/2 - 4$). Over 60 additional annular/macrotile sprints still hit a wall: $n = 26, 27, 28, 30, 34$ stayed open, residue $7 \bmod 8$ remained stuck at $d_7 = 11$, and no connected family matched $U(n)$ across all residues. | OpenAI ChatGPT (`Sol 5.6` & `6 Astra`), Claude (manuscript) |
| **The Final Breakthrough** *(Dec 14–21, 2026)* | **ALL $n \ge 1$ (zero open sizes)** | Three decisive pieces snapped together in one week: (1) tightened our own residue-7 upper bound from $d_7 = 11 \to 19$ via a sound positive-slack depth-6 lifted ring certificate ($D_6[L+8] = D_6[L] + 3$ verified from $47 \to 55 \to 63$); (2) discovered **16 finitely certified period-16 9-macrotile families** built around a single transpose-symmetric $16 \times 16$ zero-wastage connected bulk (`128/256` live cells) matching $U(n)$ with **zero gap in all 16 residues mod 16** for every $n \ge 35$; and (3) closed the last finite exceptions $n = 26, 27, 28, 30, 34$ via deep lifted-ring finite closures ($C(34) = 596 < 597$, proving $n \ge 35$ is sharp). | **Google Gemini (`Neon`, `Hydrogen`, `Carbon`) in Google Antigravity** (Claude assisted on final manuscript prep) |

---

## Links & References

- **Dedicated Repository (code, boards, certificates, manuscript):** https://github.com/Siddhartha-Mahajan/connected-still-life
- **OEIS Sequence (ours, currently reflecting the Sep 2026 $n = 1 \dots 25$ release):** https://oeis.org/A398723
- **Unrestricted Still Life (`OEIS A055397`):** https://oeis.org/A055397
- **CAISc 2026 Verifiable Problems Page:** https://caisc2026.github.io/verifiable-problems/?problem=connected-still-life
- **Original Problem Source (ASP Competition 2013):** https://www.mat.unical.it/aspcomp2013/ConnectedMaximumDensityStillLife
