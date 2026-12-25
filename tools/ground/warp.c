// 위성사진(UTM 5m)을 지도 좌표 격자로 옮긴다. 10m 무늬(원래 화소 자국)가 지워지는 창 함수 사인꼴 거름
#include <stdint.h>
#include <math.h>
#include <omp.h>
#include <stddef.h>
#define RD 4
static float LUT[1025]; 
static float ker(float x){ x=fabsf(x); if(x>=RD)return 0; const float fc=.41f; float s=x<1e-4f?2*fc:sinf(2*M_PI*fc*x)/(M_PI*x); float w=.5f+.5f*cosf(M_PI*x/RD); return s*w; }
void warp(const uint16_t*a,int H,int W,const float*u,const float*v,int gn,int gs,int n,float*out){ // u,v: (gn*gn) 성긴 격자의 원본 화소 좌표
  for(int i=0;i<=1024;i++)LUT[i]=ker(RD*i/1024.f);
  #pragma omp parallel for schedule(dynamic,32)
  for(int j=0;j<n;j++){ float fj=(float)j/gs; int gj=(int)fj; if(gj>gn-2)gj=gn-2; fj-=gj; for(int i=0;i<n;i++){ float fi=(float)i/gs; int gi=(int)fi; if(gi>gn-2)gi=gn-2; fi-=gi; const float*p=u+gj*gn+gi,*q=v+gj*gn+gi;
     float x=(p[0]*(1-fi)+p[1]*fi)*(1-fj)+(p[gn]*(1-fi)+p[gn+1]*fi)*fj, y=(q[0]*(1-fi)+q[1]*fi)*(1-fj)+(q[gn]*(1-fi)+q[gn+1]*fi)*fj;
     int ix=(int)floorf(x),iy=(int)floorf(y); float wx[2*RD],wy[2*RD],sx=0,sy=0; for(int k=0;k<2*RD;k++){ float d=fabsf(x-(ix-RD+1+k)),e=fabsf(y-(iy-RD+1+k)); wx[k]=d<RD?LUT[(int)(d/RD*1024+.5f)]:0; wy[k]=e<RD?LUT[(int)(e/RD*1024+.5f)]:0; sx+=wx[k];sy+=wy[k]; }
     float s=0; for(int r=0;r<2*RD;r++){ int Y=iy-RD+1+r; Y=Y<0?0:Y>=H?H-1:Y; const uint16_t*z=a+(size_t)Y*W; float t=0; if(ix-RD+1>=0&&ix+RD<W){ const uint16_t*zz=z+ix-RD+1; for(int k=0;k<2*RD;k++)t+=wx[k]*zz[k]; } else for(int k=0;k<2*RD;k++){int X=ix-RD+1+k;X=X<0?0:X>=W?W-1:X;t+=wx[k]*z[X];} s+=wy[r]*t; }
     out[(size_t)j*n+i]=s/(sx*sy); } } }
