# 교차로 둘레를 위성사진 여러 장으로 겹쳐, 어느 날 앞뒤로 달라졌는지 본다. 쓰는 법: chk.py 그림.png 앞끝날 뒤첫날 x,z x,z …
import sys,json,numpy as np,ctypes as C,os
sys.path.insert(0,'/home/user/w/dg'); os.chdir('/home/user/w/sr')
from PIL import Image,ImageDraw
from pyproj import Transformer
from scipy import ndimage as nd
L=C.CDLL("./libsr.so"); fp=np.ctypeslib.ndpointer(np.float32,flags="C")
L.fuse.argtypes=[fp,C.c_int,C.c_int,C.c_int,fp,fp,fp,C.c_int,C.c_float,fp,fp]; L.deblur.argtypes=[fp,fp,fp,C.c_int,C.c_int,C.c_float,C.c_int,C.c_float,C.c_float,C.c_float]
KX,KY=90830.56973596306,110948.07708032297; T=Transformer.from_crs(4326,32652,always_xy=True)
P=json.load(open('pick.json')); G=json.load(open('reg.json')); N={p[0]:p for v in P.values() for p in v}
F=4; n=36
def patch(names,x,z):
    e,m=T.transform(127.378+x/KX,35.41-z/KY); u=(e-331500)/10; v=(3950400-m)/10; i0=int(u)-n//2; j0=int(v)-n//2; Y=[];sx=[];sy=[]
    for k in names:
        s=np.load(f"s2/{k}_SCL.npy",mmap_mode='r')[j0//2:(j0+n)//2+1,i0//2:(i0+n)//2+1]
        if np.isin(s,(0,1,3,8,9,10)).mean()>.02: continue
        off=1000 if N[k][2] and N[k][2]>='04.00' and not N[k][3] else 0
        a=np.stack([np.load(f"s2/{k}_{b}.npy",mmap_mode='r')[j0:j0+n,i0:i0+n].astype(np.float32)-off for b in("B04","B03","B02")]); 
        if a.shape[1:]!=(n,n): continue
        Y.append(a); sx.append(G[k][0][0]); sy.append(G[k][0][1])
    Y=np.stack(Y); K=len(Y); med=np.median(Y,axis=(2,3)); tg=np.median(med,0); Y*= (tg[None]/np.maximum(med,1))[:,:,None,None]
    out=[]
    for b in range(3):
        y=np.ascontiguousarray(Y[:,b]); z=np.empty((n*F,n*F),np.float32); c=np.empty_like(z)
        L.fuse(y,K,n,n,np.array(sx,np.float32),np.array(sy,np.float32),np.ones(K,np.float32),F,.42,z,c); z=np.where(np.isnan(z),np.nanmedian(z),z).astype(np.float32); q=np.empty_like(z); L.deblur(z,np.clip(c/2.5,.25,1).astype(np.float32),q,n*F,n*F,.52*F+.12*F,40,1.0,.55,9.); out.append(q)
    a=np.stack(out,-1); # 가운데를 (x,z)에 맞춰 자른다
    cx=(u-i0)*F; cy=(v-j0)*F; w=int(float(os.environ.get("WM","240"))/10*F/2); return a[int(cy)-w:int(cy)+w,int(cx)-w:int(cx)+w],K
def img(a,lo,hi): v=np.clip((a-lo)/(hi-lo),0,1)**(1/1.6); return Image.fromarray((v*255).astype(np.uint8)).resize((300,300),Image.BICUBIC)
if __name__=="__main__":
    from rd import roads
    R=roads(); d0,d1=sys.argv[2],sys.argv[3]; pts=[tuple(map(float,s.split(','))) for s in sys.argv[4:]]
    A=[k for k in N if k[3:]<d0 and k[3:]>=str(int(d0[:4])-4)+'0101']; B=[k for k in N if k[3:]>=d1]; print(len(A),len(B))
    o=Image.new('RGB',(300*len(pts)+4*(len(pts)-1),912),'#222')
    for t,(x,z) in enumerate(pts):
        a,ka=patch(A,x,z); b,kb=patch(B,x,z); lo=np.percentile(np.concatenate([a,b]),1); hi=np.percentile(np.concatenate([a,b]),99.3); o.paste(img(a,lo,hi),(t*304,0)); o.paste(img(b,lo,hi),(t*304,304)); im=img(b,lo,hi); d=ImageDraw.Draw(im)
        for r in R:
            if r['k']>6: continue
            q=r['P']; 
            if abs(q[:,0]-x).min()>120 or abs(q[:,1]-z).min()>120: continue
            d.line([(150+(p[0]-x)*300/float(os.environ.get("WM","240")),150+(p[1]-z)*300/float(os.environ.get("WM","240"))) for p in q],fill=(255,60,60),width=1)
        o.paste(im,(t*304,608)); print(x,z,ka,kb,flush=True)
    o.save(sys.argv[1])
