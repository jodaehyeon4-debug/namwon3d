// 나무: 가지를 뻗어 만든 나무를 여러 방향에서 찍어 두고(그림판), 실제 숲 높이 자료가 있는 자리에 심는다
import { THREE, U, W, mat, rnd, clamp, image, tex, ter } from './core.js';
import { DEC } from './decal.js';
import { roads } from './decal.js';
import { onRing } from './rotary.js';
import { oldTree } from './oldtree.js';
const TYPES = 5, AZ = 8, EL = [8, 32, 62], STATES = 2; // 0 참나무 1 소나무 2 잣나무·낙엽송 3 느티·벚 4 버드나무
const LC = 6; // 잎 그림의 칸 수
function leafTex() { // 잎뭉치 그림: 넓은잎 / 바늘잎 / 잔잎 / 늘어진 잎 / 겨울 잔가지 / 솔가지 끝
  const s = 256, c = document.createElement('canvas'); c.width = s * LC; c.height = s; const x = c.getContext('2d'); let k = 1;
  const R = () => rnd(k++);
  for (let t = 0; t < 4; t++) { x.save(); x.translate(t * s + s / 2, s / 2); const n = [64, 190, 110, 96][t];
    for (let i = 0; i < n; i++) { const a = R() * 6.283, r = Math.sqrt(R()) * s * .43, g = 110 + 145 * Math.pow(R(), .7) * (.55 + .45 * i / n); x.save(); x.translate(Math.cos(a) * r, Math.sin(a) * r); x.fillStyle = x.strokeStyle = `rgb(${g | 0},${g | 0},${g | 0})`;
      if (t === 1) { const h = 82 + 74 * R(); x.lineWidth = 1.5; for (let j = 0; j < 19; j++) { const b = j / 19 * 6.283 + R() * .3, l = 9 + R() * 10, cx = Math.cos(b), cy = Math.sin(b); for (const [p, q, e] of [[0, .62, .78], [.55, 1, 1.32]]) { const v = Math.min(255, h * e) | 0; x.strokeStyle = `rgb(${v},${v},${v})`; x.beginPath(); x.moveTo(cx * l * p, cy * l * p); x.lineTo(cx * l * q, cy * l * q); x.stroke(); } } }
      else { x.rotate(t === 3 ? 1.57 + (R() - .5) * .5 : R() * 6.28); const l = [15, 0, 10.5, 14][t] * (.7 + .6 * R()); x.beginPath(); x.ellipse(0, 0, l, l * (t === 3 ? .22 : .52), 0, 0, 6.3); x.fill(); x.fillStyle = `rgba(0,0,0,.16)`; x.beginPath(); x.ellipse(0, l * .2, l, l * .16, 0, 0, 6.3); x.fill(); } x.restore(); }
    x.restore(); }
  const twig = (a, b, q, l, w, d) => { const e = q + (R() - .5) * .3, m = [a + Math.cos(q) * l * .5, b + Math.sin(q) * l * .5], n = [m[0] + Math.cos(e) * l * .5, m[1] + Math.sin(e) * l * .5], g = 130 + R() * 70 | 0; x.strokeStyle = `rgb(${g},${g},${g})`; x.lineWidth = w; x.beginPath(); x.moveTo(a, b); x.lineTo(...m); x.lineTo(...n); x.stroke(); if (d > 0) { twig(...n, e + (R() - .5) * .35, l * .72, w * .72, d - 1); twig(...n, e + (R() < .5 ? -1 : 1) * (.45 + R() * .4), l * .66, w * .62, d - 1); twig(...m, q + (R() < .5 ? -1 : 1) * (.5 + R() * .45), l * .60, w * .58, d - 1); } };
  x.save(); x.beginPath(); x.rect(s * 4 + 3, 3, s - 6, s - 6); x.clip(); x.lineCap = 'round'; for (const [a, b, q, l] of [[.5, .97, -1.57, 74], [.16, .93, -1.25, 62], [.84, .93, -1.9, 62]]) twig(s * 4 + a * s, b * s, q, l, 5, 4); x.restore();
  // 솔가지 끝: 바늘잎이 마디 끝마다 솔처럼 모이고 그 사이가 빈다. 멀리서 작게 줄어도 덩이가 남는다
  { const Q = []; for (let i = 0; i < 12; i++) { let b = null, bd = -1; for (let j = 0; j < 12; j++) { const a = R() * 6.283, r = Math.sqrt(R()) * s * .345, p = [Math.cos(a) * r, Math.sin(a) * r]; let d = 1e9; for (const q of Q) d = Math.min(d, (q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2); if (d > bd) { bd = d; b = p; } } Q.push(b); }
    x.save(); x.translate(s * 5.5, s / 2); x.lineCap = 'round'; for (const [i, q] of Q.entries()) { const h = 104 + 88 * R() * (.6 + .4 * i / 12), L = 36 + 14 * R(), d0 = Math.atan2(q[1], q[0]); for (const [n, f, e0, e1] of [[46, 1, .50, .80], [54, .95, .78, 1.36]]) for (let j = 0; j < n; j++) { const b = R() * 6.283, l = L * f * (.62 + .38 * R()) * (1 + .22 * Math.cos(b - d0)), cx = Math.cos(b), cy = Math.sin(b); for (const [u, v, e] of [[0, .58, e0], [.5, 1, e1]]) { const g = Math.min(255, h * e * (.85 + .3 * R())) | 0; x.strokeStyle = `rgb(${g},${g},${g})`; x.lineWidth = 2.1; x.beginPath(); x.moveTo(q[0] + cx * l * u, q[1] + cy * l * u); x.lineTo(q[0] + cx * l * v, q[1] + cy * l * v); x.stroke(); } } } x.restore(); }
  const T = new THREE.CanvasTexture(c); T.colorSpace = THREE.NoColorSpace; T.flipY = false; T.generateMipmaps = true; T.minFilter = THREE.LinearMipmapLinearFilter; T.premultiplyAlpha = false; return T;
}
// 높이 1, 가운데 밑동이 원점인 나무
function grow(type, cards) {
  const P = [], N = [], UV = [], I = []; let k = type * 977 + 13; const R = () => rnd(k++), V = (x, y, z) => new THREE.Vector3(x, y, z); const tips = [];
  const tube = (a, b, r0, r1) => { const d = b.clone().sub(a), l = d.length(); d.normalize(); const u = V(Math.abs(d.y) > .9 ? 1 : 0, Math.abs(d.y) > .9 ? 0 : 1, 0).cross(d).normalize(), w = d.clone().cross(u), o = P.length / 3, m = 5; for (let j = 0; j < 2; j++) for (let i = 0; i <= m; i++) { const t = i / m * 6.2832, n = u.clone().multiplyScalar(Math.cos(t)).addScaledVector(w, Math.sin(t)), p = (j ? b : a).clone().addScaledVector(n, j ? r1 : r0); P.push(p.x, p.y, p.z); N.push(n.x, n.y, n.z); UV.push(-1, p.y); } for (let i = 0; i < m; i++) I.push(o + i, o + i + m + 1, o + i + 1, o + i + 1, o + i + m + 1, o + i + m + 2); };
  const branch = (a, d, l, r, dep) => { let p = a; const seg = 3; for (let i = 0; i < seg; i++) { const q = p.clone().addScaledVector(d, l / seg); tube(p, q, r * (1 - i / seg * .55), r * (1 - (i + 1) / seg * .55)); p = q; d = d.clone().add(V((R() - .5) * .35, (R() - .4) * (type === 4 ? -.3 : .22), (R() - .5) * .35)).normalize(); if (dep > 0 && i) { const b = d.clone().add(V((R() - .5) * 1.7, (R() - .25) * .8, (R() - .5) * 1.7)).normalize(); branch(p, b, l * .58, r * .5, dep - 1); } if (dep < 2) tips.push(p); } };
  if (type === 2) { tube(V(0, 0, 0), V(0, .96, 0), .016, .003); for (let i = 0; i < 34; i++) { const y = .16 + .8 * (i / 34), l = (1 - y) * .30 + .02, a = i * 2.4 + R(); const n = 1 + Math.ceil(l * 14); for (let j = 1; j <= n; j++) tips.push(V(Math.cos(a) * l * j / n, y - l * .28 * j / n + .02, Math.sin(a) * l * j / n)); } }
  else { const h = [.30, .50, 0, .22, .30][type], lean = type === 1 ? .10 : .02; const top = V(lean * (R() - .3) * 2, h, lean * (R() - .5) * 2); tube(V(0, -.02, 0), top.clone().multiplyScalar(.5).add(V(lean * .4, 0, 0)), [.026, .021, 0, .036, .034][type], [.021, .018, 0, .028, .026][type]); tube(top.clone().multiplyScalar(.5).add(V(lean * .4, 0, 0)), top, [.021, .018, 0, .028, .026][type], [.017, .015, 0, .022, .02][type]); const m = [6, 6, 0, 7, 7][type]; for (let i = 0; i < m; i++) { const a = i / m * 6.283 + R() * .7, up = type === 1 ? .35 + R() * .5 : type === 3 ? .55 + R() * .7 : .75 + R() * .9; branch(top.clone().multiplyScalar(type === 1 ? .82 + .18 * R() : .88 + .12 * R()), V(Math.cos(a), up, Math.sin(a)).normalize(), [.34, .26, 0, .42, .36][type], .012, 2); } branch(top, V((R() - .5) * .3, 1, (R() - .5) * .3).normalize(), type === 1 ? .3 : .42, .014, 2); }
  if (type !== 2) { const c0 = V(0, 0, 0); tips.forEach(t => c0.add(t)); c0.multiplyScalar(1 / tips.length); const base = tips.slice(); for (const t of base) for (let j = 0; j < 3; j++) tips.push(t.clone().add(V((R() - .5) * .19, (R() - .5) * (type === 1 ? .06 : .16), (R() - .5) * .19))); if (type !== 1) for (let i = 0; i < 70; i++) { const a = R() * 6.283, u = R() * 1.5 - .5, r = Math.sqrt(1 - Math.min(1, u * u)) * (.27 + .06 * R()); tips.push(V(c0.x + Math.cos(a) * r, c0.y + u * .30, c0.z + Math.sin(a) * r)); } } const wood = I.length; const c = V(0, 0, 0); tips.forEach(t => c.add(t)); c.multiplyScalar(1 / tips.length); let mx = 0; tips.forEach(t => mx = Math.max(mx, t.y));
  const lt = [0, 1, 1, 2, 3][type], sz = [.088, .082, .072, .082, .10][type] * Math.sqrt(420 / Math.min(cards, 420)) ** .75 * (cards > 420 ? .74 : 1); const cc = type === 1 ? V(0, c.y - .15, 0) : c.clone().add(V(0, -.08, 0));
  for (let i = 0; i < cards; i++) { const t = tips[Math.floor(R() * tips.length)], p = t.clone().add(V((R() - .5) * .07, (R() - .5) * .05, (R() - .5) * .07)); if (type === 4) p.y -= R() * .20; const out = p.clone().sub(cc).normalize(), n = out.clone().add(V((R() - .5) * 1.3, (R() - .5) * 1.3 + (type === 1 ? .5 : 0), (R() - .5) * 1.3)).normalize(); const u = V(0, 1, 0).cross(n).normalize(), w = n.clone().cross(u), a = type === 4 ? 0 : R() * 6.28, s = sz * (.7 + .6 * R()); const e1 = u.clone().multiplyScalar(Math.cos(a)).addScaledVector(w, Math.sin(a)), e2 = u.clone().multiplyScalar(-Math.sin(a)).addScaledVector(w, Math.cos(a)); const o = P.length / 3; for (const [x, y] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { const q = p.clone().addScaledVector(e1, x * s * .5).addScaledVector(e2, y * s * (type === 4 ? .85 : .5)); P.push(q.x, q.y, q.z); const nn = out.clone().multiplyScalar(1.4).add(q.clone().sub(cc).multiplyScalar(1.5)).normalize().addScaledVector(n.dot(out) < 0 ? n.clone().negate() : n, .55).normalize(); N.push(nn.x, nn.y, nn.z); UV.push((lt + x * .5 + .5) / LC, .5 - y * .5); } I.push(o, o + 1, o + 2, o, o + 2, o + 3); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(P), 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(N), 3)); g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(UV), 2)); g.setIndex(I); g.userData.wood = wood; g.userData.lt = lt; g.userData.cy = c.y; return g;
}
const stand = o => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(o.P), 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(o.N), 3)); g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(o.UV), 2)); g.setIndex(o.I); return g; };
const TR = { uAtA: { value: null }, uAtN: { value: null }, uFace: { value: new THREE.Vector3() }, uEver: { value: null }, uLeafT: { value: null }, uTrFade: { value: 1 }, uNear: { value: new THREE.Vector3() } }; // uNear: 진짜 모형으로 그리는 동그라미(x, z, 반지름)
// 나무 색: 그 자리 위성 색을 바탕으로 계절·종류를 더한다
const TCOL = `uniform sampler2D uEver;uniform vec3 uFace;uniform highp sampler2DArray uDA,uWA;uniform vec3 uDB[4];
 vec3 gcol(vec2 p){for(int i=1;i<3;i++){vec2 u=(p-uDB[i].xy)/uDB[i].z;if(max(abs(u.x),abs(u.y))<.47){vec4 q=textureLod(uDA,vec3(u+.5,float(i)),max(0.,log2(5.*float(textureSize(uDA,0).x)/uDB[i].z)));if(q.a<.3)return q.rgb*q.rgb;}}return macroL(wuv(p),.5);}
 float cano(vec2 p){for(int i=1;i<3;i++){vec2 u=(p-uDB[i].xy)/uDB[i].z;if(max(abs(u.x),abs(u.y))<.47)return textureLod(uWA,vec3(u+.5,float(i)),max(0.,log2(3.*float(textureSize(uWA,0).x)/uDB[i].z))).b*32.;}return textureLod(uLand,wuv(p),0.).r*32.;}
 float vnz(vec2 p){vec2 i=floor(p),f=p-i;f=f*f*(3.-2.*f);return mix(mix(hash(i),hash(i+vec2(1.,0.)),f.x),mix(hash(i+vec2(0.,1.)),hash(i+1.),f.x),f.y);}
 vec3 leafCol(vec2 p,float ty,float h0,out float bare){vec3 m=gcol(p);float gr=vnz(p*.0113)*.58+vnz(p*.043+7.)*.42,h=clamp(mix(h0,gr*1.5-.25,ty==3.||ty==4.?0.:.45),0.,1.);float ev=(ty==1.||ty==2.)?1.:0.;float s=uSeason;vec3 c;
  vec3 su=mix(vec3(.050,.092,.022),vec3(.078,.118,.028),h);if(ty==1.)su=vec3(.040,.072,.026);if(ty==2.)su=vec3(.032,.062,.028);if(ty==4.)su=vec3(.095,.135,.035);
  bare=0.;c=su;
  if(s<.4){if(ev<.5){c=mix(vec3(.13,.19,.045),vec3(.10,.16,.05),h);bare=smoothstep(.98,1.08,m.r/max(m.g,.001))*step(.5,1.-step(2.5,ty));if(ty==3.){c=mix(vec3(.62,.40,.44),vec3(.72,.55,.57),h);}}}
  else if(s>1.5&&s<2.5){if(ev<.5){vec3 a=mix(vec3(.34,.17,.035),vec3(.30,.075,.025),smoothstep(.35,.75,h));a=mix(a,vec3(.42,.29,.04),step(.8,h));if(ty==3.)a=mix(vec3(.45,.20,.04),vec3(.42,.10,.03),h);c=mix(a,su*1.1,step(h,.22)*.7);bare=step(1.25,m.r/max(m.g,.001))*step(.6,h);}}
  else if(s>=2.5){if(ev<.5){c=vec3(.12,.085,.06);bare=1.;}else c*=vec3(1.,.93,.85);}
  
  #ifndef LIST
  float ml=dot(m,vec3(.33)),cl=dot(c,vec3(.33));if(ty<3.&&bare<.5)c=mix(c,m*clamp(cl/max(ml,.004),.6,1.3),s>1.5&&s<2.5?.62:.45);
  #endif
  
  float hu=fract(h0*13.3)*.45+gr*.55;c*=mix(vec3(.80,.94,.96),vec3(1.24,1.09,.74),smoothstep(.15,.85,hu));return c*(.78+.40*fract(h0*7.7));}`;
