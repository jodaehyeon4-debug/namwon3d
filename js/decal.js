// 위에서 내려다본 고운 땅 그림(길, 물, 마당, 시설 바닥)을 여러 배율로 그려 지형에 입힌다
import { THREE, U, W, bin, json, clamp } from './core.js';
import { Ground, FLD } from './ground.js';
// 배율 네 장을 겹친 그림 한 묶음(배열)으로 둔다. 실제 그래픽 카드는 셰이더 하나에 그림 16장까지만 쓸 수 있어, 따로따로 두면 땅이 통째로 안 그려진다
export const DEC = { uDA: { value: null }, uWA: { value: null },
  uDB: { value: [0, 1, 2, 3].map(() => new THREE.Vector3(1e9, 0, 1)) }, uTr: { value: 1000 }, uFlood: FLD.uFlood, uSnowF: { value: 0 }, uNrmD: { value: 1 }, uRefl: { value: null }, uReflM: { value: new THREE.Matrix4() }, uReflY: { value: -1e4 }, uReflOn: { value: 0 } };
// 바탕과 길·물·마당을 한꺼번에 읽는다. c: 색(제곱근)과 덮인 정도, w: 물·불빛·나무 높이·논밭. 그림 밖의 먼 땅은 온 지도 그림으로 메운다
export const DEC_GLSL = `precision highp sampler2DArray;uniform sampler2DArray uDA,uWA;uniform sampler2D uRefl;uniform vec3 uDB[4];uniform mat4 uReflM;uniform float uTr,uFlood,uSnowF,uNrmD,uReflY,uReflOn;
 vec3 macroG(vec2 u,vec2 dx,vec2 dy){vec3 a=dec(textureGrad(uColA,u,dx,dy).rgb);return uColM>.001?mix(a,dec(textureGrad(uColB,u,dx,dy).rgb),uColM):a;}
 void ground(vec2 p,out vec4 c,out vec4 w){c=vec4(0.);w=vec4(0.);vec2 dx=dFdx(p),dy=dFdy(p);float k=1.;
  #define DL(i) if(k>.001){vec2 u=(p-uDB[i].xy)/uDB[i].z;float e=max(abs(u.x),abs(u.y));if(e<.495){float a=k*(1.-smoothstep(.36,.49,e));c+=textureGrad(uDA,vec3(u+.5,float(i)),dx/uDB[i].z,dy/uDB[i].z)*a;w+=textureGrad(uWA,vec3(u+.5,float(i)),dx/uDB[i].z,dy/uDB[i].z)*a;k-=a;}}
  DL(0) DL(1) DL(2)
  if(k>.001){vec2 u=wuv(p),d1=dx/WS,d2=dy/WS;vec3 l=textureGrad(uLand,u,d1,d2).rgb;vec2 q=(p-uDB[3].xy)/uDB[3].z+.5;c.rgb+=sqrt(macroG(u,d1,d2))*k;w+=vec4(l.b,textureGrad(uWA,vec3(q,3.),dx/uDB[3].z,dy/uDB[3].z).g,l.r,l.g*(1.-smoothstep(.1,.3,l.r)))*k;}}
 // 나무 높이(m). 알맞은 배율 그림에서 h(m) 간격으로 읽는다
 float canH(vec2 p,float h){for(int i=0;i<3;i++){vec2 u=(p-uDB[i].xy)/uDB[i].z;if(max(abs(u.x),abs(u.y))<.47)return textureLod(uWA,vec3(u+.5,float(i)),max(0.,log2(h*float(textureSize(uWA,0).x)/uDB[i].z))).b*32.;}return textureLod(uLand,wuv(p),max(0.,log2(h/12.9))).r*32.;}`;
