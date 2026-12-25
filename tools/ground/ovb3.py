# 남원 밖 이웃 마을의 건물(공개 지도, 위성사진에서 찾은 자리) → raw/bld2.json, data/bld2.txt, data/cells2.json
import pyarrow.parquet as pq,shapely,numpy as np,json,collections,struct,gzip,base64,random
from PIL import Image
KX,KY=90830.56973596306,110948.07708032297; random.seed(3)
T=pq.read_table("raw/building_ov.parquet"); G=shapely.transform(shapely.from_wkb(T["geometry"].to_pylist()),lambda p:np.stack([(p[:,0]-127.378)*KX,(35.41-p[:,1])*KY],1))
adm=np.asarray(Image.open("/home/user/nw/data/adm.png")); P=[shapely.Polygon(max(b["r"],key=len)) for b in map(json.loads,open("raw/bld.json")) if len(max(b["r"],key=len))>2]; t=shapely.STRtree(P); hit=set(t.query(G,predicate="intersects")[0].tolist()); fl=T["num_floors"].to_pylist(); O=[]
for i,g in enumerate(G):
    if g.geom_type=="MultiPolygon": g=max(g.geoms,key=lambda q:q.area)
    if g.geom_type!="Polygon" or i in hit or g.area<9: continue
    c=g.centroid; a=int((c.x+20440)/52800*2048); b=int((c.y+29920)/52800*2048)
    if not(8<=a<2040 and 8<=b<2040) or adm[b,a]: continue
    r=np.array(g.simplify(.4).exterior.coords)[:-1]
    if len(r)<3 or len(r)>200: continue
    O.append((g.area,c.x,c.y,r,fl[i]))
cell=lambda x,z:(int((x+21000)//1000),int((z+30000)//1000)); cnt=collections.Counter(cell(o[1],o[2]) for o in O); B=[]
for A,x,z,r,f in O:
    d=cnt[cell(x,z)]; u=random.random(); f=f or (1 if A<90 or d<150 else 2 if u<.35 else 3 if u<.5 and d>350 else 1)
    h=(f*3.1 if f>1 else 3.0+.7*random.random()) if A<300 else (5+2*random.random() if f<2 else f*3.4); B.append(dict(x=x,z=z,r=r,f=f,h=h))
B.sort(key=lambda b:(cell(b["x"],b["z"])[1],cell(b["x"],b["z"])[0])); print(len(O),"채","평균 꼭짓점",np.mean([len(b["r"]) for b in B]),collections.Counter(b["f"] for b in B).most_common(5))
open("raw/bld2.json","w").write("\n".join(json.dumps({"r":[np.round(b["r"],2).tolist()],"k":0,"i":{"x":b["x"],"z":b["z"],"h":b["h"],"f":b["f"],"c":12}}) for b in B))
h={k:[] for k in "xyncfht"}; D=[]; cells=[]
for i,b in enumerate(B):
    c=np.round(b["r"]*10).astype(int); ce=cell(b["x"],b["z"])
    if not cells or cells[-1][:2]!=[*ce]: cells.append([*ce,i,0])
    cells[-1][3]+=1; h["x"].append(c[0,0]);h["y"].append(c[0,1]);h["n"].append(len(c));h["c"].append(12);h["f"].append(b["f"]);h["h"].append(int(b["h"]*10));h["t"].append(0); D.append(np.diff(c,axis=0).astype(np.int16))
n=len(B); b=struct.pack("<II",n,sum(len(p) for p in D))+np.array(h["x"],"<i4").tobytes()+np.array(h["y"],"<i4").tobytes()+np.array(h["h"],"<u2").tobytes()+b"".join(np.array(h[k],"u1").tobytes() for k in "ncft"); b+=b"\0"*(-len(b)%2)+np.concatenate(D).astype("<i2").tobytes()
s=base64.b64encode(gzip.compress(b,9)).decode(); open("/home/user/nw/data/bld2.txt","w").write(s); json.dump(cells,open("/home/user/nw/data/cells2.json","w"),separators=(",",":")); print("cells",len(cells),"KB",len(s)/1e3)
