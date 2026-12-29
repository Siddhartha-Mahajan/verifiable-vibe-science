"""Idea 2 of the 24 Dec reply: rooted search on a Grassmannian.

Fix a vertex o, its neighbourhood graph A1 and the incidence No between the non-neighbours and the
neighbours. Then the non-neighbour graph B is forced on col(No), and on ker(No^T) it has eigenvalues
r and s only:   B = Bbase - (r - s) Q0 Pi Q0^T,   Pi a projector of rank m in ker(No^T).
An srg exists with this root iff some Pi makes B a 0/1 matrix with zero diagonal.
We minimise F = sum_w B_ww^2 + sum_{w<w'} B_ww'^2 (B_ww' - 1)^2 over Pi by L-BFGS from random starts.

usage: rooted_grassmann.py CASE STARTS [maxiter] [seed]
CASE: petersen | hs (Hoffman-Singleton) | gewirtz | k3k3 | c99 | c243   (all have a forced No)
"""
import sys, time, itertools
import numpy as np
from scipy.optimize import minimize

def moore(k):                       # srg(k^2+1, k, 0, 1)
    A1 = np.zeros((k, k))
    No = np.zeros((k * (k - 1), k))
    for i in range(k):
        No[i * (k - 1):(i + 1) * (k - 1), i] = 1
    return (k * k + 1, k, 0, 1), A1, No
def mu2(k):                         # srg(1 + k + k(k-1)/2, k, 0, 2)
    A1 = np.zeros((k, k))
    prs = list(itertools.combinations(range(k), 2))
    No = np.zeros((len(prs), k))
    for w, (i, j) in enumerate(prs): No[w, i] = No[w, j] = 1
    return (1 + k + len(prs), k, 0, 2), A1, No
def lam1mu2(k):                     # srg(v, k, 1, 2): neighbourhood = k/2 disjoint edges
    t = k // 2
    A1 = np.zeros((k, k))
    for i in range(t): A1[2 * i, 2 * i + 1] = A1[2 * i + 1, 2 * i] = 1
    rows = [(2 * i + e1, 2 * j + e2) for i, j in itertools.combinations(range(t), 2) for e1 in (0, 1) for e2 in (0, 1)]
    No = np.zeros((len(rows), k))
    for w, (x, y) in enumerate(rows): No[w, x] = No[w, y] = 1
    return (1 + k + len(rows), k, 1, 2), A1, No
CASES = {'petersen': lambda: moore(3), 'hs': lambda: moore(7), 'clebsch': lambda: mu2(5), 'gewirtz': lambda: mu2(10),
         'k3k3': lambda: lam1mu2(4), 'c99': lambda: lam1mu2(14), 'c243': lambda: lam1mu2(22)}

def setup(case):
    (v, k, lam, mu), A1, No = CASES[case]()
    n2 = No.shape[0]
    disc = ((lam - mu) ** 2 + 4 * (k - mu)) ** 0.5
    r, s = ((lam - mu) + disc) / 2, ((lam - mu) - disc) / 2
    R = mu * np.ones((n2, k)) + (lam - mu) * No - No @ A1
    Bfix = R @ np.linalg.pinv(No)
    assert np.allclose(Bfix, Bfix.T, atol=1e-9), "forced part not symmetric"
    U, sv, _ = np.linalg.svd(No, full_matrices=True)
    rk = int((sv > 1e-9).sum())
    Q0 = U[:, rk:]
    d = n2 - rk
    Bbase = Bfix + r * Q0 @ Q0.T
    m = (np.trace(Bfix) + r * d) / (r - s)
    assert abs(m - round(m)) < 1e-8, m
    m = int(round(m))
    return dict(v=v, k=k, lam=lam, mu=mu, r=r, s=s, A1=A1, No=No, n2=n2, d=d, m=m, Q0=Q0, Bbase=Bbase)

