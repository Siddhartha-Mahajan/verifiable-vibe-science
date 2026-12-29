// lns_gls_l1: Free-space GLS ruin-and-recreate LNS targeting L1 = sum |e_ij| (Bouchet metric).
// Key differences vs autoresearch sprint_005/lns.c:
//   1. Objective: cost(d) = 100*d + (d!=0)  (L1 primary, concave B/CAISc tie-breaker) + GLS weights W[u][v].
//   2. Scaled temperatures (T0=280 ~ 2.8 L1 units, T1=15 ~ 0.15 L1 units) so patches actually move!
//   3. Mode 3 (targeted B2 surgery): always include {88..98} + high-|e| vertices from {0..87}.
//   4. Tracks & saves TRUE UNWEIGHTED L1 (with B/CAISc/L2SQ/SCORE reporting).
// usage: lns_gls_l1 init=FILE [secs=300] [mmin=14] [mmax=38] [iters=40000] [T0=280] [T1=15]
//                   [b2mode=40] [glsstall=50] [glsbump=25] [seed=1] [out=PREFIX]
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <math.h>
#include <sys/time.h>

#define N 99
static unsigned char A[N][N]; static int nb[N][14], pn[N][N]; static int C[N][N]; static int deg[N];
static int cost[2][64];
static int W[N][N]; // fixed-point * 100 (100 = weight 1.0)
static int64_t E_w; // weighted energy (scaled by 100 vs cost)
static int L1_cur, B_cur, L2_cur;

static uint64_t rs=0x9E3779B97F4A7C15ULL;
static inline uint64_t rnd(void){ rs^=rs<<13; rs^=rs>>7; rs^=rs<<17; return rs; }
static inline int rn(int n){ return (int)(((rnd()>>32)*(uint64_t)n)>>32); }
static double now(void){ struct timeval t; gettimeofday(&t,0); return t.tv_sec+1e-6*t.tv_usec; }

static inline int cB(int a,int c){ return c!=(a?1:2); }
static inline int cL1(int a,int c){ return abs(c-(a?1:2)); }
static inline int cL2(int a,int c){ int d=c-(a?1:2); return d*d; }

static inline void bump(int x,int z,int s){
    int a=A[x][z], c=C[x][z], nc=c+s;
    E_w += (int64_t)W[x][z] * (cost[a][nc] - cost[a][c]);
    L1_cur += cL1(a,nc) - cL1(a,c);
    B_cur  += cB(a,nc)  - cB(a,c);
    L2_cur += cL2(a,nc) - cL2(a,c);
    C[x][z] = C[z][x] = nc;
}
static void rem(int x,int y){
    int c=C[x][y];
    E_w += (int64_t)W[x][y] * (cost[0][c] - cost[1][c]);
    L1_cur += cL1(0,c) - cL1(1,c);
    B_cur  += cB(0,c)  - cB(1,c);
    L2_cur += cL2(0,c) - cL2(1,c);
    A[x][y]=A[y][x]=0;
    for(int q=0;q<2;q++){ int a=q?y:x,b=q?x:y; int p=pn[a][b], l=nb[a][--deg[a]]; nb[a][p]=l; pn[a][l]=p; }
    for(int i=0;i<deg[y];i++) bump(x,nb[y][i],-1);
    for(int i=0;i<deg[x];i++) bump(y,nb[x][i],-1);
}
static void add(int x,int y){
    for(int i=0;i<deg[y];i++) bump(x,nb[y][i],1);
    for(int i=0;i<deg[x];i++) bump(y,nb[x][i],1);
    int c=C[x][y];
    E_w += (int64_t)W[x][y] * (cost[1][c] - cost[0][c]);
    L1_cur += cL1(1,c) - cL1(0,c);
    B_cur  += cB(1,c)  - cB(0,c);
    L2_cur += cL2(1,c) - cL2(0,c);
    A[x][y]=A[y][x]=1;
    pn[x][y]=deg[x]; nb[x][deg[x]++]=y; pn[y][x]=deg[y]; nb[y][deg[y]++]=x;
}
static void setg(unsigned char G[N][N]){
    memset(A,0,sizeof A); memset(C,0,sizeof C); memset(deg,0,sizeof deg);
    E_w=0; L1_cur=0; B_cur=0; L2_cur=0;
    for(int x=0;x<N;x++) for(int y=x+1;y<N;y++){
        E_w += (int64_t)W[x][y] * cost[0][0];
        L1_cur += cL1(0,0); B_cur += cB(0,0); L2_cur += cL2(0,0);
    }
    for(int x=0;x<N;x++) for(int y=x+1;y<N;y++) if(G[x][y]) add(x,y);
}
static void save(const char *fn,unsigned char G[N][N]){
    FILE *f=fopen(fn,"w"); if(!f)return;
    for(int x=0;x<N;x++) for(int y=x+1;y<N;y++) if(G[x][y]) fprintf(f,"%d %d\n",x+1,y+1);
    fclose(f);
}
static void resetW(void){
    for(int i=0;i<N;i++) for(int j=0;j<N;j++) W[i][j]=100;
}
static const char *arg(int c,char **v,const char *k,const char *d){ size_t n=strlen(k); for(int i=1;i<c;i++) if(!strncmp(v[i],k,n)&&v[i][n]=='=') return v[i]+n+1; return d; }

