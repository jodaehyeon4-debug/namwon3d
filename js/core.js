// 공통: 좌표, 자료 읽기, 공유 유니폼, 빛·공기 셰이더 조각
import * as THREE from 'three';
export { THREE };
export const W = { x0: -20440, z0: -29920, S: 52800, N: 4096 };           // 지도 네모(미터). x=동쪽, z=남쪽
export const GEO = { lon: 127.378, lat: 35.41, kx: 90830.56973596306, ky: 110948.07708032297 };
export const toLL = (x, z) => [GEO.lon + x / GEO.kx, GEO.lat - z / GEO.ky];
export const fromLL = (lon, lat) => [(lon - GEO.lon) * GEO.kx, -(lat - GEO.lat) * GEO.ky];
export const SCH = { x: -2193.4, z: -11541.37, c: Math.cos(16 * Math.PI / 180), s: Math.sin(16 * Math.PI / 180), r: -16 * Math.PI / 180, a: 124.4, b: 126.6, c0: 119.8 }; // 덕과초: 본관 가운데, 동쪽으로 뻗은 방향, 운동장 높이, 관리동 높이, 운동장 남쪽 아랫단 높이
export const clamp = (v, a, b) => v < a ? a : v > b ? b : v;
export const lerp = (a, b, t) => a + (b - a) * t;
export const smooth = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
const pad = (x, z, h) => { const dx = x - SCH.x, dz = z - SCH.z; if (Math.max(Math.abs(dx), Math.abs(dz)) > 125) return h; const u = dx * SCH.c + dz * SCH.s, v = -dx * SCH.s + dz * SCH.c, X = Math.max;
  h = lerp(h, SCH.a - .4 * smooth(24, 61, v), 1 - smooth(0, 1, Math.hypot(X(X(-19.5 - v, 0) / 9, X(v - 61, 0) / 24), X(X(u - 51.5, 0) / 10, X(-64 + 19 * smooth(14, 22, v) - u, 0) / 16))));
  h = lerp(h, SCH.c0, 1 - smooth(0, 1, Math.hypot(X(X(-1 - u, 0) / 11, X(u - 38, 0) / 26), X(X(73.5 - v, 0) / 7.5, X(v - 90, 0) / 26))));
  return lerp(h, SCH.b, 1 - smooth(0, 1, Math.hypot(X(Math.abs(u - 15.5) - 16, 0) / 9, X(X(-50 - v, 0) / 10, X(v + 27.5, 0) / 7)))); };
export const rnd = (n) => { let t = (n * 1831565813 + 0x6D2B79F5) | 0; t = Math.imul(t ^ t >>> 15, 1 | t); t ^= t + Math.imul(t ^ t >>> 7, 61 | t); return ((t ^ t >>> 14) >>> 0) / 4294967296; };

// ── 자료 ──
export const DATA = new URL('../data/', import.meta.url).href;
export const load = { done: 0, total: 0, cb: null };
export async function bin(name) {                                          // base64(gzip) 글자 파일
  const t = await (await ok(DATA + name + '.txt')).text();
  const s = atob(t), u = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) u[i] = s.charCodeAt(i);
  const r = new Response(new Blob([u]).stream().pipeThrough(new DecompressionStream('gzip')));
  return r.arrayBuffer();
}
async function ok(u) { for (let k = 0; ; k++) { try { const r = await fetch(u); if (r.ok) return r; throw Error(r.status + ' ' + u); } catch (e) { if (k > 2) throw e; await new Promise(f => setTimeout(f, 400 << k)); } } }
export const json = async n => (await ok(DATA + n)).json();
export async function image(name, size) {
  const b = await (await ok(DATA + name)).blob(), o = { premultiplyAlpha: 'none', colorSpaceConversion: 'none' };
  if (size) { o.resizeWidth = o.resizeHeight = size; o.resizeQuality = 'high'; }
  return createImageBitmap(b, o);
}
export function tex(img, o = {}) {
  const t = new THREE.Texture(img); t.flipY = false; t.colorSpace = THREE.NoColorSpace; t.generateMipmaps = o.mip !== false;
  t.minFilter = o.mip === false ? THREE.LinearFilter : THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.anisotropy = o.aniso || 1;
  if (o.near) { t.minFilter = t.magFilter = THREE.NearestFilter; t.generateMipmaps = false; }
  t.wrapS = t.wrapT = o.wrap ? THREE.RepeatWrapping : THREE.ClampToEdgeWrapping; t.needsUpdate = true; return t;
}

