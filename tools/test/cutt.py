# 시설을 옮길 때 옛 모형을 걷는 데 드는 시간을 잰다
import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/opt/pw-browsers/chromium",args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"]); pg=b.new_page(viewport={"width":320,"height":180}); pg.set_default_timeout(100000)
    pg.on("pageerror",lambda e:print("E",str(e)[:400],flush=True)); pg.goto("http://localhost:8102/index.html?t=1&q=low"); pg.wait_for_function("document.title=='ready'")
    for x,z,k in [(142,726,'apt'),(-2193,-11535,'school'),(-576,474,'apt'),(-700,1500,'dc')]:
        print(k,x,z,pg.evaluate(f"""async()=>{{const m=await import('./js/cut.js'),bs=await import('./js/buildings.js');const o=[];let t=performance.now();const P=NW.T.place('{k}',{x},{z},{{r:0}});o.push('place '+(performance.now()-t|0));for(let i=0;i<4;i++){{t=performance.now();NW.T.change(P,{{r:P.r+.4,x:P.x+3}});o.push('chg '+(performance.now()-t|0))}}
          const C=(P,X,Z,m)=>{{const a=X-P.x,b=Z-P.z,c=Math.cos(P.r),s=Math.sin(P.r);return Math.abs(c*a-s*b)<90+m&&Math.abs(s*a+c*b)<70+m}};for(let i=0;i<3;i++){{t=performance.now();m.cutOut((a,b,c)=>C(P,a,b,c),[[P.x,P.z,114]],bs.solid);o.push('cut '+(performance.now()-t).toFixed(1))}}t=performance.now();NW.T.remove(P);o.push('rm '+(performance.now()-t|0));return o.join(' ')}}"""),flush=True)
    b.close()
