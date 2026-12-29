# Positive control: replay the TRUE completion of a known srg(243,22,1,2) layer through ext_core's tests.
# Every step must pass; otherwise a test (or its constants) is wrong and would also kill a real Conway graph.
import os, sys, random, numpy as np
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ext_core import Layer, State
def load(p):
    E = [tuple(map(int, l.split()[:2])) for l in open(p) if l.strip() and l[0] != '#']; m = min(map(min, E)); n = max(map(max, E)) - m + 1
    A = np.zeros((n, n), int)
    for a, b in E: A[a - m, b - m] = A[b - m, a - m] = 1
    return A
bad = 0
for path in sys.argv[2:]:
    A = load(path); n = len(A); k = int(A[0].sum()); rng = random.Random(int(sys.argv[1]))
    tri = [(x, y, z) for x in range(n) for y in range(x + 1, n) if A[x, y] for z in range(y + 1, n) if A[x, z] and A[y, z]]
    for T in rng.sample(tri, 2):
        br = [[x for x in range(n) if A[r, x] and x not in T] for r in T]
        inner = br[0] + br[1] + br[2]; outer = [x for x in range(n) if x not in T and x not in inner]
        S = A[np.ix_(inner, inner)]; B = A[np.ix_(inner, outer)]; W = A[np.ix_(outer, outer)]
        L = Layer(k, S)
        from ext_core import ginv_mod
        Qf = np.where(A == 1, 1, -1).astype(np.int64); np.fill_diagonal(Qf, 0)
        L.rcap = ginv_mod(Qf, L.p)[1]
        st = State(L)
        order = list(range(len(outer))); rng.shuffle(order)
        fails = {}
        for t, y in enumerate(order):
            col = B[:, y].astype(int)
            g, h, Lg, Lh, rho, rhoH, tgt = [z[0] for z in L.single(col[None, :])]
            av = np.array([W[y, order[i]] for i in range(t)], np.int8)
            why = st.test(col, g, h, Lg, Lh, rho, rhoH, tgt, av)
            if why: fails[why] = fails.get(why, 0) + 1
            st.apply(col, g, h, Lg, Lh, rho, rhoH, tgt, av)
        print(f'{path.split("/")[-1]} rcap={L.rcap} final modrank {st.qrank} T={T} capG={L.capG} capH={L.capH} final ranks G {st.kG} H {st.kH} | failing steps: {fails or "none"}', flush=True)
        bad += sum(fails.values())
print('POSITIVE CONTROL', 'PASSED' if bad == 0 else 'FAILED')