const TVS = `in vec2 position;in vec2 cell;uniform vec4 uBlk;uniform vec3 uRng,uNear;out vec2 uv;out vec3 wp;flat out vec4 tint;flat out float vb;flat out mat3 fr;
 float occ(vec2 p){vec2 u=(p-uDB[1].xy)/uDB[1].z;if(max(abs(u.x),abs(u.y))<.47)return textureLod(uDA,vec3(u+.5,1.),1.).a;u=(p-uDB[2].xy)/uDB[2].z;if(max(abs(u.x),abs(u.y))<.47)return textureLod(uDA,vec3(u+.5,2.),0.).a;return 0.;}
 #ifdef LIST
 in vec4 tr;in float tt;
 #endif
 #ifdef PROBE
 uniform float uOff;flat out vec4 oA,oB;
 #endif
 void main(){gl_Position=vec4(0.,0.,-9.,1.);uv=vec2(0.);wp=vec3(0.);tint=vec4(0.);vb=0.;fr=mat3(1.);vec2 p;float H,ty,h,wf=1.; // wf: 옆으로 퍼진 정도(나무 종류 값의 소수 부분)
 #ifdef LIST
  p=tr.xy;H=tr.z;ty=floor(tt+.001);wf=1.+fract(tt+.001)*2.;h=tr.w;if(H<.1)return;float d=distance(vec3(p.x,uCam.y,p.y),uCam);d=max(d,abs(uCam.y-100.)*.6);float fd=1.-smoothstep(uRng.y*.8,uRng.y,d);if(fd<=0.||d<uRng.x)return;
 #else
  vec2 c=uBlk.xy+cell;vec2 r=hash2(c*1.37+uBlk.w);p=(c+.12+.76*r)*uBlk.z;h=hash(c+91.7);
  float d=distance(vec3(p.x,hAt(p),p.y),uCam);float fd=smoothstep(uRng.x*.86,uRng.x,d+.01)*(1.-smoothstep(uRng.y*.82,uRng.y,d));if(uRng.x<1.)fd=1.-smoothstep(uRng.y*.82,uRng.y,d);if(fd<=0.)return;
  H=cano(p);float den=smoothstep(1.4,3.4,H);if(hash(c+17.)>den*1.02)return;if(occ(p)>.22)return;
  float ev=textureLod(uEver,wuv(p),0.).r;float q=hash(c+5.5);ty=q<ev*.92+.03?(hash(c+33.)<.72?1.:2.):0.;if(H<5.&&ty==0.&&h>.9&&hAt(p)<380.)ty=3.;H=clamp(H*(.86+.40*r.x)+1.,4.2,25.);
  #ifdef FAR
  H*=1.12;
  #endif
 #endif
  #if !defined(SHADOW)&&!defined(PROBE)
  if(distance(p,uNear.xy)<uNear.z)return; // 가까운 나무는 모형이 대신한다
  if(distance(p,uCam.xz)<3.&&uCam.y<hAt(p)+H)return;
  #endif
  float bare;vec3 cl=leafCol(p,wf>1.5&&ty>2.5?ty+.5:ty,h,bare);H*=mix(.35,1.,fd);
  float W=H*1.12*wf;
  #ifndef LIST
  {
  #ifdef FAR
  float k=max(1.,uBlk.z*1.32/W);W*=k;H*=mix(1.,k,.62);
  #else
  float k=max(1.,uBlk.z*mix(1.45,2.1,smoothstep(2.6,5.2,H))/W);W*=k;H*=mix(1.,k,.42); // 키 작은 숲도 위에서 볼 때 틈 없이 이어지게 수관을 넓힌다
  #endif
  }
  #endif
  #ifdef FAR
  W*=1.45;H*=1.2;
  #endif
  #ifdef PROBE
  if(distance(p,uNear.xy)>=uNear.z)return;oA=vec4(p-uNear.xy,H,W);oB=vec4(cl,ty*2.+step(.5,bare)+h*.998);float pi=float(gl_VertexID)+uOff;gl_Position=vec4((vec2(mod(pi,16.),floor(pi/16.))+.5)/vec2(16.,48.)*2.-1.,0.,1.);gl_PointSize=1.;return;
  #endif
  vec3 b=vec3(p.x,hAt(p)-.25,p.y);vec3 cen=b+vec3(0.,H*.5,0.);
  #ifdef SHADOW
  vec3 vd=uSun;
  #else
  vec3 vd=normalize(uCam-cen);
  #endif
  float yaw=floor(h*8.)*PI*.25;float az=atan(vd.z,vd.x)-yaw;float ai=floor(az/(PI*.25)+.5);float el=asin(clamp(vd.y,-1.,1.))*180./PI;float ei=el<20.?0.:(el<47.?1.:2.);float ea=(ei<.5?8.:(ei<1.5?32.:62.))*PI/180.;
  float a2=ai*PI*.25+yaw;vec3 sd=vec3(cos(a2)*cos(ea),sin(ea),sin(a2)*cos(ea));vec3 rt=normalize(cross(vec3(0.,1.,0.),vd));vec3 up=cross(vd,rt);
  float bu=max(0.,1.-dot(position,position)*.62);vec3 q3=cen+rt*position.x*W*.5+up*position.y*mix(H,W/1.12,wf>1.01?vd.y*vd.y:0.)*.56+vd*bu*W*.42/max(1.,wf*.8);wp=q3;
  float row=ty*2.+step(.5,bare);float col=mod(ai,8.);vec2 t=vec2(col+position.x*.5+.5,(row*3.+ei)+position.y*.5+.5);uv=t/vec2(8.,${TYPES * STATES * 3}.);
  // 찍을 때의 축 → 세계 축(몸통 돌림만)
  float cy=cos(yaw),sy=sin(yaw);fr=mat3(cy,0.,sy,0.,1.,0.,-sy,0.,cy);
  tint=vec4(cl,h);vb=bare;gl_Position=projectionMatrix*viewMatrix*vec4(q3,1.);}`;
