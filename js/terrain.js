// 지형: 네갈래 나무로 가까운 곳은 촘촘히, 먼 곳은 성기게
import { THREE, U, GLSL, mat, W, ter, bin, image, tex } from './core.js';
import { pass, QVS } from './sky.js';
import { DEC, DEC_GLSL } from './decal.js';

export async function loadTerrain(gl, q, step) {
  const [hb, land, sky, ori] = await Promise.all([bin('h').then(b => (step(), b)), image('land.webp', q.land === 4096 ? 0 : 2048).then(b => (step(), b)), image('sky.png'), image('ori.png')]);
  const N = W.N, z = new Uint8Array(hb), h = new Uint16Array(N * N), M = N * N; // 2차 차분을 되돌림
  for (let j = 0, k = 0; j < N; j++) for (let i = 0; i < N; i++, k++) { const u = z[k] | z[k + M] << 8, r = (u >> 1) ^ -(u & 1); h[k] = r + (i ? h[k - 1] : 0) + (j ? h[k - N] : 0) - (i && j ? h[k - N - 1] : 0); }
  ter.h = h; ter.n = N;
  let hg = h, n = N; if (q.land < N) { n = q.land; const s = N / n; hg = new Uint16Array(n * n); for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { let a = 0; for (let y = 0; y < s; y++) for (let x = 0; x < s; x++) a += h[(j * s + y) * N + i * s + x]; hg[j * n + i] = a / (s * s); } }
  const t = new THREE.DataTexture(hg, n, n, THREE.RedIntegerFormat, THREE.UnsignedShortType); t.internalFormat = 'R16UI'; t.unpackAlignment = 2; t.needsUpdate = true; U.uH.value = t; ter.g = { hg, n, t };
  U.uLand.value = tex(land, { aniso: 4 }); U.uSv.value = tex(sky); const o = tex(ori, { near: 1 }); U.uOri = { value: o };
  // 결·얼룩용 무늬 한 장(이어지는 무늬): r,g=부드러운 얼룩  b=알갱이  a=수관 높이
  const nt = new THREE.WebGLRenderTarget(512, 512, { depthBuffer: false, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping, anisotropy: 4 });
  U.uNoise.value = null; pass(gl, mat({ depthTest: false, depthWrite: false, vs: QVS, fs: `in vec2 v;float h1(vec2 p,float P){p=mod(p,P);return hash(p+P*.137);}float vn(vec2 p,float P){vec2 i=floor(p),f=p-i;f=f*f*f*(f*(f*6.-15.)+10.);return mix(mix(h1(i,P),h1(i+vec2(1,0),P),f.x),mix(h1(i+vec2(0,1),P),h1(i+1.,P),f.x),f.y);}
    float fb(vec2 u,float P){float s=0.,a=.5;for(int i=0;i<6;i++){s+=a*vn(u*P+float(i)*3.,P);P*=2.;a*=.55;}return s/.98;}
    void main(){float r=fb(v,5.),g=fb(v+.37,9.),b=fb(v+.71,64.);float d=9.;vec2 p=v*26.,i=floor(p);for(int x=-1;x<2;x++)for(int y=-1;y<2;y++){vec2 c=i+vec2(x,y),w=mod(c,26.);vec2 o=hash2(w+3.);float R=.55+.4*hash(w+9.);d=min(d,length(p-c-o)/R);}
     o0=vec4(clamp((r-.5)*1.7+.5,0.,1.),clamp((g-.5)*1.7+.5,0.,1.),clamp((b-.5)*2.+.5,0.,1.),sqrt(clamp(1.-d*d,0.,1.)));}` }), nt); U.uNoise.value = nt.texture;
  // 법선 지도
  const nr = new THREE.WebGLRenderTarget(n, n, { depthBuffer: false, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, anisotropy: 8 });
  const nm = mat({ depthTest: false, depthWrite: false, vs: QVS, fs: `in vec2 v;void main(){vec2 p=W0+v*WS;float e=WS/float(textureSize(uH,0).x);
    float a=hAt(p-vec2(e,0.)),b=hAt(p+vec2(e,0.)),c=hAt(p-vec2(0.,e)),d=hAt(p+vec2(0.,e));float a2=hAt(p-vec2(e,e)),b2=hAt(p+vec2(e,-e)),c2=hAt(p+vec2(-e,e)),d2=hAt(p+vec2(e,e));
    vec3 n=normalize(vec3((a*2.+a2+c2)-(b*2.+b2+d2),8.*e,(c*2.+a2+b2)-(d*2.+c2+d2)));o0=vec4(n.xz*.5+.5,texture(uSv,v).r,1.);}` }); ter.renorm = () => { const o = U.uNrm.value; U.uNrm.value = null; pass(gl, nm, nr); U.uNrm.value = o || nr.texture; }; ter.renorm(); U.uNrm.value = nr.texture;
  step();
}

