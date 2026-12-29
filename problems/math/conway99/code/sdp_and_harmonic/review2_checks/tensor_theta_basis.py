"""Idea 1 of the 24 Dec reply: theta series of K (x) A_2 in M_44(Gamma_0(21)).

Builds an exact echelon basis of the W_3 = +1 part of M_44(Gamma_0(21)) together with the
Fricke (W_21) image of every basis element. No modular forms library is used.

Generators (q-series with integer coefficients):
  level 3, character chi_{-3}:  a = sum q^(x^2+xy+y^2) (wt 1),  w = 2 eta(t)^9/eta(3t)^3 - a^3 (wt 3)
        used as a1 = a(t), a7 = a(7t), w1, w7
  level 7, character chi_{-7}:  b = sum q^(x^2+xy+2y^2) (wt 1), s = eta(t)^3 eta(7t)^3 (wt 3),
        m = eta(t)^7/eta(7t) - 49 eta(7t)^7/eta(t) (wt 3);  used as b1, b3 = b(3t), s1, s3, m1, m3
Transformation rules (derived by hand, checked below on real lattices):
  X(-1/(3z)) = -i 3^(k/2) z^k X(z)            for X = a, w
  Y(-1/(7z)) = lam 7^(k/2) z^k Y(z)           lam = -i (b), +i (s), -i (m)
  W_21:  X1 -> -i 3^(k/2) 7^k t^k X7,  X7 -> -i 3^(k/2) t^k X1,
         Y1 -> lam 7^(k/2) 3^k t^k Y3, Y3 -> lam 7^(k/2) t^k Y1
  W_3:   X1 -> i X1, X7 -> i X7,  Y1 -> -3^(k/2) Y3,  Y3 -> 3^(-k/2) Y1
Only products with an even number of level-3 factors and an even number of level-7 factors
(trivial character) and total weight 44 are used.
"""
import sys, pickle, time, random
from fractions import Fraction
from flint import fmpz_poly, nmod_mat, fmpq_mat, fmpq

N = int(sys.argv[1]) if len(sys.argv) > 1 else 320
NS = int(sys.argv[2]) if len(sys.argv) > 2 else 2500
W = 44
PR = (1 << 61) - 1
random.seed(1)
t0 = time.time()

def tr(p):
    c = p.coeffs()
    return fmpz_poly(c[:N]) if len(c) > N else p
def ser(co): return fmpz_poly(co[:N])
def binary_theta(A, B, C):
    co = [0] * N
    R = int(N ** 0.5) * 2 + 3
    for x in range(-R, R + 1):
        for y in range(-R, R + 1):
            v = A * x * x + B * x * y + C * y * y
            if v < N: co[v] += 1
    return ser(co)
def euler(e, step):
    """prod_{n>=1} (1 - q^(step n))^e, e may be negative."""
    co = [0] * N; co[0] = 1
    for n in range(step, N, step):
        if e > 0:
            for _ in range(e):
                for i in range(N - 1, n - 1, -1): co[i] -= co[i - n]
        else:
            for _ in range(-e):
                for i in range(n, N): co[i] += co[i - n]
    return ser(co)
def shift(p, k): return ser([0] * k + [int(x) for x in p.coeffs()])
def dil(p, d):
    c = [int(x) for x in p.coeffs()]; out = [0] * N
    for i, x in enumerate(c):
        if i * d < N: out[i * d] = x
    return ser(out)
def row(p, n=None):
    n = n or N
    c = [int(x) for x in p.coeffs()][:n]
    return c + [0] * (n - len(c))

