// pt_free_l1: Parallel Tempering + GLS over degree-preserving 2-switches in FREE space (no symmetry!).
// Objective per pair: cost(d) = d + epsB*(d!=0)  (default epsB=0.01: L1 first, max CAISc tie-breaker).
// Can start from random 14-regular graph OR warm-start from any valid 14-regular graph (e.g. z44_3839 / g42b).
// Fast: ~2M 2-switches/s on Apple Silicon!
// usage: pt_free_l1 [init=FILE] [secs=300] [R=16] [T0=8.0] [T1=0.25] [block=40000]
//                   [epsB=0.01] [glsevery=10] [glsbump=0.15] [glsdecay=0.95] [glscap=3.0] [seed=1] [out=PREFIX]
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <math.h>
#include <sys/time.h>

#define N 99
#define NE 693

typedef struct {
    unsigned char A[N][N];
    int nb[N][14], pn[N][N];
    int C[N][N];
    int E[NE][2];
    int L1, B, L2;
    double Ew;
} State;

static double W[N][N];
static double costU[2][64];
static uint64_t rs = 0x9E3779B97F4A7C15ULL;
static inline uint64_t rnd(void){ rs^=rs<<13; rs^=rs>>7; rs^=rs<<17; return rs; }
static inline int rn(int n){ return (int)(((rnd()>>32)*(uint64_t)n)>>32); }
static double now(void){ struct timeval t; gettimeofday(&t,0); return t.tv_sec+1e-6*t.tv_usec; }

static inline int cB(int a,int c){ return c!=(a?1:2); }
static inline int cL1(int a,int c){ return abs(c-(a?1:2)); }
static inline int cL2(int a,int c){ int d=c-(a?1:2); return d*d; }

static inline void bump(State *S, int x, int z, int s){
    int a=S->A[x][z], c=S->C[x][z], nc=c+s;
    S->Ew += W[x][z] * (costU[a][nc] - costU[a][c]);
    S->L1 += cL1(a,nc) - cL1(a,c);
    S->B  += cB(a,nc)  - cB(a,c);
    S->L2 += cL2(a,nc) - cL2(a,c);
    S->C[x][z] = S->C[z][x] = nc;
}
static int deg_tmp[N];
static void rebuild_state(State *S){
    memset(S->C, 0, sizeof(S->C));
    memset(deg_tmp, 0, sizeof(deg_tmp));
    S->L1=0; S->B=0; S->L2=0; S->Ew=0.0;
    int ne=0;
    for(int x=0;x<N;x++) for(int y=x+1;y<N;y++){
        if(S->A[x][y]){
            S->E[ne][0]=x; S->E[ne][1]=y; ne++;
            S->pn[x][y]=deg_tmp[x]; S->nb[x][deg_tmp[x]++]=y;
            S->pn[y][x]=deg_tmp[y]; S->nb[y][deg_tmp[y]++]=x;
        }
    }
    for(int x=0;x<N;x++) for(int y=x+1;y<N;y++){
        int c=0;
        for(int i=0;i<14;i++) if(S->A[y][S->nb[x][i]]) c++;
        S->C[x][y]=S->C[y][x]=c;
        int a=S->A[x][y];
        S->Ew += W[x][y]*costU[a][c];
        S->L1 += cL1(a,c); S->B += cB(a,c); S->L2 += cL2(a,c);
    }
}
static void rem_fast(State *S, int x, int y){
    int c=S->C[x][y];
    S->Ew += W[x][y]*(costU[0][c]-costU[1][c]);
    S->L1 += cL1(0,c)-cL1(1,c);
    S->B  += cB(0,c)-cB(1,c);
    S->L2 += cL2(0,c)-cL2(1,c);
    S->A[x][y]=S->A[y][x]=0;
    // swap with index 13 (degree is always 14 before rem, 13 after first rem)
    // track via deg_tmp
    int px=S->pn[x][y], lx=S->nb[x][--deg_tmp[x]]; S->nb[x][px]=lx; S->pn[x][lx]=px;
    int py=S->pn[y][x], ly=S->nb[y][--deg_tmp[y]]; S->nb[y][py]=ly; S->pn[y][ly]=py;
    for(int i=0;i<deg_tmp[y];i++) bump(S, x, S->nb[y][i], -1);
    for(int i=0;i<deg_tmp[x];i++) bump(S, y, S->nb[x][i], -1);
}
static void add_fast(State *S, int x, int y){
    for(int i=0;i<deg_tmp[y];i++) bump(S, x, S->nb[y][i], 1);
    for(int i=0;i<deg_tmp[x];i++) bump(S, y, S->nb[x][i], 1);
    int c=S->C[x][y];
    S->Ew += W[x][y]*(costU[1][c]-costU[0][c]);
    S->L1 += cL1(1,c)-cL1(0,c);
    S->B  += cB(1,c)-cB(0,c);
    S->L2 += cL2(1,c)-cL2(0,c);
    S->A[x][y]=S->A[y][x]=1;
    S->pn[x][y]=deg_tmp[x]; S->nb[x][deg_tmp[x]++]=y;
    S->pn[y][x]=deg_tmp[y]; S->nb[y][deg_tmp[y]++]=x;
}
static int load_graph(const char *fn, unsigned char G[N][N]){
    memset(G, 0, sizeof(unsigned char)*N*N);
    FILE *f=fopen(fn,"r"); if(!f) return 0;
    char line[128]; int x,y,cnt=0,mn=1000; static int Ed[2000][2];
    while(fgets(line,sizeof line,f)) if(line[0]!='#' && sscanf(line,"%d %d",&x,&y)==2){ Ed[cnt][0]=x;Ed[cnt][1]=y;cnt++; if(x<mn)mn=x; if(y<mn)mn=y; }
    fclose(f);
    for(int i=0;i<cnt;i++){ x=Ed[i][0]-mn; y=Ed[i][1]-mn; G[x][y]=G[y][x]=1; }
    return cnt==NE;
}
static void random_14reg(unsigned char G[N][N]){
    // Start from circulant 14-regular and do 20,000 random 2-switches!
    memset(G, 0, sizeof(unsigned char)*N*N);
    int E[NE][2], ne=0;
    for(int i=0;i<N;i++) for(int d=1;d<=7;d++){ int j=(i+d)%N; G[i][j]=G[j][i]=1; E[ne][0]=i; E[ne][1]=j; ne++; }
    for(int s=0;s<30000;s++){
        int i=rn(NE), j=rn(NE); if(i==j) continue; uint64_t r=rnd();
        int x=E[i][r&1], y=E[i][1-(r&1)], u=E[j][(r>>1)&1], v=E[j][1-((r>>1)&1)];
        if(x==u||x==v||y==u||y==v||G[x][u]||G[y][v]) continue;
        G[x][y]=G[y][x]=0; G[u][v]=G[v][u]=0; G[x][u]=G[u][x]=1; G[y][v]=G[v][y]=1;
        E[i][0]=x; E[i][1]=u; E[j][0]=y; E[j][1]=v;
    }
}
static void save(const char *fn, unsigned char G[N][N]){
    FILE *f=fopen(fn,"w"); if(!f) return;
    for(int x=0;x<N;x++) for(int y=x+1;y<N;y++) if(G[x][y]) fprintf(f,"%d %d\n",x+1,y+1);
    fclose(f);
}
static const char *arg(int c,char **v,const char *k,const char *d){ size_t n=strlen(k); for(int i=1;i<c;i++) if(!strncmp(v[i],k,n)&&v[i][n]=='=') return v[i]+n+1; return d; }

