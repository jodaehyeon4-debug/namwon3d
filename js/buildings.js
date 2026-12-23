// 건물 97,009동
import { THREE, U, W, mat, bin, json, ter, clamp, rnd } from './core.js';
import { Batch } from './decal.js';
export const CLS = [['교육', '#1fa08f'], ['음식점·카페', '#f08a24'], ['가게·시장', '#ee8fb0'], ['공공기관', '#2d6cb5'], ['의료·복지', '#d03a42'], ['문화·종교·체육', '#7b5ea7'], ['숙박', '#b0587c'], ['아파트', '#e0ae2f'], ['단독·다세대 주택', '#f2dd96'], ['공장·창고', '#7587a3'], ['농축산', '#8fa84c'], ['기타', '#a3978a'], ['쓰임새 모름', '#c9c9c4']];
export const BU = { uBT: { value: null }, uBMode: { value: 0 }, uBSel: { value: -1 }, uBYear: { value: 9999 }, uBCls: { value: CLS.map(c => { const k = new THREE.Color(c[1]); return new THREE.Vector3(k.r, k.g, k.b); }) }, uBPick: { value: -1 } };
const VS = `in vec4 position;in vec3 normal;in vec2 uv;in vec4 color;in float bid;uniform vec3 uOrg;uniform sampler2D uBT;uniform float uBMode,uBSel,uBYear;out vec3 wp;out vec3 vn;out vec2 vu;flat out vec3 vc;flat out float vm;flat out vec4 vb;flat out float vid;
 void main(){vec4 t=texelFetch(uBT,ivec2(int(bid)&511,int(bid)>>9),0);vb=t*255.;vid=bid;wp=position.xyz/24.+uOrg;vn=normal;vu=uv/64.;vc=pow(color.rgb,vec3(2.2));vc=mix(vec3(dot(vc,vec3(.3,.55,.15))),vc,.74)*.92;vm=floor(color.a*255.+.5);
  bool hide=vb.a>.5&&vb.a<1.5;float y=vb.g+1850.;if(uBYear<3000.&&(vb.g<.5||y>uBYear))hide=true;
  if(uBYear<3000.&&!hide&&uBYear-y<2.){wp.y=mix(uOrg.y+position.y/24.*0.+hAt(wp.xz),wp.y,smoothstep(0.,2.,uBYear-y+.2));}
  gl_Position=hide?vec4(0.,0.,-9.,1.):projectionMatrix*viewMatrix*vec4(wp,1.);}`;
