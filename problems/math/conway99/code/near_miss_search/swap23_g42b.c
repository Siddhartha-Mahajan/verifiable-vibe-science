// Exhaustive 1-for-1, 2-for-2, and 3-for-3 orbit-swap search on g42b (82 size-42 orbits + 2 size-21 orbits)
// using fast vertex-orbit representative row updates for exact SCORE = B + L1 + L2SQ.
// Finds ANY strictly better graph (< 4074) within Hamming distance 6 of the seed!
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

#define N 99
#define MO 200
static int ng, gen[16][N];
static int k, rep[N], vo[N], vsz[N];
static int no, osz[MO], ost[MO], ep[5000][2];
static int *Doff[MO]; static unsigned char *Dv[MO];
static unsigned char on_[MO], usable[MO];
static int deg_[N]; static unsigned char nb[N][N]; static short posn[N][N];
static int C[N][N]; static unsigned char typ[N][N];
static int64_t cost[3][200];
static int64_t Pk; // packed: B + L1 + L2SQ directly (no need to unpack!)

static inline void bumpC(int a,int z,int s){
    int c=C[a][z]; C[a][z]=c+s;
    Pk += (int64_t)vsz[a]*(cost[typ[a][z]][c+s]-cost[typ[a][z]][c]);
}
static inline void addE(int x,int y){
    posn[x][y]=deg_[x]; nb[x][deg_[x]++]=y;
    posn[y][x]=deg_[y]; nb[y][deg_[y]++]=x;
}
static inline void delE(int x,int y){
    int p=posn[x][y], l=nb[x][--deg_[x]]; nb[x][p]=l; posn[x][l]=p;
    p=posn[y][x]; l=nb[y][--deg_[y]]; nb[y][p]=l; posn[y][l]=p;
}
static inline void toggle(int o){
    int on=on_[o], s=on?-1:1; const int *off=Doff[o]; const unsigned char *D=Dv[o];
    if(on) for(int i=ost[o];i<ost[o]+osz[o];i++) delE(ep[i][0],ep[i][1]);
    for(int a=0;a<k;a++){ int r=rep[a];
        for(int i=off[r];i<off[r+1];i++){
            int z=D[i], c=C[a][z], nt=!on;
            Pk += (int64_t)vsz[a]*(cost[nt][c]-cost[typ[a][z]][c]);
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
    on_[o]=!on;
}
static void save(const char *fn){
    FILE *f=fopen(fn,"w"); if(!f) return;
    for(int o=0;o<no;o++) if(on_[o]) for(int i=ost[o];i<ost[o]+osz[o];i++) fprintf(f,"%d %d\n",ep[i][0]+1,ep[i][1]+1);
    fclose(f);
}

int main(int argc, char **argv){
    const char *gf=argv[1], *sf=argv[2], *out=argv[3];
    int do3 = argc>4 ? atoi(argv[4]) : 1;
    FILE *f=fopen(gf,"r");
    for(;;){ int i; for(i=0;i<N;i++) if(fscanf(f,"%d",&gen[ng][i])!=1) break; if(i<N) break; ng++; }
    fclose(f);
    for(int c=0;c<200;c++) for(int a=0;a<2;a++){ int d=abs(c-(a?1:2)); cost[a][c]= (d!=0) + d + d*d; }
    for(int x=0;x<N;x++) vo[x]=-1;
    for(int x=0;x<N;x++) if(vo[x]<0){
        int st[N],h=0,t=1; st[0]=x; vo[x]=k;
        while(h<t){ int y=st[h++]; for(int g=0;g<ng;g++){ int z=gen[g][y]; if(vo[z]<0){vo[z]=k; st[t++]=z;} } }
        rep[k]=x; vsz[k]=t; k++;
    }
    static char done[N][N]; int np=0;
    for(int x=0;x<N;x++) for(int y=x+1;y<N;y++){
        if(done[x][y]) continue;
        ost[no]=np; ep[np][0]=x; ep[np][1]=y; np++; done[x][y]=done[y][x]=1;
        for(int h=ost[no];h<np;h++) for(int g=0;g<ng;g++){
            int u=gen[g][ep[h][0]], v=gen[g][ep[h][1]];
            if(!done[u][v]){ done[u][v]=done[v][u]=1; ep[np][0]=u; ep[np][1]=v; np++; }
        }
        osz[no]=np-ost[no]; no++;
    }
    for(int o=0;o<no;o++){
        int cnt[N]={0};
        for(int i=ost[o];i<ost[o]+osz[o];i++){ cnt[ep[i][0]]++; cnt[ep[i][1]]++; }
        Doff[o]=malloc((N+1)*sizeof(int)); Dv[o]=malloc(2*osz[o]); Doff[o][0]=0;
        for(int v=0;v<N;v++) Doff[o][v+1]=Doff[o][v]+cnt[v];
        int fill[N]={0};
        for(int i=ost[o];i<ost[o]+osz[o];i++) for(int q=0;q<2;q++){
            int v=ep[i][q], u=ep[i][1-q]; Dv[o][Doff[o][v]+fill[v]++]=u;
        }
        int mx=0; for(int v=0;v<N;v++) if(cnt[v]>mx) mx=cnt[v];
        int touch=0; for(int i=ost[o];i<ost[o]+osz[o];i++) if(ep[i][0]<15||ep[i][1]<15) touch=1;
        usable[o] = (!touch && mx<=14 && osz[o]==42);
    }
    // Load seed
    static char A[N][N]; memset(A,0,sizeof A);
    f=fopen(sf,"r"); char line[256]; int x,y,mn=1000,cnt=0; static int E[6000][2];
    while(fgets(line,sizeof line,f)) if(line[0]!='#' && sscanf(line,"%d %d",&x,&y)==2){ E[cnt][0]=x;E[cnt][1]=y;cnt++; if(x<mn)mn=x; if(y<mn)mn=y; }
    fclose(f);
    for(int i=0;i<cnt;i++){ A[E[i][0]-mn][E[i][1]-mn]=A[E[i][1]-mn][E[i][0]-mn]=1; }
    for(int a=0;a<k;a++){ for(int z=0;z<N;z++){ typ[a][z]= z==rep[a]?2:0; Pk+=(int64_t)vsz[a]*cost[typ[a][z]][0]; } }
    int ons[MO], non=0, offs[MO], noff=0;
    for(int o=0;o<no;o++){
        int c=0; for(int i=ost[o];i<ost[o]+osz[o];i++) c+=A[ep[i][0]][ep[i][1]];
        if(c && c!=osz[o]){ fprintf(stderr,"seed not invariant!\n"); return 1; }
        if(c) toggle(o);
        if(usable[o]){ if(c) ons[non++]=o; else offs[noff++]=o; }
    }
    int64_t base = Pk/2, best = base;
    fprintf(stderr,"seed=%s base=%lld ons=%d offs=%d\n", sf, (long long)base, non, noff);

    // 1-for-1
    for(int i=0;i<non;i++){
        toggle(ons[i]);
        for(int j=0;j<noff;j++){
            toggle(offs[j]);
            int64_t sc=Pk/2;
            if(sc<best){ best=sc; save(out); fprintf(stderr,"BEST(1-1) %lld\n",(long long)sc); }
            toggle(offs[j]);
        }
        toggle(ons[i]);
    }
    fprintf(stderr,"after 1-1: best=%lld\n",(long long)best);

    // 2-for-2
    for(int i1=0;i1<non;i1++){ toggle(ons[i1]);
      for(int i2=i1+1;i2<non;i2++){ toggle(ons[i2]);
        for(int j1=0;j1<noff;j1++){ toggle(offs[j1]);
          for(int j2=j1+1;j2<noff;j2++){ toggle(offs[j2]);
            int64_t sc=Pk/2;
            if(sc<best){ best=sc; save(out); fprintf(stderr,"BEST(2-2) %lld [%d,%d]->[%d,%d]\n",(long long)sc,ons[i1],ons[i2],offs[j1],offs[j2]); }
            toggle(offs[j2]);
          }
          toggle(offs[j1]);
        }
        toggle(ons[i2]);
      }
      toggle(ons[i1]);
    }
    fprintf(stderr,"after 2-2: best=%lld\n",(long long)best);

    // 3-for-3
    if(do3){
      long long tested=0;
      for(int i1=0;i1<non;i1++){ toggle(ons[i1]);
        for(int i2=i1+1;i2<non;i2++){ toggle(ons[i2]);
          for(int i3=i2+1;i3<non;i3++){ toggle(ons[i3]);
            for(int j1=0;j1<noff;j1++){ toggle(offs[j1]);
              for(int j2=j1+1;j2<noff;j2++){ toggle(offs[j2]);
                for(int j3=j2+1;j3<noff;j3++){ toggle(offs[j3]);
                  tested++;
                  int64_t sc=Pk/2;
                  if(sc<best){ best=sc; save(out); fprintf(stderr,"BEST(3-3) %lld\n",(long long)sc); }
                  toggle(offs[j3]);
                }
                toggle(offs[j2]);
              }
              toggle(offs[j1]);
            }
            toggle(ons[i3]);
          }
          toggle(ons[i2]);
        }
        if((i1%3)==0) fprintf(stderr,"  3-3 progress i1=%d/%d tested=%lld best=%lld\n",i1,non,tested,(long long)best);
        toggle(ons[i1]);
      }
      fprintf(stderr,"after 3-3 (%lld tested): best=%lld\n",tested,(long long)best);
    }
    return 0;
}