int main(int argc, char **argv){
#define A_(k,d) arg(argc,argv,k,d)
    const char *init=A_("init","-"), *out=A_("out","ptfree"), *tag=A_("tag","ptfree");
    double secs=atof(A_("secs","300")), T0=atof(A_("T0","8.0")), T1=atof(A_("T1","0.25"));
    double epsB=atof(A_("epsB","0.01")), eps2=atof(A_("eps2","0.0"));
    int R=atoi(A_("R","16")), block=atoi(A_("block","40000"));
    int glsevery=atoi(A_("glsevery","10")), glsreset=atoi(A_("glsreset","25"));
    double glsbump=atof(A_("glsbump","0.15")), glsdecay=atof(A_("glsdecay","0.95")), glscap=atof(A_("glscap","3.0"));
    rs ^= (uint64_t)atoll(A_("seed","1"))*0xBF58476D1CE4E5B9ULL; for(int i=0;i<30;i++) rnd();
    for(int a=0;a<2;a++) for(int c=0;c<64;c++){ int d=abs(c-(a?1:2)); costU[a][c] = (double)d + epsB*(d!=0) + eps2*(d*d); }
    for(int i=0;i<N;i++) for(int j=0;j<N;j++) W[i][j]=1.0;

    static unsigned char G0[N][N], bestL1G[N][N], bestCG[N][N], bestSG[N][N];
    int have0=0;
    if(strcmp(init,"-")){ if(!load_graph(init, G0)){ fprintf(stderr,"bad init\n"); return 1; } have0=1; }

    static State rep[32]; int who[32]; double Tl[32], Et[32];
    int bL1=1<<30, bB=1<<30, bS=1<<30, bL2=1<<30;
    for(int i=0;i<R;i++){
        Tl[i] = T1 * pow(T0/T1, (double)i/(R-1)); who[i]=i;
        if(have0 && i < R/2) memcpy(rep[i].A, G0, N*N);
        else random_14reg(rep[i].A);
        rebuild_state(&rep[i]); Et[i]=rep[i].Ew;
        int S=rep[i].B+rep[i].L1+rep[i].L2;
        if(rep[i].L1<bL1){ bL1=rep[i].L1; memcpy(bestL1G,rep[i].A,N*N); }
        if(rep[i].B<bB){ bB=rep[i].B; memcpy(bestCG,rep[i].A,N*N); }
        if(S<bS){ bS=S; bL2=rep[i].L2; memcpy(bestSG,rep[i].A,N*N); }
    }
    fprintf(stderr,"[%s] FREE-PT-L1 R=%d T=[%.2f..%.2f] epsB=%.3f eps2=%.3f initL1=%d initC=%d initS=%d\n",
            tag,R,T0,T1,epsB,eps2,bL1,4950-bB,bS);
    double thr[4096]; for(int i=0;i<4096;i++) thr[i]=-log((i+0.5)/4096.0);
    double t0=now(), tc=t0; int sweep=0; long long it=0;
    int dirty=0; char fn[600];

    for(;;){
        for(int lev=0;lev<R;lev++){
            State *S = &rep[who[lev]];
            double T = Tl[lev];
            for(int i=0;i<N;i++) deg_tmp[i]=14;
            for(int s=0;s<block;s++){
                int i=rn(NE), j=rn(NE); if(i==j) continue; uint64_t r=rnd();
                int x=S->E[i][r&1], y=S->E[i][1-(r&1)], u=S->E[j][(r>>1)&1], v=S->E[j][1-((r>>1)&1)];
                if(x==u||x==v||y==u||y==v||S->A[x][u]||S->A[y][v]) continue;
                double E0=S->Ew;
                rem_fast(S,x,y); rem_fast(S,u,v); add_fast(S,x,u); add_fast(S,y,v);
                if(S->Ew - E0 <= T * thr[rnd()>>52]){
                    S->E[i][0]=x; S->E[i][1]=u; S->E[j][0]=y; S->E[j][1]=v;
                    int sc = S->B+S->L1+S->L2;
                    if(S->L1<bL1){ bL1=S->L1; memcpy(bestL1G,S->A,N*N); dirty=1; fprintf(stderr,"[%s] NEW L1 %d (CAISc=%d L2=%d S=%d) t=%.1f\n",tag,bL1,4950-S->B,S->L2,sc,now()-t0); }
                    if(S->B<bB){ bB=S->B; memcpy(bestCG,S->A,N*N); dirty=1; }
                    if(sc<bS){ bS=sc; bL2=S->L2; memcpy(bestSG,S->A,N*N); dirty=1; }
                } else {
                    rem_fast(S,x,u); rem_fast(S,y,v); add_fast(S,x,y); add_fast(S,u,v);
                }
            }
            Et[lev]=S->Ew; it+=block;
        }
        sweep++;
        for(int i=(sweep&1);i+1<R;i+=2){
            double d=(Et[i]-Et[i+1])*(1.0/Tl[i]-1.0/Tl[i+1]);
            if(d>=0 || d>-thr[rnd()>>52]){ int t=who[i]; who[i]=who[i+1]; who[i+1]=t; double e=Et[i]; Et[i]=Et[i+1]; Et[i+1]=e; }
        }
        if(glsbump>0 && (sweep%glsevery)==0){
            if(glsreset>0 && (sweep%(glsevery*glsreset))==0){
                for(int i=0;i<N;i++) for(int j=0;j<N;j++) W[i][j]=1.0;
            } else {
                State *C0 = &rep[who[0]];
                for(int x=0;x<N;x++) for(int y=x+1;y<N;y++){
                    int d = abs(C0->C[x][y] - (C0->A[x][y]?1:2));
                    if(d>0){ double nv=W[x][y]+glsbump*d; W[x][y]=W[y][x]=nv>glscap?glscap:nv; }
                    else { double nv=1.0+glsdecay*(W[x][y]-1.0); W[x][y]=W[y][x]=nv<1.0?1.0:nv; }
                }
            }
            for(int lev=0;lev<R;lev++){ rebuild_state(&rep[who[lev]]); Et[lev]=rep[who[lev]].Ew; }
        }
        double t=now();
        if(dirty){ snprintf(fn,sizeof fn,"%s_L1.edges",out); save(fn,bestL1G); snprintf(fn,sizeof fn,"%s_C.edges",out); save(fn,bestCG); dirty=0; }
        if(t-tc>30){ tc=t; fprintf(stderr,"[%s] t=%.0f sw=%d bL1=%d bC=%d bS=%d cur0=%d curR=%d\n",tag,t-t0,sweep,bL1,4950-bB,bS,rep[who[0]].L1,rep[who[R-1]].L1); }
        if(t-t0>secs) break;
    }
    snprintf(fn,sizeof fn,"%s_L1.edges",out); save(fn,bestL1G);
    snprintf(fn,sizeof fn,"%s_C.edges",out); save(fn,bestCG);
    snprintf(fn,sizeof fn,"%s_S.edges",out); save(fn,bestSG);
    fprintf(stderr,"[%s] DONE L1=%d CAISc=%d S=%d it=%lld\n",tag,bL1,4950-bB,bS,it);
    return 0;
}
