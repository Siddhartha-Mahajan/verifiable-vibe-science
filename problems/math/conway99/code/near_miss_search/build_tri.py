"""Build K3 triangle-frame (3 + 3*12 + 60 = 99) fix files and symmetry groups for pt.c.
Uses matching M = {(j, j+6) : j=0..5} on Z/12 inside each A_i, and uniform shift F_{01}=F_{12}=F_{20}=+s (mod 12):
  s = 0  -> q_T = 12 (all-prism at T)
  s = 2  -> 3*s = 6  -> q_T = 0 (prism-free at T, 2-cycles on matching)
  s = 1  -> 3*s = 3  -> q_T = 0 (prism-free at T, odd shift)
  s = 4  -> 3*s = 0  -> q_T = 12 (all-prism, twisted)
Groups on T(3) + A(36) + B(60):
  - tri_36_s{s}: <c3 * shift, r12> (Z/3 x Z/12, order 36), B = 36 + 12 + 12
  - tri_72_s{s}: + involution (1<->2, x->-x) (S3 |x D12-sub, order 72), B = 36 + 12 + 12
  - tri_36b_s{s}: B = 36 + 24 (where 24 = 2*12 acted on by Z/12 and swapped by involution!)
  - tri_60_s{s}: B = 60 (12 * 5)? Here we also include pure Z/12 + D12 (order 24) on B = 5*12!
"""
import os, sys
from collections import Counter

OUT = sys.argv[1]
os.makedirs(OUT + "/g", exist_ok=True)
N = 99

def build_fix(s):
    E = [(0, 1), (1, 2), (0, 2)]
    for i in range(3):
        base = 3 + 12 * i
        for x in range(12):
            E.append((i, base + x))
        for j in range(6):
            E.append((base + j, base + j + 6))
    # cross matchings: (i, x) -> ((i+1)%3, (x+s)%12)
    for i in range(3):
        b1 = 3 + 12 * i
        b2 = 3 + 12 * ((i + 1) % 3)
        for x in range(12):
            u, v = b1 + x, b2 + (x + s) % 12
            E.append((min(u, v), max(u, v)))
    E = sorted(set(E))
    # verify no duplicate and check q_T
    qT = sum(1 for x in range(12) if (x + 3*s) % 12 == x)
    return E, qT

def gen_c3():
    # (0->1->2->0), (i,x)->((i+1)%3, x), B1(39..74): (i,x)->((i+1)%3, x), B2(75..86), B3(87..98) fixed
    g = [0]*N
    for i in range(3): g[i] = (i+1)%3
    for i in range(3):
        for x in range(12): g[3+12*i+x] = 3+12*((i+1)%3)+x
    for i in range(3):
        for x in range(12): g[39+12*i+x] = 39+12*((i+1)%3)+x
    for v in range(75, 99): g[v] = v
    return g

def gen_c3_full5():
    # Wait: B2+B3 = 24 fixed; also make variant where B = 36 + 12 + 12 with c3 rotating 36 and fixing 12,12
    return gen_c3()

def gen_r12(sh=1):
    # x -> x + sh mod 12 on all 3 A_i and all 5 blocks of 12 in B
    g = [0]*N
    for i in range(3): g[i] = i
    for b in range(8):
        base = 3 + 12 * b
        for x in range(12): g[base + x] = base + (x + sh) % 12
    return g

def gen_inv_swap():
    # 0->0, 1<->2; (i,x) -> (swap(i), -x mod 12) on A and B1; on B2,B3 either x->-x or swap B2<->B3
    sw = {0: 0, 1: 2, 2: 1}
    g = [0]*N
    for i in range(3): g[i] = sw[i]
    for i in range(3):
        for x in range(12): g[3+12*i+x] = 3+12*sw[i]+((-x)%12)
    for i in range(3):
        for x in range(12): g[39+12*i+x] = 39+12*sw[i]+((-x)%12)
    for x in range(12):
        g[75+x] = 75 + ((-x)%12)
        g[87+x] = 87 + ((-x)%12)
    return g

