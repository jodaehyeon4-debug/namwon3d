# 실제 그래픽 카드처럼 그림 16장 한도를 걸고 열어 본다: lim.py 주소 그림.jpg [화질]
import sys,os
LIM=os.environ.get('LIMIT','16')
from playwright.sync_api import sync_playwright
INIT="""(()=>{const P=WebGL2RenderingContext.prototype,L=P.linkProgram,A=P.attachShader,at=new WeakMap();P.attachShader=function(p,s){(at.get(p)||at.set(p,[]).get(p)).push(s);return A.call(this,p,s)};
P.linkProgram=function(p){L.call(this,p);let c=0;const g=this;if(g.getProgramParameter(p,g.LINK_STATUS)){const n=g.getProgramParameter(p,g.ACTIVE_UNIFORMS);for(let i=0;i<n;i++){const u=g.getActiveUniform(p,i);if([35678,35679,35680,36289,36298,36306,35682,36303].includes(u.type))c+=u.size}}window.__mx=Math.max(window.__mx||0,c);if(c>__LIM__){console.warn('LIMIT '+c+' textures');const s=at.get(p)[1];this.detachShader(p,s);L.call(this,p)}}})()""".replace("__LIM__",LIM)
u,o=sys.argv[1:3];q=sys.argv[3] if len(sys.argv)>3 else "mid"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/opt/pw-browsers/chromium",args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"]);pg=b.new_page(viewport={"width":int(os.environ.get("W","960")),"height":int(os.environ.get("H","460"))});pg.set_default_timeout(90000);pg.add_init_script(INIT);n=[0]
    def c(m):
        if m.type in("error","warning") and "stall" not in m.text and "404" not in m.text and n[0]<5: n[0]+=1;print("C",m.text[:260].replace("\n"," "),flush=True)
    pg.on("console",c);pg.goto(f"{u}?t=1&q={q}");pg.wait_for_function("document.title=='ready'")
    pg.evaluate("async()=>{NW.A.goTo(900,2700,900,20,50,0);NW.A.frame(.05,1);await NW.A.settle();NW.A.frame(.3,1);NW.A.frame(.3,1)}");
    if os.environ.get("TOUR"):
        for i,c2 in enumerate(["NW.A.setSeason('spring',1);NW.A.goTo(-2193,-11530,70,196,20,0)","NW.A.setHour(21);NW.A.goTo(-576,474,60,205,25,0)","NW.A.setHour(11);NW.A.setMode('orbit');NW.A.goTo(142,726,90,200,15,0);NW.A.frame(.05,1);NW.A.setMode('walk')","NW.A.setMode('orbit');NW.A.goTo(-4480,3096,50,200,25,0);NW.A.setWeather('snow')","NW.A.setWeather('rain');NW.A.goTo(15000,-2000,6000,200,30,0)","NW.A.setWeather('clear');NW.T.setTheme('forest')"]):
            try: pg.evaluate("async()=>{"+c2+";NW.A.frame(.05,1);await NW.A.settle();NW.A.frame(.3,1)}")
            except Exception as e: print("ERR",i,str(e)[:300])
            print(i,pg.evaluate("window.__mx"),flush=True)
    pg.screenshot(path=o,type="jpeg");print(o,"max textures",pg.evaluate("window.__mx"));b.close()
