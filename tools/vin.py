import json
from playwright.sync_api import sync_playwright
JS=r"""async()=>{
 const b=await import('./js/buildings.js'),c=await import('./js/core.js'),d=await import('./js/decal.js');const {ter,W}=c;
 const px=async n=>{const i=await c.image(n),k=new OffscreenCanvas(i.width,i.height),x=k.getContext('2d');x.drawImage(i,0,0);return x.getImageData(0,0,i.width,i.height)};
 const S=await px('summer.webp'),E=await px('early.webp'),Y=await px('winter.webp'),L=await px('land.webp'),O=await px('ori.png');const N=4096,CS=W.S/N,m=new Float32Array(N*N);let cnt=0;
 for(let k=0;k<N*N;k++){const r=S.data[k*4],g=S.data[k*4+1],bl=S.data[k*4+2],v=(r+g+bl)/3,ex=g-(r+bl)/2;const r2=E.data[k*4],g2=E.data[k*4+1],b2=E.data[k*4+2],v2=(r2+g2+b2)/3,x2=g2-(r2+b2)/2;const can=L.data[k*4]/8;
  const C=t=>Math.min(1,Math.max(0,t));let a=Math.min(C((v-70)/18),C((18-ex)/9),can<8?1:0,C((v2-82)/24),C((19-(r-bl))/13),C((21-(r2-b2))/12),C((20-(Y.data[k*4]-Y.data[k*4+2]))/10));m[k]=a;if(a>.5)cnt++;}
 const mk=(x,z)=>{const f=(x-W.x0)/CS-.5,g=(z-W.z0)/CS-.5,i=Math.floor(f),j=Math.floor(g);if(i<1||j<1||i>N-3||j>N-3)return 0;const u=f-i,v=g-j,k=j*N+i;return (m[k]*(1-u)+m[k+1]*u)*(1-v)+(m[k+N]*(1-u)+m[k+N+1]*u)*v};
 // 건물 칸
 const G=new Map(),gk=(x,z)=>Math.floor(x/30)*100003+Math.floor(z/30);for(let i=0;i<b.B.n;i++){const k=gk(b.B.cx[i],b.B.cz[i]),q=G.get(k);q?q.push(i):G.set(k,[i])}
 const inB=(x,z,r)=>{for(let a=-1;a<2;a++)for(let e=-1;e<2;e++){const q=G.get(gk(x+a*30,z+e*30));if(q)for(const i of q)if(Math.hypot(b.B.cx[i]-x,b.B.cz[i]-z)<r+Math.sqrt(3*30))return true}return false};
 const out=[],Bk=206.25;for(let J=0;J<256;J++)for(let I=0;I<256;I++){const x0=W.x0+I*Bk,z0=W.z0+J*Bk;let n=0;for(let y=0;y<16;y++)for(let x=0;x<16;x++)if(m[(J*16+y)*N+I*16+x]>.5)n++;if(n<9)continue;const an=O.data[(J*256+I)*4]/255*Math.PI;let best=null;
  for(const t of[an,an+Math.PI/2]){const ux=Math.cos(t),uz=Math.sin(t),cx=x0+Bk/2,cz=z0+Bk/2,R=[];let tot=0;for(let q=-19;q<=19;q++){const oq=q*7.8;let st=null;for(let s=-150;s<=150;s+=4){const x=cx+ux*s-uz*oq,z=cz+uz*s+ux*oq;const ok=x>=x0&&x<x0+Bk&&z>=z0&&z<z0+Bk&&mk(x,z)>.52&&!b.roadNear(x,z,3)&&!inB(x,z,4);if(ok&&st===null)st=s;if((!ok||s>=150)&&st!==null){const l=s-4-st;if(l>=28){R.push([cx+ux*(st+l/2)-uz*oq,cz+uz*(st+l/2)+ux*oq,t,Math.min(l,100)]);tot+=l*l}st=null}}}if(!best||tot>best.tot)best={tot,R}}
  for(const r of best.R){const a=ter.at(r[0]-Math.cos(r[2])*r[3]/2,r[1]-Math.sin(r[2])*r[3]/2),e=ter.at(r[0]+Math.cos(r[2])*r[3]/2,r[1]+Math.sin(r[2])*r[3]/2);let dn=0;for(let i=-3;i<4;i++)for(let j=-3;j<4;j++){const q=G.get(gk(r[0]+i*30,r[1]+j*30));if(q)dn+=q.length}if(dn<=9&&Math.abs(a-e)<r[3]*.022)out.push([Math.round(r[0]*10)/10,Math.round(r[1]*10)/10,Math.round(r[2]*1000)/1000,Math.round(r[3])])}}
 return {cnt,out}}"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/opt/pw-browsers/chromium",args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"]);pg=b.new_page(viewport={"width":400,"height":300});pg.set_default_timeout(100000);pg.goto("http://localhost:8102/index.html?t=1&q=low");pg.wait_for_function("document.title=='ready'")
    r=pg.evaluate(JS);b.close()
o=r['out'];print(r['cnt'],len(o));json.dump(o,open('/home/user/nw/data/vinyl.json','w'),separators=(',',':'))
from collections import Counter;print(Counter((int(a[0]//4000)*4,int(a[1]//4000)*4) for a in o).most_common(10))
from PIL import Image,ImageDraw
im=Image.open('/home/user/nw/data/summer.webp').convert('RGB');i,j=int((-7500+20440)/52800*4096),int((6500+29920)/52800*4096);c=im.crop((i-130,j-130,i+130,j+130)).resize((1040,1040),3);d=ImageDraw.Draw(c);import math
for x,z,t,l in o:
    X=((x+20440)/52800*4096-i+130)*4;Y=((z+29920)/52800*4096-j+130)*4;k=l/2/12.89*4;d.line((X-math.cos(t)*k,Y-math.sin(t)*k,X+math.cos(t)*k,Y+math.sin(t)*k),fill=(255,0,60))
c.save('vin.png')
