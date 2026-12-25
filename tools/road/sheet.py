# 후보 교차로마다 2024년 7월 뒤 위성사진을 겹친 2.5m 그림을 만들어 한눈에 본다
import sys,json,numpy as np,time,os,concurrent.futures as cf
sys.argv=['x','','20240701','20240701']; src=open('/home/user/w/rot/chk.py').read().split('if __name__')[0]; exec(src)
t0=time.time(); cand=json.load(open('/home/user/w/rot/cand.json')); known=[(q['x'],q['z'],[9],'ring') for q in json.load(open('/tmp/rings.json')) if q['c']>.98][:0]
S=sorted([k for k in N if k[3:]>='20240701'],key=lambda k:-N[k][4])[:22]; print(len(S),S[:4])
def ld(a): k,b=a; return a,np.load(f"s2/{k}_{b}.npy")
D={}
with cf.ThreadPoolExecutor(6) as ex:
    for a,v in ex.map(ld,[(k,b) for k in S for b in("B04","B03","B02","SCL")]): D[a]=v
print('load',round(time.time()-t0,1),flush=True)
F=4;n=26
def patch(x,z,w=60):
    e,m=T.transform(127.378+x/KX,35.41-z/KY); u=(e-331500)/10; v=(3950400-m)/10; i0=int(u)-n//2; j0=int(v)-n//2; Y=[];sx=[];sy=[]
    for k in S:
        if np.isin(D[k,'SCL'][j0//2:(j0+n)//2+1,i0//2:(i0+n)//2+1],(0,1,3,8,9,10)).mean()>.02: continue
        off=1000 if N[k][2] and N[k][2]>='04.00' and not N[k][3] else 0
        a=np.stack([D[k,b][j0:j0+n,i0:i0+n].astype(np.float32)-off for b in("B04","B03","B02")]); Y.append(a); sx.append(G[k][0][0]); sy.append(G[k][0][1])
    if len(Y)<4: return None
    Y=np.stack(Y); K=len(Y); med=np.median(Y,axis=(2,3)); tg=np.median(med,0); Y*=(tg[None]/np.maximum(med,1))[:,:,None,None]; out=[]
    for b in range(3):
        y=np.ascontiguousarray(Y[:,b]); z_=np.empty((n*F,n*F),np.float32); c=np.empty_like(z_); L.fuse(y,K,n,n,np.array(sx,np.float32),np.array(sy,np.float32),np.ones(K,np.float32),F,.42,z_,c); z_=np.where(np.isnan(z_),np.nanmedian(z_),z_).astype(np.float32); q=np.empty_like(z_); L.deblur(z_,np.clip(c/2.5,.25,1).astype(np.float32),q,n*F,n*F,.52*F+.12*F,40,1.0,.55,9.); out.append(q)
    a=np.stack(out,-1); cx=(u-i0)*F+4/2.5; cy=(v-j0)*F-6.5/2.5; h=int(w/2.5); return a[int(round(cy))-h:int(round(cy))+h,int(round(cx))-h:int(round(cx))+h]
P2=[]
for x,z,ks,nm in cand: P2.append(patch(x,z))
print('patch',round(time.time()-t0,1),flush=True); np.save('/home/user/w/rot/patch.npy',np.stack([p if p is not None else np.zeros((48,48,3),np.float32) for p in P2]))
