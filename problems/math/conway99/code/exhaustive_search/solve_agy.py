"""Python front end for ext_agy (C lazy-petal Sunflower + multi-vertex G-PSD + F7 + SqDet solver)."""
import sys, os, time, json, struct, subprocess, tempfile
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'common'))
from lay import read_layer, candidates, closure, params

BIN_EXE = os.environ.get('EXT_BIN', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ext_agy_v3'))

def dump_layer_bin(lp, bin_path):
    D = read_layer(lp); C = candidates(D)
    n, m, k = D['n'], D['m'], D['k']
    P = params(k)
    cols = C['cols']; fixed = D['fixed']
    allc = np.concatenate([np.array(fixed, np.int64).reshape(-1, 6), cols]) if fixed else cols
    NF = len(fixed); N = len(allc)
    Acl = closure(D)
    mL = len(Acl)
    SG, SH = C['SG'], C['SH']
    dG = P['rankG'] - SG.rank; dH = P['rankH'] - SH.rank
    use_H = 1 if (k != 14) else 0

    ind = np.zeros((N, m + 3), dtype=np.float64)
    for j in range(N): ind[j, 3 + allc[j]] = 1.0

    # G-Schur: X = ga + be * ind; QX = X @ SG.Qp
    # For t0(c, y) = ga - QX[c] . X[y] = ga - (ga*sum(QX[c]) + be*sum_{u in c(y)} QX[c, 3+u])
    alG, beG, gaG = P['G']
    XG = gaG + beG * ind
    QXG = XG @ SG.Qp
    rhoG = (alG + gaG) - np.einsum('ij,ij->i', XG, QXG)
    qx_sumG = gaG * QXG.sum(1)
    qxG_inner = np.ascontiguousarray(QXG[:, 3:], dtype=np.float64)

    alH, beH, gaH = P['H']
    if use_H:
        XH = gaH + beH * ind
        QXH = XH @ SH.Qp
        rhoH = (alH + gaH) - np.einsum('ij,ij->i', XH, QXH)
        qx_sumH = gaH * QXH.sum(1)
        qxH_inner = np.ascontiguousarray(QXH[:, 3:], dtype=np.float64)

    S = D['S'].astype(np.uint8)
    M = D['M'].astype(np.uint8)

    # Within-branch pairs
    pairid = np.zeros((N, 3), dtype=np.int32)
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
    crossid = np.zeros((N, 12), dtype=np.int32)
    for j in range(N):
        t = 0
        for a_ in range(6):
            for b_ in range(a_ + 1, 6):
                x, y = int(allc[j, a_]), int(allc[j, b_])
                if x // n != y // n:
                    crossid[j, t] = crossidx.setdefault((x, y), len(crossidx)); t += 1
    ncross = len(crossidx)
    need_cross = np.zeros(ncross, dtype=np.int32)
    for (x, y), i in crossidx.items(): need_cross[i] = int(M[x, y])

    # Pivot subset of L of size SG.rank for square-det (k=14)
    pivL = []
    if k == 14:
        G_L_int = (27 * np.eye(mL, dtype=np.float64) - 9 * Acl + 1)
        for idx_v in range(mL):
            cand = pivL + [idx_v]
            if np.linalg.matrix_rank(G_L_int[np.ix_(cand, cand)]) > len(pivL):
                pivL.append(idx_v)
                if len(pivL) == SG.rank: break
    pivL_arr = np.array(pivL, dtype=np.int32)

    with open(bin_path, 'wb') as f:
        hdr = [k, n, m, mL, N, NF, dG, dH, npair, ncross, use_H, len(pivL), 0, 0, 0, 0]
        f.write(struct.pack('<16i', *hdr))
        f.write(struct.pack('<6d', float(alG), float(beG), float(gaG), float(alH), float(beH), float(gaH)))
        f.write(np.ascontiguousarray(S, dtype=np.uint8).tobytes())
        f.write(np.ascontiguousarray(Acl, dtype=np.uint8).tobytes())
        f.write(np.ascontiguousarray(M, dtype=np.uint8).tobytes())
        f.write(pivL_arr.tobytes())
        f.write(need_cross.tobytes())
        f.write(np.ascontiguousarray(allc, dtype=np.uint8).tobytes())
        f.write(np.ascontiguousarray(pairid, dtype=np.int32).tobytes())
        f.write(np.ascontiguousarray(crossid, dtype=np.int32).tobytes())
        f.write(np.ascontiguousarray(rhoG, dtype=np.float64).tobytes())
        f.write(np.ascontiguousarray(qx_sumG, dtype=np.float64).tobytes())
        f.write(qxG_inner.tobytes())
        if use_H:
            f.write(np.ascontiguousarray(rhoH, dtype=np.float64).tobytes())
            f.write(np.ascontiguousarray(qx_sumH, dtype=np.float64).tobytes())
            f.write(qxH_inner.tobytes())
        if NF > 0:
            FW = np.zeros((NF, NF), dtype=np.uint8)
            for i, j in D['fixed_W']: FW[i, j] = FW[j, i] = 1
            f.write(FW.tobytes())
    return N, dG

def run_solver(lp, cap=60.0, rcap=42, out_json=None, threads=1, root_pair=-1):
    t0 = time.time()
    fd, binp = tempfile.mkstemp(prefix='ext_agy_', suffix='.bin')
    os.close(fd)
    if out_json is None:
        fd2, out_json = tempfile.mkstemp(prefix='ext_agy_out_', suffix='.json')
        os.close(fd2)
        rm_out = True
    else:
        rm_out = False
    try:
        N, dG = dump_layer_bin(lp, binp)
        t_prep = time.time() - t0
        cmd = [BIN_EXE, binp, str(max(1.0, cap - t_prep)), str(rcap), out_json, str(threads), str(root_pair)]
        p = subprocess.run(cmd, capture_output=True, text=True)
        if p.returncode != 0:
            raise RuntimeError(f"ext_agy_v3 failed rc={p.returncode}: {p.stderr}")
        res = json.load(open(out_json))
        res['prep_s'] = round(t_prep, 3)
        res['stderr'] = p.stderr.strip()
        return res
    finally:
        if os.path.exists(binp): os.remove(binp)
        if rm_out and os.path.exists(out_json): os.remove(out_json)

if __name__ == '__main__':
    mode = sys.argv[1]
    if mode in ('pc', 'pc60', 'pc_all'):
        pc_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'harness', 'pc')
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'harness'))
        import check as chk
        for fn in sorted(os.listdir(pc_dir)):
            if not fn.endswith('.json') or not fn.startswith('pc_'): continue
            if mode == 'pc' and '_f60' in fn: continue
            if mode == 'pc60' and '_f60' not in fn: continue
            p = os.path.join(pc_dir, fn)
            res = run_solver(p, cap=30.0, rcap=999)
            L = json.load(open(p))
            verdict, msgs = chk.check_result(L, L['k'], res, fixed=L.get('fixed_columns'))
            print(f"PC_C {fn:28s}: {verdict} gen_nodes={res['stats']['gen_nodes']} prep={res['prep_s']}s wall={res['stats']['wall_s']}s")
            assert verdict == 'SAT_VERIFIED', (fn, verdict, msgs)
        print("ALL C POSITIVE CONTROLS PASSED!")
    elif mode == 'bench':
        rcap = int(sys.argv[2])
        cap = float(sys.argv[3])
        thr = int(sys.argv[4])
        names = sys.argv[5:]
        b = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'harness', 'bench.json')))
        by_name = {L['name']: L for L in b['layers']}
        for nm in names:
            L = by_name[nm]
            tmp = os.path.join(tempfile.gettempdir(), f'lay_{nm}.json')
            json.dump(L, open(tmp, 'w'))
            res = run_solver(tmp, cap=cap, rcap=rcap, threads=thr)
            st = res['stats']
            rate = (st['sun_nodes'] + st['gen_nodes']) / max(1e-6, st['wall_s'])
            print(f"{nm:4s} r<={rcap} t={thr}: {res['status']:7s} prep={res['prep_s']:.2f}s wall={st['wall_s']:.2f}s rate={rate/1e3:6.1f}k/s {res['stderr']}")
