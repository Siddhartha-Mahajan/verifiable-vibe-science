"""Exact 2-Boolean CP-SAT LNS targeting L1 = sum |e_ij| on Conway 99 (srg(99,14,1,2)).

Uses the exact theorem for every 14-regular 99-vertex graph:
  Since sum_{i<j} C_ij = 99*14*13/2 = 9009 = 693*1 + 4158*2, sum_{i<j} e_ij = 0 identically.
  Therefore (1/2) * L1(G) = #{i<j : C_ij == 0} + #{i<j : A_ij == 0 and C_ij <= 1}.

Each pair orbit p needs at most two BoolVars (z_p, w_p) instead of integer error/square variables!
Includes RLT equality cuts: sum_{z != r,w} wedge(r,w,z) == 13 * A(r,w).

Usage:
  cplns_l1.py GROUP(z22|z11) SEED.edges OUTPREFIX rounds secs_per_round workers [seed]
"""
import sys, os, time, random
import numpy as np
from ortools.sat.python import cp_model

N = 99

def shift(lens):
    g = []; base = 0
    for L in lens:
        g += [base + (i + 1) % L for i in range(L)]
        base += L
    return g

def load_edges(path):
    A = np.zeros((N, N), dtype=np.int8)
    edges = []
    for line in open(path):
        line = line.split('#', 1)[0].strip()
        if not line: continue
        a, b = map(int, line.split())
        edges.append((a, b))
    mn = min(min(e) for e in edges)
    for a, b in edges:
        A[a-mn, b-mn] = A[b-mn, a-mn] = 1
    assert (A.sum(1) == 14).all(), "seed not 14-regular"
    return A

def save_edges(path, A):
    with open(path, 'w') as fh:
        for i in range(N):
            for j in range(i+1, N):
                if A[i, j]:
                    fh.write(f"{i+1} {j+1}\n")

def exact_metrics(A):
    A64 = A.astype(np.int64)
    C = A64 @ A64
    iu = np.triu_indices(N, 1)
    e = C[iu] - np.where(A64[iu] == 1, 1, 2)
    B = int((e != 0).sum())
    L1 = int(np.abs(e).sum())
    L2 = int((e * e).sum())
    return L1, B, L2, C, e

def build_orbits(gens):
    # Vertex orbits
    vo = [-1]*N; vorbs = []
    for x in range(N):
        if vo[x] >= 0: continue
        k = len(vorbs); st = [x]; vo[x] = k
        h = 0
        while h < len(st):
            u = st[h]; h += 1
            for g in gens:
                z = g[u]
                if vo[z] < 0: vo[z] = k; st.append(z)
        vorbs.append(st)
    # Pair orbits (same as edge orbits)
    orb = {}; orbits = []
    for x in range(N):
        for y in range(x+1, N):
            if (x, y) in orb: continue
            o = len(orbits); E = [(x, y)]; orb[(x, y)] = o; h = 0
            while h < len(E):
                a, b = E[h]; h += 1
                for g in gens:
                    k = (min(g[a], g[b]), max(g[a], g[b]))
                    if k not in orb: orb[k] = o; E.append(k)
            orbits.append(E)
    return vo, vorbs, orb, orbits

