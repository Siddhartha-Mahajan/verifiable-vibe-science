# Surányi's Conjecture / Erdős Problem #373 (`r = 2`)

**Status:** Solved and Lean 4 formalization verified  
**Dedicated Repository (full Lean 4 proof & Comparator setup):** https://github.com/Siddhartha-Mahajan/suranyi-lean

---

## Problem & Main Theorem

Surányi's conjecture (the two-factorial case of [Erdős Problem #373](https://www.erdosproblems.com/373)) asks for all nontrivial solutions of $n! = a!\, b!$. Formalized verbatim as `Erdos373.erdos_373.variants.suranyi` from `google-deepmind/formal-conjectures`:

$$\{(n, a, b) \in \mathbb{N}^3 \mid n! = a!\, b! \land 1 < n \land 1 < a \land 1 < b \land b \le a \land a + 1 \ne n\} = \{(10, 7, 6)\}.$$

In words: excluding the trivial infinite family $n! = (n-1)!\, n$ with $n = b!$ (removed by $a + 1 \ne n$), the **only** solution to $a!\, b! = n!$ with $1 < b \le a$ is **$6!\, 7! = 10!$**.

*(Scope note: this settles only the two-factorial case $a!\, b! = n!$, not the general arbitrarily-many-factorials statement of Erdős #373 or Hickerson's conjecture.)*

---

## How It Played Out

Earlier work on $a!\, b! = n!$ gave conditional results (via linear forms in logarithms or the $abc$ conjecture, by Luca, Saradha, and Shorey) and finite computational ranges (Habsieger), but no unconditional proof.

Once OpenAI released [`openai/math`](https://github.com/openai/math/tree/d8a83e95f2784780115951f4e26343f0de305676/lean) (Apache-2.0), I pushed AI agents to see if its `OAI.NumberTheory.Beal.*` lemmas could be paired with modular sieve certificates to close $a!\, b! = n!$ unconditionally against `formal-conjectures`'s exact statement. **Gemini 4 Hydrogen** in Google Antigravity did most of the Lean 4 formalization and wrote `generate_sieves.py`, while **Gemini 4 Neon** acted as a reviewer to flag proof gaps. The big `k = 2` sieve blew up memory during parallel builds and left a few broken proof spots, so I brought in **Claude Code** (Opus 5.5 and Sonnet 5.5) to repair those lemmas and split `k = 2` into smaller windows (keeping peak build RAM around 5 GB).

After a clean `lake build`, `Comparator` check, and `#print axioms` audit, I registered the proof on Palomar (`PALOMAR-2026-12-19-000145`) and opened PR `#10842` on `google-deepmind/formal-conjectures`, which merged on Dec 28, 2026.

---

## Proof Architecture & Verification

- **Unconditional Lean 4 proof** with **zero `sorry`** and **zero `native_decide`**, verified by `lake build` and Lean's [Comparator](https://github.com/leanprover/comparator) (`Challenge.lean` vs. `Solution.lean`) against only the three standard axioms `[propext, Classical.choice, Quot.sound]`.
- **Modular sieve & Diophantine machinery:** Combines generated finite sieve certificates (`generate_sieves.py` producing `SieveK2*.lean`, `SieveK4.lean`, `SieveTrees_*.lean`, `SieveMod*.lean`) with 806 transitive vendored modules (`OAI.NumberTheory.Beal.*`, checksummed in `OAI/SHA256SUMS`, Apache-2.0) from `openai/math`, all checked end to end by Lean's kernel.

---

## Registry, Upstream Merge & Citations

- **Palomar Registry:** [`PALOMAR-2026-12-19-000145`](https://palomar-registry.org/entry.html?id=PALOMAR-2026-12-19-000145&version=1)
- **Google DeepMind `formal-conjectures`:** Merged PR [`#10842`](https://github.com/google-deepmind/formal-conjectures/pull/10842) (live docs at [`ErdosProblems/«373»` (`suranyi`)](https://google-deepmind.github.io/formal-conjectures/src/FormalConjectures/ErdosProblems/%C2%AB373%C2%BB/#Erdos373___erdos_373___variants___suranyi))
- **External Citations:** Cited by Rahil Banthia ([`PALOMAR-2026-12-21-000040`](https://palomar-registry.org/entry.html?id=PALOMAR-2026-12-21-000040&version=1), [`anotb/power-factorials`](https://github.com/anotb/power-factorials)) and Chufeng Xiao ([`PALOMAR-2026-12-24-000190`](https://palomar-registry.org/entry.html?id=PALOMAR-2026-12-24-000190&version=1)).