const G = 32;
export class Terrain {
  constructor(q) {
    this.q = q; const g = new THREE.InstancedBufferGeometry(), P = [], I = []; for (let j = 0; j <= G; j++) for (let i = 0; i <= G; i++) P.push(i / G, j / G); for (let j = 0; j < G; j++) for (let i = 0; i < G; i++) { const a = j * (G + 1) + i, b = a + 1, c = a + G + 1, d = c + 1; (i + j & 1) ? I.push(a, c, b, b, c, d) : I.push(a, c, d, a, d, b); }
    g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(P), 2)); g.setIndex(I); this.max = 900; g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e9); this.arr = new Float32Array(this.max * 4); this.ib = new THREE.InstancedBufferAttribute(this.arr, 4); this.ib.setUsage(THREE.DynamicDrawUsage); g.setAttribute('tile', this.ib); this.g = g;
    this.mesh = new THREE.Mesh(g, terrainMat()); this.mesh.frustumCulled = false;
    // 구역별 높이 범위(화면 밖 덩이 거르기)
    this.L = 9; this.mm = []; let n = 1 << this.L, s = W.N / n, a = new Float32Array(n * n * 2); for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { let lo = 1e9, hi = -1e9; for (let y = 0; y <= s; y += 2) for (let x = 0; x <= s; x += 2) { const v = ter.h[Math.min(W.N - 1, j * s + y) * W.N + Math.min(W.N - 1, i * s + x)]; if (v < lo) lo = v; if (v > hi) hi = v; } a[(j * n + i) * 2] = lo * .1; a[(j * n + i) * 2 + 1] = hi * .1; }
    this.mm[this.L] = a; for (let l = this.L - 1; l >= 0; l--) { const m = 1 << l, p = this.mm[l + 1], b = new Float32Array(m * m * 2); for (let j = 0; j < m; j++) for (let i = 0; i < m; i++) { let lo = 1e9, hi = -1e9; for (let k = 0; k < 4; k++) { const c = ((j * 2 + (k >> 1)) * m * 2 + i * 2 + (k & 1)) * 2; lo = Math.min(lo, p[c]); hi = Math.max(hi, p[c + 1]); } b[(j * m + i) * 2] = lo; b[(j * m + i) * 2 + 1] = hi; } this.mm[l] = b; }
    this.fr = new THREE.Frustum(); this.box = new THREE.Box3();
  }
  update(cam, fr) {
    let c = 0; const p = cam.position, K = 1.55 / this.q.grid, a = this.arr, mm = this.mm, max = this.max, box = this.box, L = this.L;
    const rec = (l, i, j) => { const s = W.S / (1 << l), x = W.x0 + i * s, z = W.z0 + j * s, k = (j * (1 << l) + i) * 2, lo = mm[l][k], hi = mm[l][k + 1]; box.min.set(x, lo - 5, z); box.max.set(x + s, hi + 5, z + s); if (fr && !fr.intersectsBox(box)) return;
      const d = box.distanceToPoint(p); if (l < L && d < s * K) { for (let q = 0; q < 4; q++) rec(l + 1, i * 2 + (q & 1), j * 2 + (q >> 1)); return; } if (c < max) { a[c * 4] = x; a[c * 4 + 1] = z; a[c * 4 + 2] = s; a[c * 4 + 3] = s * 2 * K; c++; } };
    rec(0, 0, 0); this.g.instanceCount = c; this.ib.needsUpdate = true; return c;
  }
}
// 지도 네모의 옆면(잘라 낸 땅의 단면)
export function skirt() { const P = [], I = [], n = 400, S = W.S; for (let e = 0; e < 4; e++) for (let i = 0; i <= n; i++) { const t = i / n * S, a = [[t, 0], [S, t], [S - t, S], [0, S - t]][e], x = W.x0 + a[0], z = W.z0 + a[1], y = ter.at(x, z), o = P.length / 3; P.push(x, y + 1, z, x, -900, z); if (i) I.push(o - 2, o - 1, o, o, o - 1, o + 1); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(P), 3)); g.setIndex(I); const m = new THREE.Mesh(g, mat({ side: THREE.DoubleSide, vs: 'in vec3 position;out vec3 wp;void main(){wp=position;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}', fs: `in vec3 wp;void main(){vec3 N=normalize(cross(dFdx(wp),dFdy(wp)));if(dot(N,uCam-wp)<0.)N=-N;float d=hAt(wp.xz)-wp.y;float w=noi(vec2(wp.x+wp.z,0.)*.00004).r*260.;float b=fract((wp.y+w)/170.);vec3 c=mix(vec3(.23,.17,.115),vec3(.17,.15,.13),smoothstep(.3,.7,b));c=mix(c,vec3(.30,.27,.23),smoothstep(.86,.93,b)*.7);c*=.8+.4*noi(vec2(wp.x+wp.z,wp.y*4.)*.0006).g;c=mix(vec3(.10,.075,.045),c,smoothstep(8.,60.,d));vec3 L=lit(c,N,1.,1.);o0=vec4(air(L,wp),1.);}` })); m.frustumCulled = false; return m; }
export const TVS = `in vec2 position;in vec4 tile;out vec3 wp;
 void main(){vec2 p=tile.xy+position*tile.z;float g=tile.z/${G}.;float d=distance(vec3(p.x,hAt(p),p.y),uCam);float m=smoothstep(tile.w*.62,tile.w*.96,d);vec2 od=fract(position*${G / 2}.)*2.*g;p-=od*m;
  float far=max(abs(p.x-W0.x-WS*.5),abs(p.y-W0.y-WS*.5));wp=vec3(p.x,hAt(p),p.y);gl_Position=projectionMatrix*viewMatrix*vec4(wp,1.);}`;
