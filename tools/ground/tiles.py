# 6.6km 조각 지도: 계절 사진(건물과 길은 둘레 땅빛으로 메움), 나무 높이와 물
import numpy as np,scipy.ndimage as nd,sys,os,json,time,shapely
from PIL import Image
from enc import enc,haze,SEAS,N
B,PX=8,1320; OUT="/home/user/w/fld/t"; os.makedirs(OUT,exist_ok=True)
adm=np.asarray(Image.open("/home/user/nw/data/adm.png"))
def cover(buf=1600):
    d=nd.distance_transform_edt(adm==0)*52800/2048; r=[]
    for j in range(8):
        for i in range(8):
            if d[j*256:(j+1)*256,i*256:(i+1)*256].min()<buf: r.append(j*8+i)
    return r
def masks():
    from rasterio import features; from affine import Affine; import pyarrow.parquet as pq
    KX,KY=90830.56973596306,110948.07708032297; T=Affine(5,0,-20440,0,5,-29920)
    loc=lambda q:shapely.transform(q,lambda p:np.stack([(p[:,0]-127.378)*KX,(35.41-p[:,1])*KY],1))
    S=pq.read_table("/home/user/w/raw/segment.parquet",columns=["class","geometry"]); wd={"motorway":16,"trunk":14,"primary":12.5,"secondary":11.5,"tertiary":10,"track":8.6,"service":8.6}; skip={"steps","path","footway","unknown","pedestrian"}
    G=[loc(q).buffer(wd.get(k,9),cap_style="flat") for q,k in zip(shapely.from_wkb(S["geometry"].to_pylist()),S["class"].to_pylist()) if k not in skip]
    rd=features.rasterize([(q,1) for q in G],out_shape=(N,N),transform=T,all_touched=False).astype(np.uint8); P=[]
    for l in [*open("/home/user/w/raw/bld.json"),*open("/home/user/w/raw/bld2.json")]:
        b=json.loads(l); r=np.array(b['r'][0]); h=b['i'].get('h') or 3
        if len(r)<3: continue
        p=shapely.Polygon(r); P.append((p.buffer(5.,join_style="mitre"),1))
        if h>=9: s=min(h*1.35,70); P.append((shapely.MultiPoint(np.r_[r,r+[-s*.18,-s]]).convex_hull.buffer(4),1))
    bl=features.rasterize(P,out_shape=(N,N),transform=T).astype(np.uint8); np.savez_compressed("fillmask.npz",rd=rd,bl=bl); print("mask",rd.mean(),bl.mean())
from scipy import signal
FIR=signal.remez(17,[0,.34,.455,.5],[1,0],fs=1).astype(np.float32); FIR/=FIR.sum()
def lp(c): return nd.correlate1d(nd.correlate1d(c.astype(np.float32),FIR,0,mode='nearest'),FIR,1,mode='nearest')   # 10m 화소 자국(두 칸마다 되풀이) 지우기
def fill(a,m):
    o=a.astype(np.float32); w=(~m).astype(np.float32); done=~m
    for s in(1.6,4.,11.):
        d=nd.gaussian_filter(w,s); need=~done; ok=need&(d>.10)
        for c in range(3): g=nd.gaussian_filter(np.where(m,0,a[c]).astype(np.float32),s); o[c][ok]=g[ok]/d[ok]
        done|=ok
    r=~done
    if r.any():
        for c in range(3): o[c][r]=np.median(a[c][~m]) if (~m).any() else a[c][r]
    return o
_g={}
def once(n,f):
    if n not in _g: _g[n]=f()
    return _g[n]
