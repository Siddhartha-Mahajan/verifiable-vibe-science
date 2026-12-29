# Exact CP-SAT neighbourhood search on L1 over the edge-orbit space of a group.
# L1/2 = #{pairs with C=0} + #{non-adjacent pairs with C<=1} for 14-regular graphs, so two booleans per pair orbit:
#   z + C >= 1        and        2w + 2A + C >= 2
# Each round must return a graph DIFFERENT from the current one with L1 <= current. INFEASIBLE is then a proof
# that the current graph is a strict optimum of that neighbourhood.
# usage: cplns_l1.py GENS INIT OUT secs K seed round_secs workers
import sys, time, random, numpy as np
from collections import Counter
from ortools.sat.python import cp_model
gf, init, out = sys.argv[1:4]; secs = float(sys.argv[4]); K = int(sys.argv[5]); seed = int(sys.argv[6])
rsec = float(sys.argv[7]); wk = int(sys.argv[8])
rng = random.Random(seed); N = 99
gens = [list(map(int, l.split())) for l in open(gf) if l.strip()] or [list(range(N))]
orb = {}; orbits = []
for x in range(N):
    for y in range(x + 1, N):
        if (x, y) in orb: continue
        o = len(orbits); E = [(x, y)]; orb[x, y] = o
        for a, b in E:
            for g in gens:
                k = tuple(sorted((g[a], g[b])))
                if k not in orb: orb[k] = o; E.append(k)
        orbits.append(E)
O = np.full((N, N), -1)
for (a, b), o in orb.items(): O[a, b] = O[b, a] = o
use = [o for o, E in enumerate(orbits) if max(Counter(v for e in E for v in e).values()) <= 14]
uset = set(use)
vo = {}
for x in range(N):
    if x in vo: continue
    st = [x]; vo[x] = x
    for y in st:
        for g in gens:
            if g[y] not in vo: vo[g[y]] = x; st.append(g[y])
reps = sorted(set(vo.values()))
touch = {r: {int(O[r, z]) for z in range(N) if z != r} & uset for r in range(N)}
L = [tuple(map(int, l.split()[:2])) for l in open(init) if l.strip() and not l.startswith('#')]
mn = min(map(min, L)); G = {tuple(sorted((a - mn, b - mn))) for a, b in L}
cur = [0] * len(orbits)
for o, E in enumerate(orbits):
    c = sum(e in G for e in E); assert c in (0, len(E)), 'init not invariant'; cur[o] = int(c > 0)
iu = np.triu_indices(N, 1)
def evaluate(s):
    A = np.array(s + [0])[O]; C = A @ A
    assert (A.sum(1) == 14).all()
    return int(np.abs(C[iu] - 2 + A[iu]).sum()), A, C
def save(A, fn):
    with open(fn, 'w') as f:
        for a, b in zip(*np.nonzero(np.triu(A))): f.write(f'{a + 1} {b + 1}\n')
