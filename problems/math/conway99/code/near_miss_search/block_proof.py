# Free ALL edge orbits touching the last 11 vertices (plus optional extra set), fix the rest, demand L1 <= 1296.
# INFEASIBLE = proof that no such rewiring beats 1298 within this symmetry.
# usage: block_proof.py GENS INIT secs workers extra   (extra: none | B0 | B1 = also free orbits inside that 44-block)
import sys, os, time
gname, init, secs, wk, extra = sys.argv[1:6]
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cplns_l1_z22.py')).read().split('best = c0; seen')[0]
sys.argv = ["x", gname, init, 'out/bp', '1', '10', '1', secs, wk]
exec(src)
free = {o for o in use if max(orbits[o][0]) >= 88}
blk = lambda x: 0 if x < 44 else 1 if x < 88 else 2
if extra in ('B0', 'B1'): free |= {o for o in use if blk(orbits[o][0][0]) == blk(orbits[o][0][1]) == int(extra[1])}
t = time.time(); st, ob, new = solve(free, cur, 1296, differ=False)
print(os.path.basename(gname), 'free', len(free), 'extra', extra, cp_model.CpSolver().StatusName(st), ob, round(time.time() - t, 1), 's', flush=True)
if new:
    os.makedirs('out', exist_ok=True)
    l1, A, C = evaluate(new); print('L1', l1); save(A, f'out/bp_{os.path.basename(gname)}_{extra}_{l1}.edges')
