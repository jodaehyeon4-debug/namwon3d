import rasterio,numpy as np,os,sys
from rasterio.vrt import WarpedVRT
from affine import Affine
os.environ["GDAL_NUM_THREADS"]="2"
KX,KY=90830.56973596306,110948.07708032297
Q=('132112102','132112103','132112120','132112121')
def chm(x0,z0,w,st): # 왼쪽 위 (x0,z0), 한 변 w칸, st m
    o=np.zeros((w,w),np.uint8)
    for q in Q:
        with rasterio.open(f"/home/user/w/raw/c{q}.tif") as d:
            with WarpedVRT(d,crs="EPSG:4326",transform=Affine(st/KX,0,127.378+x0/KX,0,-st/KY,35.41-z0/KY),width=w,height=w,resampling=rasterio.enums.Resampling.nearest,nodata=255,src_nodata=255) as v:
                a=v.read(1); o=np.maximum(o,np.where(a>200,0,a))
    return o
if __name__=="__main__":
    from PIL import Image; import time; t=time.time()
    a=chm(-1000,-900,1600,1.2); print(a.max(),(a>=3).mean(),time.time()-t); Image.fromarray(np.clip(a*11.,0,255).astype(np.uint8)).save("chm_city.png")
    b=chm(-5600,8200,1600,1.2); Image.fromarray(np.clip(b*11.,0,255).astype(np.uint8)).save("chm_vil.png")
