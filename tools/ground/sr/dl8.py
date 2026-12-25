import json,time,concurrent.futures as cf
from dl import get
P=json.load(open("pick.json")); J=[(x[1],"B08",x[3]) for v in P.values() for x in v]
if __name__=="__main__":
    t=time.time()
    with cf.ProcessPoolExecutor(6) as ex: s=sum(ex.map(get,J))
    print(len(J),s/1e6,"MB",round(time.time()-t,1))
