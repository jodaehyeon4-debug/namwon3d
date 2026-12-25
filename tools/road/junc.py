import sys,math,json; sys.path.insert(0,'/home/user/w/dg')
from rd import *
from collections import defaultdict
R=roads(); cx,cz,rad=map(float,sys.argv[1:4]); kmax=int(sys.argv[4]) if len(sys.argv)>4 else 6
K=lambda p:(round(p[0]*2),round(p[1]*2)); G=defaultdict(list)
for i,r in enumerate(R):
    if r['k']>kmax: continue
    for e in (0,-1): G[K(r['P'][e])].append((i,e))
for n,L in G.items():
    x,z=n[0]/2,n[1]/2
    if len(L)>=3 and math.hypot(x-cx,z-cz)<rad:
        o=[]
        for i,e in L:
            P=R[i]['P'][::1 if e==0 else -1]; q=P[min(len(P)-1,2)]; th=math.degrees(math.atan2(-(q[1]-P[0][1]),q[0]-P[0][0]))%360; Ln=sum(math.hypot(*(P[j]-P[j-1])) for j in range(1,len(P)))
            o.append((round(th),'k%d'%R[i]['k'],'f%d'%R[i]['f'],round(Ln),names[R[i]['nm']] if R[i]['nm']<len(names) else ''))
        print((x,z),sorted(o))