const TFS = `in vec2 uv;in vec3 wp;flat in vec4 tint;flat in float vb;flat in mat3 fr;uniform sampler2D uAtA,uAtN;
 void main(){vec4 a=texture(uAtA,uv);
 #ifdef SHADOW
  if(a.a<(vb>.5?.24:.45))discard;o0=vec4(1.);
 #else
  if(wp.y<uClipY)discard;float al;
  if(vb>.5){al=smoothstep(.05,.62,a.a);   // 잎 진 가지는 하늘이 비치게 그린다
  #ifdef DITH
   if(al<.05+.9*fract(52.9829189*fract(dot(floor(gl_FragCoord.xy),vec2(.06711056,.00583715)))))discard;al=1.;
  #else
   if(al<.06)discard;
  #endif
  }else{float cut=.5;float w=fwidth(a.a);al=clamp((a.a-cut)/max(w,.02)+.5,0.,1.);if(al<.06)discard;}
  vec4 n=texture(uAtN,uv);vec3 N=normalize(fr*(n.xyz/max(a.a,.05)*2.-1.));float leaf=n.a/max(a.a,.05);float g=a.r/max(a.a,.05);
  vec3 bark=mix(vec3(.115,.088,.066),vec3(.104,.091,.076),vb);vec3 c=mix(bark*(.6+g*.8),tint.rgb*(.30+1.25*g*g+.12*g),smoothstep(.3,.7,leaf));
  float sw=snowAt(wp.y);if(sw>0.)c=mix(c,vec3(.72,.75,.80),clamp(sw*.95*smoothstep(.3,.95,N.y)*(.35+.65*g),0.,.72));
  float ao=clamp(a.g/max(a.a,.05),0.,1.);float sh=shadow(wp+uSun*2.6,vec3(0.));vec3 V=normalize(uCam-wp);
  vec3 L=lit(c,N,sh,mix(.42,1.,ao));L+=c*uSunC*sh*pow(max(dot(-V,uSun),0.),3.)*.55*leaf*(1.-vb);L*=mix(.62,1.,ao);
  o0=vec4(air(L,wp),al);
 #endif
 }`;