// ── 화질 단계 ──
export const Q = {
  high: { id: 'high', px: 1.5, msaa: 4, land: 4096, decal: 2048, decalMs: 4, shadow: 2048, treeR: [420, 1500, 4200], bldFar: 26000, bldNear: 1500, refl: 1, grid: 1, near: 1 },
  mid: { id: 'mid', px: 1, msaa: 4, land: 4096, decal: 1536, decalMs: 0, shadow: 2048, treeR: [260, 1000, 2600], bldFar: 14000, bldNear: 900, refl: 0, grid: 1.3, near: 1 },
  low: { id: 'low', px: 1, msaa: 0, land: 2048, decal: 1024, decalMs: 0, shadow: 1024, treeR: [130, 600, 1500], bldFar: 8000, bldNear: 550, refl: 0, grid: 1.7, near: 0 },
};

// ── 공유 유니폼 ──
const V3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
export const U = {
  uTime: { value: 0 }, uCam: { value: V3() }, uSun: { value: V3(.5, .6, .3) }, uSunC: { value: V3(1, 1, 1) }, uUp: { value: V3() }, uDown: { value: V3() },
  uSky: { value: null }, uSunAz: { value: 0 }, uNight: { value: 0 }, uHaze: { value: 1 }, uFog: { value: new THREE.Vector4(0, 200, 60, 0) }, uCloud: { value: .22 }, uWind: { value: V3() },
  uShA: { value: null }, uShB: { value: null }, uShMA: { value: new THREE.Matrix4() }, uShMB: { value: new THREE.Matrix4() }, uShOn: { value: 0 }, uShT: { value: new THREE.Vector4(1, 1, 1, 1) }, uShZ: { value: new THREE.Vector2(.0006, .0006) },
  uTerSh: { value: null }, uH: { value: null }, uNrm: { value: null }, uLand: { value: null }, uNoise: { value: null }, uSv: { value: null },
  uColA: { value: null }, uColB: { value: null }, uColM: { value: 0 }, uSeason: { value: 1 }, uSnow: { value: 0 }, uClipY: { value: -1e4 }, uWet: { value: 0 },
};

