// pt_gls_l1: Parallel Tempering + Guided Local Search (GLS) over edge orbits of a permutation group
// on 99 points, with configurable L1-first surrogate objective and delta-dev=0 compound moves.
//
// Default objective per pair: cost(d) = wL1*d + epsB*(d!=0) + eps2*d*d   (d = |C_ij - target_ij|)
//   Default: wL1=1.0, epsB=0.01, eps2=0.0 (concave lexicographic: min L1, then max CAISc / min B).
//   Always saves and reports TRUE UNWEIGHTED metrics (L1, B, CAISc, L2SQ, SCORE).
//
// Compound delta-dev=0 moves (when the group has matching/bipartite orbits):
//   - 1-for-2 / 2-for-1 internal trade on vertex orbit a: 1 deg-2 orbit <-> 2 deg-1 orbits.
//   - 3-orbit cross-block shift on equal-size orbits (a,b): (m_a, m_b, bip_ab) with on(m_a)=on(m_b)!=on(bip_ab).
//
// Extra options:
//   wL1=1.0 epsB=0.01 eps2=0.0 P=25 T0=110 T1=1.5 R=16 block=20000
//   glsevery=15 glsbump=0.15 glsdecay=0.95 glscap=4.0 glsreset=20
//   pcomp=20 (percent of proposals attempting compound delta-dev=0 moves)
//   init=FILE fix=FILE core=15 seed=1 secs=90 out=PREFIX tag=NAME
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <math.h>
#include <sys/time.h>

#define N 99
#define MO 4851
static int ng, gen[64][N];
static int k, rep[N], vo[N], vsz[N];
static int no, osz[MO], ost[MO], ep[MO][2];
static int *Doff[MO]; static unsigned char *Dv[MO];
static unsigned char on_[MO], forced[MO], usable[MO];
static int core_ = 0;
static int deg_[N]; static unsigned char nb[N][N]; static short posn[N][N];
static int C[N][N]; static unsigned char typ[N][N];
static double costU[3][200];  // unweighted surrogate per pair
static double Wpair[N][N];    // dynamic GLS weights per rep-row pair (a, z)
static int B_cur, L1_cur, L2_cur; // doubled exact unweighted sums
static double E_w;                // doubled weighted surrogate energy
static int dev;
static int onl[MO], pos[MO], non;
static double Pdeg = 25.0;

// Compound move structures
static int int1[N][200], nint1[N];   // internal deg-1 orbits on vertex orbit a
static int int2[N][200], nint2[N];   // internal deg-2 orbits on vertex orbit a
static int bip11[N][N][200], nbip11[N][N]; // bipartite deg-(1,1) orbits between a < b
static int trade_orbs[N], ntrade = 0;      // vertex orbits with nint2>=1 && nint1>=2
static int shift_pairs[N*N][2], nshift = 0; // (a,b) with a<b, vsz[a]==vsz[b], nint1[a]>0, nint1[b]>0, nbip11[a][b]>0

static uint64_t rs = 0x9E3779B97F4A7C15ULL;
static inline uint64_t rnd(void){ rs^=rs<<13; rs^=rs>>7; rs^=rs<<17; return rs; }
static inline int rn(int n){ return (int)(((rnd()>>32)*(uint64_t)n)>>32); }
static double now(void){ struct timeval t; gettimeofday(&t,0); return t.tv_sec+1e-6*t.tv_usec; }

static inline int cB(int t, int c){ return t==2 ? 0 : (c != (t?1:2)); }
static inline int cL1(int t, int c){ return t==2 ? 0 : abs(c - (t?1:2)); }
static inline int cL2(int t, int c){ if(t==2) return 0; int d=c-(t?1:2); return d*d; }

