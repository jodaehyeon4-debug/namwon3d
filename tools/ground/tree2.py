import os; os.environ["OMP_NUM_THREADS"]="1"
import numpy as np,scipy.ndimage as nd,pickle,time,concurrent.futures as cf
from tree1 import feat,N
B=528
def job(q):
    j,i=q; m=pickle.load(open("tree.pkl","rb")); a,b=max(0,j-4),max(0,i-4); s=(slice(a,min(N,j+B+4)),slice(b,min(N,i+B+4))); F=feat(*s)[j-a:j-a+B,i-b:i-b+B]; p=m.predict_proba(F.reshape(-1,F.shape[-1]))[:,1].reshape(F.shape[:2]); np.load("treep.npy",mmap_mode='r+')[j:j+B,i:i+B]=(p*255).astype(np.uint8); return 1
if __name__=="__main__":
    t=time.time(); np.lib.format.open_memmap("treep.npy",'w+',np.uint8,(N,N)).flush()
    with cf.ProcessPoolExecutor(4) as ex: list(ex.map(job,[(j,i) for j in range(0,N,B) for i in range(0,N,B)],chunksize=4))
    print("done",time.time()-t)