export const GLSL = /* glsl */`
precision highp float; precision highp int; precision highp usampler2D; precision highp sampler2D;
#define PI 3.14159265
uniform float uTime,uSunAz,uNight,uHaze,uCloud,uColM,uSeason,uSnow,uClipY,uWet,uShOn;
uniform vec3 uCam,uSun,uSunC,uUp,uDown,uWind; uniform vec4 uFog,uShT;uniform vec2 uShZ;
uniform sampler2D uSky,uNoise,uTerSh,uNrm,uLand,uSv,uColA,uColB; uniform highp sampler2DShadow uShA,uShB; uniform usampler2D uH;
uniform mat4 uShMA,uShMB;
const vec2 W0=vec2(-20440.,-29920.); const float WS=52800.;
float hash(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
vec2 hash2(vec2 p){vec3 q=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));q+=dot(q,q.yzx+33.33);return fract((q.xx+q.yz)*q.zy);}
vec4 noi(vec2 p){return texture(uNoise,p);}
float snowAt(float y){return clamp(max(uSnow*1.3-.30,step(.01,uSnow)*smoothstep(650.,1300.,y)*.8),0.,1.);} // 맑은 겨울에는 높은 산에만 눈이 있다
float hRaw(vec2 p){ivec2 sz=textureSize(uH,0);vec2 f=(p-W0)/WS*float(sz.x)-.5;vec2 b=floor(f);f-=b;ivec2 i=ivec2(b),m=sz-1;
 
 #define HT(o) float(texelFetch(uH,clamp(i+o,ivec2(0),m),0).r)
 return mix(mix(HT(ivec2(0,0)),HT(ivec2(1,0)),f.x),mix(HT(ivec2(0,1)),HT(ivec2(1,1)),f.x),f.y)*.1;}
// 덕과초 터: 본관과 운동장 자리는 평평하게, 관리동 자리는 한 단 높게 고른다(아래 pad와 같은 셈)
float hAt(vec2 p){float h=hRaw(p);vec2 d=p-vec2(${SCH.x.toFixed(2)},${SCH.z.toFixed(2)}),a=abs(d);if(max(a.x,a.y)>125.)return h;float u=d.x*${SCH.c.toFixed(6)}+d.y*${SCH.s.toFixed(6)},v=-d.x*${SCH.s.toFixed(6)}+d.y*${SCH.c.toFixed(6)};
 float a1=1.-smoothstep(0.,1.,length(vec2(max(max(-19.5-v,0.)/9.,max(v-61.,0.)/24.),max(max(u-51.5,0.)/10.,max(-64.+19.*smoothstep(14.,22.,v)-u,0.)/16.))));h=mix(h,${SCH.a.toFixed(2)}-.4*smoothstep(24.,61.,v),a1);
 float c1=1.-smoothstep(0.,1.,length(vec2(max(max(-1.-u,0.)/11.,max(u-38.,0.)/26.),max(max(73.5-v,0.)/7.5,max(v-90.,0.)/26.))));h=mix(h,${SCH.c0.toFixed(2)},c1);
 float b1=1.-smoothstep(0.,1.,length(vec2(max(abs(u-15.5)-16.,0.)/9.,max(max(-50.-v,0.)/10.,max(v+27.5,0.)/7.))));return mix(h,${SCH.b.toFixed(2)},b1);}
vec2 wuv(vec2 p){return (p-W0)/WS;}
vec3 dec(vec3 c){c=pow(c,vec3(2.2))*.6;float g=smoothstep(.0,.03,c.g-c.r*.98);return c*mix(1.12,1.5,g);}
#ifndef VERT
vec3 macro(vec2 uv,float b){return mix(dec(texture(uColA,uv,b).rgb),dec(texture(uColB,uv,b).rgb),uColM);}
#endif
vec3 macroL(vec2 uv,float l){return mix(dec(textureLod(uColA,uv,l).rgb),dec(textureLod(uColB,uv,l).rgb),uColM);}
// 하늘빛: 해를 기준으로 한 방위와 높이로 미리 셈한 표를 읽는다
vec3 skyC(vec3 d){float az=atan(d.z,d.x)-uSunAz;az=abs(mod(az+PI,2.*PI)-PI)/PI;float e=asin(clamp(d.y,-1.,1.))/(PI*.5);float v=.5+.5*sign(e)*sqrt(abs(e));return texture(uSky,vec2(az*.984+.008,v*.984+.008)).rgb;}
// 공기 원근: 레일리+먼지, 그리고 골짜기 안개
vec3 air(vec3 c,vec3 p){
 vec3 r=p-uCam;float D=length(r);vec3 d=r/max(D,.01);
 float H1=7600.,H2=1300.;float a=max(uCam.y,0.),b=max(p.y,0.);float dh=b-a;
 float iR=abs(dh)<1.?exp(-a/H1):(exp(-a/H1)-exp(-b/H1))*H1/dh;float iM=abs(dh)<1.?exp(-a/H2):(exp(-a/H2)-exp(-b/H2))*H2/dh;
 vec3 t=(vec3(5.8,13.5,33.1)*1e-6*.30*iR+vec3(13.,13.5,14.)*1e-6*uHaze*.66*iM)*D*mix(1.,.18,smoothstep(1800.,13000.,uCam.y));vec3 T=exp(-t);
 vec3 h=normalize(vec3(d.x,max(d.y,.03),d.z));vec3 S=skyC(h);S=mix(S,vec3(dot(S,vec3(.3,.59,.11)))*vec3(.94,1.,1.08),mix(.30,.55,smoothstep(1500.,9000.,uCam.y)));c=c*T+S*(1.-T);
 if(uFog.x>0.){ // x=짙기 y=윗면 높이 z=두께 w=시간
  float s=0.;const int K=7;
#ifdef VERT
 float j=.45;
#else
 float j=hash(gl_FragCoord.xy)*.9;
#endif

  float yt=uFog.y+uFog.z*2.6,ua=0.,ub=1.;if(uCam.y>yt){if(p.y>=yt)ub=0.;else ua=(uCam.y-yt)/(uCam.y-p.y);}else if(p.y>yt)ub=(yt-uCam.y)/(p.y-uCam.y);float dl=ub-ua;
  if(dl>0.)for(int i=0;i<K;i++){float u=ua+dl*(float(i)+j)/float(K);vec3 q=uCam+r*u;float n=noi(q.xz*.00011+uFog.w*vec2(.6,.2)).r*.6+noi(q.xz*.00043-uFog.w*vec2(.3,.7)).g*.4;
   float top=uFog.y+(n-.5)*uFog.z*3.4;s+=smoothstep(top+uFog.z*.5,top-uFog.z*.6,q.y);}
  s*=max(dl,0.);
  s*=D/float(K)*uFog.x*.0105;vec3 F=uUp*.44+uSunC*(.07+.10*pow(max(dot(d,uSun),0.),6.));c=mix(F,c,exp(-s));}
 return c;}
float shTap(highp sampler2DShadow s,vec3 q,float px,float b){vec2 u=q.xy;float z=q.z-b;return (texture(s,vec3(u+px*vec2(-.9,-.4),z))+texture(s,vec3(u+px*vec2(.4,-.9),z))+texture(s,vec3(u+px*vec2(.9,.4),z))+texture(s,vec3(u+px*vec2(-.4,.9),z)))*.25;}
float cloudSh(vec2 p){vec2 q=p*.000085+uWind.xz;float n=noi(q).r*.62+noi(q*2.7+.3).g*.38;return 1.-smoothstep(1.02-uCloud*.75,1.32-uCloud*.75,n+.28)*mix(.72,.20,smoothstep(2200.,11000.,uCam.y));}
float shadow(vec3 p,vec3 n){float s=texture(uTerSh,wuv(p.xz)).r;s*=cloudSh(p.xz);
 if(uShOn>.5&&s>.01){vec3 q=p+n*uShT.z;vec4 a=uShMA*vec4(q,1.);vec3 e=abs(a.xyz-.5);
  if(max(e.x,e.y)<.485&&e.z<.5)s*=shTap(uShA,a.xyz,uShT.x,uShZ.x);else{a=uShMB*vec4(p+n*uShT.w,1.);e=abs(a.xyz-.5);if(max(e.x,e.y)<.49&&e.z<.5)s*=mix(shTap(uShB,a.xyz,uShT.y,uShZ.y),1.,smoothstep(.42,.49,max(e.x,e.y)));}}
 return s;}
// 확산 + 하늘빛 + 되비침
vec3 lit(vec3 alb,vec3 n,float sh,float ao){float nl=max(dot(n,uSun),0.);vec3 amb=mix(uDown,uUp,n.y*.5+.5);return alb*(uSunC*nl*sh+amb*ao);}
float ggx(vec3 n,vec3 v,vec3 l,float r){vec3 h=normalize(v+l);float a=r*r,a2=a*a;float nh=max(dot(n,h),0.),d=nh*nh*(a2-1.)+1.;float lh=max(dot(l,h),.1);return a2/(PI*d*d+1e-5)/(4.*lh*lh*(r+.5));}
`;
export const mat = (o) => new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, side: o.side ?? THREE.FrontSide, transparent: !!o.transparent, depthWrite: o.depthWrite ?? true, depthTest: o.depthTest ?? true, blending: o.blending ?? THREE.NoBlending, uniforms: { ...U, ...(o.uniforms || {}) }, defines: o.defines || {}, polygonOffset: !!o.po, polygonOffsetFactor: o.po || 0, polygonOffsetUnits: o.po || 0,
  vertexShader: '#define VERT\n' + GLSL + 'uniform mat4 projectionMatrix,viewMatrix,modelMatrix;\n' + o.vs, fragmentShader: GLSL + 'layout(location=0) out vec4 o0;\n' + o.fs });

