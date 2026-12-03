// Cloudgate Gompa layout 2: live 3D placeholder-block mockup. Inlined into layout-3d.html by build_mockup.py, with the
// layout data as window.GOMPA. WebGL, flat-shaded blocks with outlines, WF axes (X right, Y away from the front camera,
// Z up), metres, the engine's 60 degree vertical view. Colours are placeholders, not the final art.
// State comes from the URL hash (layout, view, mode, t, night, labels, paths, hidden, route, flags, capture) and the
// panel; window.__setState(obj) changes it and resolves once the frame is drawn (the capture script waits on that).
'use strict';
(function () {
const D = window.GOMPA;
const cv = document.getElementById('gl');
const ov = document.getElementById('ov');
const g2 = ov.getContext('2d');
const gl = cv.getContext('webgl', { antialias: true, preserveDrawingBuffer: true, alpha: true, premultipliedAlpha: false });
if (!gl) {
  document.getElementById('nogl').style.display = 'flex';
  document.body.dataset.ready = 'nogl';
  return;
}

// ------------------------------------------------------------------ small vector and matrix helpers
const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const mul = (a, s) => [a[0] * s, a[1] * s, a[2] * s];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const len = a => Math.hypot(a[0], a[1], a[2]);
const norm = a => { const l = len(a) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };
const dist = (a, b) => len(sub(a, b));
const sm = u => { u = Math.max(0, Math.min(1, u)); return u * u * (3 - 2 * u); };
const hex = c => [parseInt(c.slice(1, 3), 16) / 255, parseInt(c.slice(3, 5), 16) / 255, parseInt(c.slice(5, 7), 16) / 255];
const colOf = c => (c[0] === '#' ? hex(c) : hex(D.col[c] || '#ff00ff'));
function m4mul(a, b) {
  const o = new Array(16);
  for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) {
    let s = 0;
    for (let k = 0; k < 4; k++) s += a[k * 4 + r] * b[c * 4 + k];
    o[c * 4 + r] = s;
  }
  return o;
}
function lookAt(e, t) {
  const f = norm(sub(t, e));
  const up = Math.abs(f[2]) > 0.98 ? [0, 1, 0] : [0, 0, 1];
  const s = norm(cross(f, up)), u = cross(s, f);
  return [s[0], u[0], -f[0], 0, s[1], u[1], -f[1], 0, s[2], u[2], -f[2], 0, -dot(s, e), -dot(u, e), dot(f, e), 1];
}
function persp(fovy, asp, n, f) {
  const t = 1 / Math.tan(fovy / 2);
  return [t / asp, 0, 0, 0, 0, t, 0, 0, 0, 0, (f + n) / (n - f), -1, 0, 0, 2 * f * n / (n - f), 0];
}
function ortho(w, h, n, f) { return [2 / w, 0, 0, 0, 0, 2 / h, 0, 0, 0, 0, -2 / (f - n), 0, 0, 0, -(f + n) / (f - n), 1]; }

// ------------------------------------------------------------------ GL program
const VS = `attribute vec3 p; attribute vec3 n; attribute vec4 c;
uniform mat4 M; uniform vec3 L; uniform vec3 E; uniform float lit; uniform float fogD; uniform vec3 fogC; uniform float A; uniform float bright;
varying vec4 vc;
void main() {
  gl_Position = M * vec4(p, 1.0);
  float d = lit > 0.5 ? (0.50 + 0.42 * max(dot(n, L), 0.0) + 0.10 * n.z) : 1.0;
  float f = clamp(1.0 - exp(-fogD * length(p - E)), 0.0, 0.88);
  vc = vec4(mix(c.rgb * d * bright, fogC, f), c.a * A);
}`;
const FS = `precision mediump float; varying vec4 vc; void main() { gl_FragColor = vc; }`;
function shader(type, src) {
  const s = gl.createShader(type);
  gl.shaderSource(s, src);
  gl.compileShader(s);
  if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s));
  return s;
}
const prog = gl.createProgram();
gl.attachShader(prog, shader(gl.VERTEX_SHADER, VS));
gl.attachShader(prog, shader(gl.FRAGMENT_SHADER, FS));
gl.linkProgram(prog);
gl.useProgram(prog);
const loc = {};
['p', 'n', 'c'].forEach(k => { loc[k] = gl.getAttribLocation(prog, k); });
['M', 'L', 'E', 'lit', 'fogD', 'fogC', 'A', 'bright'].forEach(k => { loc[k] = gl.getUniformLocation(prog, k); });

// A growable vertex list: position, normal, colour (rgba) per vertex.
function Mesh() { this.v = []; this.n = 0; this.buf = null; }
Mesh.prototype.vert = function (p, nn, c) { this.v.push(p[0], p[1], p[2], nn[0], nn[1], nn[2], c[0], c[1], c[2], c[3]); this.n++; };
Mesh.prototype.tri = function (a, b, c, col) {
  let nn = norm(cross(sub(b, a), sub(c, a)));
  this.vert(a, nn, col); this.vert(b, nn, col); this.vert(c, nn, col);
};
Mesh.prototype.quad = function (a, b, c, d, col) { this.tri(a, b, c, col); this.tri(a, c, d, col); };
Mesh.prototype.line = function (a, b, col) { this.vert(a, [0, 0, 1], col); this.vert(b, [0, 0, 1], col); };
Mesh.prototype.upload = function () {
  if (!this.buf) this.buf = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, this.buf);
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(this.v), gl.STATIC_DRAW);
  this.count = this.n;
  return this;
};
Mesh.prototype.draw = function (mode) {
  if (!this.count) return;
  gl.bindBuffer(gl.ARRAY_BUFFER, this.buf);
  gl.vertexAttribPointer(loc.p, 3, gl.FLOAT, false, 40, 0);
  gl.vertexAttribPointer(loc.n, 3, gl.FLOAT, false, 40, 12);
  gl.vertexAttribPointer(loc.c, 4, gl.FLOAT, false, 40, 24);
  gl.drawArrays(mode, 0, this.count);
};
['p', 'n', 'c'].forEach(k => gl.enableVertexAttribArray(loc[k]));