def solve_subproblem(vo, vorbs, orb, orbits, curX, free_set, secs, workers, want_diff=False):
    m = cp_model.CpModel()
    X = {}
    for o in free_set:
        X[o] = m.NewBoolVar(f"x{o}")
    def a_val(u, v):
        if u == v: return (0, None)
        o = orb[(min(u, v), max(u, v))]
        if o in X: return (0, X[o])
        return (int(curX[o]), None)

    Y = {}
    def prod(v1, v2):
        if v1 is v2: return v1
        k = (min(v1.Index(), v2.Index()), max(v1.Index(), v2.Index()))
        if k not in Y:
            v = m.NewBoolVar("")
            m.AddImplication(v, v1)
            m.AddImplication(v, v2)
            m.AddBoolOr([v, v1.Not(), v2.Not()])
            Y[k] = v
        return Y[k]

    def c_expr(u, v):
        const = 0; terms = []
        for w in range(N):
            if w == u or w == v: continue
            c1, v1 = a_val(u, w)
            c2, v2 = a_val(w, v)
            if v1 is None and v2 is None:
                const += c1 * c2
            elif v1 is None:
                if c1: terms.append(v2)
            elif v2 is None:
                if c2: terms.append(v1)
            else:
                terms.append(prod(v1, v2))
        return const, terms

    # Degree constraints for every vertex orbit touching a free variable
    touched_vo = set()
    for o in free_set:
        u, v = orbits[o][0]
        touched_vo.add(vo[u]); touched_vo.add(vo[v])
    for vi in touched_vo:
        r = vorbs[vi][0]
        const = 0; terms = []
        for z in range(N):
            if z == r: continue
            c, v = a_val(r, z)
            if v is None: const += c
            else: terms.append(v)
        m.Add(sum(terms) + const == 14)

    # RLT equality cuts on free edges incident to touched vertex-orbit reps:
    # A(r,w) * sum_{z != r,w} A(w,z) == 13 * A(r,w)
    for vi in touched_vo:
        r = vorbs[vi][0]
        for w in range(N):
            if w == r: continue
            o_rw = orb[(min(r, w), max(r, w))]
            if o_rw not in X: continue
            xv = X[o_rw]
            terms = []
            for z in range(N):
                if z == r or z == w: continue
                c2, v2 = a_val(w, z)
                if v2 is None:
                    if c2: terms.append(xv)
                else:
                    terms.append(prod(xv, v2))
            m.Add(sum(terms) == 13 * xv)

    # Exact 2-Boolean L1 objective:
    # (1/2) * L1 = sum_p |E_p| * (z_p + w_p)
    # where z_p = [C_p == 0] and w_p = [A_p == 0 and C_p <= 1]
    obj_terms = []
    obj_const = 0
    for o, E in enumerate(orbits):
        sz = len(E)
        u, v = E[0]
        ca, va = a_val(u, v)
        const, terms = c_expr(u, v)
        if not terms:
            # Completely fixed pair orbit!
            if const == 0: obj_const += sz
            if va is None:
                if ca == 0 and const <= 1: obj_const += sz
            else:
                if const <= 1:
                    # w_p >= 1 - va  => just contribute (1 - va)
                    obj_terms.append(sz * (1 - va))
            continue

        # z_p: [C_p == 0] (only needed if const == 0)
        if const == 0:
            zp = m.NewBoolVar(f"z{o}")
            # Using unique literals in AddBoolOr is exact for sum(terms) + zp >= 1
            m.AddBoolOr([zp] + list({t.Index(): t for t in terms}.values()))
            obj_terms.append(sz * zp)

        # w_p: [A_p == 0 and C_p <= 1] (only needed if const <= 1 and ca == 0)
        # NOTE: coefficient 2 on w_p so C_p == 0, A_p == 0 is feasible with w_p = 1!
        if const <= 1 and (va is not None or ca == 0):
            wp = m.NewBoolVar(f"w{o}")
            if va is not None:
                m.Add(2 * wp + 2 * va + sum(terms) >= 2 - const)
            else:
                m.Add(2 * wp + sum(terms) >= 2 - const)
            obj_terms.append(sz * wp)

    # Hint current solution
    for o, xv in X.items():
        m.AddHint(xv, int(curX[o]))

    # Optional no-good cut to walk across equal-L1 plateau
    if want_diff and free_set:
        lits = [X[o].Not() if curX[o] else X[o] for o in free_set]
        m.AddBoolOr(lits)

    m.Minimize(sum(obj_terms))
    sv = cp_model.CpSolver()
    sv.parameters.max_time_in_seconds = secs
    sv.parameters.num_workers = workers
    st = sv.Solve(m)
    name = sv.StatusName(st)
    if st in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        obj_L1 = 2 * (obj_const + int(round(sv.ObjectiveValue())))
        bnd_L1 = 2 * (obj_const + int(round(sv.BestObjectiveBound())))
        newX = curX[:]
        for o, xv in X.items():
            newX[o] = sv.Value(xv)
        return name, obj_L1, bnd_L1, newX, sv.WallTime()
    return name, None, None, None, sv.WallTime()

