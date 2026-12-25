# 나무 모형 만드는 데 걸리는 시간과, 학교를 가까이서 볼 때 그리는 양
import sys
from playwright.sync_api import sync_playwright
port,q=sys.argv[1:3]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/opt/pw-browsers/chromium",args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"]);pg=b.new_page(viewport={"width":683,"height":384});pg.set_default_timeout(100000)
    pg.on("pageerror",lambda e:print("E",str(e)[:300],flush=True))
    pg.goto(f"http://localhost:{port}/index.html?t=1&q={q}");pg.wait_for_function("document.title=='ready'")
    if port=='8102': print(q,pg.evaluate("""async()=>{const O=await import('./js/oldtree.js');const f={low:.4,mid:.8,high:1}['"""+q+"""'],n={low:420,mid:1100,high:1900}['"""+q+"""'],r={};for(const k of ['zelkova','cherry','upright','pine']){const t=performance.now();const o=O.oldTree(k,n*(k=='zelkova'||k=='pine'?2:1),f);r[k]=[Math.round(performance.now()-t),o.I.length/3]}return JSON.stringify(r)}"""),flush=True)
    print(port,q,pg.evaluate("""async()=>{const out=[];for(const s of ['summer','winter']){await NW.A.setSeason(s,1);NW.A.goTo(-2190,-11530,60,196,8,0);for(let i=0;i<3;i++)NW.A.frame(.05,1);await NW.A.settle();const gl=NW.A.gl,c=gl.getContext(),px=new Uint8Array(4);const T=[];for(let i=0;i<4;i++){const t=performance.now();NW.A.frame(.05);c.readPixels(0,0,1,1,c.RGBA,c.UNSIGNED_BYTE,px);T.push(performance.now()-t)}T.sort((a,b)=>a-b);gl.info.autoReset=false;gl.info.reset();NW.A.frame(.05);out.push([s,Math.round(T[1]),gl.info.render.calls,gl.info.render.triangles]);gl.info.autoReset=true}return JSON.stringify(out)}"""),flush=True)
    b.close()
