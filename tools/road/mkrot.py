# 로터리(회전교차로) 모양을 셈해 data/rings.json 으로 저장한다.
#  길 자료의 둥근 고리 + 위성사진으로 찾은 세 곳. 좌표는 가운데 기준 cm.
import sys,json,math; sys.path.insert(0,'/home/user/w/dg')
from rd import *
from bld import R as BL
from collections import defaultdict
from shapely.geometry import Point,LineString,Polygon,MultiPolygon,MultiLineString,box
from shapely.ops import unary_union,linemerge,substring
from shapely import affinity
from scipy.spatial import cKDTree
RW=[11,9.5,8.5,9.5,7.5,5.2,5,5,3.8,3]
S=[dict(id=i,k=r['k'],f=r['f'],lv=r['lv'],nm=r['nm'],P=[tuple(map(float,p)) for p in r['P']]) for i,r in enumerate(roads()) if r['k']<=9 and not r['f']&2]
T=cKDTree(np.stack([BL['x']/10,BL['z']/10],1)); town=lambda x,z,r=100:len(T.query_ball_point((x,z),r))
def width(s):
    if 'w' in s: return s['w']
    k,f=s['k'],s['f']; one=f&4; return (RW[k] if one and k<5 else RW[k]*1.5 if k<2 else RW[k]*1.15 if k<4 else RW[k])*(.75 if f&16 else 1)*(.7 if f&32 else 1)
hyp=lambda a,b:math.hypot(a[0]-b[0],a[1]-b[1])
def circ_fit(P):
    A=np.array([[p[0],p[1],1] for p in P]); b=np.array([p[0]**2+p[1]**2 for p in P]); c=np.linalg.lstsq(A,b,rcond=None)[0]; x,z=c[0]/2,c[1]/2; return float(x),float(z),float(math.sqrt(c[2]+x*x+z*z))
rings=[]; edit={'P':{},'del':[],'w':{},'one':{}}
NAMES={(-576,474):'서문로터리',(-114,74):'쌍교동성당 로터리',(435,-327):'옛 남원역 앞 로터리',(181,1450):'노암사거리',(767,696):'관광단지사거리',(5737,2167):'주천교차로',(20664,-5746):'인월사거리',(2389,-997):'호반아파트삼거리',(398,-1094):'남원고 앞 로터리'}
for q in json.load(open('/tmp/rings.json')):
    if q['c']<.98: continue
    x,z=q['x'],q['z']; pts=[p for i in q['ids'] for p in next(s for s in S if s['id']==i)['P']]; mp=np.mean(pts,0); x,z,r=circ_fit([(a-mp[0],b-mp[1]) for a,b in pts]); x+=float(mp[0]); z+=float(mp[1])
    n=next((v for k,v in NAMES.items() if hyp(k,(x,z))<3),''); rings.append(dict(x=x,z=z,r=r,ids=q['ids'],k=min(q['k']),n=n))
# 길 자료에 없던 세 곳: 가운데, 반지름, 없앨 길
NEW=[dict(x=-109.,z=-480.5,r=14.,k=4,n='',rm=[9435]),dict(x=-4480.5,z=3096.5,r=13.,k=4,n='소지사거리',rm=[]),dict(x=-5387.,z=8366.,r=12.,k=4,n='연산사거리',rm=[])]
nid=90000
for q in NEW:
    C=(q['x'],q['z']); D=Point(C).buffer(q['r'],quad_segs=64); S=[s for s in S if s['id'] not in q['rm']]; edit['del']+=q['rm']; add=[]
    for s in list(S):
        L=LineString(s['P'])
        if not L.intersects(D): continue
        g=L.difference(D); parts=[p for p in (g.geoms if g.geom_type.startswith('Multi') else [g]) if p.length>1] if not g.is_empty else []
        if not parts: S.remove(s); edit['del'].append(s['id']); continue
        # 방향을 지킨다
        parts.sort(key=lambda p:L.project(Point(p.coords[0]))); s['P']=[tuple(c) for c in parts[0].coords]; edit['P'][s['id']]=s['P']
        for p in parts[1:]: nid+=1; t=dict(s,id=nid,P=[tuple(c) for c in p.coords]); S.append(t); add.append(t)
    q['add']=add; q['ids']=[]; rings.append(q)
