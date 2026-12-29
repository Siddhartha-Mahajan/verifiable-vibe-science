"""Conway 99 triangle code, BV 3-point SDP. mode P0: inner products 1/4, 0, -1/4 with fixed
per-triangle counts 32, 162, 36 (P=0). mode P <P>: adds -1/2; marginals depend on S2=sum p_a^2,
scanned over its range [ (2P)^2/231 , 11*2P ]."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from bvsolve import solve
N, dim = 231, 44
def marg(V, alpha, beta, twoP, S2):
    nv = len(V)
    M = [[N*alpha[u]*alpha[v] + (alpha[u]*beta[v] + alpha[v]*beta[u])*twoP + beta[u]*beta[v]*S2
          - ((N*alpha[u] + beta[u]*twoP) if u == v else 0) for v in range(nv)] for u in range(nv)]
    nm = [N*alpha[u] + beta[u]*twoP for u in range(nv)]
    return M, nm
mode = sys.argv[1]
if mode == 'P0':
    V = [0.25, 0.0, -0.25]; alpha = [32, 162, 36]; beta = [0, 0, 0]
    M, nm = marg(V, alpha, beta, 0, 0)
    for d in [int(x) for x in sys.argv[2:]]:
        st, t, kept, y = solve(dim, N, V, M, nm, d, extra=[((1, 1, 1), 20790)])
        print(f'P=0 d={d}: {st} t*={t:.3e} kept {kept}', flush=True)
        print('   y:', {k: round(float(v)) for k, v in y.items()}, flush=True)
else:
    d = int(sys.argv[2])
    V = [0.25, 0.0, -0.25, -0.5]; alpha = [32, 162, 36, 0]; beta = [-1, 3, -3, 1]
    for P in [int(x) for x in sys.argv[3:]]:
        lo, hi = (2*P)**2/N, 11*2*P
        for S2 in sorted(set([lo, (lo+hi)/2, hi])):
            M, nm = marg(V, alpha, beta, 2*P, S2)
            st, t, kept, y = solve(dim, N, V, M, nm, d)
            print(f'P={P} S2={S2:.1f} d={d}: {st} t*={t:.3e}', flush=True)
