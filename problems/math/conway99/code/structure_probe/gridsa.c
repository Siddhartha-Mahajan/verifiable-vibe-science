// Annealing inside the space of graphs made of 11 disjoint 3x3 rook grids joined by perfect matchings.
// mode=0: moves only re-pair two edges between the same two grids (stays in the space). mode=1: free 2-switch control.
// cost = SCORE (B + L1 + L2SQ over pairs; degrees are always 14).
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#include <sys/time.h>
#define N 99
static unsigned char A[N][N]; static int C[N][N]; static long tot;
static unsigned long long rs=88172645463325252ULL;
static inline unsigned long long rnd(void){rs^=rs<<13;rs^=rs>>7;rs^=rs<<17;return rs;}
static inline int rn(int n){return (int)((rnd()>>33)%n);}
static double now(void){struct timeval t;gettimeofday(&t,0);return t.tv_sec+1e-6*t.tv_usec;}
static inline long f(int e){int a=abs(e);return (a!=0)+a+a*a;}
static inline void bump(int u,int w,int s){int t=A[u][w]?1:2;tot+=f(C[u][w]+s-t)-f(C[u][w]-t);C[u][w]+=s;C[w][u]+=s;}
static void tog(int u,int v){int s=A[u][v]?-1:1;
  if(s<0){A[u][v]=A[v][u]=0;}
  for(int w=0;w<N;w++){ if(w!=u&&w!=v){ if(A[v][w]) bump(u,w,s); if(A[u][w]) bump(v,w,s);} }
  if(s>0){A[u][v]=A[v][u]=1;}
  int c=C[u][v]; tot+= s>0? f(c-1)-f(c-2) : f(c-2)-f(c-1);
}
static int sig[11][11][9];
int main(int argc,char**argv){
  int mode=atoi(argv[1]); double secs=atof(argv[2]), T0=atof(argv[3]), T1=atof(argv[4]); rs^=atoll(argv[5])*0x9E3779B97F4A7C15ULL; for(int i=0;i<20;i++)rnd();
  const char*out=argv[6];
  for(int g=0;g<11;g++) for(int a=0;a<9;a++) for(int b=a+1;b<9;b++) if(a/3==b/3||a%3==b%3) A[9*g+a][9*g+b]=A[9*g+b][9*g+a]=1;
  for(int i=0;i<11;i++) for(int j=i+1;j<11;j++){int p[9];for(int a=0;a<9;a++)p[a]=a;for(int a=8;a>0;a--){int b=rn(a+1),t=p[a];p[a]=p[b];p[b]=t;}
    for(int a=0;a<9;a++){sig[i][j][a]=p[a];A[9*i+a][9*j+p[a]]=A[9*j+p[a]][9*i+a]=1;}}
  for(int u=0;u<N;u++)for(int v=0;v<N;v++){int c=0;for(int w=0;w<N;w++)c+=A[u][w]&A[w][v];C[u][v]=c;}
  tot=0; for(int u=0;u<N;u++)for(int v=u+1;v<N;v++) tot+=f(C[u][v]-(A[u][v]?1:2));
  static unsigned char bestA[N][N]; long best=tot; memcpy(bestA,A,sizeof A);
  double t0=now(); long it=0; double T=T0;
  int el[700][2];
  for(;;){
    if((it&4095)==0){double t=now()-t0; if(t>secs)break; T=T0*pow(T1/T0,t/secs);}
    it++;
    int u1,v1,u2,v2;
    if(mode==0){int i=rn(11),j=rn(10); if(j>=i)j++; if(i>j){int t=i;i=j;j=t;} int a=rn(9),b=rn(8); if(b>=a)b++;
      u1=9*i+a; v1=9*j+sig[i][j][a]; u2=9*i+b; v2=9*j+sig[i][j][b];
      long e0=tot; tog(u1,v1); tog(u2,v2); tog(u1,v2); tog(u2,v1);
      long d=tot-e0;
      if(d<=0 || rnd()%1000000 < 1e6*exp(-d/T)){int t=sig[i][j][a];sig[i][j][a]=sig[i][j][b];sig[i][j][b]=t;}
      else{tog(u2,v1);tog(u1,v2);tog(u2,v2);tog(u1,v1);}
    } else {
      u1=rn(N); int k=0,nb[N]; for(int w=0;w<N;w++) if(A[u1][w]) nb[k++]=w; v1=nb[rn(k)];
      u2=rn(N); k=0; for(int w=0;w<N;w++) if(A[u2][w]) nb[k++]=w; v2=nb[rn(k)];
      if(u2==u1||u2==v1||v2==u1||v2==v1||A[u1][v2]||A[u2][v1]) continue;
      long e0=tot; tog(u1,v1); tog(u2,v2); tog(u1,v2); tog(u2,v1);
      long d=tot-e0;
      if(!(d<=0 || rnd()%1000000 < 1e6*exp(-d/T))){tog(u2,v1);tog(u1,v2);tog(u2,v2);tog(u1,v1);}
    }
    if(tot<best){best=tot;memcpy(bestA,A,sizeof A);}
  }
  FILE*fo=fopen(out,"w"); for(int u=0;u<N;u++)for(int v=u+1;v<N;v++) if(bestA[u][v]) fprintf(fo,"%d %d\n",u+1,v+1); fclose(fo);
  printf("mode=%d best SCORE=%ld it=%ld\n",mode,best,it); return 0;
}
