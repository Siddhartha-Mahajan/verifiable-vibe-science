# Count 4-regular bipartite graphs on r + r vertices where any two vertices on the same side share <= 2 neighbours
# (field supports of norm 2r, ibenarb Lemma 2.2 for r <= 9), up to isomorphism (sides may be swapped).
# Rows (vertices of P) choose 4-subsets of Q in strictly increasing order; prune on column degree and codegrees.
import sys, itertools, time, pynauty
r = int(sys.argv[1]); cap = float(sys.argv[2])
subs = [frozenset(c) for c in itertools.combinations(range(r), 4)]
seen = set(); labeled = 0; t0 = time.time(); timed_out = False
def canon(rows):
    adj = {i: [r + q for q in rows[i]] for i in range(r)}
    for q in range(r): adj[r + q] = [i for i in range(r) if q in rows[i]]
    g1 = pynauty.Graph(2 * r, adjacency_dict=adj, vertex_coloring=[set(range(r)), set(range(r, 2 * r))])
    c1 = pynauty.certificate(g1)
    cols = [frozenset(i for i in range(r) if q in rows[i]) for q in range(r)]
    adj2 = {i: [r + q for q in cols[i]] for i in range(r)}
    for q in range(r): adj2[r + q] = [i for i in range(r) if q in cols[i]]
    g2 = pynauty.Graph(2 * r, adjacency_dict=adj2, vertex_coloring=[set(range(r)), set(range(r, 2 * r))])
    return min(c1, pynauty.certificate(g2))
def dfs(rows, start, coldeg, colpair):
    global labeled, timed_out
    if time.time() - t0 > cap: timed_out = True; return
    if len(rows) == r:
        if all(d == 4 for d in coldeg): labeled += 1; seen.add(canon(rows))
        return
    left = r - len(rows)
    if any(4 - d > left for d in coldeg): return
    for k in range(start, len(subs)):
        s = subs[k]
        if any(coldeg[q] >= 4 for q in s): continue
        if any(len(s & t) > 2 for t in rows): continue
        if any(colpair[a][b] >= 2 for a, b in itertools.combinations(sorted(s), 2)): continue
        for q in s: coldeg[q] += 1
        for a, b in itertools.combinations(sorted(s), 2): colpair[a][b] += 1
        dfs(rows + [s], k + 1, coldeg, colpair)
        for q in s: coldeg[q] -= 1
        for a, b in itertools.combinations(sorted(s), 2): colpair[a][b] -= 1
        if timed_out: return
# symmetry: first row fixed to {0,1,2,3}
first = subs[0]; cd = [0] * r; cp = [[0] * r for _ in range(r)]
for q in first: cd[q] += 1
for a, b in itertools.combinations(sorted(first), 2): cp[a][b] += 1
dfs([first], 1, cd, cp)
print(f'r={r} (norm {2 * r}): {len(seen)} types up to isomorphism ({labeled} row-ordered labelled) in {time.time() - t0:.0f}s{" TIMED OUT (lower bound)" if timed_out else ""}', flush=True)
