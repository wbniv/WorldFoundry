// smoke.js: runs inside the Playwright container (smoke.sh). Loads a web build in headless
// Chromium (WebGL 2 on SwiftShader), waits for FRAMES animation frames after the engine's
// main loop starts, and checks the canvas shows a picture and nothing was thrown.
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const [site, data, level, outPng] = process.argv.slice(2);
const FRAMES = Number(process.env.FRAMES || 240);
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.wasm': 'application/wasm', '.data': 'application/octet-stream' };

(async () => {
  const server = http.createServer((req, res) => {
    const name = path.basename(new URL(req.url, 'http://x').pathname) || 'wf_game.html';
    const file = name === 'wf_game.data' ? data : path.join(site, name);
    fs.readFile(file, (err, buf) => {
      if (err) { res.writeHead(404); res.end(); return; }
      res.writeHead(200, { 'Content-Type': TYPES[path.extname(name)] || 'application/octet-stream' });
      res.end(buf);
    });
  });
  await new Promise((ok) => server.listen(0, '127.0.0.1', ok));
  const url = `http://127.0.0.1:${server.address().port}/wf_game.html?level=${level}`;
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: 1280, height: 800 } });
  const errors = [], logs = [];
  page.on('pageerror', (e) => errors.push(String(e.message || e).slice(0, 300)));
  // The engine's stderr arrives as console.error: only a trap, an abort or an assert is a failure.
  const FATAL = /RuntimeError|abort\(|Aborted|unreachable|Assertion|FatalError|exception thrown|out of memory/i;
  let stderrLines = 0, stdoutLines = 0;
  // Every console line, in order, beside the screenshot: "out <frame> <text>" or
  // "err <frame> <text>", where <frame> is the animation-frame count when the page printed it
  // (0 for the browser's own notices). scripts/release-gate.py output reads this file.
  const logPath = outPng.replace(/\.png$/, '.log');
  const logFile = fs.createWriteStream(logPath);
  page.on('console', (m) => {
    const stamped = /^\u0001(\d+)\u0001 ?([\s\S]*)$/.exec(m.text());
    const frame = stamped ? stamped[1] : '0', text = stamped ? stamped[2] : m.text();
    const t = text.slice(0, 300);
    logFile.write((m.type() === 'error' ? 'err ' : 'out ') + frame + ' ' + text.replace(/\n/g, ' ') + '\n');
    if (m.type() === 'error') { stderrLines++; if (FATAL.test(t)) errors.push(t); }
    else { stdoutLines++; logs.push(t); if (logs.length > 8) logs.shift(); }
  });
  await page.addInitScript(() => {
    window.__frames = 0;
    const raf = window.requestAnimationFrame.bind(window);
    window.requestAnimationFrame = (cb) => raf((t) => { window.__frames++; cb(t); });
    // Stamp each console line with the frame count, before the engine binds console.log.
    for (const kind of ['log', 'info', 'warn', 'error', 'debug']) {
      const print = console[kind].bind(console);
      console[kind] = (...args) => print('\u0001' + window.__frames + '\u0001', ...args);
    }
  });
  const t0 = Date.now();
  let result = { level, ok: false };
  try {
    await page.goto(url, { waitUntil: 'load', timeout: 120000 });
    await page.waitForFunction((n) => window.__frames >= n, FRAMES, { timeout: 300000, polling: 250 });
    result.msToFrames = Date.now() - t0;
    result.frames = await page.evaluate(() => window.__frames);
    const png = await page.locator('#canvas').screenshot({ path: outPng });
    // a rendered scene compresses far worse than a blank canvas
    result.pngBytes = png.length;
    result.heapBytes = await page.evaluate(() => (typeof HEAP8 !== 'undefined' ? HEAP8.length : (window.Module && Module.HEAP8 ? Module.HEAP8.length : null)));
    result.ok = errors.length === 0 && png.length > 20000;
  } catch (e) {
    errors.push('smoke: ' + String(e.message).slice(0, 300));
  }
  result.errors = errors.slice(0, 8);
  result.stderrLines = stderrLines; result.stdoutLines = stdoutLines;
  console.log(JSON.stringify(result));
  await new Promise((ok) => logFile.end(ok));
  await browser.close();
  server.close();
  process.exit(result.ok ? 0 : 1);
})();
