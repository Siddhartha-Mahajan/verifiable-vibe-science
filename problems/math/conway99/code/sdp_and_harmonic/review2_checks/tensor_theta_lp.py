"""Exact LP for Idea 1 (theta series of K (x) A_2), using basis.pkl from tensor_theta_basis.py.

Unknowns: A_0..A_58 = first coefficients of Theta_{K (x) A_2}; every other coefficient A_n and every
coefficient B_n of Theta_{H (x) A_2} = (Fricke image)/(3^22 7^r) is an exact rational linear form in them.
Constraints (reviewer's Lemma 1): A_0 = B_0 = 1, A_1 = 0, B_n = 0 for n in 1..13, 15, 17, 19,
floors at q^4, q^6..q^9, A_n >= 0, B_n >= 0.
usage: tensor_theta_lp.py R [--y1 free|0] [--P free|VALUE] [--k8 VALUE] [--n4 VALUE] [--nmax M] [--minH 14|22]
"""
import sys, pickle, time, argparse
from fractions import Fraction
import z3

ap = argparse.ArgumentParser()
ap.add_argument('r', type=int)
ap.add_argument('--y1', default='0')
ap.add_argument('--P', default='0')
ap.add_argument('--k8', type=int, default=1386)
ap.add_argument('--n4', type=int, default=None, help='fix |K(4)| (only meaningful with y1 = 0)')
ap.add_argument('--nmax', type=int, default=200)
ap.add_argument('--minH', type=int, default=14)
ap.add_argument('--nofloors', action='store_true')
ap.add_argument('--show', action='store_true')
a = ap.parse_args()

d = pickle.load(open('basis.pkl', 'rb'))
N, D, piv = d['N'], d['D'], d['piv']
assert piv == list(range(D))
prim = [[Fraction(*x) for x in r_] for r_ in d['prim']]
scale = Fraction(1, 3 ** 22 * 7 ** a.r)
dual = [[Fraction(*x) * scale for x in r_] for r_ in d['dual']]
x = [z3.Real(f'A{t}') for t in range(D)]
def rv(f): return z3.RatVal(f.numerator, f.denominator)
def A(n): return x[n] if n < D else z3.Sum([rv(prim[t][n]) * x[t] for t in range(D) if prim[t][n]])
def B(n): return z3.Sum([rv(dual[t][n]) * x[t] for t in range(D) if dual[t][n]])

s = z3.SolverFor('QF_LRA')
P = z3.Real('P'); y1 = z3.Real('y1')
s.add(P >= 0, y1 >= 0)
if a.P != 'free': s.add(P == int(a.P))
if a.y1 != 'free': s.add(y1 == int(a.y1))
s.add(x[0] == 1, x[1] == 0, x[2] == 3 * y1, B(0) == 1)
if a.y1 == '0': s.add(x[3] == 0, x[5] == 0)
half = a.minH + a.minH // 2          # smallest Q with u, v, u+v all nonzero
zeros = [n for n in range(1, half) if n < a.minH or n % 2 == 1]
for n in zeros: s.add(B(n) == 0)
if not a.nofloors:
    s.add(x[4] >= 1386, x[6] >= 74844 + 4 * P, x[7] >= 94248 - 48 * P,
          x[8] >= 3 * a.k8 + 648648 + 72 * P, x[9] >= 6669432)
if a.n4 is not None: s.add(x[4] == 3 * a.n4)
for n in range(a.nmax):
    s.add(A(n) >= 0, B(n) >= 0)
t0 = time.time()
res = s.check()
print(f"r={a.r} y1={a.y1} P={a.P} k8={a.k8} n4={a.n4} minH={a.minH} dual zeros={len(zeros)} nmax={a.nmax}: {res}  ({time.time()-t0:.1f}s)", flush=True)
if res == z3.sat:
    m = s.model()
    def val(e):
        v = m.eval(e, model_completion=True)
        return Fraction(v.numerator_as_long(), v.denominator_as_long())
    xs = [val(t) for t in x]
    Av = [sum(xs[t] * prim[t][n] for t in range(D)) for n in range(N)]
    Bv = [sum(xs[t] * dual[t][n] for t in range(D)) for n in range(N)]
    negA = [n for n in range(N) if Av[n] < 0]; negB = [n for n in range(N) if Bv[n] < 0]
    print(f"   exact check to q^{N-1}: negative A at {negA[:8]}, negative B at {negB[:8]}")
    if a.show:
        print("   P =", val(P), " A_4..A_12 =", [float(v) for v in Av[4:13]])
        print("   B_14..B_24 =", [float(v) for v in Bv[14:25]])
