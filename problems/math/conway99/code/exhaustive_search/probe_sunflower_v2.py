"""Sunflower v2: Vectorized multi-vertex G-PSD + F7 forward-filtering across ALL open Sunflower slots
AND outer-triangle disjoint neighbor slots of every placed vertex.

Key mathematical upgrade over v1:
- For any placed vertex y_i, EVERY open Sunflower petal z for (y_i, u) has a FIXED adjacency vector
  against {y_i} U N_placed(y_i): e(z, y_i) = 1 and e(z, y_j) = 0 for all j in N_placed(y_i).
- Even stronger: when y_0 is the root of a Sunflower and ALL placed vertices {y_0, y_1, ..., y_{t-1}}
  are y_0 plus its petals (so ALL mutual adjacencies of any further petal z of y_0 against EVERY
  placed vertex are 100% FIXED as e = [1, 0, ..., 0]!), ONE vectorized matmul tests:
    (a) exact t-vertex G-residual consistency ||VG r - b|| <= tol,
    (b) exact t-vertex G-residual PSD norm ||r||^2 <= rho_G(z) + tol,
    (c) exact rank-dG cap (if d == dG: ||r||^2 == rho_G(z)),
    (d) exact F7 rank cap (if rank_F7 >= rcap - 1),
    (e) exact combinatorial outer lambda/mu against all placed vertices!
- Simultaneously checks:
    - EVERY open Sunflower slot (y_i, u) has >= 1 surviving petal (else INSTANT PRUNE!),
    - EVERY placed vertex y_i has >= (2 + 2*e(y_i) - placed_disjoint_nbrs) surviving disjoint e=1
      outer-triangle neighbors (else INSTANT PRUNE!),
    - Picks the slot with the TRUE minimum surviving count after multi-vertex VG + F7 filtering!
"""
import sys, os, time, json, math
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'common'))
from lay import read_layer, candidates, write_result, B_from, closure, params, FSchur

TOL = 1e-5
SQ_PRIMES = [1000003, 1000033, 1000037, 1000039, 1000081, 1000099, 1000117, 1000121]

def det_mod_p_np(M, p):
    A = [[int(x) % p for x in row] for row in M]
    n = len(A); det = 1
    for i in range(n):
        piv = -1
        for r in range(i, n):
            if A[r][i] != 0: piv = r; break
        if piv == -1: return 0
        if piv != i:
            A[i], A[piv] = A[piv], A[i]; det = (p - det) % p
        v = A[i][i]; det = (det * v) % p; inv = pow(v, p - 2, p)
        ri = A[i]
        for r in range(i + 1, n):
            f = (A[r][i] * inv) % p
            if f:
                rr = A[r]
                for c in range(i + 1, n): rr[c] = (rr[c] - f * ri[c]) % p
    return det

