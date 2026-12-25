import numpy as np,json,sys
from PIL import Image,ImageDraw
P=np.load(sys.argv[1]); a,b=int(sys.argv[3]),int(sys.argv[4]); C=int(sys.argv[5]) if len(sys.argv)>5 else 11; s=int(sys.argv[6]) if len(sys.argv)>6 else 130
Q=P[a:b]; r=(len(Q)+C-1)//C; o=Image.new('RGB',(C*(s+3),r*(s+3)),'#000'); d=ImageDraw.Draw(o)
for i,p in enumerate(Q):
    if p.max()<=0: continue
    lo,hi=np.percentile(p,2),np.percentile(p,98.5); v=(np.clip((p-lo)/(hi-lo),0,1)**(1/1.5)*255).astype(np.uint8); x,y=(i%C)*(s+3),(i//C)*(s+3); o.paste(Image.fromarray(v).resize((s,s),Image.BICUBIC),(x,y)); d.rectangle([x,y,x+24,y+11],fill='#000'); d.text((x+2,y),str(a+i),fill='#ff0')
o.save(sys.argv[2],quality=90)
