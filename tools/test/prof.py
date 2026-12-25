import sys
from playwright.sync_api import sync_playwright
port,q,v=sys.argv[1:4]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/opt/pw-browsers/chromium",args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"]);pg=b.new_page(viewport={"width":683,"height":384});pg.set_default_timeout(90000);pg.goto(f"http://localhost:{port}/index.html?t=1&q={q}");pg.wait_for_function("document.title=='ready'")
    print(port,q,v,pg.evaluate("async()=>{NW.A.goTo("+v+""",0);NW.A.frame(.05,1);await NW.A.settle();NW.A.frame(.05,1);const A=NW.A,g=A.gl.getContext(),px=new Uint8Array(4),f=()=>{A.frame(.016);g.readPixels(0,0,1,1,g.RGBA,g.UNSIGNED_BYTE,px)};f();const T=(n)=>{f();const t=performance.now();for(let i=0;i<2;i++)f();return n+' '+Math.round((performance.now()-t)/2)};const o=[T('all')];
      const ks={ter:A.terrain?.mesh,tree:A.trees?.scene,bld:A.bld?.g,sky:A.sky};for(const k in ks){const m=ks[k];if(!m){o.push(k+' ?');continue}const p=m.parent;p.remove(m);o.push(T('-'+k));p.add(m)}return o}"""),flush=True)
    b.close()