int main(int argc,char **argv){
#define A_(k,d) arg(argc,argv,k,d)
    const char *init=A_("init","-"), *out=A_("out","lns_l1"), *tag=A_("tag","lns_l1");
    double secs=atof(A_("secs","300")), T0=atof(A_("T0","280")), T1=atof(A_("T1","15"));
    int mmin=atoi(A_("mmin","14")), mmax=atoi(A_("mmax","38")), iters=atoi(A_("iters","40000"));
    int b2mode=atoi(A_("b2mode","40")), glsstall=atoi(A_("glsstall","50")), glsbump=atoi(A_("glsbump","25"));
    int glsreset=atoi(A_("glsreset","1000")), epsB=atoi(A_("epsB","1"));
    int b2start=atoi(A_("b2start","88")), b2end=atoi(A_("b2end","99"));
    rs^=(uint64_t)atoll(A_("seed","1"))*0xBF58476D1CE4E5B9ULL; for(int i=0;i<30;i++) rnd();
    for(int a=0;a<2;a++) for(int c=0;c<64;c++){ int d=abs(c-(a?1:2)); cost[a][c]=100*d + epsB*(d!=0); }
    resetW();

    static unsigned char G0[N][N], cur[N][N], best[N][N], tb[N][N];
    FILE *f=fopen(init,"r"); if(!f){perror(init);return 1;}
    { char line[128]; int x,y,cnt=0,mn=1000; static int Ed[2000][2];
      while(fgets(line,sizeof line,f)) if(line[0]!='#'&&sscanf(line,"%d %d",&x,&y)==2){Ed[cnt][0]=x;Ed[cnt][1]=y;cnt++; if(x<mn)mn=x; if(y<mn)mn=y;}
      for(int i=0;i<cnt;i++){ x=Ed[i][0]-mn; y=Ed[i][1]-mn; G0[x][y]=G0[y][x]=1; } }
    fclose(f);

    setg(G0); for(int x=0;x<N;x++) if(deg[x]!=14){fprintf(stderr,"not regular\n");return 1;}
    int curL1=L1_cur, bestL1=L1_cur, curB=B_cur, bestB=B_cur, bestL2=L2_cur;
    memcpy(cur,A,sizeof A); memcpy(best,A,sizeof A);
    fprintf(stderr,"[%s] start L1=%d CAISc=%d L2=%d S=%d b2=[%d..%d) b2mode=%d T=[%.0f..%.0f]\n",
            tag,L1_cur,4950-B_cur,L2_cur,B_cur+L1_cur+L2_cur,b2start,b2end,b2mode,T0,T1);

    static double thr[4096]; for(int i=0;i<4096;i++) thr[i]=-log((i+0.5)/4096.0);
    double t0=now(), tl=t0; long long rounds=0, moved=0, eq=0, stall=0, resets=0; char fn[600];
    while(now()-t0<secs){
        int m=mmin+rn(mmax-mmin+1); int S[N], inS[N]={0}, ns=0;
        setg(cur);
        int r100 = (int)(rnd()%100);
        int mode;
        if(b2mode>0 && r100 < b2mode) mode=3;
        else mode = rn(3);

        if(mode==0){ while(ns<m){ int v=rn(N); if(!inS[v]){inS[v]=1;S[ns++]=v;} } }
        else if(mode==1){
            int v=rn(N); inS[v]=1; S[ns++]=v;
            while(ns<m){ int u=S[rn(ns)], w=nb[u][rn(14)]; if(!inS[w]){inS[w]=1;S[ns++]=w;} else if(rn(8)==0){ w=rn(N); if(!inS[w]){inS[w]=1;S[ns++]=w;} } }
        } else if(mode==2){
            int tries=0;
            while(ns<m){ int u=rn(N), v=rn(N); if(u==v) continue; int d=abs(C[u][v]-(A[u][v]?1:2)); if(d<2 && ++tries<4000) continue; if(!inS[u]){inS[u]=1;S[ns++]=u;} if(ns<m&&!inS[v]){inS[v]=1;S[ns++]=v;} }
        } else {
            // Mode 3: include target block [b2start..b2end) + high-|e| vertices outside it
            for(int v=b2start; v<b2end && ns<m; v++){ inS[v]=1; S[ns++]=v; }
            int tries=0;
            while(ns<m){
                int u = b2start + rn(b2end-b2start);
                int v = rn(N);
                if(u==v || inS[v]) continue;
                int d = abs(C[u][v]-(A[u][v]?1:2));
                if(d==0 && ++tries<3000) continue;
                inS[v]=1; S[ns++]=v;
            }
        }
        double hot = T0 * (0.5 + 1.2*(rnd()%1000)/1000.0);
        int64_t rbW = 1LL<<60;
        int rbL1 = 1<<30, rbB = 1<<30, rbL2 = 1<<30;
        double T = hot;
        static int IE[800][2]; int ne=0;
        for(int a=0;a<ns;a++) for(int b=a+1;b<ns;b++) if(A[S[a]][S[b]]){ IE[ne][0]=S[a]; IE[ne][1]=S[b]; ne++; }
        if(ne<4) continue;
        // Scale W threshold for temperature (W=100 => divide by 100)
        for(int it=0;it<iters;it++){
            if((it&511)==0) T = hot * pow(T1/hot, (double)it/iters);
            int i=rn(ne), j=rn(ne); if(i==j) continue; uint64_t r=rnd();
            int x=IE[i][r&1], y=IE[i][1-(r&1)], u=IE[j][(r>>1)&1], v=IE[j][1-((r>>1)&1)];
            if(x==u||x==v||y==u||y==v||A[x][u]||A[y][v]) continue;
            int64_t E0=E_w; rem(x,y); rem(u,v); add(x,u); add(y,v);
            double dE = (double)(E_w - E0) / 100.0;
            if(dE <= T * thr[rnd()>>52]){
                IE[i][0]=x; IE[i][1]=u; IE[j][0]=y; IE[j][1]=v;
                if(L1_cur < rbL1 || (L1_cur == rbL1 && B_cur < rbB)){
                    rbL1=L1_cur; rbB=B_cur; rbL2=L2_cur; rbW=E_w; memcpy(tb,A,sizeof A);
                }
            } else {
                rem(x,u); rem(y,v); add(x,y); add(u,v);
            }
        }
        rounds++;
        if(rbL1 == (1<<30)) continue;
        // Record global best on TRUE UNWEIGHTED L1 (tie-break by B)
        if(rbL1 < bestL1 || (rbL1 == bestL1 && rbB < bestB)){
            bestL1=rbL1; bestB=rbB; bestL2=rbL2; memcpy(best,tb,sizeof best);
            snprintf(fn,sizeof fn,"%s_L1.edges",out); save(fn,best);
            fprintf(stderr,"[%s] *** NEW L1 %d (CAISc=%d L2=%d S=%d) t=%.1f r=%lld m=%d mode=%d ***\n",
                    tag,bestL1,4950-bestB,bestL2,bestB+bestL1+bestL2,now()-t0,rounds,m,mode);
            resetW(); stall=0;
        }
        if(rbL1 < curL1 || (rbL1 == curL1 && rbB < curB)){
            curL1=rbL1; curB=rbB; memcpy(cur,tb,sizeof cur); moved++; stall=0;
        } else if(rbL1 == curL1 && memcmp(cur,tb,sizeof cur)){
            curL1=rbL1; curB=rbB; memcpy(cur,tb,sizeof cur); eq++; stall++;
        } else {
            stall++;
            // Allow modest uphill move under GLS guidance
            if(rbL1 <= curL1 + 8 && rbW < (1LL<<59) && stall > 10 && (rn(10)==0)){
                curL1=rbL1; curB=rbB; memcpy(cur,tb,sizeof cur);
            }
        }
        // GLS bump on stall
        if(glsbump>0 && stall>0 && (stall % glsstall)==0){
            setg(cur);
            for(int x=0;x<N;x++) for(int y=x+1;y<N;y++){
                int d = abs(C[x][y] - (A[x][y]?1:2));
                if(d>0){
                    int nv = W[x][y] + glsbump * d;
                    if(nv > 300) nv = 300;
                    W[x][y] = W[y][x] = nv;
                } else {
                    int nv = 100 + ((W[x][y]-100)*9)/10;
                    W[x][y] = W[y][x] = nv;
                }
            }
        }
        if(glsreset>0 && (rounds % glsreset)==0){
            resetW(); curL1=bestL1; curB=bestB; memcpy(cur,best,sizeof cur); resets++;
        }
        if(now()-tl>30){
            tl=now();
            fprintf(stderr,"[%s] t=%.0f r=%lld curL1=%d bestL1=%d bestC=%d imp=%lld plat=%lld stall=%lld\n",
                    tag,tl-t0,rounds,curL1,bestL1,4950-bestB,moved,eq,stall);
        }
    }
    snprintf(fn,sizeof fn,"%s_L1.edges",out); save(fn,best);
    fprintf(stderr,"[%s] DONE bestL1=%d bestC=%d bestL2=%d rounds=%lld imp=%lld plat=%lld\n",
            tag,bestL1,4950-bestB,bestL2,rounds,moved,eq);
    return 0;
}
