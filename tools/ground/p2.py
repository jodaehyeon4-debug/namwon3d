# 2) 나누기 → 합치기 → 경계선 → 다각형
import numpy as np,scipy.ndimage as nd,time,sys,ctypes as C
from ftest import L,u16,i32,u8,f32,N,X0,Z0
LA=C.CDLL("./liba.so"); LA.arcs.argtypes=[i32,C.c_int,C.c_int,C.c_float,i32,i32,f32,C.c_int,C.c_int]; LA.arcs.restype=C.c_int
t=time.time()
def seg(E,m,burn,th=.30,amin=20,big=600):
    H,W=E.shape; v=np.clip(nd.gaussian_filter(E,.6)*1023,0,1000); v[burn>0]=1023; v=v.astype(np.uint16); lab=np.zeros((H,W),np.int32); n=L.shed(v,m,H,W,lab); print("shed",n,round(time.time()-t,1),flush=True)
    # 길 위 화소는 경계 세기를 낮춰 얇은 조각이 이웃에 붙게 하되, 양쪽이 서로 붙지는 않게 따로 떼어 둔다
    n2=L.merge(v,lab,H,W,n,th*1023,amin,big); print("merge",n2,round(time.time()-t,1),flush=True); return lab,n2
def polys(lab,tol=.72):
    H,W=lab.shape; ma=3000000; arc=np.zeros((ma,4),np.int32); off=np.zeros(ma+1,np.int32); pts=np.zeros((9000000,2),np.float32); n=LA.arcs(np.ascontiguousarray(lab),H,W,tol,arc,off,pts,ma,9000000); print("arcs",n,round(time.time()-t,1),flush=True); arc=arc[:n]; off=off[:n+1]
    ids=np.r_[arc[:,2],arc[:,3]]; a=np.r_[np.arange(n),np.arange(n)]; d=np.r_[np.zeros(n,bool),np.ones(n,bool)]; k=ids>0; ids,a,d=ids[k],a[k],d[k]; o=np.argsort(ids,kind='stable'); ids,a,d=ids[o],a[o],d[o]; st=np.flatnonzero(np.r_[True,ids[1:]!=ids[:-1]]); en=np.r_[st[1:],len(ids)]
    out=[]; S=arc[:,0].tolist(); F=arc[:,1].tolist(); al=a.tolist(); dl=d.tolist(); ol=off.tolist()
    for s,e in zip(st.tolist(),en.tolist()):
        use={}; 
        for q in range(s,e): x=al[q]; r=dl[q]; use.setdefault(F[x] if r else S[x],[]).append((x,r,S[x] if r else F[x]))
        best=None;ba=0
        while use:
            k0=next(iter(use)); k=k0; ring=[]
            while True:
                l=use.get(k)
                if not l: break
                x,r,k2=l.pop()
                if not l: del use[k]
                p=pts[ol[x]:ol[x+1]]; ring.append((p[::-1] if r else p)[:-1]); k=k2
                if k==k0: break
            R=np.concatenate(ring) if ring else None
            if R is None or len(R)<3: continue
            ar=abs((R[:,0]*np.roll(R[:,1],-1)-np.roll(R[:,0],-1)*R[:,1]).sum())/2
            if ar>ba: ba=ar;best=R
        if best is not None: out.append((int(ids[s]),best,ba))
    print("polys",len(out),round(time.time()-t,1),flush=True); return out
if __name__=="__main__":
    import pickle; E=np.load("energy.npy",mmap_mode='r'); m=np.load("mask.npy"); R=np.load("ras.npz"); burn=R["rd"]|R["wl"]
    if len(sys.argv)>1: x,z,W=map(int,sys.argv[1:4]); j=int((z-Z0)/5)-W//2; i=int((x-X0)/5)-W//2; s=(slice(j,j+W),slice(i,i+W)); E=np.asarray(E[s]); m=np.ascontiguousarray(m[s]); burn=burn[s]
    lab,n=seg(np.asarray(E),m,burn); np.save("lab.npy" if len(sys.argv)<2 else "labc.npy",lab); P=polys(lab); pickle.dump(P,open("poly.pkl" if len(sys.argv)<2 else "polyc.pkl","wb"))
    a=np.array([p[2]*25 for p in P]); v=np.array([len(p[1]) for p in P]); print("area m2",np.percentile(a,[5,25,50,75,95]).round(),"verts",v.mean(),np.percentile(v,[50,95,99.5]))
