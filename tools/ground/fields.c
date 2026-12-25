// 논밭 경계: 방향별 에너지 → 물막이 나누기 → 약한 경계 합치기 → 이웃 경계선 뽑기
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <omp.h>
#include <stddef.h>
#define NO 12
#define R 7
#define D (2*R+1)
static float KE[NO][D*D],KO[NO][D*D]; static int init=0;
static void mk(float sw,float sl){ for(int k=0;k<NO;k++){ float th=M_PI*k/NO,c=cosf(th),s=sinf(th),se=0,sa=0,so=0; for(int y=-R;y<=R;y++)for(int x=-R;x<=R;x++){ float u=x*c+y*s,v=-x*s+y*c,g=expf(-v*v/(2*sl*sl)),a=u/sw; int o=(y+R)*D+x+R; KE[k][o]=(1-a*a)*expf(-a*a/2)*g; KO[k][o]=a*expf(-a*a/2)*g; se+=KE[k][o]; }
   se/=D*D; for(int o=0;o<D*D;o++){KE[k][o]-=se;sa+=fabsf(KE[k][o]);so+=fabsf(KO[k][o]);} for(int o=0;o<D*D;o++){KE[k][o]/=sa;KO[k][o]/=so;} } init=1; }
// ch: C장 (C,H,W) 로그 밝기, 이미 넓은 변화는 뺀 것. mask가 0이면 건너뜀. out: 최대 에너지, ang: 방향
void oe(const float*ch,int C,int H,int W,const float*wt,float s2,const uint8_t*mask,float*out,uint8_t*ang){
  if(!init)mk(1.0f,2.6f);
  #pragma omp parallel for schedule(dynamic,4)
  for(int j=R;j<H-R;j++)for(int i=R;i<W-R;i++){ size_t o=(size_t)j*W+i; if(!mask[o])continue; float ac[NO]={0};
    for(int c=0;c<C;c++){ const float*p=ch+(size_t)c*H*W+o; float buf[D*D]; for(int y=-R;y<=R;y++)memcpy(buf+(y+R)*D,p+(ptrdiff_t)y*W-R,D*4);
      for(int k=0;k<NO;k++){ float e=0,d=0; const float*a=KE[k],*b=KO[k];
        #pragma omp simd reduction(+:e,d)
        for(int q=0;q<D*D;q++){e+=a[q]*buf[q];d+=b[q]*buf[q];} float r=e*e*.8f+d*d; ac[k]+=wt[c]*r/(r+s2); } }
    int b=0; for(int k=1;k<NO;k++)if(ac[k]>ac[b])b=k; out[o]=ac[b]; ang[o]=b; }
}
// 물막이: v(0..1023) 낮은 곳부터 채운다. 씨앗은 평평한 최저점. 돌려주는 값은 조각 수
int shed(const uint16_t*v,const uint8_t*mask,int H,int W,int32_t*lab){
  size_t N=(size_t)H*W; memset(lab,0,N*4); int n=0; const int DX[4]={1,-1,0,0},DY[4]={0,0,1,-1};
  // 최저점 찾기(8이웃보다 크지 않은 평평한 덩이)
  uint8_t*st=calloc(N,1); size_t cap=1<<20; uint32_t*q=malloc(cap*4);
  uint32_t*head=malloc(1025*4),*next=malloc(N*4); uint32_t tail[1025]; for(int i=0;i<=1024;i++)head[i]=0xffffffff;
  #define PUSH(o,lv) do{ next[o]=0xffffffff; if(head[lv]==0xffffffff)head[lv]=o; else next[tail[lv]]=o; tail[lv]=o; }while(0)
  for(size_t o=0;o<N;o++){ if(!mask[o]||st[o])continue; int x=o%W,y=o/W; size_t a=0,b=0; q[b++]=o; st[o]=1; int mn=1; while(a<b){ uint32_t c=q[a++]; int cx=c%W,cy=c/W; for(int d=0;d<4;d++){ int X=cx+DX[d],Y=cy+DY[d]; if(X<0||Y<0||X>=W||Y>=H)continue; size_t p=(size_t)Y*W+X; if(!mask[p])continue; if(v[p]<v[c])mn=0; else if(v[p]==v[c]&&!st[p]){ st[p]=1; if(b==cap){cap*=2;q=realloc(q,cap*4);} q[b++]=p; } } }
    if(mn){ n++; for(size_t k=0;k<b;k++){ lab[q[k]]=n; PUSH(q[k],v[q[k]]); } } (void)x;(void)y; }
  for(int lv=0;lv<1024;lv++){ while(head[lv]!=0xffffffff){ uint32_t c=head[lv]; head[lv]=next[c]; int cx=c%W,cy=c/W; for(int d=0;d<4;d++){ int X=cx+DX[d],Y=cy+DY[d]; if(X<0||Y<0||X>=W||Y>=H)continue; size_t p=(size_t)Y*W+X; if(!mask[p]||lab[p])continue; lab[p]=lab[c]; int l=v[p]>lv?v[p]:lv; PUSH(p,l); } } }
  free(st);free(q);free(head);free(next); return n; }
