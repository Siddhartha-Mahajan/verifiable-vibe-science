# Shared launcher: runs solver commands through memcap with a CPU cap, at most `procs` at once, and checks results.
import os, sys, json, time, shlex, subprocess, resource, signal
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
MEMCAP = os.environ.get('CONWAY99_MEMCAP', '')
PY = 'python3'


def launch(cmd_template, layer_path, out_path, cap, log_path, mem_gb=2):
    cmd = cmd_template.format(layer=layer_path, out=out_path, cap=cap)
    argv = ([MEMCAP, str(mem_gb), '--'] if MEMCAP and os.path.exists(MEMCAP) else []) + shlex.split(cmd)
    def pre():
        os.setsid()
        resource.setrlimit(resource.RLIMIT_CPU, (int(cap) + 10, int(cap) + 15))
    log = open(log_path, 'w')
    p = subprocess.Popen(argv, stdout=log, stderr=subprocess.STDOUT, preexec_fn=pre)
    return p, log


def run_jobs(jobs, cmd_template, cap, procs=3, mem_gb=2, pidfile=None):
    """jobs: list of (name, layer_path, out_path, log_path).  Returns {name: dict(cpu_s, wall_s, rc)}."""
    pending = list(jobs); running = {}; res = {}
    wall_cap = max(3 * cap, cap + 60)
    while pending or running:
        while pending and len(running) < procs:
            name, lp, op, logp = pending.pop(0)
            if os.path.exists(op): os.remove(op)
            p, log = launch(cmd_template, lp, op, cap, logp, mem_gb)
            running[p.pid] = (name, p, log, time.time())
            if pidfile: open(pidfile, 'a').write('%d %s\n' % (p.pid, name))
        try:
            pid, status, ru = os.wait4(-1, os.WNOHANG)
        except ChildProcessError:
            pid = 0
        if pid and pid in running:
            name, p, log, t0 = running.pop(pid)
            p.returncode = os.waitstatus_to_exitcode(status)
            log.close()
            res[name] = dict(cpu_s=round(ru.ru_utime + ru.ru_stime, 2), wall_s=round(time.time() - t0, 2), rc=p.returncode)
            continue
        now = time.time()
        for pid_, (name, p, log, t0) in list(running.items()):
            if now - t0 > wall_cap:
                try: os.killpg(pid_, signal.SIGKILL)
                except ProcessLookupError: pass
        time.sleep(0.05)
    return res


def read_result(path):
    try:
        return json.load(open(path))
    except Exception:
        return dict(status='UNKNOWN', error='no or unreadable result file')
