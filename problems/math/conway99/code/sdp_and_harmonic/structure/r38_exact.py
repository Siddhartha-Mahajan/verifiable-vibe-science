# Exact decider sketch for one inner layer under F7 rank r <= RCAP (default 38), no floating point.
# Q = I + 2A - J mod 7 (zero diagonal). S0 = Q on the 39-vertex closure L (rank rho, usually 36).
# Outer vertices are placed in a fixed order of V_A non-mate pairs. While rank(Q on L + placed) < RCAP we branch on the
# next pair's candidates (generic modular test). Once the rank equals RCAP, every further outer vertex (column c, adjacency
# signs s to the placed ones) must satisfy w = (q_c, s) in col(Qcur) and w^T K w = 0 (K a generalized inverse), and any
# two such vertices y, z have Q_yz = w_y^T K w_z, which must be 1 (adjacent) or 6 (non-adjacent). Those survivors then go
# to a small exact search with the combinatorial rules (pairs used once, cross counts <= M and = M at the end, shared
# inner neighbours <= 1 if adjacent else <= 2, outer degree <= 8, inner-outer budgets).
# usage: r38_exact.py layer_seed max_seconds [rcap] [xcheck]
import os, sys, random, itertools, time, numpy as np
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ext_core import Layer, ginv_mod
P = 7
lseed, maxsec = int(sys.argv[1]), float(sys.argv[2]); RCAP = int(sys.argv[3]) if len(sys.argv) > 3 else 38
XCHECK = int(sys.argv[4]) if len(sys.argv) > 4 else 0
rng = random.Random(lseed)
def inv():
    p = list(range(12)); rng.shuffle(p); a = [0] * 12
    for i in range(0, 12, 2): a[p[i]] = p[i + 1]; a[p[i + 1]] = p[i]
    return a
while True:
    a, b, c = inv(), inv(), inv(); s = list(range(12)); rng.shuffle(s)
    S = np.zeros((36, 36), int)
    for i in range(12):
        S[i, a[i]] = S[12 + i, 12 + b[i]] = S[24 + i, 24 + c[i]] = 1
        for x, y in ((i, 12 + i), (i, 24 + i), (12 + i, 24 + s[i])): S[x, y] = S[y, x] = 1
    L = Layer(14, S)
    if not (L.M < 0).any(): break
q = sum(1 for i in range(12) if s[i] == i)
pairs = [[(u, v) for u in range(12 * g, 12 * g + 12) for v in range(u + 1, 12 * g + 12) if not S[u, v]] for g in range(3)]
trip = [t for t in itertools.product(*pairs) if all(L.M[x, y] >= 1 for g, h in ((0, 1), (0, 2), (1, 2)) for x in t[g] for y in t[h])]
cols = np.zeros((len(trip), 36), np.int64)
for j, t in enumerate(trip):
    for pp in t: cols[j, list(pp)] = 1
tgt = 2 - cols - cols @ S
keep = (tgt >= 0).all(1); cols, tgt = cols[keep], tgt[keep]; trip = [t for t, k in zip(trip, keep) if k]
pid = [{pp: i for i, pp in enumerate(pairs[g])} for g in range(3)]
PA = np.array([[pid[g][t[g]] for g in range(3)] for t in trip]); n = len(trip)
qL = np.c_[np.full((n, 3), P - 1), np.where(cols == 1, 1, P - 1)].astype(np.int64)  # Q entries from an outer vertex to L
S0 = L.QL.astype(np.int64) % P
K0, rho = ginv_mod(S0, P)
print(f'layer seed {lseed} q={q} exact candidates {n} rank_F7(Q_L) = {rho} cap {RCAP}', flush=True)
def kernel_mod(Mx):
    # basis of {k : Mx k = 0} mod P
    A = Mx.copy() % P; m, nn = A.shape; piv = []; r = 0
    for cc in range(nn):
        pr = next((i for i in range(r, m) if A[i, cc]), None)
        if pr is None: continue
        A[[r, pr]] = A[[pr, r]]; A[r] = (A[r] * pow(int(A[r, cc]), P - 2, P)) % P
        for i in range(m):
            if i != r and A[i, cc]: A[i] = (A[i] - A[i, cc] * A[r]) % P
        piv.append(cc); r += 1
    free = [cc for cc in range(nn) if cc not in piv]; ks = []
    for f in free:
        k = np.zeros(nn, np.int64); k[f] = 1
        for i, pc in enumerate(piv): k[pc] = (-A[i, f]) % P
        ks.append(k)
    return np.array(ks).reshape(len(ks), nn)
