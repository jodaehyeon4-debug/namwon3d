# 계절 사진끼리의 어긋남과, 길 자료에 맞춘 어긋남
import numpy as np,json,sys,os
sys.path.insert(0,"../sr"); os.chdir("/home/user/w/sr")
src=open("off.py").read().split("from crop import T\nfor nm")[0].replace("B=[json.loads","B=[] and [json.loads"); exec(src)
from crop import T
SE=[s for s in("summer","autumn","early","spring","winter") if os.path.exists(f"hr_{s}.npy")]; A={s:np.load(f"hr_{s}.npy",mmap_mode='r') for s in SE}
def feat(v): e=0; q=np.log(np.maximum(v,50)); q=np.clip(q-nd.uniform_filter(q,9),-.8,.8); return np.sqrt(np.hypot(nd.sobel(q,0),nd.sobel(q,1)))
rel={s:[] for s in SE}; ab=[]
for x,z in((200,-200),(-1800,900),(-2190,-11530),(14300,-3300),(19500,-5500),(-6500,9500),(5200,-7200),(-9000,-3000)):
    e,no=T.transform(127.378+x/KX,35.41-z/KY); i=int((e-E0)/5)-n//2; j=int((N1-no)/5)-n//2; r=feat(A["autumn"][0,j:j+n,i:i+n].astype(np.float32))
    for s in SE: rel[s].append(pc(r,feat(A[s][0,j:j+n,i:i+n].astype(np.float32)))[:2])
    m=ras(R,j,i)
    for s in SE:
        q=pc(m,np.log(A[s][0,j:j+n,i:i+n].astype(np.float32)+100)); ab.append((s,q))
out={}
med={s:np.median(np.array(rel[s]),0) for s in SE}; a=np.array([[q[0]-med[s][0],q[1]-med[s][1]] for s,q in ab]); base=np.median(a,0); print("autumn->road",base,a.std(0))
for s in SE: out[s]=[float(med[s][0]+base[0]),float(med[s][1]+base[1])]; print(s,np.round(med[s],2),np.round(np.array(rel[s]).std(0),2),np.round(out[s],2))
json.dump(out,open("/home/user/w/fld/off.json","w"))
