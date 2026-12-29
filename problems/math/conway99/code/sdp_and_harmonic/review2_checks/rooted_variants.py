"""Two stronger optimisers for the rooted Grassmannian problem (see rooted_grassmann.py).
  anneal: Langevin steps on the Grassmannian with a falling temperature, then L-BFGS polish
  rrr:    relaxed reflect-reflect between {0/1 matrices} and {B = Bbase - gap Q0 Pi Q0^T}
usage: rooted_variants.py CASE anneal STARTS STEPS T0 T1 ETA [seed]
       rooted_variants.py CASE rrr STARTS ITERS BETA [seed]
"""
import sys, time, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy.optimize import minimize
from rooted_grassmann import setup, make_fg, verify

case, mode, starts = sys.argv[1], sys.argv[2], int(sys.argv[3])
S = setup(case); fg, B_of = make_fg(S)
d, m, n2, gap, Q0, Bbase = S['d'], S['m'], S['n2'], S['r'] - S['s'], S['Q0'], S['Bbase']
print(f"{case} {mode}: Gr({m},{d})", flush=True)
t0 = time.time(); wins = 0; finals = []
if mode == 'anneal':
    steps, T0, T1, eta = int(sys.argv[4]), float(sys.argv[5]), float(sys.argv[6]), float(sys.argv[7])
    rng = np.random.default_rng(int(sys.argv[8]) if len(sys.argv) > 8 else 0)
    for it in range(starts):
        Y, _ = np.linalg.qr(rng.standard_normal((d, m)))
        for t in range(steps):
            T = T0 * (T1 / T0) ** (t / max(1, steps - 1))
            f, g = fg(Y.ravel())
            Z = rng.standard_normal((d, m)); Z -= Y @ (Y.T @ Z)
            Y, _ = np.linalg.qr(Y - eta * g.reshape(d, m) + (2 * eta * T) ** 0.5 * Z)
        res = minimize(fg, Y.ravel(), jac=True, method='L-BFGS-B', options=dict(maxiter=5000, maxfun=20000, ftol=1e-15, gtol=1e-10))
        good = verify(S, B_of(res.x.reshape(d, m))); wins += good; finals.append(res.fun)
        if good and wins == 1: print(f"  first exact srg at start {it}", flush=True)
else:
    iters, beta = int(sys.argv[4]), float(sys.argv[5])
    rng = np.random.default_rng(int(sys.argv[6]) if len(sys.argv) > 6 else 0)
    val = S['k'] - S['mu']
    def PA(X):                                   # nearest matrix of the spectral form
        Mx = Q0.T @ (Bbase - (X + X.T) / 2) @ Q0 / gap
        w, V = np.linalg.eigh(Mx)
        Wm = Q0 @ V[:, -m:]
        return Bbase - gap * Wm @ Wm.T
    def PC(X):                                   # nearest symmetric 0/1 matrix with zero diagonal
        Xs = (X + X.T) / 2
        out = (Xs > 0.5).astype(float); np.fill_diagonal(out, 0.0)
        return out
    for it in range(starts):
        Y, _ = np.linalg.qr(rng.standard_normal((d, m)))
        X = B_of(Y) + 0.1 * rng.standard_normal((n2, n2)); X = (X + X.T) / 2
        good = False; best = 1e9
        for t in range(iters):
            c = PC(X); a_ = PA(2 * c - X)
            gapn = np.abs(a_ - c).max(); best = min(best, float(((a_ - c) ** 2).sum()))
            if gapn < 1e-9:
                good = verify(S, c); break
            X = X + beta * (a_ - c)
        wins += good; finals.append(best)
        if good and wins == 1: print(f"  first exact srg at start {it}, iteration {t}", flush=True)
finals = np.array(finals)
print(f"  {starts} starts, {time.time()-t0:.0f}s: exact graphs found {wins}; best residual min {finals.min():.3g}, median {np.median(finals):.3g}", flush=True)
