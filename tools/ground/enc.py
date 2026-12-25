# 반사율 → 화면용 색. 다섯 계절 모두 같은 식
import numpy as np
from scipy import ndimage as nd
N=10560
SEAS=("spring","early","summer","autumn","winter")
_h={}
def haze(k,a=None):
    if k not in _h:
        a=np.load(f"/home/user/w/fld/loc_{k}.npy",mmap_mode='r'); _h[k]=[float(np.percentile(np.asarray(a[i,::9,::9]),.3))-[62,95,38][i] for i in range(3)]
    return _h[k]
def enc(a,k): # a: (3,h,w) 반사율*10000 (R,G,B)
    o=haze(k); a=np.stack([(a[i]-o[i])/10000. for i in range(3)]).astype(np.float32); a=np.clip(a,.002,None); g=a.mean(0,keepdims=True); a=np.clip(g+(a-g)*1.12,0.002,None); a[2]*=.93; a[0]=np.where(a[0]>a[1],a[1]+(a[0]-a[1])*.62,a[0]); a=a/(1+np.maximum(a-.45,0)); return (np.clip(a/.6,0,1)**(1/2.2)*255+.5).astype(np.uint8).transpose(1,2,0)
if __name__=="__main__":
    from PIL import Image; import sys
    for n,(x,z) in enumerate(((-3500,-9500),(0,-200),(13500,-4300))):
        W=300; j=int((z+29920)/5)-W//2; i=int((x+20440)/5)-W//2; im=[]
        for k in SEAS: a=np.asarray(np.load(f"loc_{k}.npy",mmap_mode='r')[:,j:j+W,i:i+W]); im.append(enc(a,k)); print(k,np.round(haze(k)))
        Image.fromarray(np.concatenate(im,1)).resize((W*5*2,W*2),3).save(f"e{n}.png")
    a=[np.asarray(Image.open(f"e{n}.png")) for n in range(3)]; Image.fromarray(np.concatenate(a,0)).resize((2000,1200),1).save("e.png")
