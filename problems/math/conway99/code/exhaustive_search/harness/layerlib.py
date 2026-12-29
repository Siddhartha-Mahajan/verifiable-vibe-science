# Exact layer library for srg(v,k,1,2) inner layers (reference code for check.py; integers and Fractions only).
# Layer (a,b,c,s): a, b, c fixed-point-free involutions on n = k-2 indices, s a permutation.
# Inner vertex ids 0..3n-1: branch A = i, B = n+i, C = 2n+i.  Edges: a_i a_a(i), b_i b_b(i), c_i c_c(i),
# a_i b_i, a_i c_i, b_i c_s(i).  Closure L = T + N(T): roots 0,1,2 then inner u at 3+u.
# Gram matrices (integer multiples of the two eigenprojections of a hypothetical srg):
#   G = v(rI - A) + (k-r)J  (scaled by gcd), rank must be m_s;  H = v(A - sI) - (k-s)J (scaled), rank m_r.
#   k=14: G = 27I - 9A + J (rank 44), H = 44I + 11A - 2J (rank 54).
from fractions import Fraction
from math import gcd, isqrt
import itertools


def params(k):
    v = 1 + k + k * (k - 2) // 2
    d = 1 + 4 * (k - 2)
    sq = isqrt(d)
    assert sq * sq == d, 'no integral eigenvalues'
    r, s = (-1 + sq) // 2, (-1 - sq) // 2
    # multiplicities: f + g = v - 1, k + f r + g s = 0
    g_ = (k + r * (v - 1)) // (r - s)
    f_ = v - 1 - g_
    assert k + f_ * r + g_ * s == 0
    def scaled(alpha, beta, gamma):
        h = gcd(gcd(abs(alpha), abs(beta)), abs(gamma))
        return alpha // h, beta // h, gamma // h
    G = scaled(v * r, -v, k - r)          # alpha I + beta A + gamma J
    H = scaled(-v * s, v, -(k - s))
    return dict(v=v, k=k, n=k - 2, r=r, s=s, rankG=g_, rankH=f_, G=G, H=H)


def check_perms(L, n):
    a, b, c, s = L['a'], L['b'], L['c'], L['s']
    for p in (a, b, c):
        if sorted(p) != list(range(n)): return 'not a permutation'
        if any(p[i] == i or p[p[i]] != i for i in range(n)): return 'not a fixed-point-free involution'
    if sorted(s) != list(range(n)): return 's not a permutation'
    return None


def inner_adj(L):
    a, b, c, s = L['a'], L['b'], L['c'], L['s']
    n = len(a)
    N = [set() for _ in range(3 * n)]
    def e(x, y):
        N[x].add(y); N[y].add(x)
    for i in range(n):
        e(i, a[i]); e(n + i, n + b[i]); e(2 * n + i, 2 * n + c[i])
        e(i, n + i); e(i, 2 * n + i); e(n + i, 2 * n + s[i])
    return N


def branch(u, n):
    return u // n


def M_matrix(L, k):
    n = k - 2
    N = inner_adj(L)
    m = 3 * n
    M = [[0] * m for _ in range(m)]
    for u in range(m):
        for v in range(m):
            if u == v:
                M[u][v] = k - 4
            else:
                M[u][v] = 2 - (v in N[u]) - len(N[u] & N[v]) - (branch(u, n) == branch(v, n))
    return M


def closure_adj(L, k):
    n = k - 2
    N = inner_adj(L)
    m = 3 + 3 * n
    A = [[0] * m for _ in range(m)]
    for g in range(3):
        for h in range(3):
            if g != h: A[g][h] = 1
        for i in range(n):
            u = 3 + g * n + i
            A[g][u] = A[u][g] = 1
    for u in range(3 * n):
        for w in N[u]:
            A[3 + u][3 + w] = 1
    return A


def layer_info(L, k):
    n = k - 2
    err = check_perms(L, n)
    if err: return dict(valid=False, reason=err)
    M = M_matrix(L, k)
    m = 3 * n
    neg = [(u, v) for u in range(m) for v in range(u + 1, m) if M[u][v] < 0]
    a, b, c, s = L['a'], L['b'], L['c'], L['s']
    q = sum(1 for i in range(n) if s[i] == i)
    # components of <a,b,c,s> on indices = components of S
    par = list(range(n))
    def f(x):
        while par[x] != x:
            par[x] = par[par[x]]; x = par[x]
        return x
    for p in (a, b, c, s):
        for i in range(n): par[f(i)] = f(p[i])
    comps = {}
    for i in range(n): comps.setdefault(f(i), []).append(i)
    comps = sorted(comps.values())
    d = sum(1 for C in comps if len(C) == 2 and a[C[0]] == b[C[0]] == c[C[0]] == C[1] and s[C[0]] == C[0] and s[C[1]] == C[1])
    # deleted rook graph patterns (flags only; rests on the norm-14 lemma)
    tips = [i for i in range(n) if s[i] == i and sum([a[i] == b[i], a[i] == c[i], s[b[i]] == c[i]]) == 2]
    fix = [i for i in range(n) if s[i] == i]
    doubles = [(i, j) for i in fix for j in fix if i < j and sum([a[i] == j, b[i] == j, c[i] == j]) == 2]
    return dict(valid=not neg, reason=('quota violated at %s' % (neg[:3],)) if neg else 'ok', n=n, q=q, d=d,
                comp_sizes=[3 * len(C) for C in comps], rook_tips=tips, rook_doubles=doubles)


