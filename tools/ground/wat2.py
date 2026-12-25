import numpy as np
from loc import grid,L,N
def W10(n):
    b=np.load(f"/home/user/w/fld/{n}.npy"); u,v,g,gs=grid(0,.4,px=10.); o=np.empty((N,N),np.float32); L.warp(np.ascontiguousarray(b),b.shape[0],b.shape[1],np.ascontiguousarray(u),np.ascontiguousarray(v),g,gs,N,o); return o
