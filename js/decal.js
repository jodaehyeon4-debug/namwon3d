// 위에서 내려다본 고운 땅 그림(길, 물, 마당, 시설 바닥)을 여러 배율로 그려 지형에 입힌다
import { THREE, U, W, bin, json, clamp } from './core.js';
// 배율 네 장을 겹친 그림 한 묶음(배열)으로 둔다. 실제 그래픽 카드는 셰이더 하나에 그림 16장까지만 쓸 수 있어, 따로따로 두면 땅이 통째로 안 그려진다
export const DEC = { uDA: { value: null }, uWA: { value: null },
  uDB: { value: [0, 1, 2, 3].map(() => new THREE.Vector3(1e9, 0, 1)) }, uTr: { value: 1000 }, uFlood: { value: 0 }, uSnowF: { value: 0 }, uNrmD: { value: 1 }, uRefl: { value: null }, uReflM: { value: new THREE.Matrix4() }, uReflY: { value: -1e4 }, uReflOn: { value: 0 } };
export const DEC_GLSL = `precision highp sampler2DArray;uniform sampler2DArray uDA,uWA;uniform sampler2D uRefl;uniform vec3 uDB[4];uniform mat4 uReflM;uniform float uTr,uFlood,uSnowF,uNrmD,uReflY,uReflOn;float gFl=0.;vec3 gR=vec3(0.,1.,0.);
 void decal(vec2 p,out vec4 c,out vec4 w){c=vec4(0.);w=vec4(0.);vec2 dx=dFdx(p),dy=dFdy(p);float k=1.;
  #define DL(i) if(k>.001){vec2 u=(p-uDB[i].xy)/uDB[i].z;float e=max(abs(u.x),abs(u.y));if(e<.495){float a=k*(1.-smoothstep(.44,.49,e));c+=textureGrad(uDA,vec3(u+.5,float(i)),dx/uDB[i].z,dy/uDB[i].z)*a;w+=textureGrad(uWA,vec3(u+.5,float(i)),dx/uDB[i].z,dy/uDB[i].z)*a;k-=a;}}
  DL(0) DL(1) DL(2) DL(3)}`;
