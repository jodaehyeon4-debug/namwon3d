# 실제 그래픽 카드의 한도(셰이더 하나에 그림 16장)를 넘는 프로그램 찾기
import sys,json,os
from playwright.sync_api import sync_playwright
INIT="""(()=>{const P=WebGL2RenderingContext.prototype,L=P.linkProgram,A=P.attachShader,S=P.shaderSource;window.__pr=[];const src=new WeakMap(),at=new WeakMap();P.shaderSource=function(s,t){src.set(s,t);return S.call(this,s,t)};P.attachShader=function(p,s){(at.get(p)||at.set(p,[]).get(p)).push(s);return A.call(this,p,s)};
P.linkProgram=function(p){L.call(this,p);window.__pr.push([this,p,(at.get(p)||[]).map(s=>src.get(s)||'')])};})()"""
Q=sys.argv[1] if len(sys.argv)>1 else "high"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/opt/pw-browsers/chromium",args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"]);pg=b.new_page(viewport={"width":480,"height":270});pg.set_default_timeout(100000);pg.add_init_script(INIT)
    pg.on("console",lambda m:m.type in("error","warning") and "stall" not in m.text and "404" not in m.text and print("C",m.text[:400],flush=True))
    pg.goto(f"http://localhost:8102/index.html?t=1&q={Q}");pg.wait_for_function("document.title=='ready'")
    pg.evaluate("async()=>{const at=(x,z,d,a,e)=>NW.A.goTo(x,z,d,a,e,0);at(150,700,160,205,12);NW.A.frame(.05,1);await NW.A.settle();NW.A.frame(.3,1);NW.A.frame(.3,1)}")
    r=pg.evaluate("""()=>{const o=[];for(const [g,p,ss] of window.__pr){if(!g.isProgram(p))continue;const n=g.getProgramParameter(p,g.ACTIVE_UNIFORMS),S=[];for(let i=0;i<n;i++){const u=g.getActiveUniform(p,i);if([g.SAMPLER_2D,g.SAMPLER_3D,g.SAMPLER_CUBE,g.SAMPLER_2D_ARRAY,g.INT_SAMPLER_2D,g.UNSIGNED_INT_SAMPLER_2D,g.SAMPLER_2D_SHADOW,g.UNSIGNED_INT_SAMPLER_2D_ARRAY].includes(u.type))S.push(u.name+(u.size>1?'x'+u.size:''))}
      const m=(ss[1]||'').match(/void main\\(\\)\\s*\\{[^;]{0,80}/);o.push([g.getProgramParameter(p,g.LINK_STATUS),S.length,n,S.join(' '),(ss[1]||'').slice(-160,-60).replace(/\\n/g,' ')])}return [o,g0()];function g0(){const g=window.__pr[0][0];return [g.getParameter(g.MAX_TEXTURE_IMAGE_UNITS),g.getParameter(g.MAX_VERTEX_TEXTURE_IMAGE_UNITS)]}}""")
    print("limits here",r[1]); 
    for x in sorted(r[0],key=lambda x:-x[1]): print("OVER" if x[1]>16 else "ok  ",x[1],"link",x[0],x[3] if x[1]>9 else "",'|',x[4][:70] if x[1]>9 else "")
    b.close()
