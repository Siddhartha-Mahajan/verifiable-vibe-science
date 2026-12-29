"""Robust BV 3-point feasibility: minimize t s.t. D_k (B_k(y)) D_k + t I >= 0 for every k,
with y >= 0 meeting the marginal equalities. Rows forced to zero (diagonal entry identically 0
on the marginal polytope, checked by LP) are removed. Rows scaled by c^i, c = 1/max|v|.
Returns t*: <= ~0 means feasible, clearly > 0 means infeasible at this degree."""
import itertools
import numpy as np, cvxpy as cp
from bvcore import gegcoef, Sk
def solve(dim, N, Vf, margT, nm, d, extra=None, verbose=False):
    nv = len(Vf); G = gegcoef(dim-1, d)
    classes = sorted(set(tuple(sorted(c)) for c in itertools.product(range(nv), repeat=3)))
    y = cp.Variable(len(classes), nonneg=True); ci = {c: i for i, c in enumerate(classes)}
    cons = []
    for i in range(nv):
        for j in range(nv):
            cons.append(sum(y[ci[tuple(sorted((i, j, l)))]] for l in range(nv)) == float(margT[i][j])/N**2)
    if extra:
        for (c, lo) in extra: cons.append(y[ci[c]] >= lo/N**2)
    c0 = 1.0/max(abs(v) for v in Vf)
    blocks = []
    for k in range(d+1):
        m = d - k + 1
        const = N*Sk(k, d, 1.0, 1.0, 1.0, G)
        for i in range(nv): const = const + 3*nm[i]*Sk(k, d, 1.0, Vf[i], Vf[i], G)
        coefs = [sum(Sk(k, d, Vf[a], Vf[b], Vf[e], G) for (a, b, e) in set(itertools.permutations(c))) for c in classes]
        sc = c0**np.arange(m); S = np.outer(sc, sc) / N**2
        const = const*S; coefs = [C*S*N**2 for C in coefs]
        blocks.append((k, const, coefs))
    # forced-zero rows: LP max of each diagonal entry
    keep = {}
    for (k, const, coefs) in blocks:
        m = const.shape[0]; kp = []
        for i in range(m):
            diag = const[i, i] + sum(y[j]*coefs[j][i, i] for j in range(len(classes)))
            p = cp.Problem(cp.Maximize(diag), cons); p.solve(solver=cp.CLARABEL)
            mx = p.value if p.status.startswith('optimal') else np.inf
            scale = max(abs(const[i, i]), max(abs(C[i, i]) for C in coefs) * (np.abs(np.array([float(r) for row in margT for r in row])).max())/N**2, 1e-300)
            if mx > 1e-9*scale: kp.append(i)
        keep[k] = kp
    t = cp.Variable()
    sdp = list(cons)
    for (k, const, coefs) in blocks:
        kp = keep[k]
        if not kp: continue
        M = const[np.ix_(kp, kp)] + sum(y[j]*coefs[j][np.ix_(kp, kp)] for j in range(len(classes)))
        nrm = np.abs(const[np.ix_(kp, kp)]).max() + 1e-30
        sdp.append((M + M.T)/2/nrm + t*np.eye(len(kp)) >> 0)
    pr = cp.Problem(cp.Minimize(t), sdp + [t >= -1])
    pr.solve(solver=cp.CLARABEL, verbose=verbose)
    return pr.status, t.value, {k: len(v) for k, v in keep.items()}, dict(zip(classes, N**2*y.value if y.value is not None else [None]*len(classes)))

def ranges(dim, N, Vf, margT, nm, d, extra=None, tau=1e-7, targets=None):
    """min/max of each class count (per ordered tuple) over the BV region relaxed by tau."""
    nv = len(Vf); G = gegcoef(dim-1, d)
    classes = sorted(set(tuple(sorted(c)) for c in itertools.product(range(nv), repeat=3)))
    y = cp.Variable(len(classes), nonneg=True); ci = {c: i for i, c in enumerate(classes)}
    cons = [sum(y[ci[tuple(sorted((i, j, l)))]] for l in range(nv)) == float(margT[i][j])/N**2
            for i in range(nv) for j in range(nv)]
    if extra:
        for (c, lo) in extra: cons.append(y[ci[c]] >= lo/N**2)
    c0 = 1.0/max(abs(v) for v in Vf)
    for k in range(d+1):
        m = d - k + 1
        const = N*Sk(k, d, 1.0, 1.0, 1.0, G)
        for i in range(nv): const = const + 3*nm[i]*Sk(k, d, 1.0, Vf[i], Vf[i], G)
        coefs = [sum(Sk(k, d, Vf[a], Vf[b], Vf[e], G) for (a, b, e) in set(itertools.permutations(c))) for c in classes]
        sc = c0**np.arange(m); S = np.outer(sc, sc)/N**2
        M = const*S + sum(y[j]*(coefs[j]*S*N**2) for j in range(len(classes)))
        nrm = np.abs(const*S).max() + 1e-30
        cons.append((M + M.T)/2/nrm + tau*np.eye(m) >> 0)
    out = {}
    for c in (targets or classes):
        lo = cp.Problem(cp.Minimize(y[ci[c]]), cons); lo.solve(solver=cp.CLARABEL)
        hi = cp.Problem(cp.Maximize(y[ci[c]]), cons); hi.solve(solver=cp.CLARABEL)
        out[c] = (lo.status, None if lo.value is None else lo.value*N**2, hi.status, None if hi.value is None else hi.value*N**2)
    return out
