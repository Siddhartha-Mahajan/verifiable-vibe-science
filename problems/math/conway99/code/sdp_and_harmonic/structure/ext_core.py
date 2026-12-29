# Shared tests for extending a triangle layer by outer vertices, for any srg(v,k,1,2) (k = 14 or 22).
# Used by knuth99.py (tree estimate) and replay243.py (positive control on true graphs).
import numpy as np, math
USE_H = False  # H-side float tests off: false kills seen in the 243 control
PARAMS = {14: dict(v=99, r=3, s=-4, f=54, g=44, p=7), 22: dict(v=243, r=4, s=-5, f=132, g=110, p=3)}
def ginv_mod(Q, p):
    # generalized inverse K of a square matrix mod p (Q K Q = Q) and its rank, by Gauss-Jordan on [Q | I]
    n = len(Q); A = np.concatenate([Q % p, np.eye(n, dtype=np.int64)], 1); r = 0; piv = []
    for c in range(n):
        pr = next((i for i in range(r, n) if A[i, c]), None)
        if pr is None: continue
        A[[r, pr]] = A[[pr, r]]; A[r] = (A[r] * pow(int(A[r, c]), p - 2, p)) % p
        nz = np.nonzero(A[:, c])[0]
        for i in nz:
            if i != r: A[i] = (A[i] - A[i, c] * A[r]) % p
        piv.append(c); r += 1
    # rows 0..r-1 of the left block are in reduced row echelon form E = U Q; K = (selection) gives Q K Q = Q:
    U = A[:, n:]; K = np.zeros((n, n), np.int64)
    for i, c in enumerate(piv): K[c] = U[i]
    return K % p, r
class Layer:
    def __init__(self, k, S):
        p = PARAMS[k]; self.k = k; v, r, s = p['v'], p['r'], p['s']
        m = k - 2; self.m = m; self.nin = 3 * m; self.nout = v - 3 - 3 * m; self.dout = k - 6
        self.S = S; lab = np.repeat([0, 1, 2], m); self.lab = lab
        D = v // math.gcd(v, k - r); Dp = v // math.gcd(v, k - s)
        self.gd, self.ga, self.gn = D * r + D * (k - r) // v, -D + D * (k - r) // v, D * (k - r) // v      # G = D(rI - A) + c J
        self.hd, self.ha, self.hn = -Dp * s - Dp * (k - s) // v, Dp - Dp * (k - s) // v, -Dp * (k - s) // v  # H = D'(A - sI) - c' J
        assert D * (k - r) % v == 0 and Dp * (k - s) % v == 0
        AL = np.zeros((3 + 3 * m, 3 + 3 * m), int); AL[3:, 3:] = S
        for a in range(3):
            for b in range(3):
                if a != b: AL[a, b] = 1
            AL[a, 3 + m * a: 3 + m * (a + 1)] = 1; AL[3 + m * a: 3 + m * (a + 1), a] = 1
        n = len(AL); I = np.eye(n)
        self.GL = self.gn + (self.gd - self.gn) * I + (self.ga - self.gn) * AL - (self.ga - self.gn) * 0
        self.GL = np.where(AL == 1, self.ga, self.gn).astype(float); np.fill_diagonal(self.GL, self.gd)
        self.HL = np.where(AL == 1, self.ha, self.hn).astype(float); np.fill_diagonal(self.HL, self.hd)
        self.Gi = np.linalg.pinv(self.GL); self.Hi = np.linalg.pinv(self.HL)
        self.capG = p['g'] - np.linalg.matrix_rank(self.GL, tol=1e-8); self.capH = p['f'] - np.linalg.matrix_rank(self.HL, tol=1e-8)
        same = (lab[:, None] == lab[None, :]).astype(int)
        self.M = 2 - S - same - S @ S; np.fill_diagonal(self.M, k - 4)
        self.cross = lab[:, None] != lab[None, :]
        self.p = p['p']; self.rcap = None  # set rcap to a rank bound to use the modular test
        self.QL = np.where(AL == 1, 1, -1).astype(np.int64); np.fill_diagonal(self.QL, 0); self.QL %= self.p  # Q = I + 2A - J has zero diagonal
    def colvec(self, cols):  # cols: (n, nin) 0/1 -> g, h vectors on L (outer vertex not adjacent to T)
        z = np.zeros((len(cols), 3))
        bl = np.c_[z, cols]
        g = np.where(bl == 1, self.ga, self.gn).astype(float); h = np.where(bl == 1, self.ha, self.hn).astype(float)
        return g, h
    def single(self, cols):
        g, h = self.colvec(cols); Lg = g @ self.Gi; Lh = h @ self.Hi
        rho = self.gd - (Lg * g).sum(1); rhoH = self.hd - (Lh * h).sum(1)
        nS = cols @ self.S; tgt = 2 - cols - nS
        return g, h, Lg, Lh, rho, rhoH, tgt
