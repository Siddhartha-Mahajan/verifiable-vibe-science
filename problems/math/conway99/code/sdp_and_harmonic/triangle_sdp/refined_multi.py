"""Refined triangle 3-point SDP with Bachoc-Vallentin blocks in all three nontrivial
eigenspaces of N^T N (review of 24 Dec 2026, item 3a).

R^(#triangles) = <1> + V_theta + V_tau + ker N.  A triangle pair of type (i, e) (i shared points,
e ordered edges between them; self = (3,6), I = (1,4), Dj = (0,j)) has Gram entry
  x_theta = (e - tau*i - 9(k-tau)/v)/(theta-tau)        in V_theta   (dim mult_theta)
  x_tau   = (e - theta*i - 9(k-theta)/v)/(tau-theta)    in V_tau     (dim mult_tau)
  x_ker   = [self] - 9/(v(r+k)) - x_theta/(r+theta) - x_tau/(r+tau)   in ker N (dim #tri - v)
with r = k/2 triangles per point. The same triple counts x(a,b,c) must make the BV blocks PSD
in each of the three spherical codes.

Usage:
  refined_multi.py conway D [which]          which = subset of 'tmk' (tau, theta(m), ker); default all
  refined_multi.py control FILE.edges D [which]
"""
import sys, os, itertools; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cvxpy as cp
from bvcore import gegcoef, Sk

TY = {'I': (1, 4), 'D0': (0, 0), 'D1': (0, 1), 'D2': (0, 2), 'D3': (0, 3)}

def embeddings(v, k, theta, tau, types):
    r = k/2; mt = lambda th, ot: None
    f = (k*(k-1-1))  # unused, kept simple
    # multiplicities from trace: m_theta + m_tau = v-1, theta*m_theta + tau*m_tau = -k
    m_tau = round(((v-1)*theta + k)/(theta - tau)); m_theta = v - 1 - m_tau
    ntri = v*k//6
    def xs(i, e, self_):
        xth = (e - tau*i - 9*(k-tau)/v)/(theta - tau)
        xta = (e - theta*i - 9*(k-theta)/v)/(tau - theta)
        xk = (1.0 if self_ else 0.0) - 9/(v*(r+k)) - xth/(r+theta) - xta/(r+tau)
        return xta, xth, xk
    d0 = xs(3, 6, True)
    out = {}
    for name, j, dim in (('t', 0, m_tau), ('m', 1, m_theta), ('k', 2, ntri - v)):
        out[name] = (dim, [xs(*TY[t], False)[j]/d0[j] for t in types], d0[j])
    return out

def build(types, g, g0, N, dim, d, exact, edges, lam_E, lam_L, margT, nm, embeds, fix=None, verbose=False, tau=None, objective=None):
    T = len(types); ix = {t: i for i, t in enumerate(types)}
    classes = sorted(set(tuple(sorted(c)) for c in itertools.product(range(T), repeat=3)))
    ci = {c: i for i, c in enumerate(classes)}
    y = cp.Variable(len(classes), nonneg=True)
    X = lambda a, b, c: y[ci[tuple(sorted((a, b, c)))]]
    s = N**2
    cons = []
    for a in range(T):
        for b in range(T):
            cons.append(sum(X(a, b, c) for c in range(T)) == margT[a][b]/s)
    gv = [g[t] for t in types]; ev = [edges[t] for t in types]
    for a in range(T):
        npairs = nm[a]
        cons.append(sum(X(a, ix['I'], c)*gv[c] for c in range(T)) + (g0*npairs/s if types[a] == 'I' else 0) == lam_L*gv[a]*npairs/s)
        cons.append(sum(X(a, b, c)*gv[b]*gv[c] for b in range(T) for c in range(T)) + 2*g0*gv[a]*npairs/s == (N*g0/dim)*gv[a]*npairs/s)
        cons.append(sum(X(a, b, c)*ev[b]*gv[c] for b in range(T) for c in range(T)) + (6*gv[a] + ev[a]*g0)*npairs/s == lam_E*gv[a]*npairs/s)
    for cls, val in exact.items():
        cons.append(y[ci[tuple(sorted(ix[t] for t in cls))]] == val/s)
    if fix is not None:
        for c, val in fix.items(): cons.append(y[ci[c]] == val/s)
    tvar = cp.Variable()
    tt = tvar if tau is None else tau
    for (edim, ip) in embeds:
        G = gegcoef(edim-1, d); c0 = 1.0/max(abs(v) for v in ip if v != 0)
        for k in range(d+1):
            m = d - k + 1
            const = N*Sk(k, d, 1.0, 1.0, 1.0, G)
            for i in range(T): const = const + 3*nm[i]*Sk(k, d, 1.0, ip[i], ip[i], G)
            sc = c0**np.arange(m); S = np.outer(sc, sc)/N**2
            M = const*S + sum(y[j]*(sum(Sk(k, d, ip[a], ip[b], ip[e], G) for (a, b, e) in set(itertools.permutations(c)))*S*N**2) for j, c in enumerate(classes))
            nrm = np.abs(const*S).max() + 1e-30
            cons.append((M + M.T)/2/nrm + tt*np.eye(m) >> 0)
    if tau is None:
        pr = cp.Problem(cp.Minimize(tvar), cons + [tvar >= -1]); pr.solve(solver=cp.CLARABEL, verbose=verbose)
        return pr.status, tvar.value, classes, (None if y.value is None else y.value*s)
    out = {}
    for c in (objective or classes):
        r = []
        for sense in (cp.Minimize, cp.Maximize):
            pr = cp.Problem(sense(y[ci[c]]), cons); pr.solve(solver=cp.CLARABEL)
            r.append((pr.status, None if pr.value is None else pr.value*s))
        out[c] = r
    return out

