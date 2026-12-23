import numpy as np,gzip,base64
D=np.frombuffer(gzip.decompress(base64.b64decode(open('/home/user/nw/data/flow.txt').read())),np.uint8).reshape(2048,2048)
H=np.load('raw/H.npy');s=H.shape[0]//2048
A=np.fromfile('raw/acc.f32',np.float32).reshape(2048,2048)*(52.8/2048)**2
dx=[1,1,0,-1,-1,-1,0,1];dz=[0,1,1,1,0,-1,-1,-1]
for n,x,z in [('silsang',23378,-600),('unbong',14300,-3300),('banya N',17393,9500),('namwon',300,900),('deokgwa',-2190,-11530)]:
  i=int((x+20440)/25.78);j=int((z+29920)/25.78);k=0;out=[]
  while D[j,i]!=255 and k<9000:
    if k%150==0: out.append((round(-20440+i*25.78),round(-29920+j*25.78),round(float(H[j*s,i*s])),round(float(A[j,i]))))
    d=D[j,i];i+=dx[d];j+=dz[d];k+=1
  print(n,k,out,(-20440+i*25.78,-29920+j*25.78,round(float(A[j,i]))))