order = list(range(60))
stats = dict(sat_states=0, subproblems=0, survivors=0, dfs_nodes=0, found=0, unsat_sub=0, xcheck_bad=0, xcheck_n=0)
t0 = time.time()
def solve_saturated(placed, Qcur):
    """placed: list of candidate indices with adjacency matrix; Qcur: principal Q on L + placed (rank RCAP)."""
    stats['sat_states'] += 1
    t = len(placed); K, rk = ginv_mod(Qcur, P); assert rk == RCAP
    ker = kernel_mod(Qcur)  # rows k with Qcur k = 0, dimension size - RCAP
    usedA = set(PA[j, 0] for j in placed); usedB = set(PA[j, 1] for j in placed); usedC = set(PA[j, 2] for j in placed)
    live = np.array([j for j in range(n) if PA[j, 0] not in usedA and PA[j, 1] not in usedB and PA[j, 2] not in usedC])
    surv = []
    for sv in itertools.product((1, P - 1), repeat=t):  # Q entries to placed: 1 adjacent, 6 non-adjacent
        W = np.c_[qL[live], np.tile(np.array(sv, np.int64), (len(live), 1))] % P
        ok = ((W @ ker.T) % P == 0).all(1) if len(ker) else np.ones(len(live), bool)
        Wk = W[ok]; quad = np.einsum('ij,jk,ik->i', Wk, K, Wk) % P
        good = live[ok][quad == 0]
        for j, w in zip(good, Wk[quad == 0]):
            share = [int(cols[j] @ cols[i]) for i in placed]
            if all(sh <= (1 if e == 1 else 2) for sh, e in zip(share, sv)): surv.append((j, w))
    stats['survivors'] += len(surv)
    if stats['sat_states'] <= 3: print(f'   sat state {stats["sat_states"]}: placed {len(placed)} size {len(Qcur)} ker dim {len(ker)} live {len(live)} survivors {len(surv)}', flush=True)
    if len(surv) > 20000: print('   too many survivors; abort for debugging', flush=True); raise TimeoutError
    if XCHECK and surv:  # cross-check a few survivors and non-survivors with the generic rank computation
        for _ in range(3):
            j = int(rng.choice(live)); sv = tuple(rng.choice((1, P - 1)) for _ in range(t))
            w = np.r_[qL[j], np.array(sv, np.int64)] % P
            Qn = np.zeros((len(Qcur) + 1,) * 2, np.int64); Qn[:-1, :-1] = Qcur; Qn[-1, :-1] = w; Qn[:-1, -1] = w
            generic = ginv_mod(Qn, P)[1] <= RCAP
            fast = (((w @ ker.T) % P == 0).all() if len(ker) else True) and int(w @ K @ w) % P == 0
            stats['xcheck_n'] += 1; stats['xcheck_bad'] += int(generic != fast)
    # exact search over the remaining A-pairs using survivors only
    byA = {}
    for idx, (j, w) in enumerate(surv): byA.setdefault(PA[j, 0], []).append(idx)
    need = [p for p in range(60) if p not in usedA]
    if any(p not in byA for p in need): stats['unsat_sub'] += 1; return False
    W = np.array([w for _, w in surv]) if surv else np.zeros((0, 39 + t), np.int64)
    G = (W @ K @ W.T) % P  # forced Q entries between survivors
    J = np.array([j for j, _ in surv])
    sh = cols[J] @ cols[J].T
    compat = ((G == 1) & (sh <= 1)) | ((G == P - 1) & (sh <= 2)); np.fill_diagonal(compat, False)
    same = (PA[J, 1][:, None] == PA[J, 1][None, :]) | (PA[J, 2][:, None] == PA[J, 2][None, :]); compat &= ~same
    adjS = (G == 1)
    cnt = np.zeros((36, 36), int)
    for i in placed:
        ci = np.nonzero(cols[i])[0]; cnt[np.ix_(ci, ci)] += L.cross[np.ix_(ci, ci)]
    deg0 = [sum(1 for (j, w) in []) for _ in placed]
    chosen = []
    def dfs(rem, alive):
        stats['dfs_nodes'] += 1
        if time.time() - t0 > maxsec: raise TimeoutError
        if not rem:
            # final exact checks: cross counts must equal M
            return (cnt[L.cross] == L.M[L.cross]).all()
        best = min(rem, key=lambda p: sum(1 for x in byA[p] if alive[x]))
        opts = [x for x in byA[best] if alive[x]]
        for x in opts:
            j = J[x]; cj = np.nonzero(cols[j])[0]
            sub = cnt[np.ix_(cj, cj)] + L.cross[np.ix_(cj, cj)]
            if (sub > L.M[np.ix_(cj, cj)]).any(): continue
            if adjS[x][chosen].sum() + 0 > 8 if chosen else False: continue
            cnt[np.ix_(cj, cj)] += L.cross[np.ix_(cj, cj)]; chosen.append(x)
            na = alive & compat[x]
            if dfs([p for p in rem if p != best], na): return True
            chosen.pop(); cnt[np.ix_(cj, cj)] -= L.cross[np.ix_(cj, cj)]
        return False
    alive = np.ones(len(surv), bool)
    try:
        res = dfs(need, alive)
    except TimeoutError:
        raise
    if res: stats['found'] += 1
    else: stats['unsat_sub'] += 1
    return res
def place(depth, placed, Qcur, adjv):
    """generic branching until the rank reaches RCAP"""
    if time.time() - t0 > maxsec: raise TimeoutError
    p = order[depth]
    usedB = set(PA[j, 1] for j in placed); usedC = set(PA[j, 2] for j in placed)
    cand = [j for j in np.nonzero(PA[:, 0] == p)[0] if PA[j, 1] not in usedB and PA[j, 2] not in usedC]
    t = len(placed)
    for j in cand:
        for sv in (itertools.product((1, P - 1), repeat=t) if t else [()]):
            share = [int(cols[j] @ cols[i]) for i in placed]
            if not all(sh <= (1 if e == 1 else 2) for sh, e in zip(share, sv)): continue
            w = np.r_[qL[j], np.array(sv, np.int64)] % P
            Qn = np.zeros((len(Qcur) + 1,) * 2, np.int64); Qn[:-1, :-1] = Qcur; Qn[-1, :-1] = w; Qn[:-1, -1] = w
            rk = ginv_mod(Qn, P)[1]
            if rk > RCAP: continue
            stats['subproblems'] += 1
            if rk == RCAP:
                if solve_saturated(placed + [j], Qn): return True
            else:
                if place(depth + 1, placed + [j], Qn, adjv): return True
    return False
try:
    found = place(0, [], S0, None); status = 'SAT-candidate' if found else 'UNSAT (exact, under rank cap)'
except TimeoutError:
    status = 'TIMEOUT'
el = time.time() - t0
print(f'status {status} in {el:.1f}s | ' + ' '.join(f'{k}={v}' for k, v in stats.items()), flush=True)