def cut(pg,ln): return pg.intersection(ln)
def close(g,r): return g.buffer(r,quad_segs=10).buffer(-r,quad_segs=10)
def opn(g,r): return g.buffer(-r,quad_segs=6).buffer(r,quad_segs=6)
def polys(g):
    if g.is_empty: return []
    return [p for p in (g.geoms if hasattr(g,'geoms') else [g]) if p.geom_type=='Polygon' and p.area>.05]
def lines(g):
    if g.is_empty: return []
    if g.geom_type=='MultiLineString': g=linemerge(g)
    return [l for l in (g.geoms if hasattr(g,'geoms') else [g]) if l.geom_type=='LineString' and l.length>.25]
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a))))
def grow(s,P): # 짧은 길은 곧게 이어지는 다음 길까지 늘여 본다
    P=list(P); used={s['id']}
    for _ in range(3):
        if LineString(P).length>42: break
        L=[q for q in nodes[(round(P[-1][0]*2),round(P[-1][1]*2))] if q[0]['id'] not in used]
        if len(L)!=1 or abs(L[0][0]['k']-s['k'])>1 or (L[0][0]['f']&4)!=(s['f']&4): break
        t,e=L[0]; Q=t['P'] if e==0 else t['P'][::-1]; a=(P[-1][0]-P[-2][0],P[-1][1]-P[-2][1]); b=(Q[1][0]-Q[0][0],Q[1][1]-Q[0][1])
        if (a[0]*b[0]+a[1]*b[1])/((math.hypot(*a)*math.hypot(*b)) or 1)<.75: break
        P+=Q[1:]; used.add(t['id'])
    return P
out=[]; nodes=defaultdict(list)
for s in S:
    for e in(0,-1): nodes[(round(s['P'][e][0]*2),round(s['P'][e][1]*2))].append((s,e))
