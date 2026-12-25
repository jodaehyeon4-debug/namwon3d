# 차가 로터리를 어떻게 도는지: 그리지 않고 차 셈만 돌려 자취를 그림으로 남긴다
import sys,json,time
from playwright.sync_api import sync_playwright
from PIL import Image,ImageDraw
X,Z,H,out=float(sys.argv[1]),float(sys.argv[2]),float(sys.argv[3]),sys.argv[4]; T=int(sys.argv[5]) if len(sys.argv)>5 else 90
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/opt/pw-browsers/chromium",args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
    pg=b.new_page(viewport={"width":480,"height":300}); pg.set_default_timeout(100000); pg.on("pageerror",lambda e:print("E",str(e)[:600]))
    pg.goto("http://localhost:8102/index.html?t=1&q=low"); pg.wait_for_function("document.title=='ready'")
    res=pg.evaluate("""([X,Z,H,T])=>{const L=NW.A.life,out=[],near=[];let ov=0,n=0,stop=0,tot=0,ms=0;L.n=Math.min(L.n,200);const t0=performance.now();for(let i=0;i<T*30;i++){L.update(1/30,X,Z,60);if(i%3)continue;const row=[];L.c.forEach((c,k)=>{if(!c||c.off)return;if(Math.abs(c.x-X)<H&&Math.abs(c.z-Z)<H){row.push([k,+c.x.toFixed(2),+c.z.toFixed(2),+Math.atan2(c.hz,c.hx).toFixed(3),c.p?1:0,+c.u.toFixed(2)]);tot++;if(c.u<.4)stop++;}});out.push(row);for(let a=0;a<row.length;a++)for(let b=a+1;b<row.length;b++){n++;if(Math.hypot(row[a][1]-row[b][1],row[a][2]-row[b][2])<2.2)ov++;}}
      return {out,ov,n,stop,tot,ms:(performance.now()-t0)/(T*30)}}""",[X,Z,H,T]); b.close()
S=900; im=Image.new("RGB",(S,S),(40,42,46)); d=ImageDraw.Draw(im); K=S/(2*H); f=lambda x,z:((x-X)*K+S/2,(z-Z)*K+S/2)
R=json.load(open('/home/user/nw/data/rings.json'))['rings']
for q in R:
    if abs(q['x']-X)>H+40 or abs(q['z']-Z)>H+40 or q.get('loop'): continue
    for A in q['A']: d.polygon([f(q['x']+A[i]/100,q['z']+A[i+1]/100) for i in range(0,len(A),2)],fill=(75,77,82))
    r=q['r']-q['w']/2; a=f(q['x']-r,q['z']-r); c=f(q['x']+r,q['z']+r); d.ellipse([*a,*c],fill=(60,95,50))
    for A in q['I']: d.polygon([f(q['x']+A[i]/100,q['z']+A[i+1]/100) for i in range(0,len(A),2)],fill=(60,95,50))
import colorsys
last={}
for row in res['out']:
    seen={}
    for k,x,z,h,p_,u in row:
        c=tuple(int(v*255) for v in colorsys.hsv_to_rgb((k*.381)%1,.75,1)); 
        if k in last and abs(last[k][0]-x)<4 and abs(last[k][1]-z)<4: d.line([f(*last[k]),f(x,z)],fill=c,width=2)
        if u<.4: q=f(x,z); d.ellipse([q[0]-2,q[1]-2,q[0]+2,q[1]+2],fill=(255,60,60))
        seen[k]=(x,z)
    last=seen
import math
for k,x,z,h,p_,u in res['out'][-1]:
    c=[(2.3,.9),(2.3,-.9),(-2.3,-.9),(-2.3,.9)]; d.polygon([f(x+math.cos(h)*a-math.sin(h)*b_,z+math.sin(h)*a+math.cos(h)*b_) for a,b_ in c],fill=(255,255,255))
im.save(out); print('겹침',res['ov'],'/',res['n'],'멈춤',res['stop'],'/',res['tot'],'한 번에 %.2f ms'%res['ms'])
