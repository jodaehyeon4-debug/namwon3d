# 지붕 색 확인: roofv.py x z W 배율 out [계절]
import numpy as np,json,sys
from PIL import Image,ImageDraw
from enc import enc,haze,SEAS
x,z,Wd,sc=float(sys.argv[1]),float(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4]); out=sys.argv[5]; k=sys.argv[6] if len(sys.argv)>6 else "autumn"
B=[json.loads(l) for l in open("/home/user/w/raw/bld.json")]
def cell(b): i=b["i"]; return (int((i["x"]+21000)//1000),int((i["z"]+30000)//1000))
B.sort(key=lambda b:(cell(b)[1],cell(b)[0],b["k"]))
j=int((z+29920)/5)-Wd//2; i=int((x+20440)/5)-Wd//2; ph=enc(np.asarray(np.load(f"loc_{k}.npy",mmap_mode='r')[:,j:j+Wd,i:i+Wd]),k); S=int(Wd*sc); im=Image.fromarray(ph).resize((S,S),3); im2=Image.fromarray(ph).resize((S,S),3); d=ImageDraw.Draw(im2)
C=np.load("roofc.npy") if len(sys.argv)<=7 else None
if C is None: z0=np.load("roof.npz"); C=enc((z0[k].T[:,:,None]+np.array(haze(k),np.float32)[:,None,None]),k)[:,0]
ox,oz=i*5-20440,j*5-29920
for n,b in enumerate(B):
    q=b["i"]
    if abs(q["x"]-x)>Wd*2.7 or abs(q["z"]-z)>Wd*2.7: continue
    r=max(b["r"],key=len); d.polygon([((p[0]-ox)/5*sc,(p[1]-oz)/5*sc) for p in r],fill=tuple(int(v) for v in C[n]))
a=np.concatenate([np.asarray(im),np.asarray(im2)],1); Image.fromarray(a).save(out,quality=90)