// 가까운 나무 모형: 빛과 그늘은 꼭짓점에서 셈하고, 조각에서는 잎 그림만 읽는다. a: x, z, 높이, 너비  b: 색, 잎 졌는지+무작위
const NVS = `in vec3 position,normal;in vec2 uv;in vec4 a,b;out vec2 u;out vec3 li,f0,f1,wp;out float ny;flat out vec3 tc;flat out float br;uniform float uTy;
 void main(){u=uv;tc=b.rgb;float leaf=step(0.,uv.x),ba=step(1.,b.w),h=fract(b.w)/.998,yaw=floor(h*8.)*PI*.25,cy=cos(yaw),sy=sin(yaw);br=leaf*ba;float ex=step(1.5,uv.y);u.y-=2.*ex;if(ex*ba>.5){gl_Position=vec4(0.,0.,-9.,1.);return;}if(br>.5)u.x=(4.+clamp(uv.x*${LC}.-(uTy<.5?0.:uTy<2.5?1.:uTy-1.),.004,.996))/${LC}.;leaf*=1.-ba;
  vec3 q=position;wp=vec3(a.x+(cy*q.x-sy*q.z)*a.w/1.12,hAt(a.xy)-.25+q.y*a.z,a.y+(sy*q.x+cy*q.z)*a.w/1.12);
  float t=uTime;wp.xz+=(vec2(sin(t*1.1+a.x*.13+a.y*.07),cos(t*.9+a.x*.09-a.y*.11))*.008+vec2(sin(t*2.7+wp.x*1.3+wp.y),cos(t*2.3+wp.z*1.1+wp.y))*.0028*leaf)*q.y*q.y*a.z;
  vec3 n=normalize(vec3(cy*normal.x-sy*normal.z,normal.y,sy*normal.x+cy*normal.z)),V=normalize(uCam-wp);ny=n.y;float nl=length(normal),ao=nl>1.5?nl-2.:clamp(.14+length(q.xz)*2.31+max(q.y-.5,0.)*.95,0.,1.),sh=shadow(wp+uSun*2.6,vec3(0.));
  li=uSunC*(max(dot(n,uSun),0.)*sh+sh*pow(max(dot(-V,uSun),0.),3.)*.55*leaf)+mix(uDown,uUp,n.y*.5+.5)*mix(.42,1.,ao);li*=mix(.62,1.,ao);li+=uSunC*max(uSun.y,0.)*(1.-sh)*mix(.035,.075,leaf);   // 우거진 잎을 뚫고 번지는 빛
 
  f0=air(vec3(0.),wp);f1=air(vec3(1.),wp)-f0;gl_Position=projectionMatrix*viewMatrix*vec4(wp,1.);}`;
