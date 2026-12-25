import numpy as np,json,ctypes as C,sys,time,os
from scipy import ndimage as nd
L=C.CDLL("./libsr.so"); fp=np.ctypeslib.ndpointer(np.float32,flags="C")
L.fuse.argtypes=[fp,C.c_int,C.c_int,C.c_int,fp,fp,fp,C.c_int,C.c_float,fp,fp]; L.deblur.argtypes=[fp,fp,fp,C.c_int,C.c_int,C.c_float,C.c_int,C.c_float,C.c_float,C.c_float]
t0=time.time(); lg=lambda *a:print(round(time.time()-t0,1),*a,flush=True)
def lps(a,m,s): # 가린 곳을 빼고 뭉갠 평균(1/8 크기)
    h,w=a.shape; H,W=h//8*8,w//8*8; q=np.where(m,a,0)[:H,:W].reshape(H//8,8,W//8,8).sum((1,3)); n=m[:H,:W].reshape(H//8,8,W//8,8).sum((1,3)).astype(np.float32)
    q=nd.gaussian_filter(q,s/8,mode='nearest'); n=nd.gaussian_filter(n,s/8,mode='nearest'); r=q/np.maximum(n,1e-3); return np.where(n<2,np.nan,r).astype(np.float32)
def up8(r,h,w):
    c=(np.arange(h)+.5)/8-.5; d=(np.arange(w)+.5)/8-.5; return nd.map_coordinates(r,np.meshgrid(c,d,indexing='ij'),order=1,mode='nearest',output=np.float32)
def shift_of(a,b,ma): # b를 얼마나 옮기면 a가 되나: 블록마다 위상 상관
    out=[]; n=512; H,W=a.shape; wn=np.outer(np.hanning(n),np.hanning(n)).astype(np.float32); f=np.fft.fftfreq(n); fy,fx=np.meshgrid(f,f,indexing='ij'); R=np.hypot(fx,fy); bp=(R>.03)&(R<.42)
    for j in range(200,H-n,620):
        for i in range(200,W-n,620):
            if ma[j:j+n,i:i+n].mean()<.93: continue
            A=np.fft.fft2(a[j:j+n,i:i+n]*wn);B=np.fft.fft2(b[j:j+n,i:i+n]*wn); X=A*np.conj(B); X=np.where(bp,X/np.maximum(abs(X),1e-6),0)
            c=np.fft.ifft2(X).real; p=np.unravel_index(np.argmax(c),c.shape)
            if min(p[0],n-p[0])>3 or min(p[1],n-p[1])>3: continue
            # 부분 화소: 위상 기울기를 최소제곱으로 다듬기
            dy,dx=[q-n if q>n/2 else q for q in p]; g=abs(A*B); 
            for _ in range(6):
                ph=np.angle(X*np.exp(2j*np.pi*(fx*dx+fy*dy))); w=np.where(bp&(abs(ph)<1.6),np.sqrt(g),0); 
                M=np.array([[(w*fx*fx).sum(),(w*fx*fy).sum()],[(w*fx*fy).sum(),(w*fy*fy).sum()]]); v=np.array([(w*fx*ph).sum(),(w*fy*ph).sum()]); e=np.linalg.solve(M,v)/(2*np.pi); dx-=e[0];dy-=e[1]
            out.append((dx,dy,c[p]))
    if not out: return None
    o=np.array(out); return np.median(o[:,0]),np.median(o[:,1]),np.percentile(abs(o[:,0]-np.median(o[:,0])),70),len(o),np.median(o[:,2])
def season(k,f=2,it=36):
    P=json.load(open("pick.json"))[k]; P=[p for p in P if all(os.path.exists(f"s2/{p[0]}_{b}.npy") for b in("B02","B03","B04","SCL"))]; K=len(P); lg(k,K)
    H,W=np.load(f"s2/{P[0][0]}_B04.npy",mmap_mode='r').shape; M=[]
    for p in P:
        s=np.load(f"s2/{p[0]}_SCL.npy"); b=np.isin(s,(0,1,3,8,9,10)); b=nd.binary_opening(b,iterations=1); b=nd.binary_dilation(b,iterations=5); M.append(~np.kron(b,np.ones((2,2),bool))[:H,:W])
    lg("mask",[round(float(m.mean()),2) for m in M])
    def ld(i,b):
        a=np.load(f"s2/{P[i][0]}_{b}.npy").astype(np.float32)
        return a-1000 if P[i][2] and P[i][2]>='04.00' and not P[i][3] else a
    ref=ld(0,"B04"); hp=lambda a:a-nd.uniform_filter(a,9); hr=hp(np.clip(ref,0,4000)); sh=[(0,0)]
    import concurrent.futures as cf
    def one(i): return shift_of(hr,hp(np.clip(ld(i,"B04"),0,4000)),M[0]&M[i])
    with cf.ThreadPoolExecutor(3) as ex: r=list(ex.map(one,range(1,K)))
    use=[0]
    for i,q in enumerate(r,1):
        print(P[i][0],q)
        if q and q[2]<.12 and abs(q[0])<2.5 and abs(q[1])<2.5: sh.append((q[0],q[1])); use.append(i)
    s=np.array(sh,np.float32); s-=np.median(s,0); lg("use",len(use),"shift sd",s.std(0)); res=[]
    for b in("B04","B03","B02"):
        y=np.empty((len(use),H,W),np.float32); ls=[]
        for n,i in enumerate(use): y[n]=ld(i,b); ls.append(lps(y[n],M[i],50))
        ml=np.nanmedian(np.stack(ls),0)
        for n,i in enumerate(use): g=np.nan_to_num(np.clip(ml/np.maximum(ls[n],1),.5,2),nan=1.); y[n]*=up8(g.astype(np.float32),H,W); y[n][~M[i]]=np.nan
        lg("load",b)
        z=np.empty((H*f,W*f),np.float32);c=np.empty_like(z); L.fuse(y,len(use),H,W,s[:,0].copy(),s[:,1].copy(),np.ones(len(use),np.float32),f,.42,z,c); del y; lg("fuse",b,float(np.isnan(z).mean()))
        if np.isnan(z).any(): ix=nd.distance_transform_edt(np.isnan(z),return_distances=False,return_indices=True); z=z[tuple(ix)]
        x=np.empty_like(z); wt=np.clip(c/2.5,.25,1).astype(np.float32); L.deblur(z,wt,x,H*f,W*f,.52*f+.12*f,it,1.0,.55,9.); lg("deblur",b); res.append(np.stack([z,x]) if len(sys.argv)>3 else x)
    np.save(f"hr_{k}.npy",np.stack(res).clip(0,65535).astype(np.uint16)); lg("saved")
if __name__=="__main__": season(sys.argv[1])
