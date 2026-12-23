import numpy as np, json, gzip, base64
from PIL import Image
m=json.load(open('/home/user/namwon3d/data/meta.json')); im=np.array(Image.open('/home/user/namwon3d/data/adm_id.png')); print(im.shape,im.dtype,np.unique(im)[:30])
if im.ndim==3: im=im[...,0]
H=26624;n=im.shape[0]
for sg in (1,-1):
  ok=0
  for a in m['adm']:
    i=int((a['x']-6000+H)/(2*H)*n); j=int((a['z']-sg*3000+H)/(2*H)*n); ok+= im[j,i]==a['id']
  print('cy sign',sg,ok,len(m['adm']))
# 내 지도 네모(2048)로 옮기기
sg=max((1,-1),key=lambda s:sum(im[int((a['z']-s*3000+H)/(2*H)*n),int((a['x']-6000+H)/(2*H)*n)]==a['id'] for a in m['adm']))
N=2048;x=-20440+(np.arange(N)+.5)*52800/N;z=-29920+(np.arange(N)+.5)*52800/N
i=np.floor((x-6000+H)/(2*H)*n).astype(int);j=np.floor((z-sg*3000+H)/(2*H)*n).astype(int)
o=np.zeros((N,N),np.uint8);I,J=np.meshgrid(i,j);k=(I>=0)&(I<n)&(J>=0)&(J<n);o[k]=im[J[k],I[k]];o[o>23]=0
Image.fromarray(o).save('/home/user/nw/data/adm.png');print((o>0).sum()*(52.8/N)**2,'km2')
json.dump(dict(adm=[{q:a[q] for q in('id','name','pop','age65','ratio65','age6_11','area_km2','density','shops','buildings','x','z')} for a in m['adm']],rivers=[{q:r[q] for q in('name','grade','x','z')} for r in m['rivers']],total=m['stats_total'],src=m['sources']),open('/home/user/nw/data/meta.json','w'),ensure_ascii=False)
# 물길이 지도 밖으로 나가는 곳
D=np.frombuffer(gzip.decompress(base64.b64decode(open('/home/user/nw/data/flow.txt').read())),np.uint8).reshape(2048,2048)
A=np.fromfile('raw/acc.f32',np.float32);print(A.size);A=A.reshape(int(A.size**.5),-1)
e=np.argwhere(D==255);v=sorted([(A[a,b]*(52.8/2048)**2,b,a) for a,b in e],reverse=True)[:16]
for q in v:print('%.0fkm2'%q[0],-20440+q[1]*25.78,-29920+q[2]*25.78)
