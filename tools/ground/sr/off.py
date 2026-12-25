import numpy as np,json,shapely,time
from scipy import ndimage as nd
from rasterio import features
from affine import Affine
from veg import utm,E0,N1
from crop import KX,KY
import pyarrow.parquet as pq
t=time.time(); a=np.load("hr_summer.npy",mmap_mode='r'); w=np.load("hr_autumn.npy",mmap_mode='r')
B=[json.loads(l) for l in open("/home/user/w/raw/bld.json")]; P=[]
for b in B:
    if b['i']['a'] and b['i']['a']<90: continue
    P.append(shapely.Polygon(utm(np.array(b['r'][0]))))
S=pq.read_table("/home/user/w/raw/segment.parquet",columns=["class","geometry"]); g=shapely.from_wkb(S["geometry"].to_pylist()); c=S["class"].to_pylist(); wd={"motorway":11,"trunk":9,"primary":7,"secondary":6,"tertiary":4.5}
R=[shapely.transform(q,lambda p:np.c_[p] if 0 else __import__('crop').T.transform(p[:,0],p[:,1]) and np.stack(__import__('crop').T.transform(p[:,0],p[:,1]),1)).buffer(wd[k]) for q,k in zip(g,c) if k in wd]
print(len(P),len(R),round(time.time()-t,1))
n=768; f=np.fft.fftfreq(n); fy,fx=np.meshgrid(f,f,indexing='ij'); rr=np.hypot(fx,fy); bp=(rr>.02)&(rr<.3); wn=np.outer(np.hanning(n),np.hanning(n))
def ras(L,j,i): T0=Affine(5,0,E0+i*5,0,-5,N1-j*5); bx=shapely.box(E0+i*5,N1-(j+n)*5,E0+(i+n)*5,N1-j*5); s=[(q,1) for q in L if q.intersects(bx)]; k=4; T1=Affine(5/k,0,E0+i*5,0,-5/k,N1-j*5); return features.rasterize(s,out_shape=(n*k,n*k),transform=T1).reshape(n,k,n,k).mean((1,3)).astype(np.float32) if s else None
def pc(A,B):
    A=np.fft.fft2((A-nd.uniform_filter(A,31))*wn);Bf=np.fft.fft2((B-nd.uniform_filter(B,31))*wn); X=A*np.conj(Bf); g=np.sqrt(abs(X)); X=np.where(bp,X/np.maximum(abs(X),1e-9),0); c=np.fft.ifft2(X).real; p=np.unravel_index(np.argmax(c),c.shape); dy,dx=[float(q-n if q>n/2 else q) for q in p]
    for _ in range(8):
        ph=np.angle(X*np.exp(2j*np.pi*(fx*dx+fy*dy))); w=np.where(bp&(abs(ph)<1.6),g,0); M=np.array([[(w*fx*fx).sum(),(w*fx*fy).sum()],[(w*fx*fy).sum(),(w*fy*fy).sum()]]); v=np.array([(w*fx*ph).sum(),(w*fy*ph).sum()]); e=np.linalg.solve(M,v)/(2*np.pi); dx-=e[0];dy-=e[1]
    return dx,dy,c.max()/c.std()
from crop import T
for nm,x,z in(("city",200,-200),("west",-1800,900),("deok",-2190,-11530),("unbong",14300,-3300),("inwol",19500,-5500),("geumji",-6500,9500)):
    e,no=T.transform(127.378+x/KX,35.41-z/KY); i=int((e-E0)/5)-n//2; j=int((N1-no)/5)-n//2
    for k,h in(("summer",a),("autumn",w)):
        v=h[:,j:j+n,i:i+n].astype(np.float32); bad=v[0]/(v[1]+1); br=np.log(v[0]+100)   # 붉은빛: 식물이면 어둡다
        out=[]
        for L in(P,R):
            m=ras(L,j,i)
            out.append(tuple(np.round(pc(m,br),2)) if m is not None and m.mean()>.004 else None)
        print(nm,k,"건물",out[0],"길",out[1],round(time.time()-t,1),flush=True)
