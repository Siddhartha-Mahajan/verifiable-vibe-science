"""Positive control. (1) random points: direct BV sums PSD (implementation check).
(2) srg(243,22,1,2): triangle vectors in the -5 eigenspace (dim 110); true inner products,
direct BV sums over all ordered triples via counts; SDP with the true marginals must be feasible."""
import sys, os, itertools, collections; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cvxpy as cp
from bvcore import gegcoef, Sk, Sk_vec
d = int(sys.argv[2]) if len(sys.argv) > 2 else 6
# (1) random points
rng = np.random.default_rng(0)
for n in (5, 44):
    X = rng.standard_normal((25, n)); X /= np.linalg.norm(X, axis=1)[:, None]
    G = gegcoef(n-1, d); Gm = X @ X.T; Gm = np.clip(Gm, -1, 1)
    idx = np.array(list(itertools.product(range(25), repeat=3)))
    U, V, T = Gm[idx[:, 0], idx[:, 1]], Gm[idx[:, 0], idx[:, 2]], Gm[idx[:, 1], idx[:, 2]]
    mins = [np.linalg.eigvalsh(Sk_vec(k, d, U, V, T, G)).min() / np.abs(np.linalg.eigvalsh(Sk_vec(k, d, U, V, T, G))).max() for k in range(d+1)]
    print(f'random n={n}: min relative eigenvalue per k', np.round(mins, 6))
# (2) srg243
def load(p):
    E = [tuple(map(int, l.split()[:2])) for l in open(p) if l.strip() and l[0] != '#']
    m = min(map(min, E)); n = max(map(max, E)) - m + 1
    A = np.zeros((n, n), dtype=np.int64)
    for a, b in E: A[a-m, b-m] = A[b-m, a-m] = 1
    return A
A = load(sys.argv[1]); v = len(A); k = int(A[0].sum())
assert (A @ A + A == (k-2)*np.eye(v, dtype=int) + 2).all()
tri = [(x, y, z) for x in range(v) for y in range(x+1, v) if A[x, y] for z in range(y+1, v) if A[x, z] and A[y, z]]
N = len(tri); Nt = np.zeros((v, N), dtype=np.int64)
for j, t in enumerate(tri): Nt[list(t), j] = 1
ev = np.linalg.eigvalsh(A.astype(float)); s = round(ev.min()); r = round(sorted(set(np.round(ev)))[-2])
E = (A - r*np.eye(v)) @ (A - k*np.eye(v))   # proportional to E_s, positive multiple
Gr = Nt.T @ E @ Nt                           # integer Gram (unnormalised)
Gr = np.rint(Gr).astype(np.int64); g0 = Gr[0, 0]; assert (np.diag(Gr) == g0).all()
dim = int(np.sum(np.isclose(ev, s)))
vals = sorted(set(Gr[np.triu_indices(N, 1)].tolist()))
print(f'{sys.argv[1].split("/")[-1]}: N={N} triangles, dim={dim}, inner products (x/{g0}):', vals)
code = {x: i for i, x in enumerate(vals)}; C = np.vectorize(code.get)(Gr); np.fill_diagonal(C, -1)
nv = len(vals); Vf = [x/g0 for x in vals]
# per-point counts and true triple counts
cnt = np.stack([(C == i).sum(1) for i in range(nv)], 1)   # N x nv
trip = np.zeros((nv, nv, nv))
for a in range(N):
    ca = C[a]; others = np.flatnonzero(ca >= 0)
    sub = C[np.ix_(others, others)]
    for i in range(nv):
        bi = others[ca[others] == i]
        if len(bi) == 0: continue
        rows = C[np.ix_(bi, others)]            # <b,c> codes, b with <a,b>=i
        cv = ca[others]
        for j in range(nv):
            mask = cv == j
            rj = rows[:, mask]
            for l in range(nv): trip[i, j, l] += (rj == l).sum()
# BV direct from true counts
G = gegcoef(dim-1, d)
def bvsum(kk, trip_, nm):
    M = N*Sk(kk, d, 1.0, 1.0, 1.0, G)
    for i in range(nv): M += 3*nm[i]*Sk(kk, d, 1.0, Vf[i], Vf[i], G)
    for i, j, l in itertools.product(range(nv), repeat=3):
        if trip_[i, j, l]: M += trip_[i, j, l]*Sk(kk, d, Vf[i], Vf[j], Vf[l], G)
    return (M + M.T)/2
nm = cnt.sum(0)
print('true data, min relative eigenvalue per k:', [round(np.linalg.eigvalsh(bvsum(kk, trip, nm)).min()/np.abs(np.linalg.eigvalsh(bvsum(kk, trip, nm))).max(), 8) for kk in range(d+1)])
# SDP with true marginals
classes = sorted(set(tuple(sorted(c)) for c in itertools.product(range(nv), repeat=3)))
y = {c: cp.Variable(nonneg=True) for c in classes}
cons = []
margT = cnt.T @ cnt - np.diag(nm)
for i in range(nv):
    for j in range(nv):
        cons.append(sum(y[tuple(sorted((i, j, l)))] for l in range(nv)) == float(margT[i, j]))
for kk in range(d+1):
    M = N*Sk(kk, d, 1.0, 1.0, 1.0, G)
    for i in range(nv): M = M + 3*nm[i]*Sk(kk, d, 1.0, Vf[i], Vf[i], G)
    ex = M
    for c in classes:
        ex = ex + y[c]*sum(Sk(kk, d, Vf[a], Vf[b], Vf[e], G) for (a, b, e) in set(itertools.permutations(c)))
    cons.append(((ex + ex.T)/2)/N**2 >> 0)
from bvsolve import solve
st, tv, kept, _ = solve(dim, N, Vf, margT.tolist(), nm.tolist(), d)
print(f'robust solve with true marginals: {st} t*={tv:.3e} kept rows per k {kept}')
