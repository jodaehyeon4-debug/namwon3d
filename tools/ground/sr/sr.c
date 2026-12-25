#include <stdint.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#include <omp.h>
// y[k]: LR float (H*W) already radiometrically matched, NaN = masked. sx,sy: scene shift in LR px (add to scene coords to reach reference)
// HR factor f. out: (H*f)*(W*f)
void fuse(const float*y,int K,int H,int W,const float*sx,const float*sy,const float*kw,int f,float sig,float*out,float*cnt){
 #pragma omp parallel for schedule(dynamic,16)
 for(int J=0;J<H*f;J++){ float v[64],w[64];
  // reference coordinate (px centres at i+.5)
  float py=(J+.5f)/f;
  for(int I=0;I<W*f;I++){ float px=(I+.5f)/f;int n=0;
   for(int k=0;k<K;k++){ float qx=px-sx[k]-.5f,qy=py-sy[k]-.5f;int i=(int)floorf(qx+.5f),j=(int)floorf(qy+.5f);if(i<0||j<0||i>=W||j>=H)continue;
     float a=y[(size_t)k*H*W+(size_t)j*W+i];if(!(a==a))continue;float dx=qx-i,dy=qy-j;float g=kw[k]*expf(-(dx*dx+dy*dy)/(2*sig*sig));if(g<.02f)continue;v[n]=a;w[n]=g;n++;}
   if(!n){out[(size_t)J*W*f+I]=NAN;cnt[(size_t)J*W*f+I]=0;continue;}
   // weighted median
   for(int a=1;a<n;a++){float x=v[a],z=w[a];int b=a-1;while(b>=0&&v[b]>x){v[b+1]=v[b];w[b+1]=w[b];b--;}v[b+1]=x;w[b+1]=z;}
   float s=0;for(int a=0;a<n;a++)s+=w[a];float c=0;int m=0;for(;m<n-1;m++){c+=w[m];if(c>=s*.5f)break;}
   float md=v[m];float q1=0,q3=0;c=0;int g1=0,g3=0;for(int a=0;a<n;a++){c+=w[a];if(!g1&&c>=s*.25f){q1=v[a];g1=1;}if(!g3&&c>=s*.75f){q3=v[a];g3=1;}}
   float h=fmaxf((q3-q1)*1.1f,12.f);float r=0,t=0;for(int a=0;a<n;a++){float e=fabsf(v[a]-md)/h;if(e<1.f){float u=w[a]*(1-e*e);r+=u*v[a];t+=u;}}
   out[(size_t)J*W*f+I]=t>0?r/t:md;cnt[(size_t)J*W*f+I]=t;
  }}
}
static void conv(const float*a,float*b,float*tmp,int H,int W,const float*k,int R){
 #pragma omp parallel for
 for(int j=0;j<H;j++){const float*p=a+(size_t)j*W;float*q=tmp+(size_t)j*W;for(int i=0;i<W;i++)q[i]=k[0]*p[i];
   for(int r=1;r<=R;r++){float kr=k[r];for(int i=r;i<W-r;i++)q[i]+=kr*(p[i-r]+p[i+r]);for(int i=0;i<r;i++)q[i]+=kr*(p[0]+p[i+r]);for(int i=W-r;i<W;i++)q[i]+=kr*(p[i-r]+p[W-1]);}}
 #pragma omp parallel for
 for(int j=0;j<H;j++){float*q=b+(size_t)j*W;const float*p=tmp+(size_t)j*W;for(int i=0;i<W;i++)q[i]=k[0]*p[i];
   for(int r=1;r<=R;r++){const float*u=tmp+(size_t)(j-r<0?0:j-r)*W,*d=tmp+(size_t)(j+r>=H?H-1:j+r)*W;float kr=k[r];for(int i=0;i<W;i++)q[i]+=kr*(u[i]+d[i]);}}
}
// Landweber deblur + edge preserving smoothing (Charbonnier TV)
void deblur(const float*z,const float*wt,float*x,int H,int W,float sig,int it,float beta,float lam,float eps){
 size_t N=(size_t)H*W;float*a=malloc(N*4),*t=malloc(N*4),*g=malloc(N*4);int R=(int)ceilf(3*sig);float k[32],s=0;for(int i=0;i<=R;i++){k[i]=expf(-i*i/(2*sig*sig));s+=i?2*k[i]:k[i];}for(int i=0;i<=R;i++)k[i]/=s;
 memcpy(x,z,N*4);
 for(int n=0;n<it;n++){ conv(x,a,t,H,W,k,R);
  #pragma omp parallel for
  for(size_t i=0;i<N;i++)a[i]=(z[i]-a[i])*wt[i];
  conv(a,g,t,H,W,k,R);
  #pragma omp parallel for
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){size_t o=(size_t)j*W+i;float c=x[o];float u=0,ws=0;
    static const int DX[8]={1,-1,0,0,1,1,-1,-1},DY[8]={0,0,1,-1,1,-1,1,-1};
    for(int e=0;e<8;e++){int X=i+DX[e],Y=j+DY[e];if(X<0||Y<0||X>=W||Y>=H)continue;float d=x[(size_t)Y*W+X]-c;float w=(e<4?1.f:.7f)/sqrtf(d*d+eps*eps);u+=w*d;ws+=w;}
    t[o]=c+beta*g[o]+lam*u;}
  memcpy(x,t,N*4);
 }
 free(a);free(t);free(g);}