const NFS = `in vec2 u;in vec3 li,f0,f1,wp;in float ny;flat in vec3 tc;flat in float br;uniform sampler2D uLeafT;uniform float uTy;
 void main(){if(wp.y<uClipY)discard;vec4 q=texture(uLeafT,max(u,vec2(0.)),u.x>${(5/LC).toFixed(4)}?-1.4:0.);float w=fwidth(q.a),al=1.,g;vec3 c;
  if(br>.5){al=clamp(q.a*1.6,0.,1.);
  #ifdef DITH
   if(al<.05+.9*fract(52.9829189*fract(dot(floor(gl_FragCoord.xy),vec2(.06711056,.00583715)))))discard;al=1.;
  #else
   if(al<.06)discard;
  #endif
   g=.6;c=vec3(.104,.091,.076)*(.75+.5*q.r/max(q.a,.3));}
  else if(u.x>-.001){al=clamp((q.a-.5)/max(w,.02)+.5,0.,1.);
  #ifndef DITH
   if(u.x>${(5/LC).toFixed(4)})al=smoothstep(.16,.84,q.a); // 솔잎은 가장자리가 보송하다
  #endif
   if(al<.06)discard;g=q.r/max(q.a,.5);c=tc*(.30+1.25*g*g+.12*g);}
  else{float r=textureLod(uNoise,vec2((wp.x+wp.z)*2.3,wp.y*.31),0.).b*.6+textureLod(uNoise,vec2((wp.x-wp.z)*5.1,wp.y*.9),0.).g*.4;g=.7;c=mix(vec3(.115,.090,.068),vec3(.215,.102,.055),uTy==1.?smoothstep(.10,.62,u.y)*.85:0.)*(.30+1.35*r);if(uTy==3.)c*=vec3(.92,.92,.96);}
  float sw=snowAt(wp.y);if(sw>0.)c=mix(c,vec3(.72,.75,.80),clamp(sw*.95*smoothstep(.3,.95,ny)*(.35+.65*g),0.,.72));
  o0=vec4(c*li*f1+f0,al);}`;
