// verify.js: runs inside the Playwright container (verify.sh). Runs Snowgoons in a fresh Chromium
// page from which the native WebAssembly global has been removed before any player code, refuses
// every .wasm request, counts the WebGL draws on the game canvas, and holds Right across frames.
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const [site, out, player] = process.argv.slice(2);
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.data': 'application/octet-stream' };
const PROBE = `
delete window.WebAssembly;
window.probe = {boot: typeof WebAssembly, draws: 0, frames: 0};
for (const name of ['drawElements', 'drawArrays', 'drawElementsInstanced', 'drawArraysInstanced']) {
    const proto = WebGL2RenderingContext.prototype;
    const draw = proto[name];
    proto[name] = function(...args) {
        const result = draw.apply(this, args);
        if (this.canvas === document.getElementById('canvas')) probe.draws++;
        return result;
    };
}
let previous = 0;
function countFrame() {
    if (probe.draws > previous) probe.frames++;
    previous = probe.draws;
    requestAnimationFrame(countFrame);
}
requestAnimationFrame(countFrame);
`;

// The website player, copied into the disposable directory. Only the copy skips the
// player's own WebAssembly check, so that the wasm2js shim in wf_game.js gets loaded.
function preparePlayer(component, root) {
  const bundleId = JSON.parse(fs.readFileSync(path.join(component, 'manifest.json'))).bundleId;
  const bundle = path.join(component, 'bundles', bundleId);
  if (!fs.readFileSync(path.join(root, 'wf_game.data')).equals(fs.readFileSync(path.join(bundle, 'wf_game.data')))) {
    throw new Error('Player level data differs. Run the standalone check or match the bundle.');
  }
  const script = fs.readFileSync(path.join(bundle, 'player.js'), 'utf8');
  const guard = "if (typeof WebAssembly === 'undefined')";
  if (script.split(guard).length !== 2) {
    throw new Error('Player startup check changed. Inspect player.js before adapting the test.');
  }
  fs.writeFileSync(path.join(root, 'player.js'), script.replace(guard, 'if (false)'));
  for (const name of ['frame.html', 'player.css', 'adapters/worldfoundry.js', 'adapters/snes.js']) {
    fs.mkdirSync(path.dirname(path.join(root, name)), { recursive: true });
    fs.copyFileSync(path.join(bundle, name), path.join(root, name));
  }
  console.log(`Testing player ${bundleId}`);
}

(async () => {
  const root = fs.mkdtempSync('/tmp/wf-js-verify.');
  for (const ext of ['js', 'data', 'html']) fs.copyFileSync(path.join(site, `wf_game.${ext}`), path.join(root, `wf_game.${ext}`));
  if (player) preparePlayer(player, root);
  const [name, label] = player ? ['frame', 'player'] : ['wf_game', 'standalone'];

  const wasmRequests = [];
  const server = http.createServer((req, res) => {
    const file = decodeURIComponent(new URL(req.url, 'http://x').pathname);
    if (file.endsWith('.wasm')) { wasmRequests.push(file); res.writeHead(403); res.end(); return; }
    fs.readFile(path.join(root, path.normalize(file)), (err, buf) => {
      if (err) { res.writeHead(404); res.end(); return; }
      res.writeHead(200, { 'Content-Type': TYPES[path.extname(file)] || 'application/octet-stream' });
      res.end(buf);
    });
  });
  await new Promise((ok) => server.listen(0, '127.0.0.1', ok));
  const url = `http://127.0.0.1:${server.address().port}/${name}.html?level=snowgoons-standalone`;

  const log = fs.createWriteStream(path.join(out, `${label}.log`));
  const errors = [];
  const browser = await chromium.launch({ args: ['--enable-unsafe-swiftshader', '--use-angle=swiftshader', '--disable-dev-shm-usage'] });
  const page = await browser.newPage({ viewport: { width: 720, height: 480 } });
  await page.addInitScript(PROBE);
  page.on('pageerror', (e) => errors.push(String(e.message || e)));
  page.on('console', (m) => log.write(`${m.type()} ${m.text()}\n`));
  page.on('request', (r) => log.write(`GET ${r.url()}\n`));
  page.setDefaultTimeout(90000);   // failure guard only: every step waits for drawn frames
  const framesPast = (n) => page.waitForFunction((start) => probe.frames > start, n);
  const frames = () => page.evaluate(() => probe.frames);
  try {
    await page.goto(url, { waitUntil: 'domcontentloaded' });
    await framesPast(4);
    await page.keyboard.down('ArrowRight');
    await framesPast(await frames() + 4);
    await page.keyboard.up('ArrowRight');
    await framesPast(await frames());
    const result = await page.evaluate(() => ({ ...probe, shim: window.WebAssembly?.isWasm2js === true }));
    console.log(JSON.stringify(result));
    if (result.boot !== 'undefined' || !result.shim) {
      throw new Error('Expected an absent WebAssembly global at boot and a JS shim later.');
    }
  } catch (e) {
    errors.push(String(e.message || e));
  }
  await page.screenshot({ path: path.join(out, `${label}.png`) });
  console.log(`Inspect ${label}.png and ${label}.log`);
  await browser.close();
  server.close();
  for (const error of errors) log.write(`${error}\n`);
  if (wasmRequests.length) errors.push(`Unexpected WebAssembly requests: ${wasmRequests.join(' ')}`);
  await new Promise((ok) => log.end(ok));
  if (errors.length) { console.error(`FAIL: ${errors[0]}`); process.exit(1); }
  console.log('PASS — Snowgoons drew frames without requesting a .wasm file.');
})().catch((e) => { console.error(`FAIL: ${e.message || e}`); process.exit(1); });