// An axis-aligned box: faces (top colour on top, side colour on the sides) and its 12 edges.
function boxInto(F, Ed, b, alpha) {
  const [x0, y0, z0, x1, y1, z1] = b;
  const top = colOf(b[6]).concat([alpha]), side = colOf(b[7]).concat([alpha]);
  const P = [[x0, y0, z0], [x1, y0, z0], [x1, y1, z0], [x0, y1, z0], [x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]];
  F.quad(P[4], P[5], P[6], P[7], top);
  F.quad(P[0], P[1], P[5], P[4], side);
  F.quad(P[1], P[2], P[6], P[5], side);
  F.quad(P[2], P[3], P[7], P[6], side);
  F.quad(P[3], P[0], P[4], P[7], side);
  if (Ed && !(b[8] & 2)) {
    const ec = [0.10, 0.08, 0.07, 0.42];
    [[0, 1], [1, 2], [2, 3], [3, 0], [4, 5], [5, 6], [6, 7], [7, 4], [0, 4], [1, 5], [2, 6], [3, 7]]
      .forEach(([i, j]) => Ed.line(P[i], P[j], ec));
  }
}
function obox(F, c, fwd, L, W, H, col) {      // an oriented box standing on c, long axis along fwd (horizontal)
  const f = norm([fwd[0], fwd[1], 0]), s = [f[1], -f[0], 0];
  const P = [];
  for (const dz of [0, H]) for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, 1]])
    P.push(add(add(c, mul(f, a * L / 2)), add(mul(s, b * W / 2), [0, 0, dz])));
  F.quad(P[4], P[5], P[6], P[7], col);
  F.quad(P[0], P[1], P[5], P[4], col);
  F.quad(P[1], P[2], P[6], P[5], col);
  F.quad(P[2], P[3], P[7], P[6], col);
  F.quad(P[3], P[0], P[4], P[7], col);
  return P;
}
// A prism: a flat outline (any simple polygon) raised from z0 to z1, its top drawn from the triangles build_mockup.py
// ear-clipped, its sides as quads (wound so they face out) and, unless flagged, its outline edges.
function prismPts(pr) {
  const f = pr[0], P = [];
  for (let i = 0; i < f.length; i += 2) P.push([f[i], f[i + 1]]);
  let a = 0;
  for (let i = 0; i < P.length; i++) { const q = P[(i + 1) % P.length]; a += P[i][0] * q[1] - q[0] * P[i][1]; }
  return { P, ccw: a > 0 };
}
function prismInto(F, Ed, pr, alpha) {
  const { P, ccw } = prismPts(pr), z0 = pr[1], z1 = pr[2], n = P.length;
  const top = colOf(pr[3]).concat([alpha]), side = colOf(pr[4]).concat([alpha]);
  pr[7].forEach(([i, j, k]) => F.tri([P[i][0], P[i][1], z1], [P[j][0], P[j][1], z1], [P[k][0], P[k][1], z1], top));
  for (let i = 0; i < n; i++) {
    let a = P[i], b = P[(i + 1) % n];
    if (!ccw) [a, b] = [b, a];
    F.quad([a[0], a[1], z0], [b[0], b[1], z0], [b[0], b[1], z1], [a[0], a[1], z1], side);
  }
  if (Ed && !(pr[5] & 2)) prismEdges(Ed, pr, [0.10, 0.08, 0.07, 0.42]);
}
function prismEdges(Ed, pr, col) {
  const { P } = prismPts(pr), z0 = pr[1], z1 = pr[2], n = P.length;
  for (let i = 0; i < n; i++) {
    const a = P[i], b = P[(i + 1) % n];
    Ed.line([a[0], a[1], z1], [b[0], b[1], z1], col);
    Ed.line([a[0], a[1], z0], [b[0], b[1], z0], col);
    if (n <= 8) Ed.line([a[0], a[1], z0], [a[0], a[1], z1], col);
  }
}
function oboxEdges(Ed, P, col) {
  [[0, 1], [1, 2], [2, 3], [3, 0], [4, 5], [5, 6], [6, 7], [7, 4], [0, 4], [1, 5], [2, 6], [3, 7]].forEach(([i, j]) => Ed.line(P[i], P[j], col));
}

