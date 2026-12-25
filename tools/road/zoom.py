import numpy as np,json,sys,math; sys.path.insert(0,'/home/user/w/dg')
from PIL import Image,ImageDraw
from rd import roads
P=np.load('patch.npy'); C=json.load(open('cand.json')); K=[q for q in json.load(open('/tmp/rings.json')) if q['c']>.98]; R=roads(); ids=list(map(int,sys.argv[2].split(','))); s=230; col=6
o=Image.new('RGB',(col*(s+3),((len(ids)+col-1)//col)*(s+3)),'#000'); d=ImageDraw.Draw(o)
for n,i in enumerate(ids):
    p=P[i]; x,z,ks,nm=C[i]; lo,hi=np.percentile(p,2),np.percentile(p,98.5); v=(np.clip((p-lo)/(hi-lo),0,1)**(1/1.5)*255).astype(np.uint8); im=Image.fromarray(v).resize((s,s),Image.BICUBIC); e=ImageDraw.Draw(im); S=s/120
    if len(sys.argv)>3:
        for r in R:
            if r['k']>5: continue
            q=r['P']
            if abs(q[:,0]-x).min()>80 or abs(q[:,1]-z).min()>80: continue
            e.line([(s/2+(a[0]-x)*S,s/2+(a[1]-z)*S) for a in q],fill=(255,40,40),width=1)
    X,Y=(n%col)*(s+3),(n//col)*(s+3); o.paste(im,(X,Y)); d.rectangle([X,Y,X+30,Y+12],fill='#000'); d.text((X+2,Y),str(i),fill='#ff0'); k=min(K,key=lambda q:math.hypot(q['x']-x,q['z']-z)); print(i,round(x,1),round(z,1),ks,nm,'known %.0fm'%math.hypot(k['x']-x,k['z']-z))
o.save(sys.argv[1],quality=92)