const SZ = [560, 2300, 9200, 56000];
const RW = [11, 9.5, 8.5, 9.5, 7.5, 5.2, 5, 5, 3.8, 3, 1.4, 1.8, 2, 2.2, 5, 5.2, 4]; // 등급별 너비(m)
const VS = `precision highp float;in vec3 position;in vec4 color;in vec4 uvw;in vec2 nrm;out vec4 c;out vec4 u;out vec2 wp;uniform vec4 vb;uniform float mpp;void main(){c=color;u=uvw;wp=position.xy;if(uvw.z>.5&&uvw.z<1.5||uvw.z>1.5&&uvw.z<2.5&&uvw.w>0.||uvw.z>8.5&&uvw.z<9.5){float e=max(mpp*.8-abs(uvw.x),mpp*.55);wp+=nrm*e;u.x+=sign(uvw.x)*e;}gl_Position=vec4((wp-vb.xy)/vb.zw*2.,0.,1.);}`;
const FS = `precision highp float;in vec4 c;in vec4 u;in vec2 wp;layout(location=0) out vec4 o0;layout(location=1) out vec4 o1;uniform float mpp,uSnow,uSeason;uniform sampler2D uNoise;
 float bx(float x,float w){float a=max(mpp*.7,.03);return smoothstep(w+a,w-a*.3,abs(x))*min(1.,w*2.6/mpp);}
 void main(){float k=u.z;vec3 col=c.rgb;float a=c.a;vec4 w=vec4(0.);vec4 n=texture(uNoise,wp*.09),m=texture(uNoise,wp*.9);
  if(k<.5){col*=.85+.3*n.b;}                                             // 그냥 면
  else if(k<1.5){                                                         // 도로  u.x=가로(m) u.y=세로(m) u.w=반너비+등급*100
   float cls=floor(u.w/100.),hw=u.w-cls*100.,x=u.x,y=u.y;float ed=hw-abs(x);a*=clamp(ed/max(mpp,.12)+.5,0.,min(1.,hw*2.2/mpp));
   if(cls<9.){col=mix(vec3(.082,.083,.086),vec3(.115,.113,.110),n.r)*(.84+.32*n.b)*(.9+.2*m.r);if(cls>6.5)col=mix(col,vec3(.225,.215,.195)*(.82+.36*n.b),step(.45,fract(u.w*7.31+n.g*.3)));
     vec3 wh=vec3(.62),ye=vec3(.62,.40,.05);bool one=u.w<0.;
     if(cls<5.){float e=bx(ed-.45,.075);col=mix(col,wh,e*.85);float two=c.b;               // c.b=1 이면 양방향(가운데 노란 두 줄)
       if(two>.5){col=mix(col,ye,max(bx(x-.14,.06),bx(x+.14,.06))*.9);if(cls<3.5&&hw>5.5){float d=step(fract(y/8.),.38);col=mix(col,wh,bx(abs(x)-hw*.5,.06)*d*.8);}}
       else{float d=step(fract(y/(cls<1.5?16.:8.)),.4);col=mix(col,wh,bx(x,.065)*d*.85);}}
     else if(cls<7.&&hw>2.4&&c.b>.5){col=mix(col,ye,bx(x,.05)*.55*step(fract(y/6.),.5));}
     w.g=exp(-pow(abs(fract(y/34.)-.5)*34./7.,2.))*step(cls,6.5)*.9*c.g;}
   else if(cls<10.){float ru=smoothstep(.25,.0,abs(abs(x)-.75)-.28);col=mix(vec3(.235,.220,.180),vec3(.285,.268,.232),clamp(ru+c.g,0.,1.))*(.80+.40*n.b);a*=.82+.18*ru;}
   else if(cls<15.){col=(cls==12.?vec3(.27,.255,.23)*(.75+.35*step(.5,fract(y*1.6))):vec3(.22,.19,.15))*(.8+.4*n.b);a*=.8;}
   else {col=vec3(.17,.155,.14)*(.6+.8*m.b);float t=step(fract(y/.65),.4)*step(abs(x),1.25)*(1.-smoothstep(.2,.6,mpp));col=mix(col,vec3(.30,.29,.27),t*.8);col=mix(col,vec3(.36,.33,.31),max(bx(x-.72,.05),bx(x+.72,.05)));}
   col=mix(col,vec3(.6),max(0.,uSnow*1.3-.3)*.55*n.r);}
  else if(k<2.5){a=1.;if(u.w>0.)a=clamp((u.w-abs(u.x)+(n.b-.5)*1.6)/max(mpp,.3)+.5,0.,min(1.,u.w*2.2/mpp));w.r=a;w.a=a;col=vec3(.030,.044,.034);}                               // 물
  else if(k<3.5){float d=length(u.xy);a*=1.-smoothstep(u.w,1.,d);col*=.8+.4*n.b;}        // 둥근 얼룩
  else if(k<4.5){float d=u.x;a*=smoothstep(0.,1.,d);col*=.8+.4*n.b;}      // 가장자리로 옅어지는 띠
  else if(k<5.5){col*=.92+.16*m.b;float g=max(step(fract(u.x),.06),step(fract(u.y),.06))*(1.-smoothstep(.1,.35,mpp));col*=1.-g*.35;}   // 돌바닥
  else if(k<6.5){float s=step(fract(u.x),.5);col=vec3(.62)*s;a*=s*.85;}    // 줄무늬(건널목)
  else if(k<7.5){float x=abs(u.x),rh=abs(u.w),e=c.a*c.r-x;a=clamp(e/max(mpp,.05)+.5,0.,min(1.,2.4/mpp))*(u.w<0.?step(0.,u.x):1.);vec2 q=vec2(x/.6,u.y/.6+.5*floor(x/.6));float jn=max(step(fract(q.x),.09),step(fract(q.y),.09))*(1.-smoothstep(.06,.22,mpp));   // 보도: 블록 이음, 노란 점자 띠, 돌로 된 길턱
   col=mix(vec3(.245,.236,.222),vec3(.205,.150,.125),step(.62,fract(c.g*7.31)))*(.82+.36*n.b)*(1.-.30*jn);float t=x-rh;col=mix(col,vec3(.46,.33,.05)*(.8+.3*m.r),step(1.05,t)*step(t,1.35)*c.b*(1.-smoothstep(.15,.5,mpp)));col=mix(col,vec3(.36,.355,.34),step(t,.22));}
  else if(k<8.5){float s=uSeason;vec3 g=mix(vec3(.118,.150,.044),vec3(.084,.132,.036),smoothstep(.4,1.,s));g=mix(g,vec3(.180,.158,.062),smoothstep(1.3,2.,s));g=mix(g,vec3(.262,.207,.155),smoothstep(2.2,3.,s));   // 잔디: 봄에 돋고 겨울에 누렇게 마른다
   float q=texture(uNoise,wp*.021+.4).g;g=mix(g,vec3(.225,.180,.105),.04+.20*smoothstep(.55,.85,q));col*=g*(.70+.34*n.b+.26*m.b);}
  else if(k<9.5){a*=clamp((u.w-abs(u.x))/max(mpp,.02)+.5,0.,min(1.,u.w*2.3/mpp));col*=.80+.34*m.r;}      // 칠한 선과 길턱
  else{float d=length(u.xy);w.g=c.g*exp(-d*d*3.4)*smoothstep(1.,.7,d);col=vec3(0.);a=0.;}      // 가로등 불빛
  o0=vec4(sqrt(max(col,0.))*a,a);o1=vec4(w.rgb,k>1.5&&k<2.5?w.a:a);}`;
