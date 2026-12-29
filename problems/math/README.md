# Math Problems

Each subfolder under `problems/math/` is either a **full hosted project** (self-contained code, verified artifacts, and standalone verifier) or a **pointer folder** summarizing a problem whose full code and proofs live in a dedicated repository.

| Folder | Type | Status | Summary |
|---|---|---|---|
| [`conway99/`](conway99/) | Hosted project | Open | Complete 16-graph Pareto frontier (`CAISc = 4,134/4,950`, `L1 = 1,298`, `SCORE = 4,074`), standalone verifier, native C layer-decider (`r <= 38` UNSAT on `q04`/`r01`), SDP/modular-form tests |
| [`connected-still-life/`](connected-still-life/) | Pointer + overview | Solved (`n >= 1`) | Exact optimal connected still lifes (`OEIS A398723`) for all $n \ge 1$: `n = 1..50` + sharp period-16 closed form for all $n \ge 35$ |
| [`suranyi-erdos-373/`](suranyi-erdos-373/) | Pointer | Solved & Lean-verified | Two-factor Erdős #373 (`PALOMAR-2026-12-19-000145`, merged into `google-deepmind/formal-conjectures#10842`) |
| [`lollipop-a389624/`](lollipop-a389624/) | Pointer | Solved & Lean-verified | Lollipop problem (`OEIS A389624`, `arXiv:2606.06064`, MathWorld / JIS / Palomar) |
| [`long-legged-a-a397182/`](long-legged-a-a397182/) | Pointer | Solved & Lean-verified | Long-legged A's (`OEIS A397182`, OEIS `A400K Winners`, Wolfram Community Staff Picks) |
| [`oeis-sequences-audit/`](oeis-sequences-audit/) | Pointer | Ongoing | Curated verified OEIS wins (`A005312(8)=2670`, `A132297`, `A000758`, `A273354`, and unbeaten backlog) |