def gen_inv_swapB():
    g = gen_inv_swap()
    for x in range(12):
        g[75+x] = 87 + ((-x)%12)
        g[87+x] = 75 + ((-x)%12)
    return g

def gen_inv_shiftB(sh=6):
    # On B2, B3 apply shift +6 and x->-x
    g = gen_inv_swap()
    for x in range(12):
        g[75+x] = 75 + ((sh - x)%12)
        g[87+x] = 87 + ((sh - x)%12)
    return g

def gen_c3_z2_b23():
    # Alternative B decomposition: B1(39..74)=36 rotated by c3, B2(75..98)=24 with 12+12 swapped? No, Z3 fixes 24.
    # Also try Z/2 on B2 (x -> x+6) and Z/2 on B3 (x -> x+6) commuting with everything? That's already in r12!
    # What about x -> 5*x mod 12 (order 2, preserves antipodal {j, j+6}!)
    g = [0]*N
    for i in range(3): g[i] = i
    for b in range(8):
        base = 3 + 12*b
        for x in range(12): g[base + x] = base + (5*x)%12
    return g

def verify_inv(E, gens):
    es = set(E)
    for g in gens:
        for u, v in E:
            a, b = g[u], g[v]
            if (min(a, b), max(a, b)) not in es:
                return False
    return True

def count_usable(E, gens):
    es = set(E)
    done = [[False]*N for _ in range(N)]
    nu = 0; sizes = []
    for x in range(N):
        for y in range(x+1, N):
            if done[x][y]: continue
            pts = [(x, y)]; done[x][y] = done[y][x] = True
            h = 0
            while h < len(pts):
                u, v = pts[h]; h += 1
                for g in gens:
                    a, b = g[u], g[v]
                    if not done[a][b]: done[a][b] = done[b][a] = True; pts.append((a, b))
            if any(u < 39 and v < 39 for u, v in pts): continue
            cnt = Counter()
            for u, v in pts: cnt[u] += 1; cnt[v] += 1
            if max(cnt.values()) <= 14:
                nu += 1; sizes.append(len(pts))
    return nu, (min(sizes) if sizes else 0), (max(sizes) if sizes else 0)

def order(gens):
    idn = tuple(range(N)); seen = {idn}; q = [idn]; gs = [tuple(g) for g in gens]
    while q:
        x = q.pop()
        for g in gs:
            y = tuple(x[g[i]] for i in range(N))
            if y not in seen:
                seen.add(y); q.append(y)
                if len(seen) > 500: return -1
    return len(seen)

c3 = gen_c3()
r12 = gen_r12(1)
r6 = gen_r12(2)
inv1 = gen_inv_swap()
inv2 = gen_inv_swapB()
m5 = gen_c3_z2_b23()

for s in [0, 2, 1, 4]:
    E, qT = build_fix(s)
    open(f"{OUT}/fix_s{s}.edges", "w").write("".join(f"{a+1} {b+1}\n" for a, b in E))
    print(f"\n=== fix_s{s} (q_T={qT}, {len(E)} edges) ===")
    for name, gs in [
        (f"tri36_s{s}", [c3, r12]),
        (f"tri72a_s{s}", [c3, r12, inv1]),
        (f"tri72b_s{s}", [c3, r12, inv2]),
        (f"tri144_s{s}", [c3, r12, inv1, m5]),
        (f"tri36m5_s{s}", [c3, r6, m5]),
        (f"tri72m5_s{s}", [c3, r6, m5, inv2]),
    ]:
        ok = verify_inv(E, gs)
        if not ok:
            # skip invalid (e.g. m5 only preserves s=0,4? check: 5*s === -s or s mod 12!)
            print(f"  SKIP {name}: not invariant")
            continue
        ordg = order(gs)
        nu, mn, mx = count_usable(E, gs)
        print(f"  {name:16s} |G|={ordg:3d}  usable={nu:3d}  sizes=[{mn}..{mx}]")
        open(f"{OUT}/g/{name}.gens", "w").write("".join(" ".join(map(str, g)) + "\n" for g in gs))
