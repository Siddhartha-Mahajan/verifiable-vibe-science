// lns: ruin-and-recreate in free space. From a 14-regular start, pick a vertex set S of size m, anneal
// degree-preserving 2-switches whose 4 vertices lie in S (SCORE objective), keep the result if not worse.
// usage: lns init=FILE [secs=600] [mmin=12] [mmax=45] [iters=200000] [T0=40] [T1=4] [seed=1] [out=PREFIX] [drift=2]
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <math.h>
#include <sys/time.h>
#define N 99
static unsigned char A[N][N]; static int nb[N][14], pn[N][N]; static int C[N][N];
static int cost[2][64];
static int E;
static uint64_t rs=0x9E3779B97F4A7C15ULL;
static inline uint64_t rnd(void){ rs^=rs<<13; rs^=rs>>7; rs^=rs<<17; return rs; }
static inline int rn(int n){ return (int)(((rnd()>>32)*(uint64_t)n)>>32); }
static double now(void){ struct timeval t; gettimeofday(&t,0); return t.tv_sec+1e-6*t.tv_usec; }
static inline void bump(int x,int z,int s){ int c=C[x][z]; E+=cost[A[x][z]][c+s]-cost[A[x][z]][c]; C[x][z]=C[z][x]=c+s; }
static int deg[N];
static void rem(int x,int y){
    E+=cost[0][C[x][y]]-cost[1][C[x][y]]; A[x][y]=A[y][x]=0;
    for(int q=0;q<2;q++){ int a=q?y:x,b=q?x:y; int p=pn[a][b], l=nb[a][--deg[a]]; nb[a][p]=l; pn[a][l]=p; }
    for(int i=0;i<deg[y];i++) bump(x,nb[y][i],-1);
    for(int i=0;i<deg[x];i++) bump(y,nb[x][i],-1);
}
static void add(int x,int y){
    for(int i=0;i<deg[y];i++) bump(x,nb[y][i],1);
    for(int i=0;i<deg[x];i++) bump(y,nb[x][i],1);
    E+=cost[1][C[x][y]]-cost[0][C[x][y]]; A[x][y]=A[y][x]=1;
    pn[x][y]=deg[x]; nb[x][deg[x]++]=y; pn[y][x]=deg[y]; nb[y][deg[y]++]=x;
}
static void setg(unsigned char G[N][N]){
    memset(A,0,sizeof A); memset(C,0,sizeof C); memset(deg,0,sizeof deg); E=0;
    for(int x=0;x<N;x++) for(int y=x+1;y<N;y++) E+=cost[0][0];
    for(int x=0;x<N;x++) for(int y=x+1;y<N;y++) if(G[x][y]) add(x,y);
}
static void save(const char *fn,unsigned char G[N][N]){ FILE *f=fopen(fn,"w"); if(!f)return; for(int x=0;x<N;x++) for(int y=x+1;y<N;y++) if(G[x][y]) fprintf(f,"%d %d\n",x+1,y+1); fclose(f); }
static const char *arg(int c,char **v,const char *k,const char *d){ size_t n=strlen(k); for(int i=1;i<c;i++) if(!strncmp(v[i],k,n)&&v[i][n]=='=') return v[i]+n+1; return d; }
int main(int argc,char **argv){
#define A_(k,d) arg(argc,argv,k,d)
    const char *init=A_("init","-"), *out=A_("out","lns");
    double secs=atof(A_("secs","60")), T0=atof(A_("T0","40")), T1=atof(A_("T1","4"));
    int mmin=atoi(A_("mmin","12")), mmax=atoi(A_("mmax","45")), iters=atoi(A_("iters","30000")), drift=atoi(A_("drift","2"));
    rs^=(uint64_t)atoll(A_("seed","1"))*0xBF58476D1CE4E5B9ULL; for(int i=0;i<30;i++) rnd();
    for(int a=0;a<2;a++) for(int c=0;c<64;c++){ int d=abs(c-(a?1:2)); cost[a][c]=(d!=0)+d+d*d; }
    static unsigned char G0[N][N], cur[N][N], best[N][N], tb[N][N];
    FILE *f=fopen(init,"r"); if(!f){perror(init);return 1;} { char line[128]; int x,y,cnt=0,mn=1000; static int Ed[2000][2];
        while(fgets(line,sizeof line,f)) if(line[0]!='#'&&sscanf(line,"%d %d",&x,&y)==2){Ed[cnt][0]=x;Ed[cnt][1]=y;cnt++; if(x<mn)mn=x; if(y<mn)mn=y;}
        for(int i=0;i<cnt;i++){ x=Ed[i][0]-mn; y=Ed[i][1]-mn; G0[x][y]=G0[y][x]=1; } } fclose(f);
    setg(G0); for(int x=0;x<N;x++) if(deg[x]!=14){fprintf(stderr,"not regular\n");return 1;}
    int curE=E, bestE=E, start=E; memcpy(cur,A,sizeof A); memcpy(best,A,sizeof A);
    fprintf(stderr,"start SCORE %d\n",E);
    static double thr[4096]; for(int i=0;i<4096;i++) thr[i]=-log((i+0.5)/4096.0);
    double t0=now(), tl=t0; long long rounds=0, moved=0, eq=0, stall=0; int near=1<<30, npool=0; char fn[600];
    while(now()-t0<secs){
        int m=mmin+rn(mmax-mmin+1); int S[N], inS[N]={0}, ns=0;
        setg(cur);
        int mode=rn(3);
        if(mode==0){ while(ns<m){ int v=rn(N); if(!inS[v]){inS[v]=1;S[ns++]=v;} } }
        else if(mode==1){ // grow along edges from a random vertex
            int v=rn(N); inS[v]=1; S[ns++]=v; while(ns<m){ int u=S[rn(ns)], w=nb[u][rn(14)]; if(!inS[w]){inS[w]=1;S[ns++]=w;} else if(rn(8)==0){ w=rn(N); if(!inS[w]){inS[w]=1;S[ns++]=w;} } } }
        else { // vertices of badly wrong pairs
            int tries=0; while(ns<m){ int u=rn(N), v=rn(N); if(u==v) continue; int d=abs(C[u][v]-(A[u][v]?1:2)); if(d<2 && ++tries<4000) continue; if(!inS[u]){inS[u]=1;S[ns++]=u;} if(ns<m&&!inS[v]){inS[v]=1;S[ns++]=v;} } }
        double hot=T0*(0.5+1.5*(rnd()%1000)/1000.0);
        int rb=1<<30; double T=hot;
        static int IE[800][2]; int ne=0; for(int a=0;a<ns;a++) for(int b=a+1;b<ns;b++) if(A[S[a]][S[b]]){ IE[ne][0]=S[a]; IE[ne][1]=S[b]; ne++; }
        if(ne<4) continue;
        for(int it=0;it<iters;it++){
            if((it&511)==0) T=hot*pow(T1/hot,(double)it/iters);
            int i=rn(ne), j=rn(ne); if(i==j) continue; uint64_t r=rnd();
            int x=IE[i][r&1], y=IE[i][1-(r&1)], u=IE[j][(r>>1)&1], v=IE[j][1-((r>>1)&1)];
            if(x==u||x==v||y==u||y==v||A[x][u]||A[y][v]) continue;
            int E0=E; rem(x,y); rem(u,v); add(x,u); add(y,v);
            if(E-E0<=T*thr[rnd()>>52]){ IE[i][0]=x; IE[i][1]=u; IE[j][0]=y; IE[j][1]=v; if(E<rb){ rb=E; memcpy(tb,A,sizeof A); } }
            else { rem(x,u); rem(y,v); add(x,y); add(u,v); }
        }
        rounds++;
        if(rb==(1<<30)) continue;
        if(rb<curE){ curE=rb; memcpy(cur,tb,sizeof cur); moved++; stall=0; }
        else if(rb==curE){ if(memcmp(cur,tb,sizeof cur)){ eq++; memcpy(cur,tb,sizeof cur);} stall++; }
        else { stall++; if(stall>300*drift && rb<bestE*1.02){ curE=rb; memcpy(cur,tb,sizeof cur); stall=0; } }
        if(rb<bestE){ bestE=rb; memcpy(best,tb,sizeof best); snprintf(fn,sizeof fn,"%s_S.edges",out); save(fn,best); fprintf(stderr,"NEW best %d t=%.1f m=%d mode=%d\n",bestE,now()-t0,m,mode); }
        else if(rb!=curE && rb<near && rb<=bestE*1.1 && npool<6){ near=rb; snprintf(fn,sizeof fn,"%s_near%d_%d.edges",out,npool++,rb); save(fn,tb); }
        if(stall>3000*drift){ curE=bestE; memcpy(cur,best,sizeof cur); stall=0; }
        if(now()-tl>30){ tl=now(); fprintf(stderr,"t=%.0f rounds=%lld cur=%d best=%d improved=%lld plateau=%lld\n",tl-t0,rounds,curE,bestE,moved,eq); }
    }
    snprintf(fn,sizeof fn,"%s_S.edges",out); save(fn,best); snprintf(fn,sizeof fn,"%s_cur.edges",out); save(fn,cur);
    fprintf(stderr,"DONE start=%d best=%d cur=%d rounds=%lld improved=%lld plateau=%lld\n",start,bestE,curE,rounds,moved,eq);
    return 0;
}
