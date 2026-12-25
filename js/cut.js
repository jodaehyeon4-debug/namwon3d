// 시설이 들어선 자리의 손으로 지은 모형을 걷어 낸다. 건물은 한 귀퉁이만 걸려도 통째로, 담장이나 다리처럼 긴 것은 걸린 곳만 걷는다
import { ter } from './core.js';
const CELL = 3, LONG = 120, sets = [], cars = [], key = (x, z) => (Math.floor(x / CELL) + 20000) * 40000 + Math.floor(z / CELL) + 20000;
let F = null; // 시설 자리인지 묻는 셈
export const cuttable = (m, ...one) => sets.push({ m, one, T: null, cut: false, off: new Set(), id: new Map() });
export const cuttableCars = m => cars.push(m);
// 삼각형마다 가운데 자리를 적고, 키가 큰 칸끼리 이어진 덩이를 건물 하나로 본다
function make(s) {
  const tall = new Map();
  s.T = s.m.map(e => { const p = e.geometry.attributes.position.array, I = e.geometry.index.array.slice(), M = e.matrixWorld.elements, n = I.length / 3, X = new Float32Array(n), Z = new Float32Array(n);
    for (let t = 0; t < n; t++) { const a = I[t * 3] * 3, b = I[t * 3 + 1] * 3, c = I[t * 3 + 2] * 3, x = (p[a] + p[b] + p[c]) / 3, y = (p[a + 1] + p[b + 1] + p[c + 1]) / 3, z = (p[a + 2] + p[b + 2] + p[c + 2]) / 3; X[t] = M[0] * x + M[4] * y + M[8] * z + M[12]; Z[t] = M[2] * x + M[6] * y + M[10] * z + M[14]; if (M[5] * Math.max(p[a + 1], p[b + 1], p[c + 1]) + M[13] > ter.at(X[t], Z[t]) + 2.6) tall.set(key(X[t], Z[t]), [X[t], Z[t]]); }
    return { I, X, Z, G: null }; });
  let id = 0; const near = k => [1, -1, 40000, -40000, 40001, 39999, -40001, -39999].map(d => k + d);
  for (const k0 of tall.keys()) { if (s.id.has(k0)) continue; const q = [k0]; s.id.set(k0, ++id); let x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9; for (let i = 0; i < q.length; i++) { const [x, z] = tall.get(q[i]); x0 = Math.min(x0, x); x1 = Math.max(x1, x); z0 = Math.min(z0, z); z1 = Math.max(z1, z); for (const k of near(q[i])) if (tall.has(k) && !s.id.has(k)) { s.id.set(k, id); q.push(k); } } if (Math.max(x1 - x0, z1 - z0) > LONG) for (const k of q) s.id.set(k, 0); }
  for (const t of s.T) { t.G = new Int32Array(t.X.length); for (let i = 0; i < t.G.length; i++) { const k = key(t.X[i], t.Z[i]); let g = s.id.get(k); if (g === undefined) { g = 0; for (const j of near(k)) if (s.id.get(j)) { g = s.id.get(j); break; } } t.G[i] = g; } }
}
export const cutAt = (x, z) => !!F && (F(x, z, 0) || sets.some(s => s.off.size && s.off.has(s.id.get(key(x, z)))));
// f(x, z, 여유): 시설 자리인가, L: 시설마다 [x, z, 반지름], solid: 걸을 때 막는 자리들
export function cutOut(f, L, solid) {
  F = f;
  for (const s of sets) {
    const hit = !!f && s.m.some(e => { const b = e.geometry.boundingSphere, M = e.matrixWorld.elements, x = M[0] * b.center.x + M[8] * b.center.z + M[12], z = M[2] * b.center.x + M[10] * b.center.z + M[14]; return L.some(p => Math.hypot(p[0] - x, p[1] - z) < p[2] + b.radius); });
    s.off.clear(); if (!hit && !s.cut) continue; if (hit && !s.T) make(s); if (hit) for (const t of s.T) for (let i = 0; i < t.G.length; i++) if (t.G[i] && !s.off.has(t.G[i]) && f(t.X[i], t.Z[i], 0)) s.off.add(t.G[i]);
    s.cut = false; s.m.forEach((e, k) => { const t = s.T[k], ix = e.geometry.index, A = ix.array; let n = 0; for (let i = 0; i < t.G.length; i++) { if (hit && (t.G[i] ? s.off.has(t.G[i]) : f(t.X[i], t.Z[i], 0))) continue; A[n++] = t.I[i * 3]; A[n++] = t.I[i * 3 + 1]; A[n++] = t.I[i * 3 + 2]; } if (n < A.length) s.cut = true; ix.needsUpdate = true; e.geometry.setDrawRange(0, n); });
    for (const e of s.one) e.visible = !cutAt(e.position.x, e.position.z); // 깃발이나 간판처럼 따로 그린 것
  }
  for (const e of cars) { const a = e.geometry.attributes.ia.array, b = e.geometry.attributes.ib; for (let i = 0; i < b.count; i++) b.array[i * 4 + 3] = f && f(a[i * 4], a[i * 4 + 2], 1) ? 0 : 1; b.needsUpdate = true; }
  for (const o of solid) { if (!f || !L.some(p => Math.hypot(p[0] - o.x, p[1] - o.z) < p[2] + o.r)) { o.off = false; continue; } if (!o.pts) { o.pts = []; const st = Math.max(.8, o.r / 24); for (let a = -o.r; a <= o.r; a += st) for (let b = -o.r; b <= o.r; b += st) if (o.hit(o.x + a, o.z + b, 0)) o.pts.push([o.x + a, o.z + b]); } o.off = o.pts.some(p => cutAt(p[0], p[1])); }
}
