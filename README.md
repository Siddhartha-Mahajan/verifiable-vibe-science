# verifiable-vibe-science

These are my heavily AI-assisted attempts at problems that I like.

Every hosted folder ships self-contained code, raw artifacts, and an independent verifier; problems that already live in dedicated repositories are linked below with a brief summary.

## Math

| Problem | Status | Summary | Location |
|---|---|---|---|
| **Conway's 99-graph** (`srg(99,14,1,2)`) | Open (near-miss records + structural barriers) | Complete 16-graph Pareto frontier (`CAISc = 4,134/4,950`, `L1 = 1,298`, `SCORE = 4,074`), plus `90/99` perfect-neighborhood graph, native C layer-decider (`r <= 38` UNSAT on `q04`/`r01`), SDP/modular-form tests | [`problems/math/conway99/`](problems/math/conway99/) |
| **Surányi / Erdős #373** (`r = 2`) | Solved & Lean-verified | Formalized `PALOMAR-2026-12-19-000145`, merged into `google-deepmind/formal-conjectures#10842` | [`problems/math/suranyi-erdos-373/`](problems/math/suranyi-erdos-373/) |
| **Connected Still Life** (`OEIS A398723`) | Solved for all `n >= 1` | Exact optimal live-cell counts for `n = 1..50` and closed-form period-16 solution for all `n >= 35` (`d(7) = 19`) | [`problems/math/connected-still-life/`](problems/math/connected-still-life/) |
| **Lollipop Problem** (`OEIS A389624`) | Solved & Lean-verified | `arXiv:2606.06064`, Lean 4 formalization, credited on Wolfram MathWorld, JIS, OEIS, and Palomar | [`problems/math/lollipop-a389624/`](problems/math/lollipop-a389624/) |
| **Long-Legged A's** (`OEIS A397182`) | Solved & Lean-verified | Published OEIS sequence (`b397182.txt` to `9999`), OEIS `A400K Winners`, Wolfram Community Staff Picks | [`problems/math/long-legged-a-a397182/`](problems/math/long-legged-a-a397182/) |
| **OEIS Sequences Audit** | Ongoing curated wins | Verified constructions, proofs, and extensions (`A000758`, `A273354`, `A132297`, `A005312(8)=2670`, and unbeaten backlog) | [`problems/math/oeis-sequences-audit/`](problems/math/oeis-sequences-audit/) |
