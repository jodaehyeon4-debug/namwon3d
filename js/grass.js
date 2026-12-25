// 가까운 땅의 풀과 벼: 카메라 둘레에만 포기를 세우고, 그 자리의 땅 자료로 키와 색을 정한다
import { THREE, U, mat, ter } from './core.js';
import { DEC } from './decal.js';
const VS = `in vec3 position;in float bl;uniform vec4 uG;uniform highp sampler2DArray uDA,uWA;uniform vec3 uDB[4];uniform float uFlood;out vec3 wp;out vec3 vc;out float vt;out float vo;out vec3 vn;
 void main(){gl_Position=vec4(0.,0.,-9.,1.);wp=vec3(0.);vc=vec3(0.);vt=0.;vo=.45;vn=vec3(0.,1.,0.);
  int n=int(uG.z);vec2 ij=vec2(gl_InstanceID%n,gl_InstanceID/n);vec2 c=floor(uG.xy/uG.w)+ij-uG.z*.5;vec2 r=hash2(c*1.31+7.);vec2 p=(c+r)*uG.w;float R=uG.z*uG.w*.5;float dc=distance(p,uG.xy);float fd=1.-smoothstep(R*.55,R,dc+r.x*R*.18);if(fd<=.02)return;
  vec4 l=textureLod(uLand,wuv(p),0.);float can=l.r*32.,h=hash(c+31.);
  float dec=0.,wa=0.,fd2=0.;vec3 dcol=vec3(0.);vec2 u=(p-uDB[0].xy)/uDB[0].z;if(max(abs(u.x),abs(u.y))<.48){vec4 q=textureLod(uDA,vec3(u+.5,0.),0.);dec=q.a;dcol=q.rgb*q.rgb;q=textureLod(uWA,vec3(u+.5,0.),0.);wa=q.r;can=q.b*32.;fd2=q.a;}else{u=(p-uDB[1].xy)/uDB[1].z;vec4 q=textureLod(uDA,vec3(u+.5,1.),0.);dec=q.a;dcol=q.rgb*q.rgb;q=textureLod(uWA,vec3(u+.5,1.),0.);wa=q.r;can=q.b*32.;fd2=q.a;}
  if(wa>.36)return;bool lawn=dec>.3&&dcol.g>dcol.r*1.04&&dcol.g>dcol.b*1.7;if(dec>.3&&!lawn)return;
  float n2b=noi(p*.11).b;if(!lawn&&dcol.g<dcol.r*1.02&&fd2<.5&&h>.35)return;{float hi=max(dcol.r,max(dcol.g,dcol.b)),sa=(hi-min(dcol.r,min(dcol.g,dcol.b)))/max(hi,.01);if(!lawn&&fd2<.5&&sa<.20+.16*hash(c+3.7))return;}
  float crop=step(.5,fd2)*(1.-step(.5,dec));float s=uSeason;vec3 m=dcol;
  float H;vec3 a,b;float w=.012;
  if(crop>.5&&!lawn){float sum=smoothstep(.6,1.,s)*(1.-smoothstep(1.7,2.3,s)),aut=smoothstep(1.4,2.,s)*(1.-smoothstep(2.4,2.9,s));H=.10+.62*sum*step(.9,s)+.16*step(.6,s)*step(s,.9)+.66*aut;if(s<.5||s>2.7)H=.07+.10*h;H*=.8+.4*h;
    a=mix(vec3(.10,.085,.05),vec3(.030,.060,.014),sum);b=mix(vec3(.17,.15,.07),vec3(.105,.185,.036),sum);a=mix(a,vec3(.13,.095,.025),aut);b=mix(b,vec3(.42,.29,.07),aut);a=mix(a,m*.55,.6);b=mix(b,m*1.35,.68);w=.010;}
  else{H=lawn?.055+.05*h:(.10+.34*n2b*n2b+.22*h*h)*(can>4.?1.25:1.);if(can>5.&&h>.42)return;float dry=step(s,.4)*.45+smoothstep(1.4,2.,s)*.6+smoothstep(2.3,3.,s)*.35;a=mix(vec3(.038,.058,.016),vec3(.12,.095,.045),dry);b=mix(vec3(.115,.165,.040),vec3(.30,.245,.125),dry);a=mix(a,m*.55,.35);b=mix(b,m*1.5,.4);if(lawn){a=mix(a,m,.92);b=mix(b,m*(1.12+.36*hash(c+9.1)),.92);vo=1.;}if(!lawn&&s<2.3&&h>.955&&position.y>.75)b=h>.98?vec3(.72,.70,.62):vec3(.70,.50,.06);}
  H*=fd;vec3 g=vec3(p.x,hAt(p),p.y);float ya=h*6.283+bl*2.39996;vec2 d=vec2(cos(ya),sin(ya));float t=position.y;float lean=(.25+.5*hash(c+bl))*t*t;
  float wi=(noi(p*.012+uTime*vec2(.045,.02)).r-.35)*.75+(noi(p*.09+uTime*.07).g-.5)*.4;
  float wid=max(w,distance(g,uCam)*.00085)*(crop>.5?1.:1.1);vec3 q=g;q.xz+=d*(.05+.11*hash(c+bl*3.1))*(crop>.5?.9:1.6)*(bl/6.+.3)+d*lean*H*.7+vec2(.8,.45)*wi*t*t*H*.55;vec2 sd=vec2(-d.y,d.x);vec2 toC=normalize(uCam.xz-g.xz);sd=normalize(mix(sd,vec2(-toC.y,toC.x)*sign(dot(sd,vec2(-toC.y,toC.x))+1e-4),.55));q.xz+=sd*position.x*wid;q.y+=t*H*(1.-.18*lean);
  wp=q;vt=t;vc=mix(a,b,t*t*.75+.25*t)*(lawn?.9+.2*hash(c+bl*7.):.75+.5*hash(c+bl*7.));vec3 N=normalize(textureLod(uNrm,wuv(p),0.).xyz*2.-1.);vn=normalize(vec3(d.x*.35,1.,d.y*.35));gl_Position=projectionMatrix*viewMatrix*vec4(q,1.);}`;
