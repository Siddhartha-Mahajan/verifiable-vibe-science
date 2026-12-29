import os
# Probe of the alpha = 22 ansatz (a coclique meeting the Hoffman bound).
# Then every outside vertex has exactly 4 neighbours in the coclique C, the 77 outside vertices are the blocks of a
# 2-(22,4,2) design with no two blocks sharing 3 points, and the outside graph D satisfies
#   (D + I) N = 2J                      (linear: a block's closed D-neighbourhood covers every point exactly twice)
#   (D^2 + D)_{ww'} = 2 - |w cap w'|    for w != w'   (lambda and mu among outside vertices)
# Step 1: find a random design with CP-SAT. Step 2: decide D with CP-SAT (linear part, then full) under a time limit.
# usage: alpha22.py seed design_secs linear_secs full_secs
import sys, itertools, random, time
from ortools.sat.python import cp_model
seed, dsec, lsec, fsec = int(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
rng = random.Random(seed)
P = range(22); Q = list(itertools.combinations(P, 4))
m = cp_model.CpModel(); x = [m.NewBoolVar('') for _ in Q]
for pr in itertools.combinations(P, 2): m.Add(sum(x[i] for i, q in enumerate(Q) if set(pr) <= set(q)) == 2)
for tr in itertools.combinations(P, 3): m.Add(sum(x[i] for i, q in enumerate(Q) if set(tr) <= set(q)) <= 1)
for v in rng.sample(x, 40): m.AddHint(v, 1)  # random hints for diversity; no objective
s = cp_model.CpSolver(); s.parameters.max_time_in_seconds = dsec; s.parameters.num_workers = 2; s.parameters.random_seed = seed
st = s.Solve(m); print('design', s.StatusName(st), round(s.WallTime(), 1), 's', flush=True)
B = [set(q) for i, q in enumerate(Q) if s.Value(x[i])]
if len(B) != 77: sys.exit('no design found')
assert len(B) == 77 and all(len(B[a] & B[b]) <= 2 for a in range(77) for b in range(a))
inter = lambda a, b: len(B[a] & B[b])
def build(full):
    m = cp_model.CpModel(); d = {}
    for a in range(77):
        for b in range(a + 1, 77):
            if inter(a, b) <= 1: d[a, b] = d[b, a] = m.NewBoolVar('')
    D = lambda a, b: d.get((a, b), 0)
    for a in range(77):
        for c in P:
            m.Add(sum(D(a, b) for b in range(77) if b != a and c in B[b]) == (1 if c in B[a] else 2))
    if full:
        for a in range(77):
            for b in range(a + 1, 77):
                terms = []
                for u in range(77):
                    if u in (a, b) or (a, u) not in d or (u, b) not in d: continue
                    p = m.NewBoolVar(''); m.AddBoolAnd([d[a, u], d[u, b]]).OnlyEnforceIf(p)
                    m.AddBoolOr([d[a, u].Not(), d[u, b].Not()]).OnlyEnforceIf(p.Not()); terms.append(p)
                m.Add(sum(terms) + D(a, b) == 2 - inter(a, b))
    return m, d
for full, sec in ((False, lsec), (True, fsec)):
    t = time.time(); m, d = build(full)
    s = cp_model.CpSolver(); s.parameters.max_time_in_seconds = sec; s.parameters.num_workers = 2; s.parameters.random_seed = seed
    st = s.Solve(m)
    print('full' if full else 'linear', s.StatusName(st), 'build', round(time.time() - t - s.WallTime(), 1), 's solve', round(s.WallTime(), 1), 's', flush=True)
    if full and st in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        (os.makedirs('out', exist_ok=True) or open(f'out/alpha22_SOLUTION_{seed}.txt', 'w')).write(repr((B, sorted(k for k, v in d.items() if s.Value(v)))))
        print('!!! solution saved; check it with the frozen verifier')