// 합치기: 이웃 경계의 평균 세기가 th보다 약하면 약한 것부터 합친다. 작은 조각(amin 화소)은 가장 약한 이웃에 붙인다
typedef struct{int32_t a,b;float s;float n;} E_;
static int cmpk(const void*x,const void*y){const E_*p=x,*q=y;return p->a!=q->a?(p->a<q->a?-1:1):p->b!=q->b?(p->b<q->b?-1:1):0;}
static int fnd(int32_t*u,int x){while(u[x]!=x){u[x]=u[u[x]];x=u[x];}return x;}
int merge(const uint16_t*v,int32_t*lab,int H,int W,int n,float th,int amin,float big){
  size_t N=(size_t)H*W; size_t cap=1<<22,m=0; E_*e=malloc(cap*sizeof(E_));
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){ size_t o=(size_t)j*W+i; int a=lab[o]; if(!a)continue; for(int d=0;d<2;d++){ if(d?j+1>=H:i+1>=W)continue; size_t p=d?o+W:o+1; int b=lab[p]; if(!b||a==b)continue; if(m==cap){cap*=2;e=realloc(e,cap*sizeof(E_));} float w=v[o]>v[p]?v[o]:v[p]; e[m].a=a<b?a:b;e[m].b=a<b?b:a;e[m].s=w;e[m].n=1;m++; } }
  int32_t*u=malloc((n+1)*4); float*ar=calloc(n+1,4); for(int i=0;i<=n;i++)u[i]=i; for(size_t o=0;o<N;o++)ar[lab[o]]+=1;
  for(int it=0;it<60;it++){ // 여러 번에 나누어 조금씩 문턱을 올린다
    for(size_t k=0;k<m;k++){int a=fnd(u,e[k].a),b=fnd(u,e[k].b);e[k].a=a<b?a:b;e[k].b=a<b?b:a;}
    qsort(e,m,sizeof(E_),cmpk); size_t w=0; for(size_t k=0;k<m;k++){ if(e[k].a==e[k].b)continue; if(w&&e[w-1].a==e[k].a&&e[w-1].b==e[k].b){e[w-1].s+=e[k].s;e[w-1].n+=e[k].n;} else e[w++]=e[k]; } m=w;
    // 조각마다 가장 약한 이웃
    float*bs=malloc((n+1)*4); int32_t*bi=malloc((n+1)*4); for(int i=0;i<=n;i++){bs[i]=1e9;bi[i]=-1;}
    for(size_t k=0;k<m;k++){ float s=e[k].s/e[k].n; if(s<bs[e[k].a]){bs[e[k].a]=s;bi[e[k].a]=k;} if(s<bs[e[k].b]){bs[e[k].b]=s;bi[e[k].b]=k;} }
    float t=th*(it<40?.25f+.75f*it/40.f:1.f); int ch=0;
    for(size_t k=0;k<m;k++){ int a=e[k].a,b=e[k].b; float s=e[k].s/e[k].n; int sm=ar[a]<amin||ar[b]<amin; float lim=t; if(ar[a]+ar[b]>big)lim*=.62f; if(sm)lim=it<40?t*1.3f:1e8;
      if(s<lim&&(bi[a]==(int)k||bi[b]==(int)k)&&(!sm||bi[ar[a]<ar[b]?a:b]==(int)k)){ int x=fnd(u,a),y=fnd(u,b); if(x!=y&&x==a&&y==b){ u[y]=x; ar[x]+=ar[y]; ch++; bi[a]=bi[b]=-2; } } }
    free(bs);free(bi); if(!ch&&it>=42)break; }
  int32_t*rn=calloc(n+1,4); int c=0; for(int i=1;i<=n;i++){int r=fnd(u,i); if(!rn[r])rn[r]=++c;} for(size_t o=0;o<N;o++)if(lab[o])lab[o]=rn[fnd(u,lab[o])];
  free(e);free(u);free(ar);free(rn); return c; }
