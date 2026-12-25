import json,os,numpy as np,concurrent.futures as cf,rasterio
from rasterio.windows import from_bounds
from pyproj import Transformer
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR",CPL_VSIL_CURL_CHUNK_SIZE="262144",GDAL_HTTP_MAX_RETRY="4",GDAL_HTTP_RETRY_DELAY="1",GDAL_HTTP_TIMEOUT="25")
KX,KY=90830.56973596306,110948.07708032297
T=Transformer.from_crs(4326,32652,always_xy=True)
c=[T.transform(127.378+x/KX,35.41-z/KY) for x in(-20440,32360) for z in(-29920,22880)]
X0,X1=min(p[0] for p in c)-400,max(p[0] for p in c)+400;Y0,Y1=min(p[1] for p in c)-400,max(p[1] for p in c)+400
X0,Y0,X1,Y1=[round(v/100)*100 for v in(X0,Y0,X1,Y1)]
B="https://sentinel-cogs.s3.us-west-2.amazonaws.com/"
def f(s):
    try:
        with rasterio.open("/vsicurl/"+B+s[4]+"SCL.tif") as d:
            w=from_bounds(X0,Y0,X1,Y1,d.transform); a=d.read(1,window=w,out_shape=(272,272),boundless=False,resampling=rasterio.enums.Resampling.nearest)
        ok=np.isin(a,[4,5,6,7,11]).mean(); return s[:4]+[s[4],s[5],s[6],float(ok),float((a==0).mean()),float((a==11).mean())]
    except Exception as e: return s[:4]+[s[4],s[5],s[6],-1.,str(e)[:60],0]
if __name__=="__main__":
    print(X0,Y0,X1,Y1)
    S=json.load(open("scenes.json")); S=[s for s in S if s[0].endswith("_L2A")]
    with cf.ThreadPoolExecutor(40) as ex: r=list(ex.map(f,S))
    json.dump(r,open("clear.json","w")); print(len(r),sum(x[7]<0 for x in r),sum(x[7]>.9 for x in r))
