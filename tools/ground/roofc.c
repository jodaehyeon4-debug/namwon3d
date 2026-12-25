#include <stddef.h>
#include <math.h>
#include <string.h>
// 건물 바닥 모양 → 5m 화소마다의 몫(사진기 번짐 포함). ox: 꼭짓점 x,z(화소 단위), off: 건물별 시작. 결과: (화소, 건물, 몫)
long cov(const float*v,const int*off,int nb,int N,float sig,int*op,int*ob,float*ow,long cap){long n=0;float k[15];int R=(int)ceilf(sig*3);if(R>7)R=7;float s=0;for(int i=-R;i<=R;i++){k[i+R]=expf(-.5f*i*i/(sig*sig));s+=k[i+R];}for(int i=0;i<=2*R;i++)k[i]/=s;
 static float a[400*400],t[400*400],c[400*400];
 for(int b=0;b<nb;b++){const float*p=v+2*off[b];int m=off[b+1]-off[b];float x0=1e9,x1=-1e9,y0=1e9,y1=-1e9;for(int i=0;i<m;i++){float x=p[2*i],y=p[2*i+1];if(x<x0)x0=x;if(x>x1)x1=x;if(y<y0)y0=y;if(y>y1)y1=y;}
  int ix=(int)floorf(x0)-R,iy=(int)floorf(y0)-R,w=(int)floorf(x1)+R+1-ix,h=(int)floorf(y1)+R+1-iy;if(w>400||h>400||m<3)continue;memset(a,0,sizeof(float)*w*h);
  int S=6;for(int j=R;j<h-R;j++)for(int sj=0;sj<S;sj++){float y=iy+j+(sj+.5f)/S;float xs[256];int q=0;for(int i=0,l=m-1;i<m;l=i++){float ya=p[2*i+1],yb=p[2*l+1];if((ya>y)!=(yb>y)&&q<255)xs[q++]=(p[2*l]-p[2*i])*(y-ya)/(yb-ya)+p[2*i];}
    for(int i=1;i<q;i++){float e=xs[i];int g=i-1;while(g>=0&&xs[g]>e){xs[g+1]=xs[g];g--;}xs[g+1]=e;}
    for(int e=0;e+1<q;e+=2){float A=xs[e]-ix,B=xs[e+1]-ix;for(int i=(int)A;i<=(int)B&&i<w;i++){if(i<0)continue;float l=A>i?A:i,r=B<i+1?B:i+1;if(r>l)a[j*w+i]+=(r-l)/S;}}}
  for(int j=0;j<h;j++)for(int i=0;i<w;i++){float u=0;for(int g=-R;g<=R;g++){int q=i+g;if(q>=0&&q<w)u+=a[j*w+q]*k[g+R];}t[j*w+i]=u;}
  for(int j=0;j<h;j++)for(int i=0;i<w;i++){float u=0;for(int g=-R;g<=R;g++){int q=j+g;if(q>=0&&q<h)u+=t[q*w+i]*k[g+R];}c[j*w+i]=u;}
  for(int j=0;j<h;j++)for(int i=0;i<w;i++){float u=c[j*w+i];int X=ix+i,Y=iy+j;if(u<.004f||X<0||Y<0||X>=N||Y>=N)continue;if(n>=cap)return -1;op[n]=Y*N+X;ob[n]=b;ow[n++]=u;}
 }return n;}
