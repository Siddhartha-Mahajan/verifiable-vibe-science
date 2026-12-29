# Near-Miss Search Engines & Exact Local-Optimality Provers

Self-contained C and Python code for orbit-structured near-miss search and local-optimality verification on `srg(99, 14, 1, 2)`.

## C Solvers (Compile with `cc -O3 -march=native -lm`)

| File | Description |
|---|---|
| `gsa.c` | Fast orbit-compressed simulated annealing (evaluates $A^2$ rows only for vertex-orbit reps; $>10^6$ moves/s) |
| `pt.c` | Parallel tempering on orbit variables |
| `pt_gls.c` | Dynamic constraint-weighted (GLS) parallel tempering (found `CAISc = 4,134` in `Z/3 × Z/12`; re-finds `4,074` in `36s`) |
| `pt_gls_l1.c` | `L1`-first GLS parallel tempering with `delta-dev = 0` compound moves (hits `g42b` `4,074` in `0.6s`; found `pn = 81/99`, `CAISc = 4,122`) |
| `pt_l1.c` | `L1`-targeted parallel tempering (counts warm-start seed in best tracker) |
| `lns.c`, `lns_gls_l1.c`, `pt_free_l1.c` | Free-space ruin-and-recreate LNS and `L1`-first GLS-PT without symmetry restrictions |
| `swap23_g42b.c` | Exhaustive `1/2/3`-for-`1/2/3` orbit-swap checker (`12,203,030` moves per graph; proves `g42b` `4,074` graphs are strict Hamming-6 local optima) |

## Python Tools & Generators

| File | Description |
|---|---|
| `block_proof.py`, `cplns_l1_z22.py`, `enum_block.py` | Exact enumeration of all `166,375` `Z/22`-invariant rewirings of the last 11 vertices of `z44_3839` (proves `L1 = 1,298` is unique) |
| `cplns_l1.py` | CP-SAT large-neighborhood search with exact 2-Boolean `L1` encoding and RLT cuts |
| `mkgroups.py`, `enum_b7.py`, `build_tri.py`, `gen_l1_groups.py` | Symmetry-group and local-frame generators (`B_7`, triangle frames, exact-quotient groups) |
| `gens/` | Representative `.gens` files for top families (`g42b`, `g42a`, `g42c_m3neg`, `tri36_s4`, `z3z12`, `z3z3z6`, `agl17`, `z22`, `z44`) and `fix.edges` |

Python dependencies: `numpy`, `ortools` (for `cplns_l1*.py` and `block_proof.py`).
