import numpy as np,pickle,gzip,sys
from scipy import ndimage as nd
from PIL import Image
from terr import *
H=np.load("raw/H.npy"); flat=np.load("raw/flat.npy")
def gz(n,b): open("out/"+n,"wb").write(gzip.compress(b,9)); print(n,len(b),"->",len(gzip.compress(b,9)))
# heights u16, 3 cm steps -> 2nd order residual
hq=np.round(H*10).astype(np.int32)          # 10 cm
r=hq.copy(); r[1:,1:]=hq[1:,1:]-hq[1:,:-1]-hq[:-1,1:]+hq[:-1,:-1]; r[0,1:]=hq[0,1:]-hq[0,:-1]; r[1:,0]=hq[1:,0]-hq[:-1,0]
r16=r.astype(np.int16); assert (r16==r).all(); z=((r16.astype(np.int32)<<1)^(r16.astype(np.int32)>>15)).astype(np.uint16)
gz("h.bin",(z&255).astype(np.uint8).tobytes()+(z>>8).astype(np.uint8).tobytes())
# flow with burnt streams
polys,ln=pickle.load(open("raw/water.pkl","rb")); n=2048
h2=H.reshape(n,2,n,2).min((1,3)).astype(np.float32)
sr=ras([(g,1) for g,c in ln if not g.is_empty],tch=True,n=n); rv=flat.reshape(n,2,n,2).max((1,3))
h2=h2-sr*8.-rv*14.; h2.astype(np.float32).tofile("raw/h2.f32")
import subprocess; subprocess.check_call(["./flow",str(n),"raw/h2.f32","raw/dir.u8","raw/acc.f32"])
d=np.fromfile("raw/dir.u8",np.uint8).reshape(n,n); acc=np.fromfile("raw/acc.f32",np.float32).reshape(n,n)
# basins: label by outlet; west->Seomjin, east(Ramcheon/Imcheon)->Nakdong
gz("flow.bin",d.tobytes()); gz("acc.bin",np.clip(np.log2(acc)*11,0,255).astype(np.uint8).tobytes())
# sky visibility (AO) at 1024, 16 dirs
m=1024; h=H.reshape(m,4,m,4).mean((1,3)); cs=S/m; sv=np.zeros((m,m),np.float32)
for k in range(16):
    t=2*np.pi*k/16; mx=np.zeros((m,m),np.float32)
    for s in(1,2,3,5,8,12,18,27,40):
        dx,dy=int(round(np.cos(t)*s)),int(round(np.sin(t)*s)); q=np.roll(h,(-dy,-dx),(0,1)); mx=np.maximum(mx,(q-h)/(cs*np.hypot(dx,dy)))
    sv+=1-np.sin(np.arctan(mx))
sv/=16; Image.fromarray((np.clip(sv,0,1)*255).astype(np.uint8)).save("out/sky.png")
# land: R canopy height, G paddy/crop, B urban
chm=np.load("raw/chm5.npy").astype(np.float32); c10=chm.reshape(5280,2,5280,2).mean((1,3)); wc=np.load("raw/wc10.npy")
def rs(a): return np.asarray(Image.fromarray(a.astype(np.float32)).resize((N,N),Image.BILINEAR if a.shape[0]<8000 else Image.BOX))
b=np.load("raw/S2B_52SCE_20260531_0_L2A.npy",mmap_mode='r').astype(np.float32); ndwi=(b[1]-b[3])/(b[1]+b[3]+1); ndwi=nd.gaussian_filter(ndwi,1.2)
crop=nd.gaussian_filter(np.isin(wc,(40,30,60)).astype(np.float32),.8); paddy=np.clip((ndwi+.25)/.25,0,1)*crop
print("paddy share of crop",float((paddy>.5).mean()/(wc==40).mean()))
G=rs(crop)*(110+145*rs(paddy)); B=rs(nd.gaussian_filter((wc==50).astype(np.float32),.7))*255; R=rs(c10)
tr=rs(nd.gaussian_filter((wc==10).astype(np.float32),.8)); rng=np.random.default_rng(3); no=nd.zoom(rng.random((512,512)),8,order=1); R=np.maximum(R,np.clip(tr*1.4-.35,0,1)*(70+30*no)); R=np.where(flat,0,R);G=np.where(flat,0,G)
Image.fromarray(np.stack([R,G,B],-1).clip(0,255).astype(np.uint8)).save("out/land.webp",quality=88,method=5)
# field parcel orientation per 206 m block from red-edge structure tensor of 3 dates
J=np.zeros((3,256,256),np.float32)
for f in("S2B_52SCE_20260531_0","S2B_52SCE_20261008_0","S2B_52SCE_20250426_0"):
    a=np.load(f"raw/{f}_L2A.npy",mmap_mode='r')[3].astype(np.float32); gx=nd.gaussian_filter(a,1,order=(0,1));gy=nd.gaussian_filter(a,1,order=(1,0)); w=crop
    for i,q in enumerate((gx*gx*w,gy*gy*w,gx*gy*w)): J[i]+=np.asarray(Image.fromarray(q).resize((256,256),Image.BOX))
J=np.stack([nd.gaussian_filter(j,1.1) for j in J]); th=.5*np.arctan2(2*J[2],J[0]-J[1]); co=np.hypot(J[0]-J[1],2*J[2])/(J[0]+J[1]+1e-3)
print("coh",np.percentile(co,[10,50,90])); u=((th/np.pi)%1*255).astype(np.uint8); Image.fromarray(u).save("out/ori.png")
