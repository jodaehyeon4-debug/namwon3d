# 4) 조각마다 이진 파일: 배미의 모양, 세모 나누기, 계절 색, 종류, 이랑 방향
import numpy as np,pickle,time,json,gzip,base64,os,sys,shapely
import mapbox_earcut as ec
from scipy import ndimage as nd
from PIL import Image
from enc import enc,SEAS,N
from tiles import cover,PX
t0=time.time(); lg=lambda *a:print(round(time.time()-t0,1),*a,flush=True)
P=pickle.load(open("poly.pkl","rb")); A=np.load("pattr.npz"); tl=A["tl"]; C=cover(); adm=np.asarray(Image.open("/home/user/nw/data/adm.png")); dist=nd.distance_transform_edt(adm==0)*52800/2048
col={k:enc(A["c_"+k][:,None,:],k)[0] for k in SEAS}   # (n,3)
e8,e3,s8,d8=A["m_early_B08"],A["m_early_B03"],A["m_summer_B08"],A["m_dry_B08"]
os.makedirs("t",exist_ok=True)
# 학교·운동장·공원·주차장·공장·묘지·골프장·광장·놀이터·잔디 터 안의 조각은 논밭이 아니다
from sch import areas
_G=[shapely.Polygon(p).buffer(0) for k,s,h,p in areas() if not h and len(p)>2 and k in(2,3,4,5,6,11,12,13,14,15,17)]; _G=[g for g in _G if not g.is_empty]; _T=shapely.STRtree(_G)
def yard(c): p=shapely.Point(c[0]*5-20440,c[1]*5-29920); return len(_T.query(p,predicate="within"))>0

def job(t):
    ix=np.flatnonzero(tl==t); H=[];V=[];T=[]; o=np.array([t%8*PX,t//8*PX],np.float64); q=[]
    for i in ix:
        id_,r,a=P[i]; c=r.mean(0)
        if a*25<220 or len(r)>200 or dist[min(2047,int(c[1]/N*2048)),min(2047,int(c[0]/N*2048))]>700: continue
        if yard(shapely.Polygon(r).representative_point().coords[0] if len(r)>2 and shapely.Polygon(r).is_valid else c): continue
        q.append((a,i))
    q.sort(reverse=True)     # 큰 것부터: 안에 든 작은 배미가 위에 오게
    for a,i in q:
        r=np.asarray(P[i][1],np.float64); d=np.hypot(*(r-np.roll(r,1,0)).T); r=r[d>.12]
        if len(r)<3: continue
        s=(r[:,0]*np.roll(r[:,1],-1)-np.roll(r[:,0],-1)*r[:,1]).sum(); r=r[::-1] if s<0 else r; g=shapely.Polygon(r)
        if not g.is_valid:
            g=g.buffer(0); g=max(g.geoms,key=lambda x:x.area) if g.geom_type=='MultiPolygon' else g
            if g.is_empty or g.geom_type!='Polygon': continue
            r=np.asarray(g.exterior.coords)[:-1]; s=(r[:,0]*np.roll(r[:,1],-1)-np.roll(r[:,0],-1)*r[:,1]).sum(); r=r[::-1] if s<0 else r
        n=len(r)
        if n<3 or n>250: continue
        tr=ec.triangulate_float64(r,np.array([n],np.uint32)).astype(np.uint8)
        if len(tr)<3: continue
        # 이랑 방향: 변들을 길이로 달아 직각까지 접은 방향(4배각)을 얻고, 더 긴 쪽을 고른다
        e=np.roll(r,-1,0)-r; l=np.hypot(e[:,0],e[:,1]); th=np.arctan2(e[:,1],e[:,0]); a4=np.angle((l*l*np.exp(4j*th)).sum())/4; b=[np.ptp(r@np.array([np.cos(a4+k),np.sin(a4+k)])) for k in(0,np.pi/2)]; an=(a4 if b[0]>=b[1] else a4+np.pi/2)%np.pi
        c=g.centroid; c=c if g.contains(c) else g.representative_point(); w=max(1,min(255,20*2*g.area/g.length))  # 반너비(0.05*20...)→0.25m 단위
        nds=(s8[i]-A_s[0,i])/(s8[i]+A_s[0,i]+1); nde=(e8[i]-A_e[0,i])/(e8[i]+A_e[0,i]+1)
        ty=3 if nds<.40 else (1 if e8[i]<2250 and nds>.6 and s8[i]>2500 else (4 if nde>.68 else 2))   # 1 논 2 밭 3 비닐집·맨땅 4 풀밭·과수
        H.append((n,len(tr)//3,ty,int(an/np.pi*255.99),int(w),*[int(v) for k in SEAS for v in col[k][i]],round((c.x-o[0])*20),round((c.y-o[1])*20))); V.append(np.round((r-o)*20).astype(np.int16)); T.append(tr)
    if not H: return t,0,0,[0]*5
    h=np.array(H,np.int32); m=len(h); b=b"".join([np.array([m,sum(map(len,V)),sum(map(len,T))],np.uint32).tobytes(),h[:,20:22].astype(np.int16).tobytes(),np.concatenate(V).tobytes(),h[:,:20].astype(np.uint8).T.tobytes(),np.concatenate(T).tobytes()])
    open(f"t/f_{t}.txt","wb").write(base64.b64encode(gzip.compress(b,9))); return t,m,os.path.getsize(f"t/f_{t}.txt"),np.bincount(h[:,2],minlength=5).tolist()
A_s,A_e=A["c_summer"],A["c_early"]
if __name__=="__main__":
    import concurrent.futures as cf
    lg("start",len(C))
    with cf.ProcessPoolExecutor(4) as ex: r=list(ex.map(job,C))
    json.dump({q[0]:q[1] for q in r if q[1]},open("fields.json","w")); lg("parcels",sum(q[1] for q in r),"MB",sum(q[2] for q in r)/1e6,"types",np.sum([q[3] for q in r],0),"max",max(q[2] for q in r))
