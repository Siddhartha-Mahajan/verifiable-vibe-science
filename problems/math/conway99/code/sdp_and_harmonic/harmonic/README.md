# Harmonic Theta Checks (`review_test.py`)

`review_test.py` tests the 24 Dec 2026 review's Idea 1 (`r = 42` from the dual side: `y_1 = 0`, Lemma 3 / flat caps on class-0 norm-4 vectors in `K`) on top of Cinna Davis's harmonic theta-series script from [`1337isnot1337/conway-99`](https://github.com/1337isnot1337/conway-99) (see also [itsdavis.com/projects/conway-99](https://itsdavis.com/projects/conway-99/)).

Because the upstream repository does not include a license file, its source files are **not** redistributed here. To run `review_test.py`, fetch the pinned upstream commit recorded in `third_party/SOURCE_COMMIT` (`a85f9b8a864347487d30a29f00897fc5520cda18`):

```bash
git clone https://github.com/1337isnot1337/conway-99.git /tmp/conway-99-upstream
git -C /tmp/conway-99-upstream checkout "$(cat third_party/SOURCE_COMMIT)"
cp /tmp/conway-99-upstream/code/modular_forms/{core_counts.py,harmonic_theta.py,level_seven_exact.py,level_seven_theta.py,sparse_theta.py,sparse-theta-flags.json,subgraph_counts.py} third_party/

# Example run (requires z3-solver, python-flint, pynauty)
python3 review_test.py --r 42 --degree 10 --families triangle point edge nonedge --y1zero --cap flat
```