// ------------------------------------------------------------------ static scene for each layout
function prepLayout(L, nHouses) {
  // The Houses setting: geometry, labels and portals of house sites beyond nHouses are left out, and the villagers'
  // timetable for that count is used (build_mockup.py makes one for every value 0-24).
  if (!L.boxesAll) { L.boxesAll = L.boxes; L.prismsAll = L.prisms || []; L.labelsAll = L.labels; L.portalsAll = L.portals; L.tripsBase = L.trips; }
  const n = nHouses === undefined ? 99 : nHouses;
  L.boxes = L.boxesAll.filter(b => !(b[9] > n));
  L.labels = L.labelsAll.filter(l => !(l[5] > n));
  L.prisms = L.prismsAll.filter(pr => !(pr[6] > n));
  L.portals = L.portalsAll.filter(p => !(p[4] > n));
  L.trips = L.tripsBase.concat(L.vtrips ? L.vtrips[Math.min(n, L.vtrips.length - 1)] : []);
  if (L.mesh) Object.values(L.mesh).forEach(m => { if (m.buf) gl.deleteBuffer(m.buf); });
  L.edges.forEach(e => {
    e.cum = [0];
    for (let i = 1; i < e.pts.length; i++) e.cum.push(e.cum[i - 1] + dist(e.pts[i - 1], e.pts[i]));
    e.len = e.cum[e.cum.length - 1];
  });
  L.byW = {};
  L.trips.slice().sort((a, b) => a.t[0] - b.t[0]).forEach(tr => { (L.byW[tr.w] = L.byW[tr.w] || []).push(tr); });
  const F = new Mesh(), Ed = new Mesh(), Fx = new Mesh(), Edx = new Mesh();
  L.boxes.forEach(b => { boxInto(F, Ed, b, 1); boxInto(Fx, null, b, b[6] === 'black' ? 0.5 : 0.2); });
  L.boxes.forEach(b => {                       // wire mode: every edge in its own colour
    const c = colOf(b[7]).map(v => v * 0.8).concat([0.95]);
    const [x0, y0, z0, x1, y1, z1] = b;
    const P = [[x0, y0, z0], [x1, y0, z0], [x1, y1, z0], [x0, y1, z0], [x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]];
    [[0, 1], [1, 2], [2, 3], [3, 0], [4, 5], [5, 6], [6, 7], [7, 4], [0, 4], [1, 5], [2, 6], [3, 7]].forEach(([i, j]) => Edx.line(P[i], P[j], c));
  });
  L.prisms.forEach(pr => {
    prismInto(F, Ed, pr, 1);
    prismInto(Fx, null, pr, pr[3] === 'black' ? 0.5 : 0.2);
    prismEdges(Edx, pr, colOf(pr[4]).map(v => v * 0.8).concat([0.95]));
  });
  L.discs.forEach(([x, y, z, r, c, n]) => {
    const col = colOf(c).concat([1]);
    for (let i = 0; i < n; i++) {
      const a0 = i / n * 2 * Math.PI, a1 = (i + 1) / n * 2 * Math.PI;
      F.tri([x, y, z], [x + r * Math.sin(a1), y, z + r * Math.cos(a1)], [x + r * Math.sin(a0), y, z + r * Math.cos(a0)], col);
    }
    if (c === 'cream') for (let k = 0; k < 12; k++) {
      const a = k / 12 * 2 * Math.PI, rr = r * 0.84, s = k % 3 ? 0.1 : 0.17;
      const cx = x + rr * Math.sin(a), cz = z + rr * Math.cos(a);
      F.quad([cx - s, y - 0.02, cz - s], [cx + s, y - 0.02, cz - s], [cx + s, y - 0.02, cz + s], [cx - s, y - 0.02, cz + s], [0.15, 0.12, 0.1, 1]);
    }
  });
  const Fl = new Mesh();
  L.quads.forEach(([q, c]) => {
    const p = [0, 3, 6, 9].map(i => [q[i], q[i + 1], q[i + 2]]);
    Fl.quad(p[0], p[1], p[2], p[3], colOf(c).concat([1]));
  });
  // paths: ribbons for what is seen, dashes for what is hidden (drawn through the rock)
  const Pv = new Mesh(), Ph = new Mesh();
  L.edges.forEach(e => {
    const c = pathColour(e).concat([0.95]);
    const hidden = e.vis === 'h';
    for (let i = 1; i < e.pts.length; i++) {
      const a = e.pts[i - 1], b = e.pts[i];
      const d = sub(b, a), hl = Math.hypot(d[0], d[1]) || 1;
      const s = [d[1] / hl * 0.26, -d[0] / hl * 0.26, 0];
      const seg = len(d);
      const pieces = hidden ? Math.max(1, Math.round(seg / 1.0)) : 1;
      for (let k = 0; k < pieces; k++) {
        const u0 = k / pieces, u1 = hidden ? (k + 0.6) / pieces : (k + 1) / pieces;
        const pa = add(add(a, mul(d, u0)), [0, 0, 0.08]), pb = add(add(a, mul(d, u1)), [0, 0, 0.08]);
        (hidden ? Ph : Pv).quad(sub(pa, s), sub(pb, s), add(pb, s), add(pa, s), c);
      }
    }
  });
  // portal frames and the shipped layout's "grows / shrinks here" zones
  const Po = new Mesh(), Zf = new Mesh();
  L.portals.forEach(p => prismEdges(Po, [p[0], p[1], p[2]], [1.0, 0.86, 0.25, 1]));
  L.zones.forEach(z => {
    const c = colOf(z[6]).concat([0.28]);
    boxInto(Zf, null, [z[0], z[1], z[2], z[3], z[4], z[5], z[6], z[6], 2], 0.28);
  });
  // the camera route
  const Rt = new Mesh();
  for (let i = 0; i < L.route.length; i++) {
    const a = L.route[i], b = L.route[(i + 1) % L.route.length];
    if (i % 2 === 0) Rt.line(a, b, [0.95, 0.95, 1.0, 0.9]);
  }
  L.journey.forEach(s => Rt.line(s.slice(0, 3), s.slice(3, 6), [0.55, 0.8, 1.0, 0.55]));
  // the cloud sea. Layout 2: translucent mist layers over an opaque floor further down, so the rock fades into the
  // cloud (clouds are not opaque). The shipped layout: its single opaque disc, as the level ships it.
  const Cl = new Mesh(), Cf = new Mesh(), Cp = new Mesh(), Co = new Mesh();
  const cz = L.cloud;
  const disc = (Ms, z, c) => {
    for (let i = 0; i < 48; i++) {
      const a0 = i / 48 * 2 * Math.PI, a1 = (i + 1) / 48 * 2 * Math.PI;
      Ms.tri([8, 0, z], [8 + 600 * Math.cos(a0), 600 * Math.sin(a0), z], [8 + 600 * Math.cos(a1), 600 * Math.sin(a1), z], c);
    }
  };
  if (L.cloudLayers) {
    disc(Cf, L.cloudFloor, [0.90, 0.92, 0.96, 1]);
    L.cloudLayers.slice().sort((a, b) => a[0] - b[0]).forEach(([z, a]) => disc(Cl, z, [0.95, 0.96, 0.99, a]));
    disc(Co, cz, [0.94, 0.95, 0.98, 1]);                 // Cloud sea: Opaque, the shipped kind, for comparison on the TV
  } else {
    disc(Cl, cz, [0.94, 0.95, 0.98, 0.93]);
  }
  [[-12, -18, 2.5, 9], [30, -12, 3.0, 8], [6, -24, 1.8, 12], [-34, -28, 2.2, 10]].forEach(([x, y, dz, r]) => {
    for (let i = 0; i < 16; i++) {
      const a0 = i / 16 * 2 * Math.PI, a1 = (i + 1) / 16 * 2 * Math.PI;
      Cp.tri([x, y, cz + dz], [x + r * Math.cos(a1), y + 0.6 * r * Math.sin(a1), cz + dz], [x + r * Math.cos(a0), y + 0.6 * r * Math.sin(a0), cz + dz], [0.97, 0.98, 1, 0.5]);
    }
  });
  L.mesh = { F: F.upload(), Ed: Ed.upload(), Fx: Fx.upload(), Edx: Edx.upload(), Fl: Fl.upload(), Pv: Pv.upload(), Ph: Ph.upload(),
             Po: Po.upload(), Zf: Zf.upload(), Rt: Rt.upload(), Cl: Cl.upload(), Cf: Cf.upload(), Cp: Cp.upload(), Co: Co.upload() };
  if (L.wheels) prepWheels(L, L.nWheels === undefined ? D.wheels.def : L.nWheels);
}

