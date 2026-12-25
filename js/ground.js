// 땅의 바탕: 위성사진 조각(5m)과 실제 논배미를, 위에서 내려다본 그림(배율 여러 장)에 깐다
import { THREE, U, W, DATA, image, bin, json, mat, clamp } from './core.js';
const TS = 6600, SEA = ['spring', 'early', 'summer', 'autumn', 'winter'];
export const FLD = { uFlood: { value: 0 } };
// 여러 셰이더가 함께 쓰는 조각: 잔결을 얹어 두 장(색 / 물·나무·논밭)에 적는다. 색은 어두운 곳이 뭉개지지 않게 제곱근으로 적는다
const PUT = `layout(location=1) out vec4 o1;uniform float mpp;uniform vec4 vb;
 void put(vec3 c,float can,float wat,float fld,vec2 p){float fo=smoothstep(2.2,5.,can),k1=1.-smoothstep(.5,2.8,mpp),k2=1.-smoothstep(.10,.45,mpp);
  if(k1>.0){vec4 n=noi(p*.045),m=noi(mat2(.8,.6,-.6,.8)*p*.31),q=noi(p*1.9);float g=((n.b-.5)*.20+(m.b-.5)*.30)*k1+(q.b-.5)*.36*k2;c*=1.+g*(1.-fo*.5);float hi=max(c.r,max(c.g,c.b)),sa=smoothstep(.10,.34,(hi-min(c.r,min(c.g,c.b)))/max(hi,.01));c*=mix(vec3(1.),mix(vec3(1.10,1.,.84),vec3(.86,1.02,.90),clamp(m.r*.7+n.g*.3,0.,1.)),.6*k1*(1.-fo)*sa);}
  o0=vec4(sqrt(max(c,0.)),0.);o1=vec4(wat,0.,can/32.,fld);}`;
const MVS = `in vec3 position;uniform vec4 vb;out vec2 wp;void main(){wp=vb.xy+position.xy*vb.zw*.5;gl_Position=vec4(position.xy,0.,1.);}`;
const MFS = PUT + `in vec2 wp;void main(){vec2 uv=wuv(wp);vec3 l=texture(uLand,uv).rgb;put(macro(uv,0.),l.r*32.,l.b,l.g*(1.-smoothstep(.1,.3,l.r)),wp);}`;
const IM = `uniform sampler2D tA,tB,tC;uniform vec2 org;vec2 tuv(vec2 p){return ((p-org)*.2+8.)/1336.;}vec3 im(vec2 p){vec2 u=tuv(p);vec3 a=dec(textureLod(tA,u,0.).rgb);return uColM>.001?mix(a,dec(textureLod(tB,u,0.).rgb),uColM):a;}`;
const TVS = `in vec3 position;uniform vec4 vb;uniform vec2 org;out vec2 wp;void main(){wp=org+position.xy*${TS}.;gl_Position=vec4((wp-vb.xy)/vb.zw*2.,0.,1.);}`;
const TFS = PUT + IM + `in vec2 wp;void main(){vec2 u=tuv(wp);u.x*=.5;float can=textureLod(tC,u,0.).r*32.,wa=textureLod(tC,u+vec2(.5,0.),0.).r,k=1.-smoothstep(.7,2.8,mpp),op=1.-smoothstep(2.,5.,can);
 if(wa>.05&&wa<.95)wa+=((noi(wp*.07).b-.5)*.34+(noi(wp*.41).b-.5)*.20)*k;
 vec3 c;if(k*op>.0){                                   // 5m 사진을 가까이서 볼 때: 흐린 경계를 흩뜨리고, 풀과 흙이 섞인 색을 잘게 나눈다(평균 색은 그대로)
  mat2 R=mat2(.8,.6,-.6,.8);vec4 a1=noi(wp*.041),a2=noi(R*wp*.029+.3),a3=noi(R*wp*.17);c=im(wp+((a1.rg-.5)*7.+(a3.rg-.5)*2.4)*k*op);
  float ve=clamp((c.g*1.02-max(c.r,c.b*1.1))/max(c.g,.01)*3.2+.42,0.,1.),q=(a1.b+a2.g+a3.r-1.5)*.85,f=smoothstep(.10,.90,ve),m=smoothstep(-.09,.09,ve-.5-q);
  float hi=max(c.r,max(c.g,c.b)),sa=smoothstep(.10,.34,(hi-min(c.r,min(c.g,c.b)))/max(hi,.01));vec3 gr=vec3(.82,1.01,.70),so=vec3(1.20,1.08,1.);c*=mix(vec3(1.),mix(so,gr,m)/mix(so,gr,f),.85*k*op*sa);float z=smoothstep(-.10,.10,(a2.r+a3.g-1.)*.9);c*=mix(1.,mix(.86,1.13,z),k*op*.75);}
 else c=im(wp);put(c,can,wa,0.,wp);}`;
