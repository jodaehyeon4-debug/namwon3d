import numpy as np,ctypes as C,scipy.ndimage as nd,sys,time
from PIL import Image
L=C.CDLL("./libf.so"); f32=np.ctypeslib.ndpointer(np.float32,flags="C"); u8=np.ctypeslib.ndpointer(np.uint8,flags="C"); u16=np.ctypeslib.ndpointer(np.uint16,flags="C"); i32=np.ctypeslib.ndpointer(np.int32,flags="C")
L.oe.argtypes=[f32,C.c_int,C.c_int,C.c_int,f32,C.c_float,u8,f32,u8]; L.shed.argtypes=[u16,u8,C.c_int,C.c_int,i32]; L.shed.restype=C.c_int; L.merge.argtypes=[u16,i32,C.c_int,C.c_int,C.c_int,C.c_float,C.c_int,C.c_float]; L.merge.restype=C.c_int
X0,Z0,N=-20440.,-29920.,10560
A={k:np.load(f"loc_{k}.npy",mmap_mode='r') for k in("summer","autumn","early") if __import__('os').path.exists(f"loc_{k}.npy")}
wc=np.load("../raw/wc10.npy",mmap_mode='r'); chm=np.load("../raw/chm5.npy",mmap_mode='r')
def chans(j0,j1,i0,i1,pad=24):
    a0,a1,b0,b1=max(0,j0-pad),min(N,j1+pad),max(0,i0-pad),min(N,i1+pad); o=[];w=[]
    for k,q in A.items():
        v=[np.log(np.asarray(q[b,a0:a1,b0:b1],np.float32)+60) for b in range(3)]
        br=(v[0]+v[1]+v[2])/3; rg=v[0]-v[1]; gb=v[1]-v[2]
        for c,ww in((br,1.),(rg,1.),(gb,.6)): o.append(c-nd.gaussian_filter(c,12)); w.append(ww)
    return np.stack(o),np.array(w,np.float32),(a0,a1,b0,b1)
def energy(ch,w,mask,s2): 
    H,W=ch.shape[1:]; o=np.zeros((H,W),np.float32); a=np.zeros((H,W),np.uint8); L.oe(np.ascontiguousarray(ch,np.float32),len(ch),H,W,w,s2,np.ascontiguousarray(mask,np.uint8),o,a); return o,a
def rgb(k,j0,j1,i0,i1):
    q=A[k][:,j0:j1,i0:i1].astype(np.float32); return np.clip((np.maximum(q-np.array([120,250,300])[:,None,None],0)/3200)**.5,0,1).transpose(1,2,0)
if __name__=="__main__":
    t=time.time()
    for n,(x,z) in enumerate(((-1200,1200),(-3500,-9500),(-7800,5200))):
        j=int((z-Z0)/5)-190; i=int((x-X0)/5)-190; W=380
        ch,w,(a0,a1,b0,b1)=chans(j,j+W,i,i+W); m=np.ones(ch.shape[1:],np.uint8)
        for s2 in(3e-4,1e-3):
            e,a=energy(ch,w,m,s2); e=e[24:-24,24:-24]; print(n,s2,np.percentile(e,[5,25,50,75,95,99]).round(3))
        s=rgb("summer",j,j+W,i,i+W); au=rgb("autumn",j,j+W,i,i+W); v=np.clip(e/np.percentile(e,97),0,1); im=np.concatenate([s,au,np.repeat(v[...,None],3,2)],1); Image.fromarray((im*255).astype(np.uint8)).resize((W*3*2,W*2),0).save(f"t{n}.png")
    print(time.time()-t)
