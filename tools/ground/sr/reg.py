# 91장을 모두 한 장(기준)에 맞춘다: 경계 세기 그림으로 어긋남을 재면 계절이 달라도 맞는다
import numpy as np,json,concurrent.futures as cf,time,os
os.environ["OMP_NUM_THREADS"]="1"
from scipy import ndimage as nd
P=json.load(open("pick.json")); N=[x[0] for v in P.values() for x in v]; REF="S2A20221014"; n=512
wn=np.outer(np.hanning(n),np.hanning(n)).astype(np.float32); f=np.fft.fftfreq(n); fy,fx=np.meshgrid(f,f,indexing='ij'); R=np.hypot(fx,fy); bp=(R>.03)&(R<.40)
BL=[(j,i) for j in range(600,4900,1200) for i in range(600,4900,1200)]
def feat(k,j,i):
    a=np.log(np.maximum(np.load(f"s2/{k}_B04.npy",mmap_mode='r')[j:j+n,i:i+n].astype(np.float32),50)); b=np.log(np.maximum(np.load(f"s2/{k}_B08.npy",mmap_mode='r')[j:j+n,i:i+n].astype(np.float32),50))
    s=np.load(f"s2/{k}_SCL.npy",mmap_mode='r')[j//2:(j+n)//2,i//2:(i+n)//2]; bad=np.isin(s,(0,1,3,8,9,10)).mean()
    e=0
    for v in(a,b): v=np.clip(v-nd.uniform_filter(v,9),-.8,.8); e=e+np.hypot(nd.sobel(v,0),nd.sobel(v,1))
    e=np.sqrt(e); return (e-nd.uniform_filter(e,15))*wn,bad
RF={}
def one(k):
    out=[]
    for j,i in BL:
        B,bb=feat(k,j,i)
        if bb>.08: continue
        if (j,i) not in RF: RF[j,i]=np.fft.fft2(feat(REF,j,i)[0])
        A=RF[j,i];B=np.fft.fft2(B); X=A*np.conj(B); g=np.sqrt(abs(X)); X=np.where(bp,X/np.maximum(abs(X),1e-9),0); c=np.fft.ifft2(X).real; p=np.unravel_index(np.argmax(c),c.shape); dy,dx=[float(q-n if q>n/2 else q) for q in p]
        if abs(dx)>4 or abs(dy)>4: continue
        for _ in range(6):
            ph=np.angle(X*np.exp(2j*np.pi*(fx*dx+fy*dy))); w=np.where(bp&(abs(ph)<1.6),g,0); M=np.array([[(w*fx*fx).sum(),(w*fx*fy).sum()],[(w*fx*fy).sum(),(w*fy*fy).sum()]]); v=np.array([(w*fx*ph).sum(),(w*fy*ph).sum()]); e=np.linalg.solve(M,v)/(2*np.pi); dx-=e[0];dy-=e[1]
        out.append((dx,dy))
    o=np.array(out) if out else np.zeros((1,2)); m=np.median(o,0); return k,m.tolist(),np.percentile(abs(o-m),70,axis=0).tolist(),len(out)
if __name__=="__main__":
    t=time.time(); 
    with cf.ProcessPoolExecutor(2) as ex: r=list(ex.map(one,N))
    json.dump({k:[m,s,c] for k,m,s,c in r},open("reg.json","w")); 
    for k,m,s,c in r[::9]: print(k,np.round(m,2),np.round(s,2),c)
    S=np.array([s for _,_,s,_ in r]); print("spread med/max",np.median(S,0),S.max(0),round(time.time()-t,1))
