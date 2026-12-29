import sys, os, itertools, math
N=99
def cyc(lens):
    p=[];n=0
    for l in lens: p+=[n+(i+1)%l for i in range(l)]; n+=l
    return p
def divfill(r,n):
    out=[]
    for d in sorted([d for d in range(1,n+1) if n%d==0],reverse=True):
        while r>=d: out.append(d); r-=d
    return out
G={}
for n in [9,10,11,12,14,15,16,18,20,21,22,24,28,30,32,33,35,36,40,42,44,45,48,55,66,77,88,99]:
    q=N//n
    seen=[]
    for qq in [q,q-1]:
        if qq<1: continue
        t=[n]*qq+divfill(N-qq*n,n)
        if t not in seen: seen.append(t)
    for t in seen: G['c%d_%s'%(n,'-'.join(map(str,t)))]=[cyc(t)]
for t in [[22]*3+[11]*3,[22]*2+[11]*5,[33]*2+[11]*3,[33]*2+[11,11,11],[44,22,22,11],[44,44,4,4,2,1],[44,22,11,11,11],[14]*7+[1],[12]*8+[3],[18]*5+[9]]:
    n=1
    for l in t: n=n*l//math.gcd(n,l)
    G['c%d_%s'%(n,'-'.join(map(str,t)))]=[cyc(t)]
# metacyclic: Z/m acting on blocks, plus (block,x)->(pi block, mul x)
def meta(m,pi,mul):
    b=N//m
    a=[(v//m)*m+(v%m+1)%m for v in range(N)]
    g=[pi[v//m]*m+(mul*(v%m))%m for v in range(N)]
    return [a,g]
def perm(lens,b):
    assert sum(lens)==b; return cyc_blocks(lens)
def cyc_blocks(lens):
    p=[];n=0
    for l in lens: p+=[n+(i+1)%l for i in range(l)]; n+=l
    return p
def types(b,r):
    res=[]
    def rec(rem,mx,cur):
        if rem==0: res.append(cur); return
        for d in range(min(mx,rem),0,-1):
            if r%d==0: rec(rem-d,d,cur+[d])
    rec(b,b,[]); return res
def order(mul,m):
    k,x=1,mul%m
    while x!=1: x=x*mul%m; k+=1
    return k
for m,muls in [(11,[10,3,2]),(9,[8,4,2]),(33,[32,10,23,4]),(3,[2])]:
    b=N//m
    for mul in muls:
        r=order(mul,m)
        ts=types(b,r)
        # prefer few short blocks
        ts=[t for t in ts if t.count(1)<=3 and len(set(t))<=2][:4]
        for t in ts: G['m%d_%d_%s'%(m,mul,'-'.join(map(str,t)))]=meta(m,cyc_blocks(t),mul)
d=sys.argv[1]; os.makedirs(d,exist_ok=True)
for k,v in G.items():
    open(d+'/'+k+'.gens','w').write(''.join(' '.join(map(str,p))+'\n' for p in v))
print(len(G))