const FS = `in vec3 wp;in vec3 vn;in vec2 vu;flat in vec3 vc;flat in float vm;flat in vec4 vb;flat in float vid;uniform float uBMode,uBSel,uBYear,uBPick;uniform vec3 uBCls[13];
 float box(vec2 p,vec2 a,vec2 b,vec2 w){vec2 s=smoothstep(a-w,a+w,p)*(1.-smoothstep(b-w,b+w,p));return s.x*s.y;}
 void main(){if(wp.y<uClipY)discard;vec3 V=uCam-wp;float D=length(V);V/=D;vec3 N=normalize(vn);if(dot(N,V)<0.&&vm>8.5)N=-N;vec3 c=vc;float sd=hash(vec2(vid,vid*.37));float gl=0.,em=0.;float rough=.9;vec3 emc=vec3(1.,.72,.38);float ao=1.;
  vec2 fw=fwidth(vu)+1e-4;vec4 nz=noi(wp.xz*.13+wp.y*.17),n2=noi(vec2(wp.x+wp.z,wp.y)*.05);
  bool wall=vm<8.5||vm==17.;
  if(wall){float fl=floor(vu.y);vec2 g=fract(vu);float bay=floor(vu.x);float id=hash(vec2(bay+fl*37.,vid));bool ok=vu.y>0.&&vu.x>=0.;float d1=max(fw.x,fw.y);float vis=1.-smoothstep(.35,1.1,d1);
   c*=.90+.16*nz.r;c*=mix(.72,1.,smoothstep(-.1,.5,vu.y));c*=1.-.16*smoothstep(.55,.9,n2.r);
   vec2 a=vec2(.22,.32),b=vec2(.78,.82);float w=0.;float lit0=step(.52,id);
   if(vm==0.||vm==5.){a=vec2(.24,.34);b=vec2(.76,.80);if(id>.86){a.x=.32;b.x=.68;}if(fl<.5&&id<.16){a=vec2(.30,.0);b=vec2(.62,.76);}}
   else if(vm==1.||vm==6.){a=vec2(.10,.26);b=vec2(.90,.84);if(fl<.5){a=vec2(.05,.02);b=vec2(.95,.74);lit0=step(.25,id);}}
   else if(vm==2.){a=vec2(.06,.30);b=vec2(.94,.88);float slab=smoothstep(.93,.95,g.y)+(1.-smoothstep(.05,.07,g.y));c=mix(c,c*1.12,slab*vis);float rail=box(g,vec2(.03,.07),vec2(.97,.30),fw);c=mix(c,vec3(.36,.38,.38),rail*.55*vis);if(mod(bay+floor(sd*3.),3.)==2.){a=vec2(.30,.34);b=vec2(.70,.78);}}
   else if(vm==4.){a=vec2(.05,.30);b=vec2(.95,.80);c=mix(c,vec3(.45,.20,.10)*(.6+sd),step(.86,sd)*step(g.y,.24));}
   else if(vm==3.){float r=.5+.5*sin(vu.x*6.*9.);c*=1.-.14*r*(1.-smoothstep(.02,.09,fw.x));a=vec2(.36,.62);b=vec2(.64,.80);if(fl<.5&&id<.30){a=vec2(.18,.0);b=vec2(.82,.62);ok=ok&&true;}lit0=step(.8,id);}
   if(vm==17.){ok=ok&&mod(bay,2.)==1.;a=vec2(.38,.40);b=vec2(.62,.76);}
   if(vm==5.||vm==6.){vec2 q=vec2((wp.x+wp.z)*4.2,wp.y*13.);float r=floor(q.y);float m=step(.93,fract(q.x*.5+.5*mod(r,2.)))+step(.86,fract(q.y));c*=1.-.28*min(m,1.)*(1.-smoothstep(25.,90.,D));}
   if(ok){w=box(g,a,b,fw*.7);float fr=w-box(g,a+.035,b-.035,fw*.7);float mu=vm==2.||vm==4.||vm==1.||vm==6.?smoothstep(.02+fw.x,.0,abs(fract((g.x-a.x)/(b.x-a.x)*(vm==2.?3.:2.))-.5)-.47):smoothstep(.03+fw.x,.0,abs(g.x-.5)-.012);w*=vis;fr*=vis;
     if(vm==3.&&fl<.5&&id<.30){c=mix(c,vec3(.30,.34,.38)*(.8+.3*step(.5,fract(g.y*9.))),w);}
     else{vec3 rm=vec3(.045,.05,.055)*(.6+.9*id);float cur=step(.55,hash(vec2(id,3.)))*step(g.x,mix(a.x,b.x,.35+.4*id));rm=mix(rm,vec3(.30,.28,.24)*(.6+.5*id),cur*.65);
      float sh2=smoothstep(b.y,b.y-.12,g.y);c=mix(c,rm*mix(.35,1.,sh2),w);c=mix(c,vec3(.42,.43,.43),clamp(fr*.9+mu*w*.55,0.,1.)*vis);gl=w*(1.-cur*.6);
      em=w*lit0*step(.35,uNight)*smoothstep(.3+.5*id,.6+.5*id,uNight+.12)*(.35+.65*cur+.3*id);emc=mix(vec3(1.,.66,.32),vec3(.85,.92,1.),step(.66,fract(id*7.3))*.8);}}
   if(vis<1.&&ok){float cov=(b.x-a.x)*(b.y-a.y);c=mix(c,vec3(.10,.11,.12),cov*.62*(1.-vis));gl=max(gl,cov*.35*(1.-vis));em=max(em,(1.-vis)*cov*.30*uNight);}
   ao=mix(.62,1.,smoothstep(0.,1.1,vu.y));}
  else if(vm==10.){float s=noi(wp.xz*.045).r;c*=.74+.42*s+.12*(nz.b-.5);c=mix(c,vec3(.20,.20,.19),smoothstep(.62,.9,noi(wp.xz*.021+.4).g)*.5);}
  else if(vm==11.){float r=abs(fract(vu.x/.42)-.5);float k=1.-smoothstep(.05,.3,fw.x);c*=1.+(.22*smoothstep(.36,.5,r)-.06)*k;c*=.86+.26*nz.r;c=mix(c,vec3(.24,.12,.06),smoothstep(.72,.95,n2.g)*.35);rough=.5;}
  else if(vm==12.){float x=fract(vu.x/.36)-.5,y=fract(vu.y/.42);float k=1.-smoothstep(.06,.34,fw.x);float r=cos(x*6.283);c*=1.+k*(.42*r-.18-.20*step(.86,y));c*=.80+.35*nz.r;rough=.6;}
  else if(vm==13.){float r=sin(vu.x*36.);float k=1.-smoothstep(.02,.12,fw.x);c*=1.+.14*r*k;c*=.72+.5*nz.r;}
  else if(vm==15.){float t=step(.28,vu.y)*step(vu.y,.74)*step(.10,vu.x)*step(vu.x,.90);float l=step(.32,fract(vu.x*7.3+sd))*step(.25,hash(floor(vec2(vu.x*22.,vu.y*7.))+vid));float br=step(.45,dot(c,vec3(.33)));c=mix(c,br>.5?vec3(.05,.08,.2):vec3(.75),t*l*.85*(1.-smoothstep(.03,.12,fw.x)));em=uNight*.75;emc=c*1.5+.05;}
  else c*=.86+.22*nz.r;
  if(uSnow>0.&&!wall)c=mix(c,vec3(.72,.75,.80),clamp(uSnow*1.6*smoothstep(.5,.9,N.y)*(.5+n2.g*.8),0.,.95));
  if(uBMode>.5){int k=int(vb.r+.5);vec3 q=uBCls[k];float s=k==12?.25:.88;if(uBMode>1.5){float y=vb.g+1850.;float t=clamp((y-1930.)/95.,0.,1.);q=vb.g<.5?vec3(.42):mix(mix(vec3(.30,.05,.02),vec3(.80,.36,.05),smoothstep(0.,.55,t)),mix(vec3(.75,.75,.42),vec3(.05,.42,.62),smoothstep(.7,1.,t)),smoothstep(.45,.75,t));s=vb.g<.5?.3:.9;}
    float on=uBSel<-.5?1.:step(abs(uBSel-float(k)),.5);if(uBSel>-.5)s=on>.5?.95:0.;c=mix(c,q*(wall?1.0:1.15),s*mix(.72,1.,smoothstep(200.,1800.,D)));if(on<.5)c=mix(c,vec3(dot(c,vec3(.33))),.8)*.8;if(uBSel>-.5&&on>.5)em=max(em,.12),emc=q*4.;}
  float pk=step(abs(vid-uBPick),.5);
  float sh=shadow(wp,N);vec3 L=lit(c*(1.-uWet*.25),N,sh,ao*mix(.72,1.,texture(uSv,wuv(wp.xz)).r));
  if(gl>.01){vec3 R=reflect(-V,N);R.y=abs(R.y)+.02;float f=.05+.95*pow(1.-max(dot(V,N),0.),5.);L=mix(L,skyC(normalize(R)),clamp(f*gl*1.5,0.,.8)*(1.-uNight*.7));L+=uSunC*ggx(N,V,uSun,.12)*gl*sh*.05;}
  else if(vm==11.)L+=uSunC*ggx(N,V,uSun,.42)*sh*.05*max(dot(N,uSun),0.);
  L+=emc*em*uNight*.55;L+=pk*vec3(.9,.55,.08)*(.5+.3*sin(uTime*4.))*(uUp.g+uSunC.g*.25);
  o0=vec4(air(L,wp),1.);}`;
