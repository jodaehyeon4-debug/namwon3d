import numpy as np,json
from scipy import ndimage as nd
an=np.arange(24)*np.pi/12
def sc(p):
    g=p.mean(-1); s=g.std()+1; best=(-9,)
    for cy in np.arange(12,37,1.):
        for cx in np.arange(12,37,1.):
            c=nd.map_coordinates(g,[[cy,cy-1,cy+1,cy,cy],[cx,cx,cx,cx-1,cx+1]],order=1).mean()
            for r in (4.2,5,6,7.2):
                v=nd.map_coordinates(g,[cy+r*np.sin(an),cx+r*np.cos(an)],order=1); q=(np.percentile(v,12)-c)/s+.4*(np.median(v)-c)/s
                if q>best[0]: best=(q,cx,cy,r)
    return best
import sys,concurrent.futures as cf
if __name__=="__main__":
    o={}
    for n,f,l in(('ref','ref.npy',None),('a','patch.npy','cand.json'),('b','patch_b.npy','cand_b.json')):
        P=np.load(f)
        with cf.ProcessPoolExecutor(4) as ex: S=list(ex.map(sc,P,chunksize=8))
        o[n]=S
    json.dump(o,open('score.json','w'),default=float); r=sorted([s[0] for s in o['ref']]); print('ref',np.round(r,2))
    for n,l in(('a','cand.json'),('b','cand_b.json')):
        C=json.load(open(l)); T=sorted(range(len(C)),key=lambda i:-o[n][i][0])[:26]; print(n,[(i,round(o[n][i][0],2)) for i in T])
