from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/opt/pw-browsers/chromium",args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
    pg=b.new_page(viewport={"width":683,"height":384});pg.set_default_timeout(60000);pg.goto("http://localhost:8102/index.html?t=1&q=low");pg.wait_for_function("document.title=='ready'")
    for w,h in [(683,384),(844,390),(667,375),(390,844),(1366,768)]:
        pg.set_viewport_size({"width":w,"height":h});pg.wait_for_timeout(300)
        print(w,h,pg.evaluate("""()=>{const r=q=>[...document.querySelectorAll(q)].filter(e=>e.offsetParent).map(e=>[e.title||e.innerText,e.getBoundingClientRect()]);const a=r('.tr button,.br button,.rail button'),o=[];for(let i=0;i<a.length;i++)for(let j=0;j<i;j++){const p=a[i][1],q=a[j][1];if(Math.min(p.right,q.right)-Math.max(p.left,q.left)>1&&Math.min(p.bottom,q.bottom)-Math.max(p.top,q.top)>1)o.push(a[i][0]+' x '+a[j][0])}const f=a.filter(e=>e[1].top<0||e[1].bottom>innerHeight).map(e=>e[0]);return [o,f]}"""),flush=True)
        if h==390 or w==390: pg.screenshot(path=f"ph{w}.jpg",type="jpeg")
    b.close()
