# F7 rank of Q = I + 2A - J on the 39-vertex closure L of random layers (r <= 42 is Lean-checked, so the
# 60 outer vertices can add at most 42 - rank(Q_L) dimensions over F7). Also on the 243 control (prime 3? no: skip).
import os, sys, random, numpy as np
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ext_core import Layer
def rank_mod(Mx, p):
    A = Mx.copy() % p; n, m = A.shape; r = 0
    for c in range(m):
        piv = next((i for i in range(r, n) if A[i, c]), None)
        if piv is None: continue
        A[[r, piv]] = A[[piv, r]]; A[r] = (A[r] * pow(int(A[r, c]), p - 2, p)) % p
        for i in range(n):
            if i != r and A[i, c]: A[i] = (A[i] - A[i, c] * A[r]) % p
        r += 1
    return r
if __name__ != '__main__': raise SystemExit
rng = random.Random(int(sys.argv[1])); hist = {}
def inv():
    p = list(range(12)); rng.shuffle(p); a = [0] * 12
    for i in range(0, 12, 2): a[p[i]] = p[i + 1]; a[p[i + 1]] = p[i]
    return a
done = 0
while done < int(sys.argv[2]):
    a, b, c = inv(), inv(), inv(); s = list(range(12)); rng.shuffle(s)
    S = np.zeros((36, 36), int)
    for i in range(12):
        S[i, a[i]] = S[12 + i, 12 + b[i]] = S[24 + i, 24 + c[i]] = 1
        for x, y in ((i, 12 + i), (i, 24 + i), (12 + i, 24 + s[i])): S[x, y] = S[y, x] = 1
    L = Layer(14, S)
    if (L.M < 0).any(): continue
    done += 1
    AL = (L.GL == L.ga).astype(int)  # adjacency on L recovered from the Gram pattern
    Q = 2 * AL - 1; np.fill_diagonal(Q, 0)  # I + 2A - J: zero diagonal
    r7 = rank_mod(Q, 7); hist[r7] = hist.get(r7, 0) + 1
print('F7 rank of Q_L over', done, 'layers:', dict(sorted(hist.items())), '-> outer vertices can add at most 42 - that')
