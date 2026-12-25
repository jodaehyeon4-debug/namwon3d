# 장면마다 경계 세기를 재어 모두 더한다(밭 경계는 해마다 다른 날 심고 거두어 어느 장면에서든 드러난다)
import numpy as np,json,glob,re,time
from scipy import ndimage as nd
from PIL import Image
from crop import T,KX,KY
P=json.load(open("pick.json")); t0=time.time()
def win(x,z,w): e,n=T.transform(127.378+x/KX,35.41-z/KY); i=int((e-331500)/10);j=int((3950400-n)/10); h=int(w/20); return j-h,j+h,i-h,i+h
# 장면 어긋남은 run_*.log에 찍힌 것을 쓴다
sh={}
for k in P:
    try:
        for l in open(f"run_{k}.log"):
            m=re.match(r"(S2\w+) \(np.float64\(([-\d.e]+)\), np.float64\(([-\d.e]+)\)",l)
            if m: sh[m[1]]=(float(m[2]),float(m[3]))
        sh.setdefault(P[k][0][0],(0.,0.))
    except FileNotFoundError: pass
print(len(sh))
def one(n,j0,j1,i0,i1,f=2):
    out=[]; dx,dy=sh[n]
    for b in("B08","B04","B03"):
        a=np.load(f"s2/{n}_{b}.npy",mmap_mode='r')[j0-4:j1+4,i0-4:i1+4].astype(np.float32); H,W=j1-j0,i1-i0
        y=(np.arange(H*f)+.5)/f-.5+4+dy*0-0; x=(np.arange(W*f)+.5)/f-.5+4
        g=nd.map_coordinates(a,np.meshgrid(y-dy,x-dx,indexing='ij'),order=3,mode='nearest'); out.append(g)
    return np.stack(out)
def cloud(n,j0,j1,i0,i1):
    s=np.load(f"s2/{n}_SCL.npy",mmap_mode='r')[j0//2:j1//2+1,i0//2:i1//2+1]; return np.isin(s,(3,8,9,10)).mean()
if __name__=="__main__":
    for tag,x,z in(("a",-1200,1200),("b",-3500,-9500)):
        w=win(x,z,1900); acc=0; n=0
        for k in sh:
            if cloud(k,*w)>.02: continue
            v=one(k,*w); v=np.log(np.maximum(v,60)); e=0
            for q,wt in zip(v,(1.,1.,.8)): gy=nd.gaussian_filter(q,.8,order=(1,0)); gx=nd.gaussian_filter(q,.8,order=(0,1)); e=e+wt*(gx*gx+gy*gy)
            acc=acc+np.minimum(e,.06); n+=1
        a=np.sqrt(acc/n); print(tag,n,a.mean(),np.percentile(a,[5,50,95]),time.time()-t0); Image.fromarray((np.clip(a/np.percentile(a,97),0,1)*255).astype(np.uint8)).resize((760,760),0).save(f"edge_{tag}.png")
    o=Image.new("RGB",(1520,760)); o.paste(Image.open("edge_a.png").convert("RGB"),(0,0)); o.paste(Image.open("edge_b.png").convert("RGB"),(760,0)); o.save("edge_ab.png")
