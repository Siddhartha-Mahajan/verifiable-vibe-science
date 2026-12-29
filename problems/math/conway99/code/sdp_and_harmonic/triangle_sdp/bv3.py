"""Bachoc-Vallentin 3-point SDP feasibility for the 231 triangle vectors in R^44.
Unit vectors w_t/2. Inner products: 1/4 (disjoint, 0 edges), 0 (intersecting or 1 edge),
-1/4 (2 edges), -1/2 (3 edges = prism). Unknowns: x[(u,v,t)] = number of ordered triples of
distinct triangles (a,b,c) with <a,b>=u, <a,c>=v, <b,c>=t (fully symmetric in u,v,t).
Constraints: x>=0, marginals sum_t x(u,v,t) = sum_a n_u(a) n_v(a) - [u=v] sum_a n_u(a),
and for every k: sum over C^3 of S_k^n(u,v,t) is PSD (degenerate triples included).
mode P0: P=0 so n_u(a) is constant. mode P: total prisms P with S2 = sum_a p_a^2 free in its range."""
import sys, itertools
from fractions import Fraction as F
import numpy as np, cvxpy as cp
n, N = 44, 231
def gegcoef(m, K):
    # coefficients (as polynomials in s, low->high) of Gegenbauer P_k^m, P(1)=1, k<=K
    P = [[F(1)], [F(0), F(1)]]
    for k in range(1, K):
        a = [F(0)] + [c*(2*k+m-2) for c in P[k]]
        b = P[k-1] + [F(0)]*(len(a)-len(P[k-1]))
        P.append([(x - k*y)/(k+m-2) for x, y in zip(a, b)])
    return P
def Qk(k, u, v, t, G):
    # ((1-u^2)(1-v^2))^{k/2} P_k^{n-1}((t-uv)/sqrt(...)) as an exact polynomial value
    c = G[k]; w = (1-u*u)*(1-v*v); s = t - u*v
    return sum(c[e]*s**e*w**((k-e)//2) for e in range(len(c)) if c[e] != 0)
def Sk(k, d, u, v, t, G):
    m = d - k + 1
    out = np.zeros((m, m))
    for (a, b, c) in set(itertools.permutations((u, v, t))):
        pass
    perms = list(itertools.permutations((u, v, t)))
    for (a, b, c) in perms:
        q = Qk(k, a, b, c, G)
        for i in range(m):
            for j in range(m):
                out[i, j] += float(a**i * b**j * q) / 6
    return out
def run(d, mode, P=0, extra=True):
    G = gegcoef(n-1, d)
    if mode == 'P0':
        V = [F(1,4), F(0), F(-1,4)]
        alpha = {F(1,4): 32, F(0): 162, F(-1,4): 36}; beta = {c: 0 for c in V}
    else:
        V = [F(1,4), F(0), F(-1,4), F(-1,2)]
        alpha = {F(1,4): 32, F(0): 162, F(-1,4): 36, F(-1,2): 0}
        beta = {F(1,4): -1, F(0): 3, F(-1,4): -3, F(-1,2): 1}
    classes = sorted(set(tuple(sorted(c)) for c in itertools.product(V, repeat=3)))
    y = {c: cp.Variable(nonneg=True) for c in classes}     # count per ordered tuple in class
    S2 = cp.Variable(nonneg=True)
    cons = []
    twoP = F(2*P)
    def marg(u, v):   # sum_a n_u n_v - [u=v] sum_a n_u, affine in S2
        const = N*alpha[u]*alpha[v] + (alpha[u]*beta[v]+alpha[v]*beta[u])*twoP
        if u == v: const -= N*alpha[u] + beta[u]*twoP
        return float(const) + float(beta[u]*beta[v])*S2
    for u in V:
        for v in V:
            cons.append(sum(y[tuple(sorted((u, v, t)))] for t in V) == marg(u, v))
    if mode == 'P':
        pmax = 11
        cons += [S2 >= float(twoP*twoP/N), S2 <= float(pmax*twoP)]
    else:
        cons += [S2 == 0]
    if extra and mode == 'P0':
        # ordered triples of pairwise-intersecting triangles: all through one point (no
        # "triangle of triangles" exists), 99*7*6*5 = 20790; all have pairwise ip 0
        cons.append(y[(F(0), F(0), F(0))] >= 20790)
    # per-point degenerate multiplicities
    nm = {u: float(N*alpha[u] + beta[u]*twoP) for u in V}   # sum_a n_u(a)
    for k in range(d+1):
        m = d - k + 1
        M = N*Sk(k, d, F(1), F(1), F(1), G)
        for u in V:
            M = M + 3*nm[u]*Sk(k, d, F(1), u, u, G)
        expr = M
        for c in classes:
            perms = set(itertools.permutations(c))
            expr = expr + y[c] * (len(perms)) * Sk(k, d, *c, G)
        expr = (expr + expr.T)/2 / N**2
        cons.append(expr >> 0)
    prob = cp.Problem(cp.Minimize(0), cons)
    prob.solve(solver=cp.CLARABEL)
    return prob.status, {str(c): (None if y[c].value is None else round(float(y[c].value), 1)) for c in classes}, S2.value
if __name__ == '__main__':
    mode = sys.argv[1]; d = int(sys.argv[2])
    if mode == 'P0':
        st, y, _ = run(d, 'P0')
        print('P=0 degree', d, st); print(y)
    else:
        for P in [int(x) for x in sys.argv[3:]]:
            st, y, s2 = run(d, 'P', P)
            print('P', P, 'degree', d, st, 'S2', s2, flush=True)
