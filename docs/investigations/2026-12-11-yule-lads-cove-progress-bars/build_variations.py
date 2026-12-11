#!/usr/bin/env python3
"""Write variations.html: twenty variations on each of eight Yule Lads' Cove progress-bar ideas.

Usage: python3 build_variations.py        (no arguments; -h shows this text)
The page is self-contained (inline CSS and JS, no images); sprites are drawn with canvas paths.
"""
import sys
from pathlib import Path

if len(sys.argv) > 1:
    print(__doc__)
    sys.exit(0)

HERE = Path(__file__).resolve().parent

PAGE = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Yule Lads' Cove: 160 progress-bar variations</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
:root{color-scheme:dark;--bg:#12151b;--panel:#1b2029;--ink:#e8ecf2;--mute:#9aa3b2;--line:#2b3340}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.45 system-ui,-apple-system,"Segoe UI",sans-serif}
header{padding:20px 24px 8px}
h1{margin:0 0 4px;font-size:22px}
header p{margin:0;color:var(--mute);max-width:78ch}
.bar{position:sticky;top:0;z-index:5;background:#0e1116ee;border-bottom:1px solid var(--line);padding:10px 24px;display:flex;flex-wrap:wrap;gap:12px;align-items:center;backdrop-filter:blur(6px)}
.bar label{display:flex;gap:8px;align-items:center;color:var(--mute)}
.bar input[type=range]{width:200px}
button,a.b{background:#263041;color:var(--ink);border:1px solid #394559;border-radius:8px;padding:5px 11px;font:inherit;cursor:pointer;text-decoration:none;font-size:14px}
button[aria-pressed=true]{background:#3a5a8c;border-color:#5f86c0}
.num{font-variant-numeric:tabular-nums;min-width:3.5ch;text-align:right;color:var(--ink)}
section.fam{padding:6px 24px 10px}
section.fam h2{margin:22px 0 2px;font-size:19px}
section.fam>p{margin:0 0 10px;color:var(--mute);max-width:90ch}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(380px,1fr));gap:12px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:10px 12px 9px}
.card h3{margin:0;font-size:14px;display:flex;gap:8px;align-items:baseline}
.card h3 .n{color:var(--mute);font-variant-numeric:tabular-nums;min-width:4ch}
.stage{margin:7px 0 5px;border-radius:8px;overflow:hidden;border:1px solid #232b37;background:#0b0e13}
canvas{display:block;width:100%;height:auto}
.card p{margin:0;color:var(--mute);font-size:12.5px}
.err{color:#ff8a8a}
</style></head><body>
<header><h1>Yule Lads' Cove: 160 progress-bar variations</h1>
<p>Twenty variations on each of eight ideas from the first gallery: puffin in flight, pufflings to the sea, fishing boat, volcano glow, aurora ribbon, laufabrauð lace, Grýla's cauldron and the rune inscription. The slider and simulated load work as before (it stalls twice; <b>Hold progress</b> freezes the value so you can check the ambient motion). The puffin, puffling, boat and cauldron are drawn as shapes, not emoji; the runes are real Elder Futhark characters.</p></header>
<div class="bar">
<button id="play" aria-pressed="true">Play simulated load</button>
<label>Progress <input id="p" type="range" min="0" max="1000" value="0"><span id="pv" class="num">0%</span></label>
<button id="hold" aria-pressed="false">Hold progress</button>
<span id="nav"></span>
</div>
<div id="root"></div>
<script>
const W = 360, H = 72, DPR = Math.min(2, window.devicePixelRatio || 1), X0 = 18, TW = W - 36;
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const frac = x => x - Math.floor(x);
const rnd = i => frac(Math.sin((i + 1) * 12.9898) * 43758.5453);
const lerp = (a, b, k) => a + (b - a) * k;
const rr = (c, x, y, w, h, r) => { c.beginPath(); c.roundRect(x, y, w, h, r); };
const FONT = '"Noto Sans Runic","DejaVu Sans","Segoe UI Symbol","Noto Color Emoji",sans-serif';
const hsl = (h, s, l, a = 1) => 'hsla(' + (((h % 360) + 360) % 360) + ',' + s + '%,' + l + '%,' + a + ')';

const SKY = { day: ['#4f9fe0', '#bfe3f5'], dusk: ['#2b2350', '#e08a4a'], night: ['#050810', '#16233f'], sea: ['#0e3a5a', '#1b6b96'], storm: ['#262b33', '#59616e'], aurora: ['#050f1a', '#10243a'], sunrise: ['#e58a5a', '#ffe2b0'], lava: ['#1a0806', '#5a1a0a'], fog: ['#8e9aa6', '#c9d1d8'], basalt: ['#14161b', '#2b2e36'], snow: ['#27324a', '#5a6a8a'], sand: ['#2a2418', '#4a3f2a'], ash: ['#121014', '#2a2428'], dark: ['#0c0e12', '#161a21'], slate: ['#1d2127', '#2b3139'] };
function bg(c, k, t) {
  const [a, b] = SKY[k] || SKY.night, g = c.createLinearGradient(0, 0, 0, H); g.addColorStop(0, a); g.addColorStop(1, b); c.fillStyle = g; c.fillRect(0, 0, W, H);
  if (k === 'night' || k === 'aurora' || k === 'snow') { c.fillStyle = '#fff'; for (let i = 0; i < 34; i++) { c.globalAlpha = .35 + .5 * Math.sin(t * 1.5 + i * 2); c.fillRect(rnd(i) * W, rnd(i + 50) * H * .62, 1.4, 1.4); } c.globalAlpha = 1; }
}
const waveY = (x, t, y0, amp) => y0 + Math.sin(x * .045 + t * 2) * amp + Math.sin(x * .11 - t * 1.3) * amp * .4;
function sea(c, t, y0, col, amp = 2.2, col2) {
  c.fillStyle = col; c.beginPath(); c.moveTo(0, H); for (let x = 0; x <= W; x += 5) c.lineTo(x, waveY(x, t, y0, amp)); c.lineTo(W, H); c.closePath(); c.fill();
  if (col2) { c.strokeStyle = col2; c.lineWidth = 1; c.beginPath(); for (let x = 0; x <= W; x += 5) { const y = waveY(x, t, y0, amp); x ? c.lineTo(x, y) : c.moveTo(x, y); } c.stroke(); }
}
function pbar(c, p, col) { c.fillStyle = 'rgba(255,255,255,.14)'; rr(c, X0, H - 9, TW, 4, 2); c.fill(); c.fillStyle = col; rr(c, X0, H - 9, Math.max(4, TW * p), 4, 2); c.fill(); }
function particles(c, t, kind, n = 28) {
  for (let i = 0; i < n; i++) {
    const k = frac(t * (kind === 'rain' ? 1.6 : .35) + rnd(i)), x = rnd(i + 9) * W, y = k * H;
    if (kind === 'rain') { c.strokeStyle = 'rgba(190,210,230,.55)'; c.lineWidth = 1; c.beginPath(); c.moveTo(x - k * 6, y); c.lineTo(x - k * 6 - 3, y + 7); c.stroke(); }
    else { c.fillStyle = 'rgba(255,255,255,.85)'; c.beginPath(); c.arc(x + Math.sin(t + i) * 5, y, 1.4 + rnd(i) * 1.1, 0, 7); c.fill(); }
  }
}

// ------------------------------------------------------------------ sprites
function puffin(c, x, y, s, ph, o = {}) {
  c.save(); c.translate(x, y); c.scale(s, s);
  const wing = (k) => { c.save(); c.translate(-1, -1.5); c.rotate(-.25 - Math.sin(ph) * .9 * k); c.fillStyle = k < 1 ? '#0b0c10' : '#14161c'; c.beginPath(); c.ellipse(-2, -7, 3.2, 9, -.2, 0, 7); c.fill(); c.restore(); };
  wing(.8);
  c.fillStyle = '#14161c'; c.beginPath(); c.ellipse(0, 0, 10, 5, 0, 0, 7); c.fill();
  c.fillStyle = '#f4f1ea'; c.beginPath(); c.ellipse(1.5, 2.2, 7, 2.6, 0, 0, Math.PI); c.fill();
  c.fillStyle = '#14161c'; c.beginPath(); c.arc(9, -1.5, 4.3, 0, 7); c.fill();
  c.fillStyle = '#f4f1ea'; c.beginPath(); c.ellipse(10.2, -.6, 2.8, 2.6, 0, 0, 7); c.fill();
  c.fillStyle = '#ff7a1a'; c.beginPath(); c.moveTo(12.6, -3.4); c.lineTo(19, -.8); c.lineTo(12.6, 1.8); c.closePath(); c.fill();
  c.fillStyle = '#ffd23a'; c.fillRect(14.2, -1.9, 1.6, 2.7);
  c.fillStyle = '#000'; c.beginPath(); c.arc(10.4, -1.7, .75, 0, 7); c.fill();
  c.fillStyle = '#ff7a1a'; c.fillRect(-13, 2.2, 4, 1.5); c.fillRect(-12, 4, 3.5, 1.4);
  if (o.fish) { c.fillStyle = '#cfd8e3'; c.beginPath(); c.ellipse(16, 1.5, 5, 1.2, .1, 0, 7); c.fill(); c.fillRect(20.5, .4, 2, 2.4); }
  wing(1.1);
  c.restore();
}
function puffling(c, x, y, s, st, o = {}) {
  c.save(); c.translate(x, y); c.scale(s, s); if (o.rot) c.rotate(o.rot);
  const bob = Math.abs(Math.sin(st)) * -2.2;
  c.translate(0, bob);
  c.fillStyle = '#26262d'; c.beginPath(); c.arc(0, 0, 6.2, 0, 7); c.fill();
  c.fillStyle = '#3a3a44'; c.beginPath(); c.arc(-1.2, -1.2, 4.2, 0, 7); c.fill();
  c.fillStyle = '#e9e6df'; c.beginPath(); c.ellipse(3.2, 1.2, 2.4, 2.8, 0, 0, 7); c.fill();
  c.fillStyle = '#ff7a1a'; c.beginPath(); c.moveTo(5.4, 0); c.lineTo(9.6, 1.4); c.lineTo(5.4, 3); c.closePath(); c.fill();
  c.fillStyle = '#000'; c.beginPath(); c.arc(3.6, -.8, .8, 0, 7); c.fill();
  if (o.flap) { c.fillStyle = '#14161c'; c.save(); c.translate(-2, -1); c.rotate(-Math.abs(Math.sin(st * 1.7)) * 1.1); c.fillRect(-1, -6, 2.6, 6); c.restore(); }
  c.fillStyle = '#ff7a1a'; const f = Math.sin(st) * 2; c.fillRect(-2 + f, 5.4, 3, 1.6); c.fillRect(1 - f, 5.4, 3, 1.6);
  c.restore();
}
function boat(c, x, y, s, rock, type = 'trawler', t = 0, o = {}) {
  c.save(); c.translate(x, y); c.rotate(rock); c.scale(s, s);
  const hull = o.hull || '#b3342a', cab = o.cab || '#e9e2d0';
  c.fillStyle = hull; c.beginPath();
  if (type === 'long') { c.moveTo(-18, -4); c.quadraticCurveTo(-8, 5, 0, 5); c.quadraticCurveTo(10, 5, 19, -6); c.lineTo(16, -2); c.quadraticCurveTo(8, 2, 0, 2); c.quadraticCurveTo(-8, 2, -15, -1); c.closePath(); c.fill(); c.fillStyle = '#7a5a30'; c.fillRect(-.8, -20, 1.6, 20); c.fillStyle = '#d9c9a0'; c.beginPath(); c.moveTo(.8, -19); c.lineTo(13, -9 + Math.sin(t * 2) * 1); c.lineTo(.8, -2); c.closePath(); c.fill(); c.fillStyle = '#b3342a'; c.fillRect(2, -14, 4, 9); }
  else if (type === 'row') { c.moveTo(-13, -3); c.lineTo(13, -3); c.lineTo(9, 4); c.lineTo(-9, 4); c.closePath(); c.fill(); c.strokeStyle = '#7a5a30'; c.lineWidth = 1.6; c.beginPath(); c.moveTo(-2, -2); c.lineTo(-9 + Math.sin(t * 3) * 4, 6); c.stroke(); c.fillStyle = '#e9e2d0'; c.beginPath(); c.arc(1, -7, 3, 0, 7); c.fill(); c.fillRect(-1.5, -5, 5, 4); }
  else if (type === 'sail') { c.moveTo(-14, -2); c.lineTo(14, -2); c.lineTo(9, 5); c.lineTo(-10, 5); c.closePath(); c.fill(); c.fillStyle = '#7a5a30'; c.fillRect(-.7, -24, 1.4, 22); c.fillStyle = '#f2eee2'; c.beginPath(); c.moveTo(1.2, -23); c.quadraticCurveTo(14 + Math.sin(t * 2) * 1.5, -12, 11, -3); c.lineTo(1.2, -3); c.closePath(); c.fill(); c.fillStyle = '#e8d8b0'; c.beginPath(); c.moveTo(-1.2, -21); c.lineTo(-9, -4); c.lineTo(-1.2, -4); c.closePath(); c.fill(); }
  else { c.moveTo(-15, -3); c.lineTo(15, -3); c.lineTo(10, 5); c.lineTo(-11, 5); c.closePath(); c.fill(); c.fillStyle = cab; c.fillRect(-5, -11, 9, 8); c.fillStyle = '#2b4a63'; c.fillRect(-3.4, -9, 2.6, 2.6); c.fillRect(.2, -9, 2.6, 2.6); c.fillStyle = '#4a4f57'; c.fillRect(-.7, -21, 1.4, 10); c.fillStyle = '#e05a2a'; c.fillRect(-.7, -21, 6, 2.4); if (type === 'cutter') { c.fillStyle = '#ffd47a'; c.beginPath(); c.arc(-3.5, -10, 2.4 + Math.sin(t * 5) * .3, 0, 7); c.fill(); } }
  c.restore();
}
function cloud(c, x, y, r, a) { c.fillStyle = 'rgba(255,255,255,' + a + ')'; for (let i = 0; i < 4; i++) { c.beginPath(); c.arc(x + i * r * .7, y + Math.sin(i * 2) * r * .3, r * (1 - i * .1), 0, 7); c.fill(); } }
function gull(c, x, y, s, t) { c.strokeStyle = '#f1f1f1'; c.lineWidth = 1.4; const w = Math.sin(t * 6 + x) * 3 * s; c.beginPath(); c.moveTo(x - 5 * s, y + w); c.quadraticCurveTo(x - 2 * s, y - 3 * s, x, y); c.quadraticCurveTo(x + 2 * s, y - 3 * s, x + 5 * s, y + w); c.stroke(); }
const XP = p => X0 + TW * p;

// ------------------------------------------------------------------ 1 puffin in flight
const PF = [
  ['Skimmer', 'Low over the swell, a white wake behind.', { bg: 'day', sea: '#1b6b96', path: 'low', cnt: 1, trail: 'wake', col: '#7fd0ff' }],
  ['Cruiser', 'High and steady with a ribbon trail.', { bg: 'day', sea: '#1b6b96', path: 'cruise', cnt: 1, trail: 'ribbon', col: '#ffd23a' }],
  ['Wave rider', 'Follows the swell up and down, spray at the wing tips.', { bg: 'sea', sea: '#0a2c47', path: 'wave', cnt: 1, trail: 'spray', col: '#bfe6ff' }],
  ['Pair', 'Two puffins side by side.', { bg: 'day', sea: '#1b6b96', path: 'sine', cnt: 2, trail: 'wake', col: '#7fd0ff' }],
  ['V formation', 'Three in a V; the leader is the progress.', { bg: 'day', sea: '#1b6b96', path: 'cruise', cnt: 3, trail: 'ribbon', col: '#ffd23a' }],
  ['Flock of five', 'A loose flock with different wing beats.', { bg: 'fog', sea: '#53626f', path: 'sine', cnt: 5, trail: 'fog', col: '#e6edf2' }],
  ['Dusk flight', 'Amber sky, amber glow behind.', { bg: 'dusk', sea: '#1c1740', path: 'sine', cnt: 1, trail: 'glow', col: '#ffb25a' }],
  ['Night flight', 'Stars and a pale trail.', { bg: 'night', sea: '#08101e', path: 'cruise', cnt: 1, trail: 'feathers', col: '#a9c4ff' }],
  ['Under the aurora', 'The sky colour cycles overhead.', { bg: 'aurora', sea: '#08121c', path: 'sine', cnt: 1, trail: 'ribbon', col: '#3ddc97', aur: 1 }],
  ['Cliff run', 'Basalt cliffs scroll past.', { bg: 'basalt', sea: '#0e2233', path: 'sine', cnt: 1, trail: 'none', col: '#ffb25a', cliff: 1 }],
  ['Dive and surface', 'Dives under the water, bubbles rise.', { bg: 'day', sea: '#1b6b96', path: 'dive', cnt: 1, trail: 'bubbles', col: '#bfe6ff' }],
  ['Loop the loop', 'Small loops as it goes.', { bg: 'day', sea: '#1b6b96', path: 'loop', cnt: 1, trail: 'ribbon', col: '#ff7a1a' }],
  ['Wing-tip ripples', 'So low the sea ripples beneath.', { bg: 'sunrise', sea: '#c46a50', path: 'low', cnt: 1, trail: 'wake', col: '#fff0d0' }],
  ['Feather trail', 'Soft feathers drift behind.', { bg: 'day', sea: '#1b6b96', path: 'cruise', cnt: 1, trail: 'feathers', col: '#ffffff' }],
  ['Fog bank', 'Flying through a bank of fog.', { bg: 'fog', sea: '#6b7a86', path: 'cruise', cnt: 1, trail: 'fog', col: '#ffffff' }],
  ['Rain run', 'Rain and a grey sea.', { bg: 'storm', sea: '#2d3640', path: 'low', cnt: 1, trail: 'wake', col: '#9fb3c4', fx: 'rain' }],
  ['Sunrise flight', 'Warm sky; the colour climbs with progress.', { bg: 'sunrise', sea: '#d98a60', path: 'swoop', cnt: 1, trail: 'glow', col: '#ffe08a' }],
  ['Lava sky', 'Under a volcano glow.', { bg: 'lava', sea: '#2a0e0a', path: 'sine', cnt: 1, trail: 'glow', col: '#ff7a1a' }],
  ['Snow flurry', 'Flying through falling snow.', { bg: 'snow', sea: '#33415e', path: 'cruise', cnt: 1, trail: 'feathers', col: '#ffffff', fx: 'snow' }],
  ['With a fish', 'A sandeel in the beak.', { bg: 'day', sea: '#1b6b96', path: 'swoop', cnt: 1, trail: 'wake', col: '#7fd0ff', fish: 1 }],
];
function puffinFlight(c, v, t, p) {
  bg(c, v.bg, t); const sy = H * .7;
  if (v.aur) { for (let i = 0; i < 3; i++) { const g = c.createLinearGradient(0, 0, 0, H * .7); g.addColorStop(0, hsl(140 + i * 40 + t * 30, 80, 55, .0)); g.addColorStop(.5, hsl(140 + i * 40 + t * 30, 80, 55, .35)); g.addColorStop(1, hsl(140 + i * 40 + t * 30, 80, 55, 0)); c.fillStyle = g; c.fillRect(0, 0, W, H * .7); } }
  if (v.bg === 'sunrise') { c.fillStyle = 'rgba(255,224,138,.8)'; c.beginPath(); c.arc(W * .8, sy - p * 24, 10, 0, 7); c.fill(); }
  if (v.bg === 'day' || v.bg === 'fog') { cloud(c, (30 + t * 8) % (W + 60) - 30, 14, 7, .6); cloud(c, (200 + t * 5) % (W + 60) - 30, 22, 6, .45); }
  if (v.cliff) { c.fillStyle = '#1d2026'; for (let i = 0; i < 16; i++) { const x = ((i * 30 - t * 40) % (W + 40) + W + 40) % (W + 40) - 20, h = 14 + rnd(i) * 22; c.fillRect(x, sy - h, 18, h + 6); } }
  if (v.path === 'dive') { /* puffin first, sea over it */ }
  else sea(c, t, sy, v.sea, v.bg === 'storm' ? 3.4 : 2, 'rgba(255,255,255,.25)');
  const X = XP(p), ph = t * 14, sp = [];
  const base = {
    low: () => sy - 9 + Math.sin(t * 7) * 1, cruise: () => H * .38 + Math.sin(t * 3) * 1.5, sine: () => H * .38 + Math.sin(t * 2.2 + p * 14) * 8,
    swoop: () => H * .36 + Math.sin(p * Math.PI * 3) * 11, wave: () => waveY(X, t, sy, 2.2) - 11,
    loop: () => H * .42, dive: () => { const k = frac(p * 4); return k < .72 ? H * .4 - Math.sin(k / .72 * Math.PI) * 9 : H * .72 + Math.sin(k) * 2; },
  }[v.path]();
  let by = base, bx = X; if (v.path === 'loop') { const a = t * 5; bx += Math.cos(a) * 7; by += Math.sin(a) * 7; }
  const offs = v.cnt === 1 ? [[0, 0]] : v.cnt === 2 ? [[0, 0], [-17, 7]] : v.cnt === 3 ? [[0, 0], [-16, -8], [-16, 8]] : [[0, 0], [-14, -8], [-14, 8], [-28, -14], [-28, 14]];
  // trail
  if (v.trail === 'wake') { for (let i = 0; i < 20; i++) { c.fillStyle = 'rgba(255,255,255,' + .6 * (1 - i / 20) + ')'; c.fillRect(X - i * 7, sy + 1 + Math.sin(t * 5 + i) * 1.2, 5, 1.6); } }
  else if (v.trail === 'ribbon') { const g = c.createLinearGradient(X0, 0, X, 0); g.addColorStop(0, 'rgba(255,255,255,0)'); g.addColorStop(1, v.col); c.strokeStyle = g; c.lineWidth = 2.6; c.beginPath(); for (let x = X0; x <= X; x += 4) { const yy = by + 4 + Math.sin(x * .08 - t * 5) * 1.4; x === X0 ? c.moveTo(x, yy) : c.lineTo(x, yy); } c.stroke(); }
  else if (v.trail === 'glow') { const g = c.createRadialGradient(X - 8, by, 2, X - 8, by, 44); g.addColorStop(0, v.col + 'cc'); g.addColorStop(1, v.col + '00'); c.fillStyle = g; c.fillRect(Math.max(0, X - 60), 0, 80, H); }
  else if (v.trail === 'feathers' || v.trail === 'spray' || v.trail === 'fog' || v.trail === 'bubbles') {
    for (let i = 0; i < 16; i++) { const a = frac(t * .8 + i / 16), px = X - a * 90, py = v.trail === 'spray' ? sy - a * 8 * Math.sin(a * 3) : v.trail === 'bubbles' ? H * .72 + 4 - a * 18 : by + 4 + a * 12 + Math.sin(i * 2) * 3; c.globalAlpha = (1 - a) * .85; c.fillStyle = v.col; c.beginPath(); if (v.trail === 'fog') c.arc(px, by + 6, 6 * (1 - a * .5), 0, 7); else c.ellipse(px, py, 2.4, 1.2, a * 6, 0, 7); c.fill(); }
    c.globalAlpha = 1;
  }
  if (v.path === 'dive') { sea(c, t, sy, v.sea, 2, 'rgba(255,255,255,.25)'); }
  for (const [ox, oy] of offs) puffin(c, bx + ox, by + oy, v.cnt > 3 ? .8 : 1, ph + ox * .3, { fish: v.fish });
  if (v.path === 'dive' && by > sy - 2) { c.fillStyle = 'rgba(14,58,90,.55)'; c.fillRect(bx - 24, sy, 56, H - sy); }
  if (v.fx) particles(c, t, v.fx);
  pbar(c, p, v.col);
}

// ------------------------------------------------------------------ 2 pufflings to the sea
const PL = [
  ['Footprints in sand', 'A lone puffling leaves prints in warm sand.', { bg: 'sunrise', ground: '#c9a56a', n: 1, trail: 'prints' }],
  ['Black sand', 'Volcanic sand, pale prints.', { bg: 'dusk', ground: '#2a2a2f', n: 1, trail: 'prints', pc: '#7f8794' }],
  ['Pair waddling', 'Two pufflings, out of step.', { bg: 'day', ground: '#bfa070', n: 2, trail: 'prints' }],
  ['Line of five', 'The leader is the progress.', { bg: 'day', ground: '#bfa070', n: 5, trail: 'none' }],
  ['Carried in a box', 'A cardboard box carries a puffling to the sea.', { bg: 'night', ground: '#22262e', n: 1, trail: 'none', box: 1 }],
  ['Moonlit path', 'Moon and its reflection on the sea.', { bg: 'night', ground: '#252a35', n: 1, trail: 'prints', moon: 1, pc: '#9db4d8' }],
  ['Streetlights', 'Lamps light as the puffling passes.', { bg: 'night', ground: '#262b36', n: 1, trail: 'none', lamps: 1 }],
  ['Tide line', 'Wet sand darkens from the sea end.', { bg: 'day', ground: '#c9a56a', n: 1, trail: 'prints', tide: 1 }],
  ['Cliff steps', 'Hops down a stair of rocks.', { bg: 'basalt', ground: '#30343c', n: 1, trail: 'none', hop: 1 }],
  ['Splash at the end', 'Waves grow as it nears the sea.', { bg: 'day', ground: '#bfa070', n: 1, trail: 'prints', splash: 1 }],
  ['Wave chase', 'The sea rushes up and falls back.', { bg: 'day', ground: '#bfa070', n: 1, trail: 'prints', chase: 1 }],
  ['Tumble', 'Rolls head over heels.', { bg: 'sunrise', ground: '#c9a56a', n: 1, trail: 'prints', roll: 1 }],
  ['Flapping practice', 'Tiny wing flaps on the way.', { bg: 'day', ground: '#bfa070', n: 1, trail: 'prints', flap: 1 }],
  ['Fog walk', 'Fog drifts across the shore.', { bg: 'fog', ground: '#8a8f94', n: 1, trail: 'prints', fog: 1 }],
  ['Pebble hop', 'Pebbles on the path.', { bg: 'day', ground: '#8c8f93', n: 1, trail: 'prints', peb: 1 }],
  ['Glowing prints', 'Bioluminescent blue prints.', { bg: 'night', ground: '#10151e', n: 1, trail: 'glow' }],
  ['Snow tracks', 'Tracks in snow, flakes falling.', { bg: 'snow', ground: '#dbe4f2', n: 1, trail: 'prints', pc: '#8fa3c4', fx: 'snow' }],
  ['Parent overhead', 'An adult puffin flies above.', { bg: 'day', ground: '#bfa070', n: 1, trail: 'prints', adult: 1 }],
  ['Rescue torch', 'A torch beam lights the way.', { bg: 'night', ground: '#1f242d', n: 1, trail: 'prints', torch: 1 }],
  ['Sunrise release', 'The sky brightens as it reaches the sea.', { bg: 'sunrise', ground: '#c9a56a', n: 1, trail: 'prints', dawn: 1 }],
];
function pufflings(c, v, t, p) {
  const gy = H * .62;
  if (v.dawn) { const k = p; c.fillStyle = '#0b1020'; c.fillRect(0, 0, W, H); const g = c.createLinearGradient(0, 0, 0, H); g.addColorStop(0, `rgba(229,138,90,${k})`); g.addColorStop(1, `rgba(255,226,176,${k})`); c.fillStyle = g; c.fillRect(0, 0, W, H); } else bg(c, v.bg, t);
  if (v.moon) { c.fillStyle = '#f4f1de'; c.beginPath(); c.arc(W * .72, 14, 6, 0, 7); c.fill(); }
  const endX = W - 44, X = X0 + (endX - X0 - 4) * p;
  // sea at the right end
  c.fillStyle = v.bg === 'night' ? '#0b2238' : '#1b6b96'; c.fillRect(endX, gy - 8, W - endX, H - gy + 8);
  const sx = v.splash ? 3 + p * 5 : 2.2; sea(c, t, gy - 4, v.bg === 'night' ? '#0e2d4a' : '#2a85b6', sx, 'rgba(255,255,255,.45)'); c.save(); c.beginPath(); c.rect(0, 0, endX, H); c.clip(); c.clearRect(0, 0, 0, 0); c.restore();
  // ground
  c.fillStyle = v.ground; c.beginPath(); c.moveTo(0, H); c.lineTo(0, gy);
  const gh = x => v.hop ? gy - Math.floor((x - X0) / 38) * 0 + (Math.floor((x - X0) / 38) % 2 ? 4 : -2) : gy;
  for (let x = 0; x <= endX; x += 2) c.lineTo(x, v.hop ? gy + Math.floor((x - X0) / 40) * 3 : gy); c.lineTo(endX + 4, gy + 6); c.lineTo(endX, H); c.lineTo(0, H); c.closePath(); c.fill();
  if (v.tide) { c.fillStyle = 'rgba(0,0,0,.28)'; c.fillRect(endX - 20 - p * 70, gy, 20 + p * 70, H - gy); }
  if (v.peb) { c.fillStyle = '#6d7075'; for (let i = 0; i < 18; i++) { c.beginPath(); c.ellipse(X0 + rnd(i) * (endX - X0), gy + 4 + rnd(i + 30) * 14, 3 + rnd(i) * 2, 1.8, 0, 0, 7); c.fill(); } }
  if (v.chase) { const reach = 22 + Math.sin(t * 1.6) * 16; c.fillStyle = 'rgba(190,225,245,.55)'; c.beginPath(); c.moveTo(endX - reach, gy + 2); for (let y = gy; y <= H; y += 3) c.lineTo(endX - reach + Math.sin(y * .5 + t * 5) * 2, y); c.lineTo(endX + 4, H); c.lineTo(endX + 4, gy); c.closePath(); c.fill(); }
  if (v.lamps) for (let i = 0; i < 6; i++) { const lx = 40 + i * 50, on = lx < X + 20; c.strokeStyle = '#555'; c.lineWidth = 1.4; c.beginPath(); c.moveTo(lx, gy); c.lineTo(lx, gy - 24); c.stroke(); if (on) { const g = c.createRadialGradient(lx, gy - 24, 1, lx, gy - 24, 26); g.addColorStop(0, 'rgba(255,214,122,.95)'); g.addColorStop(1, 'rgba(255,214,122,0)'); c.fillStyle = g; c.fillRect(lx - 28, gy - 52, 56, 56); } else { c.fillStyle = '#777'; c.beginPath(); c.arc(lx, gy - 24, 2.2, 0, 7); c.fill(); } }
  const y = v.hop ? gy + Math.floor((X - X0) / 40) * 3 - 6 : gy - 6;
  if (v.torch) { const g = c.createLinearGradient(X, 0, X + 80, 0); g.addColorStop(0, 'rgba(255,240,180,.7)'); g.addColorStop(1, 'rgba(255,240,180,0)'); c.fillStyle = g; c.beginPath(); c.moveTo(X + 4, y - 4); c.lineTo(X + 84, y - 26); c.lineTo(X + 84, y + 22); c.closePath(); c.fill(); }
  // trail
  if (v.trail === 'prints' || v.trail === 'glow') for (let x = X0 + 6, i = 0; x < X - 8; x += 11, i++) { c.fillStyle = v.trail === 'glow' ? 'rgba(90,220,255,.95)' : (v.pc || 'rgba(60,45,25,.55)'); if (v.trail === 'glow') { c.shadowColor = '#5adcff'; c.shadowBlur = 6; } c.beginPath(); c.ellipse(x, gy + 3 + (i % 2 ? 4 : -1), 2.2, 1.3, 0, 0, 7); c.fill(); c.shadowBlur = 0; }
  const offs = v.n === 1 ? [0] : v.n === 2 ? [0, -16] : [0, -15, -30, -45, -60];
  offs.forEach((o, i) => {
    const st = t * 9 + i * 1.3;
    if (v.box && i === 0) { c.fillStyle = '#a9824f'; c.fillRect(X - 9, y - 4, 20, 13); c.fillStyle = '#c7a06a'; c.beginPath(); c.moveTo(X - 9, y - 4); c.lineTo(X - 14, y - 9 + Math.sin(t * 3) * 2); c.lineTo(X - 5, y - 4); c.fill(); c.beginPath(); c.moveTo(X + 11, y - 4); c.lineTo(X + 16, y - 9 - Math.sin(t * 3) * 2); c.lineTo(X + 7, y - 4); c.fill(); puffling(c, X + 1, y - 3, .8, st); }
    else puffling(c, X + o, y, v.n > 2 ? .85 : 1, st, { rot: v.roll ? t * 7 : 0, flap: v.flap });
  });
  if (v.adult) puffin(c, X + 26 + Math.sin(t * 2) * 3, 16 + Math.sin(t * 3) * 3, .9, t * 12);
  if (v.fog) { cloud(c, (t * 12) % (W + 80) - 40, gy - 4, 9, .35); cloud(c, (t * 8 + 150) % (W + 80) - 40, gy + 6, 8, .3); }
  if (v.fx) particles(c, t, v.fx);
  pbar(c, p, '#ffb25a');
}

// ------------------------------------------------------------------ 3 fishing boat
const FB = [
  ['Trawler', 'Red-hulled trawler on a gentle swell.', { bg: 'day', sea: '#1b6b96', type: 'trawler' }],
  ['Rowboat', 'A rower with oars in the water.', { bg: 'sunrise', sea: '#c46a50', type: 'row' }],
  ['Longship', 'A square-sailed Norse ship.', { bg: 'day', sea: '#1b6b96', type: 'long' }],
  ['Lit cutter', 'Dusk; the cabin lamp glows.', { bg: 'dusk', sea: '#1c1740', type: 'cutter', lamp: 1 }],
  ['Lantern boat', 'Night sea with a hanging lantern.', { bg: 'night', sea: '#08101e', type: 'trawler', lamp: 1 }],
  ['Storm', 'Big waves, rain, the boat pitching.', { bg: 'storm', sea: '#2d3640', type: 'trawler', amp: 5, fx: 'rain' }],
  ['Sailboat', 'The sail belly breathes in the wind.', { bg: 'day', sea: '#1b6b96', type: 'sail' }],
  ['Trailing nets', 'Floats trail behind on a line.', { bg: 'day', sea: '#1b6b96', type: 'trawler', nets: 1 }],
  ['Gull escort', 'Gulls follow the boat.', { bg: 'day', sea: '#1b6b96', type: 'trawler', gulls: 1 }],
  ['Harbour arrival', 'The pier waits at the right.', { bg: 'sunrise', sea: '#c46a50', type: 'trawler', pier: 1 }],
  ['Little fleet', 'Three boats, the front one leads.', { bg: 'day', sea: '#1b6b96', type: 'trawler', fleet: 1 }],
  ['Foam wake', 'A long foamy wake.', { bg: 'sea', sea: '#0a2c47', type: 'cutter', wake: 1 }],
  ['Ice floes', 'Floes drift past.', { bg: 'snow', sea: '#33415e', type: 'trawler', ice: 1 }],
  ['Aurora sea', 'The sea shifts green and violet.', { bg: 'aurora', sea: '#08121c', type: 'trawler', aur: 1 }],
  ['Foghorn', 'Fog with expanding horn rings.', { bg: 'fog', sea: '#6b7a86', type: 'trawler', horn: 1 }],
  ['Sunrise', 'The sun lifts as the boat goes.', { bg: 'sunrise', sea: '#d98a60', type: 'trawler', sun: 1 }],
  ['Whale watch', 'A spout rises near the boat.', { bg: 'day', sea: '#1b6b96', type: 'cutter', whale: 1 }],
  ['Window lights', 'Windows lit against the night.', { bg: 'night', sea: '#08101e', type: 'cutter', lamp: 1, stars: 1 }],
  ['Lighthouse', 'A beam sweeps from the end of the line.', { bg: 'night', sea: '#08101e', type: 'trawler', light: 1 }],
  ['Towing the line', 'The boat tows the progress ribbon.', { bg: 'day', sea: '#1b6b96', type: 'trawler', tow: 1 }],
];
function fishingBoat(c, v, t, p) {
  bg(c, v.bg, t); const sy = H * .66, amp = v.amp || 2.4, X = XP(p);
  if (v.aur) for (let i = 0; i < 3; i++) { const g = c.createLinearGradient(0, 0, 0, sy); g.addColorStop(0, hsl(130 + i * 50 + t * 25, 80, 55, 0)); g.addColorStop(.5, hsl(130 + i * 50 + t * 25, 80, 55, .35)); g.addColorStop(1, hsl(130 + i * 50 + t * 25, 80, 55, 0)); c.fillStyle = g; c.fillRect(0, 0, W, sy); }
  if (v.sun) { c.fillStyle = 'rgba(255,230,160,.9)'; c.beginPath(); c.arc(W * .82, sy - 4 - p * 22, 10, 0, 7); c.fill(); }
  if (v.light) { const a = t * 1.3, lx = W - 22; c.fillStyle = '#d8d2c0'; c.fillRect(lx - 3, sy - 22, 6, 22); c.fillStyle = '#c4392c'; c.fillRect(lx - 3, sy - 14, 6, 4); const g = c.createLinearGradient(lx, 0, lx - 150 * Math.cos(a), 0); g.addColorStop(0, 'rgba(255,240,170,.6)'); g.addColorStop(1, 'rgba(255,240,170,0)'); c.fillStyle = g; c.beginPath(); c.moveTo(lx, sy - 20); c.lineTo(lx - 140 * Math.cos(a), sy - 20 - 40 * Math.sin(a)); c.lineTo(lx - 140 * Math.cos(a), sy - 20 + 20); c.closePath(); c.fill(); }
  if (v.pier) { c.fillStyle = '#6b4a2a'; c.fillRect(W - 44, sy - 6, 44, 4); for (let i = 0; i < 3; i++) c.fillRect(W - 40 + i * 16, sy - 4, 3, 16); }
  if (v.whale) { const k = frac(t * .5); c.strokeStyle = 'rgba(220,240,255,' + (1 - k) + ')'; c.lineWidth = 2; for (let i = -1; i <= 1; i++) { c.beginPath(); c.moveTo(X + 54, sy - 2); c.quadraticCurveTo(X + 54 + i * 8, sy - 22 * (1 - k * .3), X + 54 + i * 14, sy - 10 + k * 8); c.stroke(); } c.fillStyle = '#10222f'; c.beginPath(); c.ellipse(X + 54, sy + 1, 12, 4, 0, Math.PI, 0); c.fill(); }
  if (v.gulls) for (let i = 0; i < 3; i++) gull(c, X - 8 - i * 14 + Math.sin(t * 2 + i) * 3, 16 + i * 6 + Math.sin(t * 3 + i) * 3, 1, t + i);
  sea(c, t, sy, v.sea, amp, 'rgba(255,255,255,.3)');
  if (v.ice) for (let i = 0; i < 5; i++) { const ix = ((i * 80 - t * 14) % (W + 40) + W + 40) % (W + 40) - 20, iy = waveY(ix, t, sy, amp) + 3; c.fillStyle = '#e8f1fb'; c.beginPath(); c.moveTo(ix - 9, iy + 3); c.lineTo(ix - 4, iy - 3); c.lineTo(ix + 6, iy - 2); c.lineTo(ix + 10, iy + 3); c.closePath(); c.fill(); }
  const slope = Math.atan2(waveY(X + 3, t, sy, amp) - waveY(X - 3, t, sy, amp), 6) * 1.1, by = waveY(X, t, sy, amp) - 5;
  if (v.wake || v.nets || v.tow) { c.strokeStyle = v.tow ? '#ffd23a' : 'rgba(255,255,255,.7)'; c.lineWidth = v.tow ? 2 : 1.6; c.beginPath(); for (let x = X0; x < X - 14; x += 4) { const yy = waveY(x, t, sy, amp) + 2; x === X0 ? c.moveTo(x, yy) : c.lineTo(x, yy); } c.stroke(); }
  if (v.wake) for (let i = 0; i < 24; i++) { const a = frac(t * .9 + i / 24); c.fillStyle = 'rgba(255,255,255,' + (1 - a) * .6 + ')'; c.beginPath(); c.arc(X - 14 - a * 60, waveY(X - 14 - a * 60, t, sy, amp) + 2 + Math.sin(i) * 2, 1.6, 0, 7); c.fill(); }
  if (v.nets) for (let i = 1; i <= 4; i++) { c.fillStyle = '#e05a2a'; c.beginPath(); c.arc(X - 14 - i * 12, waveY(X - 14 - i * 12, t, sy, amp) + 1, 2.2, 0, 7); c.fill(); }
  const fleet = v.fleet ? [[0, 0, 1], [-46, 2, .75], [-86, 3, .6]] : [[0, 0, 1]];
  for (const [ox, oy, s] of fleet) { const bx = X + ox, byy = waveY(bx, t, sy, amp) - 5 * s + oy; boat(c, bx, byy, s, slope, v.type, t, { hull: ox ? '#2f6f9f' : undefined }); if (v.lamp) { const g = c.createRadialGradient(bx, byy - 8, 1, bx, byy - 8, 24); g.addColorStop(0, 'rgba(255,214,122,.7)'); g.addColorStop(1, 'rgba(255,214,122,0)'); c.fillStyle = g; c.fillRect(bx - 26, byy - 34, 52, 52); } }
  if (v.horn) for (let i = 0; i < 3; i++) { const k = frac(t * .5 + i / 3); c.strokeStyle = 'rgba(255,255,255,' + (1 - k) * .7 + ')'; c.lineWidth = 1.4; c.beginPath(); c.arc(X, by - 8, 6 + k * 34, -1, 1); c.stroke(); }
  if (v.fx) particles(c, t, v.fx);
  pbar(c, p, '#ffcf5a');
}

// ------------------------------------------------------------------ 4 volcano glow (colour cycling)
const VG = [
  ['Classic lava', 'A glowing crack, steady orange.', { pal: 'fixed', h: 22, ex: 'embers' }],
  ['Hue-cycling fire', 'Red to yellow and back, slowly.', { pal: 'osc', ex: 'embers' }],
  ['Magma pulse', 'The whole crack breathes brighter and dimmer.', { pal: 'pulse', h: 18, ex: 'none' }],
  ['Ember sparks', 'A fountain of sparks at the head.', { pal: 'fixed', h: 26, ex: 'fountain' }],
  ['Lava lamp', 'Molten blobs rise and fall.', { pal: 'osc', ex: 'blobs' }],
  ['Cooling crust', 'Bright head, cooling to black crust behind.', { pal: 'cool', ex: 'embers' }],
  ['Cracked crust', 'Black rock with glowing fissures.', { pal: 'crust', h: 20, ex: 'none' }],
  ['Eruption', 'A fountain and glow at the head.', { pal: 'osc', ex: 'fountain', big: 1 }],
  ['Ash cloud', 'Grey ash above the lava.', { pal: 'fixed', h: 16, ex: 'ash' }],
  ['Rainbow cycle', 'The full spectrum rolls through the lava.', { pal: 'rainbow', ex: 'embers' }],
  ['Sulphur flame', 'Hotter yellow to blue edge.', { pal: 'blue', ex: 'embers' }],
  ['Obsidian shine', 'Glassy highlights over the glow.', { pal: 'fixed', h: 12, ex: 'shine' }],
  ['Night halo', 'A big soft halo around the head.', { pal: 'osc', ex: 'halo' }],
  ['Smoke plume', 'A thick plume drifts away.', { pal: 'fixed', h: 24, ex: 'smoke' }],
  ['Lava river', 'A diagonal river down a slope.', { pal: 'osc', ex: 'river' }],
  ['Crater rings', 'Rings of heat expand from the head.', { pal: 'pulse', h: 22, ex: 'rings' }],
  ['Heat haze', 'Shimmering air above the crack.', { pal: 'fixed', h: 28, ex: 'haze' }],
  ['Basalt and lava', 'Dark columns beside the glow.', { pal: 'osc', ex: 'columns' }],
  ['Cinder cone', 'A cone silhouette with a lava path.', { pal: 'osc', ex: 'cone' }],
  ['Two-tone cycle', 'Orange and magenta trade places.', { pal: 'duo', ex: 'embers' }],
];
function volcano(c, v, t, p) {
  bg(c, v.ex === 'ash' || v.ex === 'smoke' ? 'ash' : 'lava', t); const X = XP(p), y = v.ex === 'river' ? 0 : H * .62;
  if (v.ex === 'columns') { c.fillStyle = '#1a1c21'; for (let i = 0; i < 22; i++) { const h = 12 + rnd(i) * 26; c.fillRect(X0 + i * 15, y - h, 12, h + 6); } }
  if (v.ex === 'cone') { c.fillStyle = '#17120f'; c.beginPath(); c.moveTo(0, H); c.lineTo(110, 14); c.lineTo(250, H); c.fill(); }
  const stops = () => {
    const o = Math.sin(t * .8) * .5 + .5;
    switch (v.pal) {
      case 'osc': return [[0, hsl(4 + o * 20, 90, 28)], [.6, hsl(14 + o * 20, 100, 50)], [1, hsl(40 + o * 18, 100, 62)]];
      case 'rainbow': return [[0, hsl(t * 40, 90, 40)], [.5, hsl(t * 40 + 120, 90, 50)], [1, hsl(t * 40 + 240, 90, 60)]];
      case 'cool': return [[0, '#120806'], [.55, '#8a1f0c'], [.9, '#ff6a1a'], [1, '#fff0a0']];
      case 'crust': return [[0, '#1b0d08'], [.5, '#3a1a0c'], [1, hsl(20, 100, 55)]];
      case 'blue': return [[0, '#7a1a08'], [.5, '#ff8a1a'], [.85, '#fff1a0'], [1, '#8fd0ff']];
      case 'duo': return [[0, hsl(20 + Math.sin(t) * 60, 95, 45)], [1, hsl(330 - Math.sin(t) * 60, 95, 55)]];
      case 'pulse': return [[0, hsl(v.h, 100, 25 + o * 15)], [1, hsl(v.h + 14, 100, 45 + o * 20)]];
      default: return [[0, hsl(v.h - 8, 100, 25)], [1, hsl(v.h + 14, 100, 55)]];
    }
  };
  const g = c.createLinearGradient(X0, 0, Math.max(X, X0 + 20), 0); for (const [k, col] of stops()) g.addColorStop(k, col);
  const wob = x => (v.ex === 'river' ? 8 + (x - X0) / TW * (H - 24) : y) + Math.sin(x * .09 + t * 2) * 1.5;
  // crack
  const lw = v.ex === 'rings' || v.big ? 8 : 6;
  c.lineCap = 'round'; c.lineWidth = lw + 3; c.strokeStyle = 'rgba(0,0,0,.45)'; c.beginPath(); for (let x = X0; x <= X; x += 4) x === X0 ? c.moveTo(x, wob(x)) : c.lineTo(x, wob(x)); c.stroke();
  c.strokeStyle = g; c.lineWidth = lw; c.shadowColor = 'rgba(255,120,30,.9)'; c.shadowBlur = v.ex === 'halo' ? 22 : 9; c.beginPath(); for (let x = X0; x <= X; x += 4) x === X0 ? c.moveTo(x, wob(x)) : c.lineTo(x, wob(x)); c.stroke(); c.shadowBlur = 0;
  c.strokeStyle = 'rgba(30,14,8,.8)'; c.lineWidth = lw; c.setLineDash([lw * .9, lw * 5]); c.beginPath(); c.moveTo(X, wob(X)); c.lineTo(X0 + TW, wob(X0 + TW)); c.stroke(); c.setLineDash([]);
  const hy = wob(X), head = stops().pop()[1];
  if (v.ex === 'embers' || v.ex === 'fountain') for (let i = 0; i < (v.big ? 18 : 10); i++) { const a = frac(t * 1.2 + i / 10), vx = (rnd(i) - .5) * (v.ex === 'fountain' ? 42 : 20); c.globalAlpha = 1 - a; c.fillStyle = head; c.beginPath(); c.arc(X + vx * a, hy - Math.sin(a * Math.PI) * (v.ex === 'fountain' ? 30 : 16) - a * 4 + a * a * 20, 1.8 * (1 - a * .6) + .5, 0, 7); c.fill(); } c.globalAlpha = 1;
  if (v.ex === 'blobs') for (let i = 0; i < 6; i++) { const a = frac(t * .35 + i / 6); c.fillStyle = head; c.beginPath(); c.arc(X0 + rnd(i) * (X - X0), hy - Math.sin(a * Math.PI) * 18, 2 + rnd(i + 4) * 3, 0, 7); c.fill(); }
  if (v.ex === 'ash' || v.ex === 'smoke') for (let i = 0; i < 8; i++) { const a = frac(t * .3 + i / 8); c.globalAlpha = (1 - a) * (v.ex === 'smoke' ? .7 : .5); c.fillStyle = v.ex === 'smoke' ? '#8a8a92' : '#555059'; c.beginPath(); c.arc(X + a * 40, hy - 6 - a * 34, 5 + a * (v.ex === 'smoke' ? 10 : 6), 0, 7); c.fill(); } c.globalAlpha = 1;
  if (v.ex === 'halo') { const r = c.createRadialGradient(X, hy, 2, X, hy, 54); r.addColorStop(0, head.replace(/[\d.]+\)$/, '.7)')); r.addColorStop(1, 'rgba(255,100,20,0)'); c.fillStyle = r; c.fillRect(X - 56, 0, 112, H); }
  if (v.ex === 'rings') for (let i = 0; i < 3; i++) { const a = frac(t * .6 + i / 3); c.strokeStyle = 'rgba(255,160,60,' + (1 - a) + ')'; c.lineWidth = 2; c.beginPath(); c.ellipse(X, hy, 4 + a * 26, 2 + a * 8, 0, 0, 7); c.stroke(); }
  if (v.ex === 'haze') for (let i = 0; i < 6; i++) { c.strokeStyle = 'rgba(255,200,140,.25)'; c.lineWidth = 1.5; c.beginPath(); for (let x = X0; x < X; x += 5) { const yy = y - 12 - i * 3 + Math.sin(x * .12 + t * 4 + i) * 2; x === X0 ? c.moveTo(x, yy) : c.lineTo(x, yy); } c.stroke(); }
  if (v.ex === 'shine') { c.strokeStyle = 'rgba(255,255,255,.45)'; c.lineWidth = 1.2; c.beginPath(); for (let x = X0; x < X; x += 4) { const yy = wob(x) - 2; x === X0 ? c.moveTo(x, yy) : c.lineTo(x, yy); } c.stroke(); }
  pbar(c, p, head);
}

// ------------------------------------------------------------------ 5 aurora ribbon (colour animation)
const AU = [
  ['Classic', 'Green to violet, a slow shimmer.', { ty: 'ribbon', h0: 150, h1: 270, cyc: 0 }],
  ['Hue drift', 'The whole palette slides around.', { ty: 'ribbon', h0: 130, h1: 250, cyc: 30 }],
  ['Full spectrum', 'A rainbow rolls along the ribbon.', { ty: 'ribbon', h0: 0, h1: 300, cyc: 60 }],
  ['Green curtain', 'Vertical rays, classic green.', { ty: 'curtain', h0: 135, h1: 160, cyc: 0 }],
  ['Red high aurora', 'Pink and red rays.', { ty: 'curtain', h0: 330, h1: 20, cyc: 0 }],
  ['Sinuous', 'A ribbon that waves up and down.', { ty: 'wave', h0: 150, h1: 280, cyc: 12 }],
  ['Three layers', 'Three overlapping ribbons.', { ty: 'layers', h0: 140, h1: 280, cyc: 18 }],
  ['Corona', 'Light bursts from the head.', { ty: 'corona', h0: 160, h1: 270, cyc: 20 }],
  ['Water reflection', 'Mirrored in the sea below.', { ty: 'reflect', h0: 150, h1: 270, cyc: 15 }],
  ['Sparkle', 'Sparkles in the ribbon.', { ty: 'sparkle', h0: 150, h1: 290, cyc: 20 }],
  ['Cold blue', 'Blue and white, icy.', { ty: 'ribbon', h0: 190, h1: 225, cyc: 8 }],
  ['Pastel', 'Soft pastels, slow.', { ty: 'ribbon', h0: 160, h1: 320, cyc: 10, sat: 55, lig: 72 }],
  ['Fast shimmer', 'Quick colour flicker.', { ty: 'ribbon', h0: 140, h1: 280, cyc: 90, speed: 3 }],
  ['Pulsing rays', 'Rays pulse in turn.', { ty: 'curtain', h0: 150, h1: 280, cyc: 20, pulse: 1 }],
  ['Split head', 'The head changes colour from the tail.', { ty: 'split', h0: 140, h1: 300, cyc: 25 }],
  ['Spiral', 'A twisting ribbon.', { ty: 'spiral', h0: 150, h1: 290, cyc: 25 }],
  ['Moon and stars', 'Starry sky, moon, calm ribbon.', { ty: 'ribbon', h0: 150, h1: 250, cyc: 6, moon: 1 }],
  ['Stacked bands', 'Four thin bands, offset colours.', { ty: 'bands', h0: 130, h1: 300, cyc: 25 }],
  ['Veil', 'A wide faint veil.', { ty: 'veil', h0: 150, h1: 270, cyc: 15 }],
  ['Neon', 'High-saturation, glowing.', { ty: 'ribbon', h0: 150, h1: 320, cyc: 45, glow: 1 }],
];
function aurora(c, v, t, p) {
  bg(c, 'aurora', t); const X = XP(p), sat = v.sat || 85, lig = v.lig || 58, sp = v.speed || 1, ty = v.ty, cy = H * .46;
  const col = (x, a) => { const k = (x - X0) / TW; return hsl(lerp(v.h0, v.h1, k) + t * v.cyc * sp + Math.sin(t * 2 * sp + x * .03) * 8, sat, lig, a); };
  if (v.moon) { c.fillStyle = '#f4f1de'; c.beginPath(); c.arc(W * .84, 14, 6, 0, 7); c.fill(); }
  if (v.glow) { c.shadowColor = col(X, 1); c.shadowBlur = 14; }
  const ribbon = (yy, th, a, ph = 0, amp = 3) => { c.lineWidth = th; c.lineCap = 'round'; for (let x = X0; x < X; x += 3) { c.strokeStyle = col(x, a); c.beginPath(); c.moveTo(x, yy + Math.sin(x * .05 + t * 2 * sp + ph) * amp); c.lineTo(x + 3.4, yy + Math.sin((x + 3) * .05 + t * 2 * sp + ph) * amp); c.stroke(); } };
  if (ty === 'ribbon' || ty === 'reflect' || ty === 'sparkle' || ty === 'split') { ribbon(cy, 9, .92); ribbon(cy - 5, 5, .4, 1); if (ty === 'reflect') { c.save(); c.translate(0, H * .92); c.scale(1, -.5); c.globalAlpha = .3; ribbon(cy, 9, .9); c.restore(); } }
  if (ty === 'wave') ribbon(cy, 8, .92, 0, 12);
  if (ty === 'layers') { ribbon(cy + 6, 6, .55, 0, 3); ribbon(cy, 7, .6, 2, 5); ribbon(cy - 6, 5, .55, 4, 4); }
  if (ty === 'bands') for (let i = 0; i < 4; i++) ribbon(cy - 12 + i * 8, 3.4, .85, i, 2);
  if (ty === 'veil') { c.save(); c.filter = 'blur(2px)'; ribbon(cy, 22, .3, 0, 5); c.restore(); ribbon(cy, 5, .8); }
  if (ty === 'spiral') for (let i = 0; i < 2; i++) { c.lineWidth = 5; for (let x = X0; x < X; x += 3) { c.strokeStyle = col(x, .85); const a = x * .09 + t * 3 + i * Math.PI, a2 = (x + 3) * .09 + t * 3 + i * Math.PI; c.beginPath(); c.moveTo(x, cy + Math.sin(a) * 11); c.lineTo(x + 3.4, cy + Math.sin(a2) * 11); c.stroke(); } }
  if (ty === 'curtain') for (let x = X0; x < X; x += 4) { const hh = (14 + rnd(x | 0) * 24) * (v.pulse ? .5 + .5 * Math.sin(t * 4 + x * .08) : 1) * (.85 + .15 * Math.sin(t * 2 + x * .2)), g = c.createLinearGradient(0, cy - hh, 0, cy + 10); g.addColorStop(0, col(x, 0)); g.addColorStop(.7, col(x, .85)); g.addColorStop(1, col(x, .15)); c.fillStyle = g; c.fillRect(x, cy - hh, 3.2, hh + 10); }
  if (ty === 'corona') { ribbon(cy, 7, .8); for (let i = 0; i < 14; i++) { const a = i / 14 * Math.PI * 2 + t * .8, r = 12 + Math.sin(t * 3 + i) * 5; c.strokeStyle = col(X - 20 + i * 2, .6); c.lineWidth = 1.6; c.beginPath(); c.moveTo(X, cy); c.lineTo(X + Math.cos(a) * r * 1.6, cy + Math.sin(a) * r); c.stroke(); } }
  if (ty === 'split') { c.fillStyle = hsl(40 + t * 60, 95, 62, .95); c.beginPath(); c.arc(X, cy, 6, 0, 7); c.fill(); }
  if (ty === 'sparkle') for (let i = 0; i < 14; i++) { const a = frac(t * 1.4 + i / 14), px = X0 + rnd(i) * (X - X0); c.globalAlpha = Math.sin(a * Math.PI); c.fillStyle = '#fff'; c.fillRect(px, cy - 12 + rnd(i + 3) * 24, 1.8, 1.8); } c.globalAlpha = 1;
  c.shadowBlur = 0;
  pbar(c, p, col(X, 1));
}

// ------------------------------------------------------------------ 6 laufabrauð lace
const LC = [
  ['Diamonds', 'Rows of cut diamonds.', 'diamond'], ['Leaves', 'Leaf shapes, the namesake.', 'leaf'], ['Scallops', 'Scalloped arcs.', 'scallop'], ['Zigzag', 'A knife zigzag.', 'zigzag'],
  ['Snowflake', 'Six-armed rosettes.', 'snow'], ['Fishbone', 'A herring-bone cut.', 'fish'], ['Waves', 'Wavy slits.', 'wave'], ['Hearts', 'Little hearts.', 'heart'], ['Stars', 'Eight-point stars.', 'star'],
  ['Rune cut', 'A rune in each cell.', 'rune'], ['Lattice', 'A diagonal lattice.', 'lattice'], ['Flowers', 'Four-petal flowers.', 'flower'], ['Pine', 'Stacked pine triangles.', 'pine'], ['Spiral', 'Spiral curls.', 'spiral'],
  ['Triangles', 'Alternating triangles.', 'tri'], ['Fret', 'A stepped fret.', 'fret'], ['Crescents', 'Crescent moons.', 'moon'], ['Braid', 'A braided band.', 'braid'], ['Holly', 'Holly leaves.', 'holly'], ['Cross-hatch', 'Fine crossed cuts.', 'hatch'],
];
const RUNES = 'ᚠᚢᚦᚨᚱᚲᚷᚹᚺᚾᛁᛃᛇᛈᛉᛊᛏᛒᛖᛗᛚᛜᛞᛟ';
const YNAMES = ['Fé', 'Úr', 'Þurs', 'Óss', 'Reið', 'Kaun', 'Hagall', 'Nauðr', 'Ísa', 'Ár', 'Sól', 'Týr', 'Bjarkan', 'Maðr', 'Lögr', 'Ýr'];
const RNAMES = ['Fehu', 'Uruz', 'Thurisaz', 'Ansuz', 'Raido', 'Kaunan', 'Gebo', 'Wunjo', 'Hagalaz', 'Nauthiz', 'Isaz', 'Jera', 'Eihwaz', 'Perthro', 'Algiz', 'Sowilo', 'Tiwaz', 'Berkanan', 'Ehwaz', 'Mannaz', 'Laguz', 'Ingwaz', 'Dagaz', 'Othala'];
function cut(c, kind, x, y, u, i, t) {
  c.save(); c.translate(x, y); c.fillStyle = '#0d0f13'; c.strokeStyle = '#0d0f13'; c.lineWidth = 1.5; c.lineCap = 'round';
  const poly = pts => { c.beginPath(); pts.forEach(([a, b], k) => k ? c.lineTo(a, b) : c.moveTo(a, b)); c.closePath(); c.fill(); };
  switch (kind) {
    case 'diamond': poly([[0, -u], [u * .6, 0], [0, u], [-u * .6, 0]]); break;
    case 'leaf': c.rotate(i % 2 ? .7 : -.7); c.beginPath(); c.ellipse(0, 0, u * .35, u, 0, 0, 7); c.fill(); break;
    case 'scallop': c.beginPath(); c.arc(0, u * .4, u * .8, Math.PI, 0); c.stroke(); c.beginPath(); c.arc(0, u * .4, u * .45, Math.PI, 0); c.stroke(); break;
    case 'zigzag': c.beginPath(); c.moveTo(-u, u * .6); c.lineTo(-u * .5, -u * .6); c.lineTo(0, u * .6); c.lineTo(u * .5, -u * .6); c.lineTo(u, u * .6); c.stroke(); break;
    case 'snow': for (let k = 0; k < 6; k++) { c.rotate(Math.PI / 3); c.beginPath(); c.moveTo(0, 0); c.lineTo(0, -u); c.moveTo(0, -u * .55); c.lineTo(u * .3, -u * .8); c.moveTo(0, -u * .55); c.lineTo(-u * .3, -u * .8); c.stroke(); } break;
    case 'fish': c.beginPath(); c.moveTo(0, -u); c.lineTo(0, u); for (let k = -2; k <= 2; k++) { c.moveTo(0, k * u * .4); c.lineTo(u * .6, k * u * .4 - u * .35); c.moveTo(0, k * u * .4); c.lineTo(-u * .6, k * u * .4 - u * .35); } c.stroke(); break;
    case 'wave': c.beginPath(); for (let k = -u; k <= u; k += 2) c.lineTo(k, Math.sin(k * .8) * u * .4); c.stroke(); break;
    case 'heart': c.beginPath(); c.moveTo(0, u * .7); c.bezierCurveTo(-u, 0, -u * .5, -u * .8, 0, -u * .3); c.bezierCurveTo(u * .5, -u * .8, u, 0, 0, u * .7); c.fill(); break;
    case 'star': for (let k = 0; k < 4; k++) { c.rotate(Math.PI / 4); c.beginPath(); c.moveTo(0, -u); c.lineTo(0, u); c.stroke(); } break;
    case 'rune': c.font = (u * 2) + 'px ' + FONT; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(RUNES[i % 24], 0, 0); break;
    case 'lattice': c.beginPath(); c.moveTo(-u, -u); c.lineTo(u, u); c.moveTo(-u, u); c.lineTo(u, -u); c.stroke(); break;
    case 'flower': for (let k = 0; k < 4; k++) { c.rotate(Math.PI / 2); c.beginPath(); c.ellipse(0, -u * .5, u * .28, u * .5, 0, 0, 7); c.fill(); } break;
    case 'pine': poly([[0, -u], [u * .6, -u * .1], [-u * .6, -u * .1]]); poly([[0, -u * .4], [u * .8, u * .6], [-u * .8, u * .6]]); break;
    case 'spiral': c.beginPath(); for (let a = 0; a < 12; a += .4) c.lineTo(Math.cos(a) * a * u * .08, Math.sin(a) * a * u * .08); c.stroke(); break;
    case 'tri': poly(i % 2 ? [[0, -u], [u * .7, u * .7], [-u * .7, u * .7]] : [[0, u], [u * .7, -u * .7], [-u * .7, -u * .7]]); break;
    case 'fret': c.beginPath(); c.moveTo(-u, u * .6); c.lineTo(-u, -u * .6); c.lineTo(u * .3, -u * .6); c.lineTo(u * .3, 0); c.lineTo(-u * .4, 0); c.stroke(); break;
    case 'moon': c.beginPath(); c.arc(0, 0, u * .8, .6, Math.PI * 2 - .6); c.arc(u * .35, 0, u * .6, Math.PI * 2 - 1.1, 1.1, true); c.fill(); break;
    case 'braid': c.beginPath(); c.moveTo(-u, -u * .4); c.bezierCurveTo(-u * .3, -u * .4, u * .3, u * .4, u, u * .4); c.moveTo(-u, u * .4); c.bezierCurveTo(-u * .3, u * .4, u * .3, -u * .4, u, -u * .4); c.stroke(); break;
    case 'holly': for (const s of [-1, 1]) { c.save(); c.rotate(s * .9); c.beginPath(); c.moveTo(0, 0); for (let k = 0; k < 5; k++) { c.lineTo((k % 2 ? 1 : .7) * u * .3 * (k % 2 ? 1 : -1), -k * u * .22); } c.lineTo(0, -u); c.closePath(); c.fill(); c.restore(); } break;
    default: c.beginPath(); for (let k = -2; k <= 2; k++) { c.moveTo(-u, k * u * .4); c.lineTo(u, k * u * .4); c.moveTo(k * u * .4, -u); c.lineTo(k * u * .4, u); } c.stroke();
  }
  c.restore();
}
function lace(c, v, t, p) {
  bg(c, 'dark', t); const X = XP(p), y0 = 12, h = 38;
  c.fillStyle = '#d9b97d'; rr(c, X0 - 2, y0, TW + 4, h, 8); c.fill(); c.fillStyle = 'rgba(120,80,30,.15)'; for (let i = 0; i < 26; i++) c.fillRect(X0 + rnd(i) * TW, y0 + rnd(i + 3) * h, 5, 2);
  c.fillStyle = '#9b7a45'; for (let x = X0 + 4; x < X0 + TW; x += 14) { c.beginPath(); c.arc(x, y0, 4, 0, Math.PI); c.fill(); c.beginPath(); c.arc(x, y0 + h, 4, Math.PI, 0); c.fill(); }
  c.save(); c.beginPath(); c.rect(X0 - 2, y0, X - X0 + 2, h); c.clip();
  for (let x = X0 + 14, i = 0; x < X0 + TW; x += 26, i++) cut(c, v, x, y0 + h / 2, 11, i, t);
  c.restore();
  // knife at the head and flour dust
  c.save(); c.translate(X, y0 + h / 2 + Math.sin(t * 8) * 2); c.rotate(-.6); c.fillStyle = '#cfd6df'; c.fillRect(0, -2, 18, 4); c.fillStyle = '#6a4a2a'; c.fillRect(-9, -2.6, 10, 5.2); c.restore();
  for (let i = 0; i < 9; i++) { const a = frac(t * .9 + i / 9); c.globalAlpha = 1 - a; c.fillStyle = '#fff'; c.beginPath(); c.arc(X + (rnd(i) - .4) * 16, y0 + h / 2 - a * 12, 1.2, 0, 7); c.fill(); } c.globalAlpha = 1;
  pbar(c, p, '#e0b84e');
}

// ------------------------------------------------------------------ 7 Grýla's cauldron
const GC = [
  ['Winter stew', 'Brown stew rising in an iron pot.', { liq: '#8a5a2a', top: '#b98245', fire: 1, bub: 1 }],
  ['Green brew', 'A witch-green brew.', { liq: '#3a9a3a', top: '#7be07b', fire: 1, bub: 1, spark: 1 }],
  ['Purple brew', 'Purple with rising sparkles.', { liq: '#6b3aa8', top: '#b690f0', fire: 1, bub: 1, spark: 1 }],
  ['Golden broth', 'A rich golden broth.', { liq: '#d8a02a', top: '#ffe08a', fire: 1, bub: 1 }],
  ['Skyr pot', 'Thick white skyr.', { liq: '#e8edf2', top: '#ffffff', fire: 1, bub: 0 }],
  ['Stirred', 'A ladle stirs it round.', { liq: '#8a5a2a', top: '#b98245', fire: 1, bub: 1, ladle: 1 }],
  ['Big bubbles', 'Big slow bubbles pop at the top.', { liq: '#a83a2a', top: '#e0705a', fire: 1, bub: 2 }],
  ['Steam columns', 'Steam columns climb.', { liq: '#8a5a2a', top: '#b98245', fire: 1, bub: 1, steam: 1 }],
  ['Roaring fire', 'High flames lick the pot.', { liq: '#8a5a2a', top: '#b98245', fire: 2, bub: 1 }],
  ['Hanging pot', 'Hung from a chain.', { liq: '#8a5a2a', top: '#b98245', fire: 1, bub: 1, chain: 1 }],
  ['Two pots', 'Two pots; the second fills after the first.', { liq: '#8a5a2a', top: '#b98245', fire: 1, bub: 1, two: 1 }],
  ['Embers', 'Embers float up from the coals.', { liq: '#8a5a2a', top: '#b98245', fire: 1, bub: 1, embers: 1 }],
  ['Overflow', 'Foam spills at the top when it is nearly full.', { liq: '#e8edf2', top: '#ffffff', fire: 1, bub: 1, foam: 1 }],
  ['Magic sparkle', 'A sparkle swirl in the pot.', { liq: '#2a6fa8', top: '#7fd0ff', fire: 1, bub: 1, spark: 1 }],
  ['Ring around the pot', 'The progress runs round the pot as a ring.', { liq: '#8a5a2a', top: '#b98245', fire: 1, bub: 1, ring: 1 }],
  ['Fire bar', 'A bar of fire under the pot.', { liq: '#8a5a2a', top: '#b98245', fire: 1, bub: 1, firebar: 1 }],
  ['Campfire night', 'A night camp with stars.', { liq: '#8a5a2a', top: '#b98245', fire: 1, bub: 1, night: 1 }],
  ['Rune circle', 'Runes circle the pot.', { liq: '#2a6fa8', top: '#7fd0ff', fire: 1, bub: 1, runes: 1 }],
  ['Yule Cat', 'Two eyes watch from the dark.', { liq: '#8a5a2a', top: '#b98245', fire: 1, bub: 1, cat: 1 }],
  ['Thirteen bubbles', 'One bubble per Yule Lad lights as it fills.', { liq: '#8a5a2a', top: '#b98245', fire: 1, bub: 1, thirteen: 1 }],
];
function cauldron(c, v, t, p) {
  bg(c, v.night ? 'night' : 'dark', t); const cx = v.two ? W * .3 : W / 2, base = H - 17, pw = 52, ph = 32, top = base - ph - 6;
  const pot = (cx, fill) => {
    if (v.chain) { c.strokeStyle = '#666'; c.lineWidth = 1.5; c.beginPath(); c.moveTo(cx, 0); c.lineTo(cx, top - 4); c.stroke(); }
    // flames
    if (v.fire) for (let i = 0; i < 6 * v.fire; i++) { const a = frac(t * 2 + i / 6), fx = cx + (rnd(i) - .5) * pw * 1.1; c.globalAlpha = 1 - a * .8; c.fillStyle = a < .4 ? '#ffd23a' : '#ff6a1a'; c.beginPath(); c.moveTo(fx - 4, base + 4); c.quadraticCurveTo(fx, base + 4 - (14 + 8 * v.fire) * (1 - a), fx + 4, base + 4); c.fill(); } c.globalAlpha = 1;
    c.fillStyle = '#6a3a1a'; for (let i = 0; i < 4; i++) c.fillRect(cx - 18 + i * 9, base + 3, 8, 5);
    // pot body
    c.save(); c.beginPath(); c.ellipse(cx, base - ph / 2, pw / 2, ph / 2 + 2, 0, 0, 7); c.clip();
    c.fillStyle = '#16181c'; c.fillRect(cx - pw, top - 4, pw * 2, ph + 10);
    const ly = base - 2 - (ph - 2) * fill; c.fillStyle = v.liq; c.fillRect(cx - pw, ly, pw * 2, ph); c.fillStyle = v.top; c.fillRect(cx - pw, ly, pw * 2, 2.2);
    if (v.bub) for (let i = 0; i < 5; i++) { const a = frac(t * (v.bub === 2 ? .5 : 1.1) + i / 5), r = (v.bub === 2 ? 3 : 1.8) * (.6 + a * .5); c.fillStyle = 'rgba(255,255,255,.55)'; c.beginPath(); c.arc(cx - 12 + i * 6 + Math.sin(t + i) * 1.5, ly + 4 + (1 - a) * Math.max(0, base - ly - 8), r, 0, 7); c.fill(); }
    c.restore();
    c.strokeStyle = '#2b2e35'; c.lineWidth = 3; c.beginPath(); c.ellipse(cx, base - ph / 2, pw / 2, ph / 2 + 2, 0, 0, 7); c.stroke();
    c.fillStyle = '#2b2e35'; c.fillRect(cx - pw / 2 - 3, top - 1, pw + 6, 3);
    if (v.foam && fill > .85) { c.fillStyle = '#fff'; for (let i = 0; i < 6; i++) { c.beginPath(); c.arc(cx - 14 + i * 5.6, top - 1 + Math.sin(t * 4 + i) * 1, 3.4 + (fill - .85) * 14, 0, 7); c.fill(); } }
    if (v.steam) for (let i = 0; i < 3; i++) { const a = frac(t * .5 + i / 3); c.globalAlpha = (1 - a) * .6; c.fillStyle = '#d8dde4'; c.beginPath(); c.arc(cx - 8 + i * 8 + Math.sin(a * 6) * 4, top - a * 30, 4 + a * 5, 0, 7); c.fill(); } c.globalAlpha = 1;
    if (v.ladle) { c.save(); c.translate(cx, top + 6); c.rotate(Math.sin(t * 3) * .5 - .5); c.strokeStyle = '#a9824f'; c.lineWidth = 2.4; c.beginPath(); c.moveTo(0, 0); c.lineTo(8, -30); c.stroke(); c.restore(); }
    if (v.spark) for (let i = 0; i < 8; i++) { const a = frac(t * .9 + i / 8); c.globalAlpha = Math.sin(a * Math.PI); c.fillStyle = v.top; c.fillRect(cx - 12 + rnd(i) * 24, top - 4 - a * 30, 2, 2); } c.globalAlpha = 1;
  };
  if (v.firebar) { const X = XP(p); const g = c.createLinearGradient(X0, 0, X, 0); g.addColorStop(0, '#7a1a08'); g.addColorStop(1, '#ffd23a'); c.fillStyle = g; rr(c, X0, base + 4, Math.max(6, X - X0), 5, 2.5); c.fill(); }
  if (v.two) { pot(cx, clamp(p * 2)); pot(W * .7, clamp(p * 2 - 1)); } else pot(cx, p);
  if (v.embers) for (let i = 0; i < 10; i++) { const a = frac(t * .8 + i / 10); c.globalAlpha = 1 - a; c.fillStyle = '#ff9a2a'; c.fillRect(cx + (rnd(i) - .5) * 60 + Math.sin(a * 6 + i) * 5, base - a * 54, 1.8, 1.8); } c.globalAlpha = 1;
  if (v.cat) { for (const ex of [-16, 16]) { c.fillStyle = '#d8f06a'; c.beginPath(); c.ellipse(W * .85 + ex * .4, 26, 2.6, 4 + Math.sin(t * 1.2) * .5, 0, 0, 7); c.fill(); c.fillStyle = '#000'; c.fillRect(W * .85 + ex * .4 - .5, 23, 1, 6); } }
  if (v.runes) for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2 + t * .5; c.fillStyle = hsl(190 + i * 10, 80, 65, .8); c.font = '12px ' + FONT; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(RUNES[i], cx + Math.cos(a) * 60, top + 14 + Math.sin(a) * 16); }
  if (v.ring) { const a0 = -Math.PI / 2; c.lineWidth = 3; c.lineCap = 'round'; c.strokeStyle = 'rgba(255,255,255,.15)'; c.beginPath(); c.ellipse(cx, top + 12, 50, 31, 0, 0, 7); c.stroke(); c.strokeStyle = '#ffb25a'; c.beginPath(); c.ellipse(cx, top + 12, 50, 31, 0, a0, a0 + Math.PI * 2 * Math.max(p, .001)); c.stroke(); }
  if (v.thirteen) for (let i = 0; i < 13; i++) { const on = i < p * 13; c.fillStyle = on ? '#ffd23a' : 'rgba(255,255,255,.18)'; c.beginPath(); c.arc(30 + i * 23.5, 10, 4, 0, 7); c.fill(); }
  if (!v.ring && !v.thirteen && !v.firebar) pbar(c, p, '#ffb25a');
}

// ------------------------------------------------------------------ 8 rune inscription
const RS = [
  ['Carved stone', 'Grey stone, runes light up in pale gold.', { bgk: 'slate', lit: '#f1d98a', dim: '#3a4048', hi: '#4a525c', glow: '#f1d98a' }],
  ['Gold inlay', 'Gold runes on dark stone.', { bgk: 'dark', lit: '#e0b84e', dim: '#2a2d33', hi: '#3a3e46', glow: '#e0b84e' }],
  ['Ice blue', 'Cold blue light.', { bgk: 'dark', lit: '#8fd8ff', dim: '#1f2a36', hi: '#2c3a4a', glow: '#5ac8ff' }],
  ['Firelit', 'Flickering orange.', { bgk: 'dark', lit: '#ffa23a', dim: '#2e1d12', hi: '#3e2a1a', glow: '#ff6a1a', flick: 1 }],
  ['Moss', 'Green growth over the stone.', { bgk: 'slate', lit: '#8ad46a', dim: '#2f3a2c', hi: '#3a4a36', glow: '#6fae45' }],
  ['Wood-burned', 'Scorched into a plank.', { bgk: 'sand', lit: '#2a1408', dim: '#8a6a40', hi: '#a58250', glow: '#ff7a2a', plank: 1 }],
  ['Aurora cycle', 'Each rune takes the next colour.', { bgk: 'aurora', cyc: 1, dim: '#1d2a38', hi: '#2b3c50' }],
  ['Neon', 'Bright and glowing.', { bgk: 'dark', lit: '#ff5ad8', dim: '#2a1830', hi: '#3a2444', glow: '#ff5ad8' }],
  ['Chalk on slate', 'Chalk white, slightly rough.', { bgk: 'slate', lit: '#f4f4ee', dim: '#454c55', hi: '#555d68', glow: '#ffffff', chalk: 1 }],
  ['Verdigris copper', 'Copper going green.', { bgk: 'dark', lit: '#5fd1b0', dim: '#3a2a20', hi: '#4a362a', glow: '#5fd1b0' }],
  ['Silver moon', 'Silver under moonlight.', { bgk: 'night', lit: '#dfe8ff', dim: '#1f2740', hi: '#2c3658', glow: '#a9c4ff' }],
  ['Marquee', 'The row slides left; lit runes pass the mark.', { bgk: 'dark', lit: '#e0b84e', dim: '#2a2d33', hi: '#3a3e46', glow: '#e0b84e', marq: 1 }],
  ['Rune ring', 'Twenty-four runes round a ring.', { bgk: 'dark', lit: '#e0b84e', dim: '#2a2d33', hi: '#3a3e46', glow: '#e0b84e', ring: 1 }],
  ['Two rows', 'Twelve above, twelve below.', { bgk: 'dark', lit: '#e0b84e', dim: '#2a2d33', hi: '#3a3e46', glow: '#e0b84e', rows: 2 }],
  ['Big rune and name', 'The current rune is large, with its name.', { bgk: 'dark', lit: '#f1d98a', dim: '#2a2d33', hi: '#3a3e46', glow: '#f1d98a', big: 1 }],
  ['Younger Futhark', 'The sixteen later Norse runes.', { bgk: 'dark', lit: '#e0b84e', dim: '#2a2d33', hi: '#3a3e46', glow: '#e0b84e', young: 1 }],
  ['Chisel sparks', 'A chisel carves each rune; sparks fly.', { bgk: 'slate', lit: '#f1d98a', dim: '#3a4048', hi: '#4a525c', glow: '#ffd23a', chisel: 1 }],
  ['Bindrune pulse', 'The lit runes pulse together.', { bgk: 'dark', lit: '#8fd8ff', dim: '#1f2a36', hi: '#2c3a4a', glow: '#5ac8ff', pulse: 1 }],
  ['Rune tiles', 'Each rune on a square tile.', { bgk: 'dark', lit: '#1a1204', dim: '#4a4f58', hi: '#5a606a', glow: '#e0b84e', tile: 1 }],
  ['Embossed', 'Raised letters with a highlight.', { bgk: 'slate', lit: '#e8dcc0', dim: '#4a525c', hi: '#6a7480', glow: '#fff1b0', emboss: 1 }],
];
function runes(c, v, t, p) {
  bg(c, v.bgk, t); const R = v.young ? 'ᚠᚢᚦᚬᚱᚴᚼᚾᛁᛅᛋᛏᛒᛘᛚᛦ' : RUNES, NM = v.young ? YNAMES : RNAMES, N = R.length, cur = Math.min(N - 1, Math.floor(p * N)), done = p >= 1;
  const litCol = i => v.cyc ? hsl(120 + i * 15 + t * 40, 85, 62) : v.lit;
  const drawRune = (ch, x, y, size, lit, i) => {
    c.font = (v.emboss || v.big ? 'bold ' : '') + size + 'px ' + FONT; c.textAlign = 'center'; c.textBaseline = 'middle';
    if (v.emboss) { c.fillStyle = 'rgba(0,0,0,.55)'; c.fillText(ch, x + 1, y + 1.5); c.fillStyle = lit ? v.lit : v.dim; c.fillText(ch, x, y); c.fillStyle = 'rgba(255,255,255,.35)'; c.fillText(ch, x - .7, y - .8); return; }
    if (!lit) { c.fillStyle = v.hi; c.fillText(ch, x + .8, y + 1); c.fillStyle = v.dim; c.fillText(ch, x, y); return; }
    const fl = v.flick ? .75 + .25 * Math.sin(t * 17 + i * 3) : v.pulse ? .7 + .3 * Math.sin(t * 4) : 1;
    c.save(); c.globalAlpha = fl; c.shadowColor = v.glow || litCol(i); c.shadowBlur = v.chalk ? 0 : 8; c.fillStyle = litCol(i); c.fillText(ch, x, y); c.restore();
  };
  const row = (n0, n1, y, size) => { const m = n1 - n0, sw = TW / m; for (let i = n0; i < n1; i++) { const x = X0 + (i - n0) * sw + sw / 2; if (v.tile) { c.fillStyle = i < p * N ? '#e0b84e' : '#2b2e35'; rr(c, x - sw / 2 + 1, y - sw / 2, sw - 2, sw, 3); c.fill(); } drawRune(R[i], x, y, size, i < p * N || done, i); } };
  if (v.plank) { c.fillStyle = '#c9a56a'; rr(c, X0 - 6, 5, TW + 12, 40, 6); c.fill(); c.fillStyle = 'rgba(90,60,25,.25)'; for (let i = 0; i < 6; i++) c.fillRect(X0 - 4, 10 + i * 6, TW + 8, 1); }
  if (v.ring) { const cx = W / 2, cy = H / 2 - 2; for (let i = 0; i < N; i++) { const a = -Math.PI / 2 + i / N * Math.PI * 2; drawRune(R[i], cx + Math.cos(a) * 96, cy + Math.sin(a) * 25, 15, i < p * N, i); } c.fillStyle = v.lit; c.font = '16px ' + FONT; c.textAlign = 'center'; c.fillText(R[cur], cx, cy); }
  else if (v.rows) { row(0, 12, 20, 22); row(12, 24, 46, 22); }
  else if (v.big) { c.save(); c.shadowColor = v.glow; c.shadowBlur = 14; c.fillStyle = v.lit; c.font = 'bold 40px ' + FONT; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(R[cur], 58, 30); c.restore(); c.fillStyle = '#d9d2bd'; c.font = '14px system-ui,sans-serif'; c.textAlign = 'left'; c.fillText(NM[cur] || '', 92, 24); c.fillStyle = '#8c93a0'; c.font = '11px system-ui,sans-serif'; c.fillText((cur + 1) + ' of ' + N, 92, 40); for (let i = 0; i < N; i++) { c.fillStyle = i <= cur ? v.lit : '#2e3138'; c.fillRect(190 + i * 6, 26, 4, 8); } }
  else if (v.marq) { const sw = 22, off = (t * 28) % sw; c.save(); c.beginPath(); c.rect(X0, 0, TW, H); c.clip(); for (let k = -1; k < 16; k++) { const i = (Math.floor(p * N) + k + 24) % 24, x = X0 + k * sw + sw / 2 - off; drawRune(R[i], x, 30, 22, k < 4, i); } c.restore(); c.strokeStyle = v.lit; c.lineWidth = 1.5; c.beginPath(); c.moveTo(X0 + 4 * sw, 10); c.lineTo(X0 + 4 * sw, 50); c.stroke(); }
  else { row(0, N, 29, v.young ? 24 : 19); }
  if (v.chisel && !done) { const sw = TW / N, x = X0 + cur * sw + sw / 2; c.fillStyle = '#cfd6df'; c.save(); c.translate(x + 6, 12 + Math.sin(t * 20) * 2); c.rotate(.7); c.fillRect(0, -1.4, 14, 2.8); c.restore(); for (let i = 0; i < 6; i++) { const a = frac(t * 3 + i / 6); c.globalAlpha = 1 - a; c.fillStyle = '#ffd23a'; c.fillRect(x + (rnd(i) - .5) * 14 * a, 28 + a * 16, 1.6, 1.6); } c.globalAlpha = 1; }
  if (!v.big) { c.fillStyle = '#c9c2ac'; c.font = '11px system-ui,sans-serif'; c.textAlign = 'center'; if (!v.ring && !v.rows) { c.fillStyle = '#c9c2ac'; c.fillText((NM[cur] || '') + '   ' + (cur + 1) + '/' + N, W / 2, 55); } }
  pbar(c, p, v.lit || '#8fd8ff');
}

// ------------------------------------------------------------------ page
const FAMILIES = [
  ['Puffin in flight', 'Vector puffin (wings beat, feet trail). Scene, path, trail, flock size and weather vary.', PF, puffinFlight],
  ['Pufflings to the sea', 'A fluffy puffling heads for the water. Light, ground, tide, company and sky vary.', PL, pufflings],
  ['Fishing boat', 'A boat rides the swell toward the end. Boat type, sea, weather, escorts and landmarks vary.', FB, fishingBoat],
  ['Volcano glow', 'Lava with colour that cycles: hue sweeps, rainbow, cooling gradients, pulses and different effects at the head.', VG, volcano],
  ['Aurora ribbon', 'Colour animation: drifting hues, full spectrum, rays, layers, spirals and reflections.', AU, aurora],
  ['Laufabrauð lace', 'A leaf-bread dough strip is cut with a knife, a different pattern each time.', LC.map(([n, d, k]) => [n, d, k]), lace],
  ["Grýla's cauldron", 'The pot fills as it loads. Contents, fire, steam, ladle, ring and company vary.', GC, cauldron],
  ['Rune inscription', 'Real Elder Futhark characters (Younger Futhark in one) light in order, with the rune name below. Stone, metal, fire, ice and layout vary.', RS, runes],
];
const root = document.getElementById('root'), nav = document.getElementById('nav'), cards = [];
const QS = new URLSearchParams(location.search), QF = QS.get('f'), QP = QS.get('p');
FAMILIES.forEach(([title, blurb, list, fn], fi) => {
  if (QF !== null && +QF !== fi) return;
  const sec = document.createElement('section'); sec.className = 'fam'; sec.id = 'f' + fi;
  sec.innerHTML = '<h2></h2><p></p><div class="grid"></div>'; sec.querySelector('h2').textContent = (fi + 1) + '. ' + title; sec.querySelector('p').textContent = blurb;
  const a = document.createElement('a'); a.className = 'b'; a.href = '#f' + fi; a.textContent = (fi + 1) + ' ' + title; nav.appendChild(a); nav.appendChild(document.createTextNode(' '));
  const grid = sec.querySelector('.grid');
  list.forEach((row, i) => {
    const [name, desc, v] = row, el = document.createElement('div'); el.className = 'card';
    el.innerHTML = '<h3><span class="n"></span><span></span></h3><div class="stage"><canvas width="' + W * DPR + '" height="' + H * DPR + '"></canvas></div><p></p>';
    el.querySelector('.n').textContent = (fi + 1) + '.' + (i + 1); el.querySelector('h3 span:last-child').textContent = name; el.querySelector('p').textContent = desc;
    grid.appendChild(el);
    const ctx = el.querySelector('canvas').getContext('2d'); ctx.scale(DPR, DPR);
    cards.push({ el, ctx, v, fn, failed: false });
  });
  root.appendChild(sec);
});
const play = document.getElementById('play'), hold = document.getElementById('hold'), ps = document.getElementById('p'), pv = document.getElementById('pv');
const KEYS = [[0, 0], [2, .25], [3.5, .25], [5, .6], [7, .6], [9, 1], [11, 1], [12, 0]];
function load(tt) { tt = tt % 12; for (let i = 1; i < KEYS.length; i++) if (tt <= KEYS[i][0]) { const [a, pa] = KEYS[i - 1], [b, pb] = KEYS[i], k = (tt - a) / (b - a); return pa + (pb - pa) * (k * k * (3 - 2 * k)); } return 0; }
let playing = true, holding = false, manual = 0, t0 = performance.now(), held = 0;
if (QP !== null) { playing = false; manual = parseFloat(QP); play.setAttribute('aria-pressed', false); }
play.onclick = () => { playing = !playing; play.setAttribute('aria-pressed', playing); };
hold.onclick = () => { holding = !holding; hold.setAttribute('aria-pressed', holding); held = parseFloat(ps.value) / 1000; };
ps.oninput = () => { playing = false; play.setAttribute('aria-pressed', false); manual = ps.value / 1000; };
function frame(now) {
  const t = (now - t0) / 1000; let p = playing ? load(t) : manual;
  if (holding) p = held; else if (playing) held = p;
  ps.value = Math.round(p * 1000); pv.textContent = Math.round(p * 100) + '%';
  for (const k of cards) {
    if (k.failed) continue; const rc = k.el.getBoundingClientRect(); if (rc.bottom < -80 || rc.top > innerHeight + 80) continue;
    const c = k.ctx; c.clearRect(0, 0, W, H); c.save();
    try { k.fn(c, k.v, now / 1000, p); } catch (e) { k.failed = true; console.error('variation failed', k.el.querySelector('h3').textContent, e); const m = document.createElement('p'); m.className = 'err'; m.textContent = 'draw error: ' + e.message; k.el.appendChild(m); }
    c.restore();
  }
  requestAnimationFrame(frame);
}
requestAnimationFrame(frame);
</script></body></html>
"""
(HERE / "variations.html").write_text(PAGE, encoding="utf-8")
print("wrote", HERE / "variations.html")
