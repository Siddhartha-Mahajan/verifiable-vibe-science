# Residual geometry of outer vertices for random named layers (numeric survey; exact checks of key identities).
import os, sys, random, itertools, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
seed, nl = int(sys.argv[1]), int(sys.argv[2]); rng = random.Random(seed)
def inv():
    p = list(range(12)); rng.shuffle(p); a = [0] * 12
    for i in range(0, 12, 2): a[p[i]] = p[i + 1]; a[p[i + 1]] = p[i]
    return a
def make():
    a, b, c = inv(), inv(), inv(); s = list(range(12)); rng.shuffle(s)
    S = np.zeros((36, 36), int)
    for i in range(12):
        S[i, a[i]] = S[12 + i, 12 + b[i]] = S[24 + i, 24 + c[i]] = 1
        for x, y in ((i, 12 + i), (i, 24 + i), (12 + i, 24 + s[i])): S[x, y] = S[y, x] = 1
    lab = np.repeat([0, 1, 2], 12); same = (lab[:, None] == lab[None, :]).astype(int)
    M = 2 - S - same - S @ S; np.fill_diagonal(M, 10)
    return s, S, M, lab
done = 0
while done < nl:
    s, S, M, lab = make()
    if (M < 0).any(): continue
    done += 1; q = sum(1 for i in range(12) if s[i] == i)
    AL = np.zeros((39, 39), int); AL[3:, 3:] = S
    for g in range(3):
        for h in range(3):
            if g != h: AL[g, h] = 1
        AL[g, 3 + 12 * g: 15 + 12 * g] = 1; AL[3 + 12 * g: 15 + 12 * g, g] = 1
    GL = 27 * np.eye(39) - 9 * AL + 1; HL = 44 * np.eye(39) + 11 * AL - 2
    rG = np.linalg.matrix_rank(GL, tol=1e-8); rH = np.linalg.matrix_rank(HL, tol=1e-8)
    pairs = [[(u, v) for u in range(12 * g, 12 * g + 12) for v in range(u + 1, 12 * g + 12) if not S[u, v]] for g in range(3)]
    trip = [t for t in itertools.product(*pairs) if all(M[x, y] >= 1 for g, h in ((0, 1), (0, 2), (1, 2)) for x in t[g] for y in t[h])]
    Bc = np.zeros((len(trip), 39))
    for j, t in enumerate(trip):
        for p in t: Bc[j, [3 + x for x in p]] = 1
    gG = 1 - 9 * Bc; gH = -2 + 11 * Bc
    Gi = np.linalg.pinv(GL); Hi = np.linalg.pinv(HL)
    rho = 28 - np.einsum('ij,jk,ik->i', gG, Gi, gG); rhoH = 44 - np.einsum('ij,jk,ik->i', gH, Hi, gH)
    ok = (rho > -1e-7) & (rhoH > -1e-7)
    # predicted totals over the 60 outer vertices, using B B^T = M (fixed): sum g g^T = 60 J - 9 (1 s^T + s 1^T) + 81 M_ext
    sv = np.zeros(39); sv[3:] = 10; Me = np.zeros((39, 39)); Me[3:, 3:] = M
    SgG = 60 - 9 * (sv[:, None] + sv[None, :]) + 81 * Me
    SgH = 4 * 60 - 22 * (sv[:, None] + sv[None, :]) + 121 * Me
    tG = 60 * 28 - np.trace(Gi @ SgG); tH = 60 * 44 - np.trace(Hi @ SgH)
    r = rho[ok]; rH = rhoH[ok]
    print(f'q={q} rank G_L={rG} (resid dim {44 - rG}) rank H_L={rH} (resid dim {54 - rH}) | cols {len(trip)} psd-ok {ok.sum()} | '
          f'sum rho over outer must be {tG:.3f} vs 63*dim={63 * (44 - rG)}; sumH {tH:.3f} vs 77*dim={77 * (54 - rH)} | '
          f'rho: min {r.min():.3f} med {np.median(r):.2f} max {r.max():.2f}, #rho<0.5: {(r < 0.5).sum()}, #rho~0: {(r < 1e-6).sum()}', flush=True)
    np.save(f'rho_{seed}_{done}.npy', np.c_[r, rH])
