// gsa: simulated annealing over unions of edge orbits of an arbitrary permutation group on 99 points.
// Only rows of A^2 for one representative per vertex orbit are maintained (C is group invariant),
// so a move costs ~100 updates instead of ~1200 for a Z/44 orbit toggle.
// usage: gsa gens=FILE [secs=600] [cycle=20] [T0=200] [T1=12] [P=60] [wb=1] [w1=1] [w2=1] [seed=1]
//        [init=FILE] [frombest=0.0] [kick=6] [out=PREFIX] [tag=..] [pool=4600]
// gens file: one generator per line, 99 integers (images of 0..98). Empty file = trivial group.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <math.h>
#include <sys/time.h>
#define N 99
#define MO 4851
#define F1 21
#define F2 42
#define MASK ((1LL<<21)-1)
static int ng; static int gen[64][N];
static int k; static int rep[N], vo[N], vsz[N];
static int no; static int osz[MO], ost[MO]; static int ep[MO][2]; static short orbof[N][N];
// per orbit: neighbour structure D(v) in CSR
static int *Doff[MO]; static unsigned char *Dv[MO];
static unsigned char on_[MO]; static unsigned char forced[MO], core_=0, usable[MO];
static int deg_[N]; static unsigned char nb[N][N]; static short posn[N][N];
static int C[N][N]; static unsigned char typ[N][N]; // typ: 0 non-adj,1 adj,2 self
static int64_t cost[3][200];
static int64_t Pk; static int dev;
static int onl[MO], pos[MO], non;
static uint64_t rs = 0x9E3779B97F4A7C15ULL;
static inline uint64_t rnd(void){ rs^=rs<<13; rs^=rs>>7; rs^=rs<<17; return rs; }
static inline int rn(int n){ return (int)(((rnd()>>32)*(uint64_t)n)>>32); }
static double now(void){ struct timeval t; gettimeofday(&t,0); return t.tv_sec+1e-6*t.tv_usec; }