for q in rings:
    C=(q['x'],q['z']); r=q['r']; k=q['k']; own=set(q['ids']); loop=k>=8
    far=lambda p:hyp(p,C)
    arms=[]
    RV=[p for s in S if s['id'] in own for p in s['P']]
    for s in S:
        if s['id'] in own: continue
        for e in(0,-1):
            p=s['P'][e]
            if abs(far(p)-r)<(.3 if RV else .8) or RV and abs(far(p)-r)<2.5 and min(hyp(p,v) for v in RV)<.3:
              if far(s['P'][1 if e==0 else -2])>r-1.5:
                P=s['P'] if e==0 else s['P'][::-1]; f=s['f']; P=grow(s,P); d='b' if not f&4 else ('o' if e==0 else 'i'); a=math.atan2(-(p[1]-C[1]),p[0]-C[0]); g=LineString(P); g=g.interpolate(min(9,g.length)); da=(math.atan2(-(g.y-C[1]),g.x-C[0])-a+math.pi)%(2*math.pi)-math.pi; a+=max(-.02,min(.02,da*.05))
                arms.append(dict(s=s,e=0 if e==0 else 1,d=d,a=a,P=P))
    arms.sort(key=lambda m:m['a']); n=len(arms)
    if not loop and n<2: print('skip',C,n); continue
    # 나란히 달리는 두 길(가운데가 나뉜 큰길)인데 한쪽 방향 표시가 없으면, 나가는 길과 들어오는 길로 정한다
    def pt(m,d): L=LineString(m['P']); g=L.interpolate(min(d,L.length)); return (g.x,g.y)
    for i in range(n):
        a,b=arms[i],arms[(i+1)%n]; g=(b['a']-a['a'])%(2*math.pi)
        if n>2 and g<1.7 and a['d']=='b' and b['d']=='b' and a['s']['k']==b['s']['k'] and a['s']['k']<=4:
            u=[hyp(pt(a,d),pt(b,d)) for d in(8,20,32)]; mn=min(LineString(a['P']).length,LineString(b['P']).length)
            if mn>30 and max(u)<24 and abs(u[2]-u[1])<5: a['d'],b['d']='o','i'; [edit['one'].__setitem__(m['s']['id'],(1 if (m['d']=='o')==(m['e']==0) else -1)) for m in(a,b)]; [m['s'].__setitem__('f',m['s']['f']|4) for m in(a,b)]
    # 짝: 나가는 길(o) 바로 다음(시계 반대쪽)에 들어오는 길(i)
    for i in range(n):
        a,b=arms[i],arms[(i+1)%n]; g=(b['a']-a['a'])%(2*math.pi)
        if a['d']=='o' and b['d']=='i' and g<2.2 and 'mate' not in a and 'mate' not in b:
            da=[hyp(pt(a,d),pt(b,d)) for d in(12,24)]
            if min(da)<26: a['mate']=b; b['mate']=a; end=lambda m:(round(m['P'][-1][0]*2),round(m['P'][-1][1]*2)); 
            else: continue
            conv=hyp(a['P'][-1],b['P'][-1])<1.2 and max(LineString(m['P']).length for m in(a,b))<90; a['conv']=b['conv']=conv
            if conv:
                for m in(a,b):
                    if m['s']['k']<=4: m['s']['w']=4.8; edit['w'][m['s']['id']]=4.8
    kk=sorted(m['s']['k'] for m in arms); two=not loop and k<=3 and r>=13.1 and len([1 for v in kk if v<=2])>=3
    w=9.2 if two else (min(7.2,r*.5) if k<=4 else min(6.0,r*.46)); 
    if loop: w=4.2
    Ro=r+w/2; Ri=r-w/2; tw=town(*C,110); q.update(w=w); disc=Point(C).buffer(Ro,quad_segs=40); o=dict(x=round(q['x'],2),z=round(q['z'],2),r=round(r,2),w=round(w,2),k=k,n=q['n'],s=q['ids'],t=tw)
    if loop: o['loop']=1; out.append(o); continue
    if q.get('add') is not None: o['add']=[dict(id=t['id'],P=t['P'],like=None,k=t['k'],f=t['f'],nm=t['nm']) for t in q['add']]
    bands=[]; isl=[]; ent=[]; info=[]; zeb=[]
    for m in arms:
        s=m['s']; hw=width(s)/2; m['hw']=hw; L=LineString(m['P']); kk=s['k']; sp=m['d']=='b' and kk<=4 and L.length>22; m['sp']=sp
        Lc=min(L.length,(26 if kk<=4 else 16)+ (0 if m['d']=='b' else 2)); m['Lc']=Lc; m['L']=substring(L,0,Lc)
        H=max(hw+.6,6.1) if sp else hw; m['H']=H
        ln=[(C[0]+(m['P'][0][0]-C[0])*(r-w*.3)/r,C[1]+(m['P'][0][1]-C[1])*(r-w*.3)/r)]+list(m['L'].coords)
        if sp or (m['d']=='b'):
            G=LineString(ln); nn=max(4,int(G.length/1.2)); l1=[];l2=[]
            for j in range(nn+1):
                t=G.length*j/nn; p=G.interpolate(t); a=G.interpolate(max(0,t-1.5)); b=G.interpolate(min(G.length,t+1.5)); dx,dz=b.x-a.x,b.y-a.y; l=math.hypot(dx,dz) or 1; dx/=l;dz/=l
                D=far((p.x,p.y)); h=hw+(H-hw)*(1-sm(Ro+3,Ro+17,D)); l1.append((p.x-dz*h,p.y+dx*h)); l2.append((p.x+dz*h,p.y-dx*h))   # l1: 바깥을 볼 때 오른쪽(나가는 차로)
            B=Polygon(l1+l2[::-1]).buffer(0); m['R'],m['Lf']=l1,l2
        else: B=LineString(ln).buffer(hw,cap_style='flat',join_style='round')
        m['B']=B; bands.append(B)
    A=[]
    for m in arms: rf=9 if m['s']['k']<=4 else 5 if m['s']['k']<=6 else 3.2; A.append(close(disc.union(m['B']),rf))
    gaps=[]
    for m in arms:
        if m['d']=='o' and 'mate' in m: b=m['mate']; gaps.append(Polygon([C]+list(m['L'].coords)+list(b['L'].coords)[::-1]).buffer(0))
    Gp=unary_union(gaps) if gaps else Polygon()
    A=close(unary_union(A+[Gp]),1.6)
    hole=[Polygon(h) for p in polys(A) for h in p.interiors]; A=unary_union([Polygon(p.exterior) for p in polys(A)])
    # 길 끝(우리가 새로 그리는 곳과 원래 길이 이어지는 자리)
    mouths=[]
    for m in arms:
        if m['d']=='o' and 'mate' in m: mouths.append(LineString([m['L'].coords[-1],m['mate']['L'].coords[-1]]).buffer(.95,cap_style='flat'))
        L=m['L']; e=L.interpolate(L.length); a=L.interpolate(L.length-1); dx,dz=e.x-a.x,e.y-a.y; h=m['hw']+4; mouths.append(LineString([(e.x-dz*h,e.y+dx*h),(e.x+dz*h,e.y-dx*h)]).buffer(.9,cap_style='flat'))
    mouths=unary_union(mouths)
    # 갈림섬
    clear=Point(C).buffer(Ro+.95,quad_segs=40)
    for m in arms:
        if m['sp']:
            G=m['L']; Ls=min(13.5,G.length-4); l1=[];l2=[]; t0=0
            while t0<G.length and far(G.interpolate(t0).coords[0])<Ro: t0+=.25
            for j in range(13):
                u=j/12; t=t0-1.5+(Ls+1.5)*u; p=G.interpolate(max(0,t)); a=G.interpolate(max(0,t-1)); b=G.interpolate(t+1); dx,dz=b.x-a.x,b.y-a.y; l=math.hypot(dx,dz) or 1; dx/=l;dz/=l; h=1.95*(1-u)**1.15+.28; l1.append((p.x-dz*h,p.y+dx*h)); l2.append((p.x+dz*h,p.y-dx*h))
            I=opn(Polygon(l1+l2[::-1]).buffer(0).difference(clear),.26); m['I']=I
            if G.length>t0+Ls+1.5: m['cy']=substring(G,t0+Ls+.7,G.length)
        elif m['d']=='b' and m['s']['k']<=4:
            G=m['L']; t0=0
            while t0<G.length and far(G.interpolate(t0).coords[0])<Ro: t0+=.25
            if G.length>t0+4: m['cy']=substring(G,t0+1.2,G.length)
        elif m['d']=='o' and 'mate' in m:
            b=m['mate']; La,Lb=m['L'],b['L']; pa=[La.interpolate(t) for t in np.linspace(0,La.length,40)]; pb=[Lb.interpolate(t) for t in np.linspace(0,Lb.length,40)]
            G=Polygon([(p.x,p.y) for p in pa]+[(p.x,p.y) for p in pb][::-1]).buffer(0); G=G.difference(La.buffer(m['hw']+.45)).difference(Lb.buffer(b['hw']+.45)).difference(clear); g=[p for p in polys(opn(G,.42)) if p.area>1.6]
            # 남는 바탕까지 이어지는 가운데 띠는 22m에서 둥글게 끝낸다
            g=[opn(p.intersection(Point(C).buffer(Ro+20)),.42) for p in g]; I=unary_union(g) if g else Polygon(); m['I']=I
            mid=LineString([((a.x+b.x)/2,(a.y+b.y)/2) for a,b in zip(pa,pb)]); t0=0
            while t0<mid.length and far(mid.interpolate(t0).coords[0])<Ro: t0+=.25
            if I.is_empty and mid.length-t0>9 and m['s']['k']<=4:
                Ls=min(14,mid.length-t0-1); l1=[];l2=[]
                for j in range(13):
                    u=j/12; t=t0-1.5+(Ls+1.5)*u; p=mid.interpolate(max(0,t)); a=mid.interpolate(max(0,t-1.5)); b_=mid.interpolate(t+1.5); dx,dz=b_.x-a.x,b_.y-a.y; l=math.hypot(dx,dz) or 1; dx/=l;dz/=l; h=1.25*(1-u)**1.15+.26; l1.append((p.x-dz*h,p.y+dx*h)); l2.append((p.x+dz*h,p.y-dx*h))
                m['I']=opn(Polygon(l1+l2[::-1]).buffer(0).difference(clear),.24)
                if mid.length>t0+Ls+2: m['cy']=substring(mid,t0+Ls+.8,mid.length)
    # 건널목: 고리에서 차 한 대쯤 물러난 곳
    zs=[]
    if tw>=6:
        for m in arms:
            if m['s']['k']>5 or m['L'].length<Ro-r+10: continue
            G=m['L']; t=0
            while t<G.length and far(G.interpolate(t).coords[0])<Ro+5.6: t+=.25
            if t+4.4>G.length: continue
            a=G.interpolate(t); b=G.interpolate(t+4); dx,dz=(b.x-a.x)/hyp((a.x,a.y),(b.x,b.y)),(b.y-a.y)/hyp((a.x,a.y),(b.x,b.y)); mx,mz=(a.x+b.x)/2,(a.y+b.y)/2
            H=m['hw']+(m['H']-m['hw'])*(1-sm(Ro+3,Ro+17,far((mx,mz)))) if m['d']=='b' else m['hw']; zs.append((mx,mz,dx,dz,H-.25)); h=H+3; m['Z']=Polygon([(a.x-dz*h,a.y+dx*h),(b.x-dz*h,b.y+dx*h),(b.x+dz*h,b.y-dx*h),(a.x+dz*h,a.y-dx*h)])
    path=[]
    for m in arms:
        if m['d']=='o' and 'mate' in m and 'Z' in m and 'Z' in m['mate']:
            a,b=m['Z'].centroid,m['mate']['Z'].centroid; path.append(LineString([a,b]).buffer(2.0,cap_style='flat')); m['pair']=m['mate']['pair']=1
    Zu=unary_union([m['Z'] for m in arms if 'Z' in m and 'pair' not in m]+path) if zs else Polygon()
    Zs=unary_union([m['Z'] for m in arms if 'Z' in m]) if zs else Polygon()
    islands=[g for h in hole for g in polys(opn(h.buffer(-.4),.3)) if g.area>1.5]
    for m in arms:
        if 'I' in m and not m['I'].is_empty:
            for p in polys(m['I'].difference(Zu.buffer(.25)) if zs else m['I']):
                p=opn(p,.22)
                for g in polys(p):
                    if g.area>2.2: islands.append(g)
    Isl=unary_union(islands) if islands else Polygon()
    # 선: 바깥 흰 선, 갈림섬 둘레 노란 선
    ext=lambda g:[LineString(p.exterior.coords) for p in polys(g)]
    edge=unary_union(ext(A.buffer(-.42,join_style='round'))).difference(mouths).difference(Zs.buffer(.1)) if A.area else None
    yel=[LineString(m['I'].buffer(.34,quad_segs=5).exterior.coords) for m in arms if 'I' in m and m['I'].geom_type=='Polygon' and not m['I'].is_empty]
    yel=lines(unary_union(yel).difference(mouths).difference(Zu.buffer(.1))) if yel else []
    # 둘레(보도와 길턱이 놓일 줄)
    rim=lines(unary_union(ext(A)).difference(mouths))
    mine={m['s']['id'] for m in arms}|own; oth=[]
    for s in S:
        if s['id'] in mine: continue
        P=np.array(s['P'])
        if P[:,0].min()>C[0]+Ro+34 or P[:,0].max()<C[0]-Ro-34 or P[:,1].min()>C[1]+Ro+34 or P[:,1].max()<C[1]-Ro-34: continue
        if s['k']<=8 and s['lv']==0 and not s['f']&1: oth.append(LineString(s['P']).buffer(width(s)/2,cap_style='flat'))
    for m in arms: 
        L=LineString(m['P'])
        if L.length>m['Lc']+1: oth.append(substring(L,m['Lc'],min(L.length,m['Lc']+40)).buffer(m['hw'],cap_style='flat'))
    if oth:
        oth=unary_union(oth); rim=[l for g in rim for l in lines(g.difference(oth))]; edge=edge.difference(oth.buffer(-.1)); yel=[l for g in yel for l in lines(g.difference(oth.buffer(-.1).difference(Gp)))]; islands=[p for g in islands for p in polys(opn(g.difference(oth.buffer(.25)),.22)) if p.area>2.2]; Isl=unary_union(islands) if islands else Polygon()
    rim=[l for l in rim if l.length>1.2]; yel=[l for l in yel if islands and l.distance(Isl)<1.0]
    for m in arms:
        if 'cy' in m: yel+=[l for s_ in(-.16,.16) for l in lines(m['cy'].parallel_offset(abs(s_),'left' if s_<0 else 'right').difference(Zu.buffer(.1)))]
    OT=oth.buffer(.5) if oth else Polygon()
    dash=[]
    for m in arms:
        G=m['L']; t0=0
        while t0<G.length and far(G.interpolate(t0).coords[0])<Ro: t0+=.25
        offs=[0] if m['d']!='b' and m['hw']>=3.5 else [-m['hw']*.5,m['hw']*.5] if m['d']=='b' and m['s']['k']<=3 and m['hw']>5.5 else []
        for of in offs:
            g=G if of==0 else G.parallel_offset(abs(of),'left' if of<0 else 'right'); g=g if g.geom_type=='LineString' else max(g.geoms,key=lambda q:q.length)
            if of>0 and hyp(g.coords[0],G.coords[0])>hyp(g.coords[-1],G.coords[0]): g=LineString(list(g.coords)[::-1])
            t=t0+1.5
            while t+3.2<g.length: dash.append(substring(g,t,t+3.2)); t+=8
    dash=[l for d in dash for l in lines(d.difference(Zs.buffer(.3)).difference(Isl.buffer(.3)).difference(mouths))]
    # 양보선: 들어오는 차로가 고리에 닿는 자리
    circ=LineString([(C[0]+(Ro+.32)*math.cos(t),C[1]-(Ro+.32)*math.sin(t)) for t in np.linspace(0,2*math.pi,241)]); yl=[]; sg=[]; tri=[]
    for m in arms:
        G=m['L']; j=0
        t0=0
        while t0<G.length and far(G.interpolate(t0).coords[0])<Ro: t0+=.25
        def fr(t): p=G.interpolate(t); a=G.interpolate(max(0,t-1.5)); b=G.interpolate(min(G.length,t+1.5)); l=hyp((a.x,a.y),(b.x,b.y)) or 1; return p.x,p.y,(b.x-a.x)/l,(b.y-a.y)/l
        def hh(t): D=far(G.interpolate(t).coords[0]); return m['hw']+(m['H']-m['hw'])*(1-sm(Ro+3,Ro+17,D)) if m['d']=='b' else m['hw']
        if m['d']=='b':
            x0,z0,dx,dz=fr(t0+1); e=Polygon([(m['Lf'][i][0],m['Lf'][i][1]) for i in range(len(m['Lf']))]+list(LineString([C]+list(G.coords)).coords)[::-1]).buffer(0) # 바깥을 볼 때 왼쪽 = 들어오는 차로
            E=e.buffer(-.35)
        elif m['d']=='i': E=m['B'].buffer(-.45)
        else: E=None
        if E is not None and m['s']['k']<=6:
            for l in lines(circ.intersection(E.difference(Isl.buffer(.4)))):
                if l.length>1.6: yl.append(l)
            t=t0+3.2; x1,z1,dx,dz=fr(t); h=hh(t); off=h+1.0
            while off<h+9 and (A.buffer(.7).contains(Point(x1+dz*off,z1-dx*off)) or OT.contains(Point(x1+dz*off,z1-dx*off))): off+=.25
            if off<h+9 and not any(hyp(v,(x1+dz*off,z1-dx*off))<7 for v in sg): sg.append((x1+dz*off,z1-dx*off,math.atan2(dz,dx)))      # 표지판: 들어오는 차의 오른쪽
            t=t0+(12 if 'Z' in m else 4.2); 
            if t<G.length-1: x1,z1,dx,dz=fr(t); lat=(hh(t)*.5+ (.9 if m['sp'] else .3)) if m['d']=='b' else 0; tri.append((x1+dz*lat,z1-dx*lat,math.atan2(-dz,-dx)))
    # 고리 위 화살표와 가로등: 길과 길 사이
    ang=[m['a'] for m in arms]; arr=[]; lamp=[]
    for i in range(n):
        g=(ang[(i+1)%n]-ang[i])%(2*math.pi) or 2*math.pi; mid=ang[i]+g/2
        if arms[i]['d']=='o' and arms[i].get('mate') is arms[(i+1)%n]: continue
        if g>.62: arr.append(mid)
        if g>.7:
            for j in range(1 if g<2.4 else 2):
                a=mid if g<2.4 else ang[i]+g*(j+1)/3; d=Ro
                while d<Ro+16 and A.contains(Point(C[0]+d*math.cos(a),C[1]-d*math.sin(a))): d+=.25
                if not OT.contains(Point(C[0]+(d+.9)*math.cos(a),C[1]-(d+.9)*math.sin(a))): lamp.append((C[0]+(d+.9)*math.cos(a),C[1]-(d+.9)*math.sin(a),a))
    c0=lambda P,t=.045:[int(round(v*100)) for p in (LineString(P).simplify(t).coords) for v in(p[0]-C[0],p[1]-C[1])]
    pg=lambda g,t=.03:[c0(g.exterior.coords,t)]
    o['K']=[c0(p.exterior.coords) for g in path for p in polys(g.difference(unary_union([m['B'] for m in arms if m['d']!='b']).buffer(.2)))]
    o['A']=[c0(p.exterior.coords) for p in polys(A)]; o['I']=[c0(p.exterior.coords) for p in islands]; o['E']=[c0(l.coords) for l in lines(edge)+dash]; o['Y']=[c0(l.coords) for l in yel]; o['M']=[c0(l.coords) for l in rim]; o['V']=[c0(l.coords,.01) for l in yl]
    f2=lambda v:[int(round(v[0]*100-C[0]*100)),int(round(v[1]*100-C[1]*100))]
    o['Z']=[f2(v)+[int(round(v[2]*1000)),int(round(v[3]*1000)),int(round(v[4]*100))] for v in zs]; o['S']=[f2(v)+[int(round(v[2]*1000))] for v in sg]; o['T']=[f2(v)+[int(round(v[2]*1000))] for v in tri]; o['L']=[f2(v)+[int(round(v[2]*1000))] for v in lamp]; o['W']=[int(round(a*1000)) for a in arr]
    o['J']=[[m['s']['id'],m['e'],m['d'],int(round(m['a']*1000)),int(round(m['hw']*100)),int(round(m['H']*100)),1 if m['sp'] else 0] for m in arms]
    if two: o['two']=1
    q['g']=dict(A=A,isl=islands,edge=unary_union([edge]+dash),yel=yel,rim=rim,yl=yl,zs=zs,sg=sg,lamp=lamp,tri=tri,arms=arms,C=C,Ro=Ro,Ri=Ri,two=two); out.append(o)
