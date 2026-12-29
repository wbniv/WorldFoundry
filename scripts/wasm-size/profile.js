// profile.js: like smoke.js, but for a wasm-split --instrument build: after FRAMES frames it
// calls the module's __write_profile export and saves the profile (which functions ran).
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const [site, data, level, outProf] = process.argv.slice(2);
const FRAMES = Number(process.env.FRAMES || 600);
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.wasm': 'application/wasm' };
(async () => {
  const server = http.createServer((req, res) => {
    const name = path.basename(new URL(req.url, 'http://x').pathname) || 'wf_game.html';
    fs.readFile(name === 'wf_game.data' ? data : path.join(site, name), (err, buf) => {
      if (err) { res.writeHead(404); res.end(); return; }
      res.writeHead(200, { 'Content-Type': TYPES[path.extname(name)] || 'application/octet-stream' });
      res.end(buf);
    });
  });
  await new Promise((ok) => server.listen(0, '127.0.0.1', ok));
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: 1280, height: 800 } });
  const errors = [];
  page.on('pageerror', (e) => errors.push(String(e.message || e).slice(0, 300)));
  await page.addInitScript(() => {
    window.__frames = 0;
    const raf = window.requestAnimationFrame.bind(window);
    window.requestAnimationFrame = (cb) => raf((t) => { window.__frames++; cb(t); });
    // keep the instance, to reach the export the instrumentation added
    for (const fn of ['instantiate', 'instantiateStreaming']) {
      const orig = WebAssembly[fn].bind(WebAssembly);
      WebAssembly[fn] = (...a) => orig(...a).then((r) => { window.__wasm = r.instance || r; return r; });
    }
  });
  let ok = false, bytes = 0;
  try {
    await page.goto(`http://127.0.0.1:${server.address().port}/wf_game.html?level=${level}`, { waitUntil: 'load', timeout: 120000 });
    await page.waitForFunction((n) => window.__frames >= n, FRAMES, { timeout: 600000, polling: 250 });
    const b64 = await page.evaluate(() => {
      const ex = window.__wasm.exports;
      const mem = Object.values(ex).find((v) => v instanceof WebAssembly.Memory);
      const need = ex.__write_profile(0, 0);                 // returns the size it needs
      const base = mem.grow(Math.ceil(need / 65536)) * 65536; // fresh pages past the heap
      ex.__write_profile(base, need);
      const u8 = new Uint8Array(mem.buffer, base, need);
      let s = ''; for (let i = 0; i < u8.length; i += 8192) s += String.fromCharCode.apply(null, u8.subarray(i, i + 8192));
      return btoa(s);
    });
    const buf = Buffer.from(b64, 'base64');
    fs.writeFileSync(outProf, buf); bytes = buf.length; ok = errors.length === 0;
  } catch (e) { errors.push('profile: ' + String(e.message).slice(0, 300)); }
  console.log(JSON.stringify({ level, ok, frames: FRAMES, profileBytes: bytes, errors: errors.slice(0, 5) }));
  await browser.close(); server.close(); process.exit(ok ? 0 : 1);
})();