a = binary_theta(1, 1, 1)
b = binary_theta(1, 1, 2)
bb3 = tr(euler(9, 1) * euler(-3, 3))                  # eta(t)^9/eta(3t)^3
cc3 = shift(tr(euler(9, 3) * euler(-3, 1)), 1) * 27   # 27 eta(3t)^9/eta(t)^3
a3 = tr(tr(a * a) * a)
assert row(a3) == row(tr(bb3 + cc3)), "a^3 = b^3 + c^3 failed"
w = bb3 - cc3
s = shift(tr(euler(3, 1) * euler(3, 7)), 1)
v = tr(euler(7, 1) * euler(-1, 7))
vp = shift(tr(euler(7, 7) * euler(-1, 1)), 2)
b3_ = tr(tr(b * b) * b)
assert row(b3_) == row(tr(v + 13 * s + 49 * vp)), "b^3 = v + 13 s + 49 v' failed"
m = v - 49 * vp
# checks of the weight-3 generators on real lattices
k12 = [Fraction(2 * x + y, 3) for x, y in zip(row(tr(a3 * a3), 6), row(tr(w * w), 6))]
print("Coxeter-Todd theta from (2a^6 + w^2)/3:", [str(x) for x in k12], "(expect 1, 0, 756, 4032, ...)")
A6 = row(tr(v + 49 * s + 343 * vp), 6); A6d = row(tr(v + 7 * s + 7 * vp), 6)
print("A_6 theta from v + 49 s + 343 v':", A6, "(expect 1, 42, 210, ...)")
print("sqrt7 A_6^* theta from its Fricke image:", A6d, "(expect 1, 0, 0, 14, ...)")

# generator table: name -> (series, weight, kind, position)   kind '3' or '7', position 0 = at t, 1 = at 7t / 3t
G = {}
for nm, f, k in (('a', a, 1), ('w', w, 3)):
    G[nm + '1'] = (f, k, '3', 0); G[nm + '7'] = (dil(f, 7), k, '3', 1)
LAM = {'b': -1, 's': +1, 'm': -1}   # lam = LAM * i  ... b:-i, s:+i, m:-i
for nm, f, k in (('b', b, 1), ('s', s, 3), ('m', m, 3)):
    G[nm + '1'] = (f, k, '7', 0); G[nm + '3'] = (dil(f, 3), k, '7', 1)
NAMES = ['a1', 'a7', 'w1', 'w7', 'b1', 'b3', 's1', 's3', 'm1', 'm3']
IDX = {n: i for i, n in enumerate(NAMES)}
PARTNER = {'a1': 'a7', 'a7': 'a1', 'w1': 'w7', 'w7': 'w1', 'b1': 'b3', 'b3': 'b1',
           's1': 's3', 's3': 's1', 'm1': 'm3', 'm3': 'm1'}
POW = {n: [fmpz_poly([1])] for n in NAMES}
def gpow(n, e):
    L = POW[n]
    while len(L) <= e: L.append(tr(L[-1] * G[n][0]))
    return L[e]
CACHE = {}
def mono(e):
    if e not in CACHE:
        p = fmpz_poly([1])
        for n, x in zip(NAMES, e):
            if x: p = tr(p * gpow(n, x))
        CACHE[e] = p
    return CACHE[e]
def weight(e): return sum(G[n][1] * x for n, x in zip(NAMES, e))
def ok(e):
    n3 = sum(x for n, x in zip(NAMES, e) if G[n][2] == '3')
    n7 = sum(x for n, x in zip(NAMES, e) if G[n][2] == '7')
    return weight(e) == W and n3 % 2 == 0 and n7 % 2 == 0