// 어떤 컴퓨터에서 셰이더가 만들어지지 않으면 간단한 것으로 바꿔 끼운다(땅이나 건물이 통째로 사라지지 않게)
export const spare = { on: 0, list: [], say: null }; // list: { m 재질, fs 간단한 조각 셰이더 }
export function backup(m, fs) { m.userData.fs = GLSL + 'layout(location=0) out vec4 o0;\n' + fs; spare.list.push(m); if (spare.bad?.has(m.fragmentShader)) swap(m); return m; }
function swap(m) { if (m.userData.done) return; m.userData.done = 1; m.fragmentShader = m.userData.fs; m.needsUpdate = true; }
export function guard(gl) {
  gl.debug.onShaderError = (g, p, vs, fs) => { const s = g.getShaderSource(fs) || '', log = (g.getProgramInfoLog(p) || '') + ' ' + (g.getShaderInfoLog(vs) || '') + ' ' + (g.getShaderInfoLog(fs) || ''); console.error('shader', log.trim().slice(0, 400)); spare.bad ||= new Set(); let hit = 0;
    for (const m of spare.list) if (!m.userData.done && s.includes(m.fragmentShader)) { spare.bad.add(m.fragmentShader); hit = 1; } if (s.includes('uniform float mpp')) for (const m of spare.list) if (m.userData.ground) { spare.bad.add(m.fragmentShader); hit = 1; } if (hit) { for (const m of spare.list) if (spare.bad.has(m.fragmentShader)) swap(m); spare.on = 1; spare.say?.(); } };
}

