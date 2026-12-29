# Repair a near-design with CP-SAT: same model as alpha22.py step 1, hinted by the annealer's blocks.
import sys, itertools
from ortools.sat.python import cp_model
near = [tuple(sorted(map(int, l.split()))) for l in open(sys.argv[1]) if l.strip()]
P = range(22); Q = list(itertools.combinations(P, 4)); idx = {q: i for i, q in enumerate(Q)}
m = cp_model.CpModel(); x = [m.NewBoolVar('') for _ in Q]
for pr in itertools.combinations(P, 2): m.Add(sum(x[i] for i, q in enumerate(Q) if set(pr) <= set(q)) == 2)
for tr in itertools.combinations(P, 3): m.Add(sum(x[i] for i, q in enumerate(Q) if set(tr) <= set(q)) <= 1)
keep = set(idx[q] for q in near if q in idx)
for i in range(len(Q)): m.AddHint(x[i], i in keep)
m.Maximize(sum(x[i] for i in keep))
s = cp_model.CpSolver(); s.parameters.max_time_in_seconds = float(sys.argv[3]); s.parameters.num_workers = 2
st = s.Solve(m); print('repair', s.StatusName(st), 'kept', int(s.ObjectiveValue()) if st in (2, 4) else None, flush=True)
if st in (cp_model.OPTIMAL, cp_model.FEASIBLE):
    open(sys.argv[2], 'w').write(''.join(' '.join(map(str, q)) + '\n' for i, q in enumerate(Q) if s.Value(x[i])))