def fricke(e):
    """mono(e)(-1/(21 t)) = t^44 * const * mono(e*).  Returns (const as Fraction, e*)."""
    out = [0] * len(NAMES); p3 = 0; p7 = 0; n3 = n7 = ns = 0   # half-exponents of 3 and 7 (doubled)
    for n, x in zip(NAMES, e):
        if not x: continue
        _, k, kind, pos = G[n]
        out[IDX[PARTNER[n]]] = x
        if kind == '3':
            n3 += x; p3 += k * x
            if pos == 0: p7 += 2 * k * x
        else:
            n7 += x; p7 += k * x
            if pos == 0: p3 += 2 * k * x
            if n[0] == 's': ns += x
    assert p3 % 2 == 0 and p7 % 2 == 0
    sign = (-1) ** (n3 // 2 + n7 // 2 + ns)
    return Fraction(sign * 3 ** (p3 // 2) * 7 ** (p7 // 2)), tuple(out)
def w3(e):
    """mono(e)|W_3 = const * mono(e').  Returns (const as Fraction, e')."""
    out = list(e); n3 = 0; sgn = 1; p3 = 0
    for n, x in zip(NAMES, e):
        if not x: continue
        _, k, kind, pos = G[n]
        if kind == '3': n3 += x
        else:
            out[IDX[n]] -= x; out[IDX[PARTNER[n]]] += x
            if pos == 0: sgn *= (-1) ** x; p3 += k * x
            else: p3 -= k * x
    assert p3 % 2 == 0
    c = Fraction(3) ** (p3 // 2) if p3 >= 0 else Fraction(1, 3 ** (-p3 // 2))
    return (-1) ** (n3 // 2) * sgn * c, tuple(out)

def sample():
    """Random admissible exponent vector."""
    while True:
        T = random.randint(0, 14)
        e = [0] * len(NAMES)
        for _ in range(T): e[random.choice([2, 3, 6, 7, 8, 9])] += 1
        for _ in range(W - 3 * T): e[random.choice([0, 1, 4, 5])] += 1
        e = tuple(e)
        if ok(e): return e
def rank_and_pivots(rows):
    R = len(rows); C = len(rows[0])
    T = nmod_mat(C, R, [rows[r][c] % PR for c in range(C) for r in range(R)], PR)
    E, rk = T.rref()
    piv = []; r = 0
    for c in range(R):
        if r < rk and int(E[r, c]) != 0:
            piv.append(c); r += 1
            if r == rk: break
    return rk, piv

S = set()
while len(S) < NS: S.add(sample())
S = sorted(S)
rk_all, piv_all = rank_and_pivots([row(mono(e)) for e in S])
print(f"{len(S)} sampled monomials, rank {rk_all} (dim M_44(Gamma_0(21)) = 116)  {time.time()-t0:.1f}s", flush=True)
assert rk_all == 116
base = [S[t] for t in piv_all]

def lin(pairs):
    """sum of const * mono as fmpq row."""
    out = [Fraction(0)] * N
    for c, e in pairs:
        r_ = row(mono(e))
        for i in range(N):
            if r_[i]: out[i] += c * r_[i]
    return out
plus, minus = [], []
for e in base:
    om, ep = w3(e)
    for sgn, bucket in ((1, plus), (-1, minus)):
        prim = lin([(Fraction(1), e), (sgn * om, ep)])
        if not any(prim): continue
        c1, f1 = fricke(e); c2, f2 = fricke(ep)
        dual = lin([(c1, f1), (sgn * om * c2, f2)])
        bucket.append((e, prim, dual))
def introws(bucket):
    out = []
    for _, prim, _ in bucket:
        den = 1
        for x in prim: den = den * x.denominator // __import__('math').gcd(den, x.denominator)
        out.append([int(x * den) for x in prim])
    return out
rk_p, piv_p = rank_and_pivots(introws(plus))
rk_m, _ = rank_and_pivots(introws(minus))
print("W_3 = +1 dimension:", rk_p, "  W_3 = -1 dimension:", rk_m, "  sum:", rk_p + rk_m, flush=True)
assert rk_p + rk_m == 116

D = rk_p
def Qm(rows): return fmpq_mat(len(rows), N, [fmpq(x.numerator, x.denominator) for r in rows for x in r])
Sm = Qm([plus[t][1] for t in piv_p]); Tm = Qm([plus[t][2] for t in piv_p])
E, rk = Sm.rref(); assert rk == D
pivcols = []; r = 0
for c in range(N):
    if r < D and E[r, c] != 0:
        pivcols.append(c); r += 1
print("pivot exponents:", pivcols, flush=True)
P = fmpq_mat(D, D, [Sm[r, c] for r in range(D) for c in pivcols])
U = P.inv()
prim = U * Sm; dual = U * Tm
def tolist(Mx): return [[(int(Mx[r, c].p), int(Mx[r, c].q)) for c in range(N)] for r in range(D)]
pickle.dump(dict(N=N, D=D, piv=pivcols, prim=tolist(prim), dual=tolist(dual)), open("basis.pkl", "wb"))
print("basis written", f"{time.time()-t0:.1f}s", flush=True)

# ---- control: Lambda = 22 copies of B = [2,1;1,4] (7-modular): K = H = Lambda, r = 22.
# Theta_{Lambda (x) A2} = f2^22 with f2 = Theta_{B (x) A2} (weight 2).
NC = 40
R = 12
def nrm(x): return 2 * x[0] * x[0] + 2 * x[0] * x[1] + 4 * x[1] * x[1]
def ip(x, y): return 2 * x[0] * y[0] + x[0] * y[1] + x[1] * y[0] + 4 * x[1] * y[1]
small = [(x, y) for x in range(-R, R + 1) for y in range(-R, R + 1) if nrm((x, y)) <= 4 * NC]
f2 = [0] * NC
for x in small:
    nx = nrm(x)
    for y in small:
        q = nx + ip(x, y) + nrm(y)
        if q < NC: f2[q] += 1
print("Theta_{B(x)A2} =", f2[:10])
w2 = [('a1', 'a1'), ('a1', 'a7'), ('a7', 'a7'), ('b1', 'b1'), ('b1', 'b3'), ('b3', 'b3')]
def e2(pair):
    e = [0] * len(NAMES)
    for n in pair: e[IDX[n]] += 1
    return tuple(e)
rk2, piv2 = rank_and_pivots([row(mono(e2(p)), NC) for p in w2])
bk = [e2(w2[t]) for t in piv2]
Am = fmpq_mat(len(bk), len(bk), [fmpq(row(mono(k_))[n]) for n in range(len(bk) + 0) for k_ in bk])
# solve on the first len(bk) coefficients where the matrix is invertible, then verify all NC
import itertools
for cols in itertools.combinations(range(12), len(bk)):
    Am = fmpq_mat(len(bk), len(bk), [fmpq(row(mono(k_))[n]) for n in cols for k_ in bk])
    if Am.det() != 0: break
sol = Am.solve(fmpq_mat(len(bk), 1, [fmpq(f2[n]) for n in cols]))
cf = [Fraction(int(sol[t, 0].p), int(sol[t, 0].q)) for t in range(len(bk))]
chk = lin(list(zip(cf, bk)))
assert all(chk[n] == f2[n] for n in range(NC)), "weight-2 fit failed"
print("f2 = " + " + ".join(f"({c})*{[n for n,x in zip(NAMES,k_) for _ in range(x)]}" for c, k_ in zip(cf, bk)))
W_SAVE = W
for name, act, expect in (('W_3', w3, '+1 or -1'), ('Fricke', fricke, '+21 or -21')):
    img = []
    for c, k_ in zip(cf, bk):
        c2, k2 = act(k_); img.append((c * c2, k2))
    sI = lin(img); ratio = sI[0] / chk[0]
    print(f"control weight 2: image under {name} = ({ratio}) * f2 ? {all(sI[n] == ratio * chk[n] for n in range(N))}   (expected {expect})")
# weight-44 control: f2^22 must lie in the + space and its Fricke dual must be f2^22 again (r = 22)
F = fmpz_poly([int(x) for x in chk]); F44 = fmpz_poly([1])
for _ in range(22): F44 = tr(F44 * F)
tgt = row(F44)
x = [Fraction(tgt[c]) for c in pivcols]
prim_l = [[Fraction(*prim_ij) for prim_ij in r_] for r_ in tolist(prim)]
dual_l = [[Fraction(*d_ij) for d_ij in r_] for r_ in tolist(dual)]
recon = [sum(x[t] * prim_l[t][n] for t in range(D)) for n in range(N)]
dl = [sum(x[t] * dual_l[t][n] for t in range(D)) / (3 ** 22 * 7 ** 22) for n in range(N)]
print("control weight 44: f2^22 in the W_3=+1 space?", recon == tgt, "  Fricke dual with r=22 equals f2^22?", dl == tgt)
