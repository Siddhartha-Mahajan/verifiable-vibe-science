# Pair compatibility of outer columns under the residual geometry (both eigenspaces) on random layers.
# Columns c, c' at outer vertices y, y': residual 2x2 Grams must be PSD for one adjacency choice a in {0,1}:
#   -4 side: (G - l)^2 <= rho rho', G = -8 if adjacent else 1;  3 side: (H - l')^2 <= rho' rho'', H = 9 if adjacent else -2.
# Combinatorial side conditions: adjacent outer vertices share <= 1 inner neighbour, non-adjacent share <= 2.
import sys, random, itertools, numpy as np
seed, nl, npairs = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]); rng = random.Random(seed); nrng = np.random.default_rng(seed)
def inv():
    p = list(range(12)); rng.shuffle(p); a = [0] * 12
    for i in range(0, 12, 2): a[p[i]] = p[i + 1]; a[p[i + 1]] = p[i]
    return a
done = 0
while done < nl:
    a, b, c = inv(), inv(), inv(); s = list(range(12)); rng.shuffle(s)
    S = np.zeros((36, 36), int)
    for i in range(12):
        S[i, a[i]] = S[12 + i, 12 + b[i]] = S[24 + i, 24 + c[i]] = 1
        for x, y in ((i, 12 + i), (i, 24 + i), (12 + i, 24 + s[i])): S[x, y] = S[y, x] = 1
    lab = np.repeat([0, 1, 2], 12); same = (lab[:, None] == lab[None, :]).astype(int)
    M = 2 - S - same - S @ S; np.fill_diagonal(M, 10)
    if (M < 0).any(): continue
    done += 1; q = sum(1 for i in range(12) if s[i] == i)
    AL = np.zeros((39, 39), int); AL[3:, 3:] = S
    for g in range(3):
        for h in range(3):
            if g != h: AL[g, h] = 1
        AL[g, 3 + 12 * g: 15 + 12 * g] = 1; AL[3 + 12 * g: 15 + 12 * g, g] = 1
    GL = 27 * np.eye(39) - 9 * AL + 1; HL = 44 * np.eye(39) + 11 * AL - 2
    Gi = np.linalg.pinv(GL); Hi = np.linalg.pinv(HL)
    pairs = [[(u, v) for u in range(12 * g, 12 * g + 12) for v in range(u + 1, 12 * g + 12) if not S[u, v]] for g in range(3)]
    trip = [t for t in itertools.product(*pairs) if all(M[x, y] >= 1 for g, h in ((0, 1), (0, 2), (1, 2)) for x in t[g] for y in t[h])]
    Bc = np.zeros((len(trip), 39))
    for j, t in enumerate(trip):
        for p in t: Bc[j, [3 + x for x in p]] = 1
    gG = 1 - 9 * Bc; gH = -2 + 11 * Bc
    rho = 28 - np.einsum('ij,jk,ik->i', gG, Gi, gG); rhoH = 44 - np.einsum('ij,jk,ik->i', gH, Hi, gH)
    ok = np.nonzero((rho > -1e-7) & (rhoH > -1e-7))[0]
    i = nrng.choice(ok, npairs); j = nrng.choice(ok, npairs); keep = i != j; i, j = i[keep], j[keep]
    share = (Bc[i] * Bc[j]).sum(1)
    lG = np.einsum('ij,jk,ik->i', gG[i], Gi, gG[j]); lH = np.einsum('ij,jk,ik->i', gH[i], Hi, gH[j])
    eps = 1e-7
    adj_ok = (share <= 1) & ((-8 - lG) ** 2 <= rho[i] * rho[j] + eps) & ((9 - lH) ** 2 <= rhoH[i] * rhoH[j] + eps)
    non_ok = (share <= 2) & ((1 - lG) ** 2 <= rho[i] * rho[j] + eps) & ((-2 - lH) ** 2 <= rhoH[i] * rhoH[j] + eps)
    both = adj_ok & non_ok; either = adj_ok | non_ok
    print(f'q={q} cols {len(ok)} | pairs {len(i)}: compatible {either.mean():.4f}  forced-adjacent {(adj_ok & ~non_ok).mean():.4f} '
          f'forced-nonadjacent {(non_ok & ~adj_ok).mean():.4f} both-open {both.mean():.4f} | share>=3: {(share >= 3).mean():.4f}', flush=True)