def is_square_mod_primes(M_int, primes=SQ_PRIMES):
    for p in primes:
        d = det_mod_p_np(M_int, p)
        if d != 0 and pow(d, (p - 1) // 2, p) != 1:
            return False
    return True

def factor_modp(Q, p=7):
    n_ = len(Q)
    Mx = np.concatenate([Q % p, np.eye(n_, dtype=np.int64)], 1)
    piv = []; r = 0
    inv = [0] + [pow(i, p - 2, p) for i in range(1, p)]
    for c in range(n_):
        rows = np.nonzero(Mx[r:, c])[0]
        if not len(rows): continue
        i = r + rows[0]
        if i != r: Mx[[r, i]] = Mx[[i, r]]
        Mx[r] = (Mx[r] * inv[Mx[r, c]]) % p
        col = Mx[:, c].copy(); col[r] = 0
        nz = np.nonzero(col)[0]
        if len(nz): Mx[nz] = (Mx[nz] - np.outer(col[nz], Mx[r])) % p
        piv.append(c); r += 1
        if r == n_: break
    return Mx[:, n_:], piv, r

def rank_delta_batch_modp(fac, Q_rows, p=7):
    """Vectorized rank increase for batch of rows Q_rows (K, sz) bordering symmetric Q_cur."""
    T, piv, r = fac
    V = (Q_rows @ T.T) % p  # (K, sz)
    inc = np.zeros(len(Q_rows), dtype=np.int8)
    has_tail = (V[:, r:] != 0).any(1)
    inc[has_tail] = 2
    idx0 = np.nonzero(~has_tail)[0]
    if len(idx0):
        # z[piv] = V[idx0, :r]; check (Q_rows[idx0, piv] * V[idx0, :r]).sum(1) % p != 0
        dots = (Q_rows[idx0][:, piv] * V[idx0, :r]).sum(1) % p
        inc[idx0[dots != 0]] = 1
    return inc

class Geo:
    def __init__(self, coef, Qp, ind, maxdim):
        al, be, ga = coef
        self.al, self.be, self.ga = al, be, ga
        self.X = ga + be * ind
        self.QX = self.X @ Qp
        self.rho = (al + ga) - np.einsum('ij,ij->i', self.X, self.QX)
        self.maxdim = maxdim

    def t0(self, c, others):
        return self.ga - self.QX[others] @ self.X[c]

    def t0_batch(self, cands, others):
        """Returns (len(cands), len(others)) matrix of ga - QX[cands] @ X[others].T."""
        return self.ga - self.QX[cands] @ self.X[others].T

def solve_layer(lp, cap=60.0, probes=0, rcap=42, use_sqdet=True, seed=1, sun_weight=0.01):
    D = read_layer(lp); C = candidates(D)
    n, m, k = D['n'], D['m'], D['k']
    P = params(k)
    cols = C['cols']
    fixed = D['fixed']
    allc = np.concatenate([np.array(fixed, np.int64).reshape(-1, 6), cols]) if fixed else cols
    NF = len(fixed); N = len(allc)
    ind = np.zeros((N, m + 3), dtype=np.float64)
    for j in range(N): ind[j, 3 + allc[j]] = 1.0
    Acl = closure(D)
    SG, SH = C['SG'], C['SH']
    dG = P['rankG'] - SG.rank; dH = P['rankH'] - SH.rank
    gG = Geo(P['G'], SG.Qp, ind, dG)
    use_H = (k != 14)
    gH = Geo(P['H'], SH.Qp, ind, dH) if use_H else None
    inner = ind[:, 3:].astype(np.int8)
    inner_i = inner.astype(np.int32)
    S = D['S'].astype(np.int8)
    S_ind = (inner.astype(np.int16) @ S.astype(np.int16)).astype(np.int8)

    unmatched = []
    ey_arr = np.zeros(N, dtype=np.int8)
    for j in range(N):
        c = allc[j]
        unmatched.append([int(u) for u in c if S_ind[j, u] == 0])
        ey_arr[j] = int(S_ind[j, c].sum()) // 2

    # Within-branch pairs
    pairid = np.zeros((N, 3), np.int32)
    pindex = {}
    for g in range(3):
        for u in range(g * n, g * n + n):
            for v in range(u + 1, g * n + n):
                if not S[u, v]: pindex[(u, v)] = len(pindex)
    for g in range(3):
        for j in range(N):
            key = (int(allc[j, 2 * g]), int(allc[j, 2 * g + 1]))
            if key not in pindex: pindex[key] = len(pindex)
            pairid[j, g] = pindex[key]
    npair = len(pindex)

    # Cross-branch pairs
    crossidx = {}
    cross = np.zeros((N, 12), np.int32)
    for j in range(N):
        t = 0
        for a_ in range(6):
            for b_ in range(a_ + 1, 6):
                x, y = int(allc[j, a_]), int(allc[j, b_])
                if x // n != y // n:
                    cross[j, t] = crossidx.setdefault((x, y), len(crossidx)); t += 1
    ncross = len(crossidx)
    need = np.zeros(ncross, np.int32)
    for (x, y), i in crossidx.items(): need[i] = int(D['M'][x, y])

    mL = len(Acl)
    use_sqdet = use_sqdet and (k == 14)
    use_f7 = (k == 14) and (rcap < 44)
    if use_f7:
        Q_L = (np.eye(mL, dtype=np.int64) + 2 * Acl - 1) % 7
        np.fill_diagonal(Q_L, 0)
        f7_base = factor_modp(Q_L, 7)
        rL_f7 = f7_base[2]
        # Precompute L-part of mod-7 row for every candidate: 1 if in c, 6 otherwise (first 3 are 6)
        qL_all = np.full((N, mL), 6, dtype=np.int64)
        for j in range(N): qL_all[j, 3 + allc[j]] = 1
    else:
        rL_f7 = 0; qL_all = None

    if use_sqdet:
        G_L_int = (27 * np.eye(mL, dtype=np.int64) - 9 * Acl + 1)
        piv_L = []
        for idx_v in range(mL):
            cand = piv_L + [idx_v]
            if np.linalg.matrix_rank(G_L_int[np.ix_(cand, cand)].astype(np.float64)) > len(piv_L):
                piv_L.append(idx_v)
                if len(piv_L) == SG.rank: break
        assert len(piv_L) == SG.rank

    t_start = time.process_time()
    budget = cap - 1.5
    stats = dict(ncand=len(cols), nodes=0, placements=0, maxdepth=0, dG=dG, rL_f7=rL_f7,
                 sun_prunes=0, tri_prunes=0, cross_prunes=0, sqdet_kills=0, f7_kills=0,
                 sun_branches=0, pair_branches=0, cross_branches=0, vg_filtered=0)

    chosen = []
    adj = np.zeros((0, 0), np.int8)
    VG = np.zeros((0, 0))
    VH = np.zeros((0, 0))
    covered = np.zeros(npair, bool)
    have = np.zeros(ncross, np.int32)
    live = np.ones(N, bool); live[:NF] = False
    ok0_list = []; ok1_list = []; cx_list = []
    f7_state = [(Q_L, f7_base)] if use_f7 else None

    def pair_ok_all(c_idx, mask_idx):
        sub = inner_i[mask_idx]
        sh = sub @ inner_i[c_idx]
        t0G = gG.ga - gG.QX[mask_idx] @ gG.X[c_idx]
        rrG = gG.rho[mask_idx] * gG.rho[c_idx] + TOL
        o0 = (sh <= 2) & ((t0G * t0G) <= rrG)
        t1G = t0G + gG.be
        o1 = (sh <= 1) & ((t1G * t1G) <= rrG)
        if use_H:
            t0H = gH.ga - gH.QX[mask_idx] @ gH.X[c_idx]
            rrH = gH.rho[mask_idx] * gH.rho[c_idx] + 1e-4
            o0 &= ((t0H * t0H) <= rrH)
            t1H = t0H + gH.be
            o1 &= ((t1H * t1H) <= rrH)
        if o1.any():
            i1 = np.nonzero(o1)[0]
            gi1 = mask_idx[i1]
            c_y = allc[c_idx]
            sub_S = S_ind[gi1][:, c_y]
            sub_I = inner[gi1][:, c_y]
            good = (sub_S <= (1 - sub_I)).all(1)
            bad2 = (S_ind[c_idx] >= 2)
            if bad2.any():
                good &= (inner[gi1][:, bad2].sum(1) == 0)
            bad1_in = np.array([int(x) for x in c_y if S_ind[c_idx, x] >= 1], dtype=np.int32)
            if len(bad1_in):
                good &= (inner[gi1][:, bad1_in].sum(1) == 0)
            o1[i1[~good]] = False
        return o0, o1

    def batch_vg_f7_filter(cands, forced_d):
        """Vectorized multi-vertex G-PSD + rank + F7 + comb filter for candidate list cands
        given a dict forced_d of known adjacencies {placed_idx: 0 or 1}.
        Returns boolean mask of survivors of length len(cands)."""
        K = len(cands)
        if K == 0: return np.zeros(0, dtype=bool)
        keep = np.ones(K, dtype=bool)
        k_ = len(chosen)
        Fi = np.array(sorted(forced_d.keys()), dtype=np.int32)
        if len(Fi) == 0: return keep
        eF = np.array([forced_d[int(i)] for i in Fi], dtype=np.int64)
        # 1. Multi-vertex G-PSD on Fi!
        d = VG.shape[1]
        if d > 0:
            A = VG[Fi]  # (|Fi|, d)
            U, sv, Vt = np.linalg.svd(A, full_matrices=False)
            rk = int((sv > 1e-7 * max(1.0, sv[0])).sum())
            Ur, Vr = U[:, :rk], Vt[:rk]
            pinv_T = (Ur / sv[:rk]) @ Vr  # (|Fi|, d) so r = B @ pinv_T!
            B = gG.t0_batch(cands, [chosen[int(i)] for i in Fi]) + gG.be * eF.reshape(1, -1)  # (K, |Fi|)
            R = B @ pinv_T  # (K, d)
            if rk < len(Fi):
                res_err = np.abs(R @ A.T - B).max(1)
                keep &= (res_err <= 1e-4)
            rem = gG.rho[cands] - np.einsum('ij,ij->i', R, R)
            keep &= (rem >= -1e-4)
            if rk == dG:
                # Rank is ALREADY saturated by Fi at dG! Every surviving vertex MUST have rem == 0!
                keep &= (rem <= 1e-4)
            # Also check against ALL OTHER placed vertices whose adjacency is forced by ok0/ok1!
            # (Especially when all k_ vertices are in Fi, we already checked everything!)
        if not keep.any(): return keep
        # 2. If ALL placed vertices are in Fi (which is TRUE for every Sunflower petal of y_0!),
        #    also run vectorized F7 rank check + combinatorial outer lambda/mu!
        if len(Fi) == k_:
            idx_k = np.nonzero(keep)[0]
            ck = cands[idx_k]
            nbr_F = Fi[eF == 1]
            # Combinatorial: outer lambda/mu against all placed vertices!
            if len(nbr_F):
                sh_all = inner_i[ck] @ inner_i[chosen].T  # (K2, k_)
                com_all = sh_all + adj[:, nbr_F].sum(1).reshape(1, -1)
                cap_all = np.where(eF == 1, 1, 2).reshape(1, -1)
                ok_c = (com_all <= cap_all).all(1)
                # Inner lambda/mu for each neighbor i in nbr_F: cx_list[i] + inner[z] <= 2 - inner[chosen[i]]
                for i in nbr_F:
                    lim = (2 - inner_i[chosen[int(i)]]) - cx_list[int(i)]
                    # z cannot contain any x with lim[x] <= 0
                    bad_x = np.nonzero(lim <= 0)[0]
                    if len(bad_x):
                        ok_c &= (inner[ck][:, bad_x].sum(1) == 0)
                # Inner lambda/mu for z itself: S_ind[z] + sum_{i in nbr_F} inner[chosen[i]] <= 2 - inner[z]
                add_in = inner_i[[chosen[int(i)] for i in nbr_F]].sum(0)
                ok_c &= ((S_ind[ck].astype(np.int32) + add_in.reshape(1, -1)) <= (2 - inner_i[ck])).all(1)
                if not ok_c.all():
                    keep[idx_k[~ok_c]] = False
                    idx_k = idx_k[ok_c]; ck = ck[ok_c]
            # Vectorized F7 check!
            if use_f7 and len(ck):
                _, fac_cur = f7_state[-1]
                slack_f7 = rcap - fac_cur[2]
                if slack_f7 <= 1:
                    # Build Q_rows (K2, mL + k_)
                    Q_rows = np.empty((len(ck), mL + k_), dtype=np.int64)
                    Q_rows[:, :mL] = qL_all[ck]
                    Q_rows[:, mL:] = np.where(eF == 1, 1, 6).reshape(1, -1)
                    incs = rank_delta_batch_modp(fac_cur, Q_rows, 7)
                    bad_f7 = (incs > slack_f7)
                    if bad_f7.any():
                        stats['f7_kills'] += int(bad_f7.sum())
                        keep[idx_k[bad_f7]] = False
        stats['vg_filtered'] += int((~keep).sum())
        return keep

    def check_sqdet(chosen_cols, adj_mat, VG_mat):
        if VG_mat.shape[1] < dG: return True
        k_ = len(chosen_cols)
        sel = []
        for idx_o in range(k_):
            cand = sel + [idx_o]
            if np.linalg.matrix_rank(VG_mat[cand]) > len(sel):
                sel.append(idx_o)
                if len(sel) == dG: break
        if len(sel) < dG: return True
        nL = len(piv_L); sz = nL + dG
        M44 = np.empty((sz, sz), dtype=np.int64)
        M44[:nL, :nL] = G_L_int[np.ix_(piv_L, piv_L)]
        for a_i, oi in enumerate(sel):
            ci = chosen_cols[oi]
            for b_i, lv in enumerate(piv_L):
                val = 1 - 9 * (1 if (lv >= 3 and inner[ci, lv - 3]) else 0)
                M44[b_i, nL + a_i] = val; M44[nL + a_i, b_i] = val
            M44[nL + a_i, nL + a_i] = 28
            for b_i in range(a_i + 1, dG):
                oj = sel[b_i]
                val = 1 - 9 * int(adj_mat[oi, oj])
                M44[nL + a_i, nL + b_i] = val; M44[nL + b_i, nL + a_i] = val
        return is_square_mod_primes(M44)

    def place(c, forced_e_dict=None):
        k_ = len(chosen)
        if k_ == 0:
            rg = math.sqrt(max(gG.rho[c], 0.0))
            if (rg > TOL) > dG: return []
            vG = np.array([rg]) if rg > TOL else np.zeros(0)
            if use_H:
                rh = math.sqrt(max(gH.rho[c], 0.0))
                if (rh > TOL) > dH: return []
                vH = np.array([rh]) if rh > TOL else np.zeros(0)
            else:
                vH = np.zeros(0)
            return [(np.zeros(0, np.int8), vG, vH)]
        ok0 = np.array([ok0_list[i][c] for i in range(k_)], dtype=bool)
        ok1 = np.array([ok1_list[i][c] for i in range(k_)], dtype=bool)
        if forced_e_dict:
            for i, fv in forced_e_dict.items():
                if fv == 1: ok0[i] = False
                else: ok1[i] = False
        if not (ok0 | ok1).all(): return []
        t0G = gG.t0(c, chosen)
        geos = [(gG, VG, t0G)]
        if use_H: geos.append((gH, VH, gH.t0(c, chosen)))
        results = []

        def cond(F, e):
            Fi = np.nonzero(F)[0]
            out = []
            for g, V, t0 in geos:
                d = V.shape[1]
                if d == 0:
                    if len(Fi) and np.abs(t0[Fi] + g.be * e[Fi]).max() > 1e-5: return None
                    out.append((np.zeros(len(F)), np.zeros(len(F)), np.zeros(0), g.rho[c])); continue
                if len(Fi):
                    A = V[Fi]; b = t0[Fi] + g.be * e[Fi]
                    U, sv, Vt = np.linalg.svd(A, full_matrices=False)
                    rk = int((sv > 1e-7 * max(1.0, sv[0])).sum())
                    Ur, Vr = U[:, :rk], Vt[:rk]
                    r = Vr.T @ ((Ur.T @ b) / sv[:rk])
                    if np.abs(A @ r - b).max() > 1e-5: return None
                    perp = V - (V @ Vr.T) @ Vr
                else:
                    r = np.zeros(d); perp = V
                rem = g.rho[c] - float(r @ r)
                if rem < -1e-5: return None
                rad = np.sqrt((perp * perp).sum(1)) * math.sqrt(max(rem, 0.0))
                out.append((V @ r, rad, r, rem))
            return out

        def solve_adj(F, e):
            while True:
                cd = cond(F, e)
                if cd is None: return
                free = np.nonzero(~F)[0]
                if not len(free): break
                feas = np.ones((len(free), 2), bool)
                for (g, V, t0), (cen, rad, r, rem) in zip(geos, cd):
                    for ee in (0, 1):
                        feas[:, ee] &= np.abs(t0[free] + g.be * ee - cen[free]) <= rad[free] + 1e-5
                feas[:, 0] &= ok0[free]; feas[:, 1] &= ok1[free]
                nf = feas.sum(1)
                if (nf == 0).any(): return
                one = nf == 1
                if one.any():
                    idx = free[one]; F[idx] = True; e[idx] = np.where(feas[one, 1], 1, 0)
                    continue
                i = free[int(np.argmax(cd[0][1][free]))]
                for ee in (0, 1):
                    e2 = e.copy(); e2[i] = ee; F2 = F.copy(); F2[i] = True
                    solve_adj(F2, e2)
                return
            e2 = e
            cenG, radG, rG, exG = cd[0]
            newG = np.concatenate([rG, [math.sqrt(exG)]]) if exG > 1e-5 else rG
            if len(newG) > dG: return
            if use_H:
                cenH, radH, rH, exH = cd[1]
                newH = np.concatenate([rH, [math.sqrt(exH)]]) if exH > 1e-5 else rH
                if len(newH) > dH: return
            else:
                newH = np.zeros(0)
            deg = adj.sum(1) + e2
            max_deg = k - 6
            if e2.sum() > max_deg or (deg > max_deg).any(): return
            nbr = np.nonzero(e2)[0]
            sh = inner_i[chosen] @ inner_i[c]
            com = sh + adj[:, nbr].sum(1)
            if (com > np.where(e2 == 1, 1, 2)).any(): return
            cx_new = S_ind[c].astype(np.int32) + (inner_i[[chosen[i] for i in nbr]].sum(0) if len(nbr) else 0)
            if (cx_new > (2 - inner_i[c])).any(): return
            for i in nbr:
                if ((cx_list[i] + inner_i[c]) > (2 - inner_i[chosen[i]])).any(): return
            if use_f7:
                _, fac_cur = f7_state[-1]
                q = np.empty((1, mL + k_), dtype=np.int64)
                q[0, :mL] = qL_all[c]
                q[0, mL:] = np.where(e2 == 1, 1, 6)
                if fac_cur[2] + int(rank_delta_batch_modp(fac_cur, q, 7)[0]) > rcap:
                    stats['f7_kills'] += 1
                    return
            results.append((e2.astype(np.int8), newG, newH))

        F0 = ok0 ^ ok1
        e0 = np.where(ok1 & ~ok0, 1, 0).astype(np.int64)
        solve_adj(F0.copy(), e0)
        return results

    def push_vertex(c, e, newG, newH):
        nonlocal adj, VG, VH, live
        k_ = len(chosen)
        chosen.append(c)
        A2 = np.zeros((k_ + 1, k_ + 1), np.int8); A2[:k_, :k_] = adj; A2[k_, :k_] = e; A2[:k_, k_] = e; adj = A2
        if len(newG) > VG.shape[1]:
            VG = np.hstack([VG, np.zeros((VG.shape[0], 1))])
        VG = np.vstack([VG, newG.reshape(1, -1)]) if VG.shape[1] else np.zeros((k_ + 1, 0))
        if use_H:
            if len(newH) > VH.shape[1]:
                VH = np.hstack([VH, np.zeros((VH.shape[0], 1))])
            VH = np.vstack([VH, newH.reshape(1, -1)]) if VH.shape[1] else np.zeros((k_ + 1, 0))
        nbr = np.nonzero(e)[0]
        cx_new = S_ind[c].astype(np.int32) + (inner_i[[chosen[i] for i in nbr]].sum(0) if len(nbr) else 0)
        cx_list.append(cx_new)
        for i in nbr:
            cx_list[i] = cx_list[i] + inner_i[c]
        if use_f7:
            Q_cur, _ = f7_state[-1]
            q = np.empty(mL + k_, dtype=np.int64)
            q[:mL] = qL_all[c]
            q[mL:] = np.where(e == 1, 1, 6)
            sz = mL + k_ + 1
            Q_new = np.zeros((sz, sz), dtype=np.int64)
            Q_new[:sz-1, :sz-1] = Q_cur
            Q_new[sz-1, :sz-1] = q; Q_new[:sz-1, sz-1] = q
            f7_state.append((Q_new, factor_modp(Q_new, 7)))
        covered[pairid[c]] = True
        have[cross[c]] += 1
        sat = cross[c][have[cross[c]] >= need[cross[c]]]
        live[c] = False
        L_idx = np.nonzero(live)[0]
        if len(L_idx):
            bad = covered[pairid[L_idx]].any(1) | ((inner_i[L_idx] @ inner_i[c]) > 2)
            if len(sat):
                bad |= np.isin(cross[L_idx], sat).any(1)
            if bad.any():
                live[L_idx[bad]] = False
                L_idx = L_idx[~bad]
        o0_full = np.zeros(N, dtype=bool); o1_full = np.zeros(N, dtype=bool)
        if len(L_idx):
            o0, o1 = pair_ok_all(c, L_idx)
            dead = ~(o0 | o1)
            if dead.any(): live[L_idx[dead]] = False
            o0_full[L_idx] = o0; o1_full[L_idx] = o1
            for i in list(nbr) + [k_]:
                ci = chosen[i]
                full_x = np.nonzero(cx_list[i] >= (2 - inner_i[ci]))[0]
                if len(full_x):
                    o1_i = ok1_list[i] if i < k_ else o1_full
                    act = np.nonzero(live & o1_i)[0]
                    if len(act):
                        viol = (inner[act][:, full_x].sum(1) > 0)
                        if viol.any():
                            bad_z = act[viol]; o1_i[bad_z] = False
                            o0_i = ok0_list[i] if i < k_ else o0_full
                            live[bad_z[~o0_i[bad_z]]] = False
        ok0_list.append(o0_full); ok1_list.append(o1_full)

    if NF:
        FW = np.zeros((NF, NF), np.int8)
        for i, j in D['fixed_W']: FW[i, j] = FW[j, i] = 1
        for j in range(NF):
            k_ = len(chosen); e = FW[j, :k_].astype(np.int64)
            t0G = gG.t0(j, chosen) + gG.be * e if k_ else np.zeros(0)
            def coords(V, t, rho):
                r = np.linalg.lstsq(V, t, rcond=None)[0] if V.shape[1] else np.zeros(0)
                ex = rho - float(r @ r)
                return np.concatenate([r, [math.sqrt(ex)]]) if ex > 1e-5 else r
            nG = coords(VG, t0G, gG.rho[j])
            nH = coords(VH, gH.t0(j, chosen) + gH.be * e if k_ else np.zeros(0), gH.rho[j]) if use_H else np.zeros(0)
            push_vertex(j, e.astype(np.int8), nG, nH)

    def choose_branch():
        L_idx = np.nonzero(live)[0]
        if len(L_idx) == 0: return ('dead', None, None)
        # 1. Within-branch pairs
        cnt_w = np.bincount(pairid[L_idx].ravel(), minlength=npair)
        cnt_w = np.where(covered, 1 << 30, cnt_w)
        best_p = int(cnt_w.argmin())
        best_cnt = float(cnt_w[best_p])
        if best_cnt == 0: return ('dead', None, None)
        best_kind = 'pair'; best_target = best_p; best_forced = None

        # 2. Cross-branch forward check
        rem = need - have
        open_c = rem > 0
        if open_c.any():
            cnt_c = np.bincount(cross[L_idx].ravel(), minlength=ncross)
            if (cnt_c[open_c] < rem[open_c]).any():
                stats['cross_prunes'] += 1
                return ('dead', None, None)
            one_c = (rem == 1)
            if one_c.any():
                cc_masked = np.where(one_c, cnt_c, 1 << 30)
                cp = int(cc_masked.argmin())
                if float(cc_masked[cp]) < best_cnt:
                    best_cnt = float(cc_masked[cp]); best_kind = 'cross'; best_target = cp; best_forced = None

        # 3. Vectorized multi-vertex VG + F7 filtered Sunflower slots AND outer-triangle disjoint neighbor count!
        if len(chosen) > NF:
            k_ = len(chosen)
            # Check all placed vertices beyond NF
            for i in range(NF, k_):
                ci = chosen[i]
                unm = unmatched[ci]
                nbrs_i = np.nonzero(adj[i])[0]
                # Count already-placed petals and disjoint outer-triangle neighbors of i
                cov_u = set(); placed_disj = 0
                for j in nbrs_i:
                    sh_ij = int(inner_i[ci] @ inner_i[chosen[j]])
                    if sh_ij == 0:
                        placed_disj += 1
                    else:
                        for u in allc[chosen[j]]:
                            if inner[ci, u]: cov_u.add(int(u))
                open_u = [u for u in unm if u not in cov_u]
                need_disj = (2 + 2 * int(ey_arr[ci])) - placed_disj
                if not open_u and need_disj <= 0:
                    continue
                # Candidates z with ok1_list[i][z]
                base_mask = ok1_list[i][L_idx].copy()
                if not base_mask.any():
                    if open_u: stats['sun_prunes'] += 1; return ('dead', None, None)
                    if need_disj > 0: stats['tri_prunes'] += 1; return ('dead', None, None)
                    continue
                # For open_u (Sunflower petals): e(z, i) = 1, e(z, j) = 0 for all j in nbrs_i, |c(z) cap c(j)| <= 1!
                if open_u:
                    smask = base_mask.copy()
                    forced_d = {i: 1}
                    for j in nbrs_i:
                        forced_d[int(j)] = 0
                        smask &= ok0_list[j][L_idx]
                        if smask.any():
                            sub_idx = np.nonzero(smask)[0]
                            sh_j = inner_i[L_idx[sub_idx]] @ inner_i[chosen[j]]
                            smask[sub_idx[sh_j > 1]] = False
                    # Restrict to candidates containing at least one open_u!
                    u_any = np.zeros(len(L_idx), dtype=bool)
                    for u in open_u: u_any |= (inner[L_idx, u] == 1)
                    smask &= u_any
                    petals = L_idx[smask]
                    if len(petals) == 0:
                        stats['sun_prunes'] += 1; return ('dead', None, None)
                    # VECTORIZED MULTI-VERTEX VG + F7 FILTER ON ALL PETALS AT ONCE!!
                    keep_p = batch_vg_f7_filter(petals, forced_d)
                    petals = petals[keep_p]
                    if len(petals) == 0:
                        stats['sun_prunes'] += 1; return ('dead', None, None)
                    for u in open_u:
                        pu = petals[inner[petals, u] == 1]
                        cnt_u = len(pu)
                        if cnt_u == 0:
                            stats['sun_prunes'] += 1; return ('dead', None, None)
                        score_u = cnt_u * sun_weight if cnt_u > 1 else 0.0  # unit propagation always first!
                        if score_u < best_cnt:
                            best_cnt = score_u
                            best_kind = 'sun'
                            best_target = pu
                            best_forced = dict(forced_d)
                # For disjoint outer-triangle neighbors of i (only for k=14? Holds for all k: need = (k-6) - (6 - 2*ey) = k - 12 + 2*ey!)
                need_disj_k = (k - 12 + 2 * int(ey_arr[ci])) - placed_disj
                if need_disj_k > 0:
                    d_cands = L_idx[base_mask & ((inner_i[L_idx] @ inner_i[ci]) == 0)]
                    # Filter against {i: 1} only (since disjoint nbr CAN be adjacent to 1 other disjoint nbr,
                    # but CANNOT be adjacent to any petal j of i that shares an inner vertex with i!)
                    forced_disj = {i: 1}
                    for j in nbrs_i:
                        if int(inner_i[ci] @ inner_i[chosen[j]]) == 1:
                            forced_disj[int(j)] = 0
                    if len(d_cands) < need_disj_k:
                        stats['tri_prunes'] += 1; return ('dead', None, None)
                    if len(forced_disj) >= 2 and len(d_cands) <= 2000:
                        keep_d = batch_vg_f7_filter(d_cands, forced_disj)
                        if int(keep_d.sum()) < need_disj_k:
                            stats['tri_prunes'] += 1; return ('dead', None, None)

        if best_kind == 'pair':
            cands = L_idx[(pairid[L_idx] == best_target).any(1)]
            stats['pair_branches'] += 1
            return ('pair', cands, None)
        elif best_kind == 'cross':
            cands = L_idx[(cross[L_idx] == best_target).any(1)]
            stats['cross_branches'] += 1
            return ('cross', cands, None)
        else:
            stats['sun_branches'] += 1
            return ('sun', best_target, best_forced)

    def snap_state():
        return (live.copy(), covered.copy(), have.copy(), adj.copy(), VG.copy(), VH.copy(),
                [x.copy() for x in cx_list], [x.copy() for x in ok0_list], [x.copy() for x in ok1_list],
                len(chosen), len(f7_state) if use_f7 else 0)

    def restore_state(sn):
        nonlocal live, covered, have, adj, VG, VH, cx_list, ok0_list, ok1_list
        l0, c0, h0, a0, vg0, vh0, cx0, o0, o1, k_old, f7_old = sn
        live = l0.copy(); covered = c0.copy(); have = h0.copy()
        adj = a0.copy(); VG = vg0.copy(); VH = vh0.copy()
        cx_list = [x.copy() for x in cx0]
        ok0_list = [x.copy() for x in o0]
        ok1_list = [x.copy() for x in o1]
        del chosen[k_old:]
        if use_f7: del f7_state[f7_old:]

    if probes > 0:
        rng = np.random.default_rng(seed)
        ests = []; depths = []; first_b = []
        base_sn = snap_state()
        for pr in range(probes):
            restore_state(base_sn)
            est = 1.0; mult = 1.0; bseq = []
            while not covered.all():
                kind, cands, forced_d = choose_branch()
                if kind == 'dead':
                    bseq.append(('D', 0)); break
                children = []
                for c in cands:
                    for e, nG, nH in place(int(c), forced_d):
                        if use_sqdet and VG.shape[1] < dG and len(nG) == dG:
                            k_ = len(chosen)
                            A_tmp = np.zeros((k_+1, k_+1), np.int8); A_tmp[:k_, :k_] = adj; A_tmp[k_, :k_] = e; A_tmp[:k_, k_] = e
                            VG_tmp = np.vstack([np.hstack([VG, np.zeros((VG.shape[0], 1))]), nG.reshape(1, -1)])
                            if not check_sqdet(chosen + [int(c)], A_tmp, VG_tmp):
                                stats['sqdet_kills'] += 1; continue
                        children.append((int(c), e, nG, nH))
                b = len(children)
                bseq.append((kind[0], b))
                if b == 0: break
                mult *= b; est += mult
                c, e, nG, nH = children[int(rng.integers(b))]
                push_vertex(c, e, nG, nH)
            ests.append(est); depths.append(len(chosen) - NF)
            if pr == 0: first_b = bseq
        log10s = [math.log10(max(1.0, x)) for x in ests]
        return dict(log10_mean=float(np.mean(log10s)), log10_med=float(np.median(log10s)),
                    log10_min=float(np.min(log10s)), log10_max=float(np.max(log10s)),
                    depth_mean=float(np.mean(depths)), first_b=first_b, stats=stats,
                    time=time.process_time() - t_start)

    found = [None]; timed = [False]
    def dfs():
        stats['nodes'] += 1
        stats['maxdepth'] = max(stats['maxdepth'], len(chosen) - NF)
        if time.process_time() - t_start > budget: timed[0] = True; return False
        if covered.all():
            found[0] = (list(chosen), adj.copy()); return True
        kind, cands, forced_d = choose_branch()
        if kind == 'dead': return False
        for c in cands:
            if not live[c]: continue
            for e, nG, nH in place(int(c), forced_d):
                stats['placements'] += 1
                sn = snap_state()
                push_vertex(int(c), e, nG, nH)
                if use_sqdet and VG.shape[1] == dG and sn[4].shape[1] < dG:
                    if not check_sqdet(chosen, adj, VG):
                        stats['sqdet_kills'] += 1
                        restore_state(sn); continue
                if dfs(): return True
                restore_state(sn)
                if timed[0]: return False
        return False

    dfs()
    if found[0] is not None:
        ch, A_ = found[0]
        B = [allc[i].tolist() for i in ch]
        W = [[i, j] for i in range(len(ch)) for j in range(i + 1, len(ch)) if A_[i, j]]
        return dict(status='SAT', B=B, W=W, stats=stats, time=time.process_time() - t_start)
    return dict(status='UNKNOWN' if timed[0] else 'UNSAT', stats=stats, time=time.process_time() - t_start)

if __name__ == '__main__':
    mode = sys.argv[1]
    if mode in ('pc', 'pc60'):
        pc_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'harness', 'pc')
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'harness'))
        import check as chk
        for fn in sorted(os.listdir(pc_dir)):
            if not fn.endswith('.json') or not fn.startswith('pc_'): continue
            if mode == 'pc' and '_f60' in fn: continue
            if mode == 'pc60' and '_f60' not in fn: continue
            p = os.path.join(pc_dir, fn)
            res = solve_layer(p, cap=30.0, probes=0, rcap=999, use_sqdet=False, sun_weight=0.01)
            L = json.load(open(p))
            verdict, msgs = chk.check_result(L, L['k'], res, fixed=L.get('fixed_columns'))
            print(f"PC {fn:28s}: {verdict} nodes={res['stats']['nodes']} sun_br={res['stats']['sun_branches']} time={res['time']:.2f}s")
            assert verdict == 'SAT_VERIFIED', (fn, verdict, msgs)
        print("ALL POSITIVE CONTROLS PASSED!")
    elif mode == 'probe':
        rcap = int(sys.argv[2])
        nprobes = int(sys.argv[3])
        sunw = float(sys.argv[4])
        layers_req = sys.argv[5:]
        b = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'harness', 'bench.json')))
        by_name = {L['name']: L for L in b['layers']}
        for nm in layers_req:
            L = by_name[nm]
            tmp = os.path.join(tempfile.gettempdir(), f'lay_{nm}.json')
            json.dump(L, open(tmp, 'w'))
            r = solve_layer(tmp, cap=180.0, probes=nprobes, rcap=rcap, use_sqdet=True, seed=1, sun_weight=sunw)
            print(f"{nm:4s} r<={rcap}: log10={r['log10_mean']:5.2f} (med={r['log10_med']:5.2f} range=[{r['log10_min']:.1f},{r['log10_max']:.1f}]) dep={r['depth_mean']:.1f} sunP={r['stats']['sun_prunes']} triP={r['stats']['tri_prunes']} f7K={r['stats']['f7_kills']} ({r['time']:.1f}s) b0={r['first_b']}")
