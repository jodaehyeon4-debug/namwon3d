// 해·하늘·구름·별, 지형 그림자, 마지막 화면 보정
import { THREE, U, GLSL, mat, W, clamp, lerp, smooth } from './core.js';
const R0 = 6371000, RT = R0 + 60000, bR = [5.8e-6, 13.5e-6, 33.1e-6], bM = 5e-6, bO = [.65e-6, 1.88e-6, .085e-6];
export const fsq = (() => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3)); return g; })();
const oc = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
export function pass(gl, m, rt, vp) { const s = pass.s ||= new THREE.Scene(); if (!pass.m) { pass.m = new THREE.Mesh(fsq, m); pass.m.frustumCulled = false; s.add(pass.m); } pass.m.material = m; gl.setRenderTarget(rt); gl.render(s, oc); gl.setRenderTarget(null); }
export const QVS = 'in vec3 position;out vec2 v;void main(){v=position.xy*.5+.5;gl_Position=vec4(position.xy,1.,1.);}';

// 해의 위치: 날짜와 시각 → 방향
export function sunAt(day, hour) {
  const la = 35.41 * Math.PI / 180, d = 23.45 * Math.PI / 180 * Math.sin(2 * Math.PI * (284 + day) / 365);
  const B = 2 * Math.PI * (day - 81) / 364, eot = (9.87 * Math.sin(2 * B) - 7.53 * Math.cos(B) - 1.5 * Math.sin(B)) / 60;
  const h = (hour + (127.378 - 135) / 15 + eot - 12) * Math.PI / 12;
  const sy = Math.sin(la) * Math.sin(d) + Math.cos(la) * Math.cos(d) * Math.cos(h);
  return new THREE.Vector3(-Math.cos(d) * Math.sin(h), sy, -(Math.cos(la) * Math.sin(d) - Math.sin(la) * Math.cos(d) * Math.cos(h))).normalize();
}
function depthTo(r, mu, out) { // 공기 두께(레일리, 먼지, 오존)
  const b = r * mu, disc = b * b - r * r + RT * RT, gr = b * b - r * r + R0 * R0; if (mu < 0 && gr > 0) { out[0] = 1e12; out[1] = 1e12; out[2] = 0; return; }
  const L = -b + Math.sqrt(disc), n = 18; let x = 0, y = 0, o = 0;
  for (let i = 0; i < n; i++) { const u0 = (i / n) ** 2 * L, u1 = ((i + 1) / n) ** 2 * L, t = (u0 + u1) / 2, h = Math.sqrt(r * r + t * t + 2 * r * mu * t) - R0, w = u1 - u0; x += Math.exp(-h / 8000) * w; y += Math.exp(-h / 1200) * w; o += Math.max(0, 1 - Math.abs(h - 25000) / 15000) * w; }
  out[0] = x; out[1] = y; out[2] = o;
}
const LW = 48, LH = 64, lut = new Float32Array(LW * LH * 4), half = new Uint16Array(LW * LH * 4);
let lutTex = null, TT = null;
function buildT() { const nh = 24, nm = 64; TT = { nh, nm, d: new Float32Array(nh * nm * 3) }; const o = [0, 0, 0]; for (let i = 0; i < nh; i++) for (let j = 0; j < nm; j++) { const h = 60000 * (i / (nh - 1)) ** 2, mu = -0.25 + 1.25 * (j / (nm - 1)) ** 1.6; depthTo(R0 + h + 1, mu, o); for (let c = 0; c < 3; c++) TT.d[(i * nm + j) * 3 + c] = Math.exp(-(bR[c] * o[0] + bM * 1.1 * o[1] + bO[c] * o[2])); } }
function Tr(h, mu, out) { const { nh, nm, d } = TT, a = clamp(Math.sqrt(h / 60000) * (nh - 1), 0, nh - 1.001), b = clamp(((mu + .25) / 1.25), 0, 1) ** (1 / 1.6) * (nm - 1), i = a | 0, j = Math.min(b | 0, nm - 2), u = a - i, v = b - j, k = (i * nm + j) * 3; for (let c = 0; c < 3; c++) out[c] = (d[k + c] * (1 - u) + d[k + nm * 3 + c] * u) * (1 - v) + (d[k + 3 + c] * (1 - u) + d[k + nm * 3 + 3 + c] * u) * v; }
export const env = { sun: new THREE.Vector3(), el: 0, night: 0, exposure: 1 };
export function updateSky(day, hour, camY, haze, weather) {
  if (!TT) buildT();
  const s = sunAt(day, hour); env.sun.copy(s); env.el = Math.asin(s.y) * 180 / Math.PI;
  const E = 20, az = Math.atan2(s.z, s.x), cy = clamp(camY, 100, 3500), r = R0 + cy, T = [0, 0, 0], up = [0, 0, 0], acc = [0, 0, 0], od = [0, 0, 0]; let wsum = 0;
  const g = .78, over = weather === 'rain' || weather === 'snow' ? 1 : weather === 'cloud' ? .6 : 0;
  for (let y = 0; y < LH; y++) {
    const v = y / (LH - 1) * 2 - 1, e = Math.sign(v) * v * v * Math.PI / 2, dy = Math.sin(e), dh = Math.cos(e);
    for (let x = 0; x < LW; x++) {
      const A = x / (LW - 1) * Math.PI, dx = Math.cos(az + A) * dh, dz = Math.sin(az + A) * dh, mu = dx * s.x + dy * s.y + dz * s.z;
      const b = r * dy, disc = b * b - r * r + RT * RT, gd = b * b - r * r + R0 * R0; let L = -b + Math.sqrt(disc); if (dy < 0 && gd > 0) L = -b - Math.sqrt(gd);
      const pR = 3 / (16 * Math.PI) * (1 + mu * mu), pM = 3 / (8 * Math.PI) * (1 - g * g) * (1 + mu * mu) / ((2 + g * g) * Math.pow(1 + g * g - 2 * g * mu, 1.5));
      let c0 = 0, c1 = 0, c2 = 0; od[0] = od[1] = od[2] = 0; const n = 22;
      for (let i = 0; i < n; i++) {
        const u0 = (i / n) ** 2 * L, u1 = ((i + 1) / n) ** 2 * L, t = (u0 + u1) / 2, w = u1 - u0, rr = Math.sqrt(r * r + t * t + 2 * r * dy * t), h = Math.max(rr - R0, 0), rR = Math.exp(-h / 8000) * w, rM = Math.exp(-h / 1200) * w * haze;
        const smu = (r * s.y + t * mu) / rr; Tr(h, smu, T); const ms = .085 * smooth(-.18, .25, smu);
        for (let c = 0; c < 3; c++) { const ex = Math.exp(-(bR[c] * (od[0] + rR * .5) + bM * 1.1 * (od[1] + rM * .5))); const q = E * ex * (T[c] * (bR[c] * rR * pR + bM * rM * pM) + ms * (T[c] * .5 + .35 * [.9, 1, 1.15][c]) * (bR[c] * rR + bM * rM)); if (c === 0) c0 += q; else if (c === 1) c1 += q; else c2 += q; }
        od[0] += rR; od[1] += rM;
      }
      const nb = env.el < 2 ? smooth(2, -10, env.el) : 0; c0 += nb * .010 * (1.15 - .5 * dy); c1 += nb * .015 * (1.15 - .5 * dy); c2 += nb * .030 * (1.15 - .4 * dy);
      if (over) { const l = (c0 * .3 + c1 * .5 + c2 * .2), k = over * .9, gy = lerp(.75, 1.1, Math.max(dy, 0)); c0 = lerp(c0, l * .93 * gy, k); c1 = lerp(c1, l * .98 * gy, k); c2 = lerp(c2, l * 1.06 * gy, k); }
      const k = (y * LW + x) * 4; lut[k] = c0; lut[k + 1] = c1; lut[k + 2] = c2; lut[k + 3] = 1;
      if (dy > 0) { const ww = dh * dy * Math.abs(v); up[0] += c0 * ww; up[1] += c1 * ww; up[2] += c2 * ww; wsum += ww; }
    }
  }
  for (let i = 0; i < lut.length; i++) half[i] = THREE.DataUtils.toHalfFloat(Math.min(lut[i], 60000));
  if (!lutTex) { lutTex = new THREE.DataTexture(half, LW, LH, THREE.RGBAFormat, THREE.HalfFloatType); lutTex.minFilter = lutTex.magFilter = THREE.LinearFilter; U.uSky.value = lutTex; }
  lutTex.needsUpdate = true;
  Tr(300, s.y, T); const night = smooth(-1, -9, env.el); env.night = night; const day0 = smooth(-1.2, 1.5, env.el);
  const cut = 1 - over * .82, sc = [T[0] * E * cut * day0, T[1] * E * cut * day0, T[2] * E * cut * day0];
  if (day0 <= 0) { const m = new THREE.Vector3(-.42, .72, -.38).normalize(); U.uSun.value.copy(m); U.uSunC.value.set(.075, .10, .16).multiplyScalar(night * (1 - over * .7)); }
  else { U.uSun.value.copy(s); if (s.y < .02) U.uSun.value.setY(.02).normalize(); U.uSunC.value.set(...sc).multiplyScalar(1 / Math.PI * 1.0); }
  U.uSunAz.value = az; const a = up.map(c => c / wsum); U.uUp.value.set(a[0] * 2.12, a[1] * 1.96, a[2] * 1.68); const gl = U.uSunC.value, gy = Math.max(U.uSun.value.y, 0);
  U.uDown.value.set((gl.x * gy + a[0]) * .15, (gl.y * gy + a[1]) * .145, (gl.z * gy + a[2]) * .12);
  U.uNight.value = smooth(1.5, -5, env.el);
  const lum = (gl.x * .3 + gl.y * .59 + gl.z * .11) * gy * .8 + (a[0] * .3 + a[1] * .59 + a[2] * .11); env.exposure = Math.pow(1.75 / Math.max(lum, .012), .86) * .92;
}

