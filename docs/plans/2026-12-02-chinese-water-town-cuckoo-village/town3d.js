// Lantern Bridge: live 3D mockup renderer, inlined into each mockup page by build_mockups.py with the layout data
// (LAYOUT, from layout_data.py). A flat-shaded painter's-algorithm renderer on a 2D canvas: WF axes (X right, Y depth
// away from the front camera, Z up), metres, and the engine's view (60 degrees vertical). Colours are placeholders, not
// the final art. townRender(canvas, cfg): cfg.night, cfg.show ('hold' | 'hour'), cfg.cam ('front' | 'journey'),
// cfg.clock ('HH:MM'), cfg.t0 (seconds into the show or journey), cfg.animate, cfg.speed (journey speed factor).
'use strict';
window.townRender = function (cv, cfg) {
const L = window.LAYOUT;
const g = cv.getContext('2d');
const W = cv.width, H = cv.height;
const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const mul = (a, s) => [a[0] * s, a[1] * s, a[2] * s];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const norm = a => { const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };
const lerp = (a, b, u) => a.map((v, i) => v + (b[i] - v) * u);
const sm = u => { u = Math.max(0, Math.min(1, u)); return u * u * (3 - 2 * u); };
const hex = c => [parseInt(c.slice(1, 3), 16), parseInt(c.slice(3, 5), 16), parseInt(c.slice(5, 7), 16)];
const WATER_Z = L.canal.water_z;

// ---------------------------------------------------------------- geometry builders (into a face list)
function Faces() { this.f = []; }
Faces.prototype.q = function (p, c, o) { this.f.push(Object.assign({ p, c }, o || {})); };
Faces.prototype.box = function (cx, cy, z0, w, d, h, c, o) {
  const x0 = cx - w / 2, x1 = cx + w / 2, y0 = cy - d / 2, y1 = cy + d / 2, z1 = z0 + h;
  if (!(o && o.noFront)) this.q([[x0, y0, z0], [x1, y0, z0], [x1, y0, z1], [x0, y0, z1]], c, o);
  this.q([[x0, y1, z0], [x1, y1, z0], [x1, y1, z1], [x0, y1, z1]], c, o);
  this.q([[x0, y0, z0], [x0, y1, z0], [x0, y1, z1], [x0, y0, z1]], c, o);
  this.q([[x1, y0, z0], [x1, y1, z0], [x1, y1, z1], [x1, y0, z1]], c, o);
  this.q([[x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]], c, o);
};
Faces.prototype.lathe = function (cx, cy, z0, prof, c, n, o) {
  n = n || 10;
  for (let k = 0; k < prof.length - 1; k++) {
    const [r0, h0] = prof[k], [r1, h1] = prof[k + 1];
    for (let i = 0; i < n; i++) {
      const a0 = i / n * 2 * Math.PI, a1 = (i + 1) / n * 2 * Math.PI;
      const p = [[cx + r0 * Math.cos(a0), cy + r0 * Math.sin(a0), z0 + h0], [cx + r0 * Math.cos(a1), cy + r0 * Math.sin(a1), z0 + h0]];
      if (r1 > 1e-3) p.push([cx + r1 * Math.cos(a1), cy + r1 * Math.sin(a1), z0 + h1], [cx + r1 * Math.cos(a0), cy + r1 * Math.sin(a0), z0 + h1]);
      else p.push([cx, cy, z0 + h1]);
      this.q(p, c, o);
    }
  }
};
const ball = r => { const p = []; for (let i = 0; i <= 4; i++) { const a = -Math.PI / 2 + i / 4 * Math.PI; p.push([r * Math.cos(a), r + r * Math.sin(a)]); } return p; };
// A tiled roof with gently upturned ends: ridge along X, eaves overhanging, the four corners lifted.
Faces.prototype.roof = function (cx, cy, z0, w, d, rh, c) {
  const o = 0.5, lift = 0.45, x0 = cx - w / 2 - o, x1 = cx + w / 2 + o, y0 = cy - d / 2 - o, y1 = cy + d / 2 + o, zr = z0 + rh;
  const xi0 = cx - w / 2 + 0.6, xi1 = cx + w / 2 - 0.6;
  for (const [ya, yr] of [[y0, cy], [y1, cy]]) {
    this.q([[xi0, ya, z0], [xi1, ya, z0], [xi1, yr, zr], [xi0, yr, zr]], c, { roof: 1 });
    this.q([[x0, ya, z0 + lift], [xi0, ya, z0], [xi0, yr, zr], [x0 + 0.3, yr, zr + 0.1]], c, { roof: 1 });
    this.q([[xi1, ya, z0], [x1, ya, z0 + lift], [x1 - 0.3, yr, zr + 0.1], [xi1, yr, zr]], c, { roof: 1 });
  }
  this.q([[cx - w / 2, cy - d / 2, z0], [cx - w / 2, cy + d / 2, z0], [cx - w / 2, cy, zr]], '#e9e4d8');
  this.q([[cx + w / 2, cy - d / 2, z0], [cx + w / 2, cy + d / 2, z0], [cx + w / 2, cy, zr]], '#e9e4d8');
  this.box(cx, cy, zr - 0.05, w + 1.2, 0.35, 0.3, '#2a2d34');                     // ridge
};

const COL = { wall: '#f4f1e8', roof: '#3b3f4a', stone: '#b9b2a2', paving: '#d8ceb8', water: '#5f8fa8', wood: '#7a5634',
  red: '#b8322a', gold: '#d9a63a', jade: '#3f7a64', plum: '#5b4a8a', blue: '#3b5f9a', lantern: '#e2493a', glow: '#ffcf6e' };

// ---------------------------------------------------------------- the static town
const S = new Faces();
const fp = L.footprint;
S.box(0, (fp[1] + L.canal.y0) / 2, -0.4, fp[2] - fp[0], L.canal.y0 - fp[1], 0.4, COL.stone);           // near bank
S.box(0, (L.canal.y1 + fp[3]) / 2, -0.4, fp[2] - fp[0], fp[3] - L.canal.y1, 0.4, '#c8c0ae');            // far bank
S.box((L.basin[0] + L.basin[2]) / 2, (L.basin[1] + L.basin[3]) / 2, -0.38, L.basin[2] - L.basin[0], L.basin[3] - L.basin[1], 0.39, COL.stone, { hideTop: 1 });
S.q([[L.square[0], L.square[1], 0.01], [L.square[2], L.square[1], 0.01], [L.square[2], L.square[3], 0.01], [L.square[0], L.square[3], 0.01]], COL.paving);
S.q([[fp[0], L.canal.y0, WATER_Z], [fp[2], L.canal.y0, WATER_Z], [fp[2], L.canal.y1, WATER_Z], [fp[0], L.canal.y1, WATER_Z]], COL.water, { water: 1 });
S.q([[L.basin[0], L.basin[1], WATER_Z], [L.basin[2], L.basin[1], WATER_Z], [L.basin[2], L.basin[3], WATER_Z], [L.basin[0], L.basin[3], WATER_Z]], COL.water, { water: 1 });
S.q([[fp[0], L.canal.y1, WATER_Z], [L.basin[0], L.canal.y1, WATER_Z], [L.basin[0], L.canal.y1, 0], [fp[0], L.canal.y1, 0]], '#9f978a');   // quay faces
S.q([[fp[0], L.canal.y0, WATER_Z], [fp[2], L.canal.y0, WATER_Z], [fp[2], L.canal.y0, 0], [fp[0], L.canal.y0, 0]], '#9f978a');
for (let k = 0; k < 3; k++) S.box(0, L.canal.y1 - 0.35 - k * 0.35, -0.4 * (k + 1), 6, 0.35, 0.4, '#bdb5a5');   // water steps
// houses
const LANTERNS = [];
const WINDOWS = [];
for (const [cx, cy, w, d, h] of L.houses) {
  S.box(cx, cy, 0, w, d, h, COL.wall);
  S.box(cx, cy - d / 2 + 0.01, 0, w, 0.05, 0.6, '#9a958a');                                      // plinth
  S.roof(cx, cy, h, w, d, 2.0, COL.roof);
  const n = Math.max(2, Math.floor(w / 2.2));
  for (let i = 0; i < n; i++) {
    const x = cx - w / 2 + (i + 0.5) * w / n;
    WINDOWS.push([[x - 0.45, cy - d / 2 - 0.03, h * 0.55], [x + 0.45, cy - d / 2 - 0.03, h * 0.55], [x + 0.45, cy - d / 2 - 0.03, h * 0.55 + 1.0], [x - 0.45, cy - d / 2 - 0.03, h * 0.55 + 1.0]]);
  }
  if (cy < 10) LANTERNS.push([cx - w / 2 + 0.4, cy - d / 2 - 0.6, h - 0.1], [cx + w / 2 - 0.4, cy - d / 2 - 0.6, h - 0.1]);
}
// the clock gable, the low walls either side, the bays
const C = L.clock;
S.box(C.x, C.y, 0, C.w, C.d, C.h, '#f7f1e2', { noFront: 1 });
S.roof(C.x, C.y, C.h, C.w, C.d, 2.4, COL.roof);
S.box(-7.5, 7.0, 0, 7.0, 2.0, 4.2, COL.wall, { noFront: 1 }); S.roof(-7.5, 7.0, 4.2, 7.0, 2.0, 1.0, COL.roof);
S.box(7.5, 7.0, 0, 7.0, 2.0, 4.2, COL.wall, { noFront: 1 }); S.roof(7.5, 7.0, 4.2, 7.0, 2.0, 1.0, COL.roof);
const FRONT = L.bay_y - 0.03;
// The back wall of the square as 1 m tiles (a painter's sort needs small faces next to the bays), the bay openings left out.
function inBay(x, z) { return L.bays.some(b => Math.abs(x - b.x) < b.w / 2 + 0.15 && z < b.h + 0.2) || Math.abs(x - C.x) < C.dial_r * 1.3 && Math.abs(z - C.dial_z) < C.dial_r * 1.3; }
for (const [x0, x1, z1, col] of [[-11, -4, 4.2, COL.wall], [-4, 4, C.h, '#f7f1e2'], [4, 11, 4.2, COL.wall]]) {
  for (let x = x0; x < x1; x += 1) for (let z = 0; z < z1; z += 1) {
    const xa = x, xb = Math.min(x + 1, x1), za = z, zb = Math.min(z + 1, z1);
    if (inBay((xa + xb) / 2, (za + zb) / 2)) continue;
    S.q([[xa, L.bay_y, za], [xb, L.bay_y, za], [xb, L.bay_y, zb], [xa, L.bay_y, zb]], col);
  }
}
for (const b of L.bays) {
  S.q([[b.x - b.w / 2 - 0.15, FRONT + 0.005, 0], [b.x + b.w / 2 + 0.15, FRONT + 0.005, 0], [b.x + b.w / 2 + 0.15, FRONT + 0.005, b.h + 0.2], [b.x - b.w / 2 - 0.15, FRONT + 0.005, b.h + 0.2]], COL.wood, { bias: -0.02 });
  S.q([[b.x - b.w / 2, FRONT, 0], [b.x + b.w / 2, FRONT, 0], [b.x + b.w / 2, FRONT, b.h], [b.x - b.w / 2, FRONT, b.h]], '#3a2c22', { flat: 1, bias: -0.15 });
}
// dial
const DIAL = [];
for (let i = 0; i < 24; i++) { const a = i / 24 * 2 * Math.PI; DIAL.push([C.x + C.dial_r * Math.cos(a), FRONT - 0.02, C.dial_z + C.dial_r * Math.sin(a)]); }
const RING = DIAL.map(p => [C.x + (p[0] - C.x) * 1.1, FRONT - 0.01, C.dial_z + (p[2] - C.dial_z) * 1.1]);
// the wall behind the dial (its tiles are left out so the dial sorts cleanly): a square of wall around it
const DB = C.dial_r * 1.3;
S.q([[C.x - DB, L.bay_y, C.dial_z - DB], [C.x + DB, L.bay_y, C.dial_z - DB], [C.x + DB, L.bay_y, C.dial_z + DB], [C.x - DB, L.bay_y, C.dial_z + DB]], '#f7f1e2', { bias: -0.01 });
// carp pool
const CH = L.carp_hatch;
S.box(CH.x, CH.y, 0, CH.w + 0.4, CH.d + 0.4, 0.35, '#8f887a');
S.q([[CH.x - CH.w / 2, CH.y - CH.d / 2, 0.36], [CH.x + CH.w / 2, CH.y - CH.d / 2, 0.36], [CH.x + CH.w / 2, CH.y + CH.d / 2, 0.36], [CH.x - CH.w / 2, CH.y + CH.d / 2, 0.36]], '#2f6f8c', { flat: 1 });
// bridge: an arch of slabs with parapets
const BR = L.bridge;
for (let i = 0; i < 12; i++) {
  const u0 = i / 12, u1 = (i + 1) / 12, ya = BR.y0 + (BR.y1 - BR.y0) * u0, yb = BR.y0 + (BR.y1 - BR.y0) * u1;
  const za = BR.arch_h * Math.sin(Math.PI * u0), zb = BR.arch_h * Math.sin(Math.PI * u1);
  for (const [xa, xb, col] of [[BR.x - BR.w / 2, BR.x + BR.w / 2, '#cfc6b2']]) {
    S.q([[xa, ya, za], [xb, ya, za], [xb, yb, zb], [xa, yb, zb]], col);
    S.q([[xa, ya, za - 0.6], [xa, yb, zb - 0.6], [xa, yb, zb + 0.5], [xa, ya, za + 0.5]], '#bdb3a0');
    S.q([[xb, ya, za - 0.6], [xb, yb, zb - 0.6], [xb, yb, zb + 0.5], [xb, ya, za + 0.5]], '#bdb3a0');
  }
}
// willow and landing
S.box(L.landing[0], L.landing[1], -1.0, 3.0, 2.0, 0.9, COL.wood);
S.lathe(L.willow[0], L.willow[1], 0, [[0.3, 0], [0.25, 3.2]], '#5b4632', 6);
// lantern posts along the square's front
for (const x of [-9, -3, 3, 9]) { S.box(x, L.square[1] + 0.4, 0, 0.15, 0.15, 2.4, '#4a3b2c'); LANTERNS.push([x, L.square[1] + 0.4, 2.5]); }

// ---------------------------------------------------------------- the show (a pure function of time into the hour)
function clamp01(u) { return Math.max(0, Math.min(1, u)); }
function pathAt(u) {                        // a point on the dragon's S, u in 0..1
  const P = L.dragon_path, n = P.length - 1, x = clamp01(u) * n, i = Math.min(n - 1, Math.floor(x)), f = x - i;
  const a = P[Math.max(0, i - 1)], b = P[i], c = P[i + 1], d = P[Math.min(n, i + 2)];
  const cr = (p0, p1, p2, p3) => 0.5 * ((2 * p1) + (-p0 + p2) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f * f + (-p0 + 3 * p1 - 3 * p2 + p3) * f * f * f);
  return [cr(a[0], b[0], c[0], d[0]), cr(a[1], b[1], c[1], d[1])];
}
function bayX(unit) { return L.bays.find(b => b.unit === unit).x; }
function poseShow(t) {                       // t: seconds after the hour (or a large number for "at rest")
  const w = sm((t - 1) / 3) * (1 - sm((t - 16) / 6));
  const lead = clamp01((t - 4) / 12);
  const out = {};
  // pearl bearer: from its bay to the head of the S, along it, and home
  const pearlPerf = pathAt(lead);
  out.pearl = lerp([bayX('pearl'), L.bay_y - 0.7], [pearlPerf[0], pearlPerf[1] - 0.6], w);
  out.dragon = [];
  for (let k = 0; k < L.dragon_segments; k++) {
    const rest = [-2.4 + k * 1.2, L.bay_y - 0.7, 1.1];
    const pp = pathAt(lead - 0.07 - k * 0.075);
    const wave = 0.45 * Math.sin(2 * Math.PI * (t * 0.7 - k * 0.2));
    out.dragon.push(lerp(rest, [pp[0], pp[1], 1.75 + wave], w));
  }
  out.lions = L.lion_marks.map((m, i) => {
    const rest = [bayX(i ? 'lion_right' : 'lion_left'), L.bay_y - 1.1];
    const bob = w * 0.25 * Math.abs(Math.sin(2 * Math.PI * (t * 0.9 + i * 0.3)));
    return { p: lerp(rest, m, w), bob, nod: w * 0.25 * Math.sin(2 * Math.PI * (t * 1.3 + i * 0.5)) };
  });
  out.drummer = { p: lerp([bayX('drummer'), L.bay_y - 0.7], L.drummer_mark, w), strike: w * Math.sin(2 * Math.PI * t * 1.6) };
  // carp: twelve leaps, the first at :01, 1.4 s apart, each 0.8 s; lids open :00 to :23
  out.lids = t >= 0 && t < 23 ? 1 : 0;
  out.carp = null;
  if (t >= 1 && t < 1 + 1.4 * 12) { const k = Math.floor((t - 1) / 1.4), u = (t - 1 - k * 1.4) / 0.8; if (u <= 1) out.carp = { u, k }; }
  return out;
}
function performers(F, t) {
  const P = poseShow(t);
  // pearl bearer
  F.lathe(P.pearl[0], P.pearl[1], 0, [[0.28, 0], [0.3, 1.0], [0.18, 1.3]], COL.blue, 8);
  F.lathe(P.pearl[0], P.pearl[1], 1.3, ball(0.17), '#e9c9a0', 6);
  F.box(P.pearl[0] + 0.3, P.pearl[1], 0.8, 0.06, 0.06, 1.7, COL.wood);
  F.lathe(P.pearl[0] + 0.3, P.pearl[1], 2.45, ball(0.22), COL.gold, 8, { emitish: 1 });
  // dragon: head first, then body segments, each on a pole with a carrier
  P.dragon.forEach((s, k) => {
    const len = k === 0 ? 1.0 : 0.85, col = k === 0 ? COL.gold : (k % 2 ? COL.jade : '#4f9478');
    const nx = k ? P.dragon[k - 1] : null;
    F.box(s[0], s[1], s[2] - 0.22, len, 0.45, 0.44, col);
    if (k === 0) { F.box(s[0] - 0.6, s[1], s[2] - 0.1, 0.4, 0.5, 0.3, COL.red); F.box(s[0] - 0.3, s[1] - 0.2, s[2] + 0.3, 0.12, 0.12, 0.35, COL.gold); F.box(s[0] - 0.3, s[1] + 0.2, s[2] + 0.3, 0.12, 0.12, 0.35, COL.gold); }
    F.box(s[0], s[1], 0, 0.06, 0.06, s[2] - 0.3, COL.wood);
    F.lathe(s[0] + 0.25, s[1] - 0.15, 0, [[0.22, 0], [0.24, 0.9], [0.15, 1.15]], k === 0 ? COL.red : '#c8a24a', 6);
    F.lathe(s[0] + 0.25, s[1] - 0.15, 1.15, ball(0.14), '#e9c9a0', 5);
    if (nx) F.q([[nx[0] + 0.5, nx[1] - 0.25, nx[2] - 0.1], [s[0] - 0.5, s[1] - 0.25, s[2] - 0.1], [s[0] - 0.5, s[1] - 0.25, s[2] + 0.2], [nx[0] + 0.5, nx[1] - 0.25, nx[2] + 0.2]], '#3c7a5f');
  });
  // lions: a two-person costume, head and body
  P.lions.forEach((L2, i) => {
    const [x, y] = L2.p, z = 0.45 + L2.bob, body = i ? COL.gold : COL.red, mane = i ? COL.red : COL.gold;
    F.box(x, y + 0.5, z, 0.9, 1.5, 0.75, body);
    for (const [dx, dy] of [[-0.25, 0], [0.25, 0], [-0.25, 1.0], [0.25, 1.0]]) F.box(x + dx, y + dy, 0, 0.18, 0.18, z, '#2f2a33');
    F.box(x, y - 0.35 + L2.nod * 0.2, z + 0.25 + L2.nod, 1.05, 0.7, 0.9, mane);
    F.box(x, y - 0.71 + L2.nod * 0.2, z + 0.75 + L2.nod, 0.7, 0.04, 0.25, '#ffffff', { emitish: 1 });
  });
  // drummer and drum
  const D = P.drummer;
  F.lathe(D.p[0], D.p[1], 0, [[0.27, 0], [0.3, 1.0], [0.18, 1.3]], COL.plum, 8);
  F.lathe(D.p[0], D.p[1], 1.3, ball(0.17), '#e9c9a0', 6);
  F.lathe(D.p[0] - 0.7, D.p[1] - 0.1, 0.4, [[0.45, 0], [0.48, 0.3], [0.45, 0.6], [0, 0.6]], COL.red, 10);
  F.box(D.p[0] - 0.35, D.p[1] - 0.2, 1.0 + 0.25 * D.strike, 0.5, 0.06, 0.06, COL.wood);
  // carp lids and the carp
  const CHx = CH.x, CHy = CH.y;
  if (P.lids) { F.q([[CHx - CH.w / 2, CHy - CH.d / 2, 0.36], [CHx - CH.w / 2, CHy + CH.d / 2, 0.36], [CHx - CH.w / 2 - 0.1, CHy + CH.d / 2, 1.4], [CHx - CH.w / 2 - 0.1, CHy - CH.d / 2, 1.4]], COL.wood);
                F.q([[CHx + CH.w / 2, CHy - CH.d / 2, 0.36], [CHx + CH.w / 2, CHy + CH.d / 2, 0.36], [CHx + CH.w / 2 + 0.1, CHy + CH.d / 2, 1.4], [CHx + CH.w / 2 + 0.1, CHy - CH.d / 2, 1.4]], COL.wood); }
  else { F.q([[CHx - CH.w / 2, CHy - CH.d / 2, 0.4], [CHx + CH.w / 2, CHy - CH.d / 2, 0.4], [CHx + CH.w / 2, CHy + CH.d / 2, 0.4], [CHx - CH.w / 2, CHy + CH.d / 2, 0.4]], COL.wood); }
  if (P.carp) {
    const u = P.carp.u, hgt = 0.4 + 2.4 * Math.sin(Math.PI * u), dx = (u - 0.5) * 1.2, pitch = (0.5 - u) * 1.4;
    const cx = CHx + dx, cz = hgt, l = 0.7, c = Math.cos(pitch), sn = Math.sin(pitch);
    const nose = [cx - l * c, CHy, cz + l * sn], tail = [cx + l * c, CHy, cz - l * sn];
    const top = [cx, CHy, cz + 0.28], bot = [cx, CHy, cz - 0.22], left = [cx, CHy - 0.2, cz], right = [cx, CHy + 0.2, cz];
    for (const s of [left, right]) { F.q([nose, top, s], COL.gold, { emitish: 1 }); F.q([nose, bot, s], '#e0a43a'); F.q([tail, top, s], COL.gold, { emitish: 1 }); F.q([tail, bot, s], '#c98a2c'); }
    F.q([tail, [tail[0] + 0.35, CHy, tail[2] + 0.3], [tail[0] + 0.35, CHy, tail[2] - 0.3]], '#e8a33a');
  }
}
function life(F, t, wall) {
  // a boat under the bridge, a deterministic loop along the canal; willow sway
  const bx = -26 + ((wall * 0.8) % 52);
  F.box(bx, -9.0, WATER_Z + 0.05, 3.2, 1.1, 0.5, COL.wood);
  F.box(bx + 0.3, -9.0, WATER_Z + 0.55, 1.4, 1.0, 0.8, '#8e3b2c');
  const sway = 0.25 * Math.sin(wall * 0.6);
  for (let k = 0; k < 5; k++) { const a = k / 5 * 2 * Math.PI;
    F.lathe(L.willow[0] + 1.3 * Math.cos(a) + sway, L.willow[1] + 1.3 * Math.sin(a), 0.6, [[0.05, 0], [0.8, 0.8], [0.55, 2.4], [0, 3.0]], '#86b06c', 6); }
}

// ---------------------------------------------------------------- the camera
function journeyCam(t) {                     // Catmull-Rom through the Journey keyframes, a closed loop of 240 s
  const K = L.journey.map(j => j[1]), n = K.length, x = ((t / 240) % 1 + 1) % 1 * n, i = Math.floor(x), f = x - i;
  const p = j => K[((j % n) + n) % n];
  const cr = (a, b, c, d) => a.map((_, m) => 0.5 * ((2 * b[m]) + (-a[m] + c[m]) * f + (2 * a[m] - 5 * b[m] + 4 * c[m] - d[m]) * f * f + (-a[m] + 3 * b[m] - 3 * c[m] + d[m]) * f * f * f));
  const eye = cr(p(i - 1), p(i), p(i + 1), p(i + 2));
  return { eye, look: [0.35 * eye[0], 3.0, 3.0] };
}
function camera(t, wall) {
  if (cfg.cam === 'journey') return journeyCam(wall * (cfg.speed || 1));
  return { eye: L.front_eye, look: L.front_look };
}

// ---------------------------------------------------------------- render
const night = !!cfg.night;
const LIGHT = norm([-0.5, -0.7, 0.75]);
function shade(col, n, f) {
  let c = hex(col);
  if (f.emitish && night) return `rgb(${c.join(',')})`;
  const k = 0.55 + 0.55 * Math.max(0, dot(n, LIGHT));
  const tint = night ? [0.32, 0.36, 0.55] : [1.02, 0.99, 0.97];
  return `rgb(${c.map((v, i) => Math.min(255, Math.round(v * k * tint[i]))).join(',')})`;
}
function frame(t, wall) {
  const cam = camera(t, wall);
  const fwd = norm(sub(cam.look, cam.eye)), right = norm(cross(fwd, [0, 0, 1])), up = cross(right, fwd);
  const f = (H / 2) / Math.tan(Math.PI / 6);                                    // 60 degrees vertical, as the engine
  const proj = p => { const v = sub(p, cam.eye), z = dot(v, fwd); return [W / 2 + f * dot(v, right) / z, H / 2 - f * dot(v, up) / z, z]; };
  // sky and misty hills (parallax with the camera's heading)
  const hz = proj(add(cam.eye, [fwd[0] * 4000, fwd[1] * 4000, 0]))[1];
  const sky = g.createLinearGradient(0, hz - H, 0, hz + 40);
  if (night) { sky.addColorStop(0, '#0b1230'); sky.addColorStop(0.7, '#1f3350'); sky.addColorStop(1, '#3c5266'); }
  else { sky.addColorStop(0, '#9fc3dc'); sky.addColorStop(0.7, '#dbe7e8'); sky.addColorStop(1, '#eef0e8'); }
  g.fillStyle = sky; g.fillRect(0, 0, W, H);
  const head = Math.atan2(fwd[0], fwd[1]);
  [[night ? '#22344a' : '#a9bfb6', 70, 0.6], [night ? '#1a2a3a' : '#8aa79a', 40, 1.0]].forEach(([col, amp, par], li) => {
    g.fillStyle = col; g.beginPath(); g.moveTo(-100, hz + 300);
    for (let i = 0; i <= 24; i++) { const x = -100 + i * (W + 200) / 24 - head * 900 * par; g.lineTo(x, hz - amp * (0.5 + 0.5 * Math.sin(i * 1.7 + li))); }
    g.lineTo(W + 100, hz + 300); g.fill(); });
  // faces
  const F = new Faces(); F.f = S.f.slice();
  performers(F, t); life(F, t, wall);
  const items = [];
  const push = (p, c, o) => {
    const P = p.map(proj); if (P.some(q => q[2] < 0.3)) return;
    let ctr = [0, 0, 0]; p.forEach(q => { ctr = add(ctr, q); }); ctr = mul(ctr, 1 / p.length);
    let n = norm(cross(sub(p[1], p[0]), sub(p[2], p[0]))); if (dot(n, sub(cam.eye, ctr)) < 0) n = mul(n, -1);
    items.push({ P, d: dot(sub(ctr, cam.eye), fwd) + (o.bias || 0), c, n, o });
  };
  for (const fc of F.f) { if (fc.hideTop && fc.p.every(q => q[2] > -0.02)) continue; push(fc.p, fc.c, fc); }
  const lightsOn = cfg.lights !== false;
  for (const w of WINDOWS) push(w, night && lightsOn ? COL.glow : '#4a4f5c', { bias: -0.05, emitish: night && lightsOn });
  push(RING, COL.gold, { bias: -0.06, emitish: 1 }); push(DIAL, '#fffaf0', { bias: -0.08, emitish: 1 });
  const [hh, mm] = (cfg.clock || '10:08').split(':').map(Number);
  const hand = (frac, len, wd, col) => { const a = frac * 2 * Math.PI, sx = Math.sin(a), cz = Math.cos(a);
    push([[C.x - wd * cz, FRONT - 0.04, C.dial_z + wd * sx], [C.x + wd * cz, FRONT - 0.04, C.dial_z - wd * sx], [C.x + len * sx + wd * cz * 0.3, FRONT - 0.04, C.dial_z + len * cz - wd * sx * 0.3], [C.x + len * sx - wd * cz * 0.3, FRONT - 0.04, C.dial_z + len * cz + wd * sx * 0.3]], col, { bias: -0.12, emitish: 1 }); };
  hand(((hh % 12) + mm / 60) / 12, C.dial_r * 0.55, 0.09, '#20232b'); hand(mm / 60, C.dial_r * 0.85, 0.06, '#20232b');
  for (let i = 0; i < 12; i++) { const a = i / 12 * 2 * Math.PI, r = C.dial_r * 0.82;
    push([[C.x + r * Math.sin(a) - 0.06, FRONT - 0.03, C.dial_z + r * Math.cos(a) - 0.06], [C.x + r * Math.sin(a) + 0.06, FRONT - 0.03, C.dial_z + r * Math.cos(a) - 0.06], [C.x + r * Math.sin(a) + 0.06, FRONT - 0.03, C.dial_z + r * Math.cos(a) + 0.06], [C.x + r * Math.sin(a) - 0.06, FRONT - 0.03, C.dial_z + r * Math.cos(a) + 0.06]], '#20232b', { bias: -0.1, emitish: 1 }); }
  items.sort((a, b) => b.d - a.d);
  for (const it of items) {
    g.fillStyle = it.o.water ? (night ? '#1d3346' : '#6f9cb4') : (it.o.emitish && night ? it.c : shade(it.c, it.n, it.o));
    g.beginPath(); it.P.forEach((q, i) => i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); g.closePath(); g.fill();
    if (!it.o.water && !it.o.emitish) { g.strokeStyle = night ? 'rgba(0,0,0,.25)' : 'rgba(40,40,50,.16)'; g.lineWidth = 0.6; g.stroke(); }
  }
  // lanterns, and at night their reflections in the canal (a painted reflection, as the plan's baseline)
  for (const l of LANTERNS) {
    const p = proj(l); if (p[2] < 0.3) continue;
    const r = Math.max(2, 140 / p[2]);
    if (night && lightsOn) { const gg = g.createRadialGradient(p[0], p[1], 0, p[0], p[1], r * 5); gg.addColorStop(0, 'rgba(255,180,90,.55)'); gg.addColorStop(1, 'rgba(255,180,90,0)'); g.fillStyle = gg; g.fillRect(p[0] - r * 5, p[1] - r * 5, r * 10, r * 10); }
    g.fillStyle = night && lightsOn ? '#ffb24a' : COL.lantern; g.beginPath(); g.ellipse(p[0], p[1], r * 0.8, r, 0, 0, 7); g.fill();
    if (night && lightsOn && l[1] < L.canal.y1 + 1.5) {
      const m = proj([l[0], l[1], 2 * WATER_Z - l[2]]); if (m[2] > 0.3) {
        const gr = g.createLinearGradient(m[0], m[1] - r * 3, m[0], m[1] + r * 6); gr.addColorStop(0, 'rgba(255,170,80,0)'); gr.addColorStop(0.4, 'rgba(255,170,80,.45)'); gr.addColorStop(1, 'rgba(255,170,80,0)');
        g.fillStyle = gr; g.fillRect(m[0] - r * 0.9, m[1] - r * 3, r * 1.8, r * 9); } }
  }
  // day: a few ripple glints on the water
  if (!night) { g.strokeStyle = 'rgba(255,255,255,.35)'; g.lineWidth = 1;
    for (let i = 0; i < 40; i++) { const x = -20 + (i * 7.3) % 40, y = -11.5 + (i * 2.9) % 5.2, p = proj([x + 0.3 * Math.sin(wall + i), y, WATER_Z]);
      if (p[2] > 0.3) { g.beginPath(); g.moveTo(p[0] - 300 / p[2], p[1]); g.lineTo(p[0] + 300 / p[2], p[1]); g.stroke(); } } }
}

const t0 = cfg.t0 || 0;
const showT = w => cfg.show === 'hour' ? (w % 30) : 999;                         // the hour show loops every 30 s in the mockup
frame(showT(t0), t0);
cv.dataset.ready = '1';
if (cfg.animate !== false) {
  const start = performance.now();
  const loop = now => { const w = t0 + (now - start) / 1000; frame(showT(w), w); requestAnimationFrame(loop); };
  requestAnimationFrame(loop);
}
};
