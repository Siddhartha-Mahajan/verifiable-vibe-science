// Annealing for a 2-(22,4,2) design with 77 blocks and no 3 points in two blocks. Prints blocks on success.
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
static int bl[77][4], pc[22][22], tc[22][22][22];
static unsigned long long rs; static inline unsigned long long rnd(void){rs^=rs<<13;rs^=rs>>7;rs^=rs<<17;return rs;}
static inline int rn(int n){return (int)((rnd()>>33)%n);}
static inline int fp(int c){return (c-2)*(c-2);} static inline int ft(int c){return c>1?4*(c-1):0;}
static int srt(int a,int b,int c,int *x,int*y,int*z){int t; if(a>b){t=a;a=b;b=t;} if(b>c){t=b;b=c;c=t;} if(a>b){t=a;a=b;b=t;} *x=a;*y=b;*z=c; return 0;}
static int E;
static void add(int k,int s){int*q=bl[k];
  for(int i=0;i<4;i++)for(int j=i+1;j<4;j++){int a=q[i],b=q[j]; E+=fp(pc[a][b]+s)-fp(pc[a][b]); pc[a][b]+=s; pc[b][a]+=s;}
  for(int i=0;i<4;i++)for(int j=i+1;j<4;j++)for(int l=j+1;l<4;l++){int x,y,z; srt(q[i],q[j],q[l],&x,&y,&z); E+=ft(tc[x][y][z]+s)-ft(tc[x][y][z]); tc[x][y][z]+=s;}}
int main(int c,char**v){ rs=0x9E3779B97F4A7C15ULL*(atoll(v[1])+1); for(int i=0;i<10;i++)rnd();
  E=0+231*4; // all pairs start at 0 -> (0-2)^2
  for(int k=0;k<77;k++){ for(int i=0;i<4;i++){ int p,ok; do{p=rn(22);ok=1;for(int j=0;j<i;j++)if(bl[k][j]==p)ok=0;}while(!ok); bl[k][i]=p;} add(k,1);}
  double T=2.0; long it;
  for(it=0; it<400000000L && E>0; it++){
    if((it&65535)==0){ T*=0.995; if(T<0.05) T=0.6; }
    int k=rn(77), i=rn(4), p=rn(22), ok=1; for(int j=0;j<4;j++) if(bl[k][j]==p) ok=0; if(!ok) continue;
    int e0=E, o=bl[k][i]; add(k,-1); bl[k][i]=p; add(k,1);
    int d=E-e0; if(!(d<=0 || rnd()%1000000 < 1e6*exp(-d/T))){ add(k,-1); bl[k][i]=o; add(k,1);} }
  if(E) fprintf(stderr,"fail E=%d\n",E);
  for(int k=0;k<77;k++) printf("%d %d %d %d\n",bl[k][0],bl[k][1],bl[k][2],bl[k][3]);
  fprintf(stderr,"ok it=%ld\n",it); return 0; }