// 논배미: 테두리에서 얼마나 안쪽인지(ve)를 알고 있어 둑을 또렷하게 그린다
const PVS = `in vec2 p,c;in vec4 n,a,ca,cb;uniform vec4 vb;uniform vec2 org;out vec2 wp;out float ve;flat out vec4 fa;flat out vec2 fc;flat out vec3 fcol;
 void main(){float w=min(3.,a.z*.25*.42);ve=n.z>.5?0.:w;wp=org+p*.25-n.xy*2.*ve;fa=a;fc=org+c*.25;fcol=mix(dec(ca.rgb),dec(cb.rgb),uColM);gl_Position=vec4((wp-vb.xy)/vb.zw*2.,0.,1.);}`;
const PFS = PUT + IM + `in vec2 wp;in float ve;flat in vec4 fa;flat in vec2 fc;flat in vec3 fcol;uniform float uFlood;
 void main(){float ty=fa.x,an=fa.y/256.*PI,rd=fa.w/255.,s=uSeason;vec2 ax=vec2(cos(an),sin(an)),d=wp-fc;float u=dot(d,vec2(-ax.y,ax.x)),v=dot(d,ax);
  vec3 i0=im(wp),i1=im(fc+d*.80);float dv=length(log((i1+.012)/(fcol+.012)));vec3 c=mix(fcol,i1,clamp(.30+dv*.55,.30,1.));
  float k1=1.-smoothstep(.9,3.4,mpp),k2=1.-smoothstep(.07,.22,mpp),k3=1.-smoothstep(.25,.75,mpp);
  vec4 n1=noi(vec2(u*.36,v*.010)+rd*7.),n2=noi(vec2(u*.10,v*.017)+rd*3.),n3=noi(wp*.23),n4=noi(wp*1.7);float sum=smoothstep(.85,1.,s)*(1.-smoothstep(1.3,1.8,s)),aut=smoothstep(1.4,2.,s)*(1.-smoothstep(2.4,2.9,s)),ear=smoothstep(.5,.8,s)*(1.-smoothstep(.8,.95,s));
  float wet=0.,g=1.;
  if(ty<1.5){g+=((n1.b-.5)*.30+(n2.r-.5)*.26+(n3.b-.5)*.14)*k1;float r=sin(u*20.94);g+=r*.16*k2*mix(.5,1.,sum);float st=smoothstep(.2,.9,sin(u*2.6+n2.g*2.));g*=1.+st*.16*k3*aut;wet=uFlood*step(.12,rd);c*=mix(vec3(1.),mix(vec3(1.06,1.,.90),vec3(.94,1.02,1.),n2.g),k1);}
  else if(ty<2.5){float f=abs(fract(u/.9+n2.g*.3)-.5)*2.;g+=(smoothstep(.25,.75,f)-.5)*.50*k3+((n1.b-.5)*.34+(n2.r-.5)*.30+(n3.b-.5)*.26)*k1;g+=(n4.b-.5)*.3*k2;c*=mix(vec3(1.),mix(vec3(1.12,1.,.86),vec3(.90,1.03,.95),n3.r),k1);}
  else if(ty<3.5)g+=((n3.b-.5)*.20+(n4.b-.5)*.14*k2)*k1;
  else{g+=((n3.b-.5)*.46+(n4.b-.5)*.36*k2)*k1;c*=mix(vec3(1.),mix(vec3(1.12,1.,.80),vec3(.84,1.03,.88),n3.r),k1);}
  c*=max(g,.2);if(wet>.0)c=mix(c,c*.62+vec3(.010,.013,.010),.7*k1);
  c=mix(i0,c,smoothstep(0.,max(mpp*.9,.22),ve));
  float bw=(ty<1.5?.34:ty<2.5?.20:.14)+.22*n3.r,co=clamp((bw-ve)/max(mpp,.06)+.5,0.,1.)*min(1.,bw*2.2/max(mpp,.05));
  vec3 b=mix(vec3(.19,.165,.09),vec3(.070,.105,.030),max(sum,ear*.85));b=mix(b,vec3(.155,.13,.065),aut);b=mix(b,i0,.35)*(.62+.76*n4.b*k2+.38*(1.-k2));c=mix(c,b,co*(ty<2.5?.85:.4));
  c*=1.-.28*k3*(1.-smoothstep(bw,bw+.55,ve))*(1.-co)*step(ty,2.5);
  o0=vec4(sqrt(max(c,0.)),0.);o1=vec4(wet*.32*(1.-co),0.,0.,1.);}`;
