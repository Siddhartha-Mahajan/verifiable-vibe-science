# LP relaxation of the linear part (D + I) N = 2J with D symmetric, 0 <= D <= 1, D = 0 on pairs sharing 2 points.
import sys, numpy as np
from scipy.optimize import linprog
from scipy.sparse import lil_matrix
B = [set(map(int, l.split())) for l in open(sys.argv[1]) if l.strip()]
pairs = [(a, b) for a in range(77) for b in range(a + 1, 77) if len(B[a] & B[b]) <= 1]; col = {p: i for i, p in enumerate(pairs)}
rows = []; rhs = []
M = lil_matrix((77 * 22, len(pairs)))
for a in range(77):
    for c in range(22):
        r = a * 22 + c
        for b in range(77):
            if b != a and c in B[b] and (min(a, b), max(a, b)) in col: M[r, col[min(a, b), max(a, b)]] = 1
        rhs.append(1 if c in B[a] else 2)
res = linprog(np.zeros(len(pairs)), A_eq=M.tocsr(), b_eq=rhs, bounds=(0, 1), method='highs')
print(sys.argv[1], 'LP status', res.status, res.message[:60], 'vars', len(pairs))
if res.status == 0:
    x = res.x; print('fractional entries', int(((x > 1e-6) & (x < 1 - 1e-6)).sum()), 'ones', int((x > 1 - 1e-6).sum()))
