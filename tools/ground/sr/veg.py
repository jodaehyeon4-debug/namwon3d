# 위성사진(5m)과 건물·길 자료가 얼마나 어긋났는지 잰다
import numpy as np,json,sys,shapely
from scipy import ndimage as nd
from rasterio import features
from affine import Affine
from crop import T,KX,KY
import pyarrow.parquet as pq
E0,N1=331500,3950400
def utm(p): e,n=T.transform(127.378+p[:,0]/KX,35.41-p[:,1]/KY); return np.c_[e,n]
def win(a,j0,i0,n): return a[:,j0:j0+n,i0:i0+n].astype(np.float32)
if __name__=="__main__":
    B=[json.loads(l) for l in open("/home/user/w/raw/bld.json")]; print(B[0].keys(), str(B[0])[:300])
