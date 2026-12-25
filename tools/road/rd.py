from bld import binr,D
import numpy as np,json
def roads():
    r=binr("roads"); n,m=[int(v) for v in np.frombuffer(r,np.uint32,2)]; o=8
    g=lambda t,w:None
    X=np.frombuffer(r,np.int32,n,o);o+=4*n; Z=np.frombuffer(r,np.int32,n,o);o+=4*n; C=np.frombuffer(r,np.uint16,n,o);o+=2*n; NM=np.frombuffer(r,np.uint16,n,o);o+=2*n
    K=np.frombuffer(r,np.uint8,n,o);o+=n;F=np.frombuffer(r,np.uint8,n,o);o+=n;LV=np.frombuffer(r,np.uint8,n,o);o+=n;o+=o&1;d=np.frombuffer(r,np.int16,m*2,o);q=0;out=[]
    for i in range(n):
        c=int(C[i]); P=np.empty((c,2)); P[0]=(X[i],Z[i])
        if c>1: P[1:]=P[0]+np.cumsum(d[q:q+2*(c-1)].reshape(-1,2).astype(int),0); q+=2*(c-1)
        out.append(dict(P=P/10,k=int(K[i]),f=int(F[i]),lv=int(LV[i]),nm=int(NM[i])))
    return out
def areas():
    a=binr("areas"); n,m=[int(v) for v in np.frombuffer(a,np.uint32,2)]; o=8
    X=np.frombuffer(a,np.int32,n,o);o+=4*n; Z=np.frombuffer(a,np.int32,n,o);o+=4*n; C=np.frombuffer(a,np.uint32,n,o);o+=4*n; K=np.frombuffer(a,np.uint8,n,o);o+=n;S=np.frombuffer(a,np.uint8,n,o);o+=n;H=np.frombuffer(a,np.uint8,n,o);o+=n;o+=o&1;d=np.frombuffer(a,np.int16,m*2,o);q=0;out=[]
    for i in range(n):
        c=int(C[i]); P=np.empty((c,2)); P[0]=(X[i],Z[i])
        if c>1: P[1:]=P[0]+np.cumsum(d[q:q+2*(c-1)].reshape(-1,2).astype(int),0); q+=2*(c-1)
        if H[i]: out[-1]["h"].append(P/10)
        else: out.append(dict(k=int(K[i]),s=int(S[i]),P=P/10,h=[]))
    return out
names=json.load(open(D+"roadnames.json"))
