# 나무 자리: 다섯 계절 사진에서 직접 가른다(정답 본보기는 두 자료가 함께 맞다고 한 곳)
import numpy as np,scipy.ndimage as nd,time,sys,pickle
from wat2 import W10
t=time.time(); lg=lambda *a:print(round(time.time()-t,1),*a,flush=True); N=10560; S=("spring","early","summer","autumn","winter")
A={k:np.load(f"loc_{k}.npy",mmap_mode='r') for k in S}
if len(sys.argv)<2:
    for n in("m_early_B08","m_summer_B08","m_dry_B08"): np.save(f"L_{n}.npy",W10(n).astype(np.float16) if 0 else W10(n).clip(0,65000).astype(np.uint16))
    lg("nir")
Q={n:np.load(f"L_{n}.npy",mmap_mode='r') for n in("m_early_B08","m_summer_B08","m_dry_B08")}
def feat(y,x):
    f=[]
    for k in S:
        v=[np.log(np.asarray(A[k][b][y,x],np.float32)+40) for b in range(3)]; f+=v
        if k in("summer","winter"): m=nd.uniform_filter(v[1],3); f.append(np.sqrt(np.maximum(nd.uniform_filter(v[1]**2,3)-m*m,0))); f.append(nd.uniform_filter(v[0],3)); f.append(nd.uniform_filter(v[1],3))
    f+=[np.log(np.asarray(q[y,x],np.float32)+40) for q in Q.values()]; return np.stack(f,-1)
if __name__=="__main__":
    from sklearn.ensemble import HistGradientBoostingClassifier as G
    wc=np.load("/home/user/w/raw/wc10.npy").repeat(2,0).repeat(2,1); c=np.load("/home/user/w/raw/chm5.npy"); cm=nd.uniform_filter(c.astype(np.float32),3); pos=nd.binary_erosion((wc==10)&(cm>40),iterations=1); neg=nd.binary_erosion((wc!=10)&(cm<3),iterations=1); lg("lab",pos.mean(),neg.mean())
    rng=np.random.default_rng(1); X=[];Y=[]
    for j in range(0,N,1056):
        for i in range(0,N,1056):
            s=(slice(j,j+1056),slice(i,i+1056)); F=feat(*s); p=np.flatnonzero(pos[s]); n=np.flatnonzero(neg[s]); p=rng.choice(p,min(len(p),1500),0) if len(p) else p; n=rng.choice(n,min(len(n),1500),0) if len(n) else n; F=F.reshape(-1,F.shape[-1]); X+=[F[p],F[n]];Y+=[np.ones(len(p)),np.zeros(len(n))]
    X=np.concatenate(X);Y=np.concatenate(Y); lg("train",X.shape,Y.mean()); m=G(max_iter=70,max_leaf_nodes=24,learning_rate=.16,l2_regularization=1.,early_stopping=False).fit(X[::2],Y[::2]); lg("acc",m.score(X[1::2],Y[1::2])); pickle.dump(m,open("tree.pkl","wb"))