def solve(free, cur, ub, differ=True):
    m = cp_model.CpModel(); X = {o: m.NewBoolVar(f'x{o}') for o in free}; Y = {}
    def prod(p, q):
        if p == q: return X[p]
        k = (min(p, q), max(p, q))
        if k not in Y:
            v = m.NewBoolVar(''); a, b = X[p], X[q]
            m.AddImplication(v, a); m.AddImplication(v, b); m.AddBoolOr([v, a.Not(), b.Not()]); Y[k] = v
        return Y[k]
    def term(p, q):  # (const, var)
        fp, fq = p in X, q in X
        if fp and fq: return 0, prod(p, q)
        if fp: return (0, X[p]) if cur[q] else (0, None)
        if fq: return (0, X[q]) if cur[p] else (0, None)
        return cur[p] & cur[q], None
    lit = lambda o: X[o] if o in X else cur[o]
    for r in reps: m.Add(sum(lit(int(O[r, z])) for z in range(N) if z != r) == 14)
    for r in reps:  # product form of the degree constraint (redundant, tightens the relaxation)
        for w in range(N):
            if w == r or int(O[r, w]) not in X: continue
            c = 0; t = []
            for z in range(N):
                if z in (r, w): continue
                k, v = term(int(O[r, w]), int(O[w, z])); c += k
                if v is not None: t.append(v)
            m.Add(c + sum(t) == 13 * X[int(O[r, w])])
    obj = []; const = 0
    for o, E in enumerate(orbits):
        u, v = E[0]; c = 0; t = []
        for y in range(N):
            if y in (u, v): continue
            k, q = term(int(O[u, y]), int(O[y, v])); c += k
            if q is not None: t.append(q)
        a = lit(o); n = len(E)
        if not t and o not in X:
            const += n * abs(min(0, c - 2 + a)); continue
        if c == 0:
            z = m.NewBoolVar(''); m.Add(z + sum(t) >= 1); obj.append(n * z)
        if c <= 1 and not (o not in X and a == 1):
            w = m.NewBoolVar(''); m.Add(2 * w + 2 * a + c + sum(t) >= 2); obj.append(n * w)
    ob = sum(obj) + const
    m.Add(ob <= ub // 2)
    if differ: m.AddBoolOr([X[o].Not() if cur[o] else X[o] for o in free])
    m.Minimize(ob)
    s = cp_model.CpSolver(); s.parameters.max_time_in_seconds = rsec; s.parameters.num_workers = wk; s.parameters.random_seed = rng.randrange(1 << 30)
    st = s.Solve(m)
    if st in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        new = list(cur)
        for o in free: new[o] = int(s.Value(X[o]))
        return st, 2 * int(round(s.ObjectiveValue())), new
    return st, None, None
c0, A, C = evaluate(cur)
print('orbits', len(orbits), 'usable', len(use), 'start L1', c0, flush=True)
# control: all but a handful fixed, no difference required: model objective must reproduce the true L1
st, ob, _ = solve(set(use[:1]), cur, c0, differ=False); assert ob == c0, (st, ob, c0); print('control ok', ob, flush=True)
best = c0; seen = {tuple(cur)}; t0 = time.time(); it = 0; stat = Counter(); Ks = {0: K, 1: K, 2: K}
B2 = [o for o in use if min(orbits[o][0]) >= 88 or max(orbits[o][0]) >= 88]
print('orbits touching last block', len(B2), flush=True)
while time.time() - t0 < secs:
    it += 1; mode = rng.choice([0, 0, 1, 1, 2]); k = min(Ks[mode], len(use))
    if mode == 0:  # last block first, then random others
        free = set(B2 if len(B2) <= k else rng.sample(B2, k)); rest = [o for o in use if o not in free]
        free |= set(rng.sample(rest, min(len(rest), max(0, k - len(free)))))
    elif mode == 1:  # edge orbits involved in badly wrong pairs
        Er = np.abs(C - 2 + A); np.fill_diagonal(Er, 0); free = set()
        P = [(r, z) for r in reps for z in range(N) if Er[r, z] > 0]; W = [int(Er[p]) ** 2 for p in P]
        while len(free) < k:
            u, v = rng.choices(P, W)[0]; free.add(int(O[u, v]))
            for y in range(N):
                if y in (u, v): continue
                p, q = int(O[u, y]), int(O[y, v])
                if cur[p] or cur[q]: free |= {p, q}
            free &= uset
        free = set(rng.sample(sorted(free), k))
    else:
        free = set()
        while len(free) < k: t = sorted(touch[rng.choice(reps)]); free |= set(rng.sample(t, min(len(t), k // 2 + 1)))
        free = set(rng.sample(sorted(free), k))
    st, ob, new = solve(free, cur, c0); nm = {cp_model.OPTIMAL: 'opt', cp_model.FEASIBLE: 'feas', cp_model.INFEASIBLE: 'none'}.get(st, 'unk')
    stat[mode, nm] += 1
    if new:
        l1, A1, C1 = evaluate(new); assert l1 == ob or st == cp_model.FEASIBLE and l1 <= ob, (l1, ob)
        if l1 < c0 or tuple(new) not in seen: cur, c0, A, C = new, l1, A1, C1; seen.add(tuple(new)); save(A, f'{out}_plat{len(seen):03d}_{l1}.edges')
        if l1 < best: best = l1; save(A, f'{out}_L1.edges'); print('NEW L1', best, 'it', it, 'mode', mode, 'k', k, round(time.time() - t0), flush=True)
    Ks[mode] = max(20, Ks[mode] - 6) if nm in ('unk', 'feas') else min(len(use), Ks[mode] + 4)
    if it % 10 == 0: print('it', it, 'cur', c0, 'best', best, 'plateau', len(seen), dict(stat), 'K', Ks, round(time.time() - t0), flush=True)
print('DONE', best, 'plateau', len(seen), dict(stat), 'K', Ks)
