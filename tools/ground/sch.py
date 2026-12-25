# 학교 운동장: 학교 터 안에서 풀·나무·건물이 아닌 밝은 맨땅을 찾아 반듯한 네모(또는 다듬은 테두리)로 만든다 → data/sch.json
import numpy as np,json,struct,gzip,base64,shapely,scipy.ndimage as nd,sys
from rasterio import features; from affine import Affine
from enc import haze,N
def areas():
    b=gzip.decompress(base64.b64decode(open("/home/user/nw/data/areas.txt").read())); n,m=np.frombuffer(b,"<u4",2); o=8; X=np.frombuffer(b,"<i4",n,o); o+=4*n; Z=np.frombuffer(b,"<i4",n,o); o+=4*n; C=np.frombuffer(b,"<u4",n,o); o+=4*n; K=np.frombuffer(b,"u1",n,o); o+=n; S=np.frombuffer(b,"u1",n,o); o+=n; H=np.frombuffer(b,"u1",n,o); o+=n; o+=o&1; d=np.frombuffer(b,"<i2",m*2,o).reshape(-1,2); q=0; R=[]
    for i in range(n):
        c=int(C[i]); p=np.vstack([[X[i],Z[i]],np.array([X[i],Z[i]])+np.cumsum(d[q:q+c-1],0)])/10; q+=c-1; R.append((int(K[i]),int(S[i]),int(H[i]),p))
    return R
if __name__=="__main__":
    A=areas(); adm=None; sch=[shapely.Polygon(p).buffer(0) for k,s,h,p in A if k==2 and not h and len(p)>2]; pit=[shapely.Polygon(p).buffer(0) for k,s,h,p in A if k==3 and not h and len(p)>2]; seen=[]; out=[]
    L={k:np.load(f"loc_{k}.npy",mmap_mode='r') for k in("spring","summer","autumn")}; nir=np.load("L_m_summer_B08.npy",mmap_mode='r'); fm=np.load("fm.npy",mmap_mode='r'); can=np.load("cano5.npy",mmap_mode='r'); wat=np.load("water.npy",mmap_mode='r'); rd=np.load("fillmask.npz")["rd"]
    for g in sch:
        if g.is_empty or g.area<1500 or any(g.intersection(o).area>.5*g.area for o in seen): continue
        seen.append(g); x0,z0,x1,z1=g.bounds; i0,j0=int((x0+20440)/5)-3,int((z0+29920)/5)-3; i1,j1=int((x1+20440)/5)+4,int((z1+29920)/5)+4
        if i0<0 or j0<0 or i1>N or j1>N: continue
        s=(slice(j0,j1),slice(i0,i1)); T=Affine(5,0,i0*5-20440,0,5,j0*5-29920); In=features.rasterize([(g.buffer(-3),1)],out_shape=(j1-j0,i1-i0),transform=T)>0
        R={k:np.stack([np.asarray(L[k][c][s],np.float32)-haze(k)[c] for c in range(3)])/1e4 for k in L}; lum=np.mean([R[k].mean(0) for k in R],0); ni=np.asarray(nir[s],np.float32)/1e4; red=R["summer"][0]; nd_=(ni-red)/(ni+red+1e-3)
        m=In&(np.asarray(can[s])<14)&(np.asarray(wat[s])<60)&(nd_<.52)&(lum>.066); m&=~nd.binary_dilation(np.asarray(fm[s])>1,iterations=0); m=nd.binary_opening(m,iterations=1); lb,n=nd.label(m)
        if not n: continue
        c=np.bincount(lb.ravel()); c[0]=0; k=int(c.argmax()); ar=c[k]*25
        if ar<600: continue
        M=nd.binary_closing(np.pad(lb==k,3),iterations=2)[3:-3,3:-3]; P=shapely.unary_union([shapely.geometry.shape(q) for q,v in features.shapes(M.astype(np.uint8),mask=M,transform=T) if v]); P=max(P.geoms,key=lambda q:q.area) if P.geom_type!="Polygon" else P
        r=P.minimum_rotated_rectangle; f=P.area/r.area; Q=r.buffer(-2.5,join_style="mitre") if f>.68 else P.buffer(6).buffer(-11).buffer(5).simplify(1.); Q=Q.intersection(g)
        if Q.geom_type!="Polygon" or Q.is_empty or Q.area<450: continue
        if any(Q.intersection(p).area>.25*Q.area for p in pit): continue
        out.append(dict(r=int(f>.68),p=[[round(a,1),round(b,1)] for a,b in Q.exterior.coords[:-1]],A=round(Q.area),c=[round(float(v),4) for v in np.median(np.stack([R["autumn"][:,M][i] for i in range(3)]),1)]))
    print(len(seen),"학교 터",len(out),"운동장", "반듯",sum(o["r"] for o in out),"넓이",np.percentile([o["A"] for o in out],[10,50,90]) if out else 0)
    json.dump(out,open("sch.json","w"),separators=(",",":")); q=[o for o in out if abs(np.mean([p[0] for p in o["p"]])+3400)<1500 and abs(np.mean([p[1] for p in o["p"]])+9400)<1500]; print(q)
