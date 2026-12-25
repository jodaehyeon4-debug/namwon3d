import pickle,sys,numpy as np
from ftest import rgb,X0,Z0,Image
from PIL import ImageDraw
x,z,W=map(int,sys.argv[1:4]); k=sys.argv[4]; f=sys.argv[5]; s=int(sys.argv[6]) if len(sys.argv)>6 else 4; j=int((z-Z0)/5)-W//2; i=int((x-X0)/5)-W//2; P=pickle.load(open(f,"rb")); o=(0,0) if f=="polyc.pkl" else (i,j)
im=Image.fromarray((rgb(k,j,j+W,i,i+W)*255).astype(np.uint8)).resize((W*s,W*s),3); d=ImageDraw.Draw(im)
for q,p,a in P:
    p=p-np.array(o); 
    if p[:,0].max()<0 or p[:,1].max()<0 or p[:,0].min()>W or p[:,1].min()>W: continue
    d.line([tuple(v) for v in np.r_[p,p[:1]]*s],fill=(255,235,60),width=1)
im.save(sys.argv[7] if len(sys.argv)>7 else "pv.png")
