import pyarrow.parquet as pq, shapely, numpy as np, json, gzip, pickle, struct, collections, sys
from shapely.ops import substring
from terr import loc,X0,Y1,S
def gz(n,b): c=gzip.compress(b,9); open("out/"+n,"wb").write(c); print(n,len(b),"->",len(c))
box=shapely.box(X0,Y1-S,X0+S,Y1)
CL=["motorway","trunk","primary","secondary","tertiary","residential","unclassified","living_street","service","track","path","footway","steps","cycleway","pedestrian","standard_gauge","unknown"]
t=pq.read_table("raw/segment.parquet").to_pylist(); names=[""];ni={"":0}
hdr=[];pts=[];nseg=0
def emit(g,cl,fl,nm,z):
    global nseg
    g=g.simplify(.25)
    if g.is_empty: return
    for q in getattr(g,"geoms",[g]):
        if q.geom_type!="LineString" or q.length<1: continue
        c=np.asarray(q.coords)[:,:2]; c=np.round(np.c_[c[:,0],-c[:,1]]*10).astype(np.int64)
        # break long hops
        out=[c[0]]
        for p in c[1:]:
            k=int(np.abs(p-out[-1]).max()//30000)+1; a=out[-1]
            for i in range(1,k+1): out.append(np.round(a+(p-a)*i/k).astype(np.int64))
        c=np.array(out); hdr.append((cl,fl,z&255,min(len(c),65535),nm,c[0,0],c[0,1])); pts.append(np.diff(c,axis=0).astype(np.int16)); nseg+=1
geo=loc(shapely.from_wkb([r["geometry"] for r in t])); ow=0
for r,g in zip(t,geo):
    c=r["class"] if r["class"] in CL else "unknown"
    if r["class"]=="monorail": continue
    n=(r["names"] or {}).get("primary") or ""
    if n not in ni: ni[n]=len(names); names.append(n)
    one=any((a.get("when") or {}).get("heading")=="backward" and a.get("access_type")=="denied" for a in (r["access_restrictions"] or [])); ow+=one
    fl=r["rail_flags"] if r["subtype"]=="rail" else r["road_flags"]; cuts=[]
    for f in fl or []:
        v=f["values"]; k=(1 if "is_bridge" in v else 0)|(2 if "is_tunnel" in v else 0)
        if k: cuts.append((*(f["between"] or [0,1]),k))
    cuts.sort(); L=g.length; pos=0; lv=max([a["value"] for a in (r["level_rules"] or [])]+[0]); surf=any((s["value"] in("gravel","unpaved","dirt")) for s in (r["road_surface"] or []))
    base=(4 if one else 0)|(8 if surf else 0)|(16 if r.get("subclass")=="link" or any("is_link" in f["values"] for f in fl or []) else 0)|(32 if r.get("subclass") in("parking_aisle","driveway") else 0)
    for a,b,k in cuts+[(1,1,0)]:
        if a>pos: emit(substring(g,pos*L,a*L).intersection(box),CL.index(c),base,ni[n],0)
        if k: emit(substring(g,a*L,b*L).intersection(box),CL.index(c),base|k,ni[n],lv if k==1 else 0)
        pos=max(pos,b)
H=np.array(hdr,dtype=np.int64); 
b=struct.pack("<II",len(H),sum(len(p) for p in pts))+H[:,5].astype("<i4").tobytes()+H[:,6].astype("<i4").tobytes()+H[:,3].astype("<u2").tobytes()+H[:,4].astype("<u2").tobytes()+H[:,0].astype("u1").tobytes()+H[:,1].astype("u1").tobytes()+H[:,2].astype("u1").tobytes()
b+=b"\0"*(-len(b)%2)+np.concatenate(pts).astype("<i2").tobytes()
gz("roads.bin",b); open("out/roadnames.json","w").write(json.dumps(names,ensure_ascii=False)); print(nseg,"oneway",ow)
# areas: water polys, landuse polys (json-ish binary: type, rings)
polys,ln=pickle.load(open("raw/water.pkl","rb"))
AT=["water_river","water_still","school","pitch","park","parking","industrial","residential","farmland","orchard","greenhouse","cemetery","golf","track","plaza","playground","sand","grass"]
ar=[]
for g,c in polys: ar.append((0 if c=="river" else 1,g,0))
lu=pq.read_table("raw/land_use.parquet").to_pylist(); lg=loc(shapely.from_wkb([r["geometry"] for r in lu]))
mp=dict(school="school",college="school",university="school",kindergarten="school",pitch="pitch",park="park",theme_park="park",industrial="industrial",works="industrial",residential="residential",farmland="farmland",orchard="orchard",greenhouse_horticulture="greenhouse",cemetery="cemetery",grave_yard="cemetery",golf_course="golf",track="track",pedestrian="plaza",plaza="plaza",playground="playground",grass="grass",meadow="grass",garden="grass",flowerbed="grass")
pl=[]
for r,g in zip(lu,lg):
    n=(r["names"] or {}).get("primary") or ""
    if n and g.intersects(box): c=g.representative_point(); pl.append(dict(n=n,k="lu:"+r["class"],x=round(c.x,1),z=round(-c.y,1)))
    if r["class"] in mp and g.geom_type in("Polygon","MultiPolygon") and g.intersects(box):
        st=(r["source_tags"] or []); sp=dict(st).get("sport","") if st else ""
        ar.append((AT.index(mp[r["class"]]),g,{"soccer":1,"baseball":2,"tennis":3,"basketball":4,"gateball":5}.get(sp,0)))
hd=[];pp=[]
for k,g,x in ar:
    for q in getattr(g,"geoms",[g]):
        if q.geom_type!="Polygon": continue
        q=q.simplify(.4 if k!=0 else .8)
        if q.is_empty: continue
        for j,rg in enumerate([q.exterior]+[i for i in q.interiors if shapely.Polygon(i).area>30]):
            c=np.round(np.asarray(rg.coords)[:-1,:2]*[10,-10]).astype(np.int64); o=[c[0]]
            for p in c[1:]:
                m=int(np.abs(p-o[-1]).max()//30000)+1;a=o[-1]
                for i in range(1,m+1): o.append(np.round(a+(p-a)*i/m).astype(np.int64))
            c=np.array(o); hd.append((k,x,1 if j else 0,len(c),c[0,0],c[0,1])); pp.append(np.diff(c,axis=0).astype(np.int16))
H=np.array(hd,dtype=np.int64); b=struct.pack("<II",len(H),sum(len(p) for p in pp))+H[:,4].astype("<i4").tobytes()+H[:,5].astype("<i4").tobytes()+H[:,3].astype("<u4").tobytes()+H[:,0].astype("u1").tobytes()+H[:,1].astype("u1").tobytes()+H[:,2].astype("u1").tobytes()
b+=b"\0"*(-len(b)%2)+np.concatenate(pp).astype("<i2").tobytes(); gz("areas.bin",b)
# streams
hd=[];pp=[]
for g,c in ln:
    for q in getattr(g,"geoms",[g]):
        if q.geom_type!="LineString" or q.length<20: continue
        c2=np.round(np.asarray(q.simplify(.8).coords)[:,:2]*[10,-10]).astype(np.int64)
        if np.abs(np.diff(c2,axis=0)).max()>32000: continue
        hd.append((1 if c=="river" else 0,len(c2),c2[0,0],c2[0,1]));pp.append(np.diff(c2,axis=0).astype(np.int16))
H=np.array(hd,dtype=np.int64); b=struct.pack("<II",len(H),sum(len(p) for p in pp))+H[:,2].astype("<i4").tobytes()+H[:,3].astype("<i4").tobytes()+H[:,1].astype("<u2").tobytes()+H[:,0].astype("u1").tobytes(); b+=b"\0"*(-len(b)%2)+np.concatenate(pp).astype("<i2").tobytes(); gz("streams.bin",b)
# places
ld=pq.read_table("raw/land.parquet").to_pylist(); g2=loc(shapely.from_wkb([r["geometry"] for r in ld]))
tr=[]
for r,g in zip(ld,g2):
    n=(r["names"] or {}).get("primary") or ""; c=g.representative_point()
    if not box.contains(c): continue
    if r["class"]=="tree_row": tr.append([[round(a,1),round(-b,1)] for a,b in np.asarray(g.coords)[:,:2]])
    if n and r["class"] in("peak","saddle","valley","rock","cliff","tree","cave_entrance","forest","wood"): pl.append(dict(n=n,k=r["class"],x=round(c.x,1),z=round(-c.y,1),e=r["elevation"]))
wt=pq.read_table("raw/water.parquet").to_pylist(); g3=loc(shapely.from_wkb([r["geometry"] for r in wt]))
for r,g in zip(wt,g3):
    n=(r["names"] or {}).get("primary") or ""; 
    if n and r["class"]!="sea" and g.intersects(box): c=g.intersection(box).representative_point(); pl.append(dict(n=n,k="w:"+r["class"],x=round(c.x,1),z=round(-c.y,1)))
json.dump(dict(places=pl,rows=tr),open("out/osm.json","w"),ensure_ascii=False,separators=(",",":")); print("places",len(pl),"rows",len(tr))
