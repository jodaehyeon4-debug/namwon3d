exec(open('/home/user/w/rot/sheet.py').read().split("P2=[]")[0])
S=[k for k in N if k[3:]>='20220101']; 
for k in S:
    for b in("B04","B03","B02","SCL"):
        if (k,b) not in D: D[k,b]=np.load(f"s2/{k}_{b}.npy",mmap_mode='r')
an=np.arange(48)*np.pi/24
def fit(p,cx0=24,cy0=24,sr=4):
    g=p.mean(-1); s=g.std(); best=(-9,)
    for cy in np.arange(cy0-sr,cy0+sr+.1,.4):
        for cx in np.arange(cx0-sr,cx0+sr+.1,.4):
            c=nd.map_coordinates(g,[[cy,cy-.8,cy+.8,cy,cy],[cx,cx,cx,cx-.8,cx+.8]],order=1).mean()
            for r in np.arange(3.2,8.1,.3):
                v=nd.map_coordinates(g,[cy+r*np.sin(an),cx+r*np.cos(an)],order=1); q=(np.percentile(v,20)-c)/s+.5*(np.median(v)-c)/s
                if q>best[0]: best=(q,(cx-24)*2.5+1.25,(cy-24)*2.5+1.25,r*2.5)
    return [round(float(v),2) for v in best]
for x,z,r in [(-312,7453,13.4),(-14632,7611,13.2),(8357,-6944,13.5),(-6061,4376,13.4),(22194,-966,11.8),(6490,2077,14),(-1979,1606,12.6),(-1605,566,13.5),(-4506,-2531,14.8)]: print('known',x,z,r,fit(patch(x,z)))
print('new 의총로',fit(patch(-108,-479))); print('new 소지',fit(patch(-4480,3087)))