static inline void bumpC(int a,int z,int s){
    int t=typ[a][z], c=C[a][z], nc=c+s; C[a][z]=nc;
    int wz=vsz[a];
    double du = costU[t][nc] - costU[t][c];
    E_w += wz * Wpair[a][z] * du;
    B_cur  += wz * (cB(t,nc)  - cB(t,c));
    L1_cur += wz * (cL1(t,nc) - cL1(t,c));
    L2_cur += wz * (cL2(t,nc) - cL2(t,c));
}
static inline void addE(int x,int y){ posn[x][y]=deg_[x]; nb[x][deg_[x]++]=y; posn[y][x]=deg_[y]; nb[y][deg_[y]++]=x; }
static inline void delE(int x,int y){ int p=posn[x][y], l=nb[x][--deg_[x]]; nb[x][p]=l; posn[x][l]=p; p=posn[y][x]; l=nb[y][--deg_[y]]; nb[y][p]=l; posn[y][l]=p; }

static void toggle(int o){
    int on=on_[o], s=on?-1:1; const int *off=Doff[o]; const unsigned char *D=Dv[o];
    for(int a=0;a<k;a++) dev -= vsz[a]*abs(deg_[rep[a]]-14);
    if(on) for(int i=ost[o];i<ost[o]+osz[o];i++) delE(ep[i][0],ep[i][1]);
    for(int a=0;a<k;a++){ int r=rep[a], wz=vsz[a];
        for(int i=off[r];i<off[r+1];i++){
            int z=D[i], c=C[a][z], ot=typ[a][z], nt=!on;
            double du = costU[nt][c] - costU[ot][c];
            E_w += wz * Wpair[a][z] * du;
            B_cur  += wz * (cB(nt,c)  - cB(ot,c));
            L1_cur += wz * (cL1(nt,c) - cL1(ot,c));
            L2_cur += wz * (cL2(nt,c) - cL2(ot,c));
            typ[a][z]=nt;
        }
    }
    for(int a=0;a<k;a++){ int r=rep[a];
        for(int i=off[r];i<off[r+1];i++){ int y=D[i];
            for(int j=0;j<deg_[y];j++){ int w=nb[y][j]; if(w!=r) bumpC(a,w,s); }
            for(int j=off[y];j<off[y+1];j++){ int w=D[j]; if(w!=r) bumpC(a,w,s); }
        }
        for(int i=0;i<deg_[r];i++){ int m=nb[r][i];
            for(int j=off[m];j<off[m+1];j++){ int z=D[j]; if(z!=r) bumpC(a,z,s); }
        }
    }
    if(!on) for(int i=ost[o];i<ost[o]+osz[o];i++) addE(ep[i][0],ep[i][1]);
    for(int a=0;a<k;a++) dev += vsz[a]*abs(deg_[rep[a]]-14);
    on_[o]=!on;
    if(!on){ pos[o]=non; onl[non++]=o; } else { int j=pos[o], l=onl[--non]; onl[j]=l; pos[l]=j; }
}
static void reset(void){
    memset(on_,0,sizeof on_); memset(deg_,0,sizeof deg_); memset(C,0,sizeof C);
    non=0; B_cur=0; L1_cur=0; L2_cur=0; E_w=0.0; dev=0;
    for(int a=0;a<k;a++){
        int wz=vsz[a]; dev+=14*wz;
        for(int z=0;z<N;z++){
            int t = z==rep[a]?2:0; typ[a][z]=t;
            E_w += wz * Wpair[a][z] * costU[t][0];
            B_cur  += wz * cB(t,0);
            L1_cur += wz * cL1(t,0);
            L2_cur += wz * cL2(t,0);
        }
    }
    for(int o=0;o<no;o++) if(forced[o]) toggle(o);
    non=0;
}
static void set_state(const unsigned char *g){
    reset(); for(int o=0;o<no;o++) if(g[o]&&usable[o]) toggle(o);
}
static void save(const char *fn,const unsigned char *g){
    FILE *f=fopen(fn,"w"); if(!f) return;
    for(int o=0;o<no;o++) if(g[o]) for(int i=ost[o];i<ost[o]+osz[o];i++) fprintf(f,"%d %d\n",ep[i][0]+1,ep[i][1]+1);
    fclose(f);
}
static void save_all(const char *out, int haveS, int haveC, int haveL, int haveQ,
                     const unsigned char *gS, const unsigned char *gC,
                     const unsigned char *gL, const unsigned char *gQ){
    char fn[600];
    if(haveS){ snprintf(fn,sizeof fn,"%s_S.edges",out); save(fn,gS); }
    if(haveC){ snprintf(fn,sizeof fn,"%s_C.edges",out); save(fn,gC); }
    if(haveL){ snprintf(fn,sizeof fn,"%s_L1.edges",out); save(fn,gL); }
    if(haveQ){ snprintf(fn,sizeof fn,"%s_L2.edges",out); save(fn,gQ); }
}
static int load(const char *fn,unsigned char *g){
    static char A[N][N]; memset(A,0,sizeof A); FILE *f=fopen(fn,"r"); if(!f) return 0;
    char line[256]; int x,y,mn=1000,cnt=0; static int E[6000][2];
    while(fgets(line,sizeof line,f)) if(line[0]!='#' && sscanf(line,"%d %d",&x,&y)==2){ E[cnt][0]=x;E[cnt][1]=y;cnt++; if(x<mn)mn=x; if(y<mn)mn=y; }
    fclose(f);
    if(cnt==0) return 0;
    for(int i=0;i<cnt;i++){ x=E[i][0]-mn; y=E[i][1]-mn; A[x][y]=A[y][x]=1; }
    for(int o=0;o<no;o++){ int c=0; for(int i=ost[o];i<ost[o]+osz[o];i++) c+=A[ep[i][0]][ep[i][1]];
        if(c && c!=osz[o]) return 0; g[o]=c>0; }
    return 1;
}
static const char *arg(int c,char **v,const char *key,const char *d){ size_t n=strlen(key); for(int i=1;i<c;i++) if(!strncmp(v[i],key,n)&&v[i][n]=='=') return v[i]+n+1; return d; }

