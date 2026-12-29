"""Check refined identities on a real srg(v,k,1,2): compute true refined triple counts, test
each linear identity, BV PSD, and run refined.build with true per-type counts (exact = true x(I,I,.))."""
import sys, os, itertools; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from refined import build
def load(p):
    E = [tuple(map(int, l.split()[:2])) for l in open(p) if l.strip() and l[0] != '#']
    m = min(map(min, E)); n = max(map(max, E)) - m + 1
    A = np.zeros((n, n), dtype=np.int64)
    for a, b in E: A[a-m, b-m] = A[b-m, a-m] = 1
    return A
A = load(sys.argv[1]); v = len(A); k = int(A[0].sum()); d = int(sys.argv[2])
tri = [(x, y, z) for x in range(v) for y in range(x+1, v) if A[x, y] for z in range(y+1, v) if A[x, z] and A[y, z]]
N = len(tri); Nt = np.zeros((v, N), dtype=np.int64)
for j, t in enumerate(tri): Nt[list(t), j] = 1
ev = np.linalg.eigvalsh(A.astype(float)); s_ = round(ev.min()); r_ = round(sorted(set(np.round(ev)))[-2])
dim = int(np.sum(np.isclose(ev, s_)))
Gr = np.rint(Nt.T @ ((A - r_*np.eye(v)) @ (A - k*np.eye(v))) @ Nt).astype(np.int64)
c = np.gcd.reduce(Gr.ravel()); Gr //= c; g0 = int(Gr[0, 0])
Lm = Nt.T @ Nt; E = Nt.T @ A @ Nt
typ = np.full((N, N), -1)
inter = (Lm == 1); typ[inter] = 0
for kk in range(4): typ[(Lm == 0) & (E == kk)] = 1 + kk
np.fill_diagonal(typ, -1)
types = ['I', 'D0', 'D1', 'D2', 'D3']
present = [t for t in range(5) if (typ == t).any()]
cnt = np.stack([(typ == t).sum(1) for t in range(5)], 1)
print('per-point type counts constant?', [(types[t], int(cnt[:, t].min()), int(cnt[:, t].max())) for t in range(5)])
g = {types[t]: int(Gr[typ == t][0]) for t in present}
print('N', N, 'dim', dim, 'g0', g0, 'g per type', g, 'checks uniform:', all((Gr[typ == t] == g[types[t]]).all() for t in present))
# true refined triple counts
x = np.zeros((5, 5, 5))
for a in range(N):
    ta = typ[a]
    for i in present:
        B = np.flatnonzero(ta == i)
        for j in present:
            C = np.flatnonzero(ta == j)
            sub = typ[np.ix_(B, C)]
            for l in present: x[i, j, l] += (sub == l).sum()
# identities
lamE = None
GG = Gr @ Gr; print('G^2 = c G with c =', GG[0, 1] / Gr[0, 1] if Gr[0, 1] else GG[0, 2]/Gr[0, 2], ' predicted N*g0/dim =', N*g0/dim)
EG = E @ Gr; idx = np.argwhere(Gr != 0)[1]; lamE = EG[idx[0], idx[1]] / Gr[idx[0], idx[1]]
print('E G = lam G, lam =', lamE, ' max deviation', np.abs(EG - lamE*Gr).max())
LG = (Lm - 3*np.eye(N)) @ Gr; print('L G max abs', np.abs(LG).max())
xII = {('I', 'I', types[l]): x[0, 0, l] for l in present}
print('true x(I,I,.):', xII)
# run build with true per-point counts (requires constant per-point counts)
T = [types[t] for t in present]
margT = [[float(cnt[:, i] @ cnt[:, j] - (cnt[:, i].sum() if i == j else 0)) for j in present] for i in present]
nmv = [float(cnt[:, i].sum()) for i in present]
lamL = (LG[idx[0], idx[1]] / Gr[idx[0], idx[1]])
st, t, classes, yv = build(T, g, g0, [0]*len(T), N, dim, d, xII, {types[t]: int(E[typ == t][0]) for t in present}, lamE, lam_L=lamL, margT=margT, nm=nmv)
print('refined build end-to-end on true marginals (lam_L=%s):' % lamL, st, t)
if False:
    T = [types[t] for t in present]
    st, t, classes, yv = build(T, g, g0, [int(cnt[0, t]) for t in present], N, dim, d, xII, {types[t]: int(E[typ == t][0]) for t in present}, lamE)
    print('refined build on true data:', st, t)
else:
    print('per-point counts vary (prisms); build() assumes constant counts, testing identities only')
    # check identities in aggregated form with the true x, per pair type a
    gv = [g.get(types[t], 0) for t in range(5)]; ev_ = [int(E[typ == t][0]) if (typ == t).any() else 0 for t in range(5)]
    for a in present:
        npairs = (typ == a).sum()
        l1 = sum(x[a, 0, c]*gv[c] for c in present) + (g0*npairs if a == 0 else 0)
        l2 = sum(x[a, b, c]*gv[b]*gv[c] for b in present for c in present) + 2*g0*gv[a]*npairs - (N*g0/dim)*gv[a]*npairs
        l3 = sum(x[a, b, c]*ev_[b]*gv[c] for b in present for c in present) + (6*gv[a] + ev_[a]*g0)*npairs - lamE*gv[a]*npairs
        print(f'  type {types[a]}: LG resid {l1:.1f}  GG resid {l2:.1f}  EG resid {l3:.1f}')
