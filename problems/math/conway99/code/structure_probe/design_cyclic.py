# Super-simple 2-(22,4,2) design on Z11 x {0,1} developed from 7 base blocks under x -> x+1.
import sys, itertools, random
from ortools.sat.python import cp_model
seed = int(sys.argv[1]); rng = random.Random(seed)
pts = [(a, s) for s in (0, 1) for a in range(11)]; pid = {p: i for i, p in enumerate(pts)}
sh = lambda q, t: tuple(sorted(pid[((a + t) % 11, s)] for a, s in (pts[i] for i in q)))
cands = {}
for q in itertools.combinations(range(22), 4):
    o = min(sh(q, t) for t in range(11))
    cands.setdefault(o, sorted({sh(q, t) for t in range(11)}))
orbs = [v for v in cands.values() if len(v) == 11]
m = cp_model.CpModel(); x = [m.NewBoolVar('') for _ in orbs]
pc = {}; tc = {}
for k, o in enumerate(orbs):
    for q in o:
        for pr in itertools.combinations(q, 2): pc.setdefault(pr, []).append(x[k])
        for tr in itertools.combinations(q, 3): tc.setdefault(tr, []).append(x[k])
for pr in itertools.combinations(range(22), 2): m.Add(sum(pc.get(pr, [])) == 2)
for tr, v in tc.items():
    cnt = {}
    for y in v: cnt[y.Index()] = cnt.get(y.Index(), 0) + 1
    if any(c > 1 for c in cnt.values()):
        for y in v:
            if cnt[y.Index()] > 1: m.Add(y == 0)
    m.Add(sum(v) <= 1)
m.Add(sum(x) == 7)
for v in rng.sample(x, 10): m.AddHint(v, 1)
s = cp_model.CpSolver(); s.parameters.max_time_in_seconds = 50; s.parameters.num_workers = 2; s.parameters.random_seed = seed
st = s.Solve(m); print('cyclic design', s.StatusName(st), round(s.WallTime(), 1), 's', len(orbs), 'orbits', flush=True)
if st in (cp_model.OPTIMAL, cp_model.FEASIBLE):
    B = [q for k, o in enumerate(orbs) if s.Value(x[k]) for q in o]
    assert len(B) == 77 and all(len(set(a) & set(b)) <= 2 for a, b in itertools.combinations(B, 2))
    open(sys.argv[2], 'w').write(''.join(' '.join(map(str, q)) + '\n' for q in B))
