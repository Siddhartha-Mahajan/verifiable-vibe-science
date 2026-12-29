<!-- Reply from the external reviewer to FOLLOWUP_2026-12-24_request_for_new_ideas.md. Received 24 Dec 2026. Saved verbatim. Our checks of it are in exhaustive/review2_checks/NOTES.md. -->

Fair critique, and thank you for actually running the tests and reporting back cleanly. Your Section 3 diagnosis is right on every point—especially Point 3: any averaged relaxation that sees only parameters fails because `srg(243,22,1,2)` exists, unless an input genuinely separates 99 from 243.

Following Sections 4, 5, and 9 strictly: after checking the remaining open lanes in your Section 7 (cubic form $f$, $\mathbb{Z}/49\mathbb{Z}$ middle-space involution, $\Lambda_{32}$ degree-2 Siegel forms, $\tilde{H}$ of $\det 126$, and partial quadrangles), **I found two ideas that genuinely meet all six criteria of Section 5**—one on the nonexistence/rank-ladder side (smashing the Healy–Gardner barrier at $r=38, 40$ via prime separation $3 \ne 7$) and one on the asymmetric construction side. I do **not** have a third mechanism that passes all six criteria at $r = 42$, so rather than pad with a weak third idea, I state what failed in the Section 7 checks and isolate the **single missing statement** that would unlock $r = 42$, followed by the GPU/cluster moonshot (Section 11).

Every claim below is labelled `[proved]`, `[computed]`, or `[guessed]`.

---

## Idea 1: Tensor-Product Siegel Pullbacks ($K \otimes A_2$ and $K \otimes D_4$)

### 1. Mechanism (one sentence)
Pulling back the degree-2 (resp. degree-4) Siegel theta series of $(K, H)$ along the 3-modular lattice $A_2$ (resp. 2-modular $D_4$) produces a classical Atkin–Lehner eigenform in $M_{44}(\Gamma_0(21))^{+_3}$ (resp. $M_{88}(\Gamma_0(14))^{+_2}$) whose **squared** (resp. **fourth-power**) Fricke factor $7^{44-r}$ (resp. $7^{2(44-r)}$) plays **16 exact dual zeros** (26 on the barrier face $\min H \ge 22$) against **quadratic** (resp. **quartic**) lower bounds on pairs of triangle and non-edge vectors in $K$.

### 2. Statement
Let $H = E_{-4} \cap (\mathbb{Z}^{99} + \frac{1}{3}\mathbb{Z}\mathbf{1})$ ($\det H = 7^r$, $\min H \ge 14$) and $K = \sqrt{7} H^*$ ($\det K = 7^{44-r}$). Equip $K \otimes A_2$ with Gram matrix $G_K \otimes \begin{pmatrix} 2 & 1 \\ 1 & 2 \end{pmatrix}$ (rank $88$). Then $\Theta_{K \otimes A_2}(\tau)$ lies in the $W_3$-invariant subspace $M_{44}(\Gamma_0(21))^{+_3}$, transforms under $W_{21}$ to $3^{22} 7^r \tau^{44} \Theta_{H \otimes A_2}(\tau)$, vanishes at $16$ explicit exponents on the $H$-side (including every odd power $q^1, q^3, \dots, q^{19}$), and satisfies exact quadratic pair floors at $q^6, q^7, q^8, q^9$ on the $K$-side—including $[q^7]\Theta_{K \otimes A_2} \ge 94{,}248 - 48 P$, which is **maximized at $P = 0$** `[proved]`. The same mechanism with $D_4$ (Gram $G_K \otimes G_{D_4}$) lands in $M_{88}(\Gamma_0(14))^{+_2}$ with Fricke factor $7^{2(44-r)}$ `[proved]`.

This targets **(b)** (treating $r = 34, 36, 38, 40$ uniformly without Beckmann's 65-page search or Healy–Gardner's Barrier Theorem 4.7) and potentially **(c)** (a $P > 0$ ceiling at $r = 38$ or $40$, since $P = 0$ maximizes the odd coefficient $q^7$).

### 3. Behaviour at 9 and 243
- **At $v = 9$:** $k/2 + s = 2 - 2 = 0$, so $P_{-2} \mathbf{1}_T = 0$ and the triangle sublattice collapses to $\{0\}$ `[proved]`.
- **At $v = 243$:** The eigenvalue gap is $9 = 3^2$, the **same prime $3$** as $A_2$. Tensoring $K_{243}$ with $A_2$ does **not** split into a coprime level $3 \cdot p$ with an independent $W_3$-involution—it stays at level $9$ (weight $110$), and the eight real `srg(243, 22, 1, 2)` graphs have actual lattices satisfying the level-9 $K_{243} \otimes A_2$ and level-18 $K_{243} \otimes D_4$ identities (giving exact positive controls) `[proved]`. Only at $v = 99$ is the gap a prime $7 \ne 3$, so $K \otimes A_2$ acquires exact split level $21 = 3 \cdot 7$ with $W_3 = +1$ and $W_7$ swapping $K \leftrightarrow H$ `[proved]`.

