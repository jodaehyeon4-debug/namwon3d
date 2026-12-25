# 3) 배미마다 계절 색·종류·이랑 방향을 붙여 조각 파일로
import numpy as np,scipy.ndimage as nd,pickle,time,json,gzip,base64,sys,shapely
from enc import enc,haze,SEAS,N
from tiles import cover
t0=time.time(); lg=lambda *a:print(round(time.time()-t0,1),*a,flush=True)
P=pickle.load(open("poly.pkl","rb")); lab=np.load("lab.npy",mmap_mode='r'); C=set(cover()); lg(len(P))
ids=np.array([p[0] for p in P]); cen=np.array([p[1].mean(0) for p in P]); tl=(cen[:,1]//1320).astype(int)*8+(cen[:,0]//1320).astype(int); ok=np.array([t in C for t in tl]); lg("in cover",ok.sum())
nmax=int(lab.max())+1
# 가장자리 한 칸을 뺀 안쪽 화소로 평균(이웃 색·둑이 섞이지 않게). 안쪽이 없으면 전체
L=np.asarray(lab); inn=L.copy(); e=np.zeros(L.shape,bool); e[1:]|=L[1:]!=L[:-1]; e[:-1]|=L[1:]!=L[:-1]; e[:,1:]|=L[:,1:]!=L[:,:-1]; e[:,:-1]|=L[:,1:]!=L[:,:-1]; fm=np.load("fm.npy",mmap_mode='r'); inn[e|(np.asarray(fm)>0)]=0
cnt=np.bincount(inn.ravel(),minlength=nmax); cn2=np.bincount(L.ravel(),minlength=nmax); lg("inner",(cnt[ids]<3).mean())
def mean(a): s=np.bincount(inn.ravel(),weights=np.asarray(a).ravel().astype(np.float64),minlength=nmax); s2=np.bincount(L.ravel(),weights=np.asarray(a).ravel().astype(np.float64),minlength=nmax) if (cnt[ids]<3).any() else s; return np.where(cnt>=3,s/np.maximum(cnt,1),s2/np.maximum(cn2,1)).astype(np.float32)
M={}
for k in SEAS: a=np.load(f"loc_{k}.npy",mmap_mode='r'); M[k]=np.stack([mean(a[i]) for i in range(3)]); lg(k)
from wat2 import W10
F={n:mean(W10(n)) for n in("m_early_B08","m_early_B03","m_summer_B08","m_dry_B08")}; lg("nir")
np.savez("pattr.npz",**{f"c_{k}":M[k][:,ids] for k in SEAS},**{n:F[n][ids] for n in F},ids=ids,tl=tl,ok=ok,cnt=cnt[ids],cn2=cn2[ids]); lg("saved")
