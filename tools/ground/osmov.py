import sys,numpy as np,json,shapely
import pyarrow.parquet as pq
from ftest import *
from PIL import ImageDraw
S=pq.read_table("/home/user/w/raw/segment.parquet",columns=["subtype","class","geometry"]); g=shapely.from_wkb(S["geometry"].to_pylist()); c=S["class"].to_pylist(); st=S["subtype"].to_pylist()
import collections; print(collections.Counter(c).most_common(30))
KX,KY=90830.56973596306,110948.07708032297
R=[(shapely.transform(q,lambda p:np.stack([(p[:,0]-127.378)*KX,(35.41-p[:,1])*KY],1)),k) for q,k in zip(g,c)]
for n,(x,z) in enumerate(((-1200,1000),(-3500,-9500),(-7800,5200),(14300,-3300))):
    W=300; j=int((z-Z0)/5)-W//2; i=int((x-X0)/5)-W//2; im=Image.fromarray((rgb("autumn",j,j+W,i,i+W)*255).astype(np.uint8)).resize((W*4,W*4),3); d=ImageDraw.Draw(im); bx=shapely.box(X0+i*5,Z0+j*5,X0+(i+W)*5,Z0+(j+W)*5)
    for q,k in R:
        if q.intersects(bx):
            p=[((a-X0-i*5)*4/5,(b-Z0-j*5)*4/5) for a,b in q.coords]; d.line(p,fill={"track":(255,60,255),"path":(255,160,0),"service":(0,255,255),"footway":(255,160,0)}.get(k,(255,40,40)),width=1)
    im.save(f"o{n}.png")
