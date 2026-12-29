# Surányi's Conjecture / Erdős Problem #373 (`r = 2`)

**Status:** Solved & Lean 4 formalization verified  
**Dedicated Repository (full Lean 4 proof & Comparator setup):** https://github.com/Siddhartha-Mahajan/suranyi-lean

---

## Problem & Main Theorem

Surányi's conjecture (the two-factorial case of [Erdős Problem #373](https://www.erdosproblems.com/373)) asks for all nontrivial solutions of $n! = a!\, b!$. Formalized verbatim as `Erdos373.erdos_373.variants.suranyi` from `google-deepmind/formal-conjectures`:

$$\{(n, a, b) \in \mathbb{N}^3 \mid n! = a!\, b! \land 1 < n \land 1 < a \land 1 < b \land b \le a \land a + 1 \ne n\} = \{(10, 7, 6)\}.$$

In words: excluding the trivial infinite family $n! = (n-1)!\, n$ with $n = b!$ (removed by $a + 1 \ne n$), the **only** solution to $a!\, b! = n!$ with $1 < b \le a$ is **$6!\, 7! = 10!$**.

*(Scope note: this settles only the two-factorial case $a!\, b! = n!$, not the general arbitrarily-many-factorials statement of Erdős #373 or Hickerson's conjecture.)*

---

## Proof Architecture & Verification

- **Unconditional Lean 4 proof** with **zero `sorry`** and **zero `native_decide`**, verified by `lake build` and Lean's [Comparator](https://github.com/leanprover/comparator) (`Challenge.lean` vs. `Solution.lean`) against only the three standard axioms `[propext, Classical.choice, Quot.sound]`.
- **Modular sieve & Diophantine machinery:** Combines generated finite sieve certificates (`generate_sieves.py` producing `SieveK2*.lean`, `SieveK4.lean`, `SieveTrees_*.lean`, `SieveMod*.lean`, with the `k = 2` certificate split into manageable windows) with vendored number-theoretic results (`OAI.NumberTheory.Beal.*`, 806 transitive modules with `OAI/SHA256SUMS`, Apache-2.0) from [`openai/math`](https://github.com/openai/math/tree/d8a83e95f2784780115951f4e26343f0de305676/lean), all checked end-to-end by Lean's kernel.
- **Prior context:** Earlier literature gave conditional results via linear forms in logarithms or the $abc$ conjecture (Luca, Saradha, Shorey) and finite computational ranges (Habsieger); this development supplies a machine-checked unconditional proof of the two-factor case.

---

## AI Workflow & Attribution

- **Gemini 4 Hydrogen (Google Antigravity, agent mode):** Produced most of the Lean 4 formalization and the `generate_sieves.py` certificate generator.
- **Gemini 4 Neon (high reasoning):** Consulted as a technical reviewer whose proof suggestions were incorporated.
- **Claude Code (Opus 5.5 & Sonnet 5.5):** Handled later proof repairs, splitting the `k = 2` certificate into memory-safe windows, and documentation.

---

## Registry, Upstream Merge & Citations

- **Palomar Registry:** [`PALOMAR-2026-12-19-000145`](https://palomar-registry.org/entry.html?id=PALOMAR-2026-12-19-000145&version=1)
- **Google DeepMind `formal-conjectures`:** Merged PR [`#10842`](https://github.com/google-deepmind/formal-conjectures/pull/10842) — live docs at [`ErdosProblems/«373»` (`suranyi`)](https://google-deepmind.github.io/formal-conjectures/src/FormalConjectures/ErdosProblems/%C2%AB373%C2%BB/#Erdos373___erdos_373___variants___suranyi)
- **External Citations:** Cited by Rahil Banthia ([`PALOMAR-2026-12-21-000040`](https://palomar-registry.org/entry.html?id=PALOMAR-2026-12-21-000040&version=1), [`anotb/power-factorials`](https://github.com/anotb/power-factorials)) and Chufeng Xiao ([`PALOMAR-2026-12-24-000190`](https://palomar-registry.org/entry.html?id=PALOMAR-2026-12-24-000190&version=1)).
