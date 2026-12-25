# 1) 남원 전체의 경계 세기(에너지)
import numpy as np,scipy.ndimage as nd,time,shapely,json,sys
from rasterio import features
from affine import Affine
import pyarrow.parquet as pq
from ftest import L,energy,A,X0,Z0,N,wc,chm
import concurrent.futures as cf
KX,KY=90830.56973596306,110948.07708032297; t=time.time(); T=Affine(5,0,X0,0,5,Z0)
def loc(q): return shapely.transform(q,lambda p:np.stack([(p[:,0]-127.378)*KX,(35.41-p[:,1])*KY],1))
S=pq.read_table("/home/user/w/raw/segment.parquet",columns=["subtype","class","geometry","road_flags"]); g=[loc(q) for q in shapely.from_wkb(S["geometry"].to_pylist())]; c=S["class"].to_pylist()
skip={"steps","path","footway","unknown","pedestrian"}
rd=features.rasterize([(q,1) for q,k in zip(g,c) if k not in skip],out_shape=(N,N),transform=T,all_touched=False).astype(np.uint8)
w=pq.read_table("/home/user/w/raw/water.parquet"); print(w.schema.names[:12],w.num_rows); W=[loc(q) for q in shapely.from_wkb(w["geometry"].to_pylist())]; ln=[q for q in W if 'Line' in q.geom_type]; po=[q for q in W if 'Polygon' in q.geom_type]
wl=features.rasterize([(q,1) for q in ln],out_shape=(N,N),transform=T).astype(np.uint8); wp=features.rasterize([(q,1) for q in po],out_shape=(N,N),transform=T).astype(np.uint8); print("rast",len(ln),len(po),round(time.time()-t,1))
B=[json.loads(l) for l in open("/home/user/w/raw/bld.json")]; P=[]
for b in B:
    r=np.array(b['r'][0]); 
    if len(r)>3: P.append(shapely.Polygon(r))
bl=features.rasterize([(q,1) for q in P],out_shape=(N,N),transform=T,all_touched=True).astype(np.uint8); print("bld",len(P),bl.mean(),round(time.time()-t,1))
np.savez_compressed("ras.npz",rd=rd,wl=wl,wp=wp,bl=bl)
c3=nd.uniform_filter(np.asarray(chm,np.float32),3); WC=np.asarray(wc).repeat(2,0).repeat(2,1)
den=nd.uniform_filter(bl.astype(np.float32),13); near=nd.binary_dilation(bl,iterations=1)&(den>.05); town=near|(den>.22)
from PIL import Image
H=np.load("/home/user/w/raw/H.npy"); h=np.asarray(Image.fromarray(H).resize((N,N),1)); gy,gx=np.gradient(nd.gaussian_filter(h,1.2),5.); sl=np.hypot(gx,gy)
m=(c3<2.6)&(WC!=80)&(wp==0)&~town&(sl<.30)&(WC!=10); m=nd.binary_opening(m,iterations=1)|((WC==40)&(c3<2.6)&(wp==0)&~town&(sl<.3)); np.save("mask.npy",m.astype(np.uint8)); print("mask",m.mean(),round(time.time()-t,1))
E=np.lib.format.open_memmap("energy.npy",'w+',np.float32,(N,N)); BL=1320; md=nd.binary_dilation(m,iterations=2)
wt=np.array([1.,1.,.6]*len(A),np.float32)
def ch(j0,j1,i0,i1):
    o=[]
    for k,q in A.items():
        v=[np.log(np.asarray(q[b,j0:j1,i0:i1],np.float32)+60) for b in range(3)]; br=(v[0]+v[1]+v[2])/3
        for c in(br,v[0]-v[1],v[1]-v[2]): o.append(c-nd.gaussian_filter(c,12))
    return np.stack(o)
for a in range(0,N,BL):
    for b in range(0,N,BL):
        j0,j1,i0,i1=max(0,a-32),min(N,a+BL+32),max(0,b-32),min(N,b+BL+32); e,_=energy(ch(j0,j1,i0,i1),wt,md[j0:j1,i0:i1],1e-2); E[a:a+BL,b:b+BL]=e[a-j0:a-j0+BL,b-i0:b-i0+BL]/(wt.sum()*.8)
    print(a,round(time.time()-t,1),flush=True)