static inline void bumpC(int a,int z,int s){ int c=C[a][z]; C[a][z]=c+s; Pk += (int64_t)vsz[a]*(cost[typ[a][z]][c+s]-cost[typ[a][z]][c]); }
static inline void addE(int x,int y){ posn[x][y]=deg_[x]; nb[x][deg_[x]++]=y; posn[y][x]=deg_[y]; nb[y][deg_[y]++]=x; }
static inline void delE(int x,int y){ int p=posn[x][y], l=nb[x][--deg_[x]]; nb[x][p]=l; posn[x][l]=p; p=posn[y][x]; l=nb[y][--deg_[y]]; nb[y][p]=l; posn[y][l]=p; }
static void toggle(int o){
    int on=on_[o], s=on?-1:1; const int *off=Doff[o]; const unsigned char *D=Dv[o];
    for(int a=0;a<k;a++){ int r=rep[a]; dev -= vsz[a]*abs(deg_[r]-14); }
    if(on) for(int i=ost[o];i<ost[o]+osz[o];i++) delE(ep[i][0],ep[i][1]);
    // adjacency type change on representative rows
    for(int a=0;a<k;a++){ int r=rep[a];
        for(int i=off[r];i<off[r+1];i++){ int z=D[i]; int c=C[a][z]; int nt=!on; Pk += (int64_t)vsz[a]*(cost[nt][c]-cost[typ[a][z]][c]); typ[a][z]=nt; } }
    // delta = s*(DA + AD + DD), A = graph without the orbit
    for(int a=0;a<k;a++){ int r=rep[a];
        for(int i=off[r];i<off[r+1];i++){ int y=D[i];
            for(int j=0;j<deg_[y];j++){ int w=nb[y][j]; if(w!=r) bumpC(a,w,s); }
            for(int j=off[y];j<off[y+1];j++){ int w=D[j]; if(w!=r) bumpC(a,w,s); } }
        for(int i=0;i<deg_[r];i++){ int m=nb[r][i];
            for(int j=off[m];j<off[m+1];j++){ int z=D[j]; if(z!=r) bumpC(a,z,s); } } }
    if(!on) for(int i=ost[o];i<ost[o]+osz[o];i++) addE(ep[i][0],ep[i][1]);
    for(int a=0;a<k;a++){ int r=rep[a]; dev += vsz[a]*abs(deg_[r]-14); }
    on_[o]=!on;
    if(!on){ pos[o]=non; onl[non++]=o; } else { int j=pos[o], l=onl[--non]; onl[j]=l; pos[l]=j; }
}
static void reset(void){
    memset(on_,0,sizeof on_); memset(deg_,0,sizeof deg_); memset(C,0,sizeof C); non=0; Pk=0; dev=0;
    for(int a=0;a<k;a++){ for(int z=0;z<N;z++) typ[a][z]= z==rep[a]?2:0; dev+=14*vsz[a];
        for(int z=0;z<N;z++) Pk+=(int64_t)vsz[a]*cost[typ[a][z]][0]; }
    for(int o=0;o<no;o++) if(forced[o]) toggle(o);
    non=0;
}
static inline int gB(void){ return (int)((Pk&MASK)/2); }
static inline int gL1(void){ return (int)(((Pk>>F1)&MASK)/2); }
static inline int gL2(void){ return (int)((Pk>>F2)/2); }
static void save(const char *fn,const unsigned char *g){
    FILE *f=fopen(fn,"w"); if(!f) return;
    for(int o=0;o<no;o++) if(g[o]) for(int i=ost[o];i<ost[o]+osz[o];i++) fprintf(f,"%d %d\n",ep[i][0]+1,ep[i][1]+1);
    fclose(f);
}
static void set_state(const unsigned char *g){ reset(); for(int o=0;o<no;o++) if(g[o]&&usable[o]) toggle(o); }
static int load(const char *fn,unsigned char *g){
    static char A[N][N]; memset(A,0,sizeof A); FILE *f=fopen(fn,"r"); if(!f) return 0;
    char line[256]; int x,y,mn=1000,cnt=0; static int E[6000][2];
    while(fgets(line,sizeof line,f)) if(line[0]!='#' && sscanf(line,"%d %d",&x,&y)==2){ E[cnt][0]=x;E[cnt][1]=y;cnt++; if(x<mn)mn=x; if(y<mn)mn=y; }
    fclose(f);
    for(int i=0;i<cnt;i++){ x=E[i][0]-mn; y=E[i][1]-mn; A[x][y]=A[y][x]=1; }
    for(int o=0;o<no;o++){ int c=0; for(int i=ost[o];i<ost[o]+osz[o];i++) c+=A[ep[i][0]][ep[i][1]];
        if(c && c!=osz[o]) return 0; g[o]=c>0; }
    return 1;
}
static const char *arg(int c,char **v,const char *key,const char *d){ size_t n=strlen(key); for(int i=1;i<c;i++) if(!strncmp(v[i],key,n)&&v[i][n]=='=') return v[i]+n+1; return d; }
int main(int argc,char **argv){
#define A_(k,d) arg(argc,argv,k,d)
    const char *gf=A_("gens","-"), *init=A_("init","-"), *out=A_("out","gsa"), *tag=A_("tag","gsa");
    double secs=atof(A_("secs","60")), cyc=atof(A_("cycle","20")), T0=atof(A_("T0","200")), T1=atof(A_("T1","12")), P=atof(A_("P","60"));
    double wb=atof(A_("wb","1")), w1=atof(A_("w1","1")), w2=atof(A_("w2","1")), frombest=atof(A_("frombest","0"));
    int kick=atoi(A_("kick","6")), pool=atoi(A_("pool","4600")), p2sw=atoi(A_("p2sw","500"));
    rs ^= (uint64_t)atoll(A_("seed","1"))*0xBF58476D1CE4E5B9ULL; for(int i=0;i<30;i++) rnd();
    FILE *f=fopen(gf,"r");
    if(f){ for(;;){ int i; for(i=0;i<N;i++) if(fscanf(f,"%d",&gen[ng][i])!=1) break; if(i<N) break; ng++; } fclose(f); }
    for(int c=0;c<200;c++) for(int a=0;a<2;a++){ int d=abs(c-(a?1:2)); cost[a][c]= (int64_t)(d!=0) + ((int64_t)d<<F1) + ((int64_t)(d*d)<<F2); }
    // vertex orbits
    for(int x=0;x<N;x++) vo[x]=-1;
    for(int x=0;x<N;x++) if(vo[x]<0){ int st[N],h=0,t=1; st[0]=x; vo[x]=k; while(h<t){ int y=st[h++]; for(int g=0;g<ng;g++){ int z=gen[g][y]; if(vo[z]<0){vo[z]=k; st[t++]=z;} } } rep[k]=x; vsz[k]=t; k++; }
    // edge orbits
    static char done[N][N]; int np=0;
    for(int x=0;x<N;x++) for(int y=x+1;y<N;y++){ if(done[x][y]) continue; ost[no]=np; ep[np][0]=x; ep[np][1]=y; np++; done[x][y]=done[y][x]=1;
        for(int h=ost[no];h<np;h++) for(int g=0;g<ng;g++){ int u=gen[g][ep[h][0]], v=gen[g][ep[h][1]]; if(!done[u][v]){ done[u][v]=done[v][u]=1; ep[np][0]=u; ep[np][1]=v; np++; } }
        osz[no]=np-ost[no]; no++; }
    const char *fx=A_("fix","-"); if(strcmp(fx,"-")){ core_=atoi(A_("core","15")); static unsigned char g[MO]; if(!load(fx,g)){ fprintf(stderr,"fix not invariant\n"); return 1; } memcpy(forced,g,no); }
    int maxdegorb=0;
    for(int o=0;o<no;o++){ int cnt[N]={0}; for(int i=ost[o];i<ost[o]+osz[o];i++){ orbof[ep[i][0]][ep[i][1]]=orbof[ep[i][1]][ep[i][0]]=o; cnt[ep[i][0]]++; cnt[ep[i][1]]++; }
        Doff[o]=malloc((N+1)*sizeof(int)); Dv[o]=malloc(2*osz[o]); Doff[o][0]=0; for(int v=0;v<N;v++) Doff[o][v+1]=Doff[o][v]+cnt[v];
        int fill[N]={0}; for(int i=ost[o];i<ost[o]+osz[o];i++) for(int q=0;q<2;q++){ int v=ep[i][q], u=ep[i][1-q]; Dv[o][Doff[o][v]+fill[v]++]=u; }
        for(int v=0;v<N;v++) if(cnt[v]>maxdegorb) maxdegorb=cnt[v]; }
    // orbits usable: an orbit giving some vertex more than 14 neighbours is never used
    static int ul[MO]; int nu=0;
    static int byv[N][MO], nbv[N]; static int tl[MO], tstart[MO], tcnt[MO], typ_[MO]; static int tid[N][N]; int nt=0; memset(tid,-1,sizeof tid);
    for(int o=0;o<no;o++){ int ok=1; for(int v=0;v<N;v++) if(Doff[o][v+1]-Doff[o][v]>14) ok=0; for(int i=ost[o];i<ost[o]+osz[o];i++) if(ep[i][0]<core_||ep[i][1]<core_) ok=0; usable[o]=ok; if(!ok) continue; ul[nu++]=o;
        int a=vo[ep[ost[o]][0]], b=vo[ep[ost[o]][1]]; if(a>b){int t=a;a=b;b=t;} if(tid[a][b]<0) tid[a][b]=nt++; typ_[o]=tid[a][b]; tcnt[typ_[o]]++;
        byv[a][nbv[a]++]=o; if(b!=a) byv[b][nbv[b]++]=o; }
    { int acc=0; for(int t=0;t<nt;t++){ tstart[t]=acc; acc+=tcnt[t]; tcnt[t]=0; } for(int i=0;i<nu;i++){ int o=ul[i]; tl[tstart[typ_[o]]+tcnt[typ_[o]]++]=o; } }
    fprintf(stderr,"[%s] ng=%d vorb=%d orbits=%d usable=%d maxmult=%d\n",tag,ng,k,no,nu,maxdegorb);
    static unsigned char gS[MO],gC[MO],gL[MO],gQ[MO],g0[MO],cycg[MO];
    int bS=1<<30,bB=1<<30,bl1=1<<30,bl2=1<<30, dirty=0, have0=0, ncyc=0, npool=0;
    if(strcmp(init,"-")){ if(!load(init,g0)){ fprintf(stderr,"init not invariant\n"); return 1; } have0=1; }
    double t0=now(), tc=t0, T=T0, tsave=t0, E=0; long long it=0; static double thr[4096]; for(int i=0;i<4096;i++) thr[i]=-log((i+0.5)/4096.0);
    int fresh=1; int cycS=1<<30; char fn[600];
    #define OBJ() (wb*(double)(Pk&MASK)*0.5 + w1*(double)((Pk>>F1)&MASK)*0.5 + w2*(double)(Pk>>F2)*0.5 + P*dev)
    int R=atoi(A_("R","12")), block=atoi(A_("block","20000")); static unsigned char rep_[64][MO]; int who[64]; double Tl[64]; long long nx=0, nacc=0; int cur=0, sweep=0;
    for(int i=0;i<R;i++){ Tl[i]=T1*pow(T0/T1,(double)i/(R-1)); who[i]=i; }
    static unsigned char isinit[64];
    for(int i=0;i<R;i++){ if(have0 && i<R/2) memcpy(rep_[i],g0,no); else { reset(); for(int tr=0;tr<40000&&dev;tr++){ int o=ul[rn(nu)], d0=dev; if(on_[o]) continue; toggle(o); if(dev>=d0) toggle(o); } memcpy(rep_[i],on_,no); } }
    double Et[64]; set_state(rep_[who[0]]); T=Tl[0]; E=OBJ(); long long inblk=0; int lev=0; fresh=0;
    for(;;){
        if(inblk>=block){
            memcpy(rep_[who[lev]],on_,no); Et[lev]=E; inblk=0; lev++;
            if(lev==R){ lev=0; sweep++; for(int i=(sweep&1);i+1<R;i+=2){ nx++; double d=(Et[i]-Et[i+1])*(1.0/Tl[i]-1.0/Tl[i+1]); if(d>=0 || d > -thr[rnd()>>52]){ int t=who[i];who[i]=who[i+1];who[i+1]=t; double e=Et[i];Et[i]=Et[i+1];Et[i+1]=e; nacc++; } }
                if(now()-tc>30){ tc=now(); fprintf(stderr,"[%s] t=%.0f sweeps=%d swaps=%lld/%lld best=%d E0=%.0f Ehot=%.0f\n",tag,tc-t0,sweep,nacc,nx,bS,Et[0],Et[R-1]); } }
            set_state(rep_[who[lev]]); T=Tl[lev]; E=OBJ();
        }
        inblk++;
        if(fresh){
            if(ncyc && cycS<=pool && npool<400){ snprintf(fn,sizeof fn,"%s_pool%03d_%d.edges",out,npool++,cycS); save(fn,cycg); }
            if(ncyc) fprintf(stderr,"[%s] cyc %d t=%.0f cycbest=%d best=%d it=%lld\n",tag,ncyc,now()-t0,cycS==(1<<30)?-1:cycS,bS,it);
            cycS=1<<30; ncyc++;
            if(have0 && ncyc==1) set_state(g0);
            else if(bS<(1<<30) && (rnd()%1000)<1000*frombest){ set_state(gS); for(int q=0;q<kick;q++) toggle(ul[rn(nu)]); }
            else { reset(); for(int tr=0;tr<40000&&dev;tr++){ int o=ul[rn(nu)], d0=dev; if(on_[o]) continue; toggle(o); if(dev>=d0) toggle(o); } }
            fresh=0; tc=now(); T=T0; E=OBJ();
            if(!dev){ int B=gB(),l1=gL1(),l2=gL2(),S=B+l1+l2; if(S<cycS){cycS=S; if(S<=pool) memcpy(cycg,on_,no);} if(S<bS){bS=S; memcpy(gS,on_,no); dirty=1;} if(B<bB){bB=B; memcpy(gC,on_,no);} if(l1<bl1){bl1=l1; memcpy(gL,on_,no);} if(l2<bl2){bl2=l2; memcpy(gQ,on_,no);} }
        }
        if((it&1023)==0){
            double t=now(); if(t-t0>secs) break;
            
            if(dirty && t-tsave>3){ snprintf(fn,sizeof fn,"%s_S.edges",out); save(fn,gS); snprintf(fn,sizeof fn,"%s_C.edges",out); save(fn,gC);
                snprintf(fn,sizeof fn,"%s_L1.edges",out); save(fn,gL); snprintf(fn,sizeof fn,"%s_L2.edges",out); save(fn,gQ); dirty=0; tsave=t; }
        }
        it++;
        int a=-1,b=-1,c=-1,d=-1; unsigned r=rnd()&31;
        if(non>1 && (rnd()%1000)<p2sw){ // 2-switch: remove orbits of edges xy,uv; add orbits of xu,yv
            a=onl[rn(non)]; c=onl[rn(non)]; int i=ost[a]+rn(osz[a]), j=ost[c]+rn(osz[c]), q=rnd()&1, w=rnd()&1;
            int x=ep[i][q], y=ep[i][1-q], u=ep[j][w], v=ep[j][1-w];
            if(a==c||x==u||y==v) continue; b=orbof[x][u]; d=orbof[y][v]; if(on_[b]||on_[d]||b==d||!usable[b]||!usable[d]) continue;
        }
        else if(r<4 || non==0) a=ul[rn(nu)];
        else { a=onl[rn(non)];
            if(r<10){ int i=ost[a]+rn(osz[a]); int v=vo[ep[i][rnd()&1]]; b=byv[v][rn(nbv[v])]; }
            else b=tl[tstart[typ_[a]]+rn(tcnt[typ_[a]])];
            if(on_[b]) continue;
            if(r>=28){ // orbit-level 2-switch: also remove c, add d
                c=onl[rn(non)]; if(c==a) continue; d=tl[tstart[typ_[c]]+rn(tcnt[typ_[c]])]; if(on_[d]||d==b) continue; }
        }
        toggle(a); if(b>=0) toggle(b); if(c>=0){ toggle(c); toggle(d); }
        double E1=OBJ();
        if(E1-E <= T*thr[rnd()>>52]){
            E=E1;
            if(!dev){
                int B=gB(), l1=gL1(), l2=gL2(), S=B+l1+l2;
                if(S<cycS && S<=pool){ cycS=S; if(npool<60 && S>bS){ snprintf(fn,sizeof fn,"%s_pool%03d_%d.edges",out,npool++,S); save(fn,on_);} }
                if(S<bS){ bS=S; memcpy(gS,on_,no); dirty=1; fprintf(stderr,"[%s] NEW S %d (CAISc=%d L1=%d L2=%d) t=%.1f\n",tag,S,4950-B,l1,l2,now()-t0); }
                if(B<bB){ bB=B; memcpy(gC,on_,no); dirty=1; }
                if(l1<bl1){ bl1=l1; memcpy(gL,on_,no); dirty=1; }
                if(l2<bl2){ bl2=l2; memcpy(gQ,on_,no); dirty=1; }
            }
        } else { if(c>=0){ toggle(d); toggle(c); } if(b>=0) toggle(b); toggle(a); }
    }
    snprintf(fn,sizeof fn,"%s_S.edges",out); save(fn,gS); snprintf(fn,sizeof fn,"%s_C.edges",out); save(fn,gC);
    snprintf(fn,sizeof fn,"%s_L1.edges",out); save(fn,gL); snprintf(fn,sizeof fn,"%s_L2.edges",out); save(fn,gQ);
    fprintf(stderr,"[%s] DONE S=%d CAISc=%d L1=%d L2=%d it=%lld cycles=%d\n",tag,bS,4950-bB,bl1,bl2,it,ncyc);
    return 0;
}
