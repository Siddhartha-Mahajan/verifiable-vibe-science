"""Idea 1, strongest fair version: the K (x) A_2 system coupled to the ordinary theta series of K.

Adds Theta_K in M_22(Gamma_0(7)) (dim 15, basis from b, s, m as in tensor_theta_basis.py), with
  Theta_K(-1/(7 t)) = -7^(r/2) t^22 Theta_H(t),
and the exact links between the two series:
  tuples (w,0), (0,w), (w,-w) give 3 N_K(n) inside A_n and 3 N_H(n) inside B_n (n even),
  B_n = 3 N_H(n) for n = 14, 16, 18, 20;  A_4 = 3 N_K(4) when y1 = 0.
usage: tensor_theta_joint.py R [--P free|VALUE] [--nmax M]
"""
import sys, pickle, time, argparse
from fractions import Fraction
from flint import fmpz_poly, fmpq_mat, fmpq
import z3

ap = argparse.ArgumentParser()
ap.add_argument('r', type=int); ap.add_argument('--P', default='0'); ap.add_argument('--nmax', type=int, default=120)
ap.add_argument('--k8', type=int, default=1386); ap.add_argument('--only1', action='store_true')
a = ap.parse_args()
d = pickle.load(open('basis.pkl', 'rb'))
N, D = d['N'], d['D']
prim = [[Fraction(*x) for x in r_] for r_ in d['prim']]
sc2 = Fraction(1, 3 ** 22 * 7 ** a.r)
dual = [[Fraction(*x) * sc2 for x in r_] for r_ in d['dual']]

# ---- degree-1 space M_22(Gamma_0(7)) from b (wt 1), s, m (wt 3)
M1 = N // 2 + 1
def tr(p):
    c = p.coeffs(); return fmpz_poly(c[:M1]) if len(c) > M1 else p
def euler(e, step):
    co = [0] * M1; co[0] = 1
    for n in range(step, M1, step):
        for _ in range(abs(e)):
            if e > 0:
                for i in range(M1 - 1, n - 1, -1): co[i] -= co[i - n]
            else:
                for i in range(n, M1): co[i] += co[i - n]
    return fmpz_poly(co)
def shift(p, k): return fmpz_poly(([0] * k + [int(x) for x in p.coeffs()])[:M1])
co = [0] * M1
R = int(M1 ** 0.5) * 2 + 3
for x in range(-R, R + 1):
    for y in range(-R, R + 1):
        v = x * x + x * y + 2 * y * y
        if v < M1: co[v] += 1
b = fmpz_poly(co)
s = shift(tr(euler(3, 1) * euler(3, 7)), 1)
m = tr(euler(7, 1) * euler(-1, 7)) - 49 * shift(tr(euler(7, 7) * euler(-1, 1)), 2)
def pw(p, e):
    out = fmpz_poly([1])
    for _ in range(e): out = tr(out * p)
    return out
