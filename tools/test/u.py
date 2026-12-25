# 화면 시험: u.py 이름 '코드' ...  코드가 끝난 뒤 프레임을 그리고 화면 전체를 찍는다
import sys,time,os
from playwright.sync_api import sync_playwright
W_,H_=map(int,os.environ.get("SZ","1366x768").split("x")); seen=set()
def cons(m):
    k=m.text[:900]
    if 'GPU stall' in k or k in seen or len(seen)>6 or '404' in k: return
    seen.add(k); print('C',k,flush=True)
J=sys.argv[1:]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/opt/pw-browsers/chromium",args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
    c=b.new_context(viewport={"width":W_,"height":H_},has_touch=W_<800); pg=c.new_page(); pg.set_default_timeout(100000)
    pg.on("console",cons); pg.on("pageerror",lambda e:print("E",str(e)[:900],flush=True)); t=time.time()
    cw=os.environ.get("CW","1024")
    if cw!="0": pg.route("**/js/sky.js",lambda r:r.fulfill(body=open("/home/user/nw/js/sky.js").read().replace("q.id === 'high' ? 3584 : q.id === 'mid' ? 2560 : 1280",cw),content_type="text/javascript"))  # 시험할 때만 구름을 성기게 그려 빨리 찍는다(CW=0이면 그대로)
    pg.goto("http://localhost:8102/index.html?t=1&q="+os.environ.get("Q","mid"))
    try: pg.wait_for_function("document.title=='ready'")
    except Exception: print("not ready", pg.inner_text("body")[:300]); b.close(); sys.exit(1)
    print("load",round(time.time()-t,1),flush=True)
    pg.evaluate("window.step=async(n=1,dt=.05,full=1)=>{for(let i=0;i<n;i++){NW.A.frame(dt,full&&i==n-1);}await NW.A.settle();NW.A.frame(.3,1);NW.A.frame(.3,1)};window.tap=(s)=>{const e=typeof s=='string'?[...document.querySelectorAll('button,summary')].find(b=>b.offsetParent&&b.textContent.includes(s)):s;if(!e)throw Error('no '+s);e.click()};window.at=(x,z,d,a=205,e=30)=>NW.A.goTo(x,z,d,a,e,0);window.pl=(id,s)=>{const p=NW.PLACES.find(q=>q.id==id);at(p.x,p.z,s||p.v[2],p.v[0],p.v[1]);return p};0")
    for i in range(0,len(J),2):
        t=time.time()
        try: r=pg.evaluate("async()=>{"+J[i+1]+"}")
        except Exception as e: print("ERR",J[i],str(e)[:500],flush=True); continue
        pg.screenshot(path=J[i],type="jpeg",quality=85); print(J[i],str(r)[:1500],round(time.time()-t,1),flush=True)
    b.close()
