import sys
from playwright.sync_api import sync_playwright
q=sys.argv[1]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/opt/pw-browsers/chromium",args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"]);pg=b.new_page(viewport={"width":600,"height":400});pg.on("console",lambda m:m.type in("error","warning") and "stall" not in m.text and print(m.text[:300]))
    pg.goto("http://localhost:8102/index.html"+q);pg.wait_for_selector("#load",state="detached",timeout=60000);pg.add_style_tag(content=".rail,.tr,.br,.tip{display:none!important}")
    for i in range(3):
        pg.wait_for_timeout([5500,8000,14000][i]);pg.screenshot(path=f"sk{len(q)}_{i}.jpg",type="jpeg");print(q,i,pg.evaluate("[NW.S.ft|0,NW.A.gl.domElement.width,NW.S.recloud]"),flush=True)
    b.close()
