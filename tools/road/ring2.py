# 남원시 안의 로터리 목록: 좌표, 지름, 길 등급, 들어오는 길 수
import sys,math,json; sys.path.insert(0,'/home/user/w/dg'); sys.argv=['x']
src=open('/tmp/ring.py').read().split("for k,v in sorted")[0]; exec(src)
# 겹치는 고리는 가장 둥근 하나만
L=[]
for k,v in sorted(found.items(),key=lambda e:-e[1][0]):
    x,z=v[3]
    if any(math.hypot(x-q['x'],z-q['z'])<max(8,q['r']) for q in L): continue
    rs=[R[i] for i in k]; one=sum(1 for r in rs if r['f']&4)/len(rs)
    # 고리에 닿는 다른 길
    ring=set(k); nodes=set(); arms=[]
    for i in k: nodes|={K(R[i]['P'][0]),K(R[i]['P'][-1])}
    L.append(dict(x=x,z=z,r=v[2]/2/math.pi,c=v[0],k=sorted(set(r['k'] for r in rs)),one=one,ids=list(k),ccw=v[1]<0,nm=[names[r['nm']] for r in rs if r['nm']<len(names) and names[r['nm']]][:1],n=v[5]))
E2=defaultdict(list)
for i,r in enumerate(R):
    if r['k']<=9: E2[K(r['P'][0])].append(i); E2[K(r['P'][-1])].append(i)
for q in L:
    s=set(q['ids']); a=set()
    for i in q['ids']:
        for e in (0,-1):
            for j in E2[K(R[i]['P'][e])]:
                if j not in s: a.add(j)
    q['arms']=sorted(a); q['ak']=sorted(R[j]['k'] for j in a)
json.dump(L,open('/tmp/rings.json','w'))
print(len(L))