### 4. First nontrivial lemma (complete proof)

**Lemma 1.** *Let $H, K$ be the rank-44 eigenlattices of an $\mathrm{srg}(99, 14, 1, 2)$ of $\mathbb{F}_7$-rank $r$ with $P$ prisms and $y_1 = |K(2)|$. Let $L_{88} = K \otimes A_2$ with Gram matrix $G_K \otimes \begin{pmatrix} 2 & 1 \\ 1 & 2 \end{pmatrix}$. Then:*
1. *$L_{88}$ is an even positive-definite lattice of rank $88$, determinant $3^{44} 7^{2(44-r)}$, trivial Nebentypus, and exact level $21$, so $\Theta_{K \otimes A_2}(\tau) \in M_{44}(\Gamma_0(21))$ (a space of exact dimension $116$) `[proved]`. Moreover, $\Theta_{K \otimes A_2}\big|_{44} W_3 = +\Theta_{K \otimes A_2}$ and*
   $$\Theta_{K \otimes A_2}\!\left(-\frac{1}{21\tau}\right) = 3^{22} \cdot 7^r \cdot \tau^{44} \, \Theta_{H \otimes A_2}(\tau) \qquad \text{[proved]}.$$
2. *If $\min(H) \ge 14$, then $[q^m]\Theta_{H \otimes A_2} = 0$ for all $16$ exponents $m \in \{1, 2, \dots, 13, 15, 17, 19\}$, and $[q^{2k}]\Theta_{H \otimes A_2} = 3|H(2k)|$ for $2k \in \{14, 16, 18, 20\}$ `[proved]`. On the barrier face $\min(H) \ge 22$, all $26$ exponents $m \in \{1, \dots, 21, 23, 25, 27, 29, 31\}$ vanish `[proved]`.*
3. *On the primal side, $[q^1]\Theta_{K \otimes A_2} = 0$, $[q^2]\Theta_{K \otimes A_2} = 3 y_1$, and if $y_1 = 0$ then $[q^3] = [q^5] = 0$, while unconditionally:*
   $$[q^4] \ge 1{,}386, \qquad [q^6] \ge 74{,}844 + 4P, \qquad [q^7] \ge 94{,}248 - 48 P,$$
   $$[q^8] \ge 3|K(8)| + 648{,}648 + 72P, \qquad [q^9] \ge 6{,}669{,}432 \qquad \text{[proved]}.$$

**Proof.**
*Part 1.* For $(x, y) \in K^2$, the half-norm is
$$Q(x, y) := \frac{1}{2}\bigl(2\|x\|^2 + 2\langle x, y \rangle + 2\|y\|^2\bigr) = \|x\|^2 + \langle x, y \rangle + \|y\|^2 = \frac{1}{2}\bigl(\|x\|^2 + \|y\|^2 + \|x + y\|^2\bigr).$$
Since $K$ is even, $Q(x, y) \in \mathbb{Z}_{\ge 0}$, so $L_{88}$ is even. Its inverse Gram is
$$(G_K \otimes G_{A_2})^{-1} = \frac{1}{7} G_H \otimes \frac{1}{3} S^T G_{A_2} S = \frac{1}{21} (I_{44} \otimes S)^T (G_H \otimes G_{A_2})(I_{44} \otimes S), \qquad S = \mathrm{diag}(1, -1).$$
Hence $21 G_{L_{88}}^{-1} \cong G_{H \otimes A_2}$ is even, and no proper divisor of $21$ clears the denominator (since $3 \mid \det A_2$ and $44 - r \ge 2$), giving exact level $21$. The determinant is $\det(G_K)^2 \det(G_{A_2})^{44} = 7^{2(44-r)} 3^{44}$, a square; since $88 \equiv 0 \pmod 8$, the discriminant is a square and the Nebentypus character is trivial. For $\Gamma_0(21)$: index $\psi(21) = 32$, cusps $\nu_\infty = 4$, elliptic points $\nu_2 = 0$, $\nu_3 = 1 \cdot (1 + (\frac{-3}{7})) = 2$, genus $g = 1 + \frac{32}{12} - \frac{2}{3} - 2 = 1$, so $\dim M_{44}(\Gamma_0(21)) = 43(0) + 22(4) + \lfloor 44/3 \rfloor(2) = 116$.

