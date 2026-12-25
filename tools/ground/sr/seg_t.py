# 논밭 경계 찾기 시험: 방향별 경계 세기 → 물막이 나누기
import numpy as np,time,sys
from scipy import ndimage as nd
from scipy.signal import fftconvolve
from PIL import Image
from crop import T,KX,KY
S=[s for s in("summer","autumn","early","spring","winter") if __import__("os").path.exists(f"hr_{s}.npy")]
def cut(x,z,w):
    e,n=T.transform(127.378+x/KX,35.41-z/KY); i=int((e-331500)/5);j=int((3950400-n)/5); h=int(w/10); return {s:np.load(f"hr_{s}.npy",mmap_mode='r')[:,j-h:j+h,i-h:i+h].astype(np.float32) for s in S}
def lp(a): # 5m 격자의 나이퀴스트 무늬 없애기
    k=np.array([-.02,-.0,.27,.5,.27,0,-.02]); k/=k.sum(); return nd.convolve1d(nd.convolve1d(a,k,axis=-1,mode='nearest'),k,axis=-2,mode='nearest')
def filt(th,sw=1.0,sl=2.6,R=8):
    y,x=np.mgrid[-R:R+1,-R:R+1]; u=x*np.cos(th)+y*np.sin(th); v=-x*np.sin(th)+y*np.cos(th) # u: 경계를 가로지르는 쪽
    g=np.exp(-v*v/(2*sl*sl)); a=u/sw; ev=(1-a*a)*np.exp(-a*a/2)*g; ev-=ev.mean(); 
    # 홀수짝: 힐베르트 근사(3차 다항식)
    od=(1.2*a-.34*a**3)*np.exp(-a*a/2)*g if 0 else a*np.exp(-a*a/2)*g
    return ev/np.abs(ev).sum(),od/np.abs(od).sum()
def oe(D,no=12):
    out=[]
    F=[filt(np.pi*k/no) for k in range(no)]
    for s in D:
        v=np.log(np.maximum(lp(D[s]),80))
        q=np.stack([v[0],v[1],v[2]]); # 잡음에 견준 세기
        for b in range(3):
            hp=q[b]-nd.gaussian_filter(q[b],12); 
            r=np.stack([fftconvolve(hp,e,'same')**2*.8+fftconvolve(hp,o,'same')**2 for e,o in F]); out.append(r/(r+.004)*.004*(1.,1.,.6)[b])
    return np.sum(out,0)
if __name__=="__main__":
    from skimage.segmentation import watershed,find_boundaries
    t=time.time(); im=[]
    for x,z in((-1200,1200),(-3500,-9500)):
        D=cut(x,z,1900); E=oe(D); M=np.sqrt(E.max(0)); print(M.shape,np.percentile(M,[5,50,95]),round(time.time()-t,1))
        m=nd.gaussian_filter(M,.6); mk,_=nd.label(nd.minimum_filter(m,5)==m); w=watershed(m,mk); 
        a=np.clip(lp(D["summer"])/3500,0,1)**(1/2.2); a=np.kron(a,np.ones((1,2,2))); e=np.kron(np.clip(M/np.percentile(M,98),0,1),np.ones((2,2))); im+= [np.clip(a.transpose(1,2,0)*255,0,255).astype(np.uint8),np.repeat((e*255).astype(np.uint8)[...,None],3,2)]
    Image.fromarray(np.concatenate([np.concatenate(im[:2],1),np.concatenate(im[2:],1)])).save("seg0.png")