# ---------------------------------------------------------------- exact linear algebra
def exact_rank_pivots(X):
    """Gaussian elimination over Q. Returns (rank, pivot column list, kernel basis as integer vectors)."""
    m = len(X); ncol = len(X[0])
    R = [[Fraction(x) for x in row] for row in X]
    piv = []; r = 0
    for c in range(ncol):
        p = next((i for i in range(r, m) if R[i][c] != 0), None)
        if p is None: continue
        R[r], R[p] = R[p], R[r]
        inv = 1 / R[r][c]
        R[r] = [x * inv for x in R[r]]
        for i in range(m):
            if i != r and R[i][c] != 0:
                f_ = R[i][c]
                R[i] = [x - f_ * y for x, y in zip(R[i], R[r])]
        piv.append(c); r += 1
        if r == m: break
    free = [c for c in range(ncol) if c not in piv]
    ker = []
    for fc in free:
        z = [Fraction(0)] * ncol; z[fc] = Fraction(1)
        for i, pc in enumerate(piv): z[pc] = -R[i][fc]
        den = 1
        for x in z: den = den * x.denominator // gcd(den, x.denominator)
        ker.append([int(x * den) for x in z])
    return r, piv, ker


def exact_inverse(X):
    m = len(X)
    R = [[Fraction(x) for x in row] + [Fraction(int(i == j)) for j in range(m)] for i, row in enumerate(X)]
    for c in range(m):
        p = next(i for i in range(c, m) if R[i][c] != 0)
        R[c], R[p] = R[p], R[c]
        inv = 1 / R[c][c]
        R[c] = [x * inv for x in R[c]]
        for i in range(m):
            if i != c and R[i][c] != 0:
                f_ = R[i][c]
                R[i] = [x - f_ * y for x, y in zip(R[i], R[c])]
    return [row[m:] for row in R]


def is_psd_exact(X):
    """Exact PSD test by symmetric Gaussian elimination (LDL^T with zero-pivot handling). Returns (bool, witness or None).
    Witness: integer vector b with b^T X b < 0."""
    m = len(X)
    R = [[Fraction(x) for x in row] for row in X]
    # track transform: we eliminate in order; keep basis vectors to build a witness
    E = [[Fraction(int(i == j)) for j in range(m)] for i in range(m)]  # rows of E: current combination for each index
    alive = list(range(m))
    for c in range(m):
        d = R[c][c]
        if d < 0:
            return False, _intvec(E[c])
        if d == 0:
            for j in range(c + 1, m):
                if R[c][j] != 0:
                    # 2x2 [[0, x],[x, y]] is indefinite: witness e_c * t + e_j with t chosen
                    x = R[c][j]; y = R[j][j]
                    # (t e_c + e_j)^T R (t e_c + e_j) = 2 t x + y; pick t = -(abs(y)+1)/x
                    t = -(abs(y) + 1) / x
                    vec = [t * E[c][i] + E[j][i] for i in range(m)]
                    return False, _intvec(vec)
            continue
        for j in range(c + 1, m):
            if R[j][c] != 0:
                f_ = R[j][c] / d
                R[j] = [x - f_ * y for x, y in zip(R[j], R[c])]
                E[j] = [x - f_ * y for x, y in zip(E[j], E[c])]
        for j in range(c + 1, m): R[c][j] = Fraction(0)
    return True, None


def _intvec(vec):
    den = 1
    for x in vec: den = den * x.denominator // gcd(den, x.denominator)
    return [int(x * den) for x in vec]


def quad(X, b):
    return sum(b[i] * X[i][j] * b[j] for i in range(len(b)) if b[i] for j in range(len(b)) if b[j])


def gram(Aadj, coef):
    al, be, ga = coef
    m = len(Aadj)
    return [[al * (i == j) + be * Aadj[i][j] + ga for j in range(m)] for i in range(m)]