const SZ = [560, 2300, 9200, 56000], HI = [560, 2300, 9200, 56000], LOW = [140, 700, 4600, 56000], MID = [280, 1200, 7000, 56000];
const RW = [11, 9.5, 8.5, 9.5, 7.5, 5.2, 5, 5, 3.8, 3, 1.4, 1.8, 2, 2.2, 5, 5.2, 4]; // 등급별 너비(m)
const VS = `precision highp float;in vec3 position;in vec4 color;in vec4 uvw;out vec4 c;out vec4 u;out vec2 wp;uniform vec4 vb;void main(){c=color;u=uvw;wp=position.xy;gl_Position=vec4((position.xy-vb.xy)/vb.zw*2.,0.,1.);}`;
const FS = `precision highp float;in vec4 c;in vec4 u;in vec2 wp;layout(location=0) out vec4 o0;layout(location=1) out vec4 o1;uniform float mpp,uSnow;uniform sampler2D uNoise;
 float bx(float x,float w){float a=max(mpp*.7,.03);return smoothstep(w+a,w-a*.3,abs(x))*min(1.,w*2.6/mpp);}
 void main(){float k=u.z;vec3 col=c.rgb;float a=c.a;vec4 w=vec4(0.);vec4 n=texture(uNoise,wp*.09),m=texture(uNoise,wp*.9);
  if(k<.5){col*=.85+.3*n.b;}                                             // 그냥 면
  else if(k<1.5){                                                         // 도로  u.x=가로(m) u.y=세로(m) u.w=반너비+등급*100
   float cls=floor(u.w/100.),hw=u.w-cls*100.,x=u.x,y=u.y;float ed=hw-abs(x);a*=smoothstep(-.1,max(mpp,.25),ed);
   if(cls<9.){col=vec3(.052,.054,.058)*(.8+.4*n.b)*(.9+.2*m.r);col=mix(col,vec3(.075),.4*n.r);
     vec3 wh=vec3(.62),ye=vec3(.62,.40,.05);bool one=u.w<0.;
     if(cls<5.){float e=bx(ed-.45,.075);col=mix(col,wh,e*.85);float two=c.b;               // c.b=1 이면 양방향(가운데 노란 두 줄)
       if(two>.5){col=mix(col,ye,max(bx(x-.14,.06),bx(x+.14,.06))*.9);if(cls<3.5&&hw>5.5){float d=step(fract(y/8.),.38);col=mix(col,wh,bx(abs(x)-hw*.5,.06)*d*.8);}}
       else{float d=step(fract(y/(cls<1.5?16.:8.)),.4);col=mix(col,wh,bx(x,.065)*d*.85);}}
     else if(cls<7.&&hw>2.4&&c.b>.5){col=mix(col,ye,bx(x,.05)*.55*step(fract(y/6.),.5));}
     w.g=exp(-pow(abs(fract(y/34.)-.5)*34./7.,2.))*step(cls,6.5)*.9*c.g;}
   else if(cls<10.){float ru=smoothstep(.25,.0,abs(abs(x)-.75)-.28);col=mix(vec3(.17,.165,.10),vec3(.25,.215,.165),clamp(ru+c.g,0.,1.))*(.75+.5*n.b);a*=.55+.45*ru;}
   else if(cls<15.){col=(cls==12.?vec3(.27,.255,.23)*(.75+.35*step(.5,fract(y*1.6))):vec3(.22,.19,.15))*(.8+.4*n.b);a*=.8;}
   else {col=vec3(.17,.155,.14)*(.6+.8*m.b);float t=step(fract(y/.65),.4)*step(abs(x),1.25)*(1.-smoothstep(.2,.6,mpp));col=mix(col,vec3(.30,.29,.27),t*.8);col=mix(col,vec3(.36,.33,.31),max(bx(x-.72,.05),bx(x+.72,.05)));}
   col=mix(col,vec3(.6),uSnow*.55*n.r);}
  else if(k<2.5){w.r=1.;a=0.;col=vec3(0.);}                               // 물
  else if(k<3.5){float d=length(u.xy);a*=1.-smoothstep(u.w,1.,d);col*=.8+.4*n.b;}        // 둥근 얼룩
  else if(k<4.5){float d=u.x;a*=smoothstep(0.,1.,d);col*=.8+.4*n.b;}      // 가장자리로 옅어지는 띠
  else if(k<5.5){col*=.92+.16*m.b;float g=max(step(fract(u.x),.06),step(fract(u.y),.06))*(1.-smoothstep(.1,.35,mpp));col*=1.-g*.35;}   // 돌바닥
  else if(k<6.5){float s=step(fract(u.x),.5);col=vec3(.62)*s;a*=s*.85;}    // 줄무늬(건널목)
  o0=vec4(col*a,a);o1=vec4(w.rgb,k>1.5&&k<2.5?1.:a);}`;
