#!/usr/bin/env python3
"""Frozen verifier for the Conway 99 autoresearch loop (metric version 1).

Usage (always the project venv, isolated mode):
  PY=python3
  $PY -I verify.py check  FILE                              # metrics as JSON; saves nothing
  $PY -I verify.py submit FILE --sprint N [--note TEXT]     # verify and archive (N integer)
  $PY -I verify.py board  [--top K]                         # leaderboard and Pareto front
  $PY -I verify.py audit                                    # recompute every archived graph
  $PY -I verify.py selftest                                 # regression tests

Input: edge list, one edge "i j" per line (commas/braces allowed, '#' comments).
Vertices must be exactly 0..98 or exactly 1..99 (every vertex must occur).
Loops, duplicate edges, malformed lines and more than 5000 edges are rejected.

Definitions (exact integers; e_ij = C_ij - target_ij over the 4851 pairs i<j, C = A^2,
target 1 if adjacent else 2; d_i = deg_i - 14):
  CAISc = #(d_i = 0) + #(adjacent pairs with e=0) + #(non-adjacent pairs with e=0)   (max 4950)
  B     = 4950 - CAISc
  L1    = sum |e_ij| + sum |d_i|                 (Bouchet)
  L2SQ  = sum e_ij^2 + sum d_i^2
          For 14-regular graphs 2*L2SQ = ||A^2 + A - 12I - 2J||_F^2
          = sum over the 98 eigenvalues t orthogonal to 1 of ((t-3)(t+4))^2 (checked here).
  SCORE = B + L1 + L2SQ   (per pair: 0, 3, 7, 13, 21 for |e| = 0..4; convex). See METRICS.md.
VALID (leaderboard-eligible) iff simple, 99 vertices, 14-regular.
Duplicates are detected exactly with nauty canonical labelling (pynauty).
"""
import sys, os, re, json, hashlib, fcntl, time, argparse
import numpy as np

METRIC_VERSION = 1
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARCH = os.path.join(ROOT, "graphs")
GDIR = os.path.join(ARCH, "pareto")
BOARD = os.path.join(ARCH, "leaderboard.tsv")
N, K, MAXE = 99, 14, 5000
DIG = re.compile(r"[0-9]+")


def score_of(B, L1, L2):
    return B + L1 + L2


class Bad(Exception):
    pass


def parse(path):
    if not path or not os.path.isfile(path):
        raise Bad(f"no such file: {path}")
    try:
        lines = open(path, encoding="utf-8").read().splitlines()
    except (UnicodeDecodeError, OSError) as ex:
        raise Bad(f"cannot read {path}: {ex}")
    edges = []
    for ln, line in enumerate(lines, 1):
        s = line.split("#", 1)[0].replace(",", " ").replace("{", " ").replace("}", " ").strip()
        if not s:
            continue
        p = s.split()
        if len(p) != 2 or not all(DIG.fullmatch(x) for x in p):
            raise Bad(f"line {ln}: expected two non-negative integers, got {line.strip()[:60]!r}")
        a, b = int(p[0]), int(p[1])
        if a == b:
            raise Bad(f"line {ln}: loop {a}")
        edges.append((a, b))
        if len(edges) > MAXE:
            raise Bad("too many edges")
    if not edges:
        raise Bad("no edges")
    vs = {v for e in edges for v in e}
    if vs == set(range(N)):
        off = 0
    elif vs == set(range(1, N + 1)):
        off = 1
    else:
        raise Bad(f"vertex set must be exactly 0..98 or 1..99; got {len(vs)} vertices, min {min(vs)}, max {max(vs)}")
    seen = set()
    A = np.zeros((N, N), dtype=np.int64)
    for a, b in edges:
        a, b = a - off, b - off
        key = (min(a, b), max(a, b))
        if key in seen:
            raise Bad(f"duplicate edge {key}")
        seen.add(key)
        A[a, b] = A[b, a] = 1
    return A


