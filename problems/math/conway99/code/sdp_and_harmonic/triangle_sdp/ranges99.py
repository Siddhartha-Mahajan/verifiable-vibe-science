import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bvsolve import ranges
N, dim = 231, 44
V = [0.25, 0.0, -0.25]; alpha = [32, 162, 36]
M = [[N*alpha[u]*alpha[v] - (N*alpha[u] if u == v else 0) for v in range(3)] for u in range(3)]
nm = [N*a for a in alpha]
name = {0: '+', 1: '0', 2: '-'}
for d in [int(x) for x in sys.argv[1:]]:
    # also the LP-only range (d=0 means marginals only)
    r = ranges(dim, N, V, M, nm, d)
    print(f'--- P=0 BV degree {d} (ordered-tuple counts; + = 1/4, - = -1/4)', flush=True)
    for c, (s1, lo, s2, hi) in r.items():
        print(f'  ({name[c[0]]},{name[c[1]]},{name[c[2]]}): [{lo:12.0f}, {hi:12.0f}]  {s1[:8]} {s2[:8]}', flush=True)
