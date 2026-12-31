// Line drawings for concepts that do not have a useful screenshot.
const drawings = {
  network: 'M6 8l18 5L6 24l18 11L6 40m0-32 18 27 18-11-18-11L6 40M6 8h.1M6 24h.1M6 40h.1M24 13h.1M24 35h.1M42 24h.1',
  cube: 'M24 3 43 13v22L24 45 5 35V13ZM5 13l19 11 19-11M24 24v21M14 8l20 11v10',
  layers: 'M24 4 45 15 24 26 3 15ZM4 24l20 11 20-11M4 33l20 11 20-11',
  script: 'M17 10 3 24l14 14M31 10l14 14-14 14M28 5l-8 38',
  light: 'M15 32C-3 12 19 0 30 6q18 9 3 26ZM17 38h14m-11 6h8M24 31V19m-5 0 5 5 5-5',
  shadow: 'M3 39h42L22 18 3 39ZM6 6h8m-4-4v8M13 9l30 30M14 39l8-21 7 21',
  chip: 'M10 10h28v28H10ZM18 18h12v12H18ZM16 3v7m8-7v7m8-7v7M16 38v7m8-7v7m8-7v7M3 16h7m-7 8h7m-7 8h7m28-16h7m-7 8h7m-7 8h7',
  keyboard: 'M3 11h42v26H3ZM10 19h1m6 0h1m6 0h1m6 0h1m6 0h1M10 25h1m6 0h1m6 0h1m6 0h1m6 0h1M16 31h16',
  controller: 'M15 11h18q9 0 11 22t-13-1H17Q2 55 4 33t11-22ZM10 23h10m-5-5v10M30 26h1m5-6h1',
  screen: 'M3 7h42v29H3ZM24 36v6m-9 0h18M8 16v-4h5m27 15v4h-5',
  phone: 'M16 3h16q5 0 5 5v32q0 5-5 5H16q-5 0-5-5V8q0-5 5-5ZM20 8h8m-6 31h4',
  dial: 'M5 35a21 21 0 1 1 38 0M24 30l11-14M8 28h3m2-12 2 2m9-8v3m13 15h3M20 30a4 4 0 1 0 8 0 4 4 0 1 0-8 0M12 41h24',
  waveform: 'M3 21v6m6-13v20m6-24v28m6-19v10m6-24v38m6-30v22m6-16v10m6-9v8',
  graph: 'M4 5v38h40M5 25C17-28 29 76 44 22M5 25h3m8 0h4m8 0h4m8 0h4',
  debug: 'M16 16h16v16a8 8 0 0 1-16 0ZM18 16c0-11 12-11 12 0M19 8l-5-5m15 5 5-5M5 25h11m16 0h11M6 13l10 6m16 0 10-6M6 39l10-7m16 0 10 7M24 22v16',
  check: 'M6 24l12 12 24-24M42 22v20H6v-8M6 16V6h29',
  folder: 'M4 39V9h15l5 6h18v7M4 39l5-17h36l-6 17Z',
  steps: 'M9 8l24 16L9 40ZM39 8v32',
  codebox: 'M3 7h42v34H3ZM3 15h42M9 11h1m6 0h1M11 22l7 6-7 6m13 0h11',
  refresh: 'M41 22a17 17 0 0 0-31-8l-4 6m0-12v12h12M7 26a17 17 0 0 0 31 8l4-6m0 12V28H30',
  arrow: 'M6 14h36l-8-8m8 8-8 8M42 34H6l8-8m-8 8 8 8',
  target: 'M24 3v10m0 22v10M3 24h10m22 0h10M7 24a17 17 0 1 0 34 0 17 17 0 1 0-34 0M21 24a3 3 0 1 0 6 0 3 3 0 1 0-6 0',
  text: 'M4 34 15 7l11 27M8 25h14m8-6q12-6 12 4v11m0-10q-15-2-13 6t13 0',
  clock: 'M4 24a20 20 0 1 0 40 0 20 20 0 1 0-40 0M24 11v13l10 5',
  sliders: 'M4 12h11m8 0h21M4 24h24m8 0h8M4 36h6m8 0h26M15 8h8v8h-8ZM28 20h8v8h-8ZM10 32h8v8h-8Z',
  film: 'M3 7h42v34H3ZM10 7v34M38 7v34M3 16h7m-7 8h7m-7 8h7m28-16h7m-7 8h7m-7 8h7M19 16l12 8-12 8Z'
};

const motifs = {
  network: ['neural-forth', 'Shared documents'],
  cube: ['Per-object scale', 'Blender in a container', 'Debian packages', 'Actor editing', 'Spawn templates'],
  layers: ['Static mesh batching', 'Backface culling', 'Cel shading', 'Device performance tiers'],
  script: ['Live script changes', 'Per-script language'],
  light: ['Local lamps', 'Ambient light from Blender', 'Phong highlights', 'Strip lights'],
  shadow: ['Calculated shadows', 'Static mesh culling'],
  chip: ['Texture memory', 'Level memory budgets', 'Explicit engine limits', 'Containerized Android builds'],
  keyboard: ['Desktop navigation', 'Short menu presses'],
  controller: ['Remote input', 'Touch controls'],
  screen: ['Automatic TV resolution', 'Embedded rendering', 'Display dimensions', 'Chromecast with Google TV'],
  phone: ['Android player', 'Individual game apps'],
  dial: ['Show framerate', 'Loading progress', 'Frame rate mailbox'],
  waveform: ['Packed audio', 'Sound banks', 'SoundFont subsets'],
  graph: ['Deformed surfaces', 'Math words'],
  debug: ['Memory checks', 'Scene debugging', 'Lua debugger', 'Resource diagnostics'],
  check: ['Release checks', 'Blender test matrix', 'Local CI'],
  folder: ['Asset browser', 'Level picker', 'Level menu'],
  steps: ['Frame stepping'],
  codebox: ['Rust compilers', 'Desktop builds', 'Mailbox writes'],
  refresh: ['Incremental screensaver builds', 'Undo and redo', 'Level recreation'],
  arrow: ['Blender round trip', 'Actor mailboxes'],
  target: ['Room bounds warnings', 'Collision reports', 'Transform gizmos'],
  text: ['Readable menus', 'About sheets'],
  clock: ['Hold to repeat'],
  sliders: ['Color picker', 'Live object changes'],
  film: ['Video capture']
};

function drawSymbol(card, title) {
  const key = Object.keys(motifs).find(name => motifs[name].includes(title));
  const ns = 'http://www.w3.org/2000/svg';
  const svg = document.createElementNS(ns, 'svg');
  svg.setAttribute('viewBox', '0 0 48 48');
  svg.setAttribute('aria-hidden', 'true');
  const path = document.createElementNS(ns, 'path');
  path.setAttribute('d', drawings[key || 'layers']);
  svg.append(path);
  card.append(svg);
}