E_={'P':{str(i):[int(round(v*10)) for p in P for v in p] for i,P in edit['P'].items()},'del':edit['del'],'w':{str(i):v for i,v in edit['w'].items()},'one':{str(i):v for i,v in edit['one'].items()}}
# 새 로터리가 앉은 자리에 남아 있는 옛 건물(겹친 넓이가 30%를 넘는 것)
from bld import poly as BP
HB=[]
for q in rings:
    if 'g' not in q: continue
    for i in T.query_ball_point(q['g']['C'],60):
        p=Polygon(BP(i)).buffer(0)
        if p.area and p.intersection(q['g']['A']).area>.3*p.area: HB.append(int(i))
if __name__=="__main__":
    HB=set(HB)|set(json.load(open('/home/user/w/rot/road_over.json')))  # 큰길 한가운데 서 있는 옛 건물(ovr.py로 찾음)
    js=json.dumps(dict(edit=E_,hide=sorted(HB),rings=out),separators=(',',':'),ensure_ascii=False); open('/home/user/nw/data/rings.json','w').write(js); print(len(out),'rings',len(js)//1024,'KB','del',E_['del'],'one',len(E_['one']),'w',len(E_['w']))
    print('two',[(round(o['x']),round(o['z'])) for o in out if o.get('two')])
