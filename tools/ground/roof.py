# 건물마다 진짜 지붕 색: 다섯 계절 사진(5m)에서 바닥 모양과 사진기 번짐을 풀어 구한다
import numpy as np,ctypes as C,json,sys,time,scipy.sparse as sp,scipy.sparse.linalg as sl,scipy.ndimage as nd
from enc import haze,SEAS,N
t0=time.time(); B=[json.loads(l) for l in open("/home/user/w/raw/bld.json")]
def cell(b): i=b["i"]; return (int((i["x"]+21000)//1000),int((i["z"]+30000)//1000))
B.sort(key=lambda b:(cell(b)[1],cell(b)[0],b["k"])); B+=[json.loads(l) for l in open("/home/user/w/raw/bld2.json")]; nb=len(B); V=[];off=[0]
for b in B: r=np.array(max(b["r"],key=len),float); V.append(np.c_[(r[:,0]+20440)/5,(r[:,1]+29920)/5]); off.append(off[-1]+len(r))
V=np.ascontiguousarray(np.concatenate(V).astype(np.float32)); off=np.array(off,np.int32); hh=np.array([float(b["i"]["h"] or 3) for b in B])
L=C.CDLL("./libr.so"); L.cov.restype=C.c_long; pf=lambda a:a.ctypes.data_as(C.c_void_p)
def W(sig):
    cap=12_000_000; p=np.empty(cap,np.int32);q=np.empty(cap,np.int32);w=np.empty(cap,np.float32); n=L.cov(pf(V),pf(off),nb,N,C.c_float(sig),pf(p),pf(q),pf(w),C.c_long(cap)); assert n>0; return p[:n],q[:n],w[:n]
def solve(sig,seas,lam=.06,it=4,verbose=1,sub=None):
    p,q,w=W(sig); u,pi=np.unique(p,return_inverse=True); A=sp.csr_matrix((w,(pi,q)),shape=(len(u),nb)); cv=np.minimum(np.asarray(A.sum(1)).ravel(),1.); area=np.asarray(A.sum(0)).ravel(); cov=np.zeros(N*N,np.float32); cov[u]=cv; cov=cov.reshape(N,N)
    if verbose: print("nnz",len(w),"pix",len(u),round(time.time()-t0,1),flush=True)
    gw=np.clip(1-cov/.92,0,1)**2; gd=gw/np.maximum(1-cov,.08); blk=lambda a:a.reshape(N//4,4,N//4,4).mean((1,3)); den=nd.gaussian_filter(blk(gw),.8); R={}; res={}; AtA=(A.T@A+lam*sp.identity(nb)).tocsr(); M=sp.diags(1/AtA.diagonal())
    for k in seas:
        o=np.load(f"loc_{k}.npy",mmap_mode='r'); h=haze(k); out=np.empty((nb,3),np.float32); e=[]
        for c in range(3):
            I=np.clip(np.asarray(o[c],np.float32)-h[c],20,None); y=I.ravel()[u]; x=np.asarray(A.T@y)/np.maximum(area,1e-3); x0=None
            for i in range(it):
                full=I.copy(); full.ravel()[u]-=A@x; num=blk(full*gd); g=nd.gaussian_filter(num,.8)/np.maximum(den,1e-4); G=nd.map_coordinates(g,[((u//N)+.5)/4-.5,((u%N)+.5)/4-.5],order=1,mode='nearest')
                rhs=y-(1-cv)*G; pr=np.clip(np.asarray(A.T@y)/np.maximum(area,1e-3),50,6000); x,_=sl.cg(AtA,A.T@rhs+lam*pr,x0=x,maxiter=60,M=M,rtol=1e-4); x=np.clip(x,60,9000)
            r=(A@x+(1-cv)*G-y); m=cv>.5; e.append(float(np.sqrt(np.mean(r[m]**2))/np.mean(y[m]))); out[:,c]=x
        R[k]=out; res[k]=e
        if verbose: print(k,"rel.err",np.round(e,4),"med",np.median(out,0).round(),round(time.time()-t0,1),flush=True)
    return R,area,res
if __name__=="__main__":
    if sys.argv[1]=="sig":
        for s in [float(x) for x in sys.argv[2].split(",")]: R,a,e=solve(s,["autumn"],it=3,verbose=0); print(s,np.round(e["autumn"],4),round(time.time()-t0,1),flush=True)
    else:
        R,a,e=solve(float(sys.argv[1]),SEAS); np.savez("roof.npz",area=a,h=hh,**R)
