import numpy as np,sys
from PIL import Image
from pyproj import Transformer
KX,KY=90830.56973596306,110948.07708032297; T=Transformer.from_crs(4326,32652,always_xy=True)
def crop(k,x,z,w,scale=2): # 가운데 (x,z), 한 변 w m
    a=np.load(f"hr_{k}.npy",mmap_mode='r'); e,n=T.transform(127.378+x/KX,35.41-z/KY); i=int((e-331500)/5);j=int((3950400-n)/5); h=int(w/10)
    v=a[:,j-h:j+h,i-h:i+h].astype(np.float32)/10000; v=(np.clip(v/.35,0,1)**(1/2.2)*255).astype(np.uint8).transpose(1,2,0); return Image.fromarray(v).resize((h*2*scale,h*2*scale),Image.BICUBIC)
def lr(name,x,z,w,scale=4):
    b=[np.load(f"s2/{name}_{q}.npy",mmap_mode='r') for q in("B04","B03","B02")]; e,n=T.transform(127.378+x/KX,35.41-z/KY); i=int((e-331500)/10);j=int((3950400-n)/10); h=int(w/20)
    v=np.stack([q[j-h:j+h,i-h:i+h] for q in b],-1).astype(np.float32)/10000; v=(np.clip(v/.35,0,1)**(1/2.2)*255).astype(np.uint8); return Image.fromarray(v).resize((h*2*scale,h*2*scale),Image.BICUBIC)