rows, drows = [], []
for t in range(8):
    for j in range(t + 1):
        k = t - j; i = 22 - 3 * t
        p = tr(tr(pw(b, i) * pw(s, j)) * pw(m, k))
        c = [int(x) for x in p.coeffs()]; c += [0] * (M1 - len(c))
        sign = (-1) ** ((i + j + k) // 2 + j)
        rows.append([Fraction(x) for x in c]); drows.append([Fraction(-sign * x) for x in c])
def Qm(rs): return fmpq_mat(len(rs), M1, [fmpq(x.numerator, x.denominator) for r_ in rs for x in r_])
E, rk = Qm(rows).rref()
assert rk == 15, rk
# pick 15 independent monomials, then echelonise
import itertools
T_ = Qm(rows).transpose(); Et, _ = T_.rref()
pivr = []; r_ = 0
for c in range(len(rows)):
    if r_ < 15 and Et[r_, c] != 0: pivr.append(c); r_ += 1
S1 = Qm([rows[t] for t in pivr]); D1 = Qm([drows[t] for t in pivr])
E1, _ = S1.rref(); piv1 = []; r_ = 0
for c in range(M1):
    if r_ < 15 and E1[r_, c] != 0: piv1.append(c); r_ += 1
U = fmpq_mat(15, 15, [S1[r_, c] for r_ in range(15) for c in piv1]).inv()
P1 = U * S1; Dd = U * D1
sc1 = Fraction(7) ** 11 / Fraction(7) ** (a.r // 2)
p1 = [[Fraction(int(P1[r_, c].p), int(P1[r_, c].q)) for c in range(M1)] for r_ in range(15)]
d1 = [[Fraction(int(Dd[r_, c].p), int(Dd[r_, c].q)) * sc1 for c in range(M1)] for r_ in range(15)]
# control: b^22 is its own dual at r = 22
if a.r == 22:
    tgt = [int(x) for x in pw(b, 22).coeffs()]
    xs = [Fraction(tgt[c]) for c in piv1]
    print("control b^22 self-dual:", [sum(xs[t] * d1[t][n] for t in range(15)) for n in range(M1)] == tgt[:M1])

x = [z3.Real(f'A{t}') for t in range(D)]
u = [z3.Real(f'n{t}') for t in range(15)]
def rv(f): return z3.RatVal(f.numerator, f.denominator)
def A(n): return x[n] if n < D else z3.Sum([rv(prim[t][n]) * x[t] for t in range(D) if prim[t][n]])
def B(n): return z3.Sum([rv(dual[t][n]) * x[t] for t in range(D) if dual[t][n]])
def NK(k): return z3.Sum([rv(p1[t][k]) * u[t] for t in range(15) if p1[t][k]])     # vectors of norm 2k in K
def NH(k): return z3.Sum([rv(d1[t][k]) * u[t] for t in range(15) if d1[t][k]])     # vectors of norm 2k in H
sv = z3.SolverFor('QF_LRA')
P = z3.Real('P'); sv.add(P >= 0)
if a.P != 'free': sv.add(P == int(a.P))
sv.add(NK(0) == 1, NK(1) == 0, NH(0) == 1)
for k in range(1, 7): sv.add(NH(k) == 0)
sv.add(NK(2) >= 462, NK(3) >= 24948, NK(4) >= a.k8)
for k in range(M1 - 1): sv.add(NK(k) >= 0, NH(k) >= 0)
if not a.only1:
    sv.add(x[0] == 1, x[1] == 0, x[2] == 0, x[3] == 0, x[5] == 0, B(0) == 1)
    for n in list(range(1, 14)) + [15, 17, 19]: sv.add(B(n) == 0)
    sv.add(x[4] == 3 * NK(2), x[6] >= 3 * NK(3) + 4 * P, x[7] >= 94248 - 48 * P,
           x[8] >= 3 * NK(4) + 648648 + 72 * P, x[9] >= 6669432)
    for n in (14, 16, 18, 20): sv.add(B(n) == 3 * NH(n // 2))
    for n in range(a.nmax):
        if n % 2 == 0 and 2 <= n and n // 2 < M1 - 1:   # n = 0 is the single pair (0,0)
            sv.add(A(n) >= 3 * NK(n // 2))
            if n > 20: sv.add(B(n) >= 3 * NH(n // 2))
        else:
            sv.add(A(n) >= 0, B(n) >= 0)
t0 = time.time(); res = sv.check()
print(f"{'degree-1 only' if a.only1 else 'joint'} r={a.r} P={a.P} k8={a.k8} nmax={a.nmax}: {res}  ({time.time()-t0:.1f}s)", flush=True)
if res == z3.sat and not a.only1:
    mdl = sv.model()
    def val(e):
        v = mdl.eval(e, model_completion=True); return Fraction(v.numerator_as_long(), v.denominator_as_long())
    xs = [val(t) for t in x]; us = [val(t) for t in u]
    Av = [sum(xs[t] * prim[t][n] for t in range(D)) for n in range(N)]
    Bv = [sum(xs[t] * dual[t][n] for t in range(D)) for n in range(N)]
    nk = [sum(us[t] * p1[t][k] for t in range(15)) for k in range(M1 - 1)]
    nh = [sum(us[t] * d1[t][k] for t in range(15)) for k in range(M1 - 1)]
    bad = [n for n in range(1, N - 2) if (Av[n] < (3 * nk[n // 2] if n % 2 == 0 else 0)) or (Bv[n] < (3 * nh[n // 2] if n % 2 == 0 else 0))]
    print(f"   exact check to q^{N-3}: violated at {bad[:8]}")
    print("   |K(4)|, |K(6)|, |K(8)| =", [float(v) for v in nk[2:5]], "  |H(14..24)| =", [float(v) for v in nh[7:13]])