// ------------------------------------------------------------------ prayer wheels (layout 2)
// The Prayer wheels setting shows the first n slots (build_mockup.py orders them: the courtyard gallery, the chorten
// ring and the kora first, then the village lanes). A wheel rests until a person walks within 1 m of it, then makes one
// full clockwise turn, eased over 3.5 s; each pass adds a turn. The posts and roofs are static; the drums are rebuilt
// only while some wheel is turning.
const WHEEL_REACH = 1.0, WHEEL_TURN = 3.5;
function wheelGrid(L, n) {
  const g = {};
  for (let i = 0; i < n; i++) {
    const w = L.wheels[i], k = Math.floor(w[0]) + ',' + Math.floor(w[1]);
    (g[k] = g[k] || []).push(i);
  }
  return g;
}
function prepWheels(L, n) {
  L.nWheels = n;
  ['Wp', 'Wr'].forEach(k => { if (L[k] && L[k].buf) gl.deleteBuffer(L[k].buf); });
  const Wp = new Mesh(), r = D.wheels.r;
  const post = colOf('darkwood').concat([1]), roof = colOf('roofred').concat([1]), base = colOf('stone').concat([1]);
  for (let i = 0; i < n; i++) {
    const [x, y, z, fx, fy] = L.wheels[i], c = [x - fx * 0.05, y - fy * 0.05, z];
    obox(Wp, c, [-fy, fx], 0.5, 0.55, 0.12, base);
    obox(Wp, add(c, [0, 0, 0.12]), [-fy, fx], 0.06, 0.06, 1.0, post);
    obox(Wp, [x - fx * 0.15, y - fy * 0.15, z + 0.12], [-fy, fx], 0.05, 0.05, 1.0, post);
    obox(Wp, [x - fx * 0.05, y - fy * 0.05, z + 1.12], [-fy, fx], 0.52, 0.6, 0.08, roof);
  }
  L.Wp = Wp.upload();
  // when each wheel is passed: [time, day trip?] per wheel, from every person's trips at this Houses value
  const g = wheelGrid(L, n), passes = L.wheels.slice(0, n).map(() => []);
  const kinds = {};
  D.walkers.forEach(w => { kinds[w.id] = w; });
  L.trips.forEach(tr => {
    const w = kinds[tr.w];
    if (!w || w.kind !== 'person' || tr.g0 || tr.g1) return;
    const near = new Set();
    for (let k = 0; k < tr.e.length; k++) {
      const ref = tr.e[k], e = L.edges[Math.abs(ref) - 1], t0 = tr.t[k], t1 = tr.t[k + 1];
      for (let t = t0; t < t1; t += 0.25) {
        const f = (t - t0) / (t1 - t0), s = ref < 0 ? e.len * (1 - f) : e.len * f, p = edgePose(e, s).p;
        if (!visibleOn(e, s, p, w)) continue;
        const now = new Set();
        for (let dx = -1; dx <= 1; dx++) for (let dy = -1; dy <= 1; dy++) {
          (g[(Math.floor(p[0]) + dx) + ',' + (Math.floor(p[1]) + dy)] || []).forEach(i => {
            const q = L.wheels[i];
            if (Math.abs(q[2] - p[2]) < 1.2 && Math.hypot(q[0] - p[0], q[1] - p[1]) < WHEEL_REACH) now.add(i);
          });
        }
        now.forEach(i => { if (!near.has(i)) passes[i].push([t, tr.day ? 1 : 0]); });
        near.clear(); now.forEach(i => near.add(i));
      }
    }
  });
  L.wheelPasses = passes;
  L.wheelKey = null;
}
function wheelAngle(L, i, t, night) {
  let a = 0, moving = false;
  for (const [tp, day] of L.wheelPasses[i]) {
    if (night && day) continue;
    const u = (t - tp) / WHEEL_TURN;
    if (u <= 0) continue;
    if (u < 1) { a += sm(u); moving = true; } else a += 1;
  }
  return { a: -2 * Math.PI * (a % 1), moving };
}
function drumInto(M, w, ang) {
  // an eight-sided drum, red with one gold face so its turn shows, gold bands at the top and bottom and a gold cap
  const [x, y, z] = w, r = D.wheels.r, z0 = z + 0.38, z1 = z + 0.98, n = 8, rb = r * 1.08;
  const red = colOf('darkred').concat([1]), red2 = colOf('roofred').concat([1]), gold = colOf('gold').concat([1]);
  const ring = (rr, a) => [x + rr * Math.cos(a), y + rr * Math.sin(a)];
  for (let k = 0; k < n; k++) {
    const a0 = ang + k / n * 2 * Math.PI, a1 = ang + (k + 1) / n * 2 * Math.PI;
    const p0 = ring(r, a0), p1 = ring(r, a1), b0 = ring(rb, a0), b1 = ring(rb, a1);
    M.quad([p0[0], p0[1], z0], [p1[0], p1[1], z0], [p1[0], p1[1], z1], [p0[0], p0[1], z1], k === 0 ? gold : (k % 2 ? red : red2));
    for (const [za, zb] of [[z0 - 0.02, z0 + 0.05], [z1 - 0.05, z1 + 0.02]]) {
      M.quad([b0[0], b0[1], za], [b1[0], b1[1], za], [b1[0], b1[1], zb], [b0[0], b0[1], zb], gold);
      M.tri([x, y, zb], [b0[0], b0[1], zb], [b1[0], b1[1], zb], gold);
    }
  }
}
function drawWheels(L, t, night) {
  if (!L.wheels || !L.nWheels) return;
  const turning = [], ang = [];
  for (let i = 0; i < L.nWheels; i++) {
    const st = wheelAngle(L, i, t, night);
    ang.push(st.a);
    if (st.moving) turning.push(i);
  }
  const key = turning.join(',') + '|' + L.nWheels;
  if (key !== L.wheelKey) {                        // the resting drums, rebuilt when the set of turning wheels changes
    if (L.Wr && L.Wr.buf) gl.deleteBuffer(L.Wr.buf);
    const Wr = new Mesh(), tset = new Set(turning);
    for (let i = 0; i < L.nWheels; i++) if (!tset.has(i)) drumInto(Wr, L.wheels[i], ang[i]);
    L.Wr = Wr.upload();
    L.wheelKey = key;
  }
  L.Wp.draw(gl.TRIANGLES);
  L.Wr.draw(gl.TRIANGLES);
  if (turning.length) {
    const Wt = new Mesh();
    turning.forEach(i => drumInto(Wt, L.wheels[i], ang[i]));
    Wt.upload();
    Wt.draw(gl.TRIANGLES);
    gl.deleteBuffer(Wt.buf);
  }
  L.turningNow = turning.length;
}
function pathColour(e) {
  if (['bridge', 'ledge', 'tunnel', 'well'].includes(e.kind) || (e.kind === 'door' && /tunnel|far/.test(e.where)) || e.kind === 'stable') return hex('#ff8a1f');
  if (e.kind === 'lane' || e.kind === 'steps' || (e.kind === 'door' && /home|byre/.test(e.where))) return hex('#5fe0c0');
  return hex('#26c4f2');
}
const Pk = new Mesh();
D.peaks.forEach(([x, y, z0, r, h]) => {
  const n = 7, rock = hex('#7d8699').concat([1]), snow = hex('#f1f4f8').concat([1]);
  for (let i = 0; i < n; i++) {
    const a0 = i / n * 2 * Math.PI + x, a1 = (i + 1) / n * 2 * Math.PI + x;
    const b0 = [x + r * Math.cos(a0), y + r * Math.sin(a0), z0], b1 = [x + r * Math.cos(a1), y + r * Math.sin(a1), z0];
    const k = 0.42, m0 = [x + r * k * Math.cos(a0), y + r * k * Math.sin(a0), z0 + h * (1 - k)], m1 = [x + r * k * Math.cos(a1), y + r * k * Math.sin(a1), z0 + h * (1 - k)];
    Pk.quad(b0, b1, m1, m0, rock);
    Pk.tri(m0, m1, [x, y, z0 + h], snow);
  }
});
Pk.upload();
prepLayout(D.new, D.houses.def);
prepLayout(D.old);

