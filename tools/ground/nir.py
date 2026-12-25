# 계절마다 가까운 적외선(B08) 가운데값 → 물, 모내기 물 댄 논, 풀이 무성한 정도
import numpy as np,json,sys,os,time
import concurrent.futures as cf
P=json.load(open("../sr/pick.json")); t=time.time(); S="../sr/s2/"
def ld(p,b,s):
    a=np.load(f"{S}{p[0]}_{b}.npy",mmap_mode='r')[s].astype(np.int32); a=a-1000 if p[2] and p[2]>='04.00' and not p[3] else a; return np.clip(a,0,65000).astype(np.uint16)
def one(k,b,ps):
    H=5440; o=np.empty((H,H),np.uint16)
    def st(j):
        s=slice(j,j+340); y=np.stack([ld(p,b,s) for p in ps]).astype(np.float32); m=np.stack([np.isin(np.load(f"{S}{p[0]}_SCL.npy",mmap_mode='r')[j//2:(j+340)//2],(0,1,3,8,9,10)).repeat(2,0).repeat(2,1) for p in ps]); y[m]=np.nan; o[s]=np.nan_to_num(np.nanmedian(y,0))
    with cf.ThreadPoolExecutor(4) as ex: list(ex.map(st,range(0,H,340)))
    np.save(f"m_{k}_{b}.npy",o); print(k,b,len(ps),round(time.time()-t,1),flush=True)
import warnings; warnings.filterwarnings("ignore")
E_=[p for p in P["early"]]
one("early","B08",E_); one("early","B03",E_); one("summer","B08",[p for p in P["summer"]][:14]); dry=P["autumn"][:9]+P["winter"][:7]+P["spring"][:7]; one("dry","B08",dry); one("dry","B03",dry)
