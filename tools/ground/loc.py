import numpy as np,ctypes as C,sys,time,json,os
sys.path.insert(0,"../sr"); from crop import T,KX,KY
X0,Z0,S,N=-20440.,-29920.,52800.,10560
L=C.CDLL("./libw.so"); f32=np.ctypeslib.ndpointer(np.float32,flags="C"); u16=np.ctypeslib.ndpointer(np.uint16,flags="C"); L.warp.argtypes=[u16,C.c_int,C.c_int,f32,f32,C.c_int,C.c_int,C.c_int,f32]
def grid(dx,dy,x0=X0,z0=Z0,n=N,st=5.,gs=64,px=5.):
    g=n//gs+2; x=x0+(np.arange(g)*gs+.5)*st; z=z0+(np.arange(g)*gs+.5)*st; X,Z=np.meshgrid(x,z); e,no=T.transform(127.378+X/KX,35.41-Z/KY); return ((e-331500)/px-.5-dx*5/px).astype(np.float32),((3950400-no)/px-.5-dy*5/px).astype(np.float32),g,gs
def warp(b,off,**k):
    u,v,g,gs=grid(*off,**k); n=k.get("n",N); o=np.empty((n,n),np.float32); L.warp(np.ascontiguousarray(b),b.shape[0],b.shape[1],np.ascontiguousarray(u),np.ascontiguousarray(v),g,gs,n,o); return o
if __name__=="__main__":
    O=json.load(open("off.json")); t=time.time()
    for k in sys.argv[1:]:
        a=np.load(f"../sr/hr_{k}.npy",mmap_mode='r'); o=np.lib.format.open_memmap(f"loc_{k}.npy",'w+',np.uint16,(a.shape[0],N,N))
        for i in range(a.shape[0]): o[i]=np.clip(warp(np.asarray(a[i]),O[k.replace('8','')])+.5,1,65535)
        o.flush(); print(k,a.shape,round(time.time()-t,1),flush=True)
