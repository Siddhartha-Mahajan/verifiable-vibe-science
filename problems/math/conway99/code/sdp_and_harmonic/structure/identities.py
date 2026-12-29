# Check the layer equations on real lambda=1, mu=2 graphs (positive control), for any k:
#   M = B B^T is fixed by the inner layer; within a branch, non-mate pairs have M = 1 (so outer vertices <-> pairs);
#   B Wm = 2J - (S + I) B;  Wm^2 + Wm = (k-2) I + 2J - B^T B.
import sys, numpy as np, itertools, random
def load(p):
    E = [tuple(map(int, l.split()[:2])) for l in open(p) if l.strip() and l[0] != '#']; m = min(map(min, E)); n = max(map(max, E)) - m + 1
    A = np.zeros((n, n), np.int64)
    for a, b in E: A[a - m, b - m] = A[b - m, a - m] = 1
    return A
def layer(A, T):
    n = len(A); k = int(A[0].sum()); a, b, c = T
    br = [[x for x in range(n) if A[r, x] and x not in T] for r in T]
    inner = br[0] + br[1] + br[2]; outer = [x for x in range(n) if x not in T and x not in inner]
    S = A[np.ix_(inner, inner)]; B = A[np.ix_(inner, outer)]; W = A[np.ix_(outer, outer)]
    lab = np.repeat([0, 1, 2], len(br[0]))
    same = (lab[:, None] == lab[None, :]).astype(np.int64)
    M = 2 - S - same - S @ S; np.fill_diagonal(M, k - 4)
    return k, lab, S, B, W, M
ok = True
for p in sys.argv[1:]:
    A = load(p); n = len(A); k = int(A[0].sum())
    assert (A @ A + A == (k - 2) * np.eye(n, dtype=int) + 2).all(), 'not srg(v,k,1,2)'
    tri = [(x, y, z) for x in range(n) for y in range(x + 1, n) if A[x, y] for z in range(y + 1, n) if A[x, z] and A[y, z]]
    for T in random.Random(0).sample(tri, 5):
        k, lab, S, B, W, M = layer(A, T); I = np.eye(len(S), dtype=int); J1 = np.ones(B.shape, int)
        r = [(B @ B.T == M).all(), (S.sum(1) == 3).all(), (B.sum(0) == 6).all(),
             all((B[lab == g].sum(0) == 2).all() for g in range(3)),
             (B @ W == 2 * J1 - (S + I) @ B).all(),
             (W @ W + W == (k - 2) * np.eye(len(W), dtype=int) + 2 - B.T @ B).all()]
        # within a branch, non-mate pairs covered exactly once
        r.append(all(M[u, v] == (0 if S[u, v] else 1) for u in range(len(S)) for v in range(u + 1, len(S)) if lab[u] == lab[v]))
        ok &= all(r)
    print(p.split('/')[-1], 'k', k, 'inner', len(S), 'outer', len(W), 'checks', r)
print('ALL OK' if ok else 'FAIL')