def conway(d, which='tmk', mode='t'):
    types = ['I', 'D0', 'D1', 'D2']
    g = {'I': 0, 'D0': 1, 'D1': 0, 'D2': -1}
    n_per = [18, 32, 144, 36]; N = 231
    edges = {t: TY[t][1] for t in types}
    exact = {('I', 'I', 'I'): 20790, ('I', 'I', 'D0'): 0, ('I', 'I', 'D1'): 33264, ('I', 'I', 'D2'): 16632}
    margT = [[N*n_per[a]*n_per[b] - (N*n_per[a] if a == b else 0) for b in range(4)] for a in range(4)]
    nm = [N*n for n in n_per]
    emb = embeddings(99, 14, 3, -4, types)
    for nme in 'tmk':
        dim, ip, d0 = emb[nme]; print(f'  embedding {nme}: dim {dim}, self {d0:.6f}, ip {[round(x, 6) for x in ip]}')
    E = [emb[w][:2] for w in which]
    if mode == 't':
        st, t, classes, yv = build(types, g, 4, N, 44, d, exact, edges, -12, 0, margT, nm, E)
        print(f'conway P=0 d={d} embeddings={which}: {st} t*={t}', flush=True)
        return st, t
    out = build(types, g, 4, N, 44, d, exact, edges, -12, 0, margT, nm, E, tau=1e-7)
    for c, ((s1, lo), (s2, hi)) in out.items():
        print(f'  {tuple(types[i] for i in c)}: [{lo if lo is None else round(lo)}, {hi if hi is None else round(hi)}] {s1[:8]} {s2[:8]}', flush=True)

