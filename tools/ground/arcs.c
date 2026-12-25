// 나눈 조각들의 경계선을 이웃끼리 함께 쓰는 선(호)으로 뽑고 곧게 편다
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stddef.h>
typedef struct{float x,y;}P;
static P*buf;static size_t bcap;
static int dp(const P*p,int a,int b,float tol,uint8_t*k){ // 가장 먼 점을 남기며 나눈다(스택)
  int st[256][2],n=0; st[n][0]=a;st[n++][1]=b; k[a]=k[b]=1; while(n){ n--; int i=st[n][0],j=st[n][1]; if(j-i<2)continue; float dx=p[j].x-p[i].x,dy=p[j].y-p[i].y,l=hypotf(dx,dy),bd=-1;int bi=-1;
    for(int q=i+1;q<j;q++){ float d=l>1e-3f?fabsf((p[q].x-p[i].x)*dy-(p[q].y-p[i].y)*dx)/l:hypotf(p[q].x-p[i].x,p[q].y-p[i].y); if(l>1e-3f){float t=((p[q].x-p[i].x)*dx+(p[q].y-p[i].y)*dy)/(l*l); if(t<0)d=hypotf(p[q].x-p[i].x,p[q].y-p[i].y); else if(t>1)d=hypotf(p[q].x-p[j].x,p[q].y-p[j].y);} if(d>bd){bd=d;bi=q;} }
    if(bd>tol&&n<254){k[bi]=1; st[n][0]=i;st[n++][1]=bi; st[n][0]=bi;st[n++][1]=j;} } return 0; }
// 돌려주는 값: 호 수. arc: (시작 모서리, 끝 모서리, 왼쪽, 오른쪽) x n ; off: 점 시작; pts: x,y (화소 모서리 좌표)
int arcs(const int32_t*lab,int H,int W,float tol,int32_t*arc,int32_t*off,float*pts,int maxa,int maxp){
  size_t C=(size_t)(H+1)*(W+1); uint8_t*E=calloc(C,1); // bit0: 가로 틈(오른쪽으로), bit1: 세로 틈(아래로), bit2,3: 지나감
  #define L(j,i) ((j)<0||(i)<0||(j)>=H||(i)>=W?0:lab[(size_t)(j)*W+(i)])
  #define K(j,i) ((size_t)(j)*(W+1)+(i))
  for(int j=0;j<=H;j++)for(int i=0;i<=W;i++){ uint8_t e=0; if(i<W&&L(j-1,i)!=L(j,i))e|=1; if(j<H&&L(j,i-1)!=L(j,i))e|=2; E[K(j,i)]=e; }
  #define HE(j,i) ((i)>=0&&(i)<W&&(E[K(j,i)]&1))
  #define VE(j,i) ((j)>=0&&(j)<H&&(E[K(j,i)]&2))
  #define DEG(j,i) (HE(j,i)+HE(j,i-1)+VE(j,i)+VE(j-1,i))
  bcap=1<<16; buf=malloc(bcap*sizeof(P)); uint8_t*kp=malloc(bcap); P*sm=malloc(bcap*sizeof(P)); int na=0,np=0;
  for(int pass=0;pass<2;pass++)for(int j=0;j<=H;j++)for(int i=0;i<=W;i++){ if(!E[K(j,i)]&&pass)continue; int d=DEG(j,i); if(pass==0?(d<3):(d==0))continue;
    for(int dir=0;dir<4;dir++){ int cj=j,ci=i,dd=dir,n=0; size_t e; int b;
      #define EDGE(cj,ci,dd) do{ if(dd==0){ok=HE(cj,ci);e=K(cj,ci);b=4;} else if(dd==1){ok=VE(cj,ci);e=K(cj,ci);b=8;} else if(dd==2){ok=HE(cj,ci-1);e=ok?K(cj,ci-1):0;b=4;} else {ok=VE(cj-1,ci);e=ok?K(cj-1,ci):0;b=8;} }while(0)
      int ok; EDGE(cj,ci,dd); if(!ok||(E[e]&b))continue;
      int l,r; if(dd==0){l=L(cj-1,ci);r=L(cj,ci);} else if(dd==1){l=L(cj,ci);r=L(cj,ci-1);} else if(dd==2){l=L(cj,ci-1);r=L(cj-1,ci-1);} else {l=L(cj-1,ci-1);r=L(cj-1,ci);}  // 가는 쪽의 왼쪽/오른쪽(아래가 +y)
      buf[n++]=(P){ci,cj}; int cyc=0;
      for(;;){ E[e]|=b; float mx=ci+(dd==0?.5f:dd==2?-.5f:0),my=cj+(dd==1?.5f:dd==3?-.5f:0); if(n+3>=(int)bcap){bcap*=2;buf=realloc(buf,bcap*sizeof(P));kp=realloc(kp,bcap);sm=realloc(sm,bcap*sizeof(P));} buf[n++]=(P){mx,my}; if(dd==0)ci++; else if(dd==1)cj++; else if(dd==2)ci--; else cj--;
        if(cj==j&&ci==i&&pass){cyc=1;break;} if(DEG(cj,ci)>=3)break; int f=0; for(int t=0;t<4;t++){ if(t==((dd+2)&3))continue; EDGE(cj,ci,t); if(ok&&!(E[e]&b)){dd=t;f=1;break;} } if(!f){cyc=1;break;} }
      buf[n++]=(P){ci,cj}; if(l==0&&r==0)continue;
      // 계단을 고르게(가운데 점들을 세 번 평균) 한 뒤 곧게
      for(int it=0;it<3;it++){ for(int q=1;q<n-1;q++){sm[q].x=(buf[q-1].x+2*buf[q].x+buf[q+1].x)*.25f;sm[q].y=(buf[q-1].y+2*buf[q].y+buf[q+1].y)*.25f;} memcpy(buf+1,sm+1,(n-2)*sizeof(P)); }
      memset(kp,0,n); if(cyc||(ci==i&&cj==j)){ int far=0;float fd=0; for(int q=0;q<n;q++){float D=hypotf(buf[q].x-buf[0].x,buf[q].y-buf[0].y);if(D>fd){fd=D;far=q;}} dp(buf,0,far,tol,kp);dp(buf,far,n-1,tol,kp); } else dp(buf,0,n-1,tol,kp);
      if(na>=maxa||np+n>=maxp){free(E);free(buf);free(kp);free(sm);return -1;}
      arc[na*4]=j*(W+1)+i;arc[na*4+1]=cj*(W+1)+ci;arc[na*4+2]=l;arc[na*4+3]=r;off[na]=np; for(int q=0;q<n;q++)if(kp[q]){pts[np*2]=buf[q].x;pts[np*2+1]=buf[q].y;np++;} na++; } }
  off[na]=np; free(E);free(buf);free(kp);free(sm); return na; }