const bl = (img, half) => { const t = new THREE.Texture(img); t.flipY = false; t.colorSpace = THREE.NoColorSpace; t.generateMipmaps = false; t.minFilter = t.magFilter = THREE.LinearFilter; if (half) t.format = THREE.RedFormat; t.needsUpdate = true; return t; };
export class Ground {
  constructor(scene, vb, mpp, q) {
    this.scene = scene; this.q = q; this.un = { vb, mpp, uFlood: FLD.uFlood }; this.tiles = new Map(); this.cov = null; this.flds = null; this.load = 0; this.half = q.id === 'low'; this.max = { low: 9, mid: 12, high: 18 }[q.id] || 12; this.sea = 'summer'; this.on = null; this.t = 0;
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]); this.mac = this.mesh(g, mat({ depthTest: false, depthWrite: false, side: 2, uniforms: this.un, vs: MVS, fs: MFS }), -100);
    this.quad = new THREE.BufferGeometry(); this.quad.setAttribute('position', new THREE.BufferAttribute(new Float32Array([0, 0, 0, 1, 0, 0, 1, 1, 0, 0, 1, 0]), 3)); this.quad.setIndex([0, 1, 2, 0, 2, 3]);
    json('t/index.json').then(j => { this.cov = new Set(j.tiles); this.flds = new Set(j.fields); }).catch(() => { this.cov = this.flds = new Set(); });
  }
  mesh(g, m, o) { const e = new THREE.Mesh(g, m); e.frustumCulled = false; e.matrixAutoUpdate = false; e.renderOrder = o; this.scene.add(e); return e; }
  box(k) { const i = k % 8, j = k >> 3, x = W.x0 + i * TS, z = W.z0 + j * TS; return [x, z, x + TS, z + TS]; }
  img(n) { return image('t/' + n + '.webp', this.half ? 668 : 0).then(b => { if (this.half && n[0] === 'c') return b; return b; }); }
  // 필요한 조각을 가까운 것부터 불러온다. lv: [{x,z,s,mpp}]
  need(fx, fz, lv) {
    if (!this.cov) return; this.t++; const want = [];
    for (const k of this.cov) { const b = this.box(k); let a = 0, f = 0; for (const l of lv) { const h = l.s / 2; if (b[0] < l.x + h && b[2] > l.x - h && b[1] < l.z + h && b[3] > l.z - h) { if (l.mpp < 11) a = 1; if (l.mpp < 3.7) f = 1; } } if (!a) continue; const dx = Math.max(b[0] - fx, 0, fx - b[2]), dz = Math.max(b[1] - fz, 0, fz - b[3]); want.push([Math.hypot(dx, dz), k, f]); }
    want.sort((a, b) => a[0] - b[0]); if (want.length > this.max) want.length = this.max; this.want = want;
    for (const [, k, f] of want) { let t = this.tiles.get(k); if (t) { t.t = this.t; if (f && !t.f && this.load < 3 && t.ok) this.fields(k, t); continue; } if (this.load >= 3) continue; this.open(k); }
    if (this.tiles.size > this.max) { const o = [...this.tiles].filter(e => e[1].ok && e[1].t < this.t).sort((a, b) => a[1].t - b[1].t); for (const [k, t] of o) { if (this.tiles.size <= this.max) break; this.close(k, t); } }
  }
  get busy() { if (!this.cov || this.load) return true; for (const [, k, f] of this.want || []) { const t = this.tiles.get(k); if (!t || !t.ok || f && !t.f) return true; } return false; }
  async open(k) {
    const t = { t: this.t, ok: 0, f: 0 }; this.tiles.set(k, t); this.load++; const s = this.sea;
    try { const [a, c] = await Promise.all([this.img(s + '_' + k), image('t/c_' + k + '.webp', 0)]); const b = this.box(k); t.box = b; t.sea = s; t.un = { ...this.un, org: { value: new THREE.Vector2(b[0], b[1]) }, tA: { value: bl(a) }, tB: { value: null }, tC: { value: bl(c, 1) } }; t.un.tB.value = t.un.tA.value; t.m = this.mesh(this.quad, mat({ depthTest: false, depthWrite: false, side: 2, uniforms: t.un, vs: TVS, fs: TFS }), -90); t.ok = 1; if (this.sea !== s) await this.turn(k, t, this.sea, 1); this.on?.(b); } catch (e) { this.tiles.delete(k); this.fail = (this.fail || 0) + 1; if (this.fail > 6) this.cov.delete(k); } finally { this.load--; }
  }
  close(k, t) { this.scene.remove(t.m); t.m.material.dispose(); t.un.tA.value.dispose(); t.un.tA.value.image?.close?.(); if (t.un.tB.value !== t.un.tA.value) t.un.tB.value.dispose(); t.un.tC.value.dispose(); if (t.p) { this.scene.remove(t.p); t.p.geometry.dispose(); t.p.material.dispose(); } this.tiles.delete(k); }
  async fields(k, t) {
    t.f = 1; if (!this.flds.has(k)) return; this.load++;
    try {
      const b = await bin('t/f_' + k), [n, nv, ni] = new Uint32Array(b, 0, 3); let o = 12; const C = new Int16Array(b, o, n * 2); o += n * 4; const V = new Int16Array(b, o, nv * 2); o += nv * 4; const H = new Uint8Array(b, o, n * 20); o += n * 20; const T = new Uint8Array(b, o, ni);
      const P = new Int16Array(nv * 4), N = new Int8Array(nv * 8), A = new Uint8Array(nv * 8), Q = new Int16Array(nv * 4), I = new Uint32Array(ni + nv * 6); let v = 0, w = 0, e = 0;
      for (let i = 0; i < n; i++) { const m = H[i], q = H[n + i] * 3, b0 = v * 2;
        for (let j = 0; j < m; j++) { const a = v + j, p = v + (j + m - 1) % m, x = v + (j + 1) % m; let ax = V[a * 2] - V[p * 2], az = V[a * 2 + 1] - V[p * 2 + 1], bx = V[x * 2] - V[a * 2], bz = V[x * 2 + 1] - V[a * 2 + 1]; const la = Math.hypot(ax, az) || 1, lb = Math.hypot(bx, bz) || 1; ax /= la; az /= la; bx /= lb; bz /= lb; let nx = az + bz, nz = -ax - bx; const l = Math.hypot(nx, nz) || 1; nx /= l; nz /= l; const k2 = Math.min(1.9, 1 / Math.max(.3, nx * az - nz * ax)); // 밖으로 향하는 모서리 방향
          for (let s = 0; s < 2; s++) { const d = (a * 2 + s); P[d * 2] = V[a * 2]; P[d * 2 + 1] = V[a * 2 + 1]; N[d * 4] = nx * k2 * 63; N[d * 4 + 1] = nz * k2 * 63; N[d * 4 + 2] = s * 127; A[d * 4] = H[n * 2 + i]; A[d * 4 + 1] = H[n * 3 + i]; A[d * 4 + 2] = H[n * 4 + i]; A[d * 4 + 3] = (i * 97 + 31) & 255; Q[d * 2] = C[i * 2]; Q[d * 2 + 1] = C[i * 2 + 1]; }
          const c0 = b0 + j * 2, c1 = b0 + (j + 1) % m * 2; I[w++] = c0; I[w++] = c0 + 1; I[w++] = c1; I[w++] = c1; I[w++] = c0 + 1; I[w++] = c1 + 1; }
        for (let j = 0; j < q; j++) I[w++] = b0 + T[e + j] * 2; e += q; v += m; }
      if (!this.tiles.has(k)) return; const g = new THREE.BufferGeometry(), at = (nm, a, s, z) => g.setAttribute(nm, new THREE.BufferAttribute(a, s, z)); at('position', P, 2); at('p', P, 2); at('n', N, 4, true); at('a', A, 4); at('c', Q, 2); g.setIndex(new THREE.BufferAttribute(I, 1)); t.H = H; t.n = n; g.setAttribute('ca', new THREE.BufferAttribute(this.paint(t, t.sea), 4, true)); g.setAttribute('cb', g.attributes.ca); g.deleteAttribute('position');
      t.p = this.mesh(g, mat({ depthTest: false, depthWrite: false, side: 2, uniforms: t.un, vs: PVS, fs: PFS }), -80); this.on?.(t.box);
    } catch (e) { console.warn('fields', k, e); } finally { this.load--; }
  }
  paint(t, sea) { const s = 5 + SEA.indexOf(sea) * 3, { H, n } = t; let nv = 0; for (let i = 0; i < n; i++) nv += H[i]; const o = new Uint8Array(nv * 8); let k = 0; for (let i = 0; i < n; i++) { const r = H[s * n + i], g = H[(s + 1) * n + i], b = H[(s + 2) * n + i]; for (let j = H[i] * 2; j--;) { o[k++] = r; o[k++] = g; o[k++] = b; o[k++] = 255; } } return o; }
  // 계절이 바뀔 때: 새 사진을 옆에 붙여 두었다가 서서히 넘긴다
  async turn(k, t, s, now) { const a = await this.img(s + '_' + k); if (!this.tiles.has(k)) return; const o = t.un.tB.value; t.un.tB.value = bl(a); if (o !== t.un.tA.value) o.dispose(); if (t.p) t.p.geometry.setAttribute('cb', new THREE.BufferAttribute(this.paint(t, s), 4, true)); t.next = s; if (now) this.done1(t); }
  async prepare(s) { this.sea = s; await Promise.all([...this.tiles].filter(e => e[1].ok).map(([k, t]) => this.turn(k, t, s).catch(() => { }))); }
  done1(t) { if (!t.next) return; const o = t.un.tA.value; t.un.tA.value = t.un.tB.value; if (o !== t.un.tB.value) { o.dispose(); o.image?.close?.(); } if (t.p) t.p.geometry.setAttribute('ca', t.p.geometry.attributes.cb); t.sea = t.next; t.next = null; }
  done() { for (const [, t] of this.tiles) if (t.ok) this.done1(t); }
  show(b, mpp, i) { const h = b.z / 2; this.mac.visible = i < 3; for (const [, t] of this.tiles) { if (!t.ok) continue; const B = t.box, v = i < 3 && mpp < 11 && B[0] < b.x + h && B[2] > b.x - h && B[1] < b.y + h && B[3] > b.y - h; t.m.visible = v; if (t.p) t.p.visible = v && mpp < 3.7; } }
}
