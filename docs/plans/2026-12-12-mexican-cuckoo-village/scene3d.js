// Marigold Plaza: live 3D grey-box and wireframe mockup renderer, inlined into each page by build_mockups.py, after the
// approach of the Advent plan's scene3d.js. A small painter's-algorithm renderer on a 2D canvas, WF axes (X right,
// Y depth away from the front camera, Z up), metres. The scene is built from LAYOUT (layout.json, inlined by the
// builder), so plan and numbers cannot drift. CFG picks the camera, grey-box or wireframe, and the overlays.
// Flat grey blocks only: no textures, no art. Vertical field of view 60 degrees, as the engine draws every view.
'use strict';
window.mxRender = function (cv, L, CFG) {
const g = cv.getContext('2d');
const W = cv.width, H = cv.height;
const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const norm = a => { const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };
// Version A: the east hillside formula. Version B (layout_island.json): a heightfield from layout_data_island.py,
// sampled bilinearly, with open water at water_z outside it.
const GR = L.ground;
const groundZ = GR ? (x, y) => {
  const u = (x - GR.x0) / GR.step, v = (y - GR.y0) / GR.step;
  if (u < 0 || v < 0 || u >= GR.nx || v >= GR.ny) return L.water_z - 0.6;
  const i = Math.floor(u), j = Math.floor(v), fu = u - i, fv = v - j, Z = GR.z;
  return (Z[j][i] * (1 - fu) + Z[j][i + 1] * fu) * (1 - fv) + (Z[j + 1][i] * (1 - fu) + Z[j + 1][i + 1] * fu) * fv;
} : (x, y) => Math.max(0, (x - L.hill_x0) * L.hill_slope);

// ---- scene ----
const faces = [];
function quad(p, tone, opt) { faces.push(Object.assign({ p, t: tone }, opt || {})); }
function box(cx, cy, z0, w, d, h, rot, tone, opt) {         // rotated about Z by rot degrees
  const a = rot * Math.PI / 180, c = Math.cos(a), s = Math.sin(a);
  const P = (lx, ly, z) => [cx + lx * c - ly * s, cy + lx * s + ly * c, z];
  const x0 = -w / 2, x1 = w / 2, y0 = -d / 2, y1 = d / 2, z1 = z0 + h;
  quad([P(x0, y0, z0), P(x1, y0, z0), P(x1, y0, z1), P(x0, y0, z1)], tone, opt);
  quad([P(x1, y1, z0), P(x0, y1, z0), P(x0, y1, z1), P(x1, y1, z1)], tone, opt);
  quad([P(x0, y1, z0), P(x0, y0, z0), P(x0, y0, z1), P(x0, y1, z1)], tone, opt);
  quad([P(x1, y0, z0), P(x1, y1, z0), P(x1, y1, z1), P(x1, y0, z1)], tone, opt);
  quad([P(x0, y0, z1), P(x1, y0, z1), P(x1, y1, z1), P(x0, y1, z1)], tone, opt);
  return P;
}
function gableRoof(cx, cy, z0, w, d, rh, rot, tone) {      // ridge along the local x axis, eaves 0.3 m
  const a = rot * Math.PI / 180, c = Math.cos(a), s = Math.sin(a), o = 0.3;
  const P = (lx, ly, z) => [cx + lx * c - ly * s, cy + lx * s + ly * c, z];
  const x0 = -w / 2 - o, x1 = w / 2 + o, y0 = -d / 2 - o, y1 = d / 2 + o, zr = z0 + rh;
  quad([P(x0, y0, z0), P(x1, y0, z0), P(x1, 0, zr), P(x0, 0, zr)], tone, { roof: 1 });
  quad([P(x1, y1, z0), P(x0, y1, z0), P(x0, 0, zr), P(x1, 0, zr)], tone, { roof: 1 });
  quad([P(-w / 2, y1 - o, z0), P(-w / 2, y0 + o, z0), P(-w / 2, 0, zr)], tone);
  quad([P(w / 2, y0 + o, z0), P(w / 2, y1 - o, z0), P(w / 2, 0, zr)], tone);
}
function prism(cx, cy, z0, r, h, n, tone, opt) {
  for (let k = 0; k < n; k++) {
    const a0 = 2 * Math.PI * k / n, a1 = 2 * Math.PI * (k + 1) / n;
    const p0 = [cx + r * Math.cos(a0), cy + r * Math.sin(a0)], p1 = [cx + r * Math.cos(a1), cy + r * Math.sin(a1)];
    quad([[p0[0], p0[1], z0], [p1[0], p1[1], z0], [p1[0], p1[1], z0 + h], [p0[0], p0[1], z0 + h]], tone, opt);
    quad([[cx, cy, z0 + h], [p0[0], p0[1], z0 + h], [p1[0], p1[1], z0 + h]], tone, opt);
  }
}
function disc(cx, cy, cz, r, n, tone, opt) {               // a vertical disc facing -Y (the dial)
  const pts = [];
  for (let k = 0; k < n; k++) { const a = 2 * Math.PI * k / n; pts.push([cx + r * Math.cos(a), cy, cz + r * Math.sin(a)]); }
  quad(pts, tone, opt);
}
// ground: tiles so the painter's sort behaves; the hillside follows groundZ
const [fx0, fy0, fx1, fy1] = L.footprint, T = 2;
const inRect = (x, y, r) => x > r[0] && x < r[2] && y > r[1] && y < r[3];
if (GR) {
  // B: the heightfield in 2 x 2 cells (the grid is 1 m; the painter's sort wants few faces), water cells flat at
  // water_z, then the open lake in growing rings out to 150 m, so the held view has a horizon over water
  const TONE_OF = { w: 'water', s: 'shore', q: 'quay', p: 'pave', g: 'ground', h: 'hill' }, K = Math.max(1, Math.round(2 / GR.step));
  for (let j = 0; j < GR.ny; j += K) for (let i = 0; i < GR.nx; i += K) {
    const t = GR.tone[Math.min(GR.ny - 1, j + (K >> 1))][Math.min(GR.nx - 1, i + (K >> 1))];
    const x = GR.x0 + i * GR.step, y = GR.y0 + j * GR.step, s = K * GR.step;
    // water blocks lie flat on the lake; a land block's edge that meets water drops a skirt to it, so the quay reads as
    // a stone wall and a steep shore as a bank, with no gap to the water between them
    const water = t === 'w';
    const zz = (a, b) => water ? L.water_z : Math.max(L.water_z, GR.z[Math.min(j + b, GR.ny)][Math.min(i + a, GR.nx)]);
    quad([[x, y, zz(0, 0)], [x + s, y, zz(K, 0)], [x + s, y + s, zz(K, K)], [x, y + s, zz(0, K)]], TONE_OF[t], { ground: 1 });
    if (!water) {
      const wet = (dj, di) => { const jj = j + (K >> 1) + dj * K, ii = i + (K >> 1) + di * K;
        return jj < 0 || ii < 0 || jj >= GR.ny || ii >= GR.nx || GR.tone[jj][ii] === 'w'; };
      const skirt = (p, q) => quad([[p[0], p[1], p[2]], [q[0], q[1], q[2]], [q[0], q[1], L.water_z], [p[0], p[1], L.water_z]], t === 'q' ? 'stone' : 'shore', { ground: 1 });
      const c00 = [x, y, zz(0, 0)], c10 = [x + s, y, zz(K, 0)], c11 = [x + s, y + s, zz(K, K)], c01 = [x, y + s, zz(0, K)];
      if (wet(-1, 0)) skirt(c00, c10);
      if (wet(1, 0)) skirt(c11, c01);
      if (wet(0, -1)) skirt(c01, c00);
      if (wet(0, 1)) skirt(c10, c11);
    }
  }
  const gx0 = GR.x0, gy0 = GR.y0, gx1 = GR.x0 + GR.nx * GR.step, gy1 = GR.y0 + GR.ny * GR.step;
  for (const [R0, R1, S] of [[0, 30, 10], [30, 150, 30]]) {
    for (let x = gx0 - R1; x < gx1 + R1; x += S) for (let y = gy0 - R1; y < gy1 + R1; y += S) {
      const inner = x >= gx0 - R0 && x + S <= gx1 + R0 && y >= gy0 - R0 && y + S <= gy1 + R0;
      if (!inner) quad([[x, y, L.water_z], [x + S, y, L.water_z], [x + S, y + S, L.water_z], [x, y + S, L.water_z]], 'water', { ground: 1 });
    }
  }
} else for (let x = fx0; x < fx1; x += T) for (let y = fy0; y < fy1; y += T) {
  const cx = x + T / 2, cy = y + T / 2;
  const tone = inRect(cx, cy, L.lake) ? 'water' : inRect(cx, cy, L.plaza) ? 'pave' : cx > L.hill_x0 ? 'hill' : 'ground';
  quad([[x, y, groundZ(x, y)], [x + T, y, groundZ(x + T, y)], [x + T, y + T, groundZ(x + T, y + T)], [x, y + T, groundZ(x, y + T)]], tone, { ground: 1 });
}
// A's island landmark in the lake: a low mound, three small houses of the kit, a landing and its candles
if (L.island) {
  const I = L.island;
  prism(I.x, I.y, -0.05, I.r, I.mound * 0.6, 16, 'ground', { flat: 0 });
  prism(I.x, I.y, I.mound * 0.6 - 0.05, I.r * 0.72, I.mound * 0.4, 12, 'ground');
  const ja = I.jetty.angle * Math.PI / 180, jr = I.r + I.jetty.len / 2;
  box(I.x + jr * Math.cos(ja), I.y + jr * Math.sin(ja), 0.1, I.jetty.len + 0.4, I.jetty.w, 0.15, I.jetty.angle, 'timber');
}
// clock house, portal, cupolas, dial, day-night aperture, hatch, the hour animal stand-in
const C = L.clock, cx0 = C.x - C.w / 2;
box(C.x, C.face_y + C.d / 2, 0, C.w, C.d, C.h, 0, 'clock');
gableRoof(C.x, C.face_y + C.d / 2, C.h, C.w, C.d, 2.4, 0, 'roof');
for (const sx of [-5.4, 5.4]) { box(sx, C.face_y + 1.0, C.h, 1.8, 1.8, 2.2, 0, 'plaster'); prism(sx, C.face_y + 1.0, C.h + 2.2, 1.05, 0.8, 8, 'roof'); }
const pd = C.face_y - C.portal_y0;
box(C.x, C.portal_y0 + pd / 2, C.portal_h - 0.4, C.w - 0.6, pd, 0.4, 0, 'roof');               // portal roof slab
for (const px of [-6.2, -3.9, -1.3, 1.3, 3.9, 6.2]) box(px, C.portal_y0 + 0.3, 0, 0.5, 0.5, C.portal_h - 0.4, 0, 'stone');
disc(C.x, C.face_y - 0.06, C.dial_z, C.dial_r + 0.12, 32, 'gold', { dial: 1 });
disc(C.x, C.face_y - 0.1, C.dial_z, C.dial_r, 32, 'dial', { dial: 1 });
const hand = (len, wid, ang, tone) => {                     // a hand as a thin quad from the centre, ang from 12 o'clock
  const a = ang * Math.PI / 180, ux = Math.sin(a), uz = Math.cos(a), y = C.face_y - 0.16;
  const px = -uz * wid / 2, pz = ux * wid / 2;
  quad([[C.x + px, y, C.dial_z + pz], [C.x - px, y, C.dial_z - pz], [C.x - px + ux * len, y, C.dial_z - pz + uz * len], [C.x + px + ux * len, y, C.dial_z + pz + uz * len]], tone, { dial: 1 });
};
const hh = CFG.time ? CFG.time[0] : 10, mm = CFG.time ? CFG.time[1] : 8;
hand(C.dial_r * 0.55, 0.16, ((hh % 12) + mm / 60) * 30, 'hand');
hand(C.dial_r * 0.82, 0.1, mm * 6, 'hand');
disc(L.daynight.x, C.face_y - 0.13, L.daynight.z, L.daynight.r, 16, 'aperture', { dial: 1 });
const Hh = L.hatch;
box(Hh.x, C.face_y - 0.05, Hh.z - Hh.h / 2, Hh.w, 0.1, Hh.h, 0, 'hatch');
if (CFG.animal === 'hummingbird') {                         // stand-in: body, head, bill, two wings
  box(Hh.x, C.face_y - 0.55, Hh.z - 0.2, 0.32, 0.5, 0.28, 0, 'animal');
  box(Hh.x, C.face_y - 0.85, Hh.z, 0.24, 0.24, 0.24, 0, 'animal');
  box(Hh.x, C.face_y - 1.2, Hh.z + 0.08, 0.05, 0.5, 0.05, 0, 'hand');
  box(Hh.x - 0.45, C.face_y - 0.55, Hh.z + 0.05, 0.6, 0.25, 0.04, -20, 'animal');
  box(Hh.x + 0.45, C.face_y - 0.55, Hh.z + 0.05, 0.6, 0.25, 0.04, 20, 'animal');
} else {                                                    // the Xolo stand-in: head, snout, two ears
  box(Hh.x, C.face_y - 0.45, Hh.z - 0.45, 0.6, 0.7, 0.55, 0, 'animal');
  box(Hh.x, C.face_y - 0.95, Hh.z - 0.35, 0.3, 0.35, 0.25, 0, 'animal');
  box(Hh.x - 0.2, C.face_y - 0.45, Hh.z + 0.1, 0.12, 0.12, 0.4, 0, 'animal');
  box(Hh.x + 0.2, C.face_y - 0.45, Hh.z + 0.1, 0.12, 0.12, 0.4, 0, 'animal');
}
// bays and performer stand-ins (1.5x figures: about 2.6 m), the marks
for (const b of L.bays) {
  box(b.x, b.y + 0.55, 0, b.w, 0.1, b.h, 0, 'bay');
  box(b.x, b.y - 0.1, 0, 0.55, 0.4, 1.95, 0, 'figure');
  box(b.x, b.y - 0.1, 1.95, 0.42, 0.42, 0.42, 0, 'bone');
  if (b.who === 'catrina dancer') prism(b.x, b.y - 0.1, 0, 0.8, 1.2, 10, 'figure'); else box(b.x, b.y - 0.1, 2.37, 1.1, 1.1, 0.08, 0, 'figure');
}
for (const m of L.marks) prism(m[0], m[1], 0, 0.35, 0.03, 10, 'mark', { flat: 1 });
// houses at the count asked for (default: every site = maximum), each with a gable roof; portals' piers and roofs
const nHouses = CFG.houses == null ? L.houses.length : CFG.houses;
L.houses.slice(0, nHouses).forEach(([hx, hy, w, d, h, rot, kind], k) => {
  // A: the house from just under the ground at its centre. B (on the island's slopes): a plinth down to the lowest
  // corner, the house's own floor at the ground at its centre (layout_data_island.py, house_base and house_low)
  const z0 = L.house_low ? L.house_low[k] - 0.3 : groundZ(hx, hy) - 0.3;
  const top = (L.house_base ? L.house_base[k] : groundZ(hx, hy)) + h;
  box(hx, hy, z0, w, d, top - z0, rot, kind === 'tienda' ? 'plaster2' : 'plaster');
  gableRoof(hx, hy, top, w, d, Math.min(1.6, d * 0.45), rot, 'roof');
});
for (const [hx, hy, w, d, h, rot, kind] of L.island_houses || []) {
  const z0 = L.island.mound - 0.4;
  box(hx, hy, z0, w, d, h + 0.4, rot, 'plaster');
  gableRoof(hx, hy, z0 + h + 0.4, w, d, Math.min(1.6, d * 0.45), rot, 'roof');
}
for (const q of L.portals) {
  for (let y = q.y0 + 0.4; y < q.y1; y += 2.0) box(q.x, y, 0, 0.45, 0.45, 3.0, 0, 'stone');
  box(q.x + (q.side === 'west' ? -1.0 : 1.0), (q.y0 + q.y1) / 2, 3.0, 2.4, q.y1 - q.y0, 0.3, 0, 'roof');
}
// fountain, ofrendas, stair, lookout, dock, effects at their fullest (marigold mounds, candles, papel picado strings)
const F = L.fountain;
prism(F.x, F.y, 0, F.r, 0.6, 12, 'stone'); prism(F.x, F.y, 0, 0.25, 1.6, 6, 'stone'); prism(F.x, F.y, 1.6, 0.8, 0.15, 10, 'stone');
for (const o of L.ofrendas) { box(o[0], o[1], 0, 2.2, 1.2, 0.8, 0, 'ofrenda'); box(o[0], o[1] + 0.3, 0.8, 1.6, 0.6, 0.5, 0, 'ofrenda'); }
// stairs: A has one (L.stair), B two (L.stairs, [name, points]); steps follow the ground, turned along each flight
const stairs = L.stairs ? L.stairs.map(s => s[1]) : [L.stair];
for (const st of stairs) for (let k = 0; k + 1 < st.length; k++) {
  const [ax, ay] = st[k], [bx, by] = st[k + 1], len = Math.hypot(bx - ax, by - ay), n = Math.max(3, Math.round(len / 0.9));
  const rot = Math.atan2(by - ay, bx - ax) * 180 / Math.PI;
  for (let j = 0; j < n; j++) {
    const u = (j + 0.5) / n, x = ax + (bx - ax) * u, y = ay + (by - ay) * u;
    if (L.stairs) box(x, y, groundZ(x, y) - 0.2, len / n + 0.05, 1.8, 0.25, rot, 'stone');
    else if (j < 5) { const v = (j + 0.5) / 5, xa = ax + (bx - ax) * v, ya = ay + (by - ay) * v; box(xa, ya, groundZ(xa, ya) - 0.2, 1.8, len / 5 + 0.05, 0.25, 0, 'stone'); }   // A, as first drawn
  }
}
// B's lanes: earth paths a little over the ground, so the plan's stepped lanes read in the grey-box
for (const [, pts] of L.lanes || []) for (let k = 0; k + 1 < pts.length; k++) {
  const [ax, ay] = pts[k], [bx, by] = pts[k + 1], len = Math.hypot(bx - ax, by - ay), n = Math.max(2, Math.round(len / 1.2));
  const rot = Math.atan2(by - ay, bx - ax) * 180 / Math.PI;
  for (let j = 0; j < n; j++) { const u = (j + 0.5) / n, x = ax + (bx - ax) * u, y = ay + (by - ay) * u; box(x, y, groundZ(x, y) - 0.1, len / n + 0.05, 1.6, 0.16, rot, 'lane'); }
}
for (const M of L.miradors || [L.mirador]) {
  const mz = groundZ(M.x, M.y);
  if (L.miradors) prism(M.x, M.y, mz - 0.6, M.r, 1.1, 8, 'stone'); else prism(M.x, M.y, mz, M.r, 0.5, 8, 'stone');
  for (let k = 0; k < 6; k++) { const a = k * Math.PI / 3; box(M.x + 1.3 * Math.cos(a), M.y + 1.3 * Math.sin(a), mz + 0.5, 0.2, 0.2, 2.6, 0, 'stone'); }
  prism(M.x, M.y, mz + 3.1, M.r + 0.2, 0.2, 8, 'roof'); prism(M.x, M.y, mz + 3.3, 0.9, 0.7, 8, 'roof');
}
if (L.docks) for (const [, x0, y0, x1, y1] of L.docks) box((x0 + x1) / 2, (y0 + y1) / 2, L.dock_z - 0.15, x1 - x0, y1 - y0, 0.15, 0, 'timber');
else box(L.dock.x, (L.dock.y0 + L.dock.y1) / 2, 0.15, L.dock.w, L.dock.y1 - L.dock.y0, 0.15, 0, 'timber');
// canoes, the same kit piece in both versions: a hull, low, on the water
const wz = L.water_z != null ? L.water_z : 0;
for (const [bx, by, hd] of L.boats || []) {
  box(bx, by, wz - 0.05, L.canoe.l, L.canoe.w, 0.3, hd, 'timber');
  box(bx, by, wz + 0.2, L.canoe.l * 0.8, L.canoe.w * 0.7, 0.05, hd, 'hatch');
}
if (CFG.effects !== false) {
  const mounds = [[-11.6, -6.6], [-9.0, -6.6], [8.4, -6.6], [13.0, -7.2], [-6.4, 3.6], [6.4, 3.6], [-12.0, 2.6], [12.0, 3.0]];
  for (const [x, y] of mounds) prism(x, y, 0, 0.7, 0.5, 8, 'marigold');
  for (const st of stairs) for (const [x, y] of st) { prism(x - 1.0, y, groundZ(x, y), 0.08, 0.35, 5, 'candle'); prism(x + 1.0, y, groundZ(x, y), 0.08, 0.35, 5, 'candle'); }
  for (const [x, y] of L.island_candles || []) {
    const I = L.island, dd = Math.hypot(x - I.x, y - I.y);
    prism(x, y, (dd < I.r * 0.72 ? I.mound : dd < I.r ? I.mound * 0.6 : 0.25) - 0.05, 0.07, 0.3, 5, 'candle');
  }
  // papel picado: over the square the strings run front to back along its sides, so none crosses the strip between the
  // front camera and the dial, arches and loop (D3); one string hangs along the portal roof edge, under the dial; others
  // cross the market street and the back lane. The 2-D elevation shows the same portal-edge string.
  // one string per actor; at maximum settings the all-year strings show (the Independence pennants replace the outer
  // pair only in their date window). Flags hang from the sagging cord, a pennant as a triangle.
  for (const [name, a, b, sag, kind, set] of L.papel_picado) {
    if (set === 'independence') continue;
    const n = L.flag_counts[name], [fw, fh] = L.flag_size[kind];
    const len = Math.hypot(b[0] - a[0], b[1] - a[1]);
    const P = (u, drop) => [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u - sag * 4 * u * (1 - u) - drop];
    for (let k = 0; k < n; k++) {
      const um = (k + 0.5) / n, half = fw / 2 / len, u0 = um - half, u1 = um + half;
      if (kind === 'pennant') quad([P(u0, 0), P(u1, 0), P(um, fh)], 'paper' + (k % 4), { both: 1 });
      else quad([P(u0, 0), P(u1, 0), P(u1, fh), P(u0, fh)], 'paper' + (k % 4), { both: 1 });
    }
  }
}

// ---- camera ----
const eye = CFG.eye, look = CFG.look;
const fwd = norm(sub(look, eye)), right = norm(cross(fwd, [0, 0, 1])), up = cross(right, fwd);
const f = (H / 2) / Math.tan(30 * Math.PI / 180), NEAR = 0.3;
const toCam = p => { const v = sub(p, eye); return [dot(v, right), dot(v, up), dot(v, fwd)]; };
function clipNear(ps) {
  const out = [];
  for (let i = 0; i < ps.length; i++) {
    const a = ps[i], b = ps[(i + 1) % ps.length], ai = a[2] >= NEAR, bi = b[2] >= NEAR;
    if (ai) out.push(a);
    if (ai !== bi) { const u = (NEAR - a[2]) / (b[2] - a[2]); out.push([a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, NEAR]); }
  }
  return out;
}
const proj = c => [W / 2 + f * c[0] / c[2], H / 2 - f * c[1] / c[2]];
const TONE = {
  ground: [196, 188, 172], hill: [176, 172, 150], pave: [214, 206, 192], water: [150, 178, 196], clock: [178, 170, 162],
  roof: [150, 136, 128], plaster: [205, 200, 192], plaster2: [192, 186, 178], stone: [170, 166, 160], dial: [246, 242, 228],
  gold: [214, 182, 96], hand: [40, 36, 44], aperture: [120, 160, 200], hatch: [130, 110, 92], animal: [96, 92, 104],
  bay: [92, 82, 80], figure: [60, 58, 66], bone: [240, 234, 220], mark: [192, 57, 43], ofrenda: [224, 160, 72],
  timber: [140, 112, 84], marigold: [236, 150, 40], candle: [250, 236, 190], paper0: [194, 51, 122], paper1: [242, 154, 29],
  paper2: [58, 160, 200], paper3: [138, 79, 200], shore: [184, 176, 150], quay: [186, 180, 170], lane: [176, 150, 118],
};
const LIGHT = norm([-0.45, -0.6, 0.75]);
const drawn = [];
for (const fc of faces) {
  const cam = fc.p.map(toCam), c = clipNear(cam);
  if (c.length < 3) continue;
  // the dial's parts sit 6 to 16 cm proud of the façade: a small bias keeps the painter's sort from hiding them behind
  // the wall's own (larger) face when the view is oblique
  const depth = c.reduce((s, v) => s + v[2], 0) / c.length - (fc.dial ? 0.8 : 0);
  const n = norm(cross(sub(fc.p[1], fc.p[0]), sub(fc.p[2], fc.p[0])));
  const toEye = sub(eye, fc.p[0]);
  if (!fc.both && !fc.ground && dot(n, toEye) < 0 && CFG.mode !== 'wire') continue;       // back face
  drawn.push({ s: c.map(proj), depth, n, fc });
}
drawn.sort((a, b) => b.depth - a.depth);
g.fillStyle = CFG.mode === 'wire' ? '#0e1420' : '#dfe4ea'; g.fillRect(0, 0, W, H);
if (CFG.mode !== 'wire') { const gr = g.createLinearGradient(0, 0, 0, H * 0.6); gr.addColorStop(0, '#c9d3dd'); gr.addColorStop(1, '#eceff2'); g.fillStyle = gr; g.fillRect(0, 0, W, H); }
for (const d of drawn) {
  g.beginPath(); d.s.forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])); g.closePath();
  if (CFG.mode === 'wire') {
    const k = Math.max(0.25, Math.min(1, 14 / d.depth));
    const hot = d.fc.dial ? '255,214,120' : d.fc.t === 'figure' || d.fc.t === 'bone' || d.fc.t === 'animal' ? '255,120,160' : d.fc.ground ? '90,140,190' : '150,220,255';
    g.strokeStyle = `rgba(${hot},${k.toFixed(2)})`; g.lineWidth = d.fc.ground ? 0.5 : 0.9; g.stroke();
  } else {
    const base = TONE[d.fc.t] || [200, 200, 200];
    const lam = d.fc.flat || d.fc.dial ? 1 : 0.62 + 0.38 * Math.abs(dot(d.n, LIGHT));
    const fog = Math.min(0.35, Math.max(0, (d.depth - 25) / 120));
    const col = base.map(v => Math.round(v * lam * (1 - fog) + 225 * fog));
    g.fillStyle = `rgb(${col.join(',')})`; g.fill();
    g.strokeStyle = 'rgba(40,40,50,0.22)'; g.lineWidth = 0.6; g.stroke();
  }
}
// overlays: the 10 % dial check, the camera's name and position
const dialTop = toCam([C.x, C.face_y, C.dial_z + C.dial_r]), dialBot = toCam([C.x, C.face_y, C.dial_z - C.dial_r]);
if (CFG.dialCheck && dialTop[2] > NEAR && dialBot[2] > NEAR) {
  const a = proj(dialTop), b = proj(dialBot), frac = Math.abs(b[1] - a[1]) / H;
  const x = Math.max(a[0], b[0]) + C.dial_r * f / dialTop[2] + 18;
  g.strokeStyle = '#c0392b'; g.lineWidth = 2; g.beginPath(); g.moveTo(x, a[1]); g.lineTo(x, b[1]); g.stroke();
  g.fillStyle = '#c0392b'; g.font = '600 18px system-ui,sans-serif'; g.fillText(`dial ${(frac * 100).toFixed(1)} % of frame height`, x + 10, (a[1] + b[1]) / 2 + 6);
}
g.fillStyle = CFG.mode === 'wire' ? '#cfe6ff' : '#2b2530';
g.font = '600 24px system-ui,sans-serif'; g.fillText(CFG.title, 28, 40);
g.font = '15px system-ui,sans-serif';
(CFG.notes || []).forEach((t, i) => g.fillText(t, 28, 66 + i * 20));
g.fillText(`eye (${eye.map(v => v.toFixed(1)).join(', ')})  look (${look.map(v => v.toFixed(1)).join(', ')})  60° vertical field of view  ·  ${drawn.length} faces drawn  ·  ${nHouses} houses`, 28, H - 18);
document.body.dataset.ready = '1';
};
