import sys; exec(open('/home/user/w/rot/mkrot.py').read().split('if __name__')[0])
from PIL import Image,ImageDraw
ids=[tuple(map(float,a.split(','))) for a in sys.argv[2:]]; s=int(__import__("os").environ.get("SZ","560")); hw=36; col=int(__import__("os").environ.get("COL","4"))
def draw(q):
    g=q['g']; C=g['C']; im=Image.new('RGB',(s*2,s*2),(120,135,90)); d=ImageDraw.Draw(im); K=s*2/(2*hw); f=lambda p:((p[0]-C[0])*K+s,(p[1]-C[1])*K+s)
    for S_ in S:
        P=np.array(S_['P']); 
        if abs(P[:,0]-C[0]).min()>hw+20 or abs(P[:,1]-C[1]).min()>hw+20 or S_['id'] in q['ids']: continue
        d.line([f(p) for p in P],fill=(95,95,98),width=int(width(S_)*K),joint='curve')
        if not S_['f']&4: d.line([f(p) for p in P],fill=(200,150,40),width=3)
    for l in g['rim']: d.line([f(p) for p in l.coords],fill=(170,160,150),width=int(4.4*K))
    for p in polys(g['A']): d.polygon([f(c) for c in p.exterior.coords],fill=(70,70,73)); [d.polygon([f(c) for c in h.coords],fill=(120,135,90)) for h in p.interiors]
    R1=g['Ri']; d.ellipse([f((C[0]-R1,C[1]-R1)),f((C[0]+R1,C[1]+R1))],fill=(150,90,70)); R2=R1-1.6; d.ellipse([f((C[0]-R2,C[1]-R2)),f((C[0]+R2,C[1]+R2))],fill=(90,140,60))
    for x,z,dx,dz,h in g['zs']:
        n=int(2*h/.9)
        for i in range(n):
            t=-h+(i+.25)*.9; a=[(x+dx*u-dz*(t+v),z+dz*u+dx*(t+v)) for u,v in((-2,0),(2,0),(2,.45),(-2,.45))]; d.polygon([f(p) for p in a],fill=(230,230,230))
    for p in g['isl']: d.polygon([f(c) for c in p.exterior.coords],fill=(110,160,80),outline=(210,210,205))
    for l in lines(g['edge']): d.line([f(p) for p in l.coords],fill=(235,235,235),width=3)
    for l in g['yel']: d.line([f(p) for p in l.coords],fill=(240,180,30),width=3)
    for l in g['yl']: d.line([f(p) for p in l.coords],fill=(255,255,255),width=8)
    for x,z,a in g['sg']: u=f((x,z)); d.ellipse([u[0]-7,u[1]-7,u[0]+7,u[1]+7],fill=(40,80,220)); d.line([u,(u[0]+20*math.cos(a),u[1]+20*math.sin(a))],fill=(40,80,220),width=3)
    for x,z,a in g['lamp']: u=f((x,z)); d.ellipse([u[0]-6,u[1]-6,u[0]+6,u[1]+6],fill=(255,220,60))
    for x,z,a in g['tri']: u=f((x,z)); d.line([u,(u[0]+30*math.cos(a),u[1]+30*math.sin(a))],fill=(255,80,200),width=5)
    d.text((8,8),'%d,%d %s r%.1f w%.1f t%d'%(C[0],C[1],q['n'],q['r'],q['w'],town(*C,110)),fill='#fff'); return im.resize((s,s),Image.LANCZOS)
sel=[min((q for q in rings if 'g' in q),key=lambda q:hyp((q['x'],q['z']),p)) for p in ids]; o=Image.new('RGB',(col*s,((len(sel)+col-1)//col)*s))
for i,q in enumerate(sel): o.paste(draw(q),((i%col)*s,(i//col)*s))
o.save(sys.argv[1],quality=88)