export function makeSky() {
  const m = mat({ depthWrite: false, depthTest: true, side: THREE.DoubleSide, uniforms: { uInv: { value: new THREE.Matrix4() }, uClouds: { value: 1 } },
    vs: 'in vec3 position;out vec2 v;void main(){v=position.xy;gl_Position=vec4(position.xy,1.,1.);}',
    fs: `in vec2 v;uniform mat4 uInv;uniform float uClouds;
    float dens(vec3 p){vec2 q=p.xz*.000085+uWind.xz;vec2 s=vec2(p.y*.00031,-p.y*.00023);vec4 a=noi(q),b=noi(q*3.1+.17+s),c=noi(q*9.3+s*3.+uTime*.0006),e=noi(q*31.+s.yx*9.);float n=a.r*.62+noi(q*2.7+.3).g*.38;
     float h=(p.y-2300.)/900.;float prof=smoothstep(0.,.12,h)*smoothstep(1.,.35,h);float th=1.02-uCloud*.75;float d=(n+.28-th)*2.6-(1.-prof)*.55;d-=(1.-b.g)*.42+(1.-c.r)*.30+(1.-e.g)*.13-.18;return clamp(d*3.2,0.,1.);}
    void main(){vec4 f=uInv*vec4(v,1.,1.);vec3 d=normalize(f.xyz/f.w-uCam);vec3 c=skyC(normalize(vec3(d.x,max(d.y,.012),d.z)));{float hi=smoothstep(4500.,16000.,uCam.y);c=mix(c,mix(vec3(.030,.052,.056),vec3(.085,.125,.125),clamp(1.+d.y*1.3,0.,1.))*(uUp.g*1.9+.02),hi*smoothstep(.12,-.05,d.y));}
     float mu=dot(d,uSun);float day=1.-uNight;
     if(uNight>.02&&d.y>-.02){vec2 g=vec2(atan(d.z,d.x)*95.,asin(d.y)*95.);vec2 id=floor(g);float h=hash(id);vec2 o=fract(g)-.5-(hash2(id+7.)-.5)*.7;float st=smoothstep(.075,.0,length(o*vec2(max(d.y*0.+cos(asin(d.y)),.2),1.)))*step(.965,h);c+=st*vec3(.8,.9,1.1)*(.25+.75*hash(id+3.))*uNight*.42*smoothstep(0.,.25,d.y);
      float mw=noi(vec2(atan(d.z,d.x)*.35+d.y*.5,d.y*.7)).r;c+=vec3(.010,.012,.020)*smoothstep(.5,.9,mw)*uNight*smoothstep(.05,.5,d.y);
      vec3 M=uSun;float md=dot(d,M);if(uNight>.6){c+=vec3(1.,.96,.86)*smoothstep(.99988,.99992,md)*.9+vec3(.05,.06,.09)*pow(max(md,0.),300.);}}
     if(day>.0&&uNight<.6){c+=uSunC*smoothstep(.99994,.999965,mu)*60.*step(-.02,d.y);c+=uSunC*pow(max(mu,0.),900.)*.35;}
     if(uClouds>.5&&d.y>.012&&uCam.y<2200.){float t0=(2300.-uCam.y)/d.y,t1=(3200.-uCam.y)/d.y;if(t0<90000.){t1=min(t1,t0+9000.);float T=1.;vec3 S=vec3(0.);const int N=22;float j=hash(gl_FragCoord.xy)*.6+.2;float ds=(t1-t0)/float(N);
       float ph=.6+1.6*pow(max(mu,0.),8.)+4.*pow(max(mu,0.),60.);
       for(int i=0;i<N;i++){vec3 p=uCam+d*(t0+(float(i)+j)*ds);float q=dens(p);if(q>.01){float l=dens(p+uSun*160.)*.9+dens(p+uSun*420.)*1.2;float hh=clamp((p.y-2300.)/900.,0.,1.);
         vec3 e=uSunC*.62*exp(-l*1.15)*ph*(1.-exp(-q*4.)*.5)+uUp*(.42+.5*hh);float a=1.-exp(-q*ds*.006);S+=T*a*e;T*=1.-a;if(T<.03)break;}}
       float fa=exp(-t0*.000021)*smoothstep(.012,.06,d.y);c=mix(c,c*T+S,fa);}}
     o0=vec4(c,1.);}` });
  const s = new THREE.Mesh(fsq, m); s.frustumCulled = false; s.renderOrder = 900; return s;
}