// ------------------------------------------------------------------ walkers
const WK = {};
D.walkers.forEach(w => { WK[w.id] = w; });
function edgePose(e, s) {
  s = Math.max(0, Math.min(e.len, s));
  let i = 1;
  while (i < e.cum.length - 1 && e.cum[i] < s) i++;
  const a = e.pts[i - 1], b = e.pts[i], d = (e.cum[i] - e.cum[i - 1]) || 1;
  const u = (s - e.cum[i - 1]) / d;
  return { p: add(a, mul(sub(b, a), u)), dir: norm(sub(b, a)) };
}
function visibleOn(e, s, p, w) {
  if (e.vis === 'h') return false;
  if (e.vis === 'door') return s < w.len / 2 + D.hidePad;
  if (e.vis === 'well') return e.pts[0][2] - p[2] < w.h + 0.1;
  return true;
}
function walkerState(L, w, t, night) {
  const all = L.byW[w.id] || [];
  const trips = night ? all.filter(tr => !tr.day) : all;
  if (!trips.length) return null;
  let cur = null;
  for (const tr of trips) if (tr.t[0] <= t) cur = tr;
  const wrapped = !cur;
  if (!cur) cur = trips[trips.length - 1];
  const T = cur.t;
  const active = !wrapped && t < T[T.length - 1];
  let k, ref, e, s, total = 0, along = 0;
  if (active) {
    k = 0;
    while (k < T.length - 2 && T[k + 1] <= t) k++;
    ref = cur.e[k];
    e = L.edges[Math.abs(ref) - 1];
    const f = (t - T[k]) / (T[k + 1] - T[k]);
    s = ref < 0 ? e.len * (1 - f) : e.len * f;
  } else {
    if (cur.endHidden) return { hidden: true, gone: true, where: 'not there' };
    ref = cur.e[cur.e.length - 1];
    e = L.edges[Math.abs(ref) - 1];
    s = ref < 0 ? 0.001 : e.len - 0.001;
  }
  const ps = edgePose(e, s);
  let dir = ref < 0 ? mul(ps.dir, -1) : ps.dir;
  let scale = 1;
  if (cur.g0 || cur.g1) {                         // the shipped layout's walkers grow and shrink
    cur.e.forEach(r => { total += L.edges[Math.abs(r) - 1].len; });
    along = ref < 0 ? e.len - s : s;
    if (cur.g0) scale *= sm(along / cur.g0);
    if (cur.g1) scale *= 1 - sm((along - (total - cur.g1)) / cur.g1);
    if (!active) scale = cur.g1 ? 0 : 1;
  }
  const vis = visibleOn(e, s, ps.p, w);
  let where = e.where;
  if (!active && /stable/.test(where)) where = w.kind === 'yak' ? 'in its stall' : 'in the stable';
  if (L === D.old && active) {
    if (scale < 0.98) where = (cur.g0 && along < cur.g0) ? 'growing out of nothing' : 'shrinking to nothing';
  }
  return { p: ps.p, dir, hidden: !vis, scale, where, moving: active };
}
function stableYak(t) {
  const th = t > 3500 ? t - 3600 : t;              // as timeline.py: out in the 8 s before the hour, back in from 17.5 s
  const gy = sm((th + 8) / 8) * (1 - sm((th - 17.5) / 6.5));
  return [17.0 - 3.2 * gy, 5.5, 18.0];
}

// ------------------------------------------------------------------ state, camera and input
const S = {
  layout: 'new', view: 'concept', mode: 'solid', t: 88, night: false, labels: true, paths: true, hidden: true,
  route: false, flags: true, speed: 0, capture: false, eye: null, target: null, ortho: 0, fov: 60,
  houses: D.houses.def, wheels: D.wheels.def, cloud: 0, settings: false,
};
// ------------------------------------------------------------------ the Level Settings form (a replica of the engine's)
// Its fields are the Gompa settings object's (wfsource/source/oas/monasterysettings.oas) plus the proposed Houses and
// Prayer wheels sliders and the Cloud sea choice. Those three are SHOW_AS_LIVE, so the scene changes as the value moves,
// as on the TV; the other fields only change their text here. Left and Right move a slider by 1, as the engine does
// today, unless the field declares stepUp / stepDown: then they follow docs/plans/2026-12-03-slider-up-down-steps.md
// (the next point above or below on a lattice anchored at the default, min and max as end stops). A tap on the track
// sets an exact value.
const FORM = { sheet: 0, focus: 3, values: D.settings.map(sh => sh.fields.map(f => f.def)) };
function fieldText(f, v) {
  if (f.kind === 'bool') return `${f.key}: ${v ? 'On' : 'Off'}`;
  if (f.kind === 'choice') return `${f.key}: ${f.options[v]}`;
  return f.key;
}
function drawForm() {
  const el = document.getElementById('lsf');
  if (!el) return;
  el.style.display = S.settings && !S.capture ? 'block' : 'none';
  if (!S.settings) return;
  const sh = D.settings[FORM.sheet];
  for (const [key, v] of [['Houses', S.houses], ['Prayer wheels', S.wheels], ['Cloud sea', S.cloud]]) {
    const i = D.settings[0].fields.findIndex(f => f.key === key);
    if (i >= 0) FORM.values[0][i] = v;
  }
  const rail = D.settings.map((s, i) => `<div class="rail${i === FORM.sheet ? ' on' : ''}" data-sheet="${i}">${s.title}</div>`).join('')
    + `<div class="rail dim" data-defaults="1">↺ Defaults</div>`;
  const rows = sh.fields.map((f, i) => {
    const v = FORM.values[FORM.sheet][i];
    const foc = i === FORM.focus ? ' on' : '';
    if (f.kind === 'slider') {
      const pc = (v - f.min) / (f.max - f.min) * 100;
      return `<div class="row${foc}" data-row="${i}"><span class="lab">${f.key}</span>`
        + `<span class="track" data-track="${i}"><span class="fill" style="width:${pc}%"></span><span class="knob" style="left:${pc}%"></span></span>`
        + `<span class="val">${v}</span>${foc ? '<span class="arrows"><b data-step="-1">◀</b><b data-step="1">▶</b></span>' : ''}</div>`;
    }
    return `<div class="row${foc}" data-row="${i}"><span class="lab">${fieldText(f, v)}</span>${foc ? '<span class="arrows"><b data-step="-1">◀</b><b data-step="1">▶</b></span>' : ''}</div>`;
  }).join('');
  const help = (sh.fields[FORM.focus] || sh.fields[0]).help;
  el.innerHTML = `<div class="lsf-h">Level Settings<span class="x" data-close="1">Done</span></div>`
    + `<div class="lsf-b"><div class="lsf-rail">${rail}</div><div class="lsf-rows">${rows}<div class="help">${help}</div></div></div>`
    + `<div class="lsf-cap">The TV and the phone open this same form. In this mockup Houses, Prayer wheels and Cloud sea change the scene.</div>`;
}
function formStep(i, d) {
  const sh = D.settings[FORM.sheet], f = sh.fields[i];
  let v = FORM.values[FORM.sheet][i];
  if (f.kind === 'bool') v = v ? 0 : 1;
  else if (f.kind === 'choice') v = (v + d + f.options.length) % f.options.length;
  else {
    const up = f.stepUp || 1, down = f.stepDown || up;
    v = d > 0 ? f.def + (Math.floor((v - f.def) / up) + 1) * up : f.def + (Math.ceil((v - f.def) / down) - 1) * down;
    v = Math.max(f.min, Math.min(f.max, v));
  }
  FORM.values[FORM.sheet][i] = v;
  liveField(f, v);
}
function liveField(f, v) {                         // the SHOW_AS_LIVE fields change the scene; the rest only their text
  if (f.key === 'Houses') setState({ houses: v });
  else if (f.key === 'Prayer wheels') setState({ wheels: v });
  else if (f.key === 'Cloud sea') setState({ cloud: v });
  else drawForm();
}
function wireForm() {
  const el = document.getElementById('lsf');
  if (!el) return;
  el.addEventListener('click', ev => {
    const t = ev.target.closest('[data-sheet],[data-defaults],[data-close],[data-step],[data-track],[data-row]');
    if (!t) return;
    if (t.dataset.close) { setState({ settings: false }); return; }
    if (t.dataset.sheet) { FORM.sheet = +t.dataset.sheet; FORM.focus = 0; drawForm(); return; }
    if (t.dataset.defaults) { FORM.values = D.settings.map(sh => sh.fields.map(f => f.def)); setState({ houses: D.houses.def, wheels: D.wheels.def, cloud: 0 }); return; }
    if (t.dataset.step) { formStep(FORM.focus, +t.dataset.step); return; }
    if (t.dataset.track) {
      const i = +t.dataset.track, f = D.settings[FORM.sheet].fields[i], r = t.getBoundingClientRect();
      const v = Math.round(f.min + (f.max - f.min) * Math.max(0, Math.min(1, (ev.clientX - r.left) / r.width)));
      FORM.focus = i; FORM.values[FORM.sheet][i] = v;
      liveField(f, v);
      return;
    }
    if (t.dataset.row) { FORM.focus = +t.dataset.row; drawForm(); }
  });
  window.addEventListener('keydown', ev => {
    if (!S.settings) return;
    const n = D.settings[FORM.sheet].fields.length;
    if (ev.key === 'ArrowUp') FORM.focus = (FORM.focus + n - 1) % n;
    else if (ev.key === 'ArrowDown') FORM.focus = (FORM.focus + 1) % n;
    else if (ev.key === 'ArrowLeft') return formStep(FORM.focus, -1);
    else if (ev.key === 'ArrowRight') return formStep(FORM.focus, 1);
    else if (ev.key === 'Escape') return setState({ settings: false });
    else return;
    ev.preventDefault();
    drawForm();
  });
}
function applyView(name) {
  const v = D.views[name];
  if (!v) return;
  S.view = name;
  S.eye = v.eye.slice();
  S.target = v.target.slice();
  S.ortho = v.ortho || 0;
  S.fov = v.fov || 60;
  if (v.mode) S.mode = v.mode;
}
function parseHash() {
  const h = new URLSearchParams(location.hash.slice(1));
  const o = {};
  for (const [k, v] of h) o[k] = v;
  return o;
}
function setState(o) {
  if (o.view) applyView(o.view);
  for (const k of ['layout', 'mode']) if (o[k] !== undefined) S[k] = o[k];
  for (const k of ['t', 'speed']) if (o[k] !== undefined) S[k] = +o[k];
  if (o.houses !== undefined) {
    const n = Math.max(D.houses.min, Math.min(D.houses.max, Math.round(+o.houses)));
    if (n !== S.houses) { S.houses = n; prepLayout(D.new, n); }
  }
  if (o.wheels !== undefined) {
    const n = Math.max(D.wheels.min, Math.min(D.wheels.max, Math.round(+o.wheels)));
    if (n !== S.wheels) { S.wheels = n; prepWheels(D.new, n); }
  }
  if (o.cloud !== undefined) S.cloud = +o.cloud ? 1 : 0;
  if (o.focus !== undefined) FORM.focus = +o.focus;            // which row of the Level Settings form has the focus
  for (const k of ['night', 'labels', 'paths', 'hidden', 'route', 'flags', 'capture', 'settings'])
    if (o[k] !== undefined) S[k] = o[k] === true || o[k] === '1' || o[k] === 1 || o[k] === 'true';
  if (o.eye) S.eye = o.eye.slice();
  if (o.target) S.target = o.target.slice();
  syncPanel();
  resize();
  drawForm();
  return requestFrame();
}
let waiters = [], frameNo = 0, dirty = true;
function requestFrame() { dirty = true; return new Promise(r => waiters.push(r)); }
window.__setState = setState;
window.__state = () => JSON.parse(JSON.stringify(S));

