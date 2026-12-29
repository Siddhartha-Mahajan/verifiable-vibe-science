import os
# Exhaustive: all Z/22-invariant rewirings of the edges touching the last 11 vertices, everything else fixed.
# Labels of the 11-block can be shifted (commutes with the group), so the first chosen pair is taken up to shift.
# usage: enum_block.py LANE LANES
import sys, itertools, numpy as np
from collections import Counter
lane, lanes = int(sys.argv[1]), int(sys.argv[2]); N = 99
g = list(map(int, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gens/z22.gens')).read().split())); assert len(g) == 99
L = [tuple(map(int, l.split()[:2])) for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../graphs/pareto/S004103_C3839_L11298_L21694_2f38a0b8c8e6.edges')) if l.strip() and l[0] != '#']; m = min(map(min, L))
A0 = np.zeros((N, N), np.float32)
for a, b in L: A0[a - m, b - m] = A0[b - m, a - m] = 1
assert (A0[g][:, g] == A0).all()
def orbit(x, y):
    M = np.zeros((N, N), np.float32); s = (x, y)
    while True:
        M[x, y] = M[y, x] = 1; x, y = g[x], g[y]
        if M[x, y] and (x, y) in (s, s[::-1]): return M
iu = np.triu_indices(N, 1)
def l1(A): C = A @ A; return int(np.abs(C - 2 + A)[iu].sum())
assert l1(A0) == 1298
base = A0.copy(); base[88:, :] = 0; base[:, 88:] = 0
halves = []; seen = set()
for r in range(88):
    if r in seen: continue
    x = r
    while x not in seen: seen.add(x); x = g[x]
    halves.append((r, 14 - int(base[r].sum())))
print('halves and free degree', halves, flush=True)
inner = []; T = np.zeros((N, N))
for y in range(89, 99):
    if not T[88, y]: M = orbit(88, y); T += M; inner.append(M)
need = 14 - sum(2 * d for _, d in halves); assert need == 2 and len(inner) == 5
opts = []
for r, d in halves: opts.append([sum(orbit(r, 88 + z) for z in c) for c in itertools.combinations(range(11), d)])
sh = lambda c: min(tuple(sorted((z + s) % 11 for z in c)) for s in range(11))
# translation of the 11-block that commutes with g on it
cyc = [88]; 
while g[cyc[-1]] != 88: cyc.append(g[cyc[-1]])
assert len(cyc) == 11; idx = {v: i for i, v in enumerate(cyc)}
r0, d0 = halves[0]; first = [i for i, c in enumerate(itertools.combinations(range(11), d0)) if (lambda k: k == sh(k))(tuple(sorted(idx[88 + z] for z in c)))]
hist = Counter(); n = 0; jobs = [(i, f, j) for i in range(5) for f in first for j in range(len(opts[1]))]
for i, f, j in jobs[lane::lanes]:
    P = base + inner[i] + opts[0][f] + opts[1][j]
    for u in opts[2]:
        Q = P + u; B = np.stack([Q + w for w in opts[3]])
        C = B @ B; e = np.abs(C - 2 + B); v = (e.sum((1, 2)) - np.trace(e, axis1=1, axis2=2)) / 2
        for x in v: hist[int(x)] += 1
        n += len(B)
assert (B.sum(1) == 14).all()
print('lane', lane, 'checked', n, 'lowest', sorted(hist.items())[:4], flush=True)
