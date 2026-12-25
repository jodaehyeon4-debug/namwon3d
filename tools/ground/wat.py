# 물 비율(5m 격자): 마른 철 근적외선으로 진짜 물길·모래톱을 가른다
import numpy as np,scipy.ndimage as nd
from loc import warp,N
R=np.load("ras.npz"); off=(0.,.2)
def w10(n): return warp(np.load(n),off,px=10.) if 0 else None
from loc import grid,L
def W(n):
    b=np.load(n); u,v,g,gs=grid(0,.4,px=10.); o=np.empty((N,N),np.float32); L.warp(np.ascontiguousarray(b),b.shape[0],b.shape[1],np.ascontiguousarray(u),np.ascontiguousarray(v),g,gs,N,o); return o
nir=W("m_dry_B08.npy"); gr=W("m_dry_B03.npy"); np.save("nir_dry.npy",nir.astype(np.float32)); 
lim=nd.binary_dilation(R["wp"]|R["wl"],iterations=9)|(np.load("../raw/wc10.npy").repeat(2,0).repeat(2,1)==80)
nd_=(gr-nir)/(gr+nir+1); f=np.clip((1500-nir)/900.,0,1)*np.clip((nd_+.12)/.24,0,1); f[~lim]=0; np.save("water.npy",(f*255).astype(np.uint8)); print("water",(f>.5).mean(),R["wp"].mean())
from PIL import Image
for n,(x,z) in enumerate(((600,900),(-9500,11000),(-2000,4000))):
    W_=400;j=int((z+29920)/5)-W_//2;i=int((x+20440)/5)-W_//2; a=np.asarray(np.load("loc_autumn.npy",mmap_mode='r')[:,j:j+W_,i:i+W_]).astype(np.float32); s=np.clip(a/2600,0,1)**.5; s=(s.transpose(1,2,0)*255).astype(np.uint8); t=s.copy(); q=f[j:j+W_,i:i+W_]; t[...,2]=np.maximum(t[...,2],(q*255).astype(np.uint8)); p=R["wp"][j:j+W_,i:i+W_]>0; e=p^nd.binary_erosion(p); t[e]=(255,60,60); Image.fromarray(np.concatenate([s,t],1)).resize((W_*4,W_*2),1).save(f"wa{n}.png")
a=[np.asarray(Image.open(f"wa{n}.png")) for n in range(3)]; Image.fromarray(np.concatenate(a,0)).save("wa.png")
