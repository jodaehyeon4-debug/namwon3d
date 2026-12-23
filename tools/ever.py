import numpy as np, warnings; warnings.filterwarnings("ignore")
from s2 import *
from scipy import ndimage as nd
from PIL import Image
n="S2B_52SCE_20260131_0_L2A"; b=f"https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/52/S/CE/2026/1/{n}/"
r=read(b+"B04.tif",5280)[0].astype(np.float32); i=read(b+"B08.tif",5280)[0].astype(np.float32)
v=(i-r)/(i+r+1); wc=np.load("raw/wc10.npy"); f=wc==10; print("winter ndvi in forest",np.percentile(v[f],[5,25,50,75,95]))
e=np.clip((nd.gaussian_filter(v,1)-.33)/.27,0,1); Image.fromarray((e*255).astype(np.uint8)).resize((2048,2048),Image.BOX).save("out/ever.webp",quality=80)
