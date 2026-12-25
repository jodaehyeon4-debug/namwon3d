import urllib.request,re,json,concurrent.futures as cf
B="https://sentinel-cogs.s3.us-west-2.amazonaws.com/"
def ls(p):
    for k in range(3):
        try:
            s=urllib.request.urlopen(B+"?list-type=2&delimiter=/&prefix="+p,timeout=30).read().decode(); return re.findall(r"<CommonPrefixes><Prefix>([^<]+)",s)
        except Exception as e: pass
    return []
ms=[f"sentinel-s2-l2a-cogs/52/S/CE/{y}/{m}/" for y in range(2016,2027) for m in range(1,13)]
with cf.ThreadPoolExecutor(32) as ex:
    sc=[x for l in ex.map(ls,ms) for x in l]
    def meta(p):
        n=p.rstrip('/').split('/')[-1]
        for k in range(3):
            try:
                j=json.load(urllib.request.urlopen(B+p+n+".json",timeout=30)); q=j["properties"]
                return (n,q.get("eo:cloud_cover"),q.get("s2:nodata_pixel_percentage",q.get("sentinel:data_coverage")),q.get("s2:snow_ice_percentage"),p,q.get("s2:processing_baseline",q.get("sentinel:processing_baseline")),q.get("earthsearch:boa_offset_applied",q.get("sentinel:boa_offset_applied")))
            except Exception as e: er=str(e)[:40]
        return (n,None,er,None,p,None,None)
    r=[x for x in ex.map(meta,sc)]
print(len(sc),sum(x[1] is None for x in r)); r=[x for x in r if x[1] is not None and x[1]<25]
r.sort(key=lambda x:x[0]); json.dump(r,open("sr/scenes.json","w"))
from collections import Counter
print(len(r),Counter(x[0].split('_')[2][:4] for x in r),Counter(int(x[0].split('_')[2][4:6]) for x in r)); print(r[0],r[-1])
