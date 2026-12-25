# 한 자리의 해마다 모습: years.py 그림 x,z …
import sys; pts=[tuple(map(float,s.split(','))) for s in sys.argv[2:]]; out=sys.argv[1]
import os
src=open('/home/user/w/rot/chk.py').read().split('if __name__')[0]; exec(src)
YR=[('2017','2018'),('2019','2020'),('2021','2022'),('2023','2024'),('2025','2025'),('2026','2026')]; o=Image.new('RGB',(len(YR)*243,len(pts)*243)); d=ImageDraw.Draw(o)
for r,(x,z) in enumerate(pts):
    A=[]
    for a,b in YR:
        try: p,k=patch([q for q in N if a<=q[3:7]<=b],x+4,z-6.5); A.append((p,k))
        except Exception as e: A.append((None,0))
    allp=np.concatenate([p.reshape(-1,3) for p,k in A if p is not None]); lo,hi=np.percentile(allp,1.5),np.percentile(allp,98.8)
    for c,(p,k) in enumerate(A):
        if p is None: continue
        o.paste(img(p,lo,hi).resize((240,240)),(c*243,r*243)); d.rectangle([c*243,r*243,c*243+66,r*243+12],fill='#000'); d.text((c*243+2,r*243),'%s-%s n%d'%(YR[c][0][2:],YR[c][1][2:],k),fill='#ff0'); 
        d.point((c*243+120,r*243+120),fill='#f00')
o.save(out)
