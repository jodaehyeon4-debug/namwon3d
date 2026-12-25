# 짓기 실험: 돌리기·옮기기·지우기 뒤에 전에 있던 것이 남는지 화면을 견주어 본다
import sys,io,numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
port=sys.argv[1]; kinds=sys.argv[2].split(','); X,Z=map(float,(sys.argv[3] if len(sys.argv)>3 else "-700,1500").split(','))
def img(pg): return np.asarray(Image.open(io.BytesIO(pg.screenshot(type="png"))).convert("RGB")).astype(int)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/opt/pw-browsers/chromium",args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"]); pg=b.new_page(viewport={"width":480,"height":264}); pg.set_default_timeout(100000)
    pg.on("pageerror",lambda e:print("E",str(e)[:400],flush=True)); pg.goto(f"http://localhost:{port}/index.html?t=1&q=low"); pg.wait_for_function("document.title=='ready'")
    pg.add_style_tag(content="#ui,#lab{display:none!important}")
    pg.evaluate("""()=>{window.fr=async()=>{NW.A.U.uTime.value=5;NW.A.U.uWind.value.set(0,0,0);NW.A.frame(0,1);await NW.A.settle();NW.A.frame(0,1)}}""")
    pg.evaluate(f"async()=>{{NW.A.goTo({X},{Z},620,205,30,0);NW.A.frame(.3,1);await fr();await fr()}}"); base=img(pg); pg.evaluate("fr()"); print("noise",(abs(img(pg)-base).max(2)>12).sum())
    for k in kinds:
        n=lambda:pg.evaluate("()=>{let n=0,t=0;NW.A.scene.traverse(o=>{n++});return [n,NW.A.trees.scene.children.filter(o=>o.visible).length]}")
        n0=n(); pg.evaluate(f"async()=>{{window.P=NW.T.place('{k}',{X},{Z},{{r:0}});await fr()}}"); pg.evaluate("async()=>{for(let i=0;i<4;i++){NW.T.change(P,{r:P.r+Math.PI/6});NW.A.frame(0)}await fr()}"); a=img(pg); n1=n()
        pg.evaluate("async()=>{NW.T.remove(P);await fr()}"); c=img(pg); n2=n(); d=(abs(c-base).max(2)>12)
        pg.evaluate(f"async()=>{{window.P=NW.T.place('{k}',{X},{Z},{{r:Math.PI*2/3}});await fr()}}"); e=img(pg); pg.evaluate("async()=>{NW.T.remove(P);await fr()}"); f=(abs(e-a).max(2)>12)
        print(k,"지운 뒤 남은 화소",int(d.sum()),"| 네 번 돌린 것과 바로 놓은 것의 차이",int(f.sum()),"| 물체 수",n0,n1,n2,flush=True)
        Image.fromarray(np.concatenate([base,a,c,e]).astype(np.uint8)).save(f"/home/user/w/turn_{k}_{port}.png")
    b.close()
