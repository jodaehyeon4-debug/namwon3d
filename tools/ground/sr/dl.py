import json,sys,os,time,datetime as D,numpy as np,concurrent.futures as cf,rasterio
from rasterio.windows import from_bounds
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR",CPL_VSIL_CURL_CHUNK_SIZE="4194304",GDAL_HTTP_MAX_RETRY="5",GDAL_HTTP_RETRY_DELAY="1",GDAL_HTTP_TIMEOUT="60",GDAL_NUM_THREADS="2",GDAL_HTTP_MERGE_CONSECUTIVE_RANGES="YES",VSI_CACHE="TRUE")
B="https://sentinel-cogs.s3.us-west-2.amazonaws.com/";BX=(331500,3896000,385900,3950400)
def doy(n): d=n.split('_')[2]; return D.date(int(d[:4]),int(d[4:6]),int(d[6:])).timetuple().tm_yday
W={'spring':(100,130,20,.8),'early':(148,168,12,.6),'summer':(205,262,26,.7),'autumn':(286,314,28,.88),'winter':(345,45,26,.78)}
def pick():
    r=[x for x in json.load(open("clear.json")) if x[7]>0 and x[8]<.02]; out={}
    for k,(a,b,n,m) in W.items():
        q=[x for x in r if x[7]>m and x[9]<.06 and (a<=doy(x[0])<=b if a<b else (doy(x[0])>=a or doy(x[0])<=b))]; best={}
        for x in q:
            d=x[0].split('_')[2]
            if d not in best or (x[5] or '0')>(best[d][5] or '0'): best[d]=x
        out[k]=sorted(best.values(),key=lambda x:-x[7])[:n]
    return out
def get(a):
    p,b,off=a; n=p.rstrip('/').split('/')[-1]; o=f"s2/{n[4:18] if 0 else n[:3]+n.split('_')[2]}_{b}.npy"
    if os.path.exists(o): return 0
    for k in range(4):
        try:
            with rasterio.open("/vsicurl/"+B+p+b+".tif") as d:
                w=from_bounds(*BX,d.transform); w=w.round_offsets().round_lengths()
                v=d.read(1,window=w)
            np.save(o+".tmp.npy",v); os.replace(o+".tmp.npy",o); return v.nbytes
        except Exception as e: er=e; time.sleep(1+k)
    print("fail",o,er,flush=True); return 0
if __name__=="__main__":
    P=pick(); 
    json.dump({k:[[x[0][:3]+x[0].split('_')[2],x[4],x[5],x[6],x[7]] for x in v] for k,v in P.items()},open("pick.json","w"))
    print({k:len(v) for k,v in P.items()})
    ks=sys.argv[1].split(','); lim=int(sys.argv[2]) if len(sys.argv)>2 else 99
    J=[(x[4],b,x[6]) for k in ks for x in P[k][:lim] for b in("B02","B03","B04","SCL")]
    t=time.time()
    with cf.ProcessPoolExecutor(8) as ex: s=sum(ex.map(get,J))
    print(len(J),s/1e6,"MB",round(time.time()-t,1))
