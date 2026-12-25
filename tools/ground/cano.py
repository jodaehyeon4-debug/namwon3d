# 나무 높이 5m: 사진에서 가른 나무 자리 × (1m 높이 자료, 빈 곳은 둘레 값)
import numpy as np,scipy.ndimage as nd,sys,os
from PIL import Image
N=10560; p=np.load("treep.npy").astype(np.float32)/255; c=np.load("/home/user/w/raw/chm5.npy").astype(np.float32)/8   # m
ps=nd.gaussian_filter(p,.7); T=np.clip((ps-.32)/.36,0,1)
ok=(c>3.5)&(ps>.6); n=np.zeros_like(c); d=np.zeros_like(c)
def g(a,s): return nd.zoom(nd.gaussian_filter(a.reshape(N//8,8,N//8,8).mean((1,3)),s/8),8,order=1)
w1=nd.gaussian_filter(ok.astype(np.float32),3); h1=nd.gaussian_filter(np.where(ok,c,0),3); w2=g(ok.astype(np.float32),40); h2=g(np.where(ok,c,0),40); hf=np.where(w1>.08,h1/np.maximum(w1,1e-3),np.where(w2>.01,h2/np.maximum(w2,1e-3),9.))
H=np.maximum(np.where(c>hf*.55,c,hf*.86),3.)*T; one=(ps<=.45)&(c>4)&(nd.uniform_filter((ps>.45).astype(np.float32),5)<.2); H=np.where(one,np.maximum(H,c*.9),H)   # 홀로 선 나무는 높이 자료를 믿는다
np.save("cano5.npy",np.clip(H*8,0,255).astype(np.uint8)); print("tree area",(H>3).mean(),"was",(c>3).mean(),"mean h",H[H>3].mean())
from enc import enc; o=[]
for x,z in((-3500,-9500),(13500,-4300),(4000,-3000)):
    W=360;j=int((z+29920)/5)-W//2;i=int((x+20440)/5)-W//2; im=enc(np.asarray(np.load("loc_autumn.npy",mmap_mode='r')[:,j:j+W,i:i+W]),"autumn"); a=np.clip(H[j:j+W,i:i+W]*16,0,255).astype(np.uint8); e=(H[j:j+W,i:i+W]>3); e=e^nd.binary_erosion(e); m=im.copy(); m[e]=(255,240,60); o.append(np.concatenate([m,np.repeat(a[...,None],3,2)],1))
Image.fromarray(np.concatenate(o,1)).resize((360*6*1,360),1).save("cano.png")
