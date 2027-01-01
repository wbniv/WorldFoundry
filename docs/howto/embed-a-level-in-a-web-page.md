# Embed a level in a web page

Put one World Foundry level on a page of your own site. The engine runs in the browser with WebAssembly and WebGL 2. Nobody installs anything.

![A betta swimming past a small Thai pavilion, in a picture across the top of a form](embed-a-level-in-a-web-page/unlock-card.png)

*The betta tank on the unlock page of the TM.30 assistant, 31 December 2026. The number is the engine's frame counter.*

## Which way

| You want | Do this |
|---|---|
| **A game to play**, with a Play button, touch controls and full screen | Use [browser-game-player](../../../browser-game-player/README.md). It is made for this. The rest of this page is not needed |
| **A moving picture**, with no controls | Follow this page |
| **The quickest look** at a level, on your own computer | `task build-web`, then `task serve-web`, and open `wf_game.html?level=<name>` |

```mermaid
flowchart LR
    A[Level that runs by itself] --> B[Engine built with only that level]
    B --> C[Three files on your site]
    C --> D[A small frame page]
    D --> E[Your page, with a picture under the frame]
```

## 1. Choose the level

- **Use the `-standalone` file.** `wflevels/<level>-standalone.iff` holds everything the level needs. The plain `<level>.iff` does not load by itself.
- **A picture must run without input.** Most levels wait for a joystick. [tm30_betta](../../wflevels/tm30_betta/README.md) shows how to copy a level and let it run by itself.
- **Check the camera at the size you will show.** A far shot that is good on a television is empty in a small picture.

## 2. Build the engine with only that level

The ordinary web build carries nine demo levels. Name yours instead:

```bash
scripts/in-linux-container.sh scripts/build-web-container.sh \
    --out /src/build-web-mine -- -DWF_WEB_ONLY_LEVELS=<level>-standalone
```

Take three files from `build-web-mine/`: `wf_game.js`, `wf_game.wasm` and `wf_game.data`. The fourth, `wf_game.html`, is the demo page's shell and is not needed.

**Leave the font out when the level shows no text.** The font is 2.8 MB, about half of the three files for a small level. Add `-DWF_WEB_UI_FONT=OFF`:

```bash
scripts/in-linux-container.sh scripts/build-web-container.sh \
    --out /src/build-web-mine -- -DWF_WEB_ONLY_LEVELS=<level>-standalone -DWF_WEB_UI_FONT=OFF
```

The build then packs a small marker file, `ui-font.none`, which means "no font on purpose". Text in the level has no width and draws nothing, and the engine says so in one line when it starts. Menus, touch controls and the frame counter are text too. Without the switch the font is packed as before. A font that is missing without the marker still stops the engine.

## 3. Write the frame page

Keep the engine in a page of its own and show that page in a frame. The engine takes over the page it runs in: it listens for keys, and a second one cannot run beside it.

`frame.html`:

```html
<!doctype html>
<meta charset="utf-8">
<style>html,body{margin:0;height:100%;overflow:hidden} #canvas{width:100%;height:100%}</style>
<canvas id="canvas"></canvas>
<script src="frame.js"></script>
```

`frame.js`:

```js
const say = word => parent.postMessage({say: word}, '*');
var Module;

// Without a graphics card the engine draws in software, slowly. Keep the still picture then.
function able() {
  const gl = document.createElement('canvas')
    .getContext('webgl2', {failIfMajorPerformanceCaveat: true});
  gl?.getExtension('WEBGL_lose_context')?.loseContext();
  return Boolean(gl);
}

function start({wasm, data}) {
  Module = {
    canvas: document.getElementById('canvas'),
    noInitialRun: true,
    wasmBinary: wasm,
    getPreloadedPackage: () => data,
    arguments: ['-L/<level>-standalone.iff'],
    print() {}, printErr() {},
    onAbort: () => say('failed'),
    onRuntimeInitialized() {
      try { Module.callMain(Module.arguments); } catch { say('failed'); return; }
      requestAnimationFrame(() => requestAnimationFrame(() => say('running')));
    },
  };
  const engine = document.createElement('script');
  engine.src = 'wf_game.js';
  engine.onerror = () => say('failed');
  document.body.append(engine);
}

addEventListener('error', () => say('failed'));
addEventListener('message', ({source, data}) => {
  if (source !== parent || parent === self) return;
  if (data.wasm) start(data);
  else if (data.run) Module.resumeMainLoop();
  else Module.pauseMainLoop();
});
say(able() ? 'waiting' : 'failed');
```

`-L` needs the slash: it is a path in the engine's own small file system.

### Read and write the level's mailboxes

The web engine gives out two functions, `_wf_read_mailbox(number)` and `_wf_write_mailbox(number, value)`. This makes them work like a variable:

```js
const BOX = {FRAMERATE: 1903, SETUP: 763};   // names of your choice, numbers from the level
const mailbox = new Proxy(BOX, {
  get: (_, name) => Module._wf_read_mailbox(BOX[name]),
  set: (_, name, value) => { Module._wf_write_mailbox(BOX[name], value); return true; },
});
```

- **To hand the level a value before its first picture**, write it straight after `Module.callMain`. The level is loaded then and has not run yet.
- **Before a level is loaded**, and for a number that does not exist, a read gives `NaN` and a write does nothing.
- **For a frame counter in your own letters**, show `Math.round(mailbox.FRAMERATE)` about twice a second, and turn **Show framerate** off in the level. `--no-fps` alone is not enough, because the level's setting turns the counter on again.

## 4. Put it on your page

Show an ordinary picture first and lay the frame over it. If the engine cannot run, the picture simply stays.

```html
<div class="scene"><img src="picture.svg" alt=""></div>
```

```css
.scene{position:relative}
.scene iframe{position:absolute;inset:0;width:100%;height:100%;border:0;
  pointer-events:none;opacity:0;transition:opacity .5s}
.scene.running iframe{opacity:1}
```

```js
const scene = document.querySelector('.scene');
const calm = matchMedia('(prefers-reduced-motion: reduce)');
let frame;

addEventListener('load', () => {
  if (calm.matches) return;
  frame = document.createElement('iframe');
  frame.sandbox = 'allow-scripts';
  frame.tabIndex = -1;
  frame.src = '/scene/frame.html';
  scene.append(frame);
});

addEventListener('message', async ({source, data}) => {
  if (source !== frame?.contentWindow) return;
  if (data.say === 'failed') frame.remove();
  if (data.say === 'running') scene.classList.add('running');
  if (data.say !== 'waiting') return;
  try {
    const files = await Promise.all(['wf_game.wasm', 'wf_game.data'].map(async name => {
      const answer = await fetch('/scene/' + name);
      if (!answer.ok) throw new Error(name);
      return answer.arrayBuffer();
    }));
    source.postMessage({wasm: files[0], data: files[1]}, '*', files);
  } catch { frame.remove(); }
});

document.addEventListener('visibilitychange', () => {
  if (scene.classList.contains('running'))
    frame.contentWindow.postMessage({run: !document.hidden}, '*');
});
```

**Why your page fetches the two large files.** `sandbox="allow-scripts"` puts the frame in an origin of its own, so it cannot read your page, its cookies or anything typed there. A fetch from such a frame counts as another site's, and most servers refuse it. Your page may fetch them, so it hands them over.

**Do not add `allow-same-origin`** on a page with a form. The engine could then read that form.

## 5. Send the right headers

| File | Header |
|---|---|
| `wf_game.wasm` | `Content-Type: application/wasm` |
| `frame.html` | The policy below |
| Your own page | Nothing new, if it already allows frames and files from itself (`default-src 'self'`) |

```text
Content-Security-Policy: sandbox allow-scripts; default-src 'none';
  script-src 'self' 'wasm-unsafe-eval'; style-src 'self' 'unsafe-inline'; frame-ancestors 'self'
```

**If your server refuses requests from other sites**, let the frame's own files through. The sealed frame counts as another site, and Firefox says so with `Origin: null` when it asks for `frame.js` and `wf_game.js`. Chrome sends no `Origin`, so a test in Chrome alone does not show this.

`'wasm-unsafe-eval'` allows WebAssembly and nothing else. A site without a content security policy needs no headers for this. No cross-origin isolation headers are needed, because the engine uses one thread.

## 6. Before you publish

- [ ] It runs in Firefox as well as in Chrome.
- [ ] The still picture shows at once, and the page can be used before the level appears.
- [ ] With WebGL off, or `wf_game.wasm` missing, the picture stays and the page works.
- [ ] With less motion asked for in the system settings, nothing starts.
- [ ] In a hidden tab the level stops. On a page that stays open for hours, stop it after some minutes without a key or the mouse.
- [ ] The frame counter is wanted. It is a setting of the level, **Show framerate**, and needs the font. [Your page can draw it instead](#read-and-write-the-levels-mailboxes).
- [ ] No sound is wanted. Put `self.AudioContext = self.webkitAudioContext = undefined;` at the top of `frame.js`.

**Expect in the browser's console:** `save mount syncfs: SecurityError`. The sealed frame has no storage, so the engine cannot keep high scores there. Nothing else depends on it.

## Licence

The engine is under the [GNU GPL, version 2](../../wfsource/COPYING). A public page gives the engine to everyone who opens it, so offer its source there: a link to the exact commit you built from is enough.

## A complete example

The TM.30 assistant: [`frame.js`](../../../tm30-assistant/app/scenes/frame.js), the last part of [`site.js`](../../../tm30-assistant/app/site.js), the headers in [`web.py`](../../../tm30-assistant/app/web.py), and [`scene_check.py`](../../../tm30-assistant/scripts/scene_check.py), which checks this list, apart from the sound.
