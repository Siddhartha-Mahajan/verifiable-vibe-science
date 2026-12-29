"""2-point Delsarte check for the 231 triangle vectors w_t in R^44.
w_t = sqrt7 * E_{-4} (sum of the 3 vertex indicators), Gram = 4I - Z,
Z = -5I - 3L + E - J  (L = line graph, E = edge counts). Entries of 4I-Z:
4 on the diagonal, 0 for intersecting pairs, 1-k for disjoint pairs with k edges between.
Per triangle with p prisms: n0=32-p (+1/4), n1=144+3p and 18 intersecting (0), n2=36-3p (-1/4), n3=p (-1/2).
Exact rational Gegenbauer sums; P = total prisms, average p = 2P/231."""
from fractions import Fraction as F
n = 44
def geg(K, t):
    P = [F(1), t]
    for k in range(1, K):
        P.append(((2*k + n - 2)*t*P[k] - k*P[k-1]) / (k + n - 2))
    return P
K = 60
G = {c: geg(K, c) for c in (F(1), F(1,4), F(0), F(-1,4), F(-1,2))}
def fk(pbar):
    d = {F(1): 1, F(1,4): 32 - pbar, F(0): 162 + 3*pbar, F(-1,4): 36 - 3*pbar, F(-1,2): pbar}
    return [sum(m*G[c][k] for c, m in d.items()) for k in range(K+1)]
# sanity: sum of multiplicities 231
f0 = fk(F(0))
print("P=0: f_k for k=0..12:", [float(x) for x in f0[:13]])
neg = [k for k, x in enumerate(f0) if x < 0]
print("P=0 negative k:", neg, " min f_k (k>=3):", float(min(f0[3:])))
# scan P: which P make some f_k negative?
bad = []
for P in range(0, 1387):
    f = fk(F(2*P, 231))
    if any(x < 0 for x in f):
        bad.append(P)
print("P values (0..1386) with a negative Gegenbauer sum:", bad[:20], "count", len(bad))
