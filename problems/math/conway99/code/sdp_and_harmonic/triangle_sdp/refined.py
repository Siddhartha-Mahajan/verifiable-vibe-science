"""Refined triangle 3-point SDP at P=0 (Conway 99), or for a real srg(v,k,1,2) control.
Relation types between distinct triangles: I (share a point), D0, D1, D2, D3 (disjoint, k edges).
Unnormalised Gram g: Conway: I:0, Dk:1-k, self 4. ip = g/4.
Exact per-pair identities (hold for every pair, so they hold summed over each pair type):
  (L G)_{ab} = 0                    (L = I-relation adjacency)
  (G G)_{ab} = (N/dim) g_ab         (Gram = (N/dim) x projection)
  (E G)_{ab} = theta*conj g_ab      with E = N^T A N (ordered edge counts) -> derived below generally
and the exact counts x(I,I,.) from the point stars. PSD: BV blocks on ip-aggregated counts."""
import sys, os, itertools; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cvxpy as cp
from bvcore import gegcoef, Sk
def build(types, g, g0, n_per, N, dim, d, exact, edges, lam_E, tau=None, objective=None, verbose=False, lam_L=0, margT=None, nm=None):
    """types: list of names; g: dict type->unnormalised Gram; g0 self Gram; n_per: per-point counts
    (assumed constant over points); exact: dict class->count; edges: dict type->ordered edge count e(a,b)
    (self has e=6); lam_E: eigenvalue so that E G = lam_E G."""
    T = len(types); ix = {t: i for i, t in enumerate(types)}
    classes = sorted(set(tuple(sorted(c)) for c in itertools.product(range(T), repeat=3)))
    ci = {c: i for i, c in enumerate(classes)}
    y = cp.Variable(len(classes), nonneg=True)
    X = lambda a, b, c: y[ci[tuple(sorted((a, b, c)))]]
    s = N**2   # y stores count / N^2
    cons = []
    for a in range(T):
        for b in range(T):
            mv = margT[a][b] if margT is not None else N*n_per[a]*n_per[b] - (N*n_per[a] if a == b else 0)
            cons.append(sum(X(a, b, c) for c in range(T)) == mv/s)
    if nm is None: nm = [N*n_per[i] for i in range(T)]
    gv = [g[t] for t in types]; eL = [1 if t == 'I' else 0 for t in types]; ev = [edges[t] for t in types]
    for a in range(T):     # pair (p,q) of type a; c over all other triangles
        npairs = nm[a]
        # L G = 0: sum_{c: rel(p,c)=I} g(c,q) + [type a is I]*g0 = 0
        cons.append(sum(X(a, ix['I'], c)*gv[c] for c in range(T)) + (g0*npairs/s if types[a] == 'I' else 0) == lam_L*gv[a]*npairs/s)
        # G G = (N g0/dim) G: sum_c g(p,c) g(c,q) + 2 g0 g(p,q) = (N/dim) g(p,q)
        cons.append(sum(X(a, b, c)*gv[b]*gv[c] for b in range(T) for c in range(T)) + 2*g0*gv[a]*npairs/s == (N*g0/dim)*gv[a]*npairs/s)
        # E G = lam_E G: sum_c e(p,c) g(c,q) + e_self*g(p,q) + e(p,q)*g0 = lam_E g(p,q)
        cons.append(sum(X(a, b, c)*ev[b]*gv[c] for b in range(T) for c in range(T)) + (6*gv[a] + ev[a]*g0)*npairs/s == lam_E*gv[a]*npairs/s)
    for cls, val in exact.items():
        cons.append(y[ci[tuple(sorted(ix[t] for t in cls))]] == val/s)
    # BV blocks on inner products
    ip = [gv[i]/g0 for i in range(T)]
    G = gegcoef(dim-1, d); c0 = 1.0/max(abs(v) for v in ip if v != 0)
    tvar = cp.Variable()
    for k in range(d+1):
        m = d - k + 1
        const = N*Sk(k, d, 1.0, 1.0, 1.0, G)
        for i in range(T): const = const + 3*nm[i]*Sk(k, d, 1.0, ip[i], ip[i], G)
        sc = c0**np.arange(m); S = np.outer(sc, sc)/N**2
        M = const*S + sum(y[j]*(sum(Sk(k, d, ip[a], ip[b], ip[e], G) for (a, b, e) in set(itertools.permutations(c)))*S*N**2) for j, c in enumerate(classes))
        nrm = np.abs(const*S).max() + 1e-30
        cons.append((M + M.T)/2/nrm + (tvar if tau is None else tau)*np.eye(m) >> 0)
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
if __name__ == '__main__':
    types = ['I', 'D0', 'D1', 'D2']
    g = {'I': 0, 'D0': 1, 'D1': 0, 'D2': -1}
    n_per = [18, 32, 144, 36]
    edges = {'I': 4, 'D0': 0, 'D1': 1, 'D2': 2}
    exact = {('I', 'I', 'I'): 20790, ('I', 'I', 'D0'): 0, ('I', 'I', 'D1'): 33264, ('I', 'I', 'D2'): 16632}
    d = int(sys.argv[1]); mode = sys.argv[2] if len(sys.argv) > 2 else 't'
    if mode == 't':
        st, t, classes, yv = build(types, g, 4, n_per, 231, 44, d, exact, edges, -12)
        print(f'refined P=0 d={d}: {st} t*={t}')
        if yv is not None:
            for c, v in zip(classes, yv): print('  ', tuple(types[i] for i in c), round(v))
    else:
        out = build(types, g, 4, n_per, 231, 44, d, exact, edges, -12, tau=1e-7)
        for c, ((s1, lo), (s2, hi)) in out.items():
            print(f'  {tuple(types[i] for i in c)}: [{lo if lo is None else round(lo)}, {hi if hi is None else round(hi)}] {s1[:8]} {s2[:8]}', flush=True)
