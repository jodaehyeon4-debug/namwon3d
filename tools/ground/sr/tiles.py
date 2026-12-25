# 5m 계절 사진과 가림판(나무 높이·논밭·마을)을 6.6km 조각으로 잘라 낸다
import numpy as np,sys,os,time
from scipy import ndimage as nd
from PIL import Image
from pyproj import Transformer
KX,KY=90830.56973596306,110948.07708032297; X0,Z0,S=-20440.,-29920.,52800.; T=Transformer.from_crs(4326,32652,always_xy=True)
def utm(x,z): e,n=T.transform(127.378+np.asarray(x)/KX,35.41-np.asarray(z)/KY); return (np.asarray(e)-331500)/5-.5,(3950400-np.asarray(n))/5-.5
def warp(a,x0,z0,n,st=5.): # a:(C,H,W) uint16 → (C,n,n) float
    g=np.linspace(0,n-1,n//32+2); X,Z=np.meshgrid(x0+(g+.5)*st,z0+(g+.5)*st); u,v=utm(X,Z); c=np.arange(n)/(n-1)*(len(g)-1); q=np.meshgrid(c,c,indexing='ij')
    U=nd.map_coordinates(u,q,order=1); V=nd.map_coordinates(v,q,order=1); i0,i1=int(U.min())-6,int(U.max())+7; j0,j1=int(V.min())-6,int(V.max())+7; H,W=a.shape[1:]
    ci=np.clip(np.arange(i0,i1),0,W-1); cj=np.clip(np.arange(j0,j1),0,H-1); return np.stack([nd.map_coordinates(b[cj][:,ci].astype(np.float32),[V-j0,U-i0],order=3,mode='nearest') for b in a])
