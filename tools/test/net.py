import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/opt/pw-browsers/chromium",args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"]);pg=b.new_page(viewport={"width":320,"height":180});T=[]
    pg.on("response",lambda x:T.append((int(x.headers.get('content-length',0)),x.url.split('/',3)[3])))
    pg.goto(f"http://localhost:{sys.argv[1]}/index.html?t=1&q=low"); pg.wait_for_function("document.title=='ready'",timeout=60000); print(sys.argv[1],round(sum(t[0] for t in T)/1e6,1)); print([(round(a/1e6,2),u) for a,u in sorted(T,reverse=True)[:24]]); b.close()
