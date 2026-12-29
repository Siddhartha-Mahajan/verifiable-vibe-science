<!--
Saved 2026-12-24. External review of the Conway 99 handoff
(../handoff/CONWAY99_HANDOFF_FULL.md).
Text below is verbatim as received. Reviewer not named.
Status: saved only. Nothing in it has been checked or acted on.
-->

You have already done the hard diagnostic work that most efforts on this problem never do: you mapped the exact walls (Section 8) instead of throwing more compute at them.

The short diagnosis is that **local-anchor enumeration obeys a conservation law** (shrinking residual dimension explodes anchor types by roughly the same factor, holding the product near $10^{23}$), while **climbing the $\mathbb{F}_7$-rank ladder from below dies at $r=38$** because the primal lattice $H$ ($\det 7^r$) becomes too sparse.

Below are the **four structural ideas that actually pierce the walls in Section 8**, together with exact proofs of the pieces you asked a reviewer to check (Section 11.4, Q1–Q7) and two tempting multi-prime/Venkov routes we can kill right now on paper to save weeks.

---

### 1. Invert the Rank Ladder: Attack $r = 42$ First via the Exact Combinatorics of $L_{0,18}$ and $L_{0,27}$ (Route M1 / Q4 / Q6)

Everyone in 2026 is climbing the ladder from below ($32 \to 34 \to 36 \to 38 \to 40 \to 42$), where the primal lattice $H$ thins out by $7\times$ per step until Healy-Gardner's Barrier Theorem 4.7 kicks in. **At $r = 42$, the duality completely inverts:** the dual-side lattice $K = \sqrt{7} H^*$ has determinant only $49$, and **a ceiling already exists there** — Healy-Gardner's Theorem 4.2 forces $32 y_1 + y_2^{(0)} \ge 238$ (so $y_2^{(0)} \ge 238$, i.e. $\ge 119$ $\pm$-pairs, if $y_1 = 0$; and $y_2^{(0)} \ge 110$ even if $y_1 \le 4$).

The barrier in Theorem 4.7 exists only because System F treats the class-0 dual shells $L_{0,18}$ ($y_2^{(0)}$) and $L_{0,27}$ ($y_3^{(0)} = 8{,}316 + z$) as anonymous unbounded reals. Here is what those vectors actually are combinatorially.

#### Exact identification of $L_{0,9}, L_{0,18}, L_{0,27}$
Recall $K = \sqrt{7} P_{-4}(\{b \in \mathbb{Z}^{99} : 3 \mid \sum b_i\})$. If $P_{-4}(b) = 0$ for $b \in \mathbb{Z}^{99}$, then $(A - 3I)b = \alpha \mathbf{1}$ for some $\alpha \in \mathbb{Z}$; summing coordinates gives $11 \sum b_i = 99 \alpha \implies 9 \mid \sum b_i$. Hence the map
$$\chi: K \to \mathbb{Z}/3\mathbb{Z}, \qquad \chi\bigl(\sqrt{7}P_{-4}(b)\bigr) = \frac{\sum b_i}{3} \pmod 3$$
is **well-defined** on $K$, splitting $K$ into $K_0 = \ker\chi$ (index 3) and $K_{\pm 1}$.

For any $w = \sqrt{7} P_{-4}(b) \in K$, look at $z = \sqrt{7} w = 7 P_{-4}(b) = 3b - Ab + \frac{\sum b_i}{9}\mathbf{1} \in H$:
- $w \in K_0 \iff z \in L_{\mathrm{eig}} \cap 7 H^*$ (an **exact integer $(-4)$-eigenvector** with $\|z\|^2 = 7\|w\|^2$).
- Multiplying by $9$ gives $9z = (27I - 9A + J)b \equiv -Qb \pmod 7$, so **$z \bmod 7 \in C = \mathrm{im}_{\mathbb{F}_7}(Q)$** (a low-weight codeword in the self-orthogonal $[99, r]_7$ code!).
- **Anisotropy Lock at $r = 42$:** Because $H / 7H^* \cong O^-(2,7)$ with quadratic form $z \mapsto \frac{1}{2}\|z\|^2 \pmod 7$ is **anisotropic**, at $r = 42$ *every* integer $(-4)$-eigenvector $z \in L_{\mathrm{eig}}$ with $14 \mid \|z\|^2$ lies automatically in $7H^* = \sqrt{7}K_0$.
- Thus:
  - $L_{0,9}$ ($y_1$) = norm-14 fields in $7H^*$,
  - $L_{0,18}$ ($y_2^{(0)}$) = **norm-28 fields** in $7H^*$ (all norm-28 fields at $r=42$),
  - $L_{0,27}$ ($y_3^{(0)}$) = **norm-42 fields** in $7H^*$ (the $8{,}316$ trivial ones are $z_{uv} = 7P_{-4}(e_u - e_v)$ for non-edges $u \not\sim v$).
- **Divisibility of overlaps:** Since $K_0$ is an even integral lattice, **every pair** $z_1, z_2 \in L_{0,18}$ satisfies $\langle z_1, z_2 \rangle = 7 \langle w_1, w_2 \rangle \in 7\mathbb{Z}$. When $y_1 = 0$, $\langle z_1, z_2 \rangle = \pm 21$ is impossible (since $\|z_1 \mp z_2\|^2 = 14 \in L_{0,9}$), so **every distinct $\pm$-pair in $L_{0,18}$ has $\langle z_1, z_2 \rangle \in \{0, \pm 7, \pm 14\}$**.

