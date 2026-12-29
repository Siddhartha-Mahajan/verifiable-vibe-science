# Shared solver front end: read a layer JSON, build S, M, the candidate columns (a SUPERSET of the exact universe:
# float Schur tests keep borderline columns), honouring fixed_columns (positive control).  Any k.
import json, time, itertools, sys, os
import numpy as np


def read_layer(path):
    L = json.load(open(path))
    k = int(L.get('k', 14)); n = k - 2
    a, b, c, s = L['a'], L['b'], L['c'], L['s']
    m = 3 * n
    S = np.zeros((m, m), np.int64)
    for i in range(n):
        for x, y in ((i, a[i]), (n + i, n + b[i]), (2 * n + i, 2 * n + c[i]), (i, n + i), (i, 2 * n + i), (n + i, 2 * n + s[i])):
            S[x, y] = S[y, x] = 1
    lab = np.repeat([0, 1, 2], n)
    same = (lab[:, None] == lab[None, :]).astype(np.int64)
    M = 2 - S - same - S @ S
    np.fill_diagonal(M, k - 4)
    fixed = [tuple(sorted(x)) for x in L.get('fixed_columns', [])]
    return dict(L=L, k=k, n=n, m=m, S=S, M=M, lab=lab, fixed=fixed, fixed_W=L.get('fixed_W', []))


def params(k):
    v = 1 + k + k * (k - 2) // 2
    sq = int(round((1 + 4 * (k - 2)) ** 0.5)); r, s = (-1 + sq) // 2, (-1 - sq) // 2
    g_ = (k + r * (v - 1)) // (r - s); f_ = v - 1 - g_
    from math import gcd
    def sc(al, be, ga):
        h = gcd(gcd(abs(al), abs(be)), abs(ga)); return (al // h, be // h, ga // h)
    return dict(v=v, r=r, s=s, rankG=g_, rankH=f_, G=sc(v * r, -v, k - r), H=sc(-v * s, v, -(k - s)))


def closure(D):
    n, m, S = D['n'], D['m'], D['S']
    A = np.zeros((m + 3, m + 3), np.int64)
    A[3:, 3:] = S
    for g in range(3):
        for h in range(3):
            if g != h: A[g, h] = 1
        A[g, 3 + g * n: 3 + g * n + n] = 1; A[3 + g * n: 3 + g * n + n, g] = 1
    return A


class FSchur:
    """float Schur data of X_L: rho(col) and cross terms; pinv on the range."""
    def __init__(self, Acl, coef):
        al, be, ga = coef
        self.coef = coef
        mm = len(Acl)
        X = al * np.eye(mm) + be * Acl + ga
        w, V = np.linalg.eigh(X)
        self.minev = w.min()
        keep = w > 1e-8
        self.rank = int(keep.sum())
        self.Qp = (V[:, keep] / w[keep]) @ V[:, keep].T
        self.Kp = V[:, ~keep]                      # kernel basis (float)
        self.X = X

    def vecs(self, ind):
        """ind: (N, 3+m) 0/1 indicator on the closure; returns x vectors."""
        al, be, ga = self.coef
        return ga + be * ind

    def rho(self, ind):
        al, be, ga = self.coef
        x = self.vecs(ind)
        return (al + ga) - np.einsum('ij,jk,ik->i', x, self.Qp, x), np.abs(x @ self.Kp).max(1) if self.Kp.shape[1] else np.zeros(len(x))


def candidates(D, schur=True, tol=1e-7, verbose=False):
    """Returns dict with cols (N,6) int array (sorted inner ids, 2 per branch, pair order A,B,C), pair index arrays,
    free pairs per branch, residual R = M - fixed coverage, and float rho for G and H."""
    t0 = time.time()
    n, m, S, M, k = D['n'], D['m'], D['S'], D['M'], D['k']
    R = M.copy()
    usedpair = set()
    for c in D['fixed']:
        for x in c:
            for y in c: R[x, y] -= 1
        cc = sorted(c)
        for g in range(3):
            usedpair.add(tuple(x for x in cc if x // n == g))
    pairs = []
    for g in range(3):
        P = [(u, v) for u in range(g * n, g * n + n) for v in range(u + 1, g * n + n) if not S[u, v] and (u, v) not in usedpair]
        pairs.append(np.array(P, np.int64).reshape(-1, 2))
    def ok(P1, P2):
        o = np.ones((len(P1), len(P2)), bool)
        for i in range(2):
            for j in range(2):
                o &= R[P1[:, i][:, None], P2[:, j][None, :]] >= 1
        return o
    oAB, oAC, oBC = ok(pairs[0], pairs[1]), ok(pairs[0], pairs[2]), ok(pairs[1], pairs[2])
    trip = []
    for i in range(len(pairs[0])):
        J = np.nonzero(oAB[i])[0]
        if not len(J): continue
        K = oAC[i][None, :] & oBC[J, :]
        jj, kk = np.nonzero(K)
        if len(jj): trip.append(np.stack([np.full(len(jj), i), J[jj], kk], 1))
    T = np.concatenate(trip) if trip else np.zeros((0, 3), np.int64)
    cols = np.concatenate([pairs[0][T[:, 0]], pairs[1][T[:, 1]], pairs[2][T[:, 2]]], 1)
    n0 = len(cols)
    # lambda/mu against inner vertices
    ind = np.zeros((len(cols), m), np.int8)
    np.put_along_axis(ind, cols, 1, axis=1)
    keep = np.ones(len(cols), bool)
    for lo in range(0, len(cols), 50000):
        blk = ind[lo:lo + 50000].astype(np.int32)
        cnt = blk @ S.astype(np.int32)
        keep[lo:lo + 50000] = ~((cnt > 2).any(1) | ((cnt > 1) & (blk == 1)).any(1))
    cols, T, ind = cols[keep], T[keep], ind[keep]
    n1 = len(cols)
    out = dict(cols=cols, T=T, pairs=pairs, R=R, n_raw=n0, n_lm=n1)
    if schur:
        Acl = closure(D); P = params(k)
        SG, SH = FSchur(Acl, P['G']), FSchur(Acl, P['H'])
        full = np.zeros((len(cols), m + 3)); full[:, 3:] = ind
        rg, kg = SG.rho(full); rh, kh = SH.rho(full)
        keep = (rg > -tol) & (rh > -tol) & (kg < 1e-6) & (kh < 1e-6)
        out.update(cols=cols[keep], T=T[keep], rhoG=rg[keep], rhoH=rh[keep], SG=SG, SH=SH, minevG=SG.minev, minevH=SH.minev)
        out['n_schur'] = int(keep.sum())
    out['gen_s'] = time.time() - t0
    if verbose: print('candidates raw %d lm %d schur %s %.1fs' % (n0, n1, out.get('n_schur'), out['gen_s']), file=sys.stderr)
    return out


def write_result(path, **kw):
    def conv(o):
        if isinstance(o, (np.integer,)): return int(o)
        if isinstance(o, np.ndarray): return o.tolist()
        raise TypeError(type(o))
    json.dump(kw, open(path, 'w'), default=conv)


def B_from(D, chosen_cols):
    """chosen_cols: iterable of 6-tuples for the free part; returns full column list (fixed first)."""
    return [list(c) for c in D['fixed']] + [sorted(int(x) for x in c) for c in chosen_cols]