def metrics(A):
    A = np.asarray(A, dtype=np.int64)
    assert A.shape == (N, N) and (A == A.T).all() and (np.diag(A) == 0).all() and set(np.unique(A)) <= {0, 1}
    deg = A.sum(1)
    C = A @ A
    iu = np.triu_indices(N, 1)
    adj = A[iu] == 1
    e = C[iu] - np.where(adj, 1, 2)
    dd = deg - K
    deg_ok = int((dd == 0).sum())
    caisc = deg_ok + int(((e == 0) & adj).sum()) + int(((e == 0) & ~adj).sum())
    B = 4950 - caisc
    L1 = int(np.abs(e).sum() + np.abs(dd).sum())
    L2 = int((e * e).sum() + (dd * dd).sum())
    valid = bool(deg_ok == N)
    m = dict(metric_version=METRIC_VERSION, valid=valid, edges=int(A.sum() // 2), deg_ok=deg_ok,
             lam_ok=int(((e == 0) & adj).sum()), mu_ok=int(((e == 0) & ~adj).sum()),
             CAISc=caisc, B=B, L1=L1, L2SQ=L2, SCORE=score_of(B, L1, L2),
             max_abs_err=int(np.abs(e).max()))
    if valid:
        Mx = C + A - 12 * np.eye(N, dtype=np.int64) - 2 * np.ones((N, N), dtype=np.int64)
        fro = int((Mx * Mx).sum())
        if fro != 2 * L2:
            raise AssertionError(f"spectral identity failed: {fro} != 2*{L2}")
        m["fro_check"] = "ok"
    ev = np.linalg.eigvalsh(A.astype(float))
    m["eig_gt3"] = int((ev > 3 + 1e-7).sum())   # report only; not part of SCORE
    m["triangles"] = int(np.trace(C @ A) // 6)
    pn = 0
    for v in range(N):
        nb = np.nonzero(A[v])[0]
        if len(nb) == K and (A[np.ix_(nb, nb)].sum(1) == 1).all():
            pn += 1
    m["perfect_nbhd"] = pn
    return m


def metrics_pure(A):
    """Independent pure-Python recomputation of B, L1, L2SQ (used by selftest/audit)."""
    nb = [set(j for j in range(N) if A[i][j]) for i in range(N)]
    caisc = sum(1 for i in range(N) if len(nb[i]) == K)
    L1 = sum(abs(len(nb[i]) - K) for i in range(N))
    L2 = sum((len(nb[i]) - K) ** 2 for i in range(N))
    for i in range(N):
        for j in range(i + 1, N):
            t = 1 if j in nb[i] else 2
            d = len(nb[i] & nb[j]) - t
            caisc += d == 0
            L1 += abs(d)
            L2 += d * d
    return dict(B=4950 - caisc, L1=L1, L2SQ=L2)


def canon_edges(A):
    iu = np.triu_indices(N, 1)
    idx = np.nonzero(np.asarray(A)[iu])[0]
    return [(int(iu[0][k]), int(iu[1][k])) for k in idx]


def label_hash(A):
    return hashlib.sha256("\n".join(f"{a} {b}" for a, b in canon_edges(A)).encode()).hexdigest()


def iso_hash(A):
    """Exact isomorphism class key: sha256 of the nauty canonical certificate."""
    import pynauty
    adj = {v: [int(u) for u in np.nonzero(np.asarray(A)[v])[0] if u > v] for v in range(N)}
    g = pynauty.Graph(N, directed=False, adjacency_dict=adj)
    return hashlib.sha256(pynauty.certificate(g)).hexdigest()


HDR = ["time", "metric_version", "sprint", "SCORE", "CAISc", "B", "L1", "L2SQ", "eig_gt3", "triangles",
       "perfect_nbhd", "iso_hash", "file", "note"]


def clean(s):
    return re.sub(r"[\t\r\n]+", " ", str(s))[:300]


def atomic_write(path, text):
    tmp = path + ".tmp"
    with open(tmp, "w") as fh:
        fh.write(text)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, path)


def read_board():
    if not os.path.exists(BOARD):
        return []
    rows = []
    for line in open(BOARD).read().splitlines()[1:]:
        r = line.split("\t")
        if len(r) == len(HDR) and all(DIG.fullmatch(x) for x in r[3:11]):
            rows.append(dict(zip(HDR, r)))
    return rows


def submit(path, sprint, note):
    A = parse(path)
    m = metrics(A)
    if not m["valid"]:
        print(json.dumps(dict(m, archived=False, reason="not 14-regular")))
        return 2
    os.makedirs(GDIR, exist_ok=True)
    ih, lh = iso_hash(A), label_hash(A)
    name = f"S{m['SCORE']:06d}_C{m['CAISc']}_L1{m['L1']}_L2{m['L2SQ']}_{ih[:12]}.edges"
    out = os.path.join(GDIR, name)
    with open(os.path.join(ARCH, ".lock"), "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        if any(r["iso_hash"] == ih for r in read_board()):
            print(json.dumps(dict(m, archived=False, reason="isomorphic graph already archived", iso_hash=ih)))
            return 0
        body = f"# conway99 autoresearch sprint {sprint}; label sha256 {lh}; iso {ih}\n" + \
               "".join(f"{a} {b}\n" for a, b in canon_edges(A))
        atomic_write(out, body)
        atomic_write(out[:-6] + ".json", json.dumps(dict(m, iso_hash=ih, label_sha256=lh, sprint=sprint,
                                                         note=clean(note), source=os.path.abspath(path)), indent=1))
        row = [time.strftime("%Y-%m-%dT%H:%M:%S"), str(METRIC_VERSION), str(sprint), str(m["SCORE"]), str(m["CAISc"]),
               str(m["B"]), str(m["L1"]), str(m["L2SQ"]), str(m["eig_gt3"]), str(m["triangles"]),
               str(m["perfect_nbhd"]), ih, name, clean(note)]
        new = not os.path.exists(BOARD)
        with open(BOARD, "a") as fh:
            if new:
                fh.write("\t".join(HDR) + "\n")
            fh.write("\t".join(row) + "\n")
            fh.flush()
            os.fsync(fh.fileno())
    print(json.dumps(dict(m, archived=True, file=out, iso_hash=ih)))
    return 0


def board(top):
    rows = read_board()
    if not rows:
        print("empty")
        return
    for r in rows:  # always recompute SCORE from the columns
        r["S"] = score_of(int(r["B"]), int(r["L1"]), int(r["L2SQ"]))
    print("== by SCORE = B + L1 + L2SQ (lower is better; 0 = srg(99,14,1,2))")
    for r in sorted(rows, key=lambda r: (r["S"], int(r["L2SQ"])))[:top]:
        print(f"  SCORE {r['S']:5d}  CAISc {r['CAISc']}  L1 {r['L1']}  L2SQ {r['L2SQ']}  eig>3 {r['eig_gt3']}  "
              f"tri {r['triangles']}  pn {r['perfect_nbhd']}  sprint {r['sprint']}  {r['file']}")
    pts = [(int(r["B"]), int(r["L1"]), int(r["L2SQ"]), r) for r in rows]
    front = [p for p in pts if not any(q[0] <= p[0] and q[1] <= p[1] and q[2] <= p[2] and q[:3] != p[:3] for q in pts)]
    print("== Pareto front on (B, L1, L2SQ)")
    for p in sorted(front, key=lambda p: p[2]):
        print(f"  B {p[0]}  L1 {p[1]}  L2SQ {p[2]}  SCORE {p[3]['S']}  {p[3]['file']}")
    print("== best by single metric")
    for k in ("CAISc",):
        r = max(rows, key=lambda r: int(r[k]))
        print(f"  max {k}: {r[k]}  {r['file']}")
    for k in ("L1", "L2SQ"):
        r = min(rows, key=lambda r: int(r[k]))
        print(f"  min {k}: {r[k]}  {r['file']}")


def audit():
    rows = read_board()
    bad = 0
    for r in rows:
        p = os.path.join(GDIR, r["file"])
        try:
            A = parse(p)
            m = metrics(A)
            ok = (m["valid"] and str(m["B"]) == r["B"] and str(m["L1"]) == r["L1"] and str(m["L2SQ"]) == r["L2SQ"]
                  and str(m["CAISc"]) == r["CAISc"] and iso_hash(A) == r["iso_hash"])
        except Bad as ex:
            ok = False
        bad += not ok
        if not ok:
            print("MISMATCH", r["file"])
    files = {f for f in os.listdir(GDIR) if f.endswith(".edges")} if os.path.isdir(GDIR) else set()
    orphans = files - {r["file"] for r in rows}
    for f in sorted(orphans):
        print("ORPHAN (file without board row)", f)
    print(f"AUDIT {len(rows)} rows, {bad} mismatches, {len(orphans)} orphans:", "OK" if not bad and not orphans else "FAILED")
    return 0 if not bad and not orphans else 1


REF = {  # metrics verified against bundled reference graphs
    os.path.join(ROOT, "graphs/pareto/S004103_C3839_L11298_L21694_2f38a0b8c8e6.edges"): dict(CAISc=3839, B=1111, L1=1298, L2SQ=1694, SCORE=4103, triangles=242),
    os.path.join(ROOT, "graphs/pareto/S004836_C4134_L11368_L22652_c1920db3fd02.edges"): dict(CAISc=4134, B=816, L1=1368, L2SQ=2652, SCORE=4836, triangles=323),
    os.path.join(ROOT, "graphs/baselines/public_3811_doguqann.edges"): dict(CAISc=3811, B=1139, L1=1634, L2SQ=2840, SCORE=5613, triangles=385),
}


def circulant(S):
    A = np.zeros((N, N), dtype=np.int64)
    for i in range(N):
        for s in S:
            A[i, (i + s) % N] = A[(i + s) % N, i] = 1
    return A


def selftest():
    import tempfile
    ok = True

    def rep(flag, msg):
        nonlocal ok
        ok &= bool(flag)
        print("PASS" if flag else "FAIL", msg)

    for p, want in REF.items():
        A = parse(p)
        m = metrics(A)
        got = {k: m[k] for k in want}
        rep(got == want and m["valid"], f"{os.path.basename(p)} {got}")
        pp = metrics_pure(A.tolist())
        rep(pp == {k: m[k] for k in ("B", "L1", "L2SQ")}, f"pure-Python recomputation {pp}")
    A = parse(list(REF)[0])
    rng = np.random.default_rng(0)
    done = 0
    while done < 20:
        E = canon_edges(A)
        (a, b), (c, d) = [E[i] for i in rng.choice(len(E), 2, replace=False)]
        if len({a, b, c, d}) == 4 and not A[a, c] and not A[b, d]:
            A[a, b] = A[b, a] = A[c, d] = A[d, c] = 0
            A[a, c] = A[c, a] = A[b, d] = A[d, b] = 1
            done += 1
    m = metrics(A)
    rep(m["valid"] and m.get("fro_check") == "ok" and metrics_pure(A.tolist()) == {k: m[k] for k in ("B", "L1", "L2SQ")},
        "20 accepted 2-switches: regular, identity holds, pure-Python agrees")
    # non-regular graph is scored but not valid
    A2 = parse(list(REF)[0])
    E = canon_edges(A2)
    a, b = E[0]
    A2[a, b] = A2[b, a] = 0
    rep(not metrics(A2)["valid"], "non-regular graph marked invalid")
    # exact iso hash: relabelling equal, the reviewer's WL-collision circulant pair different
    A3 = parse(list(REF)[0])
    perm = rng.permutation(N)
    rep(iso_hash(A3) == iso_hash(A3[np.ix_(perm, perm)]), "iso_hash invariant under relabelling")
    c1, c2 = circulant([1, 2, 3, 4, 5, 6, 7]), circulant([1, 2, 3, 4, 5, 6, 8])
    rep(iso_hash(c1) != iso_hash(c2), "iso_hash separates two different 14-regular circulants")
    bads = {"loop": "0 0\n", "dup": "".join(f"{i} {(i+1)%99}\n" for i in range(99)) + "0 1\n",
            "range": "0 1\n1 100\n", "text": "0 x\n", "neg": "--5 3\n", "unicode": "0 \u00b2\n"}
    for name, txt in bads.items():
        with tempfile.NamedTemporaryFile("w", suffix=".edges", delete=False, encoding="utf-8") as fh:
            fh.write(txt)
        try:
            parse(fh.name)
            rep(False, f"reject {name}")
        except Bad as ex:
            rep(True, f"reject {name} - {ex}")
        os.unlink(fh.name)
    try:
        parse("/nonexistent/x.edges")
        rep(False, "reject missing file")
    except Bad:
        rep(True, "reject missing file")
    print("SELFTEST", "OK" if ok else "FAILED")
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["check", "submit", "board", "audit", "selftest"])
    ap.add_argument("file", nargs="?")
    ap.add_argument("--sprint", type=int, default=0)
    ap.add_argument("--note", default="")
    ap.add_argument("--top", type=int, default=15)
    a = ap.parse_args()
    try:
        if a.cmd == "check":
            print(json.dumps(metrics(parse(a.file))))
        elif a.cmd == "submit":
            return submit(a.file, a.sprint, a.note)
        elif a.cmd == "board":
            board(a.top)
        elif a.cmd == "audit":
            return audit()
        else:
            return selftest()
    except Bad as ex:
        print(json.dumps(dict(error=str(ex))))
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())
