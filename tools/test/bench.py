import sys
from playwright.sync_api import sync_playwright
port,q=sys.argv[1:3]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/opt/pw-browsers/chromium",args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"]);pg=b.new_page(viewport={"width":683,"height":384});pg.set_default_timeout(90000);pg.goto(f"http://localhost:{port}/index.html?t=1&q={q}");pg.wait_for_function("document.title=='ready'")
    for v in ["-200,-100,200,205,12","900,2700,900,20,8","350,250,14000,205,32"]:
        print(port,q,v,pg.evaluate("async()=>{NW.A.goTo("+v+",0);NW.A.frame(.05,1);await NW.A.settle();NW.A.frame(.05,1);const g=NW.A.gl.getContext(),px=new Uint8Array(4),f=()=>{NW.A.frame(.016);g.readPixels(0,0,1,1,g.RGBA,g.UNSIGNED_BYTE,px)};f();f();const t=performance.now();for(let i=0;i<4;i++)f();const i=NW.A.gl.info.render;return [Math.round((performance.now()-t)/4),i.calls,i.triangles]}"),flush=True)
    b.close()