// 지형 높이(화면 밖 계산용)
export const ter = {
  h: null, n: 0,
  at(x, z) { const n = this.n, f = (x - W.x0) / W.S * n - .5, g = (z - W.z0) / W.S * n - .5; let i = clamp(Math.floor(f), 0, n - 2), j = clamp(Math.floor(g), 0, n - 2); const u = clamp(f - i, 0, 1), v = clamp(g - j, 0, 1), h = this.h, a = j * n + i; return pad(x, z, ((h[a] * (1 - u) + h[a + 1] * u) * (1 - v) + (h[a + n] * (1 - u) + h[a + n + 1] * u) * v) * .1); },
  nrm(x, z, e = 14) { const a = this.at(x - e, z) - this.at(x + e, z), b = this.at(x, z - e) - this.at(x, z + e); return new THREE.Vector3(a, 2 * e, b).normalize(); },
  ray(o, d, max = 60000) { let t = 0, pt = 0; for (let i = 0; i < 700; i++) { const x = o.x + d.x * t, y = o.y + d.y * t, z = o.z + d.z * t, dh = y - this.at(x, z); if (dh < 0) { let a = pt, b = t; for (let k = 0; k < 14; k++) { const m = (a + b) / 2; (o.y + d.y * m - this.at(o.x + d.x * m, o.z + d.z * m) < 0) ? b = m : a = m; } return new THREE.Vector3(o.x + d.x * b, o.y + d.y * b, o.z + d.z * b); } pt = t; t += Math.max(1.5, dh * .45, t * .002); if (t > max) return null; if (y > 2600 && d.y > 0) return null; } return null; },
};
