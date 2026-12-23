#include <stdio.h>
#include <stdlib.h>
#include <string.h>
// priority flood + D8 on n*n float heights; writes dir u8 (0-7,255 out), acc f32
typedef struct{float z;int i;}Q;static Q*q;static int qn;
static void push(float z,int i){int c=qn++;while(c&&q[(c-1)/2].z>z){q[c]=q[(c-1)/2];c=(c-1)/2;}q[c].z=z;q[c].i=i;}
static Q pop(){Q r=q[0],l=q[--qn];int c=0;for(;;){int k=2*c+1;if(k>=qn)break;if(k+1<qn&&q[k+1].z<q[k].z)k++;if(q[k].z>=l.z)break;q[c]=q[k];c=k;}q[c]=l;return r;}
int main(int a,char**v){int n=atoi(v[1]);long N=(long)n*n;float*h=malloc(N*4);unsigned char*d=malloc(N);char*s=calloc(N,1);int*o=malloc(N*4);float*A=malloc(N*4);long m=0;q=malloc(N*2*sizeof(Q));
FILE*f=fopen(v[2],"rb");fread(h,4,N,f);fclose(f);int dx[]={1,1,0,-1,-1,-1,0,1},dy[]={0,1,1,1,0,-1,-1,-1};
for(int i=0;i<n;i++){int e[]={i,(n-1)*n+i,i*n,i*n+n-1};for(int k=0;k<4;k++)if(!s[e[k]]){s[e[k]]=1;d[e[k]]=255;push(h[e[k]],e[k]);}}
while(qn){Q c=pop();o[m++]=c.i;int x=c.i%n,y=c.i/n;for(int k=0;k<8;k++){int X=x+dx[k],Y=y+dy[k];if(X<0||Y<0||X>=n||Y>=n)continue;int j=Y*n+X;if(s[j])continue;s[j]=1;d[j]=(k+4)&7;float z=h[j]>c.z?h[j]:c.z+1e-4f;push(z,j);}}
for(long i=0;i<N;i++)A[i]=1;for(long i=m-1;i>=0;i--){int c=o[i];if(d[c]<8)A[(c/n+dy[d[c]])*n+c%n+dx[d[c]]]+=A[c];}
f=fopen(v[3],"wb");fwrite(d,1,N,f);fclose(f);f=fopen(v[4],"wb");fwrite(A,4,N,f);fclose(f);}
