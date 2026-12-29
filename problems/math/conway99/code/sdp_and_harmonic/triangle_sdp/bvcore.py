"""Shared Bachoc-Vallentin machinery (float polynomials from exact coefficients)."""
import itertools
from fractions import Fraction as F
import numpy as np
def gegcoef(m, K):
    P = [[F(1)], [F(0), F(1)]]
    for k in range(1, K):
        a = [F(0)] + [c*(2*k+m-2) for c in P[k]]
        b = P[k-1] + [F(0)]*(len(a)-len(P[k-1]))
        P.append([(x - k*y)/(k+m-2) for x, y in zip(a, b)])
    return [[float(c) for c in p] for p in P]
def Qk(k, u, v, t, G):
    c = G[k]; w = (1-u*u)*(1-v*v); s = t - u*v
    return sum(c[e]*s**e*w**((k-e)//2) for e in range(len(c)) if c[e] != 0)
def Sk(k, d, u, v, t, G):
    m = d - k + 1
    out = np.zeros((m, m)); ii = np.arange(m)
    for (a, b, c) in itertools.permutations((u, v, t)):
        out += np.outer(a**ii, b**ii) * Qk(k, a, b, c, G) / 6
    return out
def Sk_vec(k, d, U, V, T, G):
    """sum over arrays of triples (vectorised), returns m x m"""
    m = d - k + 1; ii = np.arange(m); out = np.zeros((m, m))
    for (a, b, c) in itertools.permutations((U, V, T)):
        q = Qk(k, a, b, c, G)
        out += (a[:, None]**ii * q[:, None]).T @ (b[:, None]**ii) / 6
    return out