def control(path, d, which='tmk'):
    E_ = [tuple(map(int, l.split()[:2])) for l in open(path) if l.strip() and l[0] != '#']
    m = min(map(min, E_)); v = max(map(max, E_)) - m + 1
    A = np.zeros((v, v), dtype=np.int64)
    for a, b in E_: A[a-m, b-m] = A[b-m, a-m] = 1
    k = int(A[0].sum())
    tri = [(x, y, z) for x in range(v) for y in range(x+1, v) if A[x, y] for z in range(y+1, v) if A[x, z] and A[y, z]]
    N = len(tri); Nt = np.zeros((v, N), dtype=np.int64)
    for j, t in enumerate(tri): Nt[list(t), j] = 1
    evs = np.linalg.eigvalsh(A.astype(float)); tau = round(evs.min()); theta = round(sorted(set(np.round(evs)))[-2])
    dim = int(np.sum(np.isclose(evs, tau)))
    Gr = np.rint(Nt.T @ ((A - theta*np.eye(v)) @ (A - k*np.eye(v))) @ Nt).astype(np.int64)
    c = np.gcd.reduce(Gr.ravel()); Gr //= c; g0 = int(Gr[0, 0])
    Lm = Nt.T @ Nt; Em = Nt.T @ A @ Nt
    typ = np.full((N, N), -1); typ[Lm == 1] = 0
    for kk in range(4): typ[(Lm == 0) & (Em == kk)] = 1 + kk
    np.fill_diagonal(typ, -1)
    names = ['I', 'D0', 'D1', 'D2', 'D3']
    present = [t for t in range(5) if (typ == t).any()]; types = [names[t] for t in present]
    cnt = np.stack([(typ == t).sum(1) for t in present], 1)
    g = {names[t]: int(Gr[typ == t][0]) for t in present}
    # numeric projectors in triangle space, to check the closed forms
    J = np.ones((v, v)); Pth = (A - tau*np.eye(v) - (k-tau)/v*J)/(theta-tau); Pta = (A - theta*np.eye(v) - (k-theta)/v*J)/(tau-theta)
    Gth = Nt.T @ Pth @ Nt; Gta = Nt.T @ Pta @ Nt; Gk = np.eye(N) - Nt.T @ np.linalg.inv((Nt @ Nt.T).astype(float)) @ Nt
    emb = embeddings(v, k, theta, tau, types)
    for nme, M in (('t', Gta), ('m', Gth), ('k', Gk)):
        edim, ip, d0 = emb[nme]
        dev = max(np.abs(M[typ == t]/M[0, 0] - ip[i]).max() for i, t in enumerate(present))
        print(f'  embedding {nme}: dim {edim} (numeric rank {np.linalg.matrix_rank(M, tol=1e-6)}), self {d0:.6f} vs {M[0,0]:.6f}, ip {[round(x, 5) for x in ip]}, max dev from closed form {dev:.2e}')
    x = np.zeros((len(present),)*3)
    for a in range(N):
        ta = typ[a]
        idxs = [np.flatnonzero(ta == t) for t in present]
        for i, B in enumerate(idxs):
            for j, C in enumerate(idxs):
                sub = typ[np.ix_(B, C)]
                for l, t in enumerate(present): x[i, j, l] += (sub == t).sum()
    margT = [[float(cnt[:, i] @ cnt[:, j] - (cnt[:, i].sum() if i == j else 0)) for j in range(len(present))] for i in range(len(present))]
    nm = [float(cnt[:, i].sum()) for i in range(len(present))]
    EG = Em @ Gr; idx = np.argwhere(Gr != 0)[1]; lamE = EG[idx[0], idx[1]]/Gr[idx[0], idx[1]]
    LG = (Lm - 3*np.eye(N)) @ Gr; lamL = LG[idx[0], idx[1]]/Gr[idx[0], idx[1]]
    xII = {('I', 'I', t): x[0, 0, l] for l, t in enumerate(types)}
    edges = {t: TY[t][1] for t in types}
    Esel = [emb[w][:2] for w in which]
    # (a) all classes fixed to the true counts: the true configuration must pass
    classes = sorted(set(tuple(sorted(c_)) for c_ in itertools.product(range(len(types)), repeat=3)))
    fix = {c_: x[c_] for c_ in classes}
    st, t, _, _ = build(types, g, g0, N, dim, d, xII, edges, lamE, lamL, margT, nm, Esel, fix=fix)
    print(f'control {os.path.basename(path)} d={d} embeddings={which}, true counts fixed: {st} t*={t}', flush=True)
    # (b) free feasibility
    st, t, _, _ = build(types, g, g0, N, dim, d, xII, edges, lamE, lamL, margT, nm, Esel)
    print(f'control {os.path.basename(path)} d={d} embeddings={which}, free: {st} t*={t}', flush=True)

if __name__ == '__main__':
    if sys.argv[1] == 'conway':
        d = int(sys.argv[2]); which = sys.argv[3] if len(sys.argv) > 3 else 'tmk'
        conway(d, which, sys.argv[4] if len(sys.argv) > 4 else 't')
    else:
        control(sys.argv[2], int(sys.argv[3]), sys.argv[4] if len(sys.argv) > 4 else 'tmk')
