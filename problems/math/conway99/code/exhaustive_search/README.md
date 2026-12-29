# Exhaustive Layer-Decider Engine (`ext_agy_v3`) & Validation Harness

Native C exact layer-extension solver (`ext_agy_v3.c`) plus self-contained `srg(243, 22, 1, 2)` positive-control validation harness (`harness/pc/`, `harness/bench.json`).

## Files

| File | Description |
|---|---|
| `ext_agy_v3.c` | Native C multi-threaded Sunflower + incremental-$\mathbb{F}_7$ RREF + $G$-Schur PSD + 44×44 Legendre square-det layer decider (`35k–186k nodes/s`) |
| `solve_agy.py` | Python wrapper compiling/invoking `ext_agy_v3.c` via positional modes: `pc \| pc60 \| pc_all \| bench <rcap> <cap> <thr> <layer_names...>` |
| `validate_ext_v3.py` | End-to-end validation suite: `9/9` `srg(243)` controls at true mod-3 rank (`90/81/86`), `3/3` UNSAT at `r - 1`, exact brute-force $\mathbb{F}_7$ audit on `r01` (`72,031` cols), and full `540`-center / `2,964`-petal Sunflower replay |
| `probe_sunflower_v2.py` | Python prototype & Knuth tree-size estimator (`r <= 42` safe and `r <= 38` conditional) |
| `xcp.c`, `xcz.c` | Archived stage-1 exact-cover C baselines (for reference; require binary matrix inputs from the stage-1 generator) |
| `common/lay.py` | Layer loading and algebraic utilities |
| `harness/` | `layerlib.py`, `check.py`, `runner.py`, `positive_control.py`, `bench.json` (30 Conway-99 layers), and `pc/` (`gamma3`, `gamma4`, `twin243` `srg(243)` controls) |

## Quick Build & Validation

```bash
# Compile ext_agy_v3
cc -O3 -march=native -pthread -lm ext_agy_v3.c -o ext_agy_v3

# Run the full srg(243) modular-rank & Sunflower validation suite
python3 validate_ext_v3.py
```
