"""Generate all group action .gens files for Sprint A (L1 attack).
Covers:
  - Order 44: Z/44, V4xZ/11, D22 (3 actions), Dic11 (2 actions)
  - Order 36: Z/3xZ/12 (tri36 + 36-36-18-9), Z/6xZ/6 (2 actions), D18 (2 actions), (Z/3)^2|xZ/4 (2 actions), S3xS3 (2 actions)
  - Order 45: Z/3xZ/15, Z/45
  - Order 27: Heis_3, (Z/3)^3
  - Order 22: Z/22 (matches z44_3839 subgroup!), D11
  - Order 42: copies g42b, g42a, g42c_m3neg
Prints exact |G|, vertex orbit sizes, usable edge orbits, and deg-1/deg-2/bip-(1,1) counts.
"""
import os, sys, shutil
from collections import Counter

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
N = 99

def shift(lens):
    g = []
    base = 0
    for L in lens:
        g += [base + (i + 1) % L for i in range(L)]
        base += L
    return g

def coset_action(G_elems, mul, gens_G, sub_gens_list):
    all_perms = [[] for _ in gens_G]
    for H_gens in sub_gens_list:
        e0 = G_elems[0]
        H = {e0}; q = [e0]
        while q:
            x = q.pop()
            for h in H_gens:
                y = mul(x, h)
                if y not in H:
                    H.add(y); q.append(y)
        cosets = []; seen = set()
        for g in G_elems:
            if g in seen: continue
            c = frozenset(mul(g, h) for h in H)
            seen |= c; cosets.append(c)
        ix = {g: i for i, c in enumerate(cosets) for g in c}
        base = len(all_perms[0])
        for gi, gen in enumerate(gens_G):
            all_perms[gi] += [base + ix[mul(gen, next(iter(c)))] for c in cosets]
    assert len(all_perms[0]) == N, f"got {len(all_perms[0])}"
    return all_perms

def analyze(name, gens, core=0):
    for g in gens:
        assert sorted(g) == list(range(N)), f"bad perm in {name}"
    idn = tuple(range(N))
    seen = {idn}; q = [idn]
    while q and len(seen) <= 500:
        x = q.pop()
        for g in gens:
            y = tuple(x[g[i]] for i in range(N))
            if y not in seen: seen.add(y); q.append(y)
    vo = [-1]*N; vorbs = []
    for x in range(N):
        if vo[x] >= 0: continue
        k = len(vorbs); st = [x]; vo[x] = k
        h = 0
        while h < len(st):
            u = st[h]; h += 1
            for g in gens:
                z = g[u]
                if vo[z] < 0: vo[z] = k; st.append(z)
        vorbs.append(len(st))
    done = [[False]*N for _ in range(N)]
    eo = 0; uo = 0; i1 = Counter(); i2 = Counter(); b11 = 0
    for x in range(N):
        for y in range(x+1, N):
            if done[x][y]: continue
            eo += 1; pts = [(x, y)]; done[x][y] = done[y][x] = True; h = 0
            deg = Counter()
            while h < len(pts):
                a, b = pts[h]; h += 1
                deg[a] += 1; deg[b] += 1
                for g in gens:
                    u, v = g[a], g[b]
                    if not done[u][v]:
                        done[u][v] = done[v][u] = True; pts.append((u, v))
            if max(deg.values()) <= 14 and min(min(p) for p in pts) >= core:
                uo += 1
                va, vb = vo[x], vo[y]
                if va == vb:
                    if deg[x] == 1: i1[va] += 1
                    elif deg[x] == 2: i2[va] += 1
                elif vorbs[va] == vorbs[vb] and deg[x] == 1 and deg[y] == 1:
                    b11 += 1
    trades = sum(1 for a in i2 if i1[a] >= 2)
    print(f"{name:28s} |G|={len(seen):3d} vorb={str(sorted(vorbs,reverse=True)):22s} eo={eo:3d} use={uo:3d} trd={trades} b11={b11}")

