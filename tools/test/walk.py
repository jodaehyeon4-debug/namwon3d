# 걷기: 시내 여러 곳에서 여러 방향으로 걸어 보며 건물 안으로 들어가는 때가 있는지 센다(그리기는 끈다)
import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/opt/pw-browsers/chromium",args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"]);pg=b.new_page(viewport={"width":320,"height":180});pg.set_default_timeout(100000)
    pg.on("pageerror",lambda e:print("E",str(e)[:400],flush=True));pg.goto("http://localhost:8102/index.html?t=1&q=low");pg.wait_for_function("document.title=='ready'")
    pg.evaluate("()=>{const g=NW.A.gl;g.render=()=>{};g.clear=()=>{};return import('./js/buildings.js').then(m=>{window.BM=m;return 0})}")
    pg.keyboard.down("w")
    r=pg.evaluate("""async()=>{const o=[];let bad=0,n=0,dist=0,stuck=0;for(const [x,z] of [[300,300],[900,-300],[-200,-100],[-700,1500],[2000,-9300],[-3300,-9400],[600,600],[1500,-1200]]){for(let a=0;a<360;a+=45){NW.A.goTo(x,z,300,a,30,0);NW.A.frame(.05);NW.A.setMode('walk');const C=NW.C,s=[C.gp.x,C.gp.z],in0=BM.inside(s[0],s[1],0);let L=0,px=s[0],pz=s[1];for(let i=0;i<120;i++){NW.A.frame(.05);n++;if(BM.inside(C.gp.x,C.gp.z,0)&&!in0)bad++;L+=Math.hypot(C.gp.x-px,C.gp.z-pz);px=C.gp.x;pz=C.gp.z}dist+=L;if(L<2)stuck++;if(in0)o.push([x,z,a,'start in'])}}return {steps:n,inside:bad,meters:Math.round(dist),stuck,o}}""")
    print(r);b.close()