// 지형 그림자(산 그늘): 해 쪽으로 높이를 더듬어 간다
export class TerrainShadow {
  constructor(gl, n) { this.gl = gl; this.rt = new THREE.WebGLRenderTarget(n, n, { depthBuffer: false, format: THREE.RedFormat, type: THREE.UnsignedByteType }); this.rt.texture.generateMipmaps = false; U.uTerSh.value = this.rt.texture;
    this.m = mat({ depthTest: false, depthWrite: false, vs: QVS, fs: `in vec2 v;void main(){vec2 p=W0+v*WS;float h=hAt(p)+3.;vec2 d=uSun.xz;float l=length(d);d/=max(l,1e-4);float k=uSun.y/max(l,1e-3);float s=1.;float t=30.;
      for(int i=0;i<52;i++){vec2 q=p+d*t;float y=h+k*t;if(y>1960.)break;float g=y-hAt(q);s=min(s,g/(t*.011+3.)*.5+.5);if(s<0.)break;t+=max(24.,max(g*.55,t*.045));}
      o0=vec4(clamp(s,0.,1.));}` }); this.last = new THREE.Vector3(); }
  update(force) { if (!force && this.last.distanceToSquared(U.uSun.value) < 2e-5) return; this.last.copy(U.uSun.value); const o = U.uTerSh.value; U.uTerSh.value = null; pass(this.gl, this.m, this.rt); U.uTerSh.value = o; }
}

