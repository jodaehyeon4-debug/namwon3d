# 겹친 시설 둘을 돌리고 지웠을 때, 처음부터 그렇게 놓은 것과 같은가
import sys,io,numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
port=sys.argv[1]; X,Z=map(float,(sys.argv[2] if len(sys.argv)>2 else "-1000,900").split(','))
def img(pg): return np.asarray(Image.open(io.BytesIO(pg.screenshot(type="png"))).convert("RGB")).astype(int)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/opt/pw-browsers/chromium",args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"]); pg=b.new_page(viewport={"width":640,"height":352}); pg.set_default_timeout(100000)
    pg.on("pageerror",lambda e:print("E",str(e)[:400],flush=True)); pg.goto(f"http://localhost:{port}/index.html?t=1&q=low"); pg.wait_for_function("document.title=='ready'"); pg.add_style_tag(content="#ui,#lab{display:none!important}")
    pg.evaluate("()=>{window.fr=async()=>{NW.A.U.uTime.value=5;NW.A.U.uWind.value.set(0,0,0);NW.A.frame(0,1);await NW.A.settle();NW.A.frame(0,1)}}")
    pg.evaluate(f"async()=>{{NW.A.goTo({X},{Z},460,205,42,0);NW.A.frame(.3,1);await fr();await fr()}}"); base=img(pg)
    pg.evaluate(f"async()=>{{const T=NW.T;window.a=T.place('school',{X},{Z},{{r:0}});window.b=T.place('factory',{X}+90,{Z}+30,{{r:.3}});T.change(a,{{r:1.2}});T.change(b,{{r:1.0}});T.change(a,{{r:.6}});await fr()}}"); m1=img(pg)
    pg.evaluate("async()=>{NW.T.remove(a);await fr()}"); m2=img(pg); pg.evaluate("async()=>{NW.T.remove(b);await fr()}"); end=img(pg)
    pg.evaluate(f"async()=>{{window.b=NW.T.place('factory',{X}+90,{Z}+30,{{r:1.0}});await fr()}}"); only=img(pg)
    print("둘 다 지운 뒤 남은 화소",int((abs(end-base).max(2)>12).sum()),"| 하나만 지운 것과 하나만 지은 것의 차이",int((abs(only-m2).max(2)>12).sum()))
    Image.fromarray(np.concatenate([np.concatenate([base,m1],1),np.concatenate([m2,only],1)]).astype(np.uint8)).save(f"/home/user/w/turn2_{port}.png"); b.close()