def x_to_A(orbits, X):
    A = np.zeros((N, N), dtype=np.int8)
    for o, val in enumerate(X):
        if val:
            for u, v in orbits[o]:
                A[u, v] = A[v, u] = 1
    return A

def main():
    grp, seed_path, out, rounds, secs, workers = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), float(sys.argv[5]), int(sys.argv[6])
    rseed = int(sys.argv[7]) if len(sys.argv) > 7 else 1
    rng = random.Random(rseed)
    g44 = shift([44, 44, 11])
    if grp == "z22":
        gens = [[g44[g44[x]] for x in range(N)]]
    elif grp == "z11":
        g2 = [g44[g44[x]] for x in range(N)]
        gens = [[g2[g2[x]] for x in range(N)]]
    else:
        raise ValueError(f"unknown group {grp}")

    vo, vorbs, orb, orbits = build_orbits(gens)
    print(f"[cplns_{grp}] vorbs={[len(v) for v in vorbs]} edge_orbits={len(orbits)} rounds={rounds} secs={secs} workers={workers}", flush=True)

    A0 = load_edges(seed_path)
    curX = []
    for E in orbits:
        vals = {int(A0[u, v]) for u, v in E}
        assert len(vals) == 1, f"seed not {grp}-invariant on orbit {E[0]}"
        curX.append(vals.pop())

    curL1, curB, curL2, C0, _ = exact_metrics(A0)
    # SANITY CHECK: 0 free vars must reproduce exact L1!
    st0, obj0, bnd0, _, t0 = solve_subproblem(vo, vorbs, orb, orbits, curX, [], 5.0, 1, False)
    print(f"[cplns_{grp}] SANITY 0-free: status={st0} model_L1={obj0} exact_L1={curL1} (B={curB} L2={curL2})", flush=True)
    assert obj0 == curL1, f"2-boolean L1 mismatch: {obj0} != {curL1}"

    bestL1 = curL1; bestX = curX[:]; bestS = curL1 + curB + curL2
    # Identify B2 = {88..98} orbits and incident orbits
    b2_in = [o for o, E in enumerate(orbits) if E[0][0] >= 88 and E[0][1] >= 88]
    b2_cross = [o for o, E in enumerate(orbits) if (E[0][0] >= 88) != (E[0][1] >= 88)]
    b01_in = [o for o, E in enumerate(orbits) if E[0][0] < 88 and E[0][1] < 88]
    print(f"[cplns_{grp}] B2_in={len(b2_in)} B2_cross={len(b2_cross)} B01_in={len(b01_in)}", flush=True)

    # Precompute orbits touching each pair orbit via wedges
    t_start = time.time()
    seen_hashes = set()
    for rnd in range(1, rounds + 1):
        A_cur = x_to_A(orbits, curX)
        cL1, cB, cL2, C_cur, _ = exact_metrics(A_cur)
        # Pick free set
        if rnd == 1:
            mode = 1
        else:
            mode = rng.choices([1, 2, 3], weights=[45, 35, 20])[0]

        free = set()
        if mode == 1:
            # Mode 1: B2-surgery (all B2 internal + all or most B2 cross + extra B01)
            free.update(b2_in)
            if len(b2_cross) <= 88:
                free.update(b2_cross)
                extra = rng.randint(15, 28) if grp == "z22" else rng.randint(8, 18)
                free.update(rng.sample(b01_in, min(extra, len(b01_in))))
            else:
                free.update(rng.sample(b2_cross, 80))
                free.update(rng.sample(b01_in, 20))
        elif mode == 2:
            # Mode 2: Defect-focused (weighted by |e_p|)
            err_orbs = []
            for o, E in enumerate(orbits):
                u, v = E[0]
                ae = abs(int(C_cur[u, v]) - (1 if A_cur[u, v] else 2))
                if ae > 0:
                    err_orbs.append((ae * len(E), o))
            target_sz = rng.randint(75, 110)
            seeds = []
            if err_orbs:
                ws = [w for w, _ in err_orbs]; os_ = [o for _, o in err_orbs]
                for _ in range(min(8, len(os_))):
                    seeds.append(rng.choices(os_, weights=ws, k=1)[0])
            for so in seeds:
                free.add(so)
                u, v = orbits[so][0]
                # add random orbits sharing endpoint u or v (wedges!)
                cands = []
                for w in range(N):
                    if w in (u, v): continue
                    cands.append(orb[(min(u, w), max(u, w))])
                    cands.append(orb[(min(v, w), max(v, w))])
                rng.shuffle(cands)
                for co in cands:
                    free.add(co)
                    if len(free) >= target_sz: break
                if len(free) >= target_sz: break
            while len(free) < min(target_sz, len(orbits)):
                free.add(rng.randrange(len(orbits)))
        else:
            # Mode 3: Block-pair sweep (pick 2 or 3 vertex orbits)
            nblk = 2 if grp == "z11" else 2
            chosen = rng.sample(range(len(vorbs)), min(nblk, len(vorbs)))
            if len(vorbs) - 1 not in chosen and rng.random() < 0.5:
                chosen[0] = len(vorbs) - 1  # include B2
            ch_set = set(chosen)
            for o, E in enumerate(orbits):
                u, v = E[0]
                if vo[u] in ch_set and vo[v] in ch_set:
                    free.add(o)
            # top up to 80 if small
            while len(free) < 80:
                free.add(rng.randrange(len(orbits)))

        free_list = sorted(free)
        # First try strict improvement (or plateau walk if rnd % 2 == 0)
        want_diff = (rnd % 2 == 0)
        st, obj, bnd, newX, wt = solve_subproblem(vo, vorbs, orb, orbits, curX, free_list, secs, workers, want_diff=want_diff)
        if st in ("OPTIMAL", "FEASIBLE") and obj is not None:
            sig = tuple(newX)
            A_new = x_to_A(orbits, newX)
            nL1, nB, nL2, _, _ = exact_metrics(A_new)
            assert nL1 == obj, f"mismatch {nL1} != {obj}"
            nS = nL1 + nB + nL2
            if nL1 < bestL1 or (nL1 == bestL1 and nS < bestS):
                bestL1 = nL1; bestS = nS; bestX = newX[:]
                save_edges(f"{out}_L1.edges", A_new)
                print(f"[cplns_{grp}] *** NEW BEST r={rnd} m={mode} nf={len(free_list)} {st} L1={nL1} CAISc={4950-nB} S={nS} L2={nL2} wt={wt:.1f}s ***", flush=True)
            if nL1 < cL1 or (nL1 == cL1 and sig != tuple(curX) and sig not in seen_hashes):
                curX = newX[:]; seen_hashes.add(sig)
                print(f"[cplns_{grp}] r={rnd:2d} m={mode} nf={len(free_list):3d} {st:8s} L1={nL1} (bnd={bnd}) B={nB} L2={nL2} [STEP] wt={wt:.1f}s", flush=True)
            else:
                print(f"[cplns_{grp}] r={rnd:2d} m={mode} nf={len(free_list):3d} {st:8s} L1={nL1} (bnd={bnd}) [hold] wt={wt:.1f}s", flush=True)
        else:
            print(f"[cplns_{grp}] r={rnd:2d} m={mode} nf={len(free_list):3d} {st:8s} wt={wt:.1f}s", flush=True)

    print(f"[cplns_{grp}] DONE bestL1={bestL1} bestS={bestS} total={time.time()-t_start:.1f}s", flush=True)

if __name__ == "__main__":
    main()
