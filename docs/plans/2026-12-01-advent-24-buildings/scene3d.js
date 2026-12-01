// Advent 24 Buildings: live 3D mockup renderer (inlined into each mockup page by build_mockups.py).
// A tiny flat-shaded painter's-algorithm renderer on a 2D canvas: WF axes (X right, Y depth away from
// the camera, Z up), metres. The set, the camera moves and the door swing follow the plan; the art is
// placeholder colour, not Codex's maps. CFG (passed by the page) picks the date, the show and the frame.
'use strict';
window.adventRender = function (cv, CFG) {
const g = cv.getContext('2d');
const W = cv.width, H = cv.height;

// ── vector helpers ──
const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const mul = (a, s) => [a[0] * s, a[1] * s, a[2] * s];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const norm = a => { const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };
const lerp = (a, b, u) => a.map((v, i) => v + (b[i] - v) * u);
const sm = u => { u = Math.max(0, Math.min(1, u)); return u * u * (3 - 2 * u); };
const hex = c => [parseInt(c.slice(1, 3), 16), parseInt(c.slice(3, 5), 16), parseInt(c.slice(5, 7), 16)];

// ── scene: static faces + dynamic parts ──
let faces = [];
const SNOW = '#f2f5fa', LIT = '#ffcf6e', DARK = '#46507a';
function quad(pts, col, opt) { faces.push(Object.assign({ p: pts, c: col }, opt || {})); }
function box(cx, cy, z0, w, d, h, col, opt) {
  const x0 = cx - w / 2, x1 = cx + w / 2, y0 = cy - d / 2, y1 = cy + d / 2, z1 = z0 + h;
  quad([[x0, y0, z0], [x1, y0, z0], [x1, y0, z1], [x0, y0, z1]], col, opt);      // front (-Y)
  quad([[x0, y1, z0], [x1, y1, z0], [x1, y1, z1], [x0, y1, z1]], col, opt);      // back
  quad([[x0, y0, z0], [x0, y1, z0], [x0, y1, z1], [x0, y0, z1]], col, opt);      // left
  quad([[x1, y0, z0], [x1, y1, z0], [x1, y1, z1], [x1, y0, z1]], col, opt);      // right
  quad([[x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]], col, opt);      // top
}
function gable(cx, cy, z0, w, d, rh, col, alongY) {  // ridge along X (default) or Y, with eaves
  const o = 0.4;
  if (!alongY) {
    const x0 = cx - w / 2 - o, x1 = cx + w / 2 + o, y0 = cy - d / 2 - o, y1 = cy + d / 2 + o, zr = z0 + rh;
    quad([[x0, y0, z0], [x1, y0, z0], [x1, cy, zr], [x0, cy, zr]], col, { roof: 1 });
    quad([[x0, y1, z0], [x1, y1, z0], [x1, cy, zr], [x0, cy, zr]], col, { roof: 1 });
    quad([[cx - w / 2, cy - d / 2, z0], [cx - w / 2, cy + d / 2, z0], [cx - w / 2, cy, zr]], col);
    quad([[cx + w / 2, cy - d / 2, z0], [cx + w / 2, cy + d / 2, z0], [cx + w / 2, cy, zr]], col);
  } else {
    const x0 = cx - w / 2 - o, x1 = cx + w / 2 + o, y0 = cy - d / 2 - o, y1 = cy + d / 2 + o, zr = z0 + rh;
    quad([[x0, y0, z0], [x0, y1, z0], [cx, y1, zr], [cx, y0, zr]], col, { roof: 1 });
    quad([[x1, y0, z0], [x1, y1, z0], [cx, y1, zr], [cx, y0, zr]], col, { roof: 1 });
    quad([[cx - w / 2, cy - d / 2, z0], [cx + w / 2, cy - d / 2, z0], [cx, cy - d / 2, zr]], col, { pediment: 1 });
    quad([[cx - w / 2, cy + d / 2, z0], [cx + w / 2, cy + d / 2, z0], [cx, cy + d / 2, zr]], col);
  }
}
function lathe(cx, cy, z0, prof, col, n, cols) {  // prof: [[r, z], ...] bottom to top
  n = n || 12;
  for (let k = 0; k < prof.length - 1; k++) {
    const [r0, h0] = prof[k], [r1, h1] = prof[k + 1];
    for (let i = 0; i < n; i++) {
      const off = n === 4 ? Math.PI / 4 : 0, a0 = off + i / n * 2 * Math.PI, a1 = off + (i + 1) / n * 2 * Math.PI;
      const p = [[cx + r0 * Math.cos(a0), cy + r0 * Math.sin(a0), z0 + h0], [cx + r0 * Math.cos(a1), cy + r0 * Math.sin(a1), z0 + h0]];
      if (r1 > 1e-3) p.push([cx + r1 * Math.cos(a1), cy + r1 * Math.sin(a1), z0 + h1], [cx + r1 * Math.cos(a0), cy + r1 * Math.sin(a0), z0 + h1]);
      else p.push([cx, cy, z0 + h1]);
      quad(p, cols ? cols[k % cols.length] : col, { roof: h1 > h0 && r1 < r0 ? 1 : 0 });
    }
  }
}
const dome = (r, h, z, k) => { const p = []; for (let i = 0; i <= (k || 4); i++) { const a = i / (k || 4) * Math.PI / 2; p.push([r * Math.cos(a), z + h * Math.sin(a)]); } return p; };
function windows(cx, y, z0, w, cols, rows, gz, lit, seed, bw, bh) {
  let s = seed * 9301 + 49297;
  const rnd = () => (s = (s * 9301 + 49297) % 233280) / 233280;
  bw = bw || 0.7; bh = bh || 1.0;
  for (let j = 0; j < rows; j++) for (let i = 0; i < cols; i++) {
    const x = cx - w / 2 + (i + 0.5) * w / cols, z = z0 + j * gz;
    quad([[x - bw / 2, y - 0.03, z], [x + bw / 2, y - 0.03, z], [x + bw / 2, y - 0.03, z + bh], [x - bw / 2, y - 0.03, z + bh]], DARK, { win: 1, lit: rnd() < 0.85, door: seed });
  }
}

// door layout: back terrace 1-8, middle 9-16, front 17-24
const ROWS = [{ y: 26, z: 12 }, { y: 13, z: 6 }, { y: 0, z: 0 }];
const COLW = 10.4;
const DOORS = [];
function at(n) { const r = Math.floor((n - 1) / 8), c = (n - 1) % 8; return { x: (c - 3.5) * COLW, y: ROWS[r].y, z: ROWS[r].z, r }; }

const B = [
  ['chalet', '#7a4e2d'], ['baroque', '#efe3c4'], ['dutch', '#9b3b32'], ['haussmann', '#e7e4dc'],
  ['tower', '#9c958b'], ['onion', '#e6cf9a'], ['tudor', '#f1ebdf'], ['temple', '#efe8d6'],
  ['keep', '#8f887e'], ['patisserie', '#f2b7c9'], ['bookshop', '#3f6b45'], ['station', '#5d6470'],
  ['gothic', '#ece9e3'], ['pagoda', '#b3302a'], ['observatory', '#b9b2a6'], ['watermill', '#8d8172'],
  ['glasshouse', '#a9d4a6'], ['cottage', '#f1ebdf'], ['library', '#ded6c3'], ['windmill', '#c9bba3'],
  ['theatre', '#a3262b'], ['persian', '#5fb3c4'], ['lighthouse', '#f2f2f2'], ['lodge', '#6b4428'],
];
const MOVERS = [];  // animated parts rebuilt per frame: windmill sails, waterwheel, beam, observatory scope

function building(n) {
  const { x, y, z } = at(n), [kind, col] = B[n - 1];
  let w = 6.5, d = 5, h = 6, ph = 3.2;  // body size, plaque height above ground
  const front = () => y - d / 2;
  switch (kind) {
    case 'chalet': w = 6.5; h = 5; box(x, y, z, w, d, h, col); gable(x, y, z + h, w, d, 3.6, '#4a3426'); box(x + 1.8, y + 0.8, z + h, 0.8, 0.8, 3.6, '#7c3b2b'); windows(x, front(), z + 1, w, 3, 2, 2.1, 1, n); ph = 2.6; break;
    case 'baroque': w = 8.4; h = 6; box(x, y, z, w, d, h, col); lathe(x, y, z + h, [[2, 0], [2, 1.1]], col); lathe(x, y, z + h + 1.1, dome(2.1, 2.2, 0), '#3f8a7a'); lathe(x, y, z + h + 3.3, [[0.4, 0], [0.4, 0.8], [0, 1.6]], '#3f8a7a', 8); windows(x, front(), z + 1, w, 4, 2, 2.3, 1, n); ph = 3.4; break;
    case 'dutch': w = 5.4; h = 9; box(x, y, z, w, d, h, col); [4.2, 3, 1.8].forEach((ww, i) => box(x, y, z + h + i * 1.1, ww, d, 1.1, col)); windows(x, front(), z + 1, w, 3, 3, 2.6, 1, n); ph = 4.6; break;
    case 'haussmann': w = 7.6; h = 8; box(x, y, z, w, d, h, col); lathe(x, y, z + h, [[4.6, 0], [3.4, 2.2], [0, 2.3]], '#59606e', 4); windows(x, front(), z + 1, w, 4, 3, 2.3, 1, n); ph = 4.2; break;
    case 'tower': w = 5; h = 10; lathe(x, y, z, [[2.5, 0], [2.5, h]], col, 14); lathe(x, y, z + h, [[3, 0], [0, 4.6]], '#4c5260', 14); windows(x, y - 2.55, z + 1.5, 1.4, 1, 3, 2.8, 1, n); d = 5; ph = 5.4; break;
    case 'onion': w = 7.6; h = 5; box(x, y, z, w, d, h, col); lathe(x, y, z + h, [[1.8, 0], [2.4, 1.2], [1.9, 2.6], [0.6, 3.6], [0, 4.6]], '#d9a93a', 12); windows(x, front(), z + 1, w, 4, 2, 2, 1, n); ph = 2.7; break;
    case 'tudor': w = 6.6; h = 6; box(x, y, z, w, d, h, col); gable(x, y, z + h, w, d, 3.2, '#4a3426');
      for (let k = 0; k < 5; k++) quad([[x - w / 2 + k * w / 4 - 0.12, front() - 0.02, z], [x - w / 2 + k * w / 4 + 0.12, front() - 0.02, z], [x - w / 2 + k * w / 4 + 0.12, front() - 0.02, z + h], [x - w / 2 + k * w / 4 - 0.12, front() - 0.02, z + h]], '#5a3a22');
      windows(x, front() - 0.02, z + 1, w, 3, 2, 2.6, 1, n); ph = 3.1; break;
    case 'temple': case 'library': {
      w = kind === 'temple' ? 8 : 9; d = 6; h = kind === 'temple' ? 4.6 : 5.4;
      box(x, y, z, w + 0.8, d + 0.8, 0.6, '#cfc6b0'); box(x, y + 1, z + 0.6, w - 1.2, d - 2.4, h - 0.6, '#8a7f6c');
      for (let k = 0; k < 6; k++) lathe(x - w / 2 + 0.5 + k * (w - 1) / 5, y - d / 2 + 0.5, z + 0.6, [[0.35, 0], [0.35, h - 0.6]], col, 8);
      box(x, y, z + h, w + 0.4, d + 0.4, 0.5, col); gable(x, y, z + h + 0.5, w, d, 1.8, col, true);
      ph = h + 1.15; DOORS[n] = { x, y: y - d / 2 - 0.25, z: z + ph, r: 0.8 }; return; }
    case 'keep': w = 5.6; d = 5.6; h = 10; box(x, y, z, w, d, h, col);
      for (let k = 0; k < 4; k++) { box(x - w / 2 + 0.35 + k * (w - 0.7) / 3, front() + 0.35, z + h, 0.7, 0.7, 0.9, col); box(x - w / 2 + 0.35 + k * (w - 0.7) / 3, y + d / 2 - 0.35, z + h, 0.7, 0.7, 0.9, col); }
      quad([[x - 1.1, front() - 0.03, z + 2], [x + 1.1, front() - 0.03, z + 2], [x + 1.1, front() - 0.03, z + 7], [x - 1.1, front() - 0.03, z + 7]], '#9b1d22'); ph = 8.2; break;
    case 'patisserie': w = 7; h = 6; box(x, y, z, w, d, h, col); lathe(x, front() + 0.1, z + h, dome(3.5, 2.6, 0, 3), col, 10);
      for (let k = 0; k < 8; k++) quad([[x - w / 2 + k * w / 8, front(), z + 2.4], [x - w / 2 + (k + 1) * w / 8, front(), z + 2.4], [x - w / 2 + (k + 1) * w / 8, front() - 1.2, z + 1.8], [x - w / 2 + k * w / 8, front() - 1.2, z + 1.8]], k % 2 ? '#e45574' : '#ffffff');
      windows(x, front(), z + 3, w, 4, 1, 0, 1, n); ph = 4.4; break;
    case 'bookshop': w = 7; h = 6.4; box(x, y, z, w, d, h, col); gable(x, y, z + h, w, d, 3, '#4a3426'); box(x + 2, y, z + h, 0.8, 0.8, 3, '#7c3b2b'); windows(x, front(), z + 1, w, 3, 2, 2.6, 1, n); ph = 3.4; break;
    case 'station': w = 10; d = 6; h = 4; box(x, y, z, w, d, h, col);
      for (let i = 0; i < 10; i++) { const a0 = i / 10 * Math.PI, a1 = (i + 1) / 10 * Math.PI, r = w / 2 - 0.3;
        quad([[x + r * Math.cos(a0), y - d / 2, z + h + 2.6 * Math.sin(a0)], [x + r * Math.cos(a1), y - d / 2, z + h + 2.6 * Math.sin(a1)], [x + r * Math.cos(a1), y + d / 2, z + h + 2.6 * Math.sin(a1)], [x + r * Math.cos(a0), y + d / 2, z + h + 2.6 * Math.sin(a0)]], '#9fb3c8', { roof: 1, glass: 1 }); }
      box(x, y - d / 2 + 0.6, z + h + 2.4, 1.6, 1.2, 2.4, col); quad(circle(x, y - d / 2 - 0.02, z + h + 3.7, 0.8, 14), '#f3efe2');
      windows(x, front(), z + 0.6, w, 6, 1, 0, 1, n, 0.9, 1.4); ph = 2.6; break;
    case 'gothic': w = 6.4; d = 6; h = 7; box(x, y, z, w, d, h, col); gable(x, y, z + h, w, d, 3.4, '#8e8a84', true);
      [-1, 1].forEach(s => { box(x + s * (w / 2 - 0.5), front() + 0.5, z, 1.1, 1.1, h + 3, col); lathe(x + s * (w / 2 - 0.5), front() + 0.5, z + h + 3, [[0.8, 0], [0, 4.5]], col, 6); });
      quad(circle(x, front() - 0.03, z + h - 1.3, 1, 12), '#c94f8a'); windows(x, front(), z + 1, w - 2, 3, 1, 0, 1, n, 0.6, 2.4); ph = 4.2; break;
    case 'pagoda': w = 6; box(x, y, z, 6, 5, 3.4, '#7e1f1b');
      [[3.4, 7.2], [5.8, 5.8], [8, 4.4]].forEach(([zz, ww], i) => { lathe(x, y, z + zz, [[ww / 1.4, 0], [ww / 2.4, 1.2]], '#2f3a2c', 4); if (i < 2) box(x, y, z + zz + 1.2, ww * 0.42, ww * 0.36, 1.6, col); });
      lathe(x, y, z + 9.8, [[0.2, 0], [0, 1.6]], '#d9a93a', 6); windows(x, front() - 0.03, z + 0.5, 5, 3, 1, 0, 1, n, 0.7, 0.8); ph = 2.1; break;
    case 'observatory': w = 6; h = 5; lathe(x, y, z, [[3, 0], [3, h]], col, 14); lathe(x, y, z + h, dome(3.05, 3, 0), '#aab3c2', 14); MOVERS.push({ kind: 'scope', x, y, z: z + h + 1.5 }); ph = 3; d = 6; break;
    case 'watermill': w = 6.6; h = 5; box(x, y, z, w, d, h, col); gable(x, y, z + h, w, d, 2.8, '#4a3426'); MOVERS.push({ kind: 'wheel', x: x + w / 2 + 0.4, y, z: z + 2.4 }); windows(x, front(), z + 1, w, 3, 2, 2, 1, n); ph = 2.6; break;
    case 'glasshouse': w = 9; d = 6; h = 4; box(x, y, z, w, d, h, col, { glass: 1 });
      for (let i = 0; i < 10; i++) { const a0 = i / 10 * Math.PI, a1 = (i + 1) / 10 * Math.PI;
        quad([[x - w / 2, y + (d / 2) * Math.cos(a0), z + h + 2.4 * Math.sin(a0)], [x + w / 2, y + (d / 2) * Math.cos(a0), z + h + 2.4 * Math.sin(a0)], [x + w / 2, y + (d / 2) * Math.cos(a1), z + h + 2.4 * Math.sin(a1)], [x - w / 2, y + (d / 2) * Math.cos(a1), z + h + 2.4 * Math.sin(a1)]], '#c9e8c2', { roof: 1, glass: 1 }); }
      ph = 2.4; break;
    case 'cottage': w = 6.2; h = 4.6; box(x, y, z, w, d, h, col); gable(x, y, z + h, w, d, 3, '#4a3426'); box(x - 1.8, y + 0.6, z + h, 0.8, 0.8, 3.2, '#7c3b2b');
      for (let k = 0; k < 4; k++) quad([[x - w / 2 + k * w / 3 - 0.12, front() - 0.02, z], [x - w / 2 + k * w / 3 + 0.12, front() - 0.02, z], [x - w / 2 + k * w / 3 + 0.12, front() - 0.02, z + h], [x - w / 2 + k * w / 3 - 0.12, front() - 0.02, z + h]], '#5a3a22');
      windows(x, front() - 0.02, z + 1, w, 3, 1, 0, 1, n); ph = 2.6; break;
    case 'windmill': w = 4.4; h = 7.5; lathe(x, y, z, [[2.4, 0], [1.6, h]], col, 12); lathe(x, y, z + h, [[1.9, 0], [0, 1.8]], '#5a4636', 12); MOVERS.push({ kind: 'sails', x, y: y - 2.1, z: z + h - 0.3 }); ph = 1.5; d = 4.4; break;
    case 'theatre': w = 9; d = 6; h = 6.8; box(x, y, z, w, d, h, col); quad([[x - w / 2, front() - 0.03, z + h - 1], [x + w / 2, front() - 0.03, z + h - 1], [x + w / 2, front() - 0.03, z + h], [x - w / 2, front() - 0.03, z + h]], '#d6b052');
      lathe(x, y, z + h, dome(4.6, 2.2, 0, 3), '#d6b052', 4); windows(x, front(), z + 1, w, 3, 1, 0, 1, n, 1.4, 2.6); ph = 4.8; break;
    case 'persian': w = 7.6; h = 5; box(x, y, z, w, d, h, col); lathe(x, y, z + h, dome(2.8, 3.4, 0, 5), '#2f6fb8', 14);
      [-1, 1].forEach(s => { lathe(x + s * (w / 2 + 0.4), front() + 0.6, z, [[0.45, 0], [0.45, h + 3]], '#4d9fb0', 8); lathe(x + s * (w / 2 + 0.4), front() + 0.6, z + h + 3, dome(0.6, 0.9, 0, 2), '#2f6fb8', 8); });
      windows(x, front(), z + 1, w, 4, 1, 0, 1, n); ph = 3; break;
    case 'lighthouse': w = 3.6; h = 11; lathe(x, y, z, [[1.9, 0], [1.9, 2.2], [1.7, 4.4], [1.6, 6.6], [1.5, 8.8], [1.4, 11]], col, 12, ['#f2f2f2', '#c9302c']);
      box(x, y, z + h, 2.2, 2.2, 1.6, LIT, { emit: 1 }); lathe(x, y, z + h + 1.6, [[1.5, 0], [0, 1.4]], '#c9302c', 10); MOVERS.push({ kind: 'beam', x, y, z: z + h + 0.8 }); ph = 3.2; d = 3.8; break;
    case 'lodge': w = 9; d = 6; h = 4.8; box(x, y, z, w, d, h, col); gable(x, y, z + h, w, d, 3.4, '#3b2a1e'); box(x + 3, y + 1, z + h, 1, 1, 3.4, '#7c3b2b');
      for (let k = 1; k < 7; k++) quad([[x - w / 2, front() - 0.02, z + k * 0.7], [x + w / 2, front() - 0.02, z + k * 0.7], [x + w / 2, front() - 0.02, z + k * 0.7 + 0.08], [x - w / 2, front() - 0.02, z + k * 0.7 + 0.08]], '#4a2c18');
      windows(x, front() - 0.02, z + 1, w, 4, 1, 0, 1, n); ph = 2.8; break;
  }
  DOORS[n] = { x, y: front() - 0.06, z: z + ph, r: 0.85 };
}
function circle(cx, y, cz, r, k) { const p = []; for (let i = 0; i < k; i++) { const a = i / k * 2 * Math.PI; p.push([cx + r * Math.cos(a), y, cz + r * Math.sin(a)]); } return p; }
function fir(x, y, z, s) { lathe(x, y, z, [[0.25 * s, 0], [0.25 * s, 0.8 * s]], '#4a3426', 5); lathe(x, y, z + 0.8 * s, [[1.4 * s, 0], [0, 2.2 * s]], '#1f3d2e', 7); lathe(x, y, z + 2.2 * s, [[1.0 * s, 0], [0, 2 * s]], '#1f3d2e', 7); }

function world() {
  faces = [];
  // terraces: stone walls with snowy tops, back to front
  for (let r = 0; r < 3; r++) {
    const R = ROWS[r], yb = r === 0 ? 60 : ROWS[r - 1].y - 4;
    box(0, (R.y - 4 + yb) / 2, -2, 110, yb - (R.y - 4), R.z + 2, '#b6bccb', { terrace: 1 });
  }
  box(0, -9, -2.6, 140, 10, 0.6, '#3d5590', { ice: 1 });                       // frozen river
  box(0, -16, -2, 140, 4, 1.6, '#e6ebf3');                                      // near bank
  box(36, -9, -2, 12, 3.4, 2.4, '#cfc8bb'); box(36, -9, 0.4, 12.6, 3.8, 0.5, '#e6e1d6');  // bridge
  box(0, -40, -2.2, 160, 44, 0.4, '#e6ebf3');                                    // foreground snow
  // castle hill: a lumpy ridge of low, overlapping mounds (not one dome), the castle on the highest
  [[-30, 170, 34, 9], [8, 160, 28, 12], [40, 150, 30, 18], [70, 165, 36, 11], [100, 175, 30, 8]].forEach(([hx, hy, r, h]) => lathe(hx, hy, 0, [[r, 0], [r * 0.8, h * 0.45], [r * 0.45, h * 0.85], [r * 0.12, h]], '#c9cde6', 9));
  for (let k = 0; k < 6; k++) { box(26 + k * 5.5, 150, 17, 3.4, 3.4, 6 + (k % 2) * 3, '#c8c0ad'); lathe(26 + k * 5.5, 150, 23 + (k % 2) * 3, [[2.4, 0], [0, 3.6]], '#3c4a7a', 8); }
  for (let n = 1; n <= 24; n++) building(n);
  for (let r = 0; r < 3; r++) for (let c = 0; c < 9; c++) if ((r * 9 + c) % 2 === 0) fir((c - 4) * COLW + (r % 2) * 1.5, ROWS[r].y + 1.5, ROWS[r].z, 0.9);
  fir(-48, -16, -0.4, 1.8); fir(50, -16, -0.4, 1.5);
  if (CFG.finale) { lathe(0, -6, -2, [[0.4, 0], [0.4, 1]], '#4a3426', 6); lathe(0, -6, -1, [[3.8, 0], [0, 4.5]], '#1f3d2e', 10); lathe(0, -6, 2.2, [[2.9, 0], [0, 4]], '#1f3d2e', 10); lathe(0, -6, 5.2, [[1.9, 0], [0, 3.4]], '#1f3d2e', 10); }
}

// ── camera and show ──
const BASE = { pos: [0, -84, 33], tgt: [0, 14, 8] };
function wideCam(t, still) {
  if (still) return { pos: BASE.pos.slice(), tgt: BASE.tgt.slice() };
  return { pos: [BASE.pos[0] + 7 * Math.sin(t * 0.21), BASE.pos[1] + 2.5 * Math.sin(t * 0.13), BASE.pos[2] + 1.5 * Math.sin(t * 0.17 + 1)], tgt: [BASE.tgt[0] + 5 * Math.sin(t * 0.21), BASE.tgt[1], BASE.tgt[2]] };
}
function doorCam(n, t) {  // three-quarter close-up from the front right, slow orbit
  const D = DOORS[n], a = -0.42 + 0.06 * Math.sin(t * 0.5);
  return { pos: [D.x + 15 * Math.sin(-a), D.y - 15 * Math.cos(a), D.z + 2.2], tgt: [D.x - 0.6, D.y, D.z + 0.4] };
}
// Show: drift, fly in (arcing round), swing, hold, fly out, drift. CFG.show = 'loop' | 'still'
const T_DRIFT = 6, T_IN = 2.5, T_SWING = 1.5, T_HOLD = 6, T_OUT = 2.5, T_AFTER = 5;
const LOOP = T_DRIFT + T_IN + T_SWING + T_HOLD + T_OUT + T_AFTER;
let focus = CFG.focus, opened = new Set(CFG.opened), manual = null;
function state(t) {
  const n = CFG.demoDoor;
  let cam, swing = {}, tl = CFG.show === 'loop' ? t % LOOP : t;
  const w = wideCam(t, CFG.still);
  const isOpenBase = opened.has(n);
  if (CFG.show !== 'loop' || !n) { cam = CFG.close ? doorCam(CFG.close, t) : w; if (CFG.close) swing[CFG.close] = 1; return { cam, swing }; }
  if (tl < T_DRIFT) { cam = w; swing[n] = isOpenBase ? 1 : 0; }
  else if (tl < T_DRIFT + T_IN) { const u = sm((tl - T_DRIFT) / T_IN), d = doorCam(n, t), side = Math.sin(Math.PI * u) * 10;
    cam = { pos: add(lerp(w.pos, d.pos, u), [side, 0, side * 0.3]), tgt: lerp(w.tgt, d.tgt, u) }; swing[n] = 0; focus = n; }
  else if (tl < T_DRIFT + T_IN + T_SWING) { cam = doorCam(n, t); swing[n] = sm((tl - T_DRIFT - T_IN) / T_SWING); }
  else if (tl < T_DRIFT + T_IN + T_SWING + T_HOLD) { cam = doorCam(n, t); swing[n] = 1; }
  else if (tl < LOOP - T_AFTER) { const u = sm((tl - (LOOP - T_AFTER - T_OUT)) / T_OUT), d = doorCam(n, t), side = Math.sin(Math.PI * u) * -8;
    cam = { pos: add(lerp(d.pos, w.pos, u), [side, 0, 0]), tgt: lerp(d.tgt, w.tgt, u) }; swing[n] = 1; }
  else { cam = w; swing[n] = 1; }
  return { cam, swing };
}

// ── render ──
const LIGHT = norm([-0.45, -0.6, 0.66]);
function shade(col, nrm, f) {
  let c = hex(col);
  if (!f.glass && !f.win && !f.ice && !f.emit && nrm[2] > (f.roof ? 0.3 : 0.62)) c = lerp(c, hex(SNOW), f.roof ? 0.4 : 0.8);
  if (f.emit) return `rgb(${c.join(',')})`;
  const l = 0.56 + 0.58 * Math.max(0, dot(nrm, LIGHT));
  const dusk = [1.03, 0.96, 1.0];
  return `rgb(${c.map((v, i) => Math.min(255, Math.round(v * l * dusk[i]))).join(',')})`;
}
function frame(t) {
  const st = state(t), cam = st.cam;
  const fwd = norm(sub(cam.tgt, cam.pos)), right = norm(cross(fwd, [0, 0, 1])), up = cross(right, fwd);
  const fov = (CFG.fov || 52) * Math.PI / 180, f = (W / 2) / Math.tan(fov / 2);
  const proj = p => { const v = sub(p, cam.pos), z = dot(v, fwd); return [W / 2 + f * dot(v, right) / z, H / 2 - f * dot(v, up) / z, z]; };
  // sky, mountains with parallax
  const hf = norm([fwd[0], fwd[1], 0]), hz = proj(add(cam.pos, [hf[0] * 3000, hf[1] * 3000, 60]))[1], px = -cam.pos[0] * 2.2;
  const sky = g.createLinearGradient(0, hz - H * 0.8, 0, hz + 60);
  sky.addColorStop(0, '#2c2a6b'); sky.addColorStop(0.45, '#8c5fa8'); sky.addColorStop(0.8, '#f3a6b4'); sky.addColorStop(1, '#ffd2b0');
  g.fillStyle = sky; g.fillRect(0, 0, W, H);
  g.fillStyle = '#fff7d8'; g.beginPath(); g.arc(W * 0.86 + px * 0.2, hz - H * 0.3, 16, 0, 7); g.fill();
  g.fillStyle = '#8e8fc4'; g.beginPath(); g.moveTo(-200, hz + 400);
  for (let i = 0; i <= 16; i++) g.lineTo(-200 + i * (W + 400) / 16 + px, hz - (i % 2 ? 20 : 70) - (i % 3) * 22);
  g.lineTo(W + 200, hz + 400); g.lineTo(-200, hz + 400); g.fill();
  // collect faces (static + dynamic)
  const items = [];
  const push = (p, c, opt) => {
    const P = p.map(proj); if (P.some(q => q[2] < 0.5)) return;
    let ctr = [0, 0, 0]; p.forEach(q => { ctr = add(ctr, q); }); ctr = mul(ctr, 1 / p.length);
    let nrm = norm(cross(sub(p[1], p[0]), sub(p[2], p[0]))); if (dot(nrm, sub(cam.pos, ctr)) < 0) nrm = mul(nrm, -1);
    items.push({ P, d: dot(sub(ctr, cam.pos), fwd) + (opt.bias || 0), c, nrm, f: opt });
  };
  const lightsOn = n => CFG.finale || opened.has(n) || st.swing[n] > 0.5;
  for (const fc of faces) {
    let c = fc.c;
    if (fc.win) c = (fc.lit && CFG.lights !== false && (lightsOn(fc.door) || CFG.allLit)) ? LIT : DARK;
    push(fc.p, c, Object.assign({}, fc, { emit: fc.win && c === LIT, bias: fc.win ? -0.02 : 0 }));
  }
  // movers
  for (const m of MOVERS) {
    const tt = CFG.still ? 0 : t;
    if (m.kind === 'sails') for (let k = 0; k < 4; k++) { const a = tt * 0.6 + k * Math.PI / 2, ca = Math.cos(a), sa = Math.sin(a), b = 0.5;
      push([[m.x - sa * b, m.y, m.z + ca * b], [m.x + 5 * ca - sa * b, m.y, m.z + 5 * sa + ca * b], [m.x + 5 * ca + sa * b, m.y, m.z + 5 * sa - ca * b], [m.x + sa * b, m.y, m.z - ca * b]].map((q, i) => i === 0 || i === 3 ? [m.x, m.y, m.z] : q), '#e9e1cf', { bias: -0.2 }); }
    if (m.kind === 'wheel') for (let k = 0; k < 8; k++) { const a = tt * 0.8 + k * Math.PI / 4, r = 2.4;
      push([[m.x, m.y - 0.1, m.z], [m.x, m.y - 0.1 + r * Math.cos(a), m.z + r * Math.sin(a)], [m.x, m.y + 0.1 + r * Math.cos(a + 0.3), m.z + r * Math.sin(a + 0.3)]], '#5b3a22', {}); }
    if (m.kind === 'beam') { const a = tt * 0.9;
      push([[m.x, m.y, m.z], [m.x + 26 * Math.cos(a) - 3 * Math.sin(a), m.y + 26 * Math.sin(a) + 3 * Math.cos(a), m.z - 1], [m.x + 26 * Math.cos(a) + 3 * Math.sin(a), m.y + 26 * Math.sin(a) - 3 * Math.cos(a), m.z - 1]], '#ffe7a0', { emit: 1, alpha: 0.12, bias: -50 }); }
    if (m.kind === 'scope') { const a = 0.4 * Math.sin(tt * 0.2);
      push([[m.x - 0.3, m.y - 0.6, m.z], [m.x + 0.3, m.y - 0.6, m.z], [m.x + 0.3 + 3.5 * Math.sin(a), m.y - 3.4, m.z + 3.2], [m.x - 0.3 + 3.5 * Math.sin(a), m.y - 3.4, m.z + 3.2]], '#c9a24a', {}); }
  }
  // doors: niche, plaque on its left hinge, surprise, numeral, focus
  const eligible = CFG.closed ? 0 : Math.min(CFG.day, 24);
  for (let n = 1; n <= 24; n++) {
    const D = DOORS[n], r = D.r, s = st.swing[n] !== undefined ? st.swing[n] : (opened.has(n) && !CFG.closed ? 1 : 0);
    const a = -s * 1.9, hx = D.x - r;
    push([[D.x - r * 1.15, D.y + 0.03, D.z - r * 1.15], [D.x + r * 1.15, D.y + 0.03, D.z - r * 1.15], [D.x + r * 1.15, D.y + 0.03, D.z + r * 1.15], [D.x - r * 1.15, D.y + 0.03, D.z + r * 1.15]], s > 0.05 ? '#ffb54a' : '#3a2a1c', { emit: s > 0.05, bias: -0.25 });
    const ring = [], disc = [];
    for (let i = 0; i < 16; i++) { const t2 = i / 16 * 2 * Math.PI, lx = r * Math.cos(t2) + r, lz = r * Math.sin(t2);
      const rx = (rr) => [hx + rr / r * lx * Math.cos(a), D.y + rr / r * lx * Math.sin(a), D.z + rr / r * lz];
      ring.push([hx + (lx * 1.12 - 0.12 * r) * Math.cos(a), D.y - 0.01 + (lx * 1.12 - 0.12 * r) * Math.sin(a), D.z + lz * 1.12]); disc.push([hx + lx * Math.cos(a), D.y - 0.02 + lx * Math.sin(a), D.z + lz]); }
    const locked = n > eligible, dim = locked && focus === n;
    push(ring, '#c9a24a', { emit: 1, bias: -0.3 });
    push(disc, dim ? '#7d7a74' : '#f5efe0', { emit: 1, bias: -0.32 });
    const c = proj([D.x, D.y - 0.05, D.z]), rr = Math.abs(proj([D.x + r, D.y, D.z])[0] - c[0]);
    items.push({ d: c[2] - 0.36, label: true, n, c, rr, s, dim, locked, focus: focus === n && CFG.showFocus !== false, surprise: s > 0.35 ? CFG.surprises[n - 1] : null,
                 pc: proj([hx + r * Math.cos(a), D.y - 0.03 + r * Math.sin(a), D.z]) });
  }
  items.sort((p, q) => q.d - p.d);
  for (const it of items) {
    if (it.label) {
      if (it.focus) { const hg = g.createRadialGradient(it.c[0], it.c[1], 0, it.c[0], it.c[1], it.rr * 2.6); hg.addColorStop(0, 'rgba(255,243,196,.55)'); hg.addColorStop(1, 'rgba(255,243,196,0)'); g.fillStyle = hg; g.beginPath(); g.arc(it.c[0], it.c[1], it.rr * 2.6, 0, 7); g.fill(); }
      if (it.surprise) { g.font = `${Math.max(8, it.rr * 1.7)}px "Noto Color Emoji",sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(it.surprise, it.c[0], it.c[1] + it.rr * 0.1); }
      if (it.s < 0.4) { g.font = `700 ${Math.max(7, it.rr * 1.15)}px "DejaVu Serif",serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = it.dim ? '#4a4842' : '#1c1712'; g.fillText(String(it.n), it.pc[0] - (it.pc[0] - it.c[0]) * 0, it.c[1] + it.rr * 0.06); }
      if (it.dim) { g.font = `${Math.max(8, it.rr * 0.9)}px "Noto Color Emoji",sans-serif`; g.fillText('🔒', it.c[0] + it.rr * 0.95, it.c[1] - it.rr * 0.95); }
      if (it.focus) { g.strokeStyle = '#fff3c4'; g.lineWidth = Math.max(2, it.rr * 0.12); g.beginPath(); g.arc(it.c[0], it.c[1], it.rr * 1.6, 0, 7); g.stroke();
        g.fillStyle = '#fff3c4'; g.beginPath(); g.moveTo(it.c[0] - it.rr * 0.45, it.c[1] - it.rr * 2.4); g.lineTo(it.c[0], it.c[1] - it.rr * 1.9); g.lineTo(it.c[0] + it.rr * 0.45, it.c[1] - it.rr * 2.4); g.fill(); }
      continue;
    }
    g.globalAlpha = it.f.alpha || (it.f.glass ? 0.82 : 1);
    g.fillStyle = it.f.emit ? it.c : shade(it.c, it.nrm, it.f);
    g.beginPath(); it.P.forEach((q, i) => i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); g.closePath(); g.fill();
    if (!it.f.emit && !it.f.alpha) { g.strokeStyle = 'rgba(20,20,40,.18)'; g.lineWidth = 0.6; g.stroke(); }
    g.globalAlpha = 1;
  }
  if (CFG.finale) { const tc = proj([0, -6, 3]), gg = g.createRadialGradient(tc[0], tc[1], 0, tc[0], tc[1], W * 0.45); gg.addColorStop(0, 'rgba(255,210,122,.2)'); gg.addColorStop(1, 'rgba(255,210,122,0)'); g.fillStyle = gg; g.fillRect(0, 0, W, H);
    const top = proj([0, -6, 8.8]); g.font = `${Math.max(12, 900 / tc[2])}px "Noto Color Emoji",sans-serif`; g.textAlign = 'center'; g.fillText('⭐', top[0], top[1]); }
  if (CFG.snow !== false) { g.fillStyle = 'rgba(255,255,255,.85)'; for (let i = 0; i < 170; i++) { const sx = (i * 397.1 + (CFG.still ? 0 : t) * (8 + i % 7) * 2) % W, sy = (i * 211.7 + (CFG.still ? 0 : t) * (30 + i % 11 * 3)) % H; g.beginPath(); g.arc(sx, sy, 1 + i % 3 * 0.6, 0, 7); g.fill(); } }
  if (CFG.closed) { g.fillStyle = 'rgba(10,13,24,.55)'; g.fillRect(0, 0, W, H); }
}

world();
const t0 = CFG.t0 || 0;
frame(t0);
cv.dataset.ready = '1';
let start = performance.now();
if (CFG.animate !== false) {
  const loop = now => { frame(t0 + (now - start) / 1000); requestAnimationFrame(loop); };
  requestAnimationFrame(loop);
}
// keyboard for a reviewer: arrows move focus, Enter opens an eligible door (shows the close-up)
window.addEventListener('keydown', e => {
  const k = e.key, n = focus || 1;
  if (k === 'ArrowLeft') focus = Math.max(1, n - 1); else if (k === 'ArrowRight') focus = Math.min(24, n + 1);
  else if (k === 'ArrowUp') focus = n > 8 ? n - 8 : n; else if (k === 'ArrowDown') focus = n <= 16 ? n + 8 : n;
  else if (k === 'Enter' && n <= Math.min(CFG.day, 24) && !CFG.closed) { CFG.demoDoor = n; CFG.show = 'loop'; CFG.close = 0; opened.delete(n); start = performance.now() - (T_DRIFT - 0.3 - t0) * 1000; }
});
};