export class Batch { // 2차원 도형 모음
  constructor() { this.p = []; this.c = []; this.u = []; this.i = []; this.n = []; }
  v(x, z, c, u, nx = 0, nz = 0) { this.n.push(nx, nz); this.p.push(x, z, 0); this.c.push(c[0], c[1], c[2], c[3] ?? 1); this.u.push(u[0], u[1], u[2], u[3] || 0); return this.p.length / 3 - 1; }
  poly(pts, col, kind = 0, holes = [], uv = 1) { const s = pts.map(p => new THREE.Vector2(p[0], p[1])), h = holes.map(q => q.map(p => new THREE.Vector2(p[0], p[1]))), f = THREE.ShapeUtils.triangulateShape(s, h), all = [...pts, ...holes.flat()], b = this.p.length / 3; for (const p of all) this.v(p[0], p[1], col, [p[0] * uv, p[1] * uv, kind]); for (const t of f) this.i.push(b + t[0], b + t[1], b + t[2]); return this; }
  ribbon(P, hw, col, kind, w3 = 0, y0 = 0) { let L = y0, pa = -1; for (let i = 0; i < P.length; i++) { const p = P[i], a = P[Math.max(0, i - 1)], b = P[Math.min(P.length - 1, i + 1)]; let d1x = p[0] - a[0], d1z = p[1] - a[1], d2x = b[0] - p[0], d2z = b[1] - p[1]; const l1 = Math.hypot(d1x, d1z), l2 = Math.hypot(d2x, d2z); if (l1) { d1x /= l1; d1z /= l1; } if (l2) { d2x /= l2; d2z /= l2; } if (!l1) { d1x = d2x; d1z = d2z; } if (!l2) { d2x = d1x; d2z = d1z; } let tx = d1x + d2x, tz = d1z + d2z, tl = Math.hypot(tx, tz) || 1; tx /= tl; tz /= tl; const k = Math.min(1 / Math.max(tx * d1x + tz * d1z, .35), 2); L += l1; const ex = -tz * k, ez = tx * k, nx = ex * hw, nz = ez * hw; const q = this.v(p[0] + nx, p[1] + nz, col, [hw, L, kind, w3], ex, ez); this.v(p[0] - nx, p[1] - nz, col, [-hw, L, kind, w3], -ex, -ez); if (i) this.i.push(pa, pa + 1, q, pa + 1, q + 1, q); pa = q; } return this; }
  blob(x, z, r, col, soft = .3) { const b = this.v(x - r, z - r, col, [-1, -1, 3, soft]); this.v(x + r, z - r, col, [1, -1, 3, soft]); this.v(x + r, z + r, col, [1, 1, 3, soft]); this.v(x - r, z + r, col, [-1, 1, 3, soft]); this.i.push(b, b + 1, b + 2, b, b + 2, b + 3); return this; }
  geo() { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(this.p), 3)); g.setAttribute('color', new THREE.BufferAttribute(new Float32Array(this.c), 4)); g.setAttribute('uvw', new THREE.BufferAttribute(new Float32Array(this.u), 4)); g.setAttribute('nrm', new THREE.BufferAttribute(new Float32Array(this.n), 2)); g.setIndex(this.p.length > 196600 ? new THREE.BufferAttribute(new Uint32Array(this.i), 1) : new THREE.BufferAttribute(new Uint16Array(this.i), 1)); return g; }
}
export const roads = { names: [], n: 0, seg: null };
export async function loadVec() {
  const [r, a, s, nm] = await Promise.all([bin('roads'), bin('areas'), bin('streams'), json('roadnames.json')]); roads.names = nm;
  const rd = (b, two) => { const n = new Uint32Array(b, 0, 2); return n; };
  { const [n, m] = rd(r), D = new DataView(r); let o = 8; const X = new Int32Array(r, o, n); o += 4 * n; const Z = new Int32Array(r, o, n); o += 4 * n; const C = new Uint16Array(r, o, n); o += 2 * n; const NM = new Uint16Array(r, o, n); o += 2 * n; const K = new Uint8Array(r, o, n); o += n; const F = new Uint8Array(r, o, n); o += n; const LV = new Uint8Array(r, o, n); o += n; o += o & 1; const d = new Int16Array(r, o, m * 2); let q = 0; const out = new Array(n); for (let i = 0; i < n; i++) { let x = X[i], z = Z[i]; const P = new Array(C[i]); P[0] = [x / 10, z / 10]; for (let k = 1; k < C[i]; k++) { x += d[q++]; z += d[q++]; P[k] = [x / 10, z / 10]; } out[i] = { P, k: K[i], f: F[i], lv: LV[i], nm: NM[i] }; } roads.seg = out; roads.n = n; }
  const areas = []; { const [n, m] = rd(a); let o = 8; const X = new Int32Array(a, o, n); o += 4 * n; const Z = new Int32Array(a, o, n); o += 4 * n; const C = new Uint32Array(a, o, n); o += 4 * n; const K = new Uint8Array(a, o, n); o += n; const S = new Uint8Array(a, o, n); o += n; const H = new Uint8Array(a, o, n); o += n; o += o & 1; const d = new Int16Array(a, o, m * 2); let q = 0; for (let i = 0; i < n; i++) { let x = X[i], z = Z[i]; const P = [[x / 10, z / 10]]; for (let k = 1; k < C[i]; k++) { x += d[q++]; z += d[q++]; P.push([x / 10, z / 10]); } if (H[i]) areas[areas.length - 1].h.push(P); else areas.push({ k: K[i], s: S[i], P, h: [] }); } }
  const streams = []; { const [n, m] = rd(s); let o = 8; const X = new Int32Array(s, o, n); o += 4 * n; const Z = new Int32Array(s, o, n); o += 4 * n; const C = new Uint16Array(s, o, n); o += 2 * n; const K = new Uint8Array(s, o, n); o += n; o += o & 1; const d = new Int16Array(s, o, m * 2); let q = 0; for (let i = 0; i < n; i++) { let x = X[i], z = Z[i]; const P = [[x / 10, z / 10]]; for (let k = 1; k < C[i]; k++) { x += d[q++]; z += d[q++]; P.push([x / 10, z / 10]); } streams.push({ k: K[i], P }); } }
  return { areas, streams };
}
const col = h => { const c = new THREE.Color(h).convertSRGBToLinear(); return [c.r, c.g, c.b, 1]; };
export class Decals {
  constructor(gl, q, vec) {
    this.gl = gl; this.q = q; this.scene = new THREE.Scene(); this.cam = new THREE.Camera(); this.unis = { vb: { value: new THREE.Vector4() }, mpp: { value: 1 }, uNoise: U.uNoise, uSnow: U.uSnow, uSeason: U.uSeason };
    this.mat = new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: VS, fragmentShader: FS, uniforms: this.unis, depthTest: false, depthWrite: false, transparent: true, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor });
{ const n = q.decal, r = this.rt = new THREE.WebGLRenderTarget(n, n, { count: 2, depth: 4, depthBuffer: false }); r.isWebGLArrayRenderTarget = true;
      r.textures = [0, 1].map(() => { const t = new THREE.DataArrayTexture(null, n, n, 4); t.isRenderTargetTexture = true; t.renderTarget = r; t.flipY = false; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.anisotropy = 8; return t; }); DEC.uDA.value = r.textures[0]; DEC.uWA.value = r.textures[1]; }
    this.items = []; this.dirty = [1, 1, 1, 1]; this.at = [0, 0, 0, 0]; this.tick = 1; this.gr = new Ground(this.scene, this.unis.vb, this.unis.mpp, q); this.gr.on = b => this.touch(b, 2);
    this.build(vec);
  }
  add(b, order, lv = 3, box = null) { if (!b.i.length) return; const m = new THREE.Mesh(b.geo(), this.mat); m.frustumCulled = false; m.renderOrder = order; m.matrixAutoUpdate = false; if (!box) { box = [1e9, 1e9, -1e9, -1e9]; for (let i = 0; i < b.p.length; i += 3) { box[0] = Math.min(box[0], b.p[i]); box[1] = Math.min(box[1], b.p[i + 1]); box[2] = Math.max(box[2], b.p[i]); box[3] = Math.max(box[3], b.p[i + 1]); } } this.scene.add(m); const it = { m, box, lv }; this.items.push(it); this.touch(box, lv); return it; }
  remove(it) { if (!it) return; this.scene.remove(it.m); it.m.geometry.dispose(); this.items.splice(this.items.indexOf(it), 1); this.touch(it.box, it.lv); }
  touch(b, lv) { for (let i = 0; i <= lv; i++) { const c = DEC.uDB.value[i], h = c.z / 2; if (b[0] < c.x + h && b[2] > c.x - h && b[1] < c.y + h && b[3] > c.y - h) this.dirty[i] = 1; } }
  build({ areas, streams }) {
    const wa = new Batch(), la = new Batch(), sp = new Batch();
    const C = { 2: '#c5beae', 3: '#97a281', 4: '#6f8a4d', 5: '#6b6d70', 6: '#8b8a86', 11: '#7c8a58', 12: '#97a281', 13: '#a4573f', 14: '#a9a297', 15: '#c8c2b3', 16: '#cfc7b4', 17: '#a0a58a' };
    const size = P => { let s = 0; for (let i = 0, j = P.length - 1; i < P.length; j = i++) s += P[j][0] * P[i][1] - P[i][0] * P[j][1]; return Math.abs(s / 2); };
    for (const a of areas) { if (a.k < 2) { if (size(a.P) < 7000) wa.poly(a.P, [0, 0, 0, 0], 2, a.h); continue; } if (a.k === 13) { sp.ribbon([...a.P, a.P[0]], 2.7, [.27, .085, .055, .95], 0); sp.ribbon([...a.P, a.P[0]], .06, [.62, .60, .57, 1], 9, .06); continue; } /* 달리기 길 */ if (a.k === 3) { sp.poly(a.P, a.s === 1 ? col('#97a281') : a.s === 3 ? col('#3f7f8d') : a.s === 2 ? col('#c2b8a4') : col('#a0a58a'), 0, a.h); continue; } if (C[a.k] && ![6, 4, 11].includes(a.k)) la.poly(a.P, col(C[a.k]).map((v, i) => i === 3 ? ({ 2: .14, 5: .75, 13: .85, 14: .5, 15: .3, 16: .3 }[a.k] || .2) : v), 0, a.h); }
    for (const s of streams) { const h = s.k ? 3.6 : 1.4; wa.ribbon(s.P, h, [0, 0, 0, 0], 2, h); }
    this.add(la, 1); this.add(sp, 2); this.add(wa, 3);
    // 길: 8km 칸으로 나누고, 작은 길부터 큰 길 순서로
    const cells = new Map();
    for (const r of roads.seg) { if (r.ring) { r.w = r.ring.w; continue; } if (r.f & 3) continue; const c = r.k, p = r.P[r.P.length >> 1], key = Math.floor((p[0] - W.x0) / 6600) + ',' + Math.floor((p[1] - W.z0) / 6600) + ',' + (c >= 10 && c < 15 ? 0 : c >= 8 && c !== 15 ? 1 : c >= 5 && c !== 15 ? 2 : c === 15 ? 5 : c >= 2 ? 3 : 4); let b = cells.get(key); if (!b) cells.set(key, b = new Batch());
      const one = !!(r.f & 4), w = r.w0 || (one && c < 5 ? RW[c] : c < 2 ? RW[c] * 1.5 : c < 4 ? RW[c] * 1.15 : RW[c]) * (r.f & 16 ? .75 : 1) * (r.f & 32 ? .7 : 1); r.w = w; b.ribbon(r.P, w / 2, [0, c < 8 ? 1 : 0, one ? 0 : 1, 1], 1, w / 2 + c * 100); }
    for (const [k, b] of cells) { const o = +k.split(',')[2]; this.add(b, 5 + o, o < 2 ? 2 : 3); }
  }
  // 시내 큰길의 보도와 건널목. town(x,z): 둘레 100m의 건물 수
  walks(town, skip) {
    const cells = new Map(), g = (x, z) => { const k = Math.floor((x - W.x0) / 3300) + ',' + Math.floor((z - W.z0) / 3300); let b = cells.get(k); if (!b) cells.set(k, b = [new Batch(), new Batch(), new Batch()]); return b; }, key = p => Math.round(p[0] / 2) + ',' + Math.round(p[1] / 2), E = new Map(), R = roads.seg.filter(r => r.k < 8 && !(r.f & 3) && r.w && !r.ring); let nw = 0, nc = 0;
    for (const r of R) for (const [a, b] of [[0, 1], [r.P.length - 1, r.P.length - 2]]) { const q = key(r.P[a]); if (!E.has(q)) E.set(q, []); E.get(q).push([r, r.P[a], r.P[b]]); }
    const twin = this.medians(g);
    for (const r of R) { if (r.k < 1 || r.k > 4 || r.w < 6.4) continue; const p = r.P[r.P.length >> 1]; if (town(p[0], p[1]) < 11) continue; r.town = 1; const h = r.w / 2, W2 = h + 2.3; g(p[0], p[1])[0].ribbon(r.P, W2, [W2, (r.nm % 97) / 97, r.k < 4 ? 1 : 0, 1], 7, twin.has(r) ? -h : h); nw++; }
    for (const L of E.values()) { if (L.length < 3 || skip?.(L[0][1][0], L[0][1][1], 24)) continue; for (const [r, a, b] of L) { if (!r.town) continue; let o = 0; for (const [q] of L) if (q !== r) o = Math.max(o, q.w / 2); o += 2.2; const l = Math.hypot(b[0] - a[0], b[1] - a[1]); if (l < o + 9) continue; const ux = (b[0] - a[0]) / l, uz = (b[1] - a[1]) / l, h = r.w / 2 - .5, B = g(a[0], a[1])[1], at = (s, t) => [a[0] + ux * s - uz * t, a[1] + uz * s + ux * t], q = (s0, s1, t0, t1, k, u) => { const i = [at(s0, t0), at(s0, t1), at(s1, t1), at(s1, t0)].map((p, j) => B.v(p[0], p[1], [.62, .62, .62, .9], [(j === 1 || j === 2 ? t1 : t0) / u, 0, k])); B.i.push(i[0], i[1], i[2], i[0], i[2], i[3]); }; q(o, o + 3.6, -h, h, 6, .9); q(o + 5, o + 5.35, r.f & 4 ? -h : 0, h, 0, 1); nc++; } }
    for (const [w, c, m] of cells.values()) { this.add(w, 4, 1); this.add(m, 6.5, 1); this.add(c, 11, 1); } return [nw, nc];
  }
  // 가운데가 나뉜 큰길: 마주 보는 두 찻길 사이에 잔디 띠를 깐다. 한쪽 길이 왼쪽 절반씩 맡는다
  medians(g) {
    const twin = new Set(), H = new Map(), key = (x, z) => Math.floor(x / 14) * 1e5 + Math.floor(z / 14), D = roads.seg.filter(r => r.f & 4 && r.k < 5 && !r.ring && !(r.f & 3) && r.w > 4.5), walk = (r, f) => { let L = 0, nx = 0; const P = r.P; for (let i = 1; i < P.length; i++) { const a = P[i - 1], b = P[i], l = Math.hypot(b[0] - a[0], b[1] - a[1]); if (l < .05) continue; const ux = (b[0] - a[0]) / l, uz = (b[1] - a[1]) / l; for (; nx <= L + l; nx += 4) f(a[0] + ux * (nx - L), a[1] + uz * (nx - L), ux, uz); L += l; } const n = P.length, a = P[n - 2], b = P[n - 1], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; f(b[0], b[1], (b[0] - a[0]) / l, (b[1] - a[1]) / l); };
    for (const r of D) walk(r, (x, z, ux, uz) => { const k = key(x, z), q = [x, z, ux, uz, r]; H.get(k)?.push(q) || H.set(k, [q]); });
    for (const r of D) { let run = [], hit = 0, all = 0; const done = () => { if (run.length > 1) { const B = g(run[0][0], run[0][1])[2], lawn = run.reduce((s, q) => s + q[4], 0) / run.length > .75; let pr = -1; for (const [x, z, nx, nz, w] of run) { const i = B.v(x, z, lawn ? [1, 1, 1, 1] : [.40, .385, .36, 1], [x / .5, z / .5, lawn ? 8 : 5]); B.v(x + nx * w, z + nz * w, lawn ? [1, 1, 1, 1] : [.40, .385, .36, 1], [(x + nx * w) / .5, (z + nz * w) / .5, lawn ? 8 : 5]); if (pr >= 0) B.i.push(pr, pr + 1, i, pr + 1, i + 1, i); pr = i; } B.ribbon(run.map(q => [q[0] + q[2] * .1, q[1] + q[3] * .1]), .14, [.60, .59, .56, 1], 9, .14); } run = []; };
      walk(r, (x, z, ux, uz) => { all++; const nx = uz, nz = -ux; let b = null, bd = 27; const i = Math.floor(x / 14), j = Math.floor(z / 14); for (let a = -2; a < 3; a++) for (let c = -2; c < 3; c++) for (const q of H.get((i + a) * 1e5 + j + c) || []) { if (q[4] === r || q[2] * ux + q[3] * uz > -.86) continue; const dx = q[0] - x, dz = q[1] - z, s = dx * nx + dz * nz, t = Math.abs(dx * ux + dz * uz); if (s < 2 || t > 3.2 || s > bd) continue; bd = s; b = q; } const gap = b ? bd - r.w / 2 - b[4].w / 2 : -1; if (b) hit++; if (gap > .5 && gap < 15) run.push([x + nx * r.w / 2, z + nz * r.w / 2, nx, nz, gap / 2 + .05]); else done(); }); done(); if (hit > all * .6) twin.add(r); }
    return twin;
  }
  // 보는 거리(D)에 맞춰 세 장의 크기를 정한다. 가까이서는 촘촘히, 멀리서는 넓게
  sizes(D) { const n = this.q.decal, k = Math.log(clamp(D, 40, 60000)) / Math.log(1.6); if (this.k === undefined || Math.abs(k - this.k) > .7) this.k = Math.round(k * 2) / 2; const d = 1.6 ** this.k, a = clamp(d * 1.25, 140, n * 3), c = clamp(d * 14, 7000, n * 9), b = Math.min(Math.sqrt(a * c), n * 5); SZ[0] = a; SZ[1] = b; SZ[2] = c; }
  // 가운데가 충분히 움직였으면 그 배율만 다시 그린다
  update(fx, fz, budget = 1, D = 1000, fade = 0) {
    this.sizes(D); const B = DEC.uDB.value; for (let i = 0; i < 4; i++) { const s = SZ[i], x = i === 3 ? W.x0 + W.S / 2 : fx, z = i === 3 ? W.z0 + W.S / 2 : fz; if (B[i].z !== s || Math.abs(B[i].x - x) > s * .16 || Math.abs(B[i].y - z) > s * .16) this.dirty[i] = 2; else if (fade && i < 3) this.dirty[i] ||= 1; }
    this.gr.need(fx, fz, [0, 1, 2].map(i => ({ x: fx, z: fz, s: SZ[i] * 1.16, mpp: SZ[i] / this.q.decal })));
    let done = 0; while (done < budget) { let i = -1; for (let j = 3; j >= 0; j--) if (this.dirty[j] && (i < 0 || this.at[j] < this.at[i])) i = j; if (i < 0) break; const mpp = SZ[i] / this.q.decal, g = mpp * 32; const x = i === 3 ? W.x0 + W.S / 2 : Math.round(fx / g) * g, z = i === 3 ? W.z0 + W.S / 2 : Math.round(fz / g) * g; if (this.dirty[i] === 2) B[i].set(x, z, SZ[i]); this.render(i, B[i]); this.dirty[i] = 0; this.at[i] = this.tick++; done++; } return done;
  }
  render(i, b) { const { gl, unis } = this, hs = b.z / 2; unis.vb.value.set(b.x, b.y, b.z, b.z); unis.mpp.value = b.z / this.q.decal; this.gr.show(b, unis.mpp.value, i); for (const it of this.items) it.m.visible = it.lv >= i && it.box[0] < b.x + hs && it.box[2] > b.x - hs && it.box[1] < b.y + hs && it.box[3] > b.y - hs; const c = gl.getClearColor(new THREE.Color()), a = gl.getClearAlpha(); gl.setClearColor(0, 0); gl.setRenderTarget(this.rt, i); gl.clear(); gl.render(this.scene, this.cam); gl.setRenderTarget(null); gl.setClearColor(c, a); }
}
