import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/opt/pw-browsers/chromium",args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"]); pg=b.new_page(viewport={"width":320,"height":180}); pg.set_default_timeout(100000)
    pg.on("pageerror",lambda e:print("E",str(e)[:400],flush=True)); pg.on("requestfailed",lambda r:print("F",r.url,flush=True)); pg.on("response",lambda r:r.status>=400 and print(r.status,r.url,flush=True)); pg.goto("http://localhost:8102/index.html?t=1&q="+sys.argv[1]); pg.wait_for_function("document.title=='ready'")
    print(pg.evaluate("""async()=>{const A=NW.A,o=[];A.goTo(-2193,-11530,60,196,14,0);A.frame(.05);await A.settle();A.frame(.05);window.T0=performance.now();window.OK=0;A.setSeason('autumn').then(()=>window.OK=performance.now()-T0);return [A.dec.gr.tiles.size,A.dec.gr.busy]}"""),flush=True)
    for i in range(12):
        pg.wait_for_timeout(2500); r=pg.evaluate("[OK|0,performance.now()-T0|0,NW.A.S.season,NW.A.dec.gr.load]"); print(r,flush=True)
        if r[0]: break
    print(pg.evaluate("()=>{const t=performance.now();for(let i=0;i<14;i++)NW.A.frame(.15);return [performance.now()-t|0,NW.A.U.uSeason.value,NW.A.U.uColM.value]}")); b.close()
