# 다섯 계절 지붕 색을 하나로 모아 roof.txt 로: python3 roof2.py
import numpy as np,json,gzip,base64,sys
from enc import SEAS
z=np.load("roof.npz"); a=np.stack([z[k] for k in SEAS])/1e4; ar=z["area"]*25; h=z["h"]; nb=len(ar)
# 계절마다 밝기 맞춤(전체 중앙값) 뒤 로그 평균(튀는 값은 줄임)
g=np.median(a[:, (ar>80)&(h<15)],1,keepdims=True); ref=np.array([.105,.098,.088]); b=np.log(np.clip(a/g*ref,.012,.75)); w=np.array([1.,1.1,1.,.9,.5])[:,None,None]
med=np.median(b,0); d=np.abs(b-med); w2=w/(1+(d/.35)**2); m=np.exp((b*w2).sum(0)/w2.sum(0)); sd=np.sqrt((((b-np.log(m))**2)*w2).sum(0)/w2.sum(0)).mean(1)
Y=m@np.array([.3,.55,.15]); conf=np.clip(ar/70,.25,1)*np.clip(1.25-sd,.3,1)
conf[h>22]*=.25   # 높은 건물은 비스듬히 찍혀 지붕 자리가 어긋남
ch=m/Y[:,None]; dk=np.clip((Y-.030)/.085,0,1); ch=1+(ch-1)*(1.30*conf[:,None]**.5*(.25+.75*dk[:,None])); lo=np.minimum(ch[:,0],ch[:,2]); ch[:,1]=np.maximum(ch[:,1],lo*.95+.0); Yp=.115; Y2=np.exp(np.log(Yp)+(np.log(np.clip(Y,.03,.6))-np.log(Yp))*(.55+.45*conf)); Y2=np.clip(Y2*1.35,.045,.62); c=np.clip(ch*Y2[:,None],.012,.8)
print("Y",np.percentile(Y2,[5,25,50,75,95]).round(3),"conf",np.percentile(conf,[5,25,50,75,95]).round(2))
# 색 무리: 0 회색·흰색 1 파랑 2 초록 3 붉은·주황 4 짙은 5 밝은
r,gg,bl=c.T; k=np.zeros(nb,int); mx=c.max(1); mn=c.min(1); sat=(mx-mn)/mx
k[(sat>.24)&(bl>=mx*.985)]=1; k[(sat>.20)&(gg>=mx*.985)&(k==0)]=2; k[(sat>.42)&(r>=mx*.985)&(k==0)]=3; k[(k==0)&(Y2<.085)]=4; k[(k==0)&(Y2>.30)]=5
print("무리",np.bincount(k,minlength=6)/nb)
v=np.clip(c**(1/2.2)*255+.5,0,255).astype(np.uint8); q=np.concatenate([v,np.clip(conf*255,0,255).astype(np.uint8)[:,None]],1); np.save("roofc.npy",v); np.save("roofk.npy",k)
v[h>22]=0; raw=v.T.tobytes(); gz=gzip.compress(raw,9); open("roof.txt","w").write(base64.b64encode(gz).decode()); print("bytes",len(raw),len(gz))