export class Trees {
  constructor(gl, q, ever) {
    this.q = q; this.scene = new THREE.Group(); TR.uEver.value = tex(ever); this.atlas(gl, q); const qd = new Float32Array([-1, -1, 1, -1, 1, 1, -1, 1]);
    const n = 64, cells = new Float32Array(n * n * 2); for (let i = 0; i < n * n; i++) { cells[i * 2] = i % n; cells[i * 2 + 1] = i / n | 0; }
    this.geo = new THREE.InstancedBufferGeometry(); this.geo.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e9); this.geo.setAttribute('position', new THREE.BufferAttribute(qd, 2)); this.geo.setIndex([0, 1, 2, 0, 2, 3]); this.geo.setAttribute('cell', new THREE.InstancedBufferAttribute(cells, 2)); this.geo.instanceCount = n * n; { const G = this.geo, d = new THREE.InstancedBufferGeometry(), P = [], I = []; for (let j = 0; j < 3; j++) for (let i = 0; i < 3; i++) P.push(i - 1, j - 1); for (let j = 0; j < 2; j++) for (let i = 0; i < 2; i++) { const a = j * 3 + i; (i ^ j) ? I.push(a, a + 1, a + 3, a + 1, a + 4, a + 3) : I.push(a, a + 1, a + 4, a, a + 4, a + 3); } d.boundingSphere = G.boundingSphere; d.setAttribute('position', new THREE.BufferAttribute(new Float32Array(P), 2)); d.setIndex(I); d.setAttribute('cell', G.attributes.cell); d.instanceCount = n * n; this.dome = d; }
    this.gl = gl; this.all = []; this.initNear();
    this.n = n; const [a, b, c] = q.treeR; this.rings = [{ sp: 5.2, r0: 0, r1: a, far: 0 }, { sp: 8.6, r0: a, r1: b, far: 0 }, { sp: 17, r0: b, r1: c, far: 1 }]; this.pool = this.rings.map(() => []); this.box = new THREE.Box3(); DEC.uTr.value = b * .95; this.lists = [];
  }
  mats(defs, un) { const o = { uniforms: { ...TR, uDA: DEC.uDA, uWA: DEC.uWA, uDB: DEC.uDB, ...un }, side: THREE.DoubleSide }; const m = mat({ ...o, defines: { ...defs, ...(this.q.msaa > 0 ? {} : { DITH: 1 }) }, vs: TCOL + TVS, fs: TFS }); m.alphaToCoverage = this.q.msaa > 0; const s = mat({ ...o, defines: { ...defs, SHADOW: 1 }, vs: TCOL + TVS, fs: TFS }); return [m, s]; }
  atlas(gl, q) {
    const T = q.id === 'low' ? 112 : q.id === 'mid' ? 168 : 224, w = AZ * T, rows = TYPES * STATES * 3, h = rows * T; const rt = new THREE.WebGLRenderTarget(w, h, { count: 2, depthBuffer: true, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, anisotropy: 2 }); rt.textures.forEach(t => { t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; });
    const lt = leafTex(); TR.uLeafT.value = lt; this.models = []; const m = new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, side: THREE.DoubleSide, uniforms: { t: { value: lt }, bare: { value: 0 }, lt: { value: 0 } }, vertexShader: `precision highp float;in vec3 position,normal;in vec2 uv;uniform mat4 projectionMatrix,modelViewMatrix;uniform float bare,lt;out vec3 n,p;out vec2 u;void main(){n=normal;p=position;u=uv;if(bare>.5&&uv.x>-.5)u.x=(4.+clamp(uv.x*${LC}.-lt,.004,.996))/${LC}.;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
      fragmentShader: 'precision highp float;in vec3 n,p;in vec2 u;uniform sampler2D t;uniform float bare;layout(location=0) out vec4 a;layout(location=1) out vec4 b;void main(){float g=.6,l=0.;if(u.x>=0.){vec4 q=texture(t,u);if(q.a<(bare>.5?.16+.62*fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))):.5))discard;g=bare>.5?.62:q.r/max(q.a,.5);l=1.-bare;}else g=.5+.4*fract(sin(dot(floor(p.xy*90.),vec2(12.9,78.2)))*437.5);float r=length(p.xz)*2.2;float ao=clamp(.14+r*1.05+max(p.y-.5,0.)*.95,0.,1.);ao*=.8+.2*fract(sin(dot(floor(p.xyz*14.),vec3(12.9,78.2,37.7)))*437.5);a=vec4(g,ao,0.,1.);b=vec4(normalize(n)*.5+.5,l);}' });
    const sc = new THREE.Scene(), cam = new THREE.OrthographicCamera(-.56, .56, .56, -.56, 0, 6), me = new THREE.Mesh(new THREE.BufferGeometry(), m); me.frustumCulled = false; sc.add(me); gl.setRenderTarget(rt); const cc = gl.getClearColor(new THREE.Color()), ca = gl.getClearAlpha(); gl.setClearColor(0, 0); gl.clear(); const ac = gl.autoClear; gl.autoClear = false;
    for (let t = 0; t < TYPES; t++) { const g = grow(t, [4600, 3000, 2600, 5200, 3400][t]); this.models.push(grow(t, (q.id === 'low' ? [420, 300, 420, 420, 420] : [900, 560, 760, 900, 800])[t])); for (let s = 0; s < STATES; s++) { me.geometry = g; const bare = s && t !== 1 && t !== 2; m.uniforms.bare.value = bare ? 1 : 0; m.uniforms.lt.value = g.userData.lt; g.setDrawRange(0, bare ? g.userData.wood + 1700 * 6 : Infinity); for (let e = 0; e < 3; e++) for (let a = 0; a < AZ; a++) { const A = a * Math.PI / 4, E = EL[e] * Math.PI / 180, d = new THREE.Vector3(Math.cos(A) * Math.cos(E), Math.sin(E), Math.sin(A) * Math.cos(E)); cam.position.set(0, .5, 0).addScaledVector(d, 3); cam.lookAt(0, .5, 0); cam.updateMatrixWorld(); const row = (t * 2 + s) * 3 + e; rt.viewport.set(a * T, row * T, T, T); rt.scissor.copy(rt.viewport); rt.scissorTest = true; gl.setRenderTarget(rt); gl.render(sc, cam); } } }
    rt.viewport.set(0, 0, w, h); rt.scissorTest = false; gl.setRenderTarget(null); gl.autoClear = ac; gl.setClearColor(cc, ca); TR.uAtA.value = rt.textures[0]; TR.uAtN.value = rt.textures[1]; this.rt = rt;
  }
  // 한 그루씩 자리를 정한 나무(가로수, 명소의 나무): [x,z,높이,종류]
  list(a, far = 3200, sh, own) { if (!a.length) return; const g = new THREE.InstancedBufferGeometry(), tr = new Float32Array(a.length * 4), tt = new Float32Array(a.length); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e9); a.forEach((t, i) => { tr.set([t[0], t[1], t[2], rnd(i * 7 + 3)], i * 4); tt[i] = t[3]; }); g.setAttribute('position', this.dome.attributes.position); g.setIndex(this.dome.index); g.setAttribute('cell', new THREE.InstancedBufferAttribute(new Float32Array(a.length * 2), 2)); g.setAttribute('tr', new THREE.InstancedBufferAttribute(tr, 4)); g.setAttribute('tt', new THREE.InstancedBufferAttribute(tt, 1)); g.instanceCount = a.length; const [m, s] = this.mats({ LIST: 1 }, { uBlk: { value: new THREE.Vector4() }, uRng: { value: new THREE.Vector3(0, Math.min(far, this.q.treeR[2]), 0) }, ...own?.un }); const me = new THREE.Mesh(g, m); me.frustumCulled = false; this.scene.add(me); sh?.add(me, s); if (own?.un) return me; this.all.push([me, tr, tt]); if (this.nr) this.nr.stale = 1; if (!own) this.lists.push([g, a]); return me; }
  // 로터리 가운데처럼 눈에 띄는 나무: 멀리서는 그림으로, 가까이서는 늘 모형으로 세운다
  stars(a, sh) {
    if (!a.length) return; const id = this.q.id, R = { low: 170, mid: 340, high: 600 }[id] || 300, un = { uNear: { value: new THREE.Vector3(1e9, 0, R) } }, me = this.list(a, 3200, sh, { un }), T = {}; a.forEach((t, i) => (T[Math.floor(t[3] + .001) + (t[3] % 1 > .28 ? 10 : t[3] % 1 < .1 ? 20 : 0)] ||= []).push(i));
    const ms = Object.entries(T).map(([key, L]) => { const t = key % 10, wide = key == 13 || key == 11 ? 2 : 0, n = { low: 420, mid: 1100, high: 1900 }[id] || 900, kind = t === 3 ? (wide ? 'zelkova' : 'cherry') : t === 1 ? (wide ? 'pine' : key > 20 ? 'tall' : 'garden') : t ? 0 : 'upright', g0 = kind ? stand(oldTree(kind, n * (wide ? 2 : 1) * (t === 1 ? id === 'low' ? 1.5 : 2 : 1), { low: .4, mid: .8, high: 1 }[id])) : grow(t, n), g = new THREE.InstancedBufferGeometry(); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e9); for (const k of ['position', 'normal', 'uv']) g.setAttribute(k, g0.attributes[k]); g.setIndex(g0.index); for (const k of ['a', 'b']) g.setAttribute(k, new THREE.InstancedBufferAttribute(new Float32Array(L.length * 4), 4)); g.instanceCount = 0; const m = mat({ side: THREE.DoubleSide, uniforms: { uLeafT: TR.uLeafT, uTy: { value: +t } }, defines: this.q.msaa > 0 ? {} : { DITH: 1 }, vs: NVS, fs: NFS }); m.alphaToCoverage = this.q.msaa > 0; const e = new THREE.Mesh(g, m); e.frustumCulled = false; e.visible = false; this.scene.add(e); return [t, L, e, wide || 1]; });
    this.star = { a, me, un, R, ms, x: 1e9, z: 0, s: -1 };
  }
  starUp(p) {
    const S = this.star; if (!S) return; const v = U.uSeason.value, s = v < .4 ? 0 : v < 1.5 ? 1 : v < 2.5 ? 2 : 3; if (S.s === s && !S.stale && Math.hypot(p.x - S.x, p.z - S.z) < S.R * .06) return; S.s = s; S.x = p.x; S.z = p.z; S.stale = 0; S.un.uNear.value.set(p.x, p.z, S.R); const mix = (a, b, t) => a.map((q, i) => q + (b[i] - q) * t), f1 = q => q - Math.floor(q);
    for (const [t, L, e, wide] of S.ms) { const A = e.geometry.attributes.a, B = e.geometry.attributes.b; let c = 0; for (const i of L) { const q = S.a[i]; if (Math.hypot(q[0] - p.x, q[1] - p.z) >= S.R || this.sf?.(q[0], q[1], 1)) continue; const h = rnd(i * 7 + 3), wf = 1 + (q[3] - t) * 2; let k = t === 1 ? [.062, .079, .032] : mix([.050, .092, .022], [.078, .118, .028], h), bare = 0; if (t !== 1) { if (s === 0) k = wf > 1.5 ? mix([.13, .19, .045], [.10, .16, .05], h) : mix([.62, .40, .44], [.72, .55, .57], h); else if (s === 2) k = mix([.36, .17, .035], [.32, .085, .025], h); else if (s === 3) { k = [.12, .085, .06]; bare = 1; } } else if (s === 3) k = [.064, .068, .036];
        const z = t === 1 ? mix([.90, .98, 1], [1.05, 1.03, .92], f1(h * 13.3)) : mix([.80, .94, .96], [1.24, 1.09, .74], .3 + .4 * f1(h * 13.3)), g = .80 + .34 * f1(h * 7.7); A.array.set([q[0], q[1], q[2], q[2] * 1.12 * wf / wide], c * 4); B.array.set([k[0] * z[0] * g, k[1] * z[1] * g, k[2] * z[2] * g, bare + h * .998], c * 4); c++; } A.needsUpdate = B.needsUpdate = true; e.geometry.instanceCount = c; e.visible = c > 0; }
  }
  clear(f) { this.sf = f; if (this.star) this.star.stale = 1; for (const [g, a] of this.star ? [...this.lists, [this.star.me.geometry, this.star.a]] : this.lists) { const t = g.attributes.tr; a.forEach((q, i) => t.array[i * 4 + 2] = f && f(q[0], q[1], 1) ? 0 : q[2]); t.needsUpdate = true; } if (this.nr) this.nr.stale = 1; } // 시설이 선 자리의 가로수는 비운다
  // 걷거나 낮게 볼 때: 둘레의 나무 자리를 그래픽 카드로 셈해 되읽고, 종류마다 모형을 그 자리에 세운다
  initNear() {
    const gl = this.gl, q = this.q; this.nr = null; if (!gl.extensions.has('EXT_color_buffer_float')) return; const R = { low: 15, mid: 23, high: 34 }[q.id] || 20, n = 256;
    const rt = new THREE.WebGLRenderTarget(16, 48, { count: 2, type: THREE.FloatType, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, depthBuffer: false }), scene = new THREE.Scene(), uN = { value: new THREE.Vector3(0, 0, R) }, base = { ...TR, uDA: DEC.uDA, uWA: DEC.uWA, uDB: DEC.uDB, uNear: uN, uRng: { value: new THREE.Vector3(0, 1e6, 0) } }, fs = 'flat in vec4 oA,oB;layout(location=1) out vec4 o1;void main(){o0=oA;o1=oB;}';
    const pts = [0, 1].map(k => { const g = new THREE.BufferGeometry(), c = new Float32Array(n * 2); if (!k) for (let i = 0; i < n; i++) { c[i * 2] = i % 16; c[i * 2 + 1] = i >> 4; } g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 2), 2)); g.setAttribute('cell', new THREE.BufferAttribute(c, 2)); if (k) { g.setAttribute('tr', new THREE.BufferAttribute(new Float32Array(n * 4), 4)); g.setAttribute('tt', new THREE.BufferAttribute(new Float32Array(n), 1)); } g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e9); const m = new THREE.Points(g, mat({ uniforms: { ...base, uOff: { value: k * n }, uBlk: { value: new THREE.Vector4(0, 0, 5.2, 0) } }, defines: k ? { PROBE: 1, LIST: 1 } : { PROBE: 1 }, vs: TCOL + TVS, fs, depthTest: false, depthWrite: false })); m.frustumCulled = false; scene.add(m); return m; });
    const mesh = this.models.map((g0, t) => { const g = new THREE.InstancedBufferGeometry(); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e9); for (const k of ['position', 'normal', 'uv']) g.setAttribute(k, g0.attributes[k]); g.setIndex(g0.index); for (const k of ['a', 'b']) { const at = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4); at.setUsage(THREE.DynamicDrawUsage); g.setAttribute(k, at); } g.instanceCount = 0; const m = mat({ side: THREE.DoubleSide, uniforms: { uLeafT: TR.uLeafT, uTy: { value: t } }, defines: q.msaa > 0 ? {} : { DITH: 1 }, vs: NVS, fs: NFS }); m.alphaToCoverage = q.msaa > 0; const e = new THREE.Mesh(g, m); e.frustumCulled = false; e.visible = false; this.scene.add(e); return e; });
    this.nr = { R, uN, rt, scene, cam: new THREE.Camera(), pts, mesh, b: [new Float32Array(16 * 48 * 4), new Float32Array(16 * 48 * 4)], on: 0, busy: 0, stale: 0, x: 1e9, z: 0, t: 0, bad: 0 };
  }
  nearOff() { const n = this.nr; if (n?.on) { n.on = 0; TR.uNear.value.z = 0; for (const m of n.mesh) m.visible = false; } }
  near(p, up, full) {
    const n = this.nr; if (!n || n.bad > 2) return; if (up > n.R + 6) return this.nearOff(); const now = performance.now(), fade = U.uColM.value > .001; if (n.busy || !full && n.on && Math.hypot(p.x - n.x, p.z - n.z) < 3.5 && !((n.stale || fade) && now - n.t > 600)) return;
    const gl = this.gl, x = p.x, z = p.z, R = n.R, [g, l] = n.pts, tr = l.geometry.attributes.tr, tt = l.geometry.attributes.tt; n.stale = 0; n.t = now; n.uN.value.set(x, z, R); g.material.uniforms.uBlk.value.set(Math.floor(x / 5.2) - 8, Math.floor(z / 5.2) - 8, 5.2, 0); let c = 0;
    this.all = this.all.filter(e => e[0].parent); for (const [, a, t] of this.all) for (let i = 0, k = 0; k < t.length && c < 256; i += 4, k++) if (a[i + 2] > .1 && Math.abs(a[i] - x) < R && Math.abs(a[i + 1] - z) < R) { tr.array.set(a.subarray(i, i + 4), c * 4); tt.array[c++] = t[k]; }
    tr.needsUpdate = tt.needsUpdate = true; l.geometry.setDrawRange(0, c); l.visible = c > 0;
    const o = gl.getRenderTarget(), cc = gl.getClearColor(new THREE.Color()), ca = gl.getClearAlpha(), ac = gl.autoClear; gl.autoClear = false; gl.setRenderTarget(n.rt); gl.setClearColor(0, 0); gl.clear(true, false, false); gl.render(n.scene, n.cam); gl.setRenderTarget(o); gl.setClearColor(cc, ca); gl.autoClear = ac;
    if (full) { n.b.forEach((b, i) => gl.readRenderTargetPixels(n.rt, 0, 0, 16, 48, b, undefined, i)); this.stand(x, z); return; }
    n.busy = 1; Promise.all(n.b.map((b, i) => gl.readRenderTargetPixelsAsync(n.rt, 0, 0, 16, 48, b, undefined, i))).then(() => { n.busy = 0; if (n.want) this.stand(x, z); }).catch(() => { n.busy = 0; n.bad++; });
  }
  stand(x, z) {
    const n = this.nr, [A, B] = n.b, c = [0, 0, 0, 0, 0], at = n.mesh.map(m => [m.geometry.attributes.a, m.geometry.attributes.b]);
    for (let i = 0; i < A.length; i += 4) { if (!(A[i + 2] > .1)) continue; const w = B[i + 3], t = Math.min(4, w / 2 | 0), k = c[t]++ * 4; at[t][0].array.set([x + A[i], z + A[i + 1], A[i + 2], A[i + 3]], k); at[t][1].array.set([B[i], B[i + 1], B[i + 2], w - t * 2], k); }
    n.mesh.forEach((m, t) => { m.geometry.instanceCount = c[t]; m.visible = c[t] > 0; at[t][0].needsUpdate = at[t][1].needsUpdate = true; }); n.x = x; n.z = z; n.on = 1; n.count = c; TR.uNear.value.set(x, z, n.R);
  }
  update(cam, fr, sh, full) {
    const p = cam.position, gy = ter.at(p.x, p.z), up = p.y - gy; this.starUp(p); if (this.nr) { this.nr.want = up <= this.nr.R + 6; this.near(p, up, full); } let tot = 0; this.rings.forEach((r, k) => { const bs = r.sp * this.n, pool = this.pool[k]; let u = 0; if (up < r.r1) { const R = Math.sqrt(Math.max(r.r1 * r.r1 - Math.max(0, up - 250) ** 2, 0)), x0 = Math.floor((p.x - R) / bs), x1 = Math.floor((p.x + R) / bs), z0 = Math.floor((p.z - R) / bs), z1 = Math.floor((p.z + R) / bs);
        for (let z = z0; z <= z1; z++) for (let x = x0; x <= x1; x++) { const cx = clamp(p.x, x * bs, (x + 1) * bs) - p.x, cz = clamp(p.z, z * bs, (z + 1) * bs) - p.z, near = Math.hypot(cx, cz); if (near > R) continue; const fx = Math.max(Math.abs(x * bs - p.x), Math.abs((x + 1) * bs - p.x)), fz = Math.max(Math.abs(z * bs - p.z), Math.abs((z + 1) * bs - p.z)); if (Math.hypot(fx, fz, up) < r.r0 * .86) continue;
          const y = ter.at((x + .5) * bs, (z + .5) * bs); this.box.min.set(x * bs, y - 160, z * bs); this.box.max.set((x + 1) * bs, y + 190, (z + 1) * bs); const vis = !fr || fr.intersectsBox(this.box); if (!vis && !(k === 0 && near < 260)) continue;
          let m = pool[u]; if (!m) { const un = { uBlk: { value: new THREE.Vector4(0, 0, r.sp, k * 13.1) }, uRng: { value: new THREE.Vector3(r.r0, r.r1, 0) } }; const [a, s] = this.mats(r.far ? { FAR: 1 } : {}, un); m = new THREE.Mesh(k === 0 || k === 1 && this.q.id === 'high' ? this.dome : this.geo, a); m.frustumCulled = false; m.userData.un = un; this.scene.add(m); if (k < 2) sh?.add(m, s, k === 0 ? 3 : 2); pool.push(m); } m.visible = true; m.userData.un.uBlk.value.set(x * this.n, z * this.n, r.sp, k * 13.1); u++; } }
      tot += u; for (; u < pool.length; u++) pool[u].visible = false; }); return tot; }
}
// 가로수: 시내 큰길 양쪽
export function streetTrees() { const out = []; let k = 1; for (const r of roads.seg) { if (r.f & 3 || r.k > 4 || r.k < 2 || r.f & 16 || r.ring) continue; const m = r.P[0]; if (Math.hypot(m[0] - 300, m[1] + 100) > 3600) continue; let L = 0, nx = 7; for (let i = 1; i < r.P.length; i++) { const a = r.P[i - 1], b = r.P[i], l = Math.hypot(b[0] - a[0], b[1] - a[1]); if (l < .1) continue; const ux = (b[0] - a[0]) / l, uz = (b[1] - a[1]) / l; while (nx < L + l) { const t = nx - L, o = (r.w || 9) / 2 + 1.7; for (const s of r.f & 4 ? [1] : [-1, 1]) if (rnd(k++) < .86) { const X = a[0] + ux * t - uz * o * s, Z = a[1] + uz * t + ux * o * s, h = 6 + rnd(k++) * 3.5; if (!onRing(X, Z, 2.2)) out.push([X, Z, h, 3]); } nx += 11 + rnd(k++) * 2; } L += l; } } return out; }