class State:
    def __init__(self, L):
        self.L = L; n = L.nout
        self.cols = []; self.g = []; self.h = []; self.Lg = []; self.Lh = []; self.rho = []; self.rhoH = []; self.tgt = []
        self.adj = np.zeros((n, n), np.int8); self.deg = np.zeros(n, int); self.cio = np.zeros((n, L.nin), int)
        self.cnt = np.zeros((L.nin, L.nin), int)
        self.Z = np.zeros((n, L.capG)); self.ZH = np.zeros((n, L.capH)); self.kG = 0; self.kH = 0
        self.Q = L.QL.copy(); self.K, self.qrank = ginv_mod(self.Q, L.p)
    def test(self, col, g, h, Lg, Lh, rho, rhoH, tgt, av, tol=1e-5):
        """Return None if the child passes, else the name of the first failing test."""
        L = self.L; t = len(self.cols); ci = np.nonzero(col)[0]
        if (tgt < 0).any(): return 'single-budget'
        if rho < -tol or rhoH < -tol: return 'single-psd'
        sub = self.cnt[np.ix_(ci, ci)] + L.cross[np.ix_(ci, ci)]
        if (sub > L.M[np.ix_(ci, ci)]).any(): return 'cross-count'
        if t == 0: return None
        C = np.array(self.cols); share = C @ col
        if (share > np.where(av == 1, 1, 2)).any(): return 'share'
        if av.sum() > L.dout or (self.deg[:t][av == 1] >= L.dout).any(): return 'degree'
        nb = np.nonzero(av)[0]
        if len(nb) and (C[nb].sum(0) > tgt).any(): return 'io-new'
        if len(nb) and ((self.cio[nb] + col[None, :]) > np.array(self.tgt)[nb]).any(): return 'io-old'
        comm = share + (self.adj[:t][:, nb].sum(1) if len(nb) else 0)
        if (comm > np.where(av == 1, 1, 2)).any(): return 'outer-common'
        vG = np.where(av == 1, L.ga, L.gn) - np.array(self.g) @ Lg
        vH = np.where(av == 1, L.ha, L.hn) - np.array(self.h) @ Lh
        for v, Z, k, cap, nrm, nm in (((vG, self.Z, self.kG, L.capG, rho, 'G'),) + (((vH, self.ZH, self.kH, L.capH, rhoH, 'H'),) if USE_H else ())):
            if k:
                w = np.linalg.lstsq(Z[:t, :k], v, rcond=None)[0]
                if np.abs(Z[:t, :k] @ w - v).max() > tol * 10: return 'range-' + nm
            else:
                w = np.zeros(0)
                if np.abs(v).max() > tol * 10: return 'range-' + nm
            h2 = nrm - w @ w
            if h2 < -tol * 10: return 'psd-' + nm
            if k == cap and abs(h2) > tol * 10: return 'rank-' + nm
        return self.modtest(col, av)
    def qrow(self, col, av):
        L = self.L; t = len(self.cols)
        q = np.r_[-np.ones(3, np.int64), np.where(col == 1, 1, -1), np.where(av == 1, 1, -1) if t else np.zeros(0, np.int64)]
        return q % L.p
    def modtest(self, col, av):
        L = self.L
        if L.rcap is None: return None
        q = self.qrow(col, av); p = L.p
        inspan = ((self.Q @ (self.K @ q)) % p == q % p).all()
        if not inspan: d = 2
        else: d = 0 if int(q @ self.K @ q) % p == 0 else 1
        return None if self.qrank + d <= L.rcap else 'modrank'
    def apply(self, col, g, h, Lg, Lh, rho, rhoH, tgt, av, tol=1e-5):
        L = self.L; t = len(self.cols); ci = np.nonzero(col)[0]
        self.cnt[np.ix_(ci, ci)] += L.cross[np.ix_(ci, ci)]
        nb = np.nonzero(av)[0] if t else np.zeros(0, int)
        for i in nb:
            self.adj[i, t] = self.adj[t, i] = 1; self.deg[i] += 1; self.cio[i] += col; self.cio[t] += self.cols[i]
        self.deg[t] = len(nb)
        for v, Zn, kn, cap, nrm, base in (('G', 'Z', 'kG', L.capG, rho, (L.ga, L.gn)), ('H', 'ZH', 'kH', L.capH, rhoH, (L.ha, L.hn))):
            Z = getattr(self, Zn); k = getattr(self, kn)
            if t:
                gg = np.array(self.g if v == 'G' else self.h); LL = Lg if v == 'G' else Lh
                vec = np.where(av == 1, base[0], base[1]) - gg @ LL
                w = np.linalg.lstsq(Z[:t, :k], vec, rcond=None)[0] if k else np.zeros(0)
            else:
                w = np.zeros(0)
            Z[t, :k] = w; h2 = nrm - w @ w
            if h2 > tol * 10 and k < cap: Z[t, k] = math.sqrt(h2); setattr(self, kn, k + 1)
        if L.rcap is not None:
            q = self.qrow(col, av); n0 = len(self.Q)
            Qn = np.zeros((n0 + 1, n0 + 1), np.int64); Qn[:n0, :n0] = self.Q; Qn[n0, :n0] = q; Qn[:n0, n0] = q; Qn[n0, n0] = 0
            self.Q = Qn; self.K, self.qrank = ginv_mod(Qn, L.p)
        self.cols.append(col); self.g.append(g); self.h.append(h); self.Lg.append(Lg); self.Lh.append(Lh)
        self.rho.append(rho); self.rhoH.append(rhoH); self.tgt.append(tgt)
