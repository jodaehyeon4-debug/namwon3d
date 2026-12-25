# 남원시 안에서 로터리가 있을 만한 교차로(지방도·시군도 이상이 셋 넘게 만나는 곳)
import sys,json,math; sys.path.insert(0,'/home/user/w/dg')
from rd import *
from collections import defaultdict
from PIL import Image
R=roads(); K=lambda p:(round(p[0]*2),round(p[1]*2)); G=defaultdict(list)
for i,r in enumerate(R):
    if r['k']<=5 and not r['f']&2:
        G[K(r['P'][0])].append((i,1)); G[K(r['P'][-1])].append((i,-1))
im=Image.open('/home/user/nw/data/adm.png'); px=im.load(); m=json.load(open('/home/user/nw/data/meta.json')); N={d['id']:d['name'] for d in m['adm']}
rings=[q for q in json.load(open('/tmp/rings.json')) if q['c']>.98]
J=[]
for n,L in G.items():
    ks=[R[i]['k'] for i,_ in L]
    if len(L)<3 or sorted(ks)[2]>5 or sorted(ks)[1]>4: continue
    x,z=n[0]/2,n[1]/2; i=int((x+20440)/52800*2048); j=int((z+29920)/52800*2048)
    if not(0<=i<2048 and 0<=j<2048) or not px[i,j]: continue
    if any(math.hypot(x-q['x'],z-q['z'])<q['r']+14 for q in rings): continue
    if sorted(ks)[2]==5 and sorted(ks)[0]>3 : continue
    J.append((x,z,sorted(ks)[:4],N.get(px[i,j])))
# 30m 안에 모인 것은 하나로
out=[]
for q in sorted(J,key=lambda q:q[2]):
    if any(math.hypot(q[0]-p[0],q[1]-p[1])<34 for p in out): continue
    out.append(q)
A=[q for q in out if q[2][2]<=4]; print(len(J),len(out),len(A)); json.dump(A,open('/home/user/w/rot/cand.json','w')); json.dump(out,open('/home/user/w/rot/cand_all.json','w'))
