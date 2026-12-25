# 덕과초: 운동장에서 출발해 걸어서 닿는 곳을 0.3m 간격으로 넓혀 가며 바닥 높이를 그림으로 남긴다
import json,sys
from playwright.sync_api import sync_playwright
from PIL import Image,ImageDraw
import numpy as np
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/opt/pw-browsers/chromium",args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"]);pg=b.new_page(viewport={"width":320,"height":180});pg.set_default_timeout(100000)
    pg.on("pageerror",lambda e:print("E",str(e)[:400],flush=True));pg.goto("http://localhost:8102/index.html?t=1&q=low");pg.wait_for_function("document.title=='ready'")
    r=pg.evaluate("""async()=>{const BM=await import('./js/buildings.js'),DG=await import('./js/deokgwa.js'),CO=await import('./js/core.js'),ter=CO.ter,A0=CO.SCH.a;const st=.3,U0=-72,V0=-52,W=440,H=400,F=(x,z)=>BM.solid.floor?.(x,z)??ter.at(x,z),onF=(x,z)=>BM.solid.floor?.(x,z)!==null;const h=new Float32Array(W*H).fill(-99),q=[];const s=[Math.round((3-U0)/st),Math.round((31-V0)/st)];const P=(i,j)=>DG.place(U0+i*st,V0+j*st);const k0=s[1]*W+s[0];h[k0]=F(...P(...s))-A0;q.push(s);let steps=0;while(q.length){const [i,j]=q.shift();const [x,z]=P(i,j),y=F(x,z);for(const [a,b] of [[1,0],[-1,0],[0,1],[0,-1]]){const I=i+a,J=j+b;if(I<0||J<0||I>=W||J>=H)continue;const k=J*W+I;if(h[k]>-90)continue;const [X,Z]=P(I,J);if(BM.inside(X,Z))continue;const Y=F(X,Z);if((onF(x,z)||onF(X,Z))&&(Y-y>.5||Y-y<-.6))continue;h[k]=Y-A0;q.push([I,J]);steps++;}}
      // 막힘을 헤아린다
      return {h:Array.from(h).map(v=>+v.toFixed(2)),W,H,U0,V0,st,steps}}""");
    # 걷기 시작 자리들
    s=pg.evaluate("""async()=>{const o=[];for(const id of ['gh','deokgwa','tomb','silsang','manbok','station','hall','seodo','theme']){const p=NW.PLACES.find(q=>q.id===id);NW.A.setMode('orbit');NW.A.goTo(p.x,p.z,p.v[2],p.v[0],p.v[1],0);NW.A.frame(.05,1);NW.A.setMode('walk');NW.A.frame(.3,1);const BM=await import('./js/buildings.js');const C=NW.C;o.push([id,+C.p.x.toFixed(1),+C.p.z.toFixed(1),Math.round(C.yaw),BM.inside(C.p.x,C.p.z,0)])}return o}""")
    print(s); b.close()
h=np.array(r['h']).reshape(r['H'],r['W']); print('닿은 칸',r['steps'],'데크 칸',int(((h>.6)&(h<2)).sum()),'높이 범위',h[h>-90].min(),h[h>-90].max())
v=np.clip((h+.6)/2.4,0,1); im=np.zeros((*h.shape,3),np.uint8); im[...,0]=np.where(h>-90,60+195*v,30); im[...,1]=np.where(h>-90,90+120*(1-abs(v-.5)*2),30); im[...,2]=np.where(h>-90,220-200*v,34)
Image.fromarray(im).resize((r['W']*3,r['H']*3),0).save(sys.argv[1])