int main(int argc,char **argv){
#define A_(k,d) arg(argc,argv,k,d)
    const char *gf=A_("gens","-"), *init=A_("init","-"), *out=A_("out","gls"), *tag=A_("tag","gls");
    double secs=atof(A_("secs","90")), T0=atof(A_("T0","110")), T1=atof(A_("T1","1.5"));
    double wL1=atof(A_("wL1","1.0")), epsB=atof(A_("epsB","0.01")), eps2=atof(A_("eps2","0.0"));
    Pdeg=atof(A_("P","25"));
    int R=atoi(A_("R","16")), block=atoi(A_("block","20000"));
    int glsevery=atoi(A_("glsevery","15")), glsreset=atoi(A_("glsreset","20"));
    int pcomp=atoi(A_("pcomp","20"));
    double glsbump=atof(A_("glsbump","0.15")), glsdecay=atof(A_("glsdecay","0.95")), glscap=atof(A_("glscap","4.0"));
    rs ^= (uint64_t)atoll(A_("seed","1"))*0xBF58476D1CE4E5B9ULL; for(int i=0;i<30;i++) rnd();

    FILE *f=fopen(gf,"r");
    if(f){ for(;;){ int i; for(i=0;i<N;i++) if(fscanf(f,"%d",&gen[ng][i])!=1) break; if(i<N) break; ng++; } fclose(f); }
    else { fprintf(stderr,"cannot open gens %s\n", gf); return 1; }
    for(int c=0;c<200;c++) for(int a=0;a<2;a++){
        int d=abs(c-(a?1:2));
        costU[a][c] = wL1*(double)d + epsB*(double)(d!=0) + eps2*(double)(d*d);
    }
    for(int c=0;c<200;c++) costU[2][c]=0.0;
    for(int a=0;a<N;a++) for(int z=0;z<N;z++) Wpair[a][z]=1.0;

    for(int x=0;x<N;x++) vo[x]=-1;
    for(int x=0;x<N;x++) if(vo[x]<0){ int st[N],h=0,t=1; st[0]=x; vo[x]=k; while(h<t){ int y=st[h++]; for(int g=0;g<ng;g++){ int z=gen[g][y]; if(vo[z]<0){vo[z]=k; st[t++]=z;} } } rep[k]=x; vsz[k]=t; k++; }
    static char done[N][N]; int np=0;
    for(int x=0;x<N;x++) for(int y=x+1;y<N;y++){ if(done[x][y]) continue; ost[no]=np; ep[np][0]=x; ep[np][1]=y; np++; done[x][y]=done[y][x]=1;
        for(int h=ost[no];h<np;h++) for(int g=0;g<ng;g++){ int u=gen[g][ep[h][0]], v=gen[g][ep[h][1]]; if(!done[u][v]){ done[u][v]=done[v][u]=1; ep[np][0]=u; ep[np][1]=v; np++; } }
        osz[no]=np-ost[no]; no++; }
    const char *fx=A_("fix","-"); if(strcmp(fx,"-")){ core_=atoi(A_("core","15")); static unsigned char g[MO]; if(!load(fx,g)){ fprintf(stderr,"fix not invariant\n"); return 1; } memcpy(forced,g,no); }
    else { core_=atoi(A_("core","0")); }
    for(int o=0;o<no;o++){ int cnt[N]={0}; for(int i=ost[o];i<ost[o]+osz[o];i++){ cnt[ep[i][0]]++; cnt[ep[i][1]]++; }
        Doff[o]=malloc((N+1)*sizeof(int)); Dv[o]=malloc(2*osz[o]); Doff[o][0]=0; for(int v=0;v<N;v++) Doff[o][v+1]=Doff[o][v]+cnt[v];
        int fill[N]={0}; for(int i=ost[o];i<ost[o]+osz[o];i++) for(int q=0;q<2;q++){ int v=ep[i][q], u=ep[i][1-q]; Dv[o][Doff[o][v]+fill[v]++]=u; } }
    static int ul[MO]; int nu=0;
    static int byv[N][MO], nbv[N]; static int tl[MO], tstart[MO], tcnt[MO], typ_[MO]; static int tid[N][N]; int nt=0; memset(tid,-1,sizeof tid);
    for(int o=0;o<no;o++){
        int ok=1;
        for(int v=0;v<N;v++) if(Doff[o][v+1]-Doff[o][v]>14) ok=0;
        for(int i=ost[o];i<ost[o]+osz[o];i++) if(ep[i][0]<core_||ep[i][1]<core_) ok=0;
        if(forced[o]) ok=0;
        usable[o]=ok; if(!ok) continue;
        ul[nu++]=o;
        int a=vo[ep[ost[o]][0]], b=vo[ep[ost[o]][1]]; if(a>b){int t=a;a=b;b=t;}
        if(tid[a][b]<0) tid[a][b]=nt++; typ_[o]=tid[a][b]; tcnt[typ_[o]]++;
        byv[a][nbv[a]++]=o; if(b!=a) byv[b][nbv[b]++]=o;
        // Classify for delta-dev=0 compound moves
        int da = Doff[o][rep[a]+1]-Doff[o][rep[a]];
        int db = Doff[o][rep[b]+1]-Doff[o][rep[b]];
        if(a==b){
            if(da==1 && nint1[a]<200) int1[a][nint1[a]++]=o;
            else if(da==2 && nint2[a]<200) int2[a][nint2[a]++]=o;
        } else {
            if(da==1 && db==1 && vsz[a]==vsz[b] && nbip11[a][b]<200) bip11[a][b][nbip11[a][b]++]=o;
        }
    }
    for(int a=0;a<k;a++) if(nint2[a]>=1 && nint1[a]>=2) trade_orbs[ntrade++]=a;
    for(int a=0;a<k;a++) for(int b=a+1;b<k;b++) if(vsz[a]==vsz[b] && nint1[a]>0 && nint1[b]>0 && nbip11[a][b]>0){
        shift_pairs[nshift][0]=a; shift_pairs[nshift][1]=b; nshift++;
    }
    { int acc=0; for(int t=0;t<nt;t++){ tstart[t]=acc; acc+=tcnt[t]; tcnt[t]=0; } for(int i=0;i<nu;i++){ int o=ul[i]; tl[tstart[typ_[o]]+tcnt[typ_[o]]++]=o; } }
    fprintf(stderr,"[%s] GLS-PT-L1 ng=%d vorb=%d orbits=%d usable=%d trades=%d shifts=%d w=(L1=%.2f,B=%.3f,L2=%.3f) P=%.1f T=[%.1f..%.1f]\n",
            tag,ng,k,no,nu,ntrade,nshift,wL1,epsB,eps2,Pdeg,T0,T1);

    static unsigned char gS[MO],gC[MO],gL[MO],gQ[MO],g0[MO];
    int bS=1<<30,bB=1<<30,bl1=1<<30,bl2=1<<30, bS_at_bl1=1<<30;
    int haveS=0,haveC=0,haveL=0,haveQ=0,dirty=0,have0=0;
    if(strcmp(init,"-")){ if(!load(init,g0)){ fprintf(stderr,"init not invariant\n"); return 1; } have0=1; }
    static unsigned char rep_[64][MO]; int who[64]; double Tl[64], Et[64];
    for(int i=0;i<R;i++){ Tl[i]=T1*pow(T0/T1,(double)i/(R-1)); who[i]=i; }
    for(int i=0;i<R;i++){
        if(have0 && i<R/2) memcpy(rep_[i],g0,no);
        else {
            reset();
            for(int tr=0;tr<40000&&dev;tr++){ int o=ul[rn(nu)], d0=dev; if(on_[o]) continue; toggle(o); if(dev>=d0) toggle(o); }
            memcpy(rep_[i],on_,no);
        }
    }

    double thr[4096]; for(int i=0;i<4096;i++) thr[i]=-log((i+0.5)/4096.0);
    double t0=now(), tc=t0, tsave=t0; long long it=0, inblk=0, comp_try=0, comp_acc=0; int lev=0, sweep=0;
    set_state(rep_[who[0]]); double T=Tl[0], E=0.5*E_w+Pdeg*dev;
    // Record initial state if regular
    if(!dev){
        int B=B_cur/2, l1=L1_cur/2, l2=L2_cur/2, S=B+l1+l2;
        bS=S; memcpy(gS,on_,no); haveS=1;
        bB=B; memcpy(gC,on_,no); haveC=1;
        bl1=l1; bS_at_bl1=S; memcpy(gL,on_,no); haveL=1;
        bl2=l2; memcpy(gQ,on_,no); haveQ=1;
        dirty=1;
        fprintf(stderr,"[%s] INIT L1=%d (CAISc=%d S=%d L2=%d)\n",tag,l1,4950-B,S,l2);
    }
    for(;;){
        if(inblk>=block){
            memcpy(rep_[who[lev]],on_,no); Et[lev]=E; inblk=0; lev++;
            if(lev==R){
                lev=0; sweep++;
                for(int i=(sweep&1);i+1<R;i+=2){
                    double d=(Et[i]-Et[i+1])*(1.0/Tl[i]-1.0/Tl[i+1]);
                    if(d>=0 || d>-thr[rnd()>>52]){ int t=who[i];who[i]=who[i+1];who[i+1]=t; double e=Et[i];Et[i]=Et[i+1];Et[i+1]=e; }
                }
                if(glsbump>0 && (sweep % glsevery)==0){
                    if(glsreset>0 && (sweep % (glsevery*glsreset))==0){
                        for(int a=0;a<k;a++) for(int z=0;z<N;z++) Wpair[a][z]=1.0;
                    } else {
                        set_state(rep_[who[0]]);
                        for(int a=0;a<k;a++) for(int z=0;z<N;z++){
                            int t=typ[a][z]; if(t==2) continue;
                            int err = abs(C[a][z] - (t?1:2));
                            if(err>0){
                                double nv = Wpair[a][z] + glsbump * (double)err;
                                Wpair[a][z] = nv > glscap ? glscap : nv;
                            } else {
                                double nv = 1.0 + glsdecay * (Wpair[a][z] - 1.0);
                                Wpair[a][z] = nv < 1.0 ? 1.0 : nv;
                            }
                        }
                    }
                    for(int i=0;i<R;i++){ set_state(rep_[who[i]]); Et[i]=0.5*E_w+Pdeg*dev; }
                }
                if(now()-tc>30){
                    tc=now();
                    double wmx=1.0; for(int a=0;a<k;a++) for(int z=0;z<N;z++) if(Wpair[a][z]>wmx) wmx=Wpair[a][z];
                    fprintf(stderr,"[%s] t=%.0f sw=%d bL1=%d bC=%d bS=%d bL2=%d comp=%lld/%lld wmax=%.2f\n",
                            tag,tc-t0,sweep,bl1,haveC?4950-bB:-1,bS,bl2,comp_acc,comp_try,wmx);
                }
            }
            set_state(rep_[who[lev]]); T=Tl[lev]; E=0.5*E_w+Pdeg*dev;
        }
        inblk++;
        if((it&1023)==0){
            double t=now(); if(t-t0>secs) break;
            if(dirty && t-tsave>3){
                save_all(out,haveS,haveC,haveL,haveQ,gS,gC,gL,gQ);
                dirty=0; tsave=t;
            }
        }
        it++;
        int o1=-1, o2=-1, o3=-1, is_comp=0;
        int pct = (int)(rnd() % 100);
        if(pct < pcomp && (ntrade > 0 || nshift > 0)){
            int do_trade = (ntrade > 0 && (nshift == 0 || (pct < (pcomp*6)/10)));
            if(do_trade){
                int va = trade_orbs[rn(ntrade)];
                int q2 = int2[va][rn(nint2[va])];
                int i1 = rn(nint1[va]), i2 = rn(nint1[va]);
                if(i1==i2) continue;
                int m1 = int1[va][i1], m2 = int1[va][i2];
                if(on_[m1] != on_[m2] || on_[q2] == on_[m1]) continue;
                o1=q2; o2=m1; o3=m2; is_comp=1;
            } else {
                int sp = rn(nshift);
                int va = shift_pairs[sp][0], vb = shift_pairs[sp][1];
                int ma = int1[va][rn(nint1[va])];
                int mb = int1[vb][rn(nint1[vb])];
                int ab = bip11[va][vb][rn(nbip11[va][vb])];
                if(on_[ma] != on_[mb] || on_[ab] == on_[ma]) continue;
                o1=ma; o2=mb; o3=ab; is_comp=1;
            }
            comp_try++;
        } else {
            unsigned r=rnd()&15;
            if(r<3 || non==0){ o1=ul[rn(nu)]; }
            else {
                o1=onl[rn(non)];
                if(r<7){ int o_a=vo[ep[ost[o1]][0]], o_b=vo[ep[ost[o1]][1]]; int vv=(rnd()&1)?o_a:o_b; o2=byv[vv][rn(nbv[vv])]; }
                else o2=tl[tstart[typ_[o1]]+rn(tcnt[typ_[o1]])];
                if(!usable[o2]||on_[o2]||o2==o1) continue;
            }
        }
        double E0=E;
        toggle(o1);
        if(o2>=0) toggle(o2);
        if(o3>=0) toggle(o3);
        double E1=0.5*E_w+Pdeg*dev;
        if(E1-E0 <= T*thr[rnd()>>52]){
            E=E1;
            if(is_comp) comp_acc++;
            if(!dev){
                int B=B_cur/2, l1=L1_cur/2, l2=L2_cur/2, S=B+l1+l2;
                if(l1<bl1 || (l1==bl1 && S<bS_at_bl1)){
                    bl1=l1; bS_at_bl1=S; memcpy(gL,on_,no); haveL=1; dirty=1;
                    fprintf(stderr,"[%s] NEW L1 %d (CAISc=%d S=%d L2=%d) t=%.1f\n",tag,l1,4950-B,S,l2,now()-t0);
                }
                if(S<bS){ bS=S; memcpy(gS,on_,no); haveS=1; dirty=1; }
                if(B<bB){ bB=B; memcpy(gC,on_,no); haveC=1; dirty=1; }
                if(l2<bl2){ bl2=l2; memcpy(gQ,on_,no); haveQ=1; dirty=1; }
            }
        } else {
            if(o3>=0) toggle(o3);
            if(o2>=0) toggle(o2);
            toggle(o1);
        }
    }
    save_all(out,haveS,haveC,haveL,haveQ,gS,gC,gL,gQ);
    fprintf(stderr,"[%s] DONE L1=%d CAISc=%d S=%d L2=%d comp=%lld/%lld it=%lld\n",
            tag,bl1,haveC?4950-bB:-1,bS,bl2,comp_acc,comp_try,it);
    return 0;
}