# 땅에 남은 얼룩 지우기: 건물 자료에 없는 지붕·천막·차, 건물 그림자가 뭉개져 남은 점. 둘레(시내) 또는 제 배미 색(논밭)에서 크게 벗어난 화소만 누른다
def clean(a,m,y,x,k):
    b=np.asarray(np.load("fm.npy",mmap_mode='r')[y,x])>1; can=np.asarray(np.load("cano5.npy",mmap_mode='r')[y,x]).astype(np.float32)/8; wa=np.asarray(np.load("water.npy",mmap_mode='r')[y,x]); lab=np.asarray(np.load("lab.npy",mmap_mode='r')[y,x]); h=haze(k)
    L=np.stack([np.log(np.maximum(a[c]-h[c],15)+60) for c in range(3)]).astype(np.float32); D=nd.gaussian_filter(b.astype(np.float32),8.); z=np.clip((D-.02)/.05,0,1)*(can<2.6)*(wa<90)*(lab==0); w0=(~m)*(can<2.6)*(wa<90)*(lab==0)*1.; w=w0.copy()
    for i in range(4):
        g=nd.gaussian_filter(w,5.); mu=np.stack([nd.gaussian_filter(L[c]*w,5.) for c in range(3)])/np.maximum(g,1e-4); dv=np.sqrt(((L-mu)**2).mean(0)); w=w0/(1+(dv/.20)**4)
    g5=g>.02; s=1/(1+(dv/.27)**3); s=1-(1-s)*np.where(g5,z,0); L=mu*(1-s)+L*s if g5.all() else np.where(g5,mu*(1-s)+L*s,L)
    A=once("pat"+k,lambda:np.load("pattr.npz")["c_"+k]); ids=once("ids",lambda:np.load("pattr.npz")["ids"]); lut=once("lut",lambda:(lambda q:(q.__setitem__(ids,np.arange(len(ids))),q)[1])(np.full(int(max(ids.max(),lab.max()))+2,-1,np.int32))); q=lut[np.minimum(lab,len(lut)-1)]; f=(q>=0)&(lab>0)
    P=np.stack([np.log(np.maximum(A[c][q]-h[c],15)+60) for c in range(3)]); dv=np.sqrt(((L-P)**2).mean(0)); s=np.where(f,1/(1+(dv/.42)**4),1.); L=P*(1-s)+L*s
    # 시내 바닥은 아스팔트와 콘크리트: 누런 기운을 빼고 조금 어둡게(마을은 약하게)
    U=np.clip((nd.gaussian_filter(b.astype(np.float32),11.)-.05)/.22,0,1)*(can<3)*(wa<90)*np.where(lab>0,.35,1.); R=np.exp(L)-60; g=R.mean(0,keepdims=True); R=g*(1+(R/np.maximum(g,1)-1)*(1-.62*U))*(1-.20*U); R=np.maximum(R,5)
    return np.stack([R[c]+h[c] for c in range(3)])
def sharp(a):
    for c in range(3): g=nd.gaussian_filter(a[c],1.5); a[c]=np.clip(a[c]+(a[c]-g)*.45,a[c]*.6,a[c]*1.5)
    return a
def job(q):
    k,t=q; j,i=t//8*PX,t%8*PX; M=48; z=np.load("fillmask.npz") if 0 else None
    s=lambda e:(slice(max(0,j-e),min(N,j+PX+e)),slice(max(0,i-e),min(N,i+PX+e))); y,x=s(M)
    a=np.stack([np.maximum(lp(c),1) for c in np.load(f"loc_{k}.npy",mmap_mode='r')[:,y,x]]); m=np.asarray(np.load("fm.npy",mmap_mode='r')[y,x])>0; f=fill(a,m); f=sharp(clean(f,m,y,x,k)); v=enc(f,k); y0,x0=j-8-y.start,i-8-x.start
    v=np.pad(v,((8,8),(8,8),(0,0)),mode='edge') if y0<0 or x0<0 or y0+PX+16>v.shape[0] or x0+PX+16>v.shape[1] else v
    if y0<0 or x0<0 or y0+PX+16>v.shape[0]-0 : pass
    yy=y0 if v.shape[:2]==(y.stop-y.start,x.stop-x.start) else y0+8; xx=x0 if v.shape[:2]==(y.stop-y.start,x.stop-x.start) else x0+8
    v=v[yy:yy+PX+16,xx:xx+PX+16]; assert v.shape==(PX+16,PX+16,3),(v.shape,t); p=f"{OUT}/{k}_{t}.webp"; Image.fromarray(v).save(p,quality=int(os.environ.get("QL","86")),method=4); return k,t,os.path.getsize(p)
if __name__=="__main__":
    C=cover(); print(len(C),C)
    if sys.argv[1]=="mask": masks(); z=np.load("fillmask.npz"); np.save("fm.npy",np.maximum(z["rd"],z["bl"]*2).astype(np.uint8)); sys.exit()
    import concurrent.futures as cf; t=time.time(); ks=sys.argv[1].split(","); T=[int(x) for x in sys.argv[2].split(",")] if len(sys.argv)>2 else C
    for k in ks: haze(k)
    json.dump(C,open("cover.json","w"))
    with cf.ProcessPoolExecutor(4) as ex: r=list(ex.map(job,[(k,q) for k in ks for q in T]))
    print(len(r),"MB",sum(x[2] for x in r)/1e6,"max",max(x[2] for x in r)/1e3,round(time.time()-t,1))