def save(name, gens, core=0):
    analyze(name, gens, core)
    with open(f"{OUT}/{name}.gens", "w") as fh:
        for g in gens:
            fh.write(" ".join(map(str, g)) + "\n")

def load_gens(path):
    return [[int(x) for x in l.split()] for l in open(path) if l.strip()]

# --- Order 44 ---
save("z44_44-44-11", [shift([44, 44, 11])])

G_v4_11 = [(a,b,x) for a in (0,1) for b in (0,1) for x in range(11)]
mul_v4_11 = lambda u,v: (u[0]^v[0], u[1]^v[1], (u[2]+v[2])%11)
save("v4z11_44-44-11", coset_action(G_v4_11, mul_v4_11, [(1,0,0),(0,1,0),(0,0,1)], [[], [], [(1,0,0),(0,1,0)]]))

G_d22 = [(r,s) for r in range(22) for s in (0,1)]
mul_d22 = lambda u,v: ((u[0] + (-1 if u[1] else 1)*v[0])%22, u[1]^v[1])
save("d22_44-44-11", coset_action(G_d22, mul_d22, [(1,0),(0,1)], [[], [], [(11,0),(0,1)]]))
save("d22_44-22-22-11_a", coset_action(G_d22, mul_d22, [(1,0),(0,1)], [[], [(0,1)], [(11,0)], [(11,0),(0,1)]]))
save("d22_44-22-22-11_b", coset_action(G_d22, mul_d22, [(1,0),(0,1)], [[], [(0,1)], [(1,1)], [(11,0),(0,1)]]))

G_dic11 = [(x,s) for x in range(11) for s in range(4)]
mul_dic11 = lambda u,v: ((u[0] + (-1 if (u[1]&1) else 1)*v[0])%11, (u[1]+v[1])%4)
save("dic11_44-44-11", coset_action(G_dic11, mul_dic11, [(1,0),(0,1)], [[], [], [(0,1)]]))
save("dic11_44-22-22-11", coset_action(G_dic11, mul_dic11, [(1,0),(0,1)], [[], [(0,2)], [(0,2)], [(0,1)]]))

# --- Order 36 ---
G_3_12 = [(a,b) for a in range(3) for b in range(12)]
mul_3_12 = lambda u,v: ((u[0]+v[0])%3, (u[1]+v[1])%12)
# Exact tri36 action from sprint_agy_003 (so warm start from tri36_fresh_C.edges works!)
tri36_src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "gens/tri36_s4.gens")
save("tri36_s4", load_gens(tri36_src), core=0)
save("z3z12_36-36-18-9", coset_action(G_3_12, mul_3_12, [(1,0),(0,1)], [[], [], [(0,6)], [(0,3)]]))

G_z6z6 = [(a,b) for a in range(6) for b in range(6)]
mul_z6z6 = lambda u,v: ((u[0]+v[0])%6, (u[1]+v[1])%6)
save("z6z6_36-36-18-9", coset_action(G_z6z6, mul_z6z6, [(1,0),(0,1)], [[], [], [(3,0)], [(3,0),(0,3)]]))
save("z6z6_36-36-12-12-3", coset_action(G_z6z6, mul_z6z6, [(1,0),(0,1)], [[], [], [(2,0)], [(0,2)], [(1,0),(0,3)]]))

G_d18 = [(r,s) for r in range(18) for s in (0,1)]
mul_d18 = lambda u,v: ((u[0] + (-1 if u[1] else 1)*v[0])%18, u[1]^v[1])
save("d18_36-36-18-9", coset_action(G_d18, mul_d18, [(1,0),(0,1)], [[], [], [(0,1)], [(9,0),(0,1)]]))
save("d18_36-36-9-9-9", coset_action(G_d18, mul_d18, [(1,0),(0,1)], [[], [], [(9,0),(0,1)], [(9,0),(1,1)], [(9,0),(0,1)]]))

G_33_4 = [(a,b,s) for a in range(3) for b in range(3) for s in range(4)]
def rot4(a,b,s):
    for _ in range(s%4): a,b = (-b)%3, a
    return a,b