def make_fg(S):
    Q0, Bbase, gap, d, m, n2 = S['Q0'], S['Bbase'], S['r'] - S['s'], S['d'], S['m'], S['n2']
    I = np.eye(n2, dtype=bool)
    def B_of(Y):
        Qy, _ = np.linalg.qr(Y)
        W = Q0 @ Qy
        return Bbase - gap * W @ W.T
    def fg(y):
        Y = y.reshape(d, m)
        Qy, Ry = np.linalg.qr(Y)
        W = Q0 @ Qy
        Bm = Bbase - gap * W @ W.T
        dg = np.diag(Bm).copy()
        off = Bm.copy(); off[I] = 0.0
        f = (dg ** 2).sum() + 0.5 * (off ** 2 * (off - 1) ** 2).sum()
        G = off * (off - 1) * (2 * off - 1)
        G[I] = 2 * dg
        M = -gap * (Q0.T @ G @ Q0)
        MQ = M @ Qy
        g = 2 * (MQ - Qy @ (Qy.T @ MQ)) @ np.linalg.inv(Ry).T
        return f, g.ravel()
    return fg, B_of

def verify(S, Bm):
    Br = np.rint(Bm)
    if np.abs(Bm - Br).max() > 1e-3 or Br.min() < 0 or Br.max() > 1 or np.abs(np.diag(Br)).max() > 0: return False
    k, n2, v = S['k'], S['n2'], S['v']
    A = np.zeros((v, v))
    A[0, 1:k + 1] = A[1:k + 1, 0] = 1
    A[1:k + 1, 1:k + 1] = S['A1']; A[k + 1:, 1:k + 1] = S['No']; A[1:k + 1, k + 1:] = S['No'].T; A[k + 1:, k + 1:] = Br
    J = np.ones((v, v)); Iv = np.eye(v)
    return bool(np.array_equal(A @ A, k * Iv + S['lam'] * A + S['mu'] * (J - Iv - A)))

if __name__ == '__main__':
    case = sys.argv[1]; starts = int(sys.argv[2])
    maxiter = int(sys.argv[3]) if len(sys.argv) > 3 else 5000
    seed = int(sys.argv[4]) if len(sys.argv) > 4 else 0
    S = setup(case)
    print(f"{case}: srg({S['v']},{S['k']},{S['lam']},{S['mu']}), r={S['r']:g}, s={S['s']:g}, non-neighbours {S['n2']}, "
          f"ker(No^T) dim {S['d']}, projector rank {S['m']}, Grassmannian Gr({S['m']},{S['d']}) dim {S['m']*(S['d']-S['m'])}", flush=True)
    if case == 'c99':
        vals = sorted(set(np.round(S['Bbase'], 9).ravel()))
        print("  distinct entries of Bbase:", vals)
    if S['m'] == 0 or S['m'] == S['d']:
        Bf = S['Bbase'] - (S['r'] - S['s']) * S['Q0'] @ S['Q0'].T if S['m'] == S['d'] else S['Bbase']
        print("  nothing to optimise: B is forced. valid srg:", verify(S, Bf)); sys.exit()
    fg, B_of = make_fg(S)
    rng = np.random.default_rng(seed)
    finals = []; wins = 0; t0 = time.time()
    for it in range(starts):
        y0 = rng.standard_normal(S['d'] * S['m'])
        res = minimize(fg, y0, jac=True, method='L-BFGS-B', options=dict(maxiter=maxiter, maxfun=4 * maxiter, ftol=1e-15, gtol=1e-10))
        Bm = B_of(res.x.reshape(S['d'], S['m']))
        good = verify(S, Bm)
        wins += good; finals.append(res.fun)
        if good and wins == 1: print(f"  first exact srg at start {it}, F = {res.fun:.2e}", flush=True)
    if not finals: sys.exit()
    finals = np.array(finals)
    print(f"  {starts} starts, {time.time()-t0:.0f}s: exact graphs found {wins}; final F min {finals.min():.3g}, median {np.median(finals):.3g}, max {finals.max():.3g}", flush=True)
