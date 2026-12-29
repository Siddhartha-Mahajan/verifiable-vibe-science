#!/usr/bin/env python3
# Positive control: a solver, parametrised by k, must complete srg(243,22,1,2) layers given part of the true B.
#   positive_control.py --cmd "<template with {layer} {out} {cap}>" --out DIR [--cap 60] [--levels 12,24] [--procs 3]
# Each instance file is a layer JSON (k = 22) with "fixed_columns" (true columns that must appear in the answer)
# and "fixed_W" (true adjacency among them, usable by full-completion solvers).  A SAT1 answer passes if it is a valid
# stage-1 B (strict column tests) containing every fixed column; a SAT answer must also be a full srg(243,22,1,2).
# PASS = every required instance (levels <= 24 by default) verified.  A variant that fails scores 0.
import os, sys, json, argparse, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from runner import run_jobs, read_result
from check import check_result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--cmd', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--cap', type=float, default=60); ap.add_argument('--levels', default='12,24')
    ap.add_argument('--procs', type=int, default=3)
    a = ap.parse_args()
    assert a.cap <= 60 and a.procs <= 3
    levels = [int(x) for x in a.levels.split(',')]
    idx = json.load(open(os.path.join(HERE, 'pc', 'index.json')))['instances']
    os.makedirs(a.out, exist_ok=True); out = os.path.abspath(a.out)
    jobs = []
    for it in idx:
        if it['free'] not in levels: continue
        nm = it['file'][:-5]
        lp = os.path.join(out, nm + '.layer.json')
        shutil.copy(os.path.join(HERE, 'pc', it['file']), lp)
        jobs.append((nm, lp, os.path.join(out, nm + '.result.json'), os.path.join(out, nm + '.log')))
    res = run_jobs(jobs, a.cmd, a.cap, a.procs, pidfile=os.path.join(out, 'pids.txt'))
    ok_all = True; rows = []
    for nm, lp, op, _ in jobs:
        L = json.load(open(lp))
        R = read_result(op)
        verdict, msgs = check_result(L, 22, R, fixed=L['fixed_columns'])
        good = verdict in ('SAT1_VERIFIED', 'SAT_VERIFIED')
        required = L['free'] <= 24
        if required and not good: ok_all = False
        rows.append(dict(name=nm, verdict=verdict, required=required, messages=msgs, **res.get(nm, {})))
        print('%-28s %-16s req=%d cpu %.1f %s' % (nm, verdict, required, res.get(nm, {}).get('cpu_s', 0), '; '.join(msgs)[:100]))
    json.dump(dict(cmd=a.cmd, levels=levels, passed=ok_all, rows=rows), open(os.path.join(out, 'pc_summary.json'), 'w'), indent=1)
    print('POSITIVE_CONTROL', 'PASS' if ok_all else 'FAIL')


if __name__ == '__main__':
    main()
