import math,sys; sys.path.insert(0,'.')
from s2 import *
import warnings; warnings.filterwarnings("ignore")
def qk(lon,lat,z=9):
    n=2**z;x=int((lon+180)/360*n);r=math.radians(lat);y=int((1-math.asinh(math.tan(r))/math.pi)/2*n)
    return ''.join(str(((x>>i)&1)+2*((y>>i)&1)) for i in range(z-1,-1,-1))
qs=sorted({qk(a,b) for a in(127.153,127.45,127.734) for b in(35.204,35.45,35.68)}); print(qs)
N=10560  # 5m
def f(q):
    return read(f"raw/c{q}.tif",N,rasterio.enums.Resampling.average)[0]
with cf.ProcessPoolExecutor(4) as ex: r=list(ex.map(f,qs))
a=np.max([np.where(x>200,0,x) for x in r],0).astype(np.float32); print(a.min(),a.max(),a.mean()); np.save("raw/chm5.npy",(a*8).clip(0,255).astype(np.uint8))
