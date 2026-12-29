// smoke.js: runs inside the Playwright container (smoke.sh). Loads the browser editor in headless
// Chromium (WebGL 2 on SwiftShader), waits until the editor says its document and the engine's
// level are both live, lets FRAMES more animation frames pass, exports the level with Ctrl+S, and
// checks that nothing was thrown and the page shows a picture.
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const [site] = process.argv.slice(2);
const FRAMES = Number(process.env.FRAMES || 120);
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.wasm': 'application/wasm', '.data': 'application/octet-stream' };
// The bridge map is built on the first editor frame that has a live engine level
// (engine/wf_edit/engine_bridge.cc), after the .lev tree is in the CRDT document.
const READY = /\[bridge\] InitBridgeMap: (\d+) actors/;
const OUTLINER = /Outliner shows (\d+) actors/;
// Ctrl+S prints the document back to .lev text in the page (levtree, linked into the wasm).
const EXPORTED = /exported .* \((\d+) bytes \.lev\)|levtree_print_json failed/;
const FATAL = /RuntimeError|abort\(|Aborted|unreachable|Assertion|FatalError|exception thrown|out of memory/i;

(async () => {
  const server = http.createServer((req, res) => {
    const name = path.basename(new URL(req.url, 'http://x').pathname) || 'wf-edit.html';
    fs.readFile(path.join(site, name), (err, buf) => {
      if (err) { res.writeHead(404); res.end(); return; }
      res.writeHead(200, { 'Content-Type': TYPES[path.extname(name)] || 'application/octet-stream' });
      res.end(buf);
    });
  });
  await new Promise((ok) => server.listen(0, '127.0.0.1', ok));
  const url = `http://127.0.0.1:${server.address().port}/wf-edit.html`;
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: 1280, height: 800 } });
  const errors = [];
  const logFile = fs.createWriteStream(path.join(site, 'wf-edit-smoke.log'));
  let outliner = 0, ready, exported;
  const isReady = new Promise((ok) => { ready = ok; });
  const isExported = new Promise((ok) => { exported = ok; });
  page.on('console', (m) => {
    const text = m.text();
    logFile.write((m.type() === 'error' ? 'err ' : 'out ') + text.replace(/\n/g, ' ') + '\n');
    const o = OUTLINER.exec(text), r = READY.exec(text);
    if (o) outliner = Number(o[1]);
    if (r) ready(Number(r[1]));
    const x = EXPORTED.exec(text);
    if (x) exported(Number(x[1] || 0));
    if (m.type() === 'error' && FATAL.test(text)) errors.push(text.slice(0, 300));
  });
  page.on('pageerror', (e) => { errors.push(String(e.message || e).slice(0, 300)); ready(0); });
  await page.addInitScript(() => {
    window.__frames = 0;
    const tick = () => { window.__frames++; window.requestAnimationFrame(tick); };
    window.requestAnimationFrame(tick);
  });
  const result = { ok: false };
  // The deadline only makes a silent hang a failure; success is the editor's own line.
  const within = (promise, what) => {
    let deadline;
    return Promise.race([promise, new Promise((_, no) => { deadline = setTimeout(() => no(new Error(what)), 300000); })])
      .finally(() => clearTimeout(deadline));
  };
  try {
    await page.goto(url, { waitUntil: 'load', timeout: 120000 });
    result.bridgeActors = await within(isReady, 'the editor never reported a live level');
    const start = await page.evaluate(() => window.__frames);
    await page.waitForFunction((n) => window.__frames >= n, start + FRAMES, { timeout: 300000, polling: 250 });
    const png = await page.screenshot({ path: path.join(site, 'wf-edit-smoke.png') });
    result.outlinerActors = outliner;
    result.pngBytes = png.length;
    await page.keyboard.press('Control+s');
    result.exportedLevBytes = await within(isExported, 'Ctrl+S exported nothing');
    result.ok = errors.length === 0 && result.bridgeActors > 0 && outliner > 0 && png.length > 20000
      && result.exportedLevBytes > 0;
  } catch (e) {
    errors.push('smoke: ' + String(e.message).slice(0, 300));
  }
  result.errors = errors.slice(0, 8);
  console.log(JSON.stringify(result));
  await new Promise((ok) => logFile.end(ok));
  await browser.close();
  server.close();
  process.exit(result.ok ? 0 : 1);
})();