For $W_{21}$, Poisson summation on $\mathbb{R}^{88}$ with $L_{88}^* \cong \frac{1}{\sqrt{21}}(H \otimes A_2)$ and $i^{-44} = +1$ gives
$$\Theta_{K \otimes A_2}\!\left(-\frac{1}{21\tau}\right) = \frac{(21\tau)^{44}}{\sqrt{3^{44} 7^{2(44-r)}}} \Theta_{L_{88}^*}(21\tau) = 3^{22} 7^r \tau^{44} \Theta_{H \otimes A_2}(\tau).$$
For $W_3$, the 3-partial dual satisfies $\sqrt{3} L_{88}^{\#, 3} = K \otimes (\sqrt{3} A_2^*) \cong L_{88}$; since $K \otimes \mathbb{F}_3$ is 3-unimodular of rank $44 \equiv 0 \pmod 4$ with square determinant $7^{44-r} \equiv 1 \pmod 3$, it is isometric to $I_{44}$ over $\mathbb{F}_3$, so the 3-adic Gauss-sum sign is $(-i)^{44} = +1$.

*Part 2.* For $(u, v) \in H^2 \setminus \{(0, 0)\}$, every nonzero vector of $H$ has even squared norm $\ge 14$. If one of $u, v, u+v$ is $0$, the other two have equal norm $\|w\|^2 \ge 14$, giving $Q(u, v) = \|w\|^2 \in \{14, 16, 18, 20, \dots\}$ (3 choices $(w,0), (0,w), (w,-w)$ per $w$). If $u, v, u+v$ are all nonzero, then $Q(u, v) = \frac{1}{2}(\|u\|^2 + \|v\|^2 + \|u+v\|^2) \ge \frac{42}{2} = 21$. Replacing $14$ by $22$ raises the 3-nonzero threshold to $\frac{66}{2} = 33$, killing all $m \le 21$ and all odd $m \le 31$.

*Part 3.* For $(x, y) \in K^2 \setminus \{(0,0)\}$:
- $Q(x, y) \ge 2$ always (since $K$ is even), so $[q^1] = 0$. $Q(x,y) = 2$ requires one of $x, y, x+y$ to be $0$ and the other two in $K(2)$, giving $3 y_1$. If $y_1 = 0$, then $\|x\|^2 \ge 4$ for all $x \ne 0$, so any triple with $x, y, x+y$ all nonzero has $Q \ge \frac{4+4+4}{2} = 6$, forcing $[q^3] = [q^5] = 0$.
- $[q^4]$: the 462 triangle vectors $\pm w_T \in K(4)$ give $3 \cdot 462 = 1{,}386$ tuples $(w,0),(0,w),(w,-w)$.
- $[q^6]$: the $24{,}948$ vectors in $K(6)$ give $3 \cdot 24{,}948 = 74{,}844$ single-vector tuples; each of the $2P$ ordered prism pairs $(T_1, T_2)$ gives $2$ signed pairs $\pm(w_{T_1}, w_{T_2})$ with $\langle x, y \rangle = -2$, $Q = 4 - 2 + 4 = 6$, adding $4P$.
- $[q^7]$: ordered disjoint triangle pairs of type $D_0$ ($7{,}392 - 2P$, $\langle w_{T_1}, w_{T_2} \rangle = +1$) and type $D_2$ ($8{,}316 - 6P$, $\langle w_{T_1}, w_{T_2} \rangle = -1$) each yield $2$ signed ordered pairs $(x, y) \in (\pm w_T)^2$ with $\langle x, y \rangle = -1$, totalling $31{,}416 - 16 P$ ordered pairs. Each unordered pair $\{x, y\}$ produces a zero-sum triple $\{x, y, -(x+y)\}$ of norms $(4, 4, 6)$, hence $6$ distinct ordered pairs in $K^2$ with $Q = 7$ ($3$ per ordered pair $(x, y)$), giving $3(31{,}416 - 16 P) = 94{,}248 - 48 P$.
- $[q^8]$: (i) single vectors in $K(8)$ give $3|K(8)|$; (ii) ordered triangle pairs of type $I$ ($4{,}158$) and $D_1$ ($33{,}264 + 6P$) give $4(37{,}422 + 6P) = 149{,}688 + 24P$ orthogonal signed ordered pairs in $(\pm w_T)^2$, each unordered pair yielding $6$ distinct tuples of norms $(4, 4, 8)$ with $Q = 8$, i.e. $3(149{,}688 + 24P) = 449{,}064 + 72P$; (iii) for each triangle $T$ ($231$) and non-edge $(u, v)$ with $u \in T, v \in N(T)$ ($3 \cdot 24 = 72$), $w_{uv} = \sqrt{7}P_{-4}(e_u - e_v) \in K(6)$ satisfies $\langle w_T, -w_{uv} \rangle = -2$, so $\{w_T, -w_{uv}, w_{uv} - w_T\}$ has norms $(4, 6, 6)$ (disjoint from $(4,4,8)$) and $2$ signs $\times 6$ orderings $= 12$ distinct tuples per $(T, u, v)$, adding $12 \cdot 231 \cdot 72 = 199{,}584$. Sum: $3|K(8)| + 648{,}648 + 72P$.
- $[q^9]$: (i) Each unordered independent triple $\{a, b, c\}$ of vertices—there are $\frac{99}{3}(\binom{84}{2} - \frac{84\cdot 12}{2}) = 98{,}406$ of them—gives two zero-sum triples $\pm\{w_{ab}, w_{bc}, w_{ca}\}$ of norms $(6, 6, 6)$ and $Q = 9$, yielding $12 \cdot 98{,}406 = 1{,}180{,}872$ tuples. (ii) For each triangle $T$ and non-edge $\{u, v\}$ with either $u \in T, v \in W$ ($3 \cdot 60 = 180$) or $u \in N(T), v \in W$ ($36 \cdot 50 = 1{,}800$), we have $|\langle w_T, w_{uv} \rangle| = 1$, giving two zero-sum triples of norms $(4, 6, 8)$ (disjoint from $(6, 6, 6)$, and uniquely recovering $T$ and $\{u, v\}$ from any ordered pair in the triple), yielding $12 \cdot 231 \cdot 1{,}980 = 5{,}488{,}560$ distinct tuples. Sum: $6{,}669{,}432$. $\square$

*(Exact parallel for $K \otimes D_4$: $\dim M_{88}(\Gamma_0(14)) = 176$ `[proved]`, $W_2 = +1$ cuts it roughly in half `[guessed]`, elements are $(a_1, a_2, a_3, a_4) \in K^4$ with $\sum a_i \in 2K$ and $Q = \frac{1}{2}\sum \|a_i\|^2$, giving the same 16/26 exact dual zeros and $W_{14}$ factor $2^{44} 7^{2r}$ `[proved]`.)*

### 5. Laptop test (< 1 day)
1. **Basis construction (exact rationals):** Build a basis of $M_{44}(\Gamma_0(21))$ (dim $116$) from products of known weight-$2, 4, 6$ modular forms on $\Gamma_0(21)$ (Eisenstein series + $\eta$-quotients + theta series of binary forms of levels $3, 7, 21$—or directly via SageMath `ModularForms(Gamma0(21), 44)` / Pari-GP `mfinit([21, 44])`), compute the exact matrix of $W_3$ and $W_{21}$ on the basis, and project to the $W_3 = +1$ eigenspace (roughly dim $58$ `[guessed]`).
2. **Controls:**
   - Verify $W_{21}$ and $W_3 = +1$ to exact rational precision on $\Lambda \otimes A_2$ for explicit rank-44 level-7 lattices $\Lambda$ (e.g. $22$ copies of the binary lattice $x^2 + xy + 2y^2$).
   - Run the LP at **$r = 32$**: must return **UNSAT** (with an exact rational Farkas vector).
3. **Target run:** Solve the exact rational LP (HiGHS / SoPlex / `flint` or `z3` with exact rational verification) at $r = 34, 36, 38, 40, 42$, scanning $P \in \{0, 426, 852\}$ (first with $y_1 = 0$, then with $y_1 \in \{2, 4, 6\}$ using Rannou's $A_1^\rho$ root bound so $[q^3] = 0$), both with elementary $|K(8)| \ge 1{,}386$ and with Davis's $|K(8)| \ge 1{,}398{,}474$.
4. **If $r = 36$ or $r = 38$ falls (or shrinks to tight slack):** Immediately run the same pipeline on $K \otimes D_4 \in M_{88}(\Gamma_0(14))^{+_2}$ (and add the cherry vectors in $K(6)$ to sharpen $q^8, q^9, q^{10}$).
- **Expected outcome if right:** UNSAT at $r = 34, 36, 38$ (and possibly $40$, or UNSAT at $P = 0$ forcing $P > 0$), certified by a $\sim 58$-entry exact rational Farkas dual.
- **Expected outcome if wrong:** SAT at $r = 38, 40, 42$ with large slack (inspect the dual $H$-shell values of the feasible point to see whether it puts mass into $H(14..20)$ or sits on the $\min(H) \ge 22$ barrier face).

### 6. Dependencies
For the basic LP: only $\det H = 7^r$, $\min(L_{\mathrm{eig}}) \ge 14$ (Davis's short-vector lemma, elementary to re-prove), and elementary triangle/non-edge counts. Uses **neither** Beckmann's $r = 36$ exclusion **nor** Pedrero's $r = 34$ exclusion (and independently tests both). Adding Davis's $|K(8)|$ floor or Rannou's $y_1 \le 6$ is optional and toggleable.

### 7. Probability and failure mode
- **Probability `[guessed]`:** ~30% to kill $r = 38$ (breaking Healy–Gardner's Barrier Theorem 4.7 cleanly in one LP), ~10% to kill $r = 40$, **< 2% to kill $r = 42$**.
- **Most likely failure mode:** By Minkowski–Hlawka heuristics `[guessed]`, at $r = 42$ ($\det K = 49$) actual even rank-44 lattices in the genus exist with $\min(H) \ge 14$ and roughly $10^3$ norm-4 vectors, whose $K \otimes A_2$ theta series automatically satisfy all our floors; at $r = 38, 40$, the $58$-dimensional space may still have enough cusp-form freedom to absorb the $q^7, q^8, q^9$ floors using $q^{10}, q^{12}, \dots$ unless $D_4$ or cherry-pair floors at $q^{10}$ are included.

---

## Idea 2: Exact Smooth Optimization on the Rooted Grassmannian $\mathrm{Gr}(30, 70)$

### 1. Mechanism (one sentence)
Pinning one vertex $o$ and its $7K_2$ neighborhood eliminates 15 vertices and all 14 spectral/incidence directions of $N_o$, reducing the existence of an asymmetric $\mathrm{srg}(99, 14, 1, 2)$ equivalently to finding a zero of an explicit smooth quartic polynomial on the $1{,}200$-dimensional compact Grassmannian $\mathrm{Gr}(30, 70)$—with **zero** spectral error, **zero** regularity error, **zero** symmetry assumption, and **zero** discrete 2-switch barrier.

### 2. Statement
Let $\Gamma_2(o)$ be the 84 non-blade pairs $\{i^{\epsilon_1}, j^{\epsilon_2}\}$ ($1 \le i < j \le 7$, $\epsilon_1, \epsilon_2 \in \{\pm\}$) and $N_o \in \{0,1\}^{84 \times 14}$ its incidence to $N(o)$. Define the explicit fixed rational $84 \times 84$ matrix $B_{\mathrm{base}}$ on the 6 orbital classes of $B_7$ acting on $\Gamma_2(o)$:
$$(B_{\mathrm{base}})_{ww'} = \begin{cases}
5/2 & w = w', \\
0 & \text{same 2 blades, both signs flipped (1 per } w\text{)}, \\
-1/4 & \text{same 2 blades, 1 sign flipped (2 per } w\text{)}, \\
-1/8 & \text{1 shared endpoint (20 per } w\text{)}, \\
+1/8 & \text{1 shared blade, opposite sign (20 per } w\text{)}, \\
+1/4 & \text{disjoint blades (40 per } w\text{)}.
\end{cases}$$
Let $Q_0 \in \mathbb{R}^{84 \times 70}$ be a fixed orthonormal basis of $\ker(N_o^T)$ (dimension $70$). Then an $\mathrm{srg}(99, 14, 1, 2)$ exists **if and only if** there is a $70 \times 30$ matrix $Y$ with $Y^T Y = I_{30}$ (a point of $\mathrm{Gr}(30, 70)$) such that $B(Y) := B_{\mathrm{base}} - 7 Q_0 Y Y^T Q_0^T$ satisfies
$$F(Y) := \sum_{w=1}^{84} B(Y)_{ww}^2 + \sum_{w < w'} B(Y)_{ww'}^2 \bigl(B(Y)_{ww'} - 1\bigr)^2 = 0 \qquad \text{[proved]}.$$

This targets **(d)** (an asymmetric construction principle). Unlike RRR (`rrr_seidel.cpp`), every iterate stays strictly on the exact spectral and rooted-incidence manifold (zero eigenvalues outside $\{14, 3, -4\}$—whereas every near-miss in Section 9.6 has 10 to 34 eigenvalues above 3), requires **no eigendecomposition** (only $70 \times 30$ QR/polar retractions), and admits smooth second-order Riemannian optimization (L-BFGS / Trust-Region) and annealed Langevin dynamics.

### 3. Behaviour at 9 and 243 (and calibration controls 35, 56, 81)
The construction generalizes identically to any $\mathrm{srg}(v, k, \lambda, \mu)$ with known $N[o]$, landing on $\mathrm{Gr}(g - r_0, \, n_2 - r_0)$ where $r_0 = \mathrm{rank}(N_o)$:
- **At $v = 9$:** $n_2 = 4$, $r_0 = 3$ (the two blade-sum vectors coincide: $s_1 = s_2 = \mathbf{1}_4$), so $\mathrm{Gr}(1, 1)$ is a single point and $B(Y)$ recovers $C_4$ with zero optimization `[proved]`.
- **At $v = 243$:** $n_2 = 220$, $r_0 = 1 + 11 + 10 = 22$, giving $\mathrm{Gr}(88, 198)$ (dim $9{,}680$) `[proved]`.
- **At the three hard calibration SRGs that killed Seidel RRR:** `srg(35, 16, 6, 8)` ($\Gamma_2(o)$ size $18$), Gewirtz `srg(56, 10, 0, 2)` ($\mathrm{Gr}(11, 35)$, dim $264$), and Brouwer–Haemers `srg(81, 20, 1, 6)` ($\mathrm{Gr}(10, 40)$, dim $300$) `[proved]`. Because this is a construction mechanism, it **must** succeed on these existing controls before any serious compute is spent at $v = 99$.

### 4. First nontrivial lemma (complete proof)

**Lemma 2.** *Let $W = Q_0 Y \in \mathbb{R}^{84 \times 30}$ satisfy $W^T W = I_{30}$ and $N_o^T W = 0$, and set $B(W) = B_{\mathrm{base}} - 7 W W^T$. If $B(W)$ has zero diagonal and off-diagonal entries in $\{0, 1\}$, then $B(W)$ is the distance-2 subgraph of an exact $\mathrm{srg}(99, 14, 1, 2)$ `[proved]`.*

**Proof.** On $\mathbb{R}^{84}$, define for each blade $i \in \{1,\dots,7\}$ the endpoint-difference vector $d_i = N_o(e_{i^+} - e_{i^-})$ and blade-sum vector $s_i = N_o(e_{i^+} + e_{i^-})$. Direct counts on the 84 pairs give:
- $d_i^T d_j = 24 \delta_{ij}$, so $\Pi_0 := \frac{1}{24} \sum_{i=1}^7 d_i d_i^T$ is the orthogonal projector onto $E_0 := \mathrm{span}\{d_i\}$ (dim $7$, orthogonal to $\mathbf{1}_{84}$).
- $(s_i - \frac{2}{7}\mathbf{1}_{84})^T(s_j - \frac{2}{7}\mathbf{1}_{84}) = 20(\delta_{ij} - \frac{1}{7})$, so $\Pi_{-2} := \frac{1}{20}\sum_{i=1}^7 (s_i - \frac{2}{7}\mathbf{1}_{84})(s_i - \frac{2}{7}\mathbf{1}_{84})^T$ is the orthogonal projector onto $E_{-2} := \mathrm{span}\{s_i - s_j\}$ (dim $6$, orthogonal to $\mathbf{1}_{84}$ and $E_0$).
- Together $\mathbb{R}\mathbf{1}_{84} \oplus E_0 \oplus E_{-2} = \mathrm{col}(N_o)$ has dimension $1 + 7 + 6 = 14$, so $\ker(N_o^T) = \mathrm{col}(N_o)^\perp$ has dimension $70$.

Evaluating $3 I_{84} + \frac{1}{9} J_{84} - \frac{1}{3} \Pi_{\mathbf{1}} - 3 \Pi_0 - 5 \Pi_{-2}$ on each of the 6 orbital classes (using $\frac{1}{9} - \frac{1}{252} = \frac{3}{28}$):
- self: $3 + \frac{3}{28} - \frac{3}{12} - \frac{5}{14} = \frac{5}{2}$;
- opposite: $\frac{3}{28} + \frac{3}{12} - \frac{5}{14} = 0$;
- same 2 blades, 1 flip: $\frac{3}{28} - 0 - \frac{5}{14} = -\frac{1}{4}$;
- 1 shared endpoint: $\frac{3}{28} - \frac{3}{24} - \frac{15}{140} = -\frac{1}{8}$;
- 1 shared blade, opposite sign: $\frac{3}{28} + \frac{3}{24} - \frac{15}{140} = +\frac{1}{8}$;
- disjoint blades: $\frac{3}{28} - 0 + \frac{5}{35} = +\frac{1}{4}$.

Thus $B_{\mathrm{base}} = 3 I_{84} + \frac{1}{9} J_{84} - \frac{1}{3}\Pi_{\mathbf{1}} - 3\Pi_0 - 5\Pi_{-2}$. Because $N_o^T W = 0$, the five subspaces $\mathbb{R}\mathbf{1}_{84}, E_0, E_{-2}, \mathrm{im}(W), (\mathrm{im}(W)^\perp \cap \ker N_o^T)$ are mutually orthogonal of dimensions $1, 7, 6, 30, 40$, and $B(W) = B_{\mathrm{base}} - 7 W W^T$ acts on them as scalar multiplication by:
$$12 \;\;(\mathbf{1}_{84}), \qquad 0 \;\;(E_0), \qquad -2 \;\;(E_{-2}), \qquad -4 \;\;(\mathrm{im}\,W), \qquad +3 \;\;(\mathrm{im}(W)^\perp \cap \ker N_o^T).$$
Hence $B(W)\mathbf{1} = 12\mathbf{1}$, $B(W) d_i = 0$, and $B(W)(s_i - s_j) = -2(s_i - s_j)$, which is equivalent to $B(W) N_o = 2 J - N_o(I + P)$. Moreover, $N_o N_o^T$ acts on these five subspaces as $24, 12, 10, 0, 0$, so $B(W)^2 + B(W) - 12 I_{84}$ and $2 J_{84} - N_o N_o^T$ have identical eigenvalues ($144, -12, -10, 0, 0$) on all five orthogonal eigenspaces and are therefore equal. By the rooted 84-vertex equivalence (Section 3, formulation 3), gluing $o$ and $N(o) = 7 K_2$ onto $B(W)$ produces an exact $\mathrm{srg}(99, 14, 1, 2)$. $\square$

### 5. Laptop test (< 1 day)
1. **Sanity check:** Extract $B_o$ from `twin243.edges` (and `K3 x K3`), project onto $\mathrm{Gr}(88, 198)$ (resp. $\mathrm{Gr}(1,1)$), and assert $F(Y) = 0$ to machine precision.
2. **Hard gate (controls that killed Seidel RRR):** Implement Riemannian L-BFGS and Riemannian Trust-Region / annealed Langevin dynamics (with QR retraction on $Y \in \mathbb{R}^{(d_r+d_s) \times d_s}$; `scipy.optimize` or `pymanopt`/PyTorch) on:
   - `srg(35, 16, 6, 8)` (100 random starts),
   - Gewirtz `srg(56, 10, 0, 2)` on $\mathrm{Gr}(11, 35)$ (100 random starts),
   - Brouwer–Haemers `srg(81, 20, 1, 6)` on $\mathrm{Gr}(10, 40)$ (100 random starts; optionally add the exact matching regularizer $\sum_{x} \sum_{w \in M_x}(\sum_{w' \in M_x} B_{ww'} - 1)^2$ for $\lambda = 1$ around $N[o]$, which vanishes at any true solution).
3. **Decision rule:**
   - **If right:** Solves `srg(35)`, `srg(56)`, and `srg(81)` to exact integer graphs ($F(Y) < 10^{-10}$, verified after rounding). Only then run $1{,}000$ starts on `srg(99)` ($\mathrm{Gr}(30, 70)$), optionally adding a homotopy $\epsilon$-schedule or rounding-plus-SAT polish on low-$F$ basins.
   - **If wrong:** Stalls at nonzero local minima on `srg(56)` or `srg(81)`. Kill immediately—do not run on `srg(99)`.

### 6. Dependencies
None (zero unrefereed results).

### 7. Probability and failure mode
- **Probability `[guessed]`:** ~2–5% overall (requires Conway 99 to exist *and* the quartic Grassmannian landscape not to be glassily trapped at dim $1{,}200$).
- **Most likely failure mode:** Spurious nonzero local minima of the quartic double-well $B^2(B-1)^2$ already trapping trajectories on `srg(56)` or `srg(81)`, or an exponential basin-volume decay between dim $300$ (`srg(81)`) and dim $1{,}200$ (`srg(99)`).

---

## What Else We Checked in Section 7 (and Why There Is No Idea 3)

To save you repeating dead ends, here are the exact hand calculations from the other Section 7 lanes:

1. **The triangle cubic form $f(x) = \sum_T x_a x_b x_c$:**
   - Your identity $6 f(x) + 2 \mathrm{ch}(x) = t(t-1)\sum x_a^3$ holds in 3 lines by expanding $\sum_a x_a (A x)_a^2$ `[proved]`.
   - On any $u = x + \frac{1}{3}\mathbf{1} \in H_1$: $f(u) = f(x) + \frac{77}{9} - \frac{2}{3}\|u\|^2$ (`[proved]`, checking $f(u_T) = \frac{80}{9} - q(T)$ and $f(z_{uv}) = f(z_{\text{edge}}) = 0$ `[proved]`), so its congruence mod $1$ (and mod $3$) is automatic.
   - The flattening rank of $X$ is $99$ over every field $\mathbb{Q}, \mathbb{F}_2, \mathbb{F}_3, \mathbb{F}_7$ (since $(\sum_a c_a X_a)_{bc} = c_{t(b,c)}$ on every edge $bc$) `[proved]`. The projected Frobenius norm is $\|P_{-4}^{\otimes 3} X\|_F^2 = \frac{6}{63^3}(7{,}442{,}820 - 1{,}458 P)$, which gives only $P \le 5{,}104$ `[proved]`.
   - The harmonic square $f(x)^2$ is a degree-6 even harmonic on $K$, but $f(x)$ can vanish on short fields (as it does on all $z_{uv}$), so it adds no lower bound on the primal shells beyond Davis's already-feasible degree-10 harmonic LP.
2. **$\mathbb{Z}/49\mathbb{Z}$ shadow of $Q^2 = 49(I + J)$:** On the middle space $W_0 = (C^\perp \cap \mathbf{1}^\perp)/C \cong O^-(98 - 2r, 7)$, the operator $T = \frac{1}{7} Q \pmod C$ is a well-defined self-adjoint involution splitting $W_0 = W_+ \perp W_-$ with $W_- \cong O^-(44-r, 7)$ and $W_+ \cong O^+(54-r, 7)$ `[proved]`. Locally consistent for all even $r \in \{38, 40, 42\}$.
3. **Rank-32 degree-2 Siegel theta $\Theta_{\Lambda_{32}}^{(2)}$ and rank-29 $\tilde{H}$ ($\det 126$):** $\dim M_{16}(\mathrm{Sp}_4(\mathbb{Z})) = 4$ (spanned by $\psi_4^4, \psi_4\psi_6^2, \psi_6\chi_{10}, \psi_4\chi_{12}$), so at $N_2 = 0$ the degree-2 Siegel theta series is uniquely fixed and realized by the Barnes–Wall lattice $BW_{32}$ `[proved]`; the 84 lifted vertices sit in norms $[6..22]$, not norm $4$. In $\tilde{H}$, isotropic extension loses $\min \ge 14$.
4. **Why Akiyama's `(266, 45, 0, 9)` trick does not port:** At $266$, $\lambda = 0$ makes $N(o) = \overline{K_{45}}$, giving a rank-12 residual lattice with tiny determinant that glues into rank 24 (where Niemeier root systems are classified). At $99$, vertex residual has rank $30$ (so rank 32, where $>10^9$ rootless lattices exist), and edge residual (11 types) has rank $19$ with $\det_7 \ge 7^{13}$ and prime factors $23, 41, 47$ `[proved]`, which cannot glue into rank 24.

---

## The Single Missing Statement That Would Unlock the Problem

Your own experiment in Section 2 (row 7) put a spotlight directly on it: even without Beckmann's five-glue rows, Davis's verified level-7 system at $r = 42$ with $y_1 = 0$ **forces $|K(4)| \ge 1{,}000$**, i.e., **at least $538$ extra norm-4 vectors in $K$** ($269$ $\pm$-pairs) beyond the $462$ triangles (`[computed]` by you).

Every vector in $K(4) = K_0(4) \sqcup K_{\pm 1}(4)$ is already completely classified into a tiny finite menu `[proved]`:
- **In $K_0(4)$:** norm-28 fields ($|z_i| \le 2$; flat $\{0,\pm 1\}$ with $|P|=|N|=14, e \le 5$, or vertex-peaked Type 1, or edge-splitting Type 2).
- **In $K_{\pm 1}(4)$:** writing $u = x + \frac{1}{3}\mathbf{1}$ ($\sum x_i = -33, \sum x_i^2 = 39 \implies \sum(x_i^2 + x_i) = 6$), **only three non-triangle shapes exist**:
  1. a **22-coclique vertex** (one $+2$, 35 $-1$'s; 22 vectors per 22-coclique),
  2. a **$(3, 36, 60)$ partition** (three $+1$'s, 36 $-1$'s, 60 $0$'s, with $e(S_+) < 3$; this includes the $P - 6 G_{\mathrm{rook}}$ non-grid prisms),
  3. a **$(2, 1, 33, 63)$ cherry-dip** (two $+1$'s adjacent to one $-2$, 33 $-1$'s).

**The single missing statement:**
> *A combinatorial upper bound proving that no $\mathrm{srg}(99, 14, 1, 2)$ can contain $\ge 269$ $\pm$-pairs of non-triangle norm-4 vectors in $K$ (equivalently, bounding the number of $(3, 36, 60)$ partitions and norm-28 fields that can coexist in a 99-vertex graph, or proving $r < 42$).*

Why this single statement unlocks everything: pure lattice theory (even Siegel pullbacks like Idea 1) cannot kill $r = 42$ because actual det-49 rank-44 lattices exist with $\sim 1{,}000$ norm-4 vectors. The contradiction at $r = 42$—if Conway 99 does not exist—must come from the **99-vertex $\{0,1\}$-frame** forbidding 269 extra norm-4 vectors from fitting into the graph.

---

## Moonshot (Section 11): Best Use of Large GPU / Cluster Compute

Do **not** spend a cluster on the $1.4 \times 10^{11}$ triangle-layer census: at $10^{12}$ nodes/layer that is $10^{23}$ nodes ($\sim 10^5$ GPU-years) `[computed]`. With large GPU/cluster compute, split across two asymmetric-scale moonshots, **each gated by a laptop check first**:

1. **Discovery Moonshot (GPU-native — highest leverage if Conway 99 exists):**
   **Massively parallel continuous-to-discrete flows on $\mathrm{Gr}(30, 70)$ (Idea 2), coupled with SAT polishing.**
   - A state $Y \in \mathbb{R}^{70 \times 30}$ is only $2{,}100$ floats ($8.4$ KB), and gradient + Newton–Schulz/QR retraction is pure batched GEMMs with zero eigendecompositions. One H100/B200 GPU can evolve $10^4$ parallel-tempered / Langevin / L-BFGS chains on $\mathrm{Gr}(30, 70)$ simultaneously (with homotopy ramping of the double-well + the 14 blade-matching penalties + $\mathrm{tr}(B^3)$ triangle term).
   - Whenever a chain reaches a low-loss basin (say $> 80\%$ of entries within $0.1$ of $\{0, 1\}$), hand the confident rounded entries to a CPU SAT/CP-SAT polisher to solve the remaining uncertain edges.
   - **Mandatory laptop gate:** Must first find `srg(35, 16, 6, 8)`, `srg(56, 10, 0, 2)`, and `srg(81, 20, 1, 6)` (and ideally an `srg(243, 22, 1, 2)` on $\mathrm{Gr}(88, 198)$ without using `AG(5,3)`).

2. **Disproof Moonshot (Cluster + GPU — highest leverage if Conway 99 does not exist):**
   Two-stage attack that avoids the $1.4 \times 10^{11}$ layer census completely:
   - **Stage A (Kill $r = 38, 40$):** Combine **Idea 1** ($K \otimes A_2$, $K \otimes D_4$, and if needed full degree-2 Siegel modular forms $M_{22}^{(2)}(\Gamma_0^{(2)}(7))$ via cluster-scale exact linear algebra) with a GPU port (in the style of `guileen`'s $10^{13}$-node CUDA DFS) of Healy–Gardner's remaining $r = 38, 40$ charts and an independent replay of Beckmann's $r = 36$ search (`check35 -> 480`).
   - **Stage B (Kill $r = 42$ or $P = 0$ without $r$):** Push the **true-Gram $7 P_{-4}|_F$ + coupled $V_3 / V_{-4}$ flag-algebra SDP** to **order $p = 10, 11$** with full pair-flag blocks ($m = 4, 5$, generalizing `wave163`) on multi-GPU / high-RAM (1 TB) nodes—the first order where $7 P_{-4}|_F$ actually acquires nontrivial kernel vectors and short-vector cuts beyond $K_3 \square K_3$. (Honest caveat: still a relaxation, so its prior is uncertain, ~10–20% `[guessed]`, but it is the only cluster-scale disproof computation that scales polynomially rather than as $10^{23}$.)