#### Four new exact structural lemmas on $L_{0,18}$, $L_{0,27}$, and $K_{\pm 1}$

**Lemma 1 (No roots in $K \setminus K_0$ — unconditional, all ranks).**
*Every vector $u \in H \setminus L_{\mathrm{eig}}$ has $\|u\|^2 \ge 22$. Consequently, $K \setminus K_0$ contains ZERO vectors of squared norm $2$.*
*Proof.* Write $u = x + \frac{1}{3}\mathbf{1}$ with $x \in \mathbb{Z}^{99}$ (up to sign). Then $\mathbf{1}^T u = 0 \implies \sum x_i = -33$, so $\|u\|^2 = \sum x_i^2 + \frac{2}{3}(-33) + \frac{99}{9} = \sum x_i^2 - 11 \ge \sum |x_i| - 11 \ge 33 - 11 = 22 > 14$. $\square$

*Immediate consequences for every $z = \sqrt{7} w \in L_{0,18}$:*
- For every triangle $T = \{a,b,c\}$, $w_T = \sqrt{7} P_{-4} \mathbf{1}_T \in K_1$ has $\|w_T\|^2 = 4$ and $\langle w, w_T \rangle = z_a + z_b + z_c$. Since $w \pm w_T \in K_{\pm 1}$ cannot have norm $0$ or $2$, $\|w \pm w_T\|^2 \ge 4 \implies |z_a + z_b + z_c| \le 2$ on **all 231 triangles**.
- For every cherry $u - x - v$ ($u \not\sim v$), $w_{\text{ch}} = \sqrt{7} P_{-4}(e_u + e_x + e_v) \in K_1$ has $\|w_{\text{ch}}\|^2 = 6$, so $\|w \pm w_{\text{ch}}\|^2 \ge 4 \implies |z_u + z_x + z_v| \le 3$ on **all 8,316 cherries**.

**Lemma 2 (Sharp $\ell_\infty$ bounds — unconditional).**
*Every $z \in L_{\mathrm{eig}}(28)$ has $\max_i |z_i| \le 2$. Every $z \in L_{\mathrm{eig}}(42)$ has $\max_i |z_i| \le 3$.*
*Proof.* For any vertex $v$, $7 P_{-4} e_v = 3 e_v - \mathbf{1}_{N(v)} + \frac{1}{9}\mathbf{1}$ has squared norm $\frac{196}{9}$ and $\langle z, 7 P_{-4} e_v \rangle = 7 z_v$. Set $r = z - (3 e_v - \mathbf{1}_{N(v)}) \in \mathbb{Z}^{99}$; then $\sum r_i = 11$ and $\|z - 7 P_{-4} e_v\|^2 = \|r - \frac{1}{9}\mathbf{1}\|^2 = \|r\|^2 - \frac{11}{9}$.
- If $\|z\|^2 = 28$ and $z_v = 3$: $\|z - 7 P_{-4} e_v\|^2 = 28 - 42 + \frac{196}{9} = \frac{70}{9} \implies \|r\|^2 = 9 < 11 = \sum r_i$, impossible in $\mathbb{Z}^{99}$ (and $z_v \ge 4$ makes the RHS negative).
- If $\|z\|^2 = 42$ and $z_v \ge 4$: $\|z - 7 P_{-4} e_v\|^2 \le 42 - 56 + \frac{196}{9} = \frac{70}{9} \implies \|r\|^2 \le 9 < 11$, impossible. $\square$

**Lemma 3 (Complete 3-Type Classification of $L_{0,18}$ when $y_1 = 0$).**
Let $P_2 = \{v : z_v = +2\}$, $N_2 = \{v : z_v = -2\}$, $P_1 = \{v : z_v = +1\}$, $N_1 = \{v : z_v = -1\}$.
- For any non-edge $u \not\sim v$, $w_{uv} = \sqrt{7}P_{-4}(e_u - e_v) \in K_0$ has $\|w_{uv}\|^2 = 6$. If $z_u = +2, z_v = -2$, then $\|w - w_{uv}\|^2 = 4 + 6 - 8 = 2 \in L_{0,9}$, contradicting $y_1 = 0$. Hence **every vertex of $P_2$ is adjacent to every vertex of $N_2$**.
- Every multi-$\pm 2$ shape except $(|P_2|, |N_2|) = (1, 1)$ dies immediately:
  - $N_2 = \emptyset, |P_2| = m \ge 2$: By Lemma 1 on triangles, no two $+2$'s can be adjacent (the third vertex would need $z \le -2$). Each $u \in P_2$ needs $\ge 8$ neighbors in $N_1$ (of size $14 - m$); two non-adjacent vertices share $\le 2$, forcing $|N_1| \ge 14 > 14 - m$, impossible.
  - $|P_2| \ge 3, |N_2| \ge 2$: forbidden $K_{2,3}$.
  - $(2, 2)$: $C_4$ with $|N_1| = 6$; the two $+2$'s already have both $\mu = 2$ common neighbors in $N_2$, so their $\ge 4$ neighbors in $N_1$ are disjoint, $8 > 6$.
  - $(2, 1)$: $|N_1| = 9$; if the two $+2$'s are adjacent they each need $\ge 8$ in $N_1$ (sharing $\ge 7$, violating $\lambda=1$); if non-adjacent they already share $N_2$ so share $\le 1$ in $N_1$, forcing $6 + 6 - 1 = 11 > 9$.
  - $(m, 1)$ with $m \ge 3$: $|N_1| = 14 - m - 2 \le 9$ (at $m=3$, $|N_1|=8$, same $6+6-1 = 11 > 8$; at $m=4$, $|N_1|=7$, each needs $\ge 6$ and $6+6-1 > 7$).