const FS = `in vec3 wp;in vec3 vc;in float vt;in float vo;in vec3 vn;void main(){float sh=shadow(wp,vec3(0.,1.,0.));vec3 V=normalize(uCam-wp);vec3 c=mix(vc,vec3(.72,.75,.8),snowAt(wp.y)*vt*.7);vec3 L=lit(c,normalize(vn),sh,vo+(1.-vo)*vt);L+=c*uSunC*sh*vt*(.18+.75*pow(max(dot(-V,uSun),0.),4.));o0=vec4(air(L,wp),0.);}`; // 투명도 0은 '풀'이라는 표시다: 구석 그늘을 잴 때 땅처럼 다룬다
export class Grass {
  constructor(scene, q) {
    this.ok = q.id !== 'low'; if (!this.ok) return; const hi = q.id === 'high', B = hi ? 7 : 5, n = hi ? 260 : 150, sp = hi ? .36 : .42; const P = [], L = [], I = [];
    for (let b = 0; b < B; b++) { const o = P.length / 3; for (const [x, y] of [[-1, 0], [1, 0], [-.75, .5], [.75, .5], [0, 1]]) { P.push(x, y, 0); L.push(b); } I.push(o, o + 1, o + 2, o + 2, o + 1, o + 3, o + 2, o + 3, o + 4); }
    const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(P), 3)); g.setAttribute('bl', new THREE.BufferAttribute(new Float32Array(L), 1)); g.setIndex(I); g.instanceCount = n * n; this.v = { value: new THREE.Vector4(0, 0, n, sp) };
    this.m = new THREE.Mesh(g, mat({ vs: VS, fs: FS, side: THREE.DoubleSide, uniforms: { uG: this.v, uDA: DEC.uDA, uWA: DEC.uWA, uDB: DEC.uDB, uFlood: DEC.uFlood } })); this.m.frustumCulled = false; scene.add(this.m);
  }
  update(cam, up) { if (!this.ok) return; const p = cam.position; this.m.visible = up < 22; if (!this.m.visible) return; const R = this.v.value.z * this.v.value.w * .5, d = new THREE.Vector3(); cam.getWorldDirection(d); const l = Math.hypot(d.x, d.z) || 1; this.v.value.x = p.x + d.x / l * R * .72; this.v.value.y = p.z + d.z / l * R * .72; }
}
