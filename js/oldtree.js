// 학교 느티나무와 벚나무처럼 가까이서 늘 보이는 나무의 모형.
// 수관이 될 자리에 점을 흩뿌리고, 가지가 가까운 점을 향해 조금씩 자라게 한다. 그래서 잎이 진 겨울에도 가지 모양이 자연스럽다.
// 높이 1, 밑동이 원점. 잎뭉치와 잔가지는 네모 조각이고, uv.y가 2 이상인 조각은 잎이 있을 때만 그린다.
// 법선의 길이에서 2를 뺀 값이 그 자리의 밝기(수관 안쪽일수록 어둡다)다.
const KIND = {
  // R 수관 반지름, y0 수관 아래, top 꼭대기, trunk 갈라지는 높이, r0 밑동 굵기, sag 바깥 가지가 처지는 정도, vase 아래가 좁은 정도
  zelkova: { R: .90, y0: .34, top: 1, trunk: .17, r0: .052, sag: .13, vase: .25, seed: 71, leaf: 2, pts: 1500, step: .040, lump: 120, lr: [.145, .105], lc: .125, twig: .105, tw: .42 },
  cherry: { R: .50, y0: .30, top: 1, trunk: .13, r0: .046, sag: .02, vase: .72, seed: 137, leaf: 2, fork: 3, pts: 620, step: .034, lump: 46, lr: [.125, .10], lc: .115, twig: .150, tw: .34 },
  upright: { R: .33, y0: .26, top: 1, trunk: .26, r0: .017, sag: .02, vase: .5, seed: 251, leaf: 0, pts: 620, step: .034, lump: 40, lr: [.10, .095], lc: .098, twig: .120, tw: .15 },
  pine: { R: .88, y0: .40, top: 1, trunk: .13, r0: .046, sag: .05, vase: .12, seed: 409, leaf: 5, fork: 3, pts: 700, step: .046, lump: 84, lr: [.165, .050], full: 1.15, twig: 0, bend: .03 },
  garden: { R: .37, y0: .40, top: 1, trunk: .28, r0: .030, sag: .05, vase: .30, seed: 523, leaf: 5, fork: 2, pts: 330, step: .042, lump: 27, lr: [.125, .048], full: 1.7, twig: 0, bend: .07 },
  tall: { R: .31, y0: .50, top: 1, trunk: .46, r0: .018, sag: .05, vase: .35, seed: 617, leaf: 5, fork: 2, pts: 300, step: .040, lump: 30, lr: [.092, .040], full: 1.2, twig: 0, bend: .03 },
};
export function oldTree(kind, cards, fine = 1) {
  const K = KIND[kind]; let s = K.seed * 7919 >>> 0; const R = () => { s = s + 0x6D2B79F5 >>> 0; let t = s; t = Math.imul(t ^ t >>> 15, t | 1); t ^= t + Math.imul(t ^ t >>> 7, t | 61); return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  // 1. 가지가 찾아갈 점
  const na = Math.round(K.pts * fine), step = K.step / Math.sqrt(fine), kill = step * 1.55, A = [], lob = Array.from({ length: 9 }, () => .84 + .22 * R());
  while (A.length < na) {
    const a = R() * 6.2832, q = Math.pow(R(), .42), e = R() * 1.02 - .02, h = Math.sqrt(Math.max(0, 1 - e * e)), l = a / 6.2832 * 9, i = l | 0, f = l - i, lb = lob[i % 9] * (1 - f) + lob[(i + 1) % 9] * f;
    let r = K.R * h * q * lb, y = K.y0 + (K.top - K.y0) * Math.max(0, e) * (.55 + .45 * q) * (.94 + .1 * lb); const v = (y - K.y0) / (K.top - K.y0); r *= 1 - K.vase * (1 - Math.min(1, v * 2.4)) ** 1.6; y -= K.sag * (r / K.R) ** 2.2 * (1 - v);
    A.push([Math.cos(a) * r, y, Math.sin(a) * r, -1, 1e9]);
  }
  // 2. 밑동에서 시작해 자라기. 점마다 가장 가까운 마디를 기억해 두면 새 마디만 비교하면 된다
  const X = [], par = [], dir = [], add = (x, y, z, p, d) => { X.push([x, y, z]); par.push(p); dir.push(d); return X.length - 1; };
  let p = add(0, -.02, 0, -1, [0, 1, 0]); const nt = Math.max(2, Math.round(K.trunk / step)); for (let i = 1; i <= nt; i++) { const t = i / nt, b = K.bend || 0; p = add(.012 * Math.sin(i * 1.3) + b * Math.sin(t * 4.2), K.trunk * t, .012 * Math.cos(i * 1.7) - .012 + b * .6 * (1 - Math.cos(t * 3)), p, [0, 1, 0]); }
  if (K.fork) for (let j = 0; j < K.fork; j++) { const a = j / K.fork * 6.283 + R(), t = .42 + .3 * R(); let q = nt - (j % 2), d = [Math.cos(a) * t, 1, Math.sin(a) * t]; for (let i = 0; i < Math.round(.16 / step); i++) { const l = Math.hypot(...d), b = X[q]; q = add(b[0] + d[0] / l * step, b[1] + d[1] / l * step, b[2] + d[2] / l * step, q, [d[0] / l, d[1] / l, d[2] / l]); d = [d[0] + (R() - .5) * .3, d[1], d[2] + (R() - .5) * .3]; } }
  let from = 0; const reach = K.R * .75;
  for (let it = 0; it < 70 && A.length; it++) {
    const n = X.length, G = new Map();
    for (const a of A) { for (let i = from; i < n; i++) { const b = X[i], d = (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2; if (d < a[4]) { a[4] = d; a[3] = i; } } const d = Math.sqrt(a[4]); if (d > reach && it > 8) continue; let g = G.get(a[3]); if (!g) G.set(a[3], g = [0, 0, 0, 0]); const b = X[a[3]]; g[0] += (a[0] - b[0]) / d; g[1] += (a[1] - b[1]) / d; g[2] += (a[2] - b[2]) / d; g[3]++; }
    from = n; let grew = 0;
    for (const [i, g] of G) { const b = X[i], o = dir[i]; let dx = g[0] / g[3] + o[0] * .55 + (R() - .5) * .50, dy = g[1] / g[3] + o[1] * .55 + (R() - .5) * .36, dz = g[2] / g[3] + o[2] * .55 + (R() - .5) * .50; const l = Math.hypot(dx, dy, dz) || 1; dx /= l; dy /= l; dz /= l; add(b[0] + dx * step, b[1] + dy * step, b[2] + dz * step, i, [dx, dy, dz]); grew++; }
    for (let i = A.length - 1; i >= 0; i--) { const a = A[i]; for (let j = from; j < X.length; j++) { const b = X[j]; if ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2 < kill * kill) { A[i] = A[A.length - 1]; A.pop(); break; } } }
    if (!grew) break;
  }
  // 3. 굵기: 가는 가지들의 단면을 더해 가며 밑동으로
  const n = X.length, kids = Array.from({ length: n }, () => []), r = new Float32Array(n), E = 2.35, tip = .0021; for (let i = 1; i < n; i++) kids[par[i]].push(i);
  const S = new Float64Array(n); for (let i = n - 1; i >= 0; i--) { if (!kids[i].length) S[i] = tip ** E; if (i) S[par[i]] += S[i]; } const k = K.r0 / S[0] ** (1 / E); for (let i = 0; i < n; i++) { const q = S[i] ** (1 / E); r[i] = q * (1 + (k - 1) * Math.min(1, q / S[0] ** (1 / E)) ** .5); }
  for (let i = 0; i < Math.min(n, nt + 1); i++) r[i] *= 1 + .42 * Math.max(0, 1 - X[i][1] / .07); // 밑동은 뿌리 쪽으로 벌어진다
  // 4. 가지 껍질: 이어진 마디는 고리를 함께 써서 꺾인 데가 벌어지지 않는다
  const P = [], N = [], UV = [], I = [], sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], nrm = a => { const l = Math.hypot(...a) || 1; return [a[0] / l, a[1] / l, a[2] / l]; }, crs = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  const chain = (st, first) => {
    const c = [st, first]; let q = first; for (;;) { const ch = kids[q]; if (!ch.length) break; let m = ch[0]; for (const j of ch) if (S[j] > S[m]) m = j; for (const j of ch) if (j !== m) todo.push([q, j]); c.push(m); q = m; }
    const m = r[first] > .02 ? 8 : r[first] > .008 ? 5 : r[first] > .0038 ? 4 : 3; let u = null, o0 = 0;
    c.forEach((id, j) => {
      const a = X[c[Math.max(0, j - (j > 1 ? 1 : 0))]], b = X[c[Math.min(c.length - 1, j + 1)]], d = nrm(j === c.length - 1 ? sub(X[id], X[c[j - 1]]) : sub(b, j ? a : X[id])); if (!u) u = nrm(crs(Math.abs(d[1]) > .9 ? [1, 0, 0] : [0, 1, 0], d)); const w = nrm(crs(d, u)); u = crs(w, d); const rr = j ? r[id] * (j === c.length - 1 ? .5 : 1) : Math.min(r[id], r[first] * 1.25), o = P.length / 3, x = X[id], wa = 2.45 + .5 * Math.min(1, Math.hypot(x[0], x[2]) / K.R + (x[1] < .1 ? .3 : 0));
      for (let i = 0; i <= m; i++) { const t = i / m * 6.2832, cs = Math.cos(t), sn = Math.sin(t), nx = u[0] * cs + w[0] * sn, ny = u[1] * cs + w[1] * sn, nz = u[2] * cs + w[2] * sn; P.push(x[0] + nx * rr, x[1] + ny * rr, x[2] + nz * rr); N.push(nx * wa, ny * wa, nz * wa); UV.push(-1, x[1]); }
      if (j) for (let i = 0; i < m; i++) I.push(o0 + i, o0 + i + 1, o + i, o0 + i + 1, o + i + 1, o + i); o0 = o;
    });
  };
  const todo = kids[0].map(j => [0, j]); while (todo.length) chain(...todo.pop());
  const wood = I.length;
  // 5. 잔가지와 잎뭉치
  let cy = 0, cn = 0; const thin = []; for (let i = nt + 1; i < n; i++) if (r[i] < .0062) { thin.push(i); cy += X[i][1]; cn++; } cy /= cn || 1; const ends = thin.filter(i => !kids[i].length), lt = K.leaf, cc = [0, cy - .10, 0], unit = () => { const y = R() * 2 - 1, a = R() * 6.2832, h = Math.sqrt(1 - y * y); return [Math.cos(a) * h, y, Math.sin(a) * h]; };
  const depth = q => { const a = Math.hypot(q[0], q[2]) / K.R, b = Math.max(0, q[1] - K.y0) / (K.top - K.y0), t = clamp01((Math.hypot(a, b) - .30) / .62); return .16 + .84 * t * t * (3 - 2 * t); }; // 수관 겉은 밝고 속은 어둡다
  const quad = (o, e, f, sz, foot, leafy, nf) => { const b = P.length / 3; for (const [x, y] of [[-1, 0], [1, 0], [1, 1], [-1, 1]]) { const q = [0, 1, 2].map(j => o[j] + e[j] * x * sz * .5 + f[j] * (y - foot) * sz), [m, ao] = nf(q); P.push(...q); N.push(...nrm(m).map(v => v * (2 + ao))); UV.push((lt + x * .5 + .5) / 6, 1 - y + (leafy ? 2 : 0)); } I.push(b, b + 1, b + 2, b, b + 2, b + 3); };
  const across = (a, roll) => { const e = nrm(crs(Math.abs(a[1]) > .92 ? [1, 0, 0] : [0, 1, 0], a)), w = crs(a, e), c = Math.cos(roll), q = Math.sin(roll); return [e[0] * c + w[0] * q, e[1] * c + w[1] * q, e[2] * c + w[2] * q]; };
  const jit = (d, a) => nrm([d[0] + (R() - .5) * a, d[1] + (R() - .5) * a + a * .10, d[2] + (R() - .5) * a]), nT = K.twig ? Math.round(cards * K.tw) : 0;
  for (let i = 0; i < nT; i++) { const id = i < ends.length ? ends[i] : R() < .45 ? ends[R() * ends.length | 0] : thin[R() * thin.length | 0], up = jit(dir[id], kids[id].length ? 1.5 : .55), out = nrm(sub(X[id], cc)), ao = depth(X[id]); quad(X[id], across(up, R() * 6.283), up, K.twig * (.75 + .5 * R()), .03, 0, q => [[out[0] + (q[0] - cc[0]) * .7, out[1] + (q[1] - cc[1]) * .7, out[2] + (q[2] - cc[2]) * .7], ao]); }
  // 잎은 둥근 덩이로 뭉친다. 덩이 자리는 서로 떨어진 가지 끝에서 고른다
  const L = [], nl = Math.round(K.lump * Math.sqrt(fine)), pool = ends.length > 8 ? ends : thin; for (let i = 0; i < nl; i++) { let best = 0, bd = -1; for (let j = 0; j < 9; j++) { const q = X[pool[R() * pool.length | 0]]; let d = 1e9; for (const e of L) d = Math.min(d, (e[0] - q[0]) ** 2 + ((e[1] - q[1]) * 1.6) ** 2 + (e[2] - q[2]) ** 2); if (d > bd) { bd = d; best = q; } } L.push(best); }
  const nc = cards - nT, ls = K.full ? Math.sqrt(11.4 * K.full * nl * K.lr[0] ** 2 / nc) : K.lc * Math.sqrt(900 / Math.min(1600, Math.max(400, nc))); // 솔잎 조각은 가지 덩이를 두어 겹 덮을 만큼만 크게 한다
  for (let i = 0; i < nc; i++) {
    const c = L[i % L.length], u = unit(), t = .45 + .55 * Math.cbrt(R()), sc = .75 + .5 * R(), o = [c[0] + u[0] * t * K.lr[0] * sc, c[1] + u[1] * t * K.lr[1] * sc, c[2] + u[2] * t * K.lr[0] * sc], out = nrm(sub(o, cc)), j = unit(), pine = lt === 5;
    const fn = pine ? (i % 5 < 3 ? nrm([u[0] * .5 + j[0] * .45, .9, u[2] * .5 + j[2] * .45]) : nrm([u[0] + j[0] * .6, u[1] * .3, u[2] + j[2] * .6])) : nrm([u[0] + j[0] * .8, u[1] + j[1] * .8, u[2] + j[2] * .8]), e = across(fn, R() * 6.283), ao = depth(o) * (pine ? .26 + .74 * clamp01(u[1] * t * .8 + .5) : .62 + .38 * clamp01(u[1] * t * .7 + .55));
    const no = pine ? .45 : .8, nu = pine ? .5 : .15; quad(o, e, crs(fn, e), ls * (.75 + .55 * R()), .5, 1, q => [[(q[0] - c[0]) / K.lr[0] * .8 + out[0] * no, (q[1] - c[1]) / K.lr[1] * .8 + out[1] * no + nu, (q[2] - c[2]) / K.lr[0] * .8 + out[2] * no], ao]);
  }
  return { P, N, UV, I, wood, lt, cy, seg: n, ends: ends.length, X, par, r };
}
const clamp01 = x => Math.max(0, Math.min(1, x));