export const theme = { uTheme: { value: 0 }, uThT: { value: null }, uThA: { value: .78 }, uIso: { value: 0 }, uMaskT: { value: null }, uMaskA: { value: 0 }, uOri: { get value() { return U.uOri.value; } } };
function terrainMat() {
  return mat({ uniforms: { ...DEC, ...theme }, vs: TVS, fs: DEC_GLSL + `in vec3 wp;uniform sampler2D uOri,uThT;uniform sampler2D uMaskT;uniform float uTheme,uThA,uIso,uMaskA;
  vec3 wave(vec2 p,float t,float s){vec2 a=noi(p*.055*s+vec2(t*.021,t*.013)).rg,b=noi(p.yx*.083*s-vec2(t*.017,t*.024)).rg,c=noi(p*.31*s+vec2(-t*.05,t*.06)).gr;vec2 n=(a+b-1.)*.55+(c-.5)*.25;return normalize(vec3(n.x,5.,n.y));}
  void main(){if(wp.y<uClipY-.3)discard;
   vec3 V=uCam-wp;float D=length(V);V/=D;vec2 uv=wuv(wp.xz);vec4 nt=texture(uNrm,uv);vec3 N;N.xz=nt.xy*2.-1.;N.y=sqrt(max(1.-dot(N.xz,N.xz),.05));float ao=mix(.35,1.,nt.z*nt.z);
   vec3 ld=texture(uLand,uv).rgb;float can=ld.r*32.;float slope=1.-N.y;
   vec3 mc=macro(uv,0.);float px=D*.0011;                       // 한 화소가 덮는 길이(대략)
   float fo0=smoothstep(3.2,6.5,can);
   #define DK(c) mix(c,c+vec3(.062,.082,.034)*(1.-smoothstep(.015,.075,dot(c,vec3(.33)))),1.-fo0)
   if(uSnow<.5)mc=DK(mc);                                        // 위성사진에 찍힌 구름 그늘 걷어 내기
   vec4 n1=noi(wp.xz*.013),n2=noi(wp.xz*.11),n3=(noi(mat2(.8,.6,-.6,.8)*wp.xz*.171)+noi(mat2(.28,-.96,.96,.28)*wp.xz*.233+.37))*.5;n3=clamp((n3-.5)*1.45+.5,0.,1.);float fine=1.-smoothstep(.02,.16,px);vec4 n4=noi(mat2(.6,.8,-.8,.6)*wp.xz*.61);
   float nf=1.-smoothstep(120.,900.,D),mf=1.-smoothstep(900.,5200.,D);
   vec3 col=mc;float rough=.95;
   // 숲: 수관 덩어리 굴곡
   float fo=smoothstep(3.2,6.5,can);
   if(fo>.01){vec2 q=wp.xz*.0058;float e=.0021;float c0=noi(q).a,cx=noi(q+vec2(e,0.)).a,cz=noi(q+vec2(0.,e)).a;float c1=noi(q*2.7+.31).a;float k=1.-smoothstep(1500.,9000.,D);
     vec3 fn=normalize(N+vec3((c0-cx),0.,(c0-cz))*2.1*k);float gap=mix(1.,.42+.75*c0*(.75+.25*c1),k);
     vec3 fc=mc*gap*mix(1.,.82+.36*n1.r,mf)*1.06;
     float un=1.-smoothstep(uTr*.55,uTr*.95,D);                 // 나무 모형이 서 있는 가까운 곳: 숲 바닥
     vec3 fl=mix(vec3(.075,.062,.040),mc*.8,.45)*(.7+.6*n2.b);fl=mix(fl,mc*.75,.35);fl=mix(fl,vec3(.55,.58,.62),uSnow*smoothstep(.3,.7,n2.r)*.6);
     fc=mix(fc,fl,un);fn=normalize(mix(fn,N,un));col=mix(col,fc,fo);N=normalize(mix(N,fn,fo));ao*=mix(1.,mix(.72+.28*c0,.62,un),fo*k);}
   // 바래봉에서 팔랑치로 이어지는 능선의 산철쭉(봄)
   if(uSeason<.6&&wp.x>16300.&&wp.x<19000.&&wp.z>-2300.&&wp.z<2600.){vec2 a=vec2(18000.,-1290.),b2=vec2(17250.,1500.);vec2 pa=wp.xz-a,ba=b2-a;float t=clamp(dot(pa,ba)/dot(ba,ba),0.,1.);float q=length(pa-ba*t);float m0=smoothstep(520.,140.,q+(n1.g-.5)*420.)*smoothstep(880.,1000.,wp.y);vec4 u=noi(wp.xz*.0125),v=noi(wp.xz*.041);float cl=smoothstep(.42,.72,u.a*.6+v.a*.5+(n1.r-.5)*.7)*m0*.92;vec3 gz=mix(vec3(.14,.155,.055),vec3(.10,.15,.04),n2.r)*(.8+.4*n3.b);col=mix(col,gz,m0*.8);vec3 pk=mix(vec3(.27,.050,.125),vec3(.36,.115,.205),v.g)*(.45+.6*v.a);col=mix(col,pk,cl);N=normalize(N+vec3(v.r-.5,0.,v.g-.5)*cl*1.4);}
   // 논밭: 필지 하나하나를 위성 영상의 그 자리 색으로
   float cr=smoothstep(.22,.45,ld.g)*(1.-fo)*(1.-smoothstep(.35,.6,ld.b));
   float near=1.-smoothstep(2500.,9000.,D);
   if(cr>.02&&near>.01){vec2 g=wp.xz/206.25;vec2 gi=floor(g);float bd=9.;vec2 bc=gi;for(int x=-1;x<2;x++)for(int y=-1;y<2;y++){vec2 c=gi+vec2(x,y);float d=distance(g,c+.5+(hash2(c)-.5)*.7);if(d<bd){bd=d;bc=c;}}
     float an=texelFetch(uOri,ivec2(clamp((bc*206.25-W0+103.)/206.25,vec2(0.),vec2(255.))),0).r*PI;float terr=smoothstep(.0035,.012,slope);
     vec2 ax=vec2(cos(an),sin(an));vec2 cen,f,sz;float ed;
     if(slope<.0075){vec2 p=vec2(dot(wp.xz,ax),dot(wp.xz,vec2(-ax.y,ax.x)));sz=vec2(24.+10.*hash(bc+5.),78.);float ro=floor(p.y/sz.y);p.x+=hash(vec2(ro,bc.x))*0.;vec2 id=floor(p/sz);f=p-(id+.5)*sz;vec2 cp=(id+.5)*sz;cen=ax*cp.x+vec2(-ax.y,ax.x)*cp.y;vec2 q=sz*.5-abs(f);ed=min(q.x,q.y*.6);}
     else{vec2 dn=normalize(N.xz+1e-5);vec2 al=vec2(-dn.y,dn.x);float st=2.2;float y=wp.y/st+n1.r*.5;float id=floor(y);float fy=(y-id)*st/max(slope*9.,.25)*2.;float w=45.;float xx=dot(wp.xz,ax)+hash(vec2(id,3.))*40.;float ix=floor(xx/w);cen=wp.xz;ed=min(min(fy,st/max(slope*9.,.25)*2.-fy),(.5-abs(xx/w-ix-.5))*w*.5);f=vec2(xx,fy);}
     vec3 pc=macroL(wuv(cen),1.2);if(uSnow<.5)pc=DK(pc);float h=hash(floor(cen*.31));pc*=.86+.28*h;pc=mix(pc,mc,slope<.0075?.18:.75);
     float rowv=sin(f.x*(uSeason>.5&&uSeason<2.5?9.:5.))*.5+.5;float rn=1.-smoothstep(.035,.16,px);pc*=1.-rn*.22*rowv*(1.-uSnow);pc*=.9+.2*n2.g;
     vec3 bund=mix(vec3(.15,.135,.07),vec3(.075,.105,.032),step(.5,uSeason)*step(uSeason,2.5));bund=mix(bund,mc,.30)*(.6+.8*n3.b);
     float aa=max(px*1.2,.12);float bw=.32+.35*n1.g;float ln=1.-smoothstep(bw,bw+aa+.18,ed);ln*=.92/(1.+px*2.2);
     // 이른 여름 모내기 물 댄 논
     float fl=uFlood*step(slope,.0068)*step(.18,h);vec3 R=reflect(-V,normalize(vec3((n3.rg-.5)*.03+(n2.rg-.5)*.012,1.).xzy));R.y=abs(R.y);float fr=.03+.97*pow(1.-max(V.y,0.),5.);vec3 wc=mix(pc*.35+vec3(.02,.025,.015),vec3(0.),0.);
     col=mix(col,mix(mix(pc,wc,fl*.8),bund,ln),cr*near);gFl=fl*(1.-ln)*cr*near*fr;gR=R;}
   // 맨땅·마을
   float ur=smoothstep(.25,.6,ld.b);
   if(ur>.01){float g=dot(col,vec3(.3,.55,.15));vec3 ub=mix(vec3(.205,.200,.188),vec3(.172,.170,.168),smoothstep(.35,.65,n1.r));ub*=clamp(.62+g*3.2,.72,1.22);
     ub*=.80+.24*n2.r+.16*n3.b;ub*=1.-.20*smoothstep(.55,.85,n2.g)*mf;                       // 얼룩과 물때
     vec2 bk=floor(wp.xz/47.);float ra=hash(bk)*PI;vec2 jp=mat2(cos(ra),sin(ra),-sin(ra),cos(ra))*wp.xz/(2.6+2.*hash(bk+3.));vec2 jf=abs(fract(jp)-.5);float jl=smoothstep(.5-.012-px*.4,.5,max(jf.x,jf.y));ub*=1.-.34*jl*(1.-smoothstep(.04,.22,px));ub*=1.+.13*(hash(floor(jp)+bk)-.5)*(1.-smoothstep(.2,1.4,px));
     float ck=smoothstep(.035,.0,abs(n4.r-.5))*smoothstep(.5,.7,n2.b);ub*=1.-.3*ck*fine;
     float wd=smoothstep(.60,.76,n1.g*.55+n2.g*.35+n3.r*.2+clamp((mc.g-mc.r)*5.,-.12,.16));vec3 wg=mix(vec3(.075,.092,.034),vec3(.135,.118,.070),smoothstep(.35,.7,n2.b))*(.6+.8*n3.g);if(uSeason>2.5||uSeason<.4)wg=mix(wg,vec3(.16,.135,.085),.6);ub=mix(ub,wg,wd*.85);
     col=mix(col,ub,ur*mix(.55,1.,mf));}
   float gr=(1.-fo)*(1.-cr)*(1.-ur);col*=mix(1.,.62+.42*n2.b+.34*n3.r,gr*mf);col*=1.+(n4.b-.5)*.7*gr*fine;col=mix(col,vec3(.15,.12,.075)*(.6+.8*n3.g),gr*mf*.4*smoothstep(.60,.78,n2.r*.6+n3.b*.4));
   // 가파른 바위
   float rk=smoothstep(.36,.55,slope+(n1.g-.5)*.12)*smoothstep(350.,700.,wp.y)*.0;col=mix(col,vec3(.24,.23,.21)*(.7+.6*n2.b),rk);
   if(uSnow<.5){float lu=dot(col,vec3(.33));col*=mix(1.,min(1.,.15/max(lu,.001)+.18),mf*(1.-fo));}
   // 눈
   if(uSnow>0.){float sn=clamp(uSnow*1.35*smoothstep(.55,.9,N.y+n1.r*.2)-(1.-smoothstep(.2,.6,n2.r+uSnow))*.4,0.,1.)*mix(1.,.55,fo);col=mix(col,vec3(.72,.75,.80),sn*uSnowF);}
   // 길·물·마당 (위에서 내려다본 고운 그림)
   vec4 dc,dw;decal(wp.xz,dc,dw);
   {float bl=0.;vec2 u0=(wp.xz-uDB[0].xy)/uDB[0].z,u1=(wp.xz-uDB[1].xy)/uDB[1].z,u2=(wp.xz-uDB[2].xy)/uDB[2].z;float e=.47;vec2 u;float z=0.;
    if(max(abs(u1.x),abs(u1.y))<e){float l=log2(max(9./(uDB[1].z/float(textureSize(uWA,0).x)),1.));bl=textureLod(uWA,vec3(u1+.5,1.),l).r;}else if(max(abs(u2.x),abs(u2.y))<e){float l=log2(max(9./(uDB[2].z/float(textureSize(uWA,0).x)),1.));bl=textureLod(uWA,vec3(u2+.5,2.),l).r;}
    bl*=1.-smoothstep(1800.,4200.,D);if(bl>.01){float m=smoothstep(.03,.22,bl+(n2.g-.5)*.12);vec3 rd=mix(vec3(.085,.105,.035),vec3(.15,.13,.06),n2.r)*(.55+.9*n3.b);if(uSeason>1.5||uSeason<.4)rd=mix(rd,vec3(.24,.19,.11)*(.6+.8*n3.b),.7);float gv=smoothstep(.22,.42,bl+(n1.g-.5)*.28+(n2.b-.5)*.1);vec3 gc=vec3(.235,.22,.195)*(.62+.76*n3.g)*(.8+.4*n4.b);col=mix(col,mix(rd,gc,gv),m*.88);}}col=col*(1.-dc.a)+dc.rgb;fo*=1.-dc.a;
   float sh=shadow(wp+vec3(0.,.05,0.),N);
   if(uNrmD>.0){N=normalize(N+vec3(n3.r-.5,0.,n3.g-.5)*.28*nf*(1.-dc.a));}
   vec3 L;
   if(uTheme>.5){vec4 th=texture(uThT,uv);col=mix(col,dec(th.rgb)*1.25,th.a*uThA);}
   if(uIso>.5){float st=D<2500.?10.:(D<9000.?20.:100.);float v=wp.y/st,w=fwidth(v);float l=1.-smoothstep(0.,1.4*w,abs(fract(v-.5)-.5));float v5=v/5.,w5=fwidth(v5);float l5=1.-smoothstep(0.,2.*w5,abs(fract(v5-.5)-.5));col=mix(col,vec3(.35,.12,.03),max(l*.45,l5*.85)*step(w,.6));}
   if(uMaskA>.01){float mk=texture(uMaskT,uv).r;float g=dot(col,vec3(.3,.5,.2));float o=smoothstep(.55,.35,mk)*uMaskA;col=mix(col,vec3(g)*vec3(.55,.62,.68),o*.72);float w=fwidth(mk)*1.6+.02;float e=1.-smoothstep(w*.6,w*1.6,abs(mk-.5));col=mix(col,vec3(.95,.66,.12),e*uMaskA*.9);}
   L=lit(col*(1.-uWet*.35),N,sh,ao);
   if(gFl>.0)L+=skyC(gR)*gFl*1.1+uSunC*ggx(normalize(vec3((n3.rg-.5)*.05,1.).xzy),V,uSun,.08)*gFl*sh*.4;
   // 물
   float ws=smoothstep(.015,.10,slope);float w=smoothstep(.42,.58,dw.r)*(1.-ws*smoothstep(900.,3500.,D)*.85);
   if(w>.0){float far=smoothstep(40.,900.,D);vec3 wn=wave(wp.xz,uTime,1.);wn=normalize(mix(wn,vec3(0.,1.,0.),far*.8));vec3 R=reflect(-V,wn);R.y=abs(R.y);float fr=(.02+.98*pow(1.-max(dot(V,wn),0.),5.))*(1.-ws*.85);fr*=mix(1.,.62,far);
     vec3 deep=mix(vec3(.022,.040,.030),mc*.5,.35)*(.75+.5*n1.g)+vec3(.02,.022,.012)*(1.-smoothstep(.55,.95,dw.r));deep=mix(deep,vec3(.55,.6,.65),uSnow*.0);
     vec3 rf=skyC(R);{float hz=smoothstep(.34,.05,R.y+(wn.x)*.35);vec3 bk=mix(mc,vec3(.05,.07,.03),.5)*(uUp*.75+uSunC*.22);rf=mix(rf,bk,hz*.72*(1.-smoothstep(4000.,14000.,D)));}if(uReflOn>.5){vec4 cp=uReflM*vec4(wp.x,wp.y,wp.z,1.);vec2 ru=cp.xy/cp.w*.5+.5+wn.xz*.045;vec4 rr=texture(uRefl,ru);float k=(1.-smoothstep(250.,900.,D))*step(abs(wp.y-uReflY),1.6);rf=mix(rf,rr.rgb,k);}
     vec3 wl=lit(deep,vec3(0.,1.,0.),sh,1.)*(1.-fr)+rf*fr+uSunC*ggx(wn,V,uSun,mix(.09,.22,far))*sh*.5*(1.-smoothstep(1500.,5000.,D)*.9)*(1.-ws*.9);L=mix(L,wl,w);}
   L+=dw.g*vec3(1.,.72,.38)*uNight*.09*smoothstep(.0,.2,dw.g);
   o0=vec4(air(L,wp),1.);}` });
}