export const B = { n: 0 };
export async function loadBld() {
  const [b, cells] = await Promise.all([bin('bld'), json('cells.json')]); const [n, m] = new Uint32Array(b, 0, 2); let o = 8; B.n = n; B.x = new Int32Array(b, o, n); o += 4 * n; B.z = new Int32Array(b, o, n); o += 4 * n; B.h = new Uint16Array(b, o, n); o += 2 * n; B.c = new Uint8Array(b, o, n); // 순서: n c f t
  B.k = new Uint8Array(b, o, n); o += n; B.c = new Uint8Array(b, o, n); o += n; B.f = new Uint8Array(b, o, n); o += n; B.y = new Uint8Array(b, o, n); o += n; o += o & 1; B.d = new Int16Array(b, o, m * 2); B.o = new Uint32Array(n + 1); for (let i = 0, q = 0; i < n; i++) { B.o[i] = q; q += (B.k[i] - 1) * 2; } B.cells = cells; B.map = new Map(cells.map((c, i) => [c[0] + ',' + c[1], i])); B.cx = new Float32Array(n); B.cz = new Float32Array(n); B.lo = new Float32Array(n); B.hi = new Float32Array(n);
  for (let i = 0; i < n; i++) { const p = poly(i); let x = 0, z = 0, lo = 1e9, hi = -1e9; for (const q of p) { x += q[0]; z += q[1]; const h = ter.at(q[0], q[1]); if (h < lo) lo = h; if (h > hi) hi = h; } B.cx[i] = x / p.length; B.cz[i] = z / p.length; B.lo[i] = lo; B.hi[i] = Math.min(hi, lo + 3); }
  const H = Math.ceil(n / 512), t = new Uint8Array(512 * H * 4); for (let i = 0; i < n; i++) { t[i * 4] = B.c[i]; t[i * 4 + 1] = B.y[i]; t[i * 4 + 2] = rnd(i) * 255; } B.t = t; const T = new THREE.DataTexture(t, 512, H); T.needsUpdate = true; BU.uBT.value = T; B.T = T;
}
export function poly(i) { let x = B.x[i], z = B.z[i], q = B.o[i]; const p = [[x / 10, z / 10]]; for (let k = 1; k < B.k[i]; k++) { x += B.d[q++]; z += B.d[q++]; p.push([x / 10, z / 10]); } return p; }
export function hide(i, on = true) { B.t[i * 4 + 3] = on ? 1 : 0; B.T.needsUpdate = true; }
const inP = (p, x, z) => { let c = false; for (let i = 0, j = p.length - 1; i < p.length; j = i++) if ((p[i][1] > z) !== (p[j][1] > z) && x < (p[j][0] - p[i][0]) * (z - p[i][1]) / (p[j][1] - p[i][1]) + p[i][0]) c = !c; return c; };
export const cellOf = (x, z) => B.map.get(Math.floor((x + 21000) / 1000) + ',' + Math.floor((z + 30000) / 1000));
export function near(x, z, r, fn) { const a = Math.floor((x - r + 21000) / 1000), b = Math.floor((x + r + 21000) / 1000), c = Math.floor((z - r + 30000) / 1000), d = Math.floor((z + r + 30000) / 1000); for (let j = c; j <= d; j++) for (let i = a; i <= b; i++) { const k = B.map.get(i + ',' + j); if (k === undefined) continue; const [, , s, n] = B.cells[k]; for (let q = s; q < s + n; q++) { const e = Math.hypot(B.cx[q] - x, B.cz[q] - z); if (e < r && B.t[q * 4 + 3] !== 1) fn(q, e); } } }
export function pickBld(o, d, max) { let best = -1, bt = max; const st = 2; for (let t = 0; t < Math.min(max, 9000); t += Math.max(st, t * .002)) { const x = o.x + d.x * t, y = o.y + d.y * t, z = o.z + d.z * t; if (y > ter.at(x, z) + 90) { t += 4; continue; } near(x, z, 60, (i) => { if (best >= 0) return; const top = B.hi[i] + B.h[i] / 10 + 1.6; if (y < top && y > B.lo[i] - 1 && Math.abs(B.cx[i] - x) < 90 && inP(poly(i), x, z)) { best = i; bt = t; } }); if (best >= 0) return { i: best, t: bt }; } return null; }
export class Buildings {
  constructor(q, dec, sh) {
    this.q = q; this.dec = dec; this.sh = sh; this.g = new THREE.Group(); this.st = B.cells.map(() => ({ near: null, far: null, want: 0 })); this.wk = []; const n = q.id === 'low' ? 1 : Math.min(3, Math.max(1, (navigator.hardwareConcurrency || 4) - 1)); this.jobs = new Map(); this.jid = 1; for (let i = 0; i < n; i++) { const w = new Worker(new URL('./bworker.js', import.meta.url), { type: 'module' }); w.busy = 0; w.onmessage = e => { w.busy--; this.got(e.data); }; w.onerror = e => console.error('bworker', e.message); this.wk.push(w); }
    this.base = B.cells.map(c => { let lo = 1e9, hi = -1e9; for (let i = c[2]; i < c[2] + c[3]; i++) { lo = Math.min(lo, B.lo[i]); hi = Math.max(hi, B.hi[i] + B.h[i] / 10); } return [lo, hi]; }); this.box = new THREE.Box3(); this.pending = 0;
  }
  ask(k, near) { const w = this.wk.reduce((a, b) => b.busy < a.busy ? b : a); if (w.busy > 1) return false; const c = B.cells[k], ox = c[0] * 1000 - 20500, oz = c[1] * 1000 - 29500, oy = this.base[k][0], list = []; for (let i = c[2]; i < c[2] + c[3]; i++) list.push({ id: i, c: B.c[i], f: B.f[i], y: B.y[i], h: B.h[i] / 10, lo: B.lo[i], hi: B.hi[i], p: poly(i) }); const job = this.jid++; this.jobs.set(job, { k, near, ox, oy, oz }); w.busy++; this.pending++; w.postMessage({ job, near, ox, oy, oz, list }); return true; }
  got(r) { this.pending--; const j = this.jobs.get(r.job); this.jobs.delete(r.job); const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(r.P, 4)); g.setAttribute('normal', new THREE.BufferAttribute(r.N, 4, true)); g.setAttribute('uv', new THREE.BufferAttribute(r.T, 2)); g.setAttribute('color', new THREE.BufferAttribute(r.C, 4, true)); g.setAttribute('bid', new THREE.BufferAttribute(r.D, 1)); g.setIndex(new THREE.BufferAttribute(r.I, 1)); const un = { ...BU, uOrg: { value: new THREE.Vector3(j.ox, j.oy, j.oz) } }; const m = new THREE.Mesh(g, mat({ uniforms: un, vs: VS, fs: FS, side: THREE.DoubleSide })); m.frustumCulled = false; const s = this.st[j.k]; s[j.near ? 'near' : 'far'] = m; s[j.near ? 'an' : 'af'] = 0; m.visible = false; this.g.add(m); if (this.sh) { this.sh.add(m, mat({ uniforms: un, vs: VS, fs: 'void main(){o0=vec4(1.);}', side: THREE.DoubleSide }), j.near ? 3 : 2); this.sh.dirty = 2; } if (j.near) this.yard(j.k, s); }
  yard(k, s) { // 마당과 건물 밑 그늘
    const a = new Batch(), b = new Batch(), c = B.cells[k]; for (let i = c[2]; i < c[2] + c[3]; i++) { if (B.t[i * 4 + 3] === 1) continue; const p = poly(i), cx = B.cx[i], cz = B.cz[i], ar = p.map(q => { const l = Math.hypot(q[0] - cx, q[1] - cz) || 1; return [q[0] + (q[0] - cx) / l * 1, q[1] + (q[1] - cz) / l * 1]; }), g = p.map(q => { const l = Math.hypot(q[0] - cx, q[1] - cz) || 1, o = 3.6; return [q[0] + (q[0] - cx) / l * o, q[1] + (q[1] - cz) / l * o]; }); const r = rnd(i + 5), n = p.length, ring = (B2, P, Q, col) => { const o = P.map(q => B2.v(q[0], q[1], col, [1, 0, 4])), e = Q.map(q => B2.v(q[0], q[1], col, [0, 0, 4])); for (let j = 0; j < n; j++) { const h = (j + 1) % n; B2.i.push(o[j], e[j], o[h], o[h], e[j], e[h]); } }; const col = B.c[i] === 8 || B.c[i] === 12 ? (r < .6 ? [.27, .25, .215, .62] : [.24, .19, .13, .6]) : [.21, .208, .2, .7]; ring(a, p, g, col); ring(b, p, ar, [.02, .02, .02, .5]); b.poly(p, [.03, .03, .03, .9]); }
    s.y1 = this.dec.add(a, 4, 1); s.y2 = this.dec.add(b, 12, 1);
  }
  drop(s, w) { const m = s[w]; if (!m) return; this.g.remove(m); this.sh?.remove(m); m.geometry.dispose(); m.material.dispose(); s[w] = null; if (w === 'near') { this.dec.remove(s.y1); this.dec.remove(s.y2); s.y1 = s.y2 = null; } }
  update(cam, fr, sync) {
    const p = cam.position, q = this.q, need = []; let vis = 0; B.cells.forEach((c, k) => { const x = c[0] * 1000 - 21000, z = c[1] * 1000 - 30000, [lo, hi] = this.base[k]; this.box.min.set(x - 60, lo, z - 60); this.box.max.set(x + 1060, hi + 5, z + 1060); const d = this.box.distanceToPoint(p), s = this.st[k], inF = fr.intersectsBox(this.box);
      const wn = d < q.bldNear * (s.near ? 1.2 : 1), wf = d < q.bldFar; if (wn && !s.near && !s.qn) need.push([d + (inF ? 0 : 900), k, 1]); if (wf && !s.far && !s.qf) need.push([d + (inF ? 0 : 6000) + 500, k, 0]); if (!wn && s.near && d > q.bldNear * 1.6) { this.drop(s, 'near'); s.qn = 0; } if (!wf && s.far && d > q.bldFar * 1.3) { this.drop(s, 'far'); s.qf = 0; }
      const n = wn && s.near; if (s.near) { s.near.visible = !!n && inF; s.near.userData.live = !!n; s.near.userData.sh.visible = !!n; } if (s.far) { s.far.visible = !n && wf && inF; } if (inF && (n || s.far && wf)) vis++; });
    need.sort((a, b) => a[0] - b[0]); for (const [, k, n] of need) { if (!this.ask(k, !!n)) break; this.st[k][n ? 'qn' : 'qf'] = 1; } this.need = need.length; return vis;
  }
}
const infoC = new Map();
export async function info(i) { const x = B.cells.find(c => i >= c[2] && i < c[2] + c[3]), k = (x[0] >> 2) + '_' + (x[1] >> 2); if (!infoC.has(k)) infoC.set(k, bin('info/' + k).then(b => JSON.parse(new TextDecoder().decode(b)))); const e = (await infoC.get(k))[i]; return { name: e[0], det: e[1], ev: e[2], shops: e[3], dong: e[4], hs: e[5], area: e[7], cls: B.c[i], floors: B.f[i], year: B.y[i] ? B.y[i] + 1850 : 0, h: B.h[i] / 10, x: B.cx[i], z: B.cz[i] }; }