let drag = null;
ov.addEventListener('mousedown', ev => { drag = { x: ev.clientX, y: ev.clientY, pan: ev.shiftKey || ev.button === 2 }; ev.preventDefault(); });
ov.addEventListener('contextmenu', ev => ev.preventDefault());
window.addEventListener('mouseup', () => { drag = null; });
window.addEventListener('mousemove', ev => {
  if (!drag) return;
  const dx = ev.clientX - drag.x, dy = ev.clientY - drag.y;
  drag.x = ev.clientX; drag.y = ev.clientY;
  const off = sub(S.eye, S.target);
  const r = len(off);
  if (drag.pan || S.ortho) {
    const f = norm(mul(off, -1)), up = Math.abs(f[2]) > 0.98 ? [0, 1, 0] : [0, 0, 1];
    const sx = norm(cross(f, up)), uy = cross(sx, f);
    const k = (S.ortho || r) * 0.0016;
    const mv = add(mul(sx, -dx * k), mul(uy, dy * k));
    S.eye = add(S.eye, mv); S.target = add(S.target, mv);
  } else {
    let yaw = Math.atan2(off[1], off[0]) - dx * 0.006;
    let pitch = Math.asin(off[2] / r) + dy * 0.006;
    pitch = Math.max(-1.45, Math.min(1.45, pitch));
    S.eye = add(S.target, [r * Math.cos(pitch) * Math.cos(yaw), r * Math.cos(pitch) * Math.sin(yaw), r * Math.sin(pitch)]);
  }
  S.view = 'free';
  syncPanel();
  dirty = true;
});
ov.addEventListener('wheel', ev => {
  const k = Math.exp(ev.deltaY * 0.0012);
  if (S.ortho) S.ortho *= k;
  else S.eye = add(S.target, mul(sub(S.eye, S.target), k));
  S.view = 'free';
  syncPanel();
  dirty = true;
  ev.preventDefault();
}, { passive: false });

