# 나무 높이·물 조각(회색 한 장에 좌우로), 온 지도용 계절 그림(4096), 온 지도용 땅 갈래(나무·논밭·물)
import numpy as np,scipy.ndimage as nd,sys,os,json,time
from PIL import Image
from tiles import N,PX,lp,FIR,cover
from enc import enc,haze,SEAS
import concurrent.futures as cf
T="t"
def cls(t):
    j,i=t//8*PX,t%8*PX; c=np.load("cano5.npy",mmap_mode="r"); w=np.load("water.npy",mmap_mode='r'); y=np.clip(np.arange(j-8,j+PX+8),0,N-1); x=np.clip(np.arange(i-8,i+PX+8),0,N-1)
    a=np.clip(c[np.ix_(y,x)].astype(np.float32),0,255); b=w[np.ix_(y,x)]; p=f"t/c_{t}.webp"; Image.fromarray(np.concatenate([a.astype(np.uint8),b],1)).save(p,quality=84,method=5); return os.path.getsize(p)
def big(k):
    a=np.load(f"loc_{k}.npy",mmap_mode='r'); v=enc(np.stack([np.maximum(lp(np.asarray(c)),1) for c in a]),k); p=f"t/{k}.webp"; Image.fromarray(v).resize((4096,4096),1,reducing_gap=3).save(p,quality=80,method=4); return k,os.path.getsize(p)
if __name__=="__main__":
    t=time.time()
    with cf.ProcessPoolExecutor(4) as ex: r=list(ex.map(cls,range(64)))
    print("cls MB",sum(r)/1e6,round(time.time()-t,1),flush=True)
    if len(sys.argv)<2:
        for k in SEAS: print(big(k),round(time.time()-t,1),flush=True)
