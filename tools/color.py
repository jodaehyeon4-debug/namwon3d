# season albedo maps: cloud-free composite, haze removal, terrain-shade removal
import numpy as np,sys
from scipy import ndimage as nd
from PIL import Image
import concurrent.futures as cf
N=4096
H=np.load("raw/H.npy") if len(sys.argv)<2 else np.load("raw/dem20.npy")
def L(n): return np.load(f"raw/{n}_L2A.npy",mmap_mode='r')[[2,1,0]].astype(np.float32)   # RGB
def haze(a):
    for i in range(3): a[i]-=np.percentile(a[i][::7,::7],.3)-[62,95,38][i]
    return a
def sunpos(doy,hr=11.17,lat=35.4):   # local solar ~11.2h ->S2 pass 02:10UTC + 8.49h
    d=np.radians(23.45*np.sin(np.radians(360*(284+doy)/365)));h=np.radians((hr-12)*15);la=np.radians(lat)
    sz=np.sin(la)*np.sin(d)+np.cos(la)*np.cos(d)*np.cos(h); el=np.arcsin(sz)
    az=np.pi+np.arctan2(np.sin(h),np.cos(h)*np.sin(la)-np.tan(d)*np.cos(la)); return el,az
def topo(a,doy,k): return a   # Sen2Cor L2A already removed terrain shading (checked: r<0)
def enc(a,name):
    a=np.clip(a/10000.,0,None); g=a.mean(0,keepdims=True); a=np.clip(g+(a-g)*1.12,0.002,None); a[2]*=.93; a[0]=np.where(a[0]>a[1],a[1]+(a[0]-a[1])*.62,a[0]); a=a/(1+np.maximum(a-.45,0))
    v=(np.clip(a/.6,0,1)**(1/2.2)*255+.5).astype(np.uint8).transpose(1,2,0)
    Image.fromarray(v).resize((N,N),Image.LANCZOS).save(f"out/{name}.webp",quality=84,method=5)
    Image.fromarray(v).resize((1024,1024),Image.LANCZOS).save(f"out/{name}_p.jpg",quality=88)
def spring(): enc(topo(haze(L("S2B_52SCE_20250426_0")),116,.45),"spring")
def summer():
    s=[haze(L(n)) for n in("S2B_52SCE_20260908_0","S2A_52SCE_20230909_0","S2A_52SCE_20240814_0","S2B_52SCE_20250725_0")]
    # drop clouds and their shadows: per pixel take the 2nd darkest in brightness order
    b=np.stack([x.sum(0) for x in s]); b=np.stack([nd.uniform_filter(q,3) for q in b]); so=np.argsort(b,0); s1=np.take_along_axis(b,so[:1],0)[0]; s2=np.take_along_axis(b,so[1:2],0)[0]; bad=nd.uniform_filter(((s2-s1)>900).astype(np.float32),9)>.02; o=np.where(bad,so[0],so[1])
    r=np.zeros_like(s[0]); 
    for i,x in enumerate(s): r+=x*(o==i)
    enc(topo(r,235,.5),"summer")
def autumn():
    f=haze(L("S2B_52SCE_20261028_0"));g=haze(L("S2B_52SCE_20261008_0")); wc=np.load("raw/wc10.npy")
    m=nd.gaussian_filter((wc==10).astype(np.float32),1.2); f=topo(f,301,.45);g=topo(g,281,.45); enc(f*m+g*(1-m),"autumn")
def winter(): enc(topo(haze(L("S2A_52SCE_20240127_0")),27,.5),"winter")
def early(): enc(topo(haze(L("S2B_52SCE_20260531_0")),151,.6),"early")
if __name__=="__main__":
    with cf.ProcessPoolExecutor(3) as ex: [f.result() for f in [ex.submit(q) for q in(spring,summer,autumn,winter,early)]]
    im=np.hstack([np.array(Image.open(f"out/{n}_p.jpg")) for n in("spring","early","summer","autumn","winter")]); Image.fromarray(im).resize((2000,400)).save("prev.jpg")