// ------------------------------------------------------------------ drawing
let W = 0, H = 0;
function resize() {
  const host = cv.parentElement;
  const w = S.capture ? 1440 : host.clientWidth, h = S.capture ? 810 : host.clientHeight;
  document.body.classList.toggle('capture', S.capture);
  if (w !== W || h !== H) {
    W = w; H = h;
    for (const c of [cv, ov]) { c.width = w; c.height = h; c.style.width = w + 'px'; c.style.height = h + 'px'; }
  }
}
let MVP = null;
function project(p) {
  const m = MVP;
  const x = m[0] * p[0] + m[4] * p[1] + m[8] * p[2] + m[12];
  const y = m[1] * p[0] + m[5] * p[1] + m[9] * p[2] + m[13];
  const w = m[3] * p[0] + m[7] * p[1] + m[11] * p[2] + m[15];
  if (w <= 0.05) return null;
  return [(x / w + 1) / 2 * W, (1 - y / w) / 2 * H];
}
function frame() {
  const L = S.layout === 'old' ? D.old : D.new;
  const night = S.night;
  gl.viewport(0, 0, W, H);
  gl.clearColor(0, 0, 0, 0);
  gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
  const asp = W / H;
  const tvH = Math.min(H, W * 9 / 16);           // the TV's 16:9 picture inside the view, at the engine's 60° vertical field
  const fovy = 2 * Math.atan(Math.tan(S.fov * Math.PI / 360) * H / tvH);
  const P = S.ortho ? ortho(S.ortho, S.ortho / asp, -900, 900) : persp(fovy, asp, 0.3, 1200);
  MVP = m4mul(P, lookAt(S.eye, S.target));
  gl.uniformMatrix4fv(loc.M, false, new Float32Array(MVP));
  gl.uniform3fv(loc.L, norm([-0.45, -0.75, 0.6]));
  gl.uniform3fv(loc.E, S.eye);
  const fog = night ? [0.10, 0.13, 0.25] : [0.70, 0.80, 0.93];
  gl.uniform3fv(loc.fogC, fog);
  gl.uniform1f(loc.fogD, S.ortho ? 0.0 : 0.0042);
  gl.uniform1f(loc.bright, night ? 0.42 : 1.0);
  gl.uniform1f(loc.A, 1);
  gl.uniform1f(loc.lit, 1);
  gl.enable(gl.DEPTH_TEST);
  gl.depthFunc(gl.LEQUAL);
  gl.disable(gl.BLEND);
  gl.depthMask(true);
  Pk.draw(gl.TRIANGLES);
  const M = L.mesh;
  const opaqueSea = L === D.new && S.cloud === 1;
  (opaqueSea ? M.Co : M.Cf).draw(gl.TRIANGLES);    // the opaque cloud floor deep under the mist, or (Cloud sea: Opaque) a solid sea
  if (S.mode === 'solid') {
    gl.enable(gl.POLYGON_OFFSET_FILL);
    gl.polygonOffset(1, 1);
    M.F.draw(gl.TRIANGLES);
    if (S.flags) M.Fl.draw(gl.TRIANGLES);
    if (L === D.new) drawWheels(L, S.t, night);
    gl.disable(gl.POLYGON_OFFSET_FILL);
    gl.enable(gl.BLEND);
    gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
    gl.uniform1f(loc.lit, 0);
    M.Ed.draw(gl.LINES);
    gl.uniform1f(loc.lit, 1);
  } else if (S.mode === 'wire') {
    gl.enable(gl.BLEND);
    gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
    gl.uniform1f(loc.lit, 0);
    M.Edx.draw(gl.LINES);
    gl.uniform1f(loc.lit, 1);
  } else {
    gl.enable(gl.BLEND);
    gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
    gl.depthMask(false);
    M.Fx.draw(gl.TRIANGLES);
    gl.uniform1f(loc.lit, 0);
    gl.uniform1f(loc.A, 0.7);
    M.Edx.draw(gl.LINES);
    gl.uniform1f(loc.A, 1);
    gl.uniform1f(loc.lit, 1);
    gl.depthMask(true);
  }
  gl.enable(gl.BLEND);
  gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
  // walkers (and the herd and the stable yak)
  const Wm = new Mesh(), Wg = new Mesh();
  const tags = [];
  const status = [];
  for (const w of D.walkers) {
    const st = walkerState(L, w, S.t, night);
    if (!st) {
      const why = /Villager/.test(w.id) && L === D.new && !S.houses ? 'no houses, no villagers' : (night && w.id !== 'Herder' && !/Caravan/.test(w.id) ? 'at home (night)' : '—');
      status.push([w.label, why, true]);
      continue;
    }
    status.push([w.label, st.where + (st.hidden && !st.gone && !/hidden/.test(st.where) ? ' (hidden)' : ''), st.hidden]);
    if (st.gone) continue;
    const k = st.scale;
    const body = w.kind === 'yak' ? hex('#3a2a20') : hex(w.col === 'herder' ? '#8a2433' : (w.col === 'villager' ? '#2f6fd0' : '#3f8f4e'));
    if (st.hidden) {
      if (!S.hidden || S.layout === 'old') continue;
      const Pq = obox(new Mesh(), st.p, st.dir, w.len, w.w, w.h, [0, 0, 0, 0]);
      oboxEdges(Wg, Pq, [1.0, 0.85, 0.2, 0.95]);
      tags.push([w.label + ' (hidden)', add(st.p, [0, 0, w.h + 0.5]), true]);
      continue;
    }
    if (k < 0.01) continue;
    const c = body.concat([1]);
    obox(Wm, st.p, st.dir, w.len * k, w.w * k, w.h * 0.8 * k, c);
    if (w.kind === 'yak') {
      obox(Wm, add(st.p, add(mul(norm(st.dir), w.len * 0.5 * k), [0, 0, w.h * 0.45 * k])), st.dir, 0.5 * k, 0.55 * k, 0.5 * k, c);
      if (w.col === 'yakload') obox(Wm, add(st.p, [0, 0, w.h * 0.8 * k]), st.dir, w.len * 0.45 * k, w.w * 1.15 * k, 0.4 * k, hex('#b5332b').concat([1]));
    } else {
      obox(Wm, add(st.p, [0, 0, w.h * 0.8 * k]), st.dir, 0.3 * k, 0.3 * k, 0.3 * k, hex('#e9d6b8').concat([1]));
    }
    if (S.labels && st.moving) tags.push([w.label, add(st.p, [0, 0, w.h + 0.6]), false]);
  }
  const sy = stableYak(S.t);
  obox(Wm, sy, [-1, 0, 0], 3.0, 1.3, 1.65, hex('#1f1712').concat([1]));
  obox(Wm, add(sy, [-1.6, 0, 1.0]), [-1, 0, 0], 0.7, 0.75, 0.7, hex('#1f1712').concat([1]));
  for (const [x, y, z, hd, sc] of L.herd) {
    const a = hd * 2 * Math.PI, dir = [Math.sin(a), -Math.cos(a), 0];
    obox(Wm, [x, y, z], dir, 2.3 * sc, 1.0 * sc, 1.3 * sc, hex('#2f241c').concat([1]));
  }
  Wm.upload(); Wg.upload();
  Wm.draw(gl.TRIANGLES);
  if (S.layout === 'old') M.Zf.draw(gl.TRIANGLES);
  // the mist layers and puffs, translucent, over everything beneath them, in every display mode
  gl.depthMask(false);
  if (!opaqueSea) M.Cl.draw(gl.TRIANGLES);
  M.Cp.draw(gl.TRIANGLES);
  gl.depthMask(true);
  // paths and portals
  gl.uniform1f(loc.lit, 0);
  gl.uniform1f(loc.fogD, 0);
  if (S.paths) {
    M.Pv.draw(gl.TRIANGLES);
    gl.lineWidth(2);
    M.Po.draw(gl.LINES);
  }
  gl.disable(gl.DEPTH_TEST);
  if (S.paths && S.hidden) { gl.uniform1f(loc.A, 0.75); M.Ph.draw(gl.TRIANGLES); gl.uniform1f(loc.A, 1); }
  Wg.draw(gl.LINES);
  if (S.route) M.Rt.draw(gl.LINES);
  gl.enable(gl.DEPTH_TEST);
  gl.deleteBuffer(Wm.buf); gl.deleteBuffer(Wg.buf);
  overlay(L, tags, status);
}
function pill(x, y, text, bg, fg, size) {
  g2.font = `${size || 12}px system-ui, -apple-system, "Segoe UI", sans-serif`;
  const w = g2.measureText(text).width + 10;
  g2.fillStyle = bg;
  g2.beginPath();
  g2.roundRect(x - w / 2, y - 9 - (size ? size - 12 : 0), w, 18 + (size ? size - 12 : 0), 4);
  g2.fill();
  g2.fillStyle = fg;
  g2.textAlign = 'center';
  g2.textBaseline = 'middle';
  g2.fillText(text, x, y);
}
function overlay(L, tags, status) {
  g2.clearRect(0, 0, W, H);
  if (S.labels) {
    for (const [text, x, y, z, size] of L.labels) {
      const p = project([x, y, z]);
      if (!p || p[0] < -50 || p[0] > W + 50 || p[1] < 0 || p[1] > H) continue;
      if (size === 0) pill(p[0], p[1], text, 'rgba(20,24,34,.55)', '#fff', 10);
      else pill(p[0], p[1], text, 'rgba(14,20,34,.82)', '#f4f6fb', 12);
    }
    for (const [text, p3, hid] of tags) {
      const p = project(p3);
      if (p) pill(p[0], p[1], text, hid ? 'rgba(120,90,0,.85)' : 'rgba(255,255,255,.88)', hid ? '#fff2b8' : '#1b1f27', 11);
    }
  }
  if (S.route) L.journey.forEach((s, i) => {
    const p = project(s.slice(0, 3));
    if (!p) return;
    g2.fillStyle = '#0a84ff'; g2.beginPath(); g2.arc(p[0], p[1], 11, 0, 7); g2.fill();
    g2.fillStyle = '#fff'; g2.font = 'bold 12px system-ui'; g2.textAlign = 'center'; g2.textBaseline = 'middle';
    g2.fillText(String(i + 1), p[0], p[1]);
  });
  if (!S.ortho) {                                  // dim what the TV does not show
    const tvH = Math.min(H, W * 9 / 16), band = (H - tvH) / 2;
    if (band > 1) {
      g2.fillStyle = 'rgba(6,9,16,.58)';
      g2.fillRect(0, 0, W, band); g2.fillRect(0, H - band, W, band);
      g2.strokeStyle = 'rgba(255,255,255,.55)'; g2.lineWidth = 1; g2.strokeRect(0.5, band + 0.5, W - 1, tvH - 1);
      g2.font = '11px system-ui'; g2.fillStyle = 'rgba(255,255,255,.75)'; g2.textAlign = 'right'; g2.textBaseline = 'bottom';
      g2.fillText('TV picture, 16:9', W - 8, band - 4);
    }
  }
  const mm = Math.floor(S.t / 60), ss = Math.floor(S.t % 60);
  const clock = `${String(mm).padStart(2, '0')}:${String(ss).padStart(2, '0')} past the hour${S.night ? ', night' : ''}`;
  const lead = S.layout === 'old' ? 'Shipped layout · '
    : `Layout 2 · Houses ${S.houses} · Prayer wheels ${S.wheels}${L.turningNow ? ` (${L.turningNow} turning)` : ''}${S.cloud ? ' · Cloud sea opaque' : ''} · `;
  g2.font = '13px system-ui, -apple-system, "Segoe UI", sans-serif';
  pill(10 + (g2.measureText(lead + clock).width + 10) / 2, 22, lead + clock, 'rgba(14,20,34,.82)', '#fff', 13);
  if (S.ortho && S.view === 'top') pill(W - 60, 26, 'N ↑ (+Y)', 'rgba(14,20,34,.82)', '#fff', 12);
  const tb = document.getElementById('walkers');
  if (tb) tb.innerHTML = status.map(([n, wh, hid]) => `<tr class="${hid ? 'hid' : ''}"><td>${n}</td><td>${wh}</td></tr>`).join('');
}
function syncPanel() {
  document.body.classList.toggle('night', S.night);
  document.querySelectorAll('[data-layout]').forEach(b => b.classList.toggle('on', b.dataset.layout === S.layout));
  document.querySelectorAll('[data-view]').forEach(b => b.classList.toggle('on', b.dataset.view === S.view));
  document.querySelectorAll('[data-mode]').forEach(b => b.classList.toggle('on', b.dataset.mode === S.mode));
  document.querySelectorAll('[data-speed]').forEach(b => b.classList.toggle('on', +b.dataset.speed === S.speed));
  for (const k of ['labels', 'paths', 'hidden', 'route', 'flags', 'night']) { const el = document.getElementById('cb-' + k); if (el) el.checked = S[k]; }
  const sl = document.getElementById('clock');
  if (sl) sl.value = Math.floor(S.t);
  const ct = document.getElementById('clocktext');
  if (ct) ct.textContent = `${String(Math.floor(S.t / 60)).padStart(2, '0')}:${String(Math.floor(S.t % 60)).padStart(2, '0')}`;
}
function wirePanel() {
  document.querySelectorAll('[data-layout]').forEach(b => b.onclick = () => setState({ layout: b.dataset.layout }));
  document.querySelectorAll('[data-view]').forEach(b => b.onclick = () => setState({ view: b.dataset.view }));
  document.querySelectorAll('[data-mode]').forEach(b => b.onclick = () => setState({ mode: b.dataset.mode }));
  document.querySelectorAll('[data-speed]').forEach(b => b.onclick = () => setState({ speed: +b.dataset.speed }));
  document.querySelectorAll('[data-jump]').forEach(b => b.onclick = () => setState({ t: +b.dataset.jump }));
  const so = document.getElementById('open-settings');
  if (so) so.onclick = () => setState({ settings: !S.settings });
  for (const k of ['labels', 'paths', 'hidden', 'route', 'flags', 'night']) {
    const el = document.getElementById('cb-' + k);
    if (el) el.onchange = () => setState({ [k]: el.checked });
  }
  const sl = document.getElementById('clock');
  if (sl) sl.oninput = () => setState({ t: +sl.value });
  const ck = document.getElementById('checks');
  if (ck) ck.innerHTML = D.checks.map(c => `<li class="${c.ok ? 'ok' : 'bad'}"><b>${c.ok ? '✓' : '✗'}</b> ${c.text}</li>`).join('');
}
let last = performance.now();
function tick(now) {
  const dt = Math.min(0.1, (now - last) / 1000);
  last = now;
  if (S.speed > 0) { S.t = (S.t + dt * S.speed) % 3600; dirty = true; syncPanel(); }
  if (dirty) {
    dirty = false;
    resize();
    frame();
    frameNo++;
    document.body.dataset.frame = String(frameNo);
    document.body.dataset.ready = '1';
    const ws = waiters; waiters = [];
    ws.forEach(r => r(frameNo));
  }
  requestAnimationFrame(tick);
}
applyView('concept');
wirePanel();
wireForm();
const h0 = parseHash();
if (Object.keys(h0).length) setState(h0); else { syncPanel(); resize(); }
window.addEventListener('resize', () => { dirty = true; });
requestAnimationFrame(tick);
})();
