import sys,math,json; sys.path.insert(0,'/home/user/w/dg')
from rd import *
R=roads(); from collections import defaultdict
K=lambda p:(round(p[0]*2),round(p[1]*2))
G=defaultdict(list)
for i,r in enumerate(R):
    if r['k']>9 or r['f']&2: continue
    P=r['P']; L=sum(math.hypot(*(P[j]-P[j-1])) for j in range(1,len(P)))
    if L>220: continue
    a,b=K(P[0]),K(P[-1]); G[a].append((b,i,1,L)); 
    if not r['f']&4: G[b].append((a,i,-1,L))
found={}
def pts(path):
    o=[]
    for i,d in path:
        P=R[i]['P']; o+=list(map(tuple,(P if d>0 else P[::-1])))[:-1]
    return o
def dfs(s,n,path,L,seen):
    for b,i,d,l in G[n]:
        if L+l>330 or i in [p[0] for p in path]: continue
        if b==s:
            Q=pts(path+[(i,d)])
            if len(Q)<5: continue
            A=sum(Q[j-1][0]*Q[j][1]-Q[j][0]*Q[j-1][1] for j in range(len(Q)))/2; P=L+l; c=4*math.pi*abs(A)/P/P
            if c>.80 and abs(A)>25:
                key=tuple(sorted(p[0] for p in path+[(i,d)]))
                found[key]=(round(c,3),round(A),round(P),[round(sum(q[k] for q in Q)/len(Q),1) for k in (0,1)],path+[(i,d)],len(Q))
        elif b not in seen and len(path)<9: dfs(s,b,path+[(i,d)],L+l,seen|{b})
import sys as _s; _s.setrecursionlimit(5000)
for s in list(G): dfs(s,s,[],0,{s})
for k,v in sorted(found.items(),key=lambda e:-e[1][0]):
    rs=[R[i] for i in k]; print(v[0],'A',v[1],'P',v[2],v[3],'n',v[5],'k',[r['k'] for r in rs],'f',[r['f'] for r in rs],[names[r['nm']] if r['nm']<len(names) else r['nm'] for r in rs][:4])