// 마지막 화면: 번짐 빛, 색 보정
export class Post {
  constructor(gl, q) { this.gl = gl; this.q = q; const S = 'in vec3 position;out vec2 v;void main(){v=position.xy*.5+.5;gl_Position=vec4(position.xy,0.,1.);}';
    const mk = (fs, un) => new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, depthTest: false, depthWrite: false, uniforms: un, vertexShader: S, fragmentShader: 'precision highp float;in vec2 v;layout(location=0) out vec4 o;uniform sampler2D t;uniform vec2 px;' + fs });
    this.down = mk('uniform float ex,f;void main(){vec3 c=vec3(0.);for(int i=0;i<4;i++){vec2 k=vec2(i&1,i>>1)*2.-1.;vec3 s=min(texture(t,v+k*px*.75).rgb,vec3(80.));if(f>.5){s*=ex;float l=max(s.r,max(s.g,s.b));s*=max(l-1.,0.)/max(l,1e-3);s/=1.+l*.06;}c+=s;}o=vec4(c*.25,1.);}', { t: { value: null }, px: { value: new THREE.Vector2() }, ex: { value: 1 }, f: { value: 0 } });
    this.up = mk('void main(){vec3 c=vec3(0.);for(int x=-1;x<2;x++)for(int y=-1;y<2;y++)c+=texture(t,v+vec2(x,y)*px).rgb*float((2-abs(x))*(2-abs(y)));o=vec4(c/16.*.9,1.);}', { t: { value: null }, px: { value: new THREE.Vector2() } }); this.up.blending = THREE.CustomBlending; this.up.blendSrc = this.up.blendDst = THREE.OneFactor; this.up.transparent = true;
    this.fin = mk(`uniform sampler2D b;uniform float ex,sat,vig,tm,fx;
      vec3 agx(vec3 c){const mat3 A=mat3(.842479062253094,.0423282422610123,.0423756549057051,.0784335999999992,.878468636469772,.0784336,.0792237451477643,.0791661274605434,.879142973793104);
       c=A*max(c,0.);c=clamp(log2(max(c,1e-10)),-12.47393,4.026069);c=(c+12.47393)/16.5;vec3 x2=c*c,x4=x2*x2;c=15.5*x4*x2-40.14*x4*c+31.96*x4-6.868*x2*c+.4298*x2+.1191*c-.00232;
       float l=dot(c,vec3(.2126,.7152,.0722));c=pow(max(c,0.),vec3(1.24));l=dot(c,vec3(.2126,.7152,.0722));c=l+1.2*sat*(c-l);
       const mat3 B=mat3(1.19687900512017,-.0528968517574562,-.0529716355144438,-.0980208811401368,1.15190312990417,-.0980434501171241,-.0990297440797205,-.0989611768448433,1.15107367264116);return clamp(B*c,0.,1.);}
      vec3 g(vec2 p){return texture(t,p).rgb;}
      void main(){vec3 c=g(v);if(fx>.5){vec3 n=g(v+vec2(0.,px.y)),s=g(v-vec2(0.,px.y)),e=g(v+vec2(px.x,0.)),w=g(v-vec2(px.x,0.));vec3 L=vec3(.3,.59,.11);float lc=dot(c,L),a=dot(n,L),b2=dot(s,L),d=dot(e,L),f=dot(w,L);float mn=min(lc,min(min(a,b2),min(d,f))),mx=max(lc,max(max(a,b2),max(d,f)));
        if(mx-mn>mx*.14){vec2 dir=vec2(-(a-b2),d-f);dir=normalize(dir+1e-6)*px;c=mix(c,(g(v+dir*.5)+g(v-dir*.5)+g(v+dir*1.2)+g(v-dir*1.2))*.25,.75);}else c=max(c+(c*4.-n-s-e-w)*.10,0.);}
       c=c*ex+texture(b,v).rgb*.22;vec2 q=v-.5;c*=1.-vig*dot(q,q)*.75;c=agx(c);
       float gr=fract(sin(dot(gl_FragCoord.xy+tm,vec2(12.9898,78.233)))*43758.5453);o=vec4(c+(gr-.5)/255.,1.);}`, { t: { value: null }, b: { value: null }, px: { value: new THREE.Vector2() }, ex: { value: 1 }, sat: { value: 1 }, vig: { value: .5 }, tm: { value: 0 }, fx: { value: 1 } });
  }
  size(w, h) { this.rt?.dispose(); this.rt = new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, samples: this.q.msaa }); this.b?.forEach(r => r.dispose()); this.b = []; let a = w, c = h; for (let i = 0; i < 5; i++) { a = Math.max(2, a >> 1); c = Math.max(2, c >> 1); this.b.push(new THREE.WebGLRenderTarget(a, c, { type: THREE.HalfFloatType, depthBuffer: false })); } this.w = w; this.h = h; }
  run(out = null) { const { gl, b } = this; gl.autoClear = false; let s = this.rt; this.down.uniforms.ex.value = env.exposure;
    b.forEach((r, i) => { this.down.uniforms.t.value = s.texture; this.down.uniforms.px.value.set(1 / s.width, 1 / s.height); this.down.uniforms.f.value = i ? 0 : 1; pass(gl, this.down, r); s = r; });
    for (let i = b.length - 1; i > 0; i--) { this.up.uniforms.t.value = b[i].texture; this.up.uniforms.px.value.set(1 / b[i].width, 1 / b[i].height); pass(gl, this.up, b[i - 1]); }
    const u = this.fin.uniforms; u.t.value = this.rt.texture; u.b.value = b[0].texture; u.px.value.set(1 / this.w, 1 / this.h); u.ex.value = env.exposure; u.tm.value = U.uTime.value % 7; pass(gl, this.fin, out); gl.autoClear = true; }
}