Thus when $y_1 = 0$, **every vector in $L_{0,18}$ is one of just three rigid types** (up to sign):
1. **Type 0 (flat $\{0,\pm 1\}$):** $|P_1|=|N_1|=14$, $e(P_1)=e(N_1)=k \in \{0,\dots,5\}$ (Healy-Gardner Remark 4.3; $k \ge 6$ dies by common-neighbor convexity $132 + 45 > 182 - 6$).
2. **Type 1 (vertex-peaked):** $|P_2|=1$ at $v$, $N_2 = \emptyset$, $|P_1|=11, |N_1|=13$. Common-neighbor convexity on $N_1$ kills $p_1(v) \in \{1, 2, 3\}$ ($152 > 150$, $163 > 148$, $175 > 146$), leaving **only $p_1(v) = 0$** ($v$ has $8$ neighbors in $N_1$, $6$ in $Z$, $0$ in $P_1$) and $e(P_1) \in \{0, 1, 2\}$, $e(N_1) = 4 + e(P_1)$.
3. **Type 2 (edge-splitting):** $P_2 = \{u\}, N_2 = \{v\}$ on an edge $u \sim v$, $|P_1| = |N_1| = 10$. Let $w_e = \sqrt{7}P_{-4}(e_u - e_v) \in K_0$ ($\|w_e\|^2 = 8$, $z_e = \sqrt{7} w_e$ has $+4$ at $u$, $-4$ at $v$, $-1$ on $N(u)\setminus\{v,t\}$, $+1$ on $N(v)\setminus\{u,t\}$). Then $\langle w, w_e \rangle = 4 \implies w' = w_e - w$ **also lies in $L_{0,18}$**!
   - If any $x \in N(u)\setminus\{v,t\}$ had $z_x = +1$, then $z'_x = -2$, giving $z'$ two $-2$'s (impossible!). So **$N(u)\setminus\{v,t\}$ has zero $+1$'s and $N(v)\setminus\{u,t\}$ has zero $-1$'s**.
   - At $z_t = 0$, the remaining $4+4$ vertices $P_1^{\mathrm{out}}, N_1^{\mathrm{out}}$ outside $N[u] \cup N[v]$ force $q \in \{4,5,6\}$ of the 12 four-cycle matching edges between $N_1 \cap N(u)$ and $P_1 \cap N(v)$, and $\sum_{x \in N_1 \cap N(u)} d_{N_1}(x) \le q - 4 \le 2$ (at most 1 blade inside $N_1 \cap N(u)$).
   - **Orthogonality lock on the same edge:** For any two non-partner Type-2 vectors $z_1, z_2$ on the same edge $uv$, $\|z_1 + z_2 - z_e\|^2 = 2\langle z_1, z_2 \rangle$, so when $y_1 = 0$ we **must have $\langle z_1, z_2 \rangle = 14$**; then $u_i = w_i - \frac{1}{2}w_e$ are **pairwise orthogonal norm-2 vectors**, and both $z_1 - z_2$ and $z_1 + z_2 - z_e$ are **Type-0 flat norm-28 fields**.