def det_mod_p(X, p=(1 << 61) - 1):
    m = len(X)
    R = [[x % p for x in row] for row in X]
    det = 1
    for c in range(m):
        piv = next((i for i in range(c, m) if R[i][c]), None)
        if piv is None: return 0
        if piv != c:
            R[c], R[piv] = R[piv], R[c]; det = -det
        det = det * R[c][c] % p
        inv = pow(R[c][c], p - 2, p)
        for i in range(c + 1, m):
            if R[i][c]:
                f_ = R[i][c] * inv % p
                R[i] = [(x - f_ * y) % p for x, y in zip(R[i], R[c])]
    return det % p


# ---------------------------------------------------------------- Schur data for one Gram type on the closure
class Schur:
    """Exact Schur data of X_L (X = G or H restricted to the closure L).  For a vertex y outside L with column
    (inner neighbour set) col, x_y = gamma*1 + beta*ind(col).  PSD of X on L+{y} iff X_L PSD, x_y in range(X_L),
    and rho = (alpha+gamma) - x_P^T X_P^-1 x_P >= 0."""
    def __init__(self, Aclos, coef):
        self.coef = coef
        al, be, ga = coef
        X = gram(Aclos, coef)
        self.X = X
        self.psd, self.witness = is_psd_exact(X)
        self.rank, piv, ker = exact_rank_pivots(X)
        self.piv = piv; self.ker = ker
        XP = [[X[i][j] for j in piv] for i in piv]
        Q = exact_inverse(XP)
        den = 1
        for row in Q:
            for x in row: den = den * x.denominator // gcd(den, x.denominator)
        self.D = den
        self.pos = {v: t for t, v in enumerate(piv)}
        self.Qi = [[int(x * den) for x in row] for row in Q]
        self.w = [sum(row) for row in self.Qi]        # D * Q 1
        self.s1 = sum(self.w)                         # D * 1^T Q 1
        self.kz = [sum(z) for z in ker]

    def vec_ok(self, col):
        """range condition for a column (list of L indices)."""
        al, be, ga = self.coef
        return all(ga * kz + be * sum(z[x] for x in col) == 0 for z, kz in zip(self.ker, self.kz))

    def form(self, c1, c2):
        """D * x1_P^T Q x2_P for columns c1, c2 (lists of L indices)."""
        al, be, ga = self.coef
        p1 = [self.pos[x] for x in c1 if x in self.pos]
        p2 = [self.pos[x] for x in c2 if x in self.pos]
        t = ga * ga * self.s1
        t += ga * be * (sum(self.w[i] for i in p1) + sum(self.w[j] for j in p2))
        t += be * be * sum(self.Qi[i][j] for i in p1 for j in p2)
        return t

    def rho(self, col):
        """exact Fraction residual norm, or None if the range condition fails."""
        if not self.vec_ok(col): return None
        al, be, ga = self.coef
        return Fraction((al + ga) * self.D - self.form(col, col), self.D)

    def cross(self, c1, c2, adj):
        al, be, ga = self.coef
        return Fraction((be * adj + ga) * self.D - self.form(c1, c2), self.D)


def column_universe(L, k, exact_schur=True, verbose=False):
    """All admissible outer columns (sorted tuples of 6 inner ids, 2 per branch), by ELEM rules:
    U1 cross pairs have M >= 1 (and within-branch pairs are non-mates); U2 x in col has <= 1 S-neighbour in col,
    x not in col has <= 2; U3 exact single-vertex Schur test for G and H on L + {y}.  Returns list and Schur objects."""
    n = k - 2
    M = M_matrix(L, k)
    N = inner_adj(L)
    P = params(k)
    pairs = [[(u, v) for u in range(g * n, g * n + n) for v in range(u + 1, g * n + n) if v not in N[u]] for g in range(3)]
    cols = []
    for pa in pairs[0]:
        for pb in pairs[1]:
            if any(M[x][y] < 1 for x in pa for y in pb): continue
            for pc in pairs[2]:
                if any(M[x][y] < 1 for x in pa + pb for y in pc): continue
                col = pa + pb + pc
                cs = set(col)
                ok = True
                for x in range(3 * n):
                    t = len(N[x] & cs)
                    if (x in cs and t > 1) or t > 2:
                        ok = False; break
                if ok: cols.append(col)
    n0 = len(cols)
    Ac = closure_adj(L, k)
    SG = Schur(Ac, P['G']); SH = Schur(Ac, P['H'])
    if exact_schur:
        keep = []
        for col in cols:
            lc = [3 + x for x in col]
            rg = SG.rho(lc)
            if rg is None or rg < 0: continue
            rh = SH.rho(lc)
            if rh is None or rh < 0: continue
            keep.append(col)
        cols = keep
    if verbose: print('universe', n0, '->', len(cols))
    return cols, SG, SH
