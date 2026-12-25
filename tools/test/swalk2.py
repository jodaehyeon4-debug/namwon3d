# 덕과초: 실제 걷기 단추로 길을 따라가며 막히는 곳이 있는지 본다
import sys,json
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/opt/pw-browsers/chromium",args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"]);pg=b.new_page(viewport={"width":320,"height":180});pg.set_default_timeout(100000)
    pg.on("pageerror",lambda e:print("E",str(e)[:400],flush=True));pg.goto("http://localhost:8102/index.html?t=1&q=low");pg.wait_for_function("document.title=='ready'")
    pg.evaluate("()=>{const g=NW.A.gl;g.render=()=>{};g.clear=()=>{};}")
    r=pg.evaluate("""async()=>{const DG=await import('./js/deokgwa.js'),CO=await import('./js/core.js');const A=NW.A,C=NW.C,A0=CO.SCH.a;
      const inv=(a,b)=>{let u=a,v=b;for(let i=0;i<20;i++){const [p,q]=DG.outer(u,v);u+=a-p;v+=b-q}return DG.place(u,v)};
      const R={ramp:[[-10,24],[-21.9,13.5],[-12,13.5],[-5.2,13.5],[-4.3,13.4],[-4.3,7.4],[-4.3,5.6],[-4.3,9],[-7.5,9],[-14,9.6],[-20,9.6],[-23,10.9],[-26.6,13.5],[-26,20]],
        stair:[[-2.3,18],[-2.3,10.6],[-2.3,5.6],[-4.3,5.4],[-4.3,2.6]],
        west:[[-4.3,9],[-9,8.5],[-22,9.6],[-30.6,10.2],[-33.2,7],[-33.2,-1.5]],
        slides:[[10,22],[9.6,11.95],[12.9,9.2],[14,7.6],[8,8.5],[3,10.6],[2.35,12.3],[5.5,14.8],[4,20]],
        east:[[42,-1.3],[37.4,-1.3],[32,-1.3]]};const out={};
      for(const k in R){NW.A.setMode('orbit');const [x0,z0]=inv(...R[k][0]);A.goTo(x0,z0,60,196,30,0);A.frame(.05,1);A.setMode('walk');C.gp.x=x0;C.gp.z=z0;const o=[];
        for(const [a,b] of R[k]){const [x,z]=inv(a,b);let n=0;while(Math.hypot(C.gp.x-x,C.gp.z-z)>.3&&n<400){C.gyaw=C.yaw=Math.atan2(x-C.gp.x,-(z-C.gp.z))*180/Math.PI;A.keys.KeyW=1;A.frame(.03,1);n++}A.keys.KeyW=0;o.push([a,b,+(C.gp.y-1.65-A0).toFixed(2),n<400?'':'막힘 '+DG.outer(...DG.local(C.gp.x,C.gp.z)).map(v=>v.toFixed(1))])}out[k]=o}return out}""")
    for k in r: print(k,*[f"({a},{b}) {y}{' '+s if s else ''}" for a,b,y,s in r[k]],sep='\n   ')
    b.close()