export class Batch { // 2차원 도형 모음
  constructor() { this.p = []; this.c = []; this.u = []; this.i = []; }
  v(x, z, c, u) { this.p.push(x, z, 0); this.c.push(c[0], c[1], c[2], c[3] ?? 1); this.u.push(u[0], u[1], u[2], u[3] || 0); return this.p.length / 3 - 1; }
  poly(pts, col, kind = 0, holes = [], uv = 1) { const s = pts.map(p => new THREE.Vector2(p[0], p[1])), h = holes.map(q => q.map(p => new THREE.Vector2(p[0], p[1]))), f = THREE.ShapeUtils.triangulateShape(s, h), all = [...pts, ...holes.flat()], b = this.p.length / 3; for (const p of all) this.v(p[0], p[1], col, [p[0] * uv, p[1] * uv, kind]); for (const t of f) this.i.push(b + t[0], b + t[1], b + t[2]); return this; }
  ribbon(P, hw, col, kind, w3 = 0, y0 = 0) { let L = y0, pa = -1; for (let i = 0; i < P.length; i++) { const p = P[i], a = P[Math.max(0, i - 1)], b = P[Math.min(P.length - 1, i + 1)]; let d1x = p[0] - a[0], d1z = p[1] - a[1], d2x = b[0] - p[0], d2z = b[1] - p[1]; const l1 = Math.hypot(d1x, d1z), l2 = Math.hypot(d2x, d2z); if (l1) { d1x /= l1; d1z /= l1; } if (l2) { d2x /= l2; d2z /= l2; } if (!l1) { d1x = d2x; d1z = d2z; } if (!l2) { d2x = d1x; d2z = d1z; } let tx = d1x + d2x, tz = d1z + d2z, tl = Math.hypot(tx, tz) || 1; tx /= tl; tz /= tl; const k = Math.min(1 / Math.max(tx * d1x + tz * d1z, .35), 2); L += l1; const nx = -tz * hw * k, nz = tx * hw * k; const q = this.v(p[0] + nx, p[1] + nz, col, [hw, L, kind, w3]); this.v(p[0] - nx, p[1] - nz, col, [-hw, L, kind, w3]); if (i) this.i.push(pa, pa + 1, q, pa + 1, q + 1, q); pa = q; } return this; }
  blob(x, z, r, col, soft = .3) { const b = this.v(x - r, z - r, col, [-1, -1, 3, soft]); this.v(x + r, z - r, col, [1, -1, 3, soft]); this.v(x + r, z + r, col, [1, 1, 3, soft]); this.v(x - r, z + r, col, [-1, 1, 3, soft]); this.i.push(b, b + 1, b + 2, b, b + 2, b + 3); return this; }
  geo() { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(this.p), 3)); g.setAttribute('color', new THREE.BufferAttribute(new Float32Array(this.c), 4)); g.setAttribute('uvw', new THREE.BufferAttribute(new Float32Array(this.u), 4)); g.setIndex(this.p.length > 196600 ? new THREE.BufferAttribute(new Uint32Array(this.i), 1) : new THREE.BufferAttribute(new Uint16Array(this.i), 1)); return g; }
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
    this.gl = gl; this.q = q; this.scene = new THREE.Scene(); this.cam = new THREE.Camera(); this.unis = { vb: { value: new THREE.Vector4() }, mpp: { value: 1 }, uNoise: U.uNoise, uSnow: U.uSnow };
    this.mat = new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: VS, fragmentShader: FS, uniforms: this.unis, depthTest: false, depthWrite: false, transparent: true, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor });
{ const n = q.decal, r = this.rt = new THREE.WebGLRenderTarget(n, n, { count: 2, depth: 4, depthBuffer: false }); r.isWebGLArrayRenderTarget = true;
      r.textures = [0, 1].map(() => { const t = new THREE.DataArrayTexture(null, n, n, 4); t.isRenderTargetTexture = true; t.renderTarget = r; t.flipY = false; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.anisotropy = 8; return t; }); DEC.uDA.value = r.textures[0]; DEC.uWA.value = r.textures[1]; }
    this.items = []; this.dirty = [1, 1, 1, 1];
    this.build(vec);
  }
  add(b, order, lv = 3, box = null) { if (!b.i.length) return; const m = new THREE.Mesh(b.geo(), this.mat); m.frustumCulled = false; m.renderOrder = order; m.matrixAutoUpdate = false; if (!box) { box = [1e9, 1e9, -1e9, -1e9]; for (let i = 0; i < b.p.length; i += 3) { box[0] = Math.min(box[0], b.p[i]); box[1] = Math.min(box[1], b.p[i + 1]); box[2] = Math.max(box[2], b.p[i]); box[3] = Math.max(box[3], b.p[i + 1]); } } this.scene.add(m); const it = { m, box, lv }; this.items.push(it); this.touch(box, lv); return it; }
  remove(it) { if (!it) return; this.scene.remove(it.m); it.m.geometry.dispose(); this.items.splice(this.items.indexOf(it), 1); this.touch(it.box, it.lv); }
  touch(b, lv) { for (let i = 0; i <= lv; i++) { const c = DEC.uDB.value[i], h = c.z / 2; if (b[0] < c.x + h && b[2] > c.x - h && b[1] < c.y + h && b[3] > c.y - h) this.dirty[i] = 1; } }
  build({ areas, streams }) {
    const wa = new Batch(), la = new Batch(), sp = new Batch();
    const C = { 2: '#c5beae', 3: '#97a281', 4: '#6f8a4d', 5: '#6b6d70', 6: '#8b8a86', 11: '#7c8a58', 12: '#97a281', 13: '#a4573f', 14: '#a9a297', 15: '#c8c2b3', 16: '#cfc7b4', 17: '#a0a58a' };
    for (const a of areas) { if (a.k < 2) { wa.poly(a.P, [0, 0, 0, 0], 2, a.h); continue; } if (a.k === 3) { sp.poly(a.P, a.s === 1 ? col('#97a281') : a.s === 3 ? col('#3f7f8d') : a.s === 2 ? col('#c2b8a4') : col('#a0a58a'), 0, a.h); continue; } if (C[a.k] && ![6, 4, 11].includes(a.k)) la.poly(a.P, col(C[a.k]).map((v, i) => i === 3 ? (a.k === 12 ? .5 : .85) : v), 0, a.h); if (a.k === 4) la.poly(a.P, [...col('#97a281').slice(0, 3), .45], 0, a.h); }
    for (const s of streams) wa.ribbon(s.P, s.k ? 9 : 1.7, [0, 0, 0, 0], 2);
    this.add(la, 1); this.add(sp, 2); this.add(wa, 3);
    // 길: 8km 칸으로 나누고, 작은 길부터 큰 길 순서로
    const cells = new Map();
    for (const r of roads.seg) { if (r.f & 3) continue; const c = r.k, p = r.P[r.P.length >> 1], key = Math.floor((p[0] - W.x0) / 6600) + ',' + Math.floor((p[1] - W.z0) / 6600) + ',' + (c >= 10 && c < 15 ? 0 : c >= 8 && c !== 15 ? 1 : c >= 5 && c !== 15 ? 2 : c === 15 ? 5 : c >= 2 ? 3 : 4); let b = cells.get(key); if (!b) cells.set(key, b = new Batch());
      const one = !!(r.f & 4), w = (one && c < 5 ? RW[c] : c < 2 ? RW[c] * 1.5 : c < 4 ? RW[c] * 1.15 : RW[c]) * (r.f & 16 ? .75 : 1) * (r.f & 32 ? .7 : 1); r.w = w; b.ribbon(r.P, w / 2, [0, c < 8 ? 1 : 0, one ? 0 : 1, 1], 1, w / 2 + c * 100); }
    for (const [k, b] of cells) { const o = +k.split(',')[2]; this.add(b, 5 + o, o < 2 ? 2 : 3); }
  }
  // 가운데가 충분히 움직였으면 그 배율만 다시 그린다
  update(fx, fz, budget = 1, h = 0) {
    for (let i = 0; i < 4; i++) SZ[i] = (h < 45 ? LOW : h < 130 ? MID : HI)[i]; const B = DEC.uDB.value; for (let i = 0; i < 4; i++) { const s = SZ[i], x = i === 3 ? W.x0 + W.S / 2 : fx, z = i === 3 ? W.z0 + W.S / 2 : fz; if (B[i].z !== s || Math.abs(B[i].x - x) > s * .16 || Math.abs(B[i].y - z) > s * .16) this.dirty[i] = 2; }
    let done = 0; for (let i = 3; i >= 0; i--) { if (!this.dirty[i] || done >= budget) continue; const mpp = SZ[i] / this.q.decal, g = mpp * 32; const x = i === 3 ? W.x0 + W.S / 2 : Math.round(fx / g) * g, z = i === 3 ? W.z0 + W.S / 2 : Math.round(fz / g) * g; if (this.dirty[i] === 2) B[i].set(x, z, SZ[i]); this.render(i, B[i]); this.dirty[i] = 0; done++; } return done;
  }
  render(i, b) { const { gl, unis } = this, hs = b.z / 2; unis.vb.value.set(b.x, b.y, b.z, b.z); unis.mpp.value = b.z / this.q.decal; for (const it of this.items) it.m.visible = it.lv >= i && it.box[0] < b.x + hs && it.box[2] > b.x - hs && it.box[1] < b.y + hs && it.box[3] > b.y - hs; const c = gl.getClearColor(new THREE.Color()), a = gl.getClearAlpha(); gl.setClearColor(0, 0); gl.setRenderTarget(this.rt, i); gl.clear(); gl.render(this.scene, this.cam); gl.setRenderTarget(null); gl.setClearColor(c, a); }
}
