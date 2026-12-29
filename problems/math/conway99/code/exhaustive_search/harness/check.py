#!/usr/bin/env python3
# Reference checker (exact integers / Fractions only).  See code/exhaustive_search/README.md for formats.
#   check.py layer LAYER.json                      layer validity and invariants
#   check.py result LAYER.json RESULT.json [--fixed FIXED.json] [--loose]
# LAYER.json: {"k":14,"a":[..],"b":[..],"c":[..],"s":[..]} (extra keys ignored).  A bench name can be given as
# bench:<name> instead of a path.
import sys, os, json, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from layerlib import (params, layer_info, M_matrix, inner_adj, closure_adj, gram, Schur, column_universe,
                      is_psd_exact, det_mod_p, quad)

HERE = os.path.dirname(os.path.abspath(__file__))


def load_layer(p):
    if p.startswith('bench:'):
        nm = p[6:]
        for L in json.load(open(os.path.join(HERE, 'bench.json')))['layers']:
            if L['name'] == nm: return L
        raise SystemExit('no bench layer ' + nm)
    return json.load(open(p))


# ------------------------------------------------------------------ stage 1
def check_stage1(L, k, B, strict=True, fixed=None):
    n = k - 2
    msgs = []
    ncol = n * (n - 2) // 2
    if len(B) != ncol: return False, ['expected %d columns, got %d' % (ncol, len(B))]
    cols = []
    for c in B:
        c = sorted(int(x) for x in c)
        if len(c) != 6 or len(set(c)) != 6 or any(x < 0 or x >= 3 * n for x in c):
            return False, ['bad column %s' % c]
        if [sum(1 for x in c if x // n == g) for g in range(3)] != [2, 2, 2]:
            return False, ['column not 2 per branch %s' % c]
        cols.append(c)
    M = M_matrix(L, k)
    cnt = [[0] * (3 * n) for _ in range(3 * n)]
    for c in cols:
        for x in c:
            for y in c: cnt[x][y] += 1
    bad = [(u, v) for u in range(3 * n) for v in range(3 * n) if cnt[u][v] != M[u][v]]
    if bad: return False, ['B B^T != M at %d entries, e.g. %s' % (len(bad), bad[:3])]
    sets = [set(c) for c in cols]
    for i in range(len(sets)):
        for j in range(i + 1, len(sets)):
            if len(sets[i] & sets[j]) > 2: return False, ['columns %d,%d share > 2 rows' % (i, j)]
    if fixed is not None:
        have = set(tuple(c) for c in cols)
        miss = [f for f in fixed if tuple(sorted(f)) not in have]
        if miss: return False, ['%d fixed columns missing' % len(miss)]
    if strict:
        N = inner_adj(L)
        for c in cols:
            cs = set(c)
            for x in range(3 * n):
                t = len(N[x] & cs)
                if (x in cs and t > 1) or t > 2: return False, ['column %s breaks lambda/mu with inner %d' % (c, x)]
        P = params(k)
        Ac = closure_adj(L, k)
        for name in ('G', 'H'):
            S = Schur(Ac, P[name])
            if not S.psd: return False, ['%s_L not PSD: layer is dead (witness %s)' % (name, S.witness)]
            for c in cols:
                r = S.rho([3 + x for x in c])
                if r is None or r < 0: return False, ['column %s fails exact %s Schur test' % (c, name)]
        msgs.append('strict column tests passed')
    return True, msgs + ['stage-1 B valid']


# ------------------------------------------------------------------ full completion
def check_full(L, k, B, W):
    import numpy as np
    P = params(k)
    n = k - 2; v = P['v']
    Ac = closure_adj(L, k)
    m = len(Ac)
    if m + len(B) != v: return False, ['wrong vertex count']
    A = np.zeros((v, v), dtype=np.int64)
    A[:m, :m] = np.array(Ac, dtype=np.int64)
    for j, c in enumerate(B):
        for x in c: A[3 + x, m + j] = A[m + j, 3 + x] = 1
    for e in W:
        i, j = int(e[0]), int(e[1])
        if i == j: return False, ['loop in W']
        A[m + i, m + j] = A[m + j, m + i] = 1
    lhs = A @ A + A
    rhs = (k - 2) * np.eye(v, dtype=np.int64) + 2
    if not (A == A.T).all() or not (lhs == rhs).all():
        return False, ['not an srg(%d,%d,1,2): %d bad entries' % (v, k, int((lhs != rhs).sum()))]
    return True, ['FULL srg(%d,%d,1,2) VERIFIED' % (v, k)]


# ------------------------------------------------------------------ certificates
class Ctx:
    """Per-layer exact data for certificate checking (k = 14 universe)."""
    def __init__(self, L, k):
        self.L, self.k, self.n = L, k, k - 2
        self.P = params(k)
        self.M = M_matrix(L, k)
        self.N = inner_adj(L)
        self.Ac = closure_adj(L, k)
        self.univ, self.SG, self.SH = column_universe(L, k)
        self.uidx = {tuple(c): i for i, c in enumerate(self.univ)}
        self.bypair = {}
        for i, c in enumerate(self.univ):
            for g in range(3): self.bypair.setdefault((c[2 * g], c[2 * g + 1]), []).append(i)
        self.qcache = {}
        self.rho = {}

    def qvec(self, S, ci):
        key = (id(S), ci)
        if key not in self.qcache:
            al, be, ga = S.coef
            col = [S.pos[3 + x] for x in self.univ[ci] if 3 + x in S.pos]
            q = [ga * S.w[r] + be * sum(S.Qi[r][p] for p in col) for r in range(len(S.piv))]
            self.qcache[key] = (q, sum(q))
        return self.qcache[key]

    def form(self, S, c1, c2):
        al, be, ga = S.coef
        q, sq = self.qvec(S, c2)
        return ga * sq + be * sum(q[S.pos[3 + x]] for x in self.univ[c1] if 3 + x in S.pos)

    def rhoD(self, S, ci):
        key = (id(S), ci)
        if key not in self.rho:
            al, be, ga = S.coef
            self.rho[key] = (al + ga) * S.D - self.form(S, ci, ci)
        return self.rho[key]

    def pair_ok(self, ci, cj, e):
        """exact 2-vertex test for outer vertices with universe columns ci, cj and adjacency e."""
        sh = len(set(self.univ[ci]) & set(self.univ[cj]))
        if sh > 2 or (e == 1 and sh > 1): return False
        for S in (self.SG, self.SH):
            al, be, ga = S.coef
            tD = (be * e + ga) * S.D - self.form(S, ci, cj)
            if tD * tD > self.rhoD(S, ci) * self.rhoD(S, cj): return False
        return True


class State:
    def __init__(self, ctx):
        self.ctx = ctx; self.cols = []; self.adj = {}; self.cnt = {}; self.within = set()

    def copy(self):
        s = State(self.ctx); s.cols = self.cols[:]; s.adj = dict(self.adj); s.cnt = dict(self.cnt); s.within = set(self.within)
        return s

    def conflict(self, ci):
        ctx = self.ctx; c = ctx.univ[ci]; n = ctx.n
        for g in range(3):
            if (c[2 * g], c[2 * g + 1]) in self.within: return True
        for x, y in itertools.combinations(c, 2):
            if x // n != y // n and self.cnt.get((x, y), 0) + 1 > ctx.M[x][y]: return True
        cs = set(c)
        return any(len(cs & set(ctx.univ[cj])) > 2 for cj in self.cols)

    def add(self, ci):
        """returns new state with forced adjacencies, or None if auto-killed."""
        if ci in self.cols or self.conflict(ci): return None
        ctx = self.ctx
        forced = {}
        for i, cj in enumerate(self.cols):
            o = [e for e in (0, 1) if ctx.pair_ok(cj, ci, e)]
            if not o: return None
            if len(o) == 1: forced[i] = o[0]
        s = self.copy(); j = len(s.cols); s.cols.append(ci)
        c = ctx.univ[ci]; n = ctx.n
        for g in range(3): s.within.add((c[2 * g], c[2 * g + 1]))
        for x, y in itertools.combinations(c, 2):
            if x // n != y // n: s.cnt[(x, y)] = s.cnt.get((x, y), 0) + 1
        for i, e in forced.items(): s.adj[(i, j)] = e
        return s

    def decided(self, i, j):
        return (min(i, j), max(i, j)) in self.adj

    def comb_violation(self):
        """lambda / mu / degree violations among decided adjacencies (inner + decided outer)."""
        ctx = self.ctx; m = len(self.cols)
        nb = [set() for _ in range(m)]
        for (i, j), e in self.adj.items():
            if e: nb[i].add(j); nb[j].add(i)
        if any(len(x) > 8 for x in nb): return 'outer degree > 8'
        sets = [set(ctx.univ[c]) for c in self.cols]
        for i in range(m):           # inner x versus outer y_i: common neighbours <= 1 if adjacent, <= 2 if not
            for x in range(3 * ctx.n):
                common = len(ctx.N[x] & sets[i]) + sum(1 for j in nb[i] if x in sets[j])
                if common > (1 if x in sets[i] else 2): return 'lambda/mu violated at inner %d, outer %d' % (x, i)
        for i in range(m):
            for j in range(i + 1, m):
                if not self.decided(i, j): continue
                e = self.adj[(i, j)]
                common = len(sets[i] & sets[j]) + len(nb[i] & nb[j])
                if common > (1 if e else 2): return 'lambda/mu violated at outer %d,%d' % (i, j)
        return None


def vkey_index(st, key):
    if key[0] == 'L': return ('L', int(key[1:]))
    return ('O', int(key[1:]))


def gram_entry(st, X, a, b):
    """entry of X (coef tuple) for two vertices of L + chosen outer, adjacency must be decided."""
    ctx = st.ctx; al, be, ga = X
    if a == b: return al + ga
    (ta, ia), (tb, ib) = a, b
    if ta == 'L' and tb == 'L': adj = ctx.Ac[ia][ib]
    elif ta == 'O' and tb == 'O':
        kk = (min(ia, ib), max(ia, ib))
        if kk not in st.adj: raise ValueError('undecided adjacency in leaf support')
        adj = st.adj[kk]
    else:
        li, oi = (ia, ib) if ta == 'L' else (ib, ia)
        adj = int(li >= 3 and (li - 3) in ctx.univ[st.cols[oi]])
    return be * adj + ga


def check_leaf(st, node):
    ctx = st.ctx
    kind = node['leaf']
    if kind == 'comb':
        return st.comb_violation() is not None
    if kind in ('psd', 'rank'):
        try:
            return _check_psd_rank(st, node, kind)
        except (ValueError, KeyError, IndexError):
            return False
    if kind == 'farkas':
        return check_farkas(ctx, node['y'], st)
    return False


def _check_psd_rank(st, node, kind):
    ctx = st.ctx
    if True:
        X = ctx.P['G'] if node['X'] == 'G' else ctx.P['H']
        if kind == 'psd':
            items = [(vkey_index(st, kk), int(vv)) for kk, vv in node['b'].items() if int(vv) != 0]
            tot = 0
            for (a, x) in items:
                for (b, y) in items: tot += x * y * gram_entry(st, X, a, b)
            return tot < 0
        verts = [vkey_index(st, kk) for kk in node['verts']]
        need = (ctx.P['rankG'] if node['X'] == 'G' else ctx.P['rankH']) + 1
        if len(set(verts)) != need: return False
        Mx = [[gram_entry(st, X, a, b) for b in verts] for a in verts]
        return det_mod_p(Mx) != 0


def check_tree(ctx, root, limit=10 ** 7):
    stats = dict(nodes=0, auto=0, leaves=0)
    stack = [(State(ctx), root)]
    while stack:
        st, node = stack.pop()
        stats['nodes'] += 1
        if stats['nodes'] > limit: return False, 'tree too large', stats
        if node is None or node == 'auto':
            stats['auto'] += 1
            if st is None: continue
            return False, 'auto leaf on a live state', stats
        if 'leaf' in node:
            stats['leaves'] += 1
            if not check_leaf(st, node): return False, 'leaf failed: %s' % node.get('leaf'), stats
            continue
        if node.get('split') == 'pair':
            u, v = sorted(int(x) for x in node['item'])
            if (u, v) in st.within: return False, 'split on covered pair', stats
            if (u, v) not in ctx.bypair and not (u // ctx.n == v // ctx.n and v not in ctx.N[u]):
                return False, 'split item is not a within-branch non-mate pair', stats
            sub = node.get('sub', {})
            for ci in ctx.bypair.get((u, v), []):
                key = ','.join(map(str, ctx.univ[ci]))
                ns = st.add(ci)
                if key in sub:
                    if ns is None: stats['auto'] += 1; continue
                    stack.append((ns, sub[key]))
                else:
                    if ns is not None: return False, 'child %s not killed automatically' % key, stats
                    stats['auto'] += 1
            continue
        if node.get('split') == 'adj':
            i, j = sorted((int(node['i']), int(node['j'])))
            if j >= len(st.cols): return False, 'adj split on unknown vertex', stats
            for e in (0, 1):
                child = node['sub'][e]
                if st.decided(i, j):
                    if st.adj[(i, j)] != e: continue
                    ns = st
                else:
                    if not ctx.pair_ok(st.cols[i], st.cols[j], e): ns = None
                    else:
                        ns = st.copy(); ns.adj[(i, j)] = e
                if ns is None:
                    stats['auto'] += 1; continue
                if child is None or child == 'auto':
                    return False, 'adj child not killed automatically', stats
                stack.append((ns, child))
            continue
        return False, 'unknown node', stats
    return True, 'tree ok', stats


def check_farkas(ctx, y, st=None):
    """y: {"p:u,v": int} multipliers for the equations  sum_{c contains u and v} x_c = M_uv - (covered by chosen
    columns)  over inner pairs u <= v (u == v: vertex degree row, M_uu = k-4), with 0 <= x_c <= 1 for every universe
    column not chosen and not in conflict with the chosen ones.  Infeasible if y.m < sum_c min(0, y.a_c)."""
    yy = {}
    for kk, vv in y.items():
        u, v = sorted(int(t) for t in kk.split(':')[1].split(','))
        yy[(u, v)] = yy.get((u, v), 0) + int(vv)
    chosen = [ctx.univ[c] for c in st.cols] if st is not None else []
    rhs = 0
    for (u, v), w in yy.items():
        cov = sum(1 for c in chosen if u in c and v in c)
        rhs += w * (ctx.M[u][v] - cov)
    tot = 0
    for ci, c in enumerate(ctx.univ):
        if st is not None and (ci in st.cols or st.conflict(ci)): continue
        s = 0
        for t1 in range(6):
            for t2 in range(t1, 6):
                s += yy.get((c[t1], c[t2]), 0)
        if s < 0: tot += s
    return rhs < tot


def check_unsat_cert(L, k, cert):
    t = cert.get('type')
    P = params(k)
    if t == 'layer_psd':
        Ac = closure_adj(L, k)
        X = gram(Ac, P[cert['X']])
        b = [int(x) for x in cert['b']]
        return quad(X, b) < 0, 'layer_psd'
    if k != 14: return False, 'universe-based certificates only for k=14'
    ctx = Ctx(L, k)
    if t == 'count':
        u, v = sorted(int(x) for x in cert['pair'])
        have = sum(1 for c in ctx.univ if u in c and v in c)
        return have < ctx.M[u][v], 'count %d < %d' % (have, ctx.M[u][v])
    if t == 'farkas':
        return check_farkas(ctx, cert['y']), 'farkas'
    if t == 'tree':
        ok, msg, stats = check_tree(ctx, cert['root'])
        return ok, '%s %s' % (msg, stats)
    return False, 'unknown certificate type'


def check_result(L, k, R, fixed=None, strict=True):
    st = R.get('status', 'UNKNOWN')
    if st in ('SAT1', 'SAT'):
        ok, msgs = check_stage1(L, k, R['B'], strict=strict, fixed=fixed)
        if not ok: return 'INVALID', msgs
        if st == 'SAT':
            ok2, m2 = check_full(L, k, R['B'], R.get('W', []))
            return ('SAT_VERIFIED' if ok2 else 'INVALID'), msgs + m2
        return 'SAT1_VERIFIED', msgs
    if st in ('UNSAT', 'UNSAT1'):
        cert = R.get('certificate')
        if not cert: return st + '_UNVERIFIED', ['no certificate']
        ok, msg = check_unsat_cert(L, k, cert)
        return (st + '_VERIFIED' if ok else st + '_CERT_INVALID'), [msg]
    return 'UNKNOWN', []


def main():
    if len(sys.argv) < 3: raise SystemExit(__doc__ if __doc__ else 'usage: see code/exhaustive_search/README.md')
    mode = sys.argv[1]
    L = load_layer(sys.argv[2]); k = int(L.get('k', 14))
    if mode == 'layer':
        print(json.dumps(layer_info(L, k)))
        return
    R = json.load(open(sys.argv[3]))
    fixed = L.get('fixed_columns')
    if '--fixed' in sys.argv:
        fixed = json.load(open(sys.argv[sys.argv.index('--fixed') + 1]))['fixed_columns']
    verdict, msgs = check_result(L, k, R, fixed=fixed, strict='--loose' not in sys.argv)
    print(json.dumps(dict(verdict=verdict, messages=msgs)))
    if verdict == 'SAT_VERIFIED' and k == 14:
        open(os.path.join(os.path.dirname(HERE), 'STOP'), 'w').write('FULL COMPLETION FOUND: %s\n' % sys.argv[3])


if __name__ == '__main__':
    main()
