import numpy as np, pyarrow.parquet as pq, shapely, time, sys
from scipy import ndimage as nd
from rasterio import features
from affine import Affine
from shapely import affinity
sys.path.insert(0,'.')
KX,KY=90830.56973596306,110948.07708032297
X0,Y1,S=-20440.,29920.,52800.; N=4096; st=S/N
def loc(g): return shapely.transform(g,lambda c:np.c_[(c[:,0]-127.378)*KX,(c[:,1]-35.41)*KY])
T=Affine(st,0,X0,0,-st,Y1)
def ras(shps,val=1,dt=np.uint8,tch=False,n=N):
    t=Affine(S/n,0,X0,0,-S/n,Y1)
    return features.rasterize([(g,v) for g,v in shps],out_shape=(n,n),transform=t,all_touched=tch,dtype=dt)
if __name__=="__main__":
    t0=time.time(); lg=lambda *a:print(round(time.time()-t0),*a,flush=True)
    dem=np.load("raw/dem20.npy")               # 2640 cells centred
    chm=np.load("raw/chm5.npy").reshape(5280,2,5280,2).mean((1,3)).astype(np.float32)/8   # 10 m
    def up(a,n=N,o=3):
        m=a.shape[0]; c=(np.arange(n)+.5)*m/n-.5
        return nd.map_coordinates(a,np.meshgrid(c,c,indexing='ij'),order=o,mode='nearest',output=np.float32)
    ch20=chm.reshape(2640,2,2640,2).mean((1,3)); ch20=nd.gaussian_filter(ch20,1.0)
    wc=np.load("raw/wc10.npy"); built=(wc==50).reshape(2640,2,2640,2).mean((1,3)).astype(np.float32)
    bl=nd.gaussian_filter(built,2); 
    d=dem-0.75*ch20
    low=nd.gaussian_filter(nd.grey_opening(d,size=(5,5)),2.2)
    k=np.clip(bl*2.2-.15,0,1); d=d*(1-k)+low*k
    d=nd.gaussian_filter(d,.55); lg("dem")
    H=up(d); lg("up",H.min(),H.max())
    w=pq.read_table("raw/water.parquet"); wg=loc(shapely.from_wkb(w["geometry"].to_pylist())); cl=w["class"].to_pylist(); ty=shapely.get_type_id(wg)
    box=shapely.box(X0,Y1-S,X0+S,Y1); polys=[];lines=[]
    for g,c,t in zip(wg,cl,ty):
        if c in("sea","swimming_pool"): continue
        if not g.intersects(box): continue
        g=shapely.make_valid(g).intersection(box)
        if t in(3,6): polys.append((g,c))
        elif t in(1,5) : lines.append((g,c))
    pu=shapely.unary_union([p for p,_ in polys])
    ln=[(g.difference(pu),c) for g,c in lines]
    lb=[(g.buffer(9 if c=="river" else 3.2,cap_style=1),c) for g,c in ln if not g.is_empty]
    import pickle; pickle.dump((polys,ln),open("raw/water.pkl","wb"))
    flat=ras([(p,1) for p,_ in polys]+[(b,1) for b,c in lb if c=="river"],tch=False).astype(bool)
    lg("water",flat.mean())
    er=nd.minimum_filter(H,size=5)
    m=flat.astype(np.float32)
    # still water: one level per pond; rivers: smooth along
    lab,nl=nd.label(flat); 
    num=nd.gaussian_filter(er*m,5); den=nd.gaussian_filter(m,5); lev=np.where(den>1e-4,num/np.maximum(den,1e-4),H)
    still=ras([(p,1) for p,c in polys if c!="river"]).astype(bool)
    ls,ns=nd.label(still); med=nd.median(er,ls,np.arange(1,ns+1)); lev=np.where(ls>0,np.r_[0,med][ls],lev)
    dist=nd.distance_transform_edt(~flat,return_indices=True); dd,ix=dist; levN=lev[ix[0],ix[1]]
    rb=np.clip(dd/6,0,1); bank=levN+np.minimum(dd*1.6,3.2)      # banks rise above water
    H2=np.where(flat,lev,np.where(dd<6,np.maximum(H*(1)+0,0)*rb+np.maximum(np.minimum(H,levN+dd*4),bank)*(1-rb),H))
    H2=np.where(flat,lev-.0,H2); lg("carve")
    # roads: smooth bed
    s=pq.read_table("raw/segment.parquet",columns=["class","subtype","geometry"]); sg=loc(shapely.from_wkb(s["geometry"].to_pylist())); sc=s["class"].to_pylist()
    big={"motorway":11,"trunk":10,"primary":8,"secondary":7,"tertiary":6,"standard_gauge":7,"unclassified":5,"residential":5}
    R=ras([(g.buffer(big[c]),1) for g,c in zip(sg,sc) if c in big],tch=True).astype(np.float32)
    rs=np.clip(nd.gaussian_filter(R,1.0)*1.3,0,1); sm=nd.gaussian_filter(H2,3.0); 
    sl=np.hypot(*np.gradient(sm,st)); lim=np.clip(1.5-sl*2.5,0.25,1)
    H3=np.where(flat,H2,H2*(1-rs*lim)+sm*rs*lim); H3=np.where((dd<3)&~flat,np.maximum(H3,levN+dd*.9),H3); lg("roads")
    np.save("raw/H.npy",H3.astype(np.float32)); np.save("raw/flat.npy",flat)
    print(H3.min(),H3.max())
