# Lattice test per layer. Lambda_T = integer -4 eigenvectors of A vanishing on L = T + N(T) (rank 8 when rank G_L = 36).
# det(Lambda_T) = det(M) * det(K), M = -4 eigenlattice (det 9 * 7^(44-r)), K = saturation in M* of N_L = span{P e_x : x in L}.
# det(N_L) = pdet(G_L) / (det(Kb^T Kb) * 63^36) with Kb the saturated integer kernel of G_L. det(K) = det(N_L) / idx^2 <= det(N_L).
# If min(M) >= 14, Hermite (gamma_8 = 2) needs det(Lambda_T) >= 7^8, i.e. det(N_L) >= 7^8 / (9 * 7^(44-r)) * idx^2.
import sys, random, numpy as np, math
seed, nl = int(sys.argv[1]), int(sys.argv[2]); rng = random.Random(seed)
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
    M = 2 - S - same - S @ S
    np.fill_diagonal(M, 10)
    if (M < 0).any(): continue
    done += 1; q = sum(1 for i in range(12) if s[i] == i)
    AL = np.zeros((39, 39), int); AL[3:, 3:] = S
    for g in range(3):
        for h in range(3):
            if g != h: AL[g, h] = 1
        AL[g, 3 + 12 * g: 15 + 12 * g] = 1; AL[3 + 12 * g: 15 + 12 * g, g] = 1
    GL = 27 * np.eye(39) - 9 * AL + 1
    ev = np.linalg.eigvalsh(GL); nz = ev[ev > 1e-6]; assert len(nz) == 36, len(nz)
    Kb = np.zeros((39, 3))
    for g in range(3):
        Kb[g, g] = 4; Kb[[h for h in range(3) if h != g], g] = 1; Kb[3 + 12 * g: 15 + 12 * g, g] = 1
    assert np.abs(GL @ Kb).max() < 1e-9
    log7 = math.log(7)
    logdetNL = np.log(nz).sum() - math.log(np.linalg.det(Kb.T @ Kb)) - 36 * math.log(63)
    # need for each r: 9 * 7^(44-r) * det(N_L) >= 7^8  <=>  logdetNL >= (8 - 44 + r) log7 - log 9
    need = {r: (r - 36) * log7 - math.log(9) for r in (34, 36, 38, 40, 42)}
    status = ' '.join(f'r{r}:{"ok" if logdetNL >= need[r] else "KILL"}' for r in need)
    print(f'q={q} log7 det(N_L) = {logdetNL / log7:.3f}  (det = 7^that) | Hermite with idx=1: {status}', flush=True)