def mul_33_4(u,v):
    da,db = rot4(v[0],v[1],u[2])
    return ((u[0]+da)%3, (u[1]+db)%3, (u[2]+v[2])%4)
save("z3z3sz4_36-36-18-9", coset_action(G_33_4, mul_33_4, [(1,0,0),(0,1,0),(0,0,1)], [[], [], [(0,0,2)], [(0,0,1)]]))
save("z3z3sz4_36-36-9-9-9", coset_action(G_33_4, mul_33_4, [(1,0,0),(0,1,0),(0,0,1)], [[], [], [(0,0,1)], [(0,0,1)], [(0,0,1)]]))

G_s3s3 = [(r1,s1,r2,s2) for r1 in range(3) for s1 in (0,1) for r2 in range(3) for s2 in (0,1)]
mul_s3s3 = lambda u,v: ((u[0]+(-1 if u[1] else 1)*v[0])%3, u[1]^v[1], (u[2]+(-1 if u[3] else 1)*v[2])%3, u[3]^v[3])
save("s3s3_36-36-18-9", coset_action(G_s3s3, mul_s3s3, [(1,0,0,0),(0,1,0,0),(0,0,1,0),(0,0,0,1)], [[], [], [(0,1,0,0)], [(0,1,0,0),(0,0,0,1)]]))
save("s3s3_36-36-12-12-3", coset_action(G_s3s3, mul_s3s3, [(1,0,0,0),(0,1,0,0),(0,0,1,0),(0,0,0,1)], [[], [], [(1,0,0,0)], [(0,0,1,0)], [(1,0,0,0),(0,1,0,0),(0,0,0,1)]]))

# --- Order 45 ---
G_3_15 = [(a,b) for a in range(3) for b in range(15)]
mul_3_15 = lambda u,v: ((u[0]+v[0])%3, (u[1]+v[1])%15)
save("z3z15_45-45-9", coset_action(G_3_15, mul_3_15, [(1,0),(0,1)], [[], [], [(0,3)]]))
save("z45_45-45-9", [shift([45, 45, 9])])

# --- Order 27 ---
G_heis = [(a,b,c) for a in range(3) for b in range(3) for c in range(3)]
mul_heis = lambda u,v: ((u[0]+v[0])%3, (u[1]+v[1])%3, (u[2]+v[2]+u[0]*v[1])%3)
save("heis3_27-27-27-9-9", coset_action(G_heis, mul_heis, [(1,0,0),(0,1,0)], [[], [], [], [(0,0,1)], [(1,0,0)]]))

G_z33 = [(a,b,c) for a in range(3) for b in range(3) for c in range(3)]
mul_z33 = lambda u,v: ((u[0]+v[0])%3, (u[1]+v[1])%3, (u[2]+v[2])%3)
save("z3cubed_27-27-27-9-9", coset_action(G_z33, mul_z33, [(1,0,0),(0,1,0),(0,0,1)], [[], [], [], [(0,0,1)], [(1,0,0)]]))

# --- Order 22 ---
g44 = shift([44, 44, 11])
g22_lift = [g44[g44[x]] for x in range(N)]  # exact subgroup <g^2> of z44_3839!
save("z22_lift", [g22_lift])
G_d11 = [(r,s) for r in range(11) for s in (0,1)]
mul_d11 = lambda u,v: ((u[0] + (-1 if u[1] else 1)*v[0])%11, u[1]^v[1])
save("d11_22x4-11", coset_action(G_d11, mul_d11, [(1,0),(0,1)], [[], [], [], [], [(0,1)]]))

# --- Order 42 copies ---
save("g42b", load_gens(os.path.join(os.path.dirname(os.path.abspath(__file__)), "gens/g42b.gens")), core=0)
save("g42a", load_gens(os.path.join(os.path.dirname(os.path.abspath(__file__)), "gens/g42a.gens")), core=0)
save("g42c_m3neg", load_gens(os.path.join(os.path.dirname(os.path.abspath(__file__)), "gens/g42c_m3neg.gens")), core=1)
shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), "gens/fix.edges"), f"{OUT}/fix.edges")
print("DONE")