**Lemma 4 (Sign-locking on Type 0 + Difference-lattice coupling of $L_{0,27}$ + Complete classification of $K_{\pm 1}(4)$).**
- **Sign-locking:** If Types 1 and 2 are excluded (small 22–28 vertex finite searches, much smaller than Beckmann's 35-vertex norm-16 search!), then every $z \in L_{0,18}$ is $\{0, \pm 1\}$-valued. Consequently, **whenever two vectors $z_1, z_2 \in L_{0,18}$ have $\langle z_1, z_2 \rangle = +14$, their difference $z_1 - z_2 \in L_{0,18}$ must also be $\{0, \pm 1\}$-valued, forcing ZERO opposite-sign coordinates $(+1, -1)$ between $z_1$ and $z_2$!** (Symmetrically, zero same-sign coordinates if $\langle z_1, z_2 \rangle = -14$.)
- **Coupling $L_{0,27}$ to $L_{0,18}$:** When $y_1 = 0$, every non-trivial $z \in L_{0,27}$ satisfies $|z_u - z_v| \le 4$ on non-edges (with equality iff $z \mp z_{uv} \in L_{0,18}$!), no $(+3, -3)$ on edges (since $\|w - w_e\|^2 = 2$), and $|z_u - z_v| = 5$ on an edge iff $z \mp z_e \in L_{0,18}$!
- **4th-moment coordinate lock for System F:** Every vector in $L_{0,18}$ has $\sum_i z_i^4 \in \{28, 40, 52\}$ (for Types 0, 1, 2 respectively), and trivial $z_{uv} \in L_{0,27}$ has $\sum_i z_i^4 = 186$ while non-trivial $z \in L_{0,27}$ is tightly constrained by $\max |z_i| \le 3$ and $\sum(r_i^2 - r_i) = 12$.
- **Exact classification of $K_{\pm 1}(4)$:** Setting $\|x + \frac{1}{3}\mathbf{1}\|^2 = 28 \implies \sum(x_i^2 + x_i) = 6$ leaves **only three shapes** in $K_1(4)$: (i) a 22-coclique vertex (one $+2$, 35 $-1$'s), (ii) three $+1$'s and 36 $-1$'s (the 231 triangles plus the $P - 6 G_{\mathrm{rook}}$ non-grid prisms plus any other non-triangle triple), and (iii) $(+1, +1, -2)$ on a cherry/triangle. Notably, at $P = 0$ all non-grid prism vectors vanish from $K_{\pm 1}(4)$.

#### How to use Idea 1 concretely
1. **First test (days):** Run a small exact search (SAT/C) to test whether **Type 1** (25-vertex support around $v$ with $p_1(v)=0$, $e(P_1) \le 2$) and **Type 2** (22-vertex support on an edge $uv$ with $q \in \{4,5,6\}$, $\le 1$ blade) exist at all.
2. **Second test:** Plug the sharp 4th-moment bounds ($\sum z_i^4 \in \{28, 40, 52\}$ on $L_{0,18}$) and the difference-lattice bounds on $L_{0,27}$ into Beckmann/Healy-Gardner's System F (adding point-frame degree-4 harmonic on the *dual* side $K$, not only primal $V, C, E$).
3. **Third test (targeting $r = 42$ directly):** Test whether Type-0 support packing with $\langle z_i, z_j \rangle \in \{0, \pm 7, \pm 14\}$ plus sign-locking (and $z_i \bmod 7 \in C$ of dim 42) can beat $y_2^{(0)} \ge 238$ (119 pairs, where the average vertex lies in $\sim 34$ supports!). Note that at $r = 42$, $L_{0,18}$ is the **only** forced object that breaks the "floors, no ceilings" wall!

---

### 2. Audit of Section 9.10 (Q1) + The Missing Global Mod-7 Equations on the Exterior

You asked whether Section 9.10 items 1, 2, and 5 are right, and what happens on rank-35 layers. **All three are 100% true**, Item 2 holds unconditionally for *every* cubic layer $S$, and completing Item 5 exposes **four exact global equations on the outer layer that neither `r38_exact.py` nor `ext_agy_v3.c` used.**

#### Exact verification of 9.10 Items 1, 2, 5
- **Item 1 (outer spectrum):** Let $E$ be the $36 \times 3$ branch-indicator matrix. Every inner vertex has 1 neighbor in each branch, so $S \mathbf{1}_{V_g} = \mathbf{1}_{36}$, hence $\mathrm{span}(E) \cap \mathbf{1}^\perp$ (dim 2) lies in $\ker(S)$ ($\sigma = 0$). Each component $C_j$ of $S$ is balanced across branches (via the $A$–$B$ and $A$–$C$ bijections), so $\mathbf{1}_{C_j} \perp (\mathrm{span}(E) \cap \mathbf{1}^\perp)$. On $v \perp \mathrm{span}(E)$ with $S v = \sigma v$:
  $$\|B^T v\|^2 = v^T M v = (12 - \sigma - \sigma^2)\|v\|^2 = (3 - \sigma)(4 + \sigma)\|v\|^2.$$
  Since $\sigma \in [-3, 3]$, $B^T v = 0 \iff \sigma = 3$ (dim $c_0 - 1$, giving $B^T \mathbf{1}_{C_j} = \frac{|C_j|}{6}\mathbf{1}_{60}$ in two lines!). On the remaining $34 - c_0$ eigenvectors, $B^T v \ne 0$ are pairwise orthogonal eigenvectors of $W$ with eigenvalue $-1 - \sigma$. On $\ker(B)$ (dim $60 - (35 - c_0) = 25 + c_0$), $(W - 3I)(W + 4I) = 0$. Since $\mathrm{tr}(S) = 0 \implies \sum_{34-c_0}(-1-\sigma) = 4 c_0 - 34$, $\mathrm{tr}(W) = 0$ gives $8 + (4c_0 - 34) + 3 m_3 - 4(25 + c_0 - m_3) = 7 m_3 - 126 = 0 \implies m_3 = 18$, $m_{-4} = 7 + c_0$. Exact.
- **Item 2 (closure ranks — unconditional for every layer $S$):** No completion $B$ is needed. The three root vectors $x^{(g)} = 4 e_g + \mathbf{1}_{N(g)}$ satisfy $G_L x^{(g)} = 0$. Subtracting a combination sets $x_T = 0$; then the $T$-block of $G_L(0, x_N) = 0$ gives $-9 E^T x_N + (\mathbf{1}^T x_N)\mathbf{1}_3 = 0$, whose sum forces $\mathbf{1}^T x_N = 0$, $E^T x_N = 0$, and $(3I - S) x_N = 0$ (dim $c_0 - 1$). Thus $\mathrm{rank}_{\mathbb{Q}}(G_L) = 37 - c_0$. On $H_L$, $y^{(g)} = -3 e_g + \mathbf{1}_{N(g)} \in \ker(H_L)$, and setting $x_T = 0$ gives $11 E^T x_N = 2(\mathbf{1}^T x_N)\mathbf{1}_3 \implies \mathbf{1}^T x_N = 0 \implies (S+4I)x_N = 0 \implies x_N = 0$ (since $S \succeq -3I$). Thus $\mathrm{rank}_{\mathbb{Q}}(H_L) = 36$ always. Exact.
- **Item 5 + complete resolution of the rank-35 layers:** Over $\mathbb{F}_7$, $Q_L = I + 2 A_L - J \equiv -G_L \pmod 7$. The $T$-block of $k^{(A)}, k^{(B)}, k^{(C)}$ is $3 I_3 + J_3$ ($\det = 54 \equiv 5 \not\equiv 0 \pmod 7$), so they are always independent. Reducing $x_T = 0$ gives $2 E^T x_N \equiv \sigma \mathbf{1}_3 \implies \sigma \equiv 0 \implies E^T x_N \equiv 0$ and $(3I - S) x_N \equiv 0 \pmod 7$. Since $\mathbf{1}_{V_g}^T(3I - S) x_N = 3 s_g - (s_A+s_B+s_C)$, every vector in $\ker_{\mathbb{F}_7}(3I - S)$ has $s_A \equiv s_B \equiv s_C \pmod 7$, and $\mathbf{1}_{36}$ has branch sum $12 \equiv 5 \not\equiv 0 \pmod 7$. Therefore, **for every layer $S$**:
  $$\dim_{\mathbb{F}_7} \ker_{\mathbb{F}_7}(Q_L) = 2 + \dim_{\mathbb{F}_7} \ker_{\mathbb{F}_7}(3I - S).$$
  - This explains your exact benchmark observation: `r02, r08, r09, q02` are connected layers where **$7 \mid \tau(S)$** (7-torsion in the spanning-tree Jacobian of $S$, probability $\approx 1/7$, matching 4/24 and 4/40!).
  - **Dichotomy on connected rank-35 layers:** Let $x_N \in \ker_{\mathbb{F}_7}(3I - S)$ be the 4th kernel vector ($E^T x_N \equiv 0$). Either:
    1. $B^T x_N \equiv 0 \pmod 7$ (every outer column satisfies $\sum_{u \in c_y} x_u \equiv 0 \pmod 7$, killing **6/7 of the candidate column universe at depth 0**!), OR
    2. Some outer vertex $y$ has $\sum_{u \in c_y} x_u \not\equiv 0 \pmod 7$, which **immediately jumps $\mathrm{rank}_{\mathbb{F}_7}(Q)$ from 35 to 37 in one step** (harder than a rank-36 layer's $36 \to 37$)!
  - (By contrast, on disconnected layers `d01, x01`, the 4th kernel vector comes from component indicators so $B^T x_N = 0$ holds automatically over $\mathbb{Z}$, leaving an extra unit of rank slack — matching Sprint 005's larger trees on `d01, x01`.)

#### The unexploited global Schur-complement equations on $R = Q_W - Q_{WL} K Q_{LW}$
Whenever $\mathrm{rank}_{\mathbb{F}_7}(Q_L) = 36$ (all columns of $Q_{LW}$ lie in $\mathrm{col}_{\mathbb{F}_7}(Q_L)$, so $Q_L K Q_{LW} \equiv Q_{LW} \pmod 7$), substitute $Q_W = Q_{WL} K Q_{LW} + R$ directly into the $(L,W)$ and $(W,W)$ blocks of $Q^2 \equiv 0 \pmod 7$:
- From $(Q^2)_{LL} \equiv 0$: $Q_{LW} Q_{WL} \equiv -Q_L^2$.
- Into $(Q^2)_{LW} \equiv 0$: $0 \equiv Q_L Q_{LW} + Q_{LW}(Q_{WL} K Q_{LW} + R) \equiv Q_L Q_{LW} - Q_L^2 K Q_{LW} + Q_{LW} R = \mathbf{Q_{LW} R \pmod 7}$.
- Into $(Q^2)_{WW} \equiv 0$: $0 \equiv Q_{WL} Q_{LW} + Q_{WL} K (Q_{LW} Q_{WL}) K Q_{LW} + R^2 = \mathbf{R^2 \pmod 7}$.

Writing $R = U \Lambda U^T$ with $U \in \mathbb{F}_7^{60 \times d}$ ($d = r - 36 \in \{2, 4, 6\}$) and $\Lambda \in GL_d(\mathbb{F}_7)$ symmetric yields **five exact global equations on the 60 outer vertices**:
$$B U \equiv 0, \qquad \mathbf{1}_{60}^T U \equiv 0, \qquad U^T U \equiv 0, \qquad W U \equiv 3 U, \qquad u_y^T \Lambda u_y \equiv -q_{c_y}^T K q_{c_y} \pmod 7.$$
Furthermore, over $\mathbb{Z}_{(7)}$, $R_G = 63 S_P$ is an **exact scaled orthogonal projector** ($R_G^2 = 63 R_G$, rank 8 for connected $S$), $R \equiv -R_G \pmod 7$, and the 7-adic determinant of the rank-8 residual lattice $\Lambda_T$ is $v_7(\det \Lambda_T) = d = r - 36$ (explaining why `hermite.py`'s Archimedean determinant was large due to non-7 primes in $\mathrm{pdet}(G_L)$, while its 7-part is tiny).

For any single-layer solver at $r = 38$ ($d = 2$), `r38_exact.py` and `ext_agy_v3.c` only enforced the 5th equation ($u_y^T \Lambda u_y$); adding the $37 \times 2 = 74$ linear mod-7 balance equations $B U = 0, \mathbf{1}^T U = 0$ and the 3 quadratic equations $U^T U = 0$ propagates directly across inner vertices. (Still does not break the $1.4 \times 10^{11}$ census by itself — see Section 4 below.)

---

### 3. Piercing the Single-Eigenspace & $P=0$ Blind Spots (Q5, Routes M2 & M8)

Three concrete structural fixes for why every SDP so far stayed feasible:

#### 3a. In `refined.py` (Reviewer Q5): no missing quadratic pair-identities, *but* two missing coupled embeddings
First, an exact check on Q5: because $G_t = 4I - Z = 9I + 3L - E + J$, the matrix $E$ is already a linear combination of $I, L, J, G_t$, so $L E$ and $E^2$ are **already implied** by the linear identities in `refined.py` (`LG`, `GG`, `EG`, and `x(I,I,.)`). There is no missing quadratic identity in $\{I, L, E, G_t\}$.

**What `refined.py` actually dropped** is that $\mathbb{R}^{231} = \mathbb{R}\mathbf{1} \oplus V_3 \oplus V_{-4} \oplus \ker(N)$ embeds the 231 triangles simultaneously into **three** coupled spherical codes indexed by the **exact same 20 variables** $x(a,b,c)$ ($a,b,c \in \{I, D_0, D_1, D_2\}$):
- On $V_{-4}$ (dim 44, what you ran): inner products $(I, D_0, D_1, D_2) = (0, +\frac{1}{4}, 0, -\frac{1}{4})$ — **collapses $I$ and $D_1$ together!**
- On $V_3$ (dim 54, $77 N^T P_3 N$, diagonal $180$): inner products $(I, D_0, D_1, D_2) = \bigl(+\frac{70}{180}, -\frac{18}{180}, -\frac{7}{180}, +\frac{4}{180}\bigr)$ — **separates all four types!**
- On $\ker(N)$ (dim 132, diagonal $\frac{4}{7}$): inner products $(I, D_0, D_1, D_2) = \bigl(-\frac{1}{6}, -\frac{1}{20}, +\frac{1}{120}, +\frac{1}{15}\bigr)$ — **also separates all four types!**

Adding the $V_3$ and $\ker(N)$ Bachoc-Vallentin blocks to `refined.py` is a **1-hour modification** of code you already have. Honest prior: still modest (~10%), since it remains an averaged 3-point relaxation, so treat it as a fast kill-test.

#### 3b. True Gram $7 P_{-4}|_F$ + Lemma 1 sieve at $n \ge 10$ (Route M2)
Healy-Gardner's $p \le 9$ counting SDP failed because $B_-(F) = 3I - A + J$ has even norms $\ge 4$ on all $n \le 9$, so no short-vector or unique-extension cuts fire. Switching to the **true** Gram $7 P_{-4}|_F = 3I - A + \frac{1}{9} J$ at $n = 10, 11, 12$ activates **three cuts that never existed in $B_-$**:
1. **Unconditional forbidden-subgraph sieve (from Lemma 1):** Any induced subgraph $F$ admitting $h \in \mathbb{Z}^n$ with $\sum h_i \equiv \pm 3 \pmod 9$ and
   $$3\|h\|^2 - h^T A_F h + \frac{(\sum h_i)^2}{9} \le 2$$
   is **unconditionally forbidden**, even when $G_F \succ 0$! (Example at $n = 12, h = \mathbf{1}_{12}$: $52 - 2 m \ge 4 \implies m \le 24$, killing $m = 25$ despite $G_F$ being strictly positive definite.)
2. **Exact linear extension cuts:** Any $F$ admitting $h \in \mathbb{Z}^n$ with $9 \mid \sum h_i$ and norm $0$ forces $\sum_{u \in F \cap N(v)} h_u = \frac{1}{9}\sum h_u$ for **every** outside vertex $v$.
3. **Conditional norm-14 cuts (when $y_1 = 0$):** Any $F$ with $9 \mid \sum h_i$ and norm $2$ is forbidden if $y_1 = 0$ (or forced into the unique $7+7$ Fano shape).

#### 3c. The $S_{\mathrm{opp}}$ Homology Operator: Cubes vs. Wagner Graphs (Route M8)
Every vertex or triangle SDP is blind to the **$\mathbb{Z}/2$-gauge holonomy** of induced 4-cycles (the exact obstruction Pedrero Ch. 04 used to kill 4-cycle-consistent orientations). The 693-edge operator $S_{\mathrm{opp}}$ and its unsigned partner $|S_{\mathrm{opp}}|$ couple directly to the 2-complex $X_T$ (99 vertices, 693 edges, 231 triangles):
- **Unsigned intertwining** (alongside your verified $D S_{\mathrm{opp}} = (A+I)D$): with unsigned vertex-edge incidence $B_0$ and triangle-edge incidence $M$,
  $$B_0 |S_{\mathrm{opp}}| = (A+I) B_0 - 2 N M, \qquad M |S_{\mathrm{opp}}| M^T = A_2 + 3 A_3.$$
- **Exact block decomposition on $\ker(D) = \mathrm{im}(C) \oplus H_1(X_T)$ ($231 + 364 = 595$):** For every triangle $T$, the three 12-sets of edges opposite to the 3 edges of $T$ are pairwise disjoint (by $\lambda = 1$), so $\|S_{\mathrm{opp}} (c_T/\sqrt{3})\|^2 = 12$ identically and $S_{\mathrm{opp}} c_T \in \ker(D)$ (zero leakage into $D^T \mathbb{R}^{99}$). Writing $S_{\mathrm{opp}}|_{\ker D} = \begin{pmatrix} Q_T & L \\ L^T & H_{\mathrm{hom}} \end{pmatrix}$ gives:
  $$\mathrm{tr}(Q_T^2) = 924 + \tfrac{4}{3}P, \qquad \|L\|_F^2 = 1{,}848 - \tfrac{4}{3}P, \qquad \mathrm{tr}(H_{\mathrm{hom}}) = -84, \qquad \mathrm{tr}(H_{\mathrm{hom}}^2) = 2{,}436 + \tfrac{4}{3}P.$$
- **Exact geometry of the 4th moment:** Since $C_3^-(S_{\mathrm{opp}}) = 0$ unconditionally (a twisted 3-cycle of opposite edges forces $K_{2,3}$), the shortest possible reversing 4-cycle strip has length 4: **$C_4^+(S_{\mathrm{opp}})$ counts cubes $Q_3$**, and **$C_4^-(S_{\mathrm{opp}})$ counts Möbius ladders / Wagner graphs $M_8$**. This explains why your `identity_check` found $\mathrm{tr}(S_{\mathrm{opp}}^4)$ independent of $(P, G_{\mathrm{rook}}, \mathrm{rk}_3)$ on the eight 243-graphs (`bvls243` and `twin243` have $C_4^- = 0$; the less symmetric trade graphs have $7{,}776$–$16{,}038$ Wagner strips).
- At $P = 0$, $3 Q_T$ is a **signed 36-regular graph on $A_2$** whose closed-cycle signs are gauge-invariant and which leaks exactly $2/3$ of its norm into $H_1(X_T)$. Any relaxation that wants to detect Pedrero's $\mathbb{Z}/2$-frustration obstruction has to live on the 1,386-vertex oriented double cover $\widetilde{G}_{\mathrm{opp}}$ (coupling $|S_{\mathrm{opp}}|$ and $S_{\mathrm{opp}}$), not on 99 vertices or 231 unsigned triangles.

---

### 4. Direct Answers to Q2, Q3, Q6, Q7 — and Two Multi-Prime Traps to Skip

#### Q3: The Conservation Law of Local Anchors
Here are the exact sizes, closure ranks, and type counts for the candidate anchors you asked about:

| Anchor | Closure size | $\mathrm{rank}_{\mathbb{Q}}(G_L)$ | Residual dim $44 - \mathrm{rk}$ | Isomorphism types of closure |
|---|---:|---:|---:|---|
| Vertex $o$ | 15 | 14 | 30 | **1** |
| Edge $uv$ | 27 | 25 | 19 | **11** (partitions of 6 = cycle types of $ab$) |
| Non-edge $o \not\sim z$ | 28 | 26 | 18 | $\sim 10^7\text{–}10^9$ |
| Triangle $T$ | 39 | $37 - c_0$ (36) | $7 + c_0$ (8) | **$1.43 \times 10^{11}$** |
| Induced $C_4$ | **48** | **44** (generic) | **0** | $\gg 10^{25}$ ($U_a \leftrightarrow U_c$ and $U_b \leftrightarrow U_d$ are 2-regular) |
| 15-coclique $S$ | 15 (+84 ext) | 15 | 29 | **97** |

Every local subgraph anchor trades residual dimension for anchor types at roughly the same rate, keeping `(types) × (tree per type)` near **$10^{23}$**. Switching to an edge (only 11 types, but residual dim 19), a non-edge (dim 18), a $C_4$ (full rank 44, but $\gg 10^{25}$ types), or a 15-coclique (dim 29) will not beat this law. The **only** anchor that breaks it is an **arithmetically forced low-type object** — which at $r = 42$ is a norm-28 field in $L_{0,18}$ (Idea 1), not a subgraph closure.

#### Q2: Why Layer Sharing Cannot Collapse the $1.4 \times 10^{11}$ Census
Although changing a transposition in $s \in S_{12}$ (inside one of the 3,580 bases $(a,b,c)$) is only a rank-4 update to $G_L$ and $Q_L$, refutations cannot transfer across many $s$ unless an UNSAT core uses only $k \ll 12$ values of $s$. On $k \ll 12$ values of $s$, the known closure has size $3 + 3k \ll 39$, so neither real rank-8 saturation nor mod-7 rank-42 saturation can fire; and local combinatorial obstructions on small subsets of $s$ are already Wu-Peng's 23.9% screens. Combined with Sprint 001 ($W$-free spectral cuts are automatic) and FACTS 1.19 (stage-1 LP is feasible on all 155 transverse classes), the triangle census is genuinely blocked unless a global theorem removes almost all layers first.

#### Q6: Consistency of the Extreme Profile $(P = 0, G_{\mathrm{rook}} = 0, r = 42, |\mathrm{Aut}| = 1)$
Checking every identity in the handoff at this single point: $N_2 = 4{,}158$, $H_6 = 213{,}444$, $S_0 = 2{,}079$, $U = 0$, $3D + R_0 = 16{,}632$, $18M \le 23 S_0$ — **all purely combinatorial counts are completely consistent.** The *one* nontrivial tension at this point is the one in Idea 1: **$r = 42$ forces $y_2^{(0)} \ge 238$ norm-28 fields in $K_0$ (when $y_1 = 0$), while $P = 0$ empties $K_{\pm 1}(4)$ of all non-grid prisms.** That is why $(P=0, r=42)$ is not actually "structure-free."

#### Two Multi-Prime / Unimodular Traps We Can Eliminate Right Now (Route M4 / M9)
1. **Diagonal Rankin-Cohen brackets on $\mathbb{Z}\mathbf{1} \perp L_{-4} \perp L_{+3} \subset \mathbb{Z}^{99}$:** Even though $\det(L_{-4}) = 9 \cdot 7^r$, $\det(L_{+3}) = 11 \cdot 7^r$, and $|G_{\text{glue}}| = 7^r$ glue across prime 7, summing along the diagonal $\tau_1 = \tau_2$ cancels the 7-glue completely and produces level-2 cusp forms whose $q^m$ coefficients are just moments of $x^T P_{-4} x$ over norm-$2m$ integer vectors — i.e., **low-order subgraph counts**, already known feasible through order 10. Do not build this.
2. **Venkov degree-2 on Pedrero's $Q_{126}$ gluing ($\Lambda_{32}^{(126)}$):** Note [N05] §1.5 rightly noted that $Q_{126} = A_1 \perp \begin{pmatrix} 6 & 3 \\ 3 & 12 \end{pmatrix}$ guarantees a root pair $\pm e$ in $\Lambda_{32}^{(126)}$, avoiding the rootless triviality of Section 9.5. However, evaluating $\sum_{\Lambda_{32}(4)} \langle x, e \rangle^2 = 2(18{,}360 + 60 N_2) - 528 \sum_{\Lambda_{32}(2)} \langle r, e \rangle^2$ with one root pair ($\sum = 8$) gives $36{,}960 - 4{,}224 = +32{,}736 > 0$. So Venkov degree-2 on $Q_{126}$ still has huge slack unless you force a large root component containing $e$.

**What *does* survive in M4/M9:**
- **Pedrero's rank-29 lattice $L_{29}$ at $r = 42$:** $\det(L_{29}) = 2 \cdot 3^{16+2d} \cdot 7^{1+a}$ with $a = 44 - r$. At $r = 42$ ($a = 2$), $\det_7(L_{29}) = 7^3$ *already equals* $\det_7(Q_{6174})$ (zero 7-adic gluing!), while at prime 3 it ties $d = \dim \ker_{\mathbb{F}_3}(N^T) \le 9$ directly to the 15-coclique geometry.
- **Weight-$29/2$ Weil-representation vector-valued forms directly on the $\det = 126$ extension $\tilde{H}$** (does not pass through scalar $\Lambda_{32}$ and is independent of $r \in \{38, 40, 42\}$).
- **The 5,050-state 3-class hull enumerator (`wave80`, Note [N05] §1.6)** on $[99, 44]_7$, where $O^-(2,7)$ anisotropy at $r = 42$ forbids all norm-$14, 28, 42$ words in $C \setminus R$.

#### Q7: Load-Bearing Dependencies to Audit
- **Bulletproof:** $r$ even and $r \le 42$ (short Milgram/Gauss-sum proof, Lean-checked); $\det(L_{-4}) = 9 \cdot 7^r$ and $\det(L_{+3}) = 11 \cdot 7^r$ (elementary SNF/gluing).
- **Easy to re-prove in-house (do it before relying on it):** Davis's norm-14 Fano lemma (used by both $K_3 \square K_3 - e$ and $L_{0,18}$).
- **Fragile / unrefereed (audit before building on them):** Pedrero Ch. 05 ($r = 34$, hardcoded collision constants in `verify_ranks_f3_f7.py`) and Beckmann v1.0.1 ($r = 36$, 1.5% margin, no second implementation of `check35 -> 480`).

---

### Recommended Order of Moves (Small Team, Laptop-Scale)

1. **1-hour kill-test (`refined.py` upgrade):** Add the $V_3$ (dim 54) and $\ker(N)$ (dim 132) BV blocks to `code/triangle_sdp/refined.py` on the exact same 20 variables. Either $P=0$ dies immediately, or the unsigned 231-triangle 3-point hierarchy is permanently closed.
2. **Highest-upside new mathematics (Idea 1 — Route M1 from the top down at $r = 42$):**
   - Re-prove Davis's norm-14 lemma in-house (half a day).
   - Write small exact searches to classify or kill **Type 1** and **Type 2** norm-28 fields in $L_{0,18}$ (22–28 vertex cores).
   - If Types 1 & 2 die (or are tightly bounded), feed the $\sum z_i^4$ bounds and Type-0 sign-locked packing into System F and test $r = 42$ (against $y_2^{(0)} \ge 238$) and $r = 38, 40$ (against Healy-Gardner's $O^-(4,7)$ cap $N_{20} \le 47{,}048$).
3. **Highest-credibility audit (V1 + V2):** Recompute Beckmann's 14 lattice rows + 8 inequalities at $r = 36$ (1.5% margin) and Pedrero's hardcoded constants at $r = 34$. If either breaks, the entire frontier shifts immediately.
4. **If $P = 0$ survives Step 1 and you want a non-lattice attack:** Build the **Lemma 1 forbidden-subgraph sieve** on $7 P_{-4}|_F$ at $n = 10, 11, 12$ (Idea 3b) or test a small **oriented double-cover SDP on $S_{\mathrm{opp}}$** targeting $C_4^- = \text{Wagner } M_8$ vs $C_4^+ = Q_3$ (Idea 3c). Skip any further triangle-layer DFS, local search, plain RRR, or diagonal two-eigenspace theta series.
