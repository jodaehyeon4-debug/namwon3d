// 해 그림자 지도 두 장(가까운 곳은 곱게, 넓은 곳은 성기게)
import { THREE, U } from './core.js';
export const CAST_FS = 'void main(){}';
export class Shadows {
  constructor(gl, q) { this.gl = gl; this.n = q.shadow; this.scene = new THREE.Scene(); this.c = [0, 1].map(() => { const rt = new THREE.WebGLRenderTarget(this.n, this.n, { depthBuffer: true }); rt.depthTexture = new THREE.DepthTexture(this.n, this.n, THREE.UnsignedIntType); rt.depthTexture.minFilter = rt.depthTexture.magFilter = THREE.LinearFilter; rt.depthTexture.compareFunction = THREE.LessEqualCompare; return { rt, cam: new THREE.OrthographicCamera(-1, 1, 1, -1, 1, 2), key: '', fr: new THREE.Frustum() }; }); this.t = 0; this.dirty = 2; }
  add(m, mat, cascades = 3) { const s = new THREE.Mesh(m.geometry, mat); s.frustumCulled = m.frustumCulled; s.matrixAutoUpdate = false; s.matrix.copy(m.matrixWorld); s.userData = { src: m, k: cascades }; this.scene.add(s); m.userData.sh = s; return s; }
  remove(m) { if (m.userData.sh) { this.scene.remove(m.userData.sh); m.userData.sh = null; } }
  update(focus, r0, r1, force) {
    const on = U.uSun.value.y > .03 && U.uSunC.value.y > .03; U.uShOn.value = on ? 1 : 0; if (!on) return 0; let done = 0; const bias = new THREE.Matrix4().set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1);
    [r0, r1].forEach((r, i) => { const c = this.c[i]; r = Math.pow(1.25, Math.ceil(Math.log(r) / Math.log(1.25))); const tx = 2 * r / this.n, L = U.uSun.value, right = new THREE.Vector3(L.z, 0, -L.x).normalize(), up = new THREE.Vector3().crossVectors(L, right); const sn = r * .12, a = Math.round(focus.dot(right) / sn) * sn, b = Math.round(focus.dot(up) / sn) * sn, d = focus.dot(L);
      const key = [r.toFixed(1), a.toFixed(1), b.toFixed(1), L.x.toFixed(3), L.y.toFixed(3), Math.round(d / (r * .5))].join(); if (!force && !this.dirty && key === c.key) return; if (!force && done) return; c.key = key; done++;
      const cam = c.cam, P = new THREE.Vector3().addScaledVector(right, a).addScaledVector(up, b).addScaledVector(L, d); cam.left = -r; cam.right = r; cam.top = r; cam.bottom = -r; const dp = Math.max(r * 2.2, 500); cam.near = 0; cam.far = dp * 2; cam.up.copy(up); cam.position.copy(P).addScaledVector(L, dp); cam.lookAt(P); cam.updateProjectionMatrix(); cam.updateMatrixWorld();
      this.scene.children.forEach(s => { s.visible = s.userData.src.visible && s.userData.src.userData.live !== false && !!(s.userData.k & (1 << i)); });
      const o = U.uShA.value, o2 = U.uShB.value; U.uShA.value = U.uShB.value = null; this.gl.setRenderTarget(c.rt); this.gl.clear(); this.gl.render(this.scene, cam); this.gl.setRenderTarget(null); U.uShA.value = o; U.uShB.value = o2;
      const M = i ? U.uShMB : U.uShMA; M.value.multiplyMatrices(bias, new THREE.Matrix4().multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse)); (i ? U.uShB : U.uShA).value = c.rt.depthTexture; const t = U.uShT.value, z = (tx * 1.3 + .04) / (dp * 2); U.uShZ.value[i ? 'y' : 'x'] = z; if (i) { t.y = 1 / this.n; t.w = tx * 1.9; } else { t.x = 1 / this.n; t.z = tx * 1.9; } });
    if (done && this.dirty) this.dirty--; return done;
  }
}
