# Run World Foundry in a browser without native WebAssembly

Build a JavaScript version of `wf_game`, open Snowgoons, then prove the game
draws frames with the browser's WebAssembly API removed. The game still uses
**WebGL 2** for rendering. You can do the whole experiment on a Linux desktop
without a Roku or a checkout of the website.

![Snowgoons running in a local copy of the World Foundry website player with the native WebAssembly API removed](wf-game-without-webassembly/snowgoons.png)

*Desktop Chrome, 18 December 2026. The counter is a snapshot during a short
startup test with software WebGL. It tells us nothing about Roku performance.*

## 1. Start with a working web build

Run the examples from the World Foundry repository root in one Bash session.
The [build helper](wf-game-without-webassembly/build.py) reuses the compiled
C++ objects, libraries and link instructions from the
[ordinary web build](../../web/README.md). The four files downloaded by
a browser lack those inputs.

The tested setup was x86-64 Linux, the project's Emscripten 6.0.0, a Release
build made with CMake's Unix Makefiles generator, and rustup Rust 1.97.1
with LLVM 22. The headless checks used Python 3, Playwright 1.62.0 and installed
Google Chrome 158.

**Already have the web build?** Check for the following files and skip the
setup commands if the matching toolchain and build are in place.

```bash
ls build-web/CMakeFiles/wf_game.dir/link.txt build-web/libwfengine.a build-web/wf_game.data
rustc -vV
```

**Starting fresh?** With the [development tools](../dev-setup.md) installed,
use rustup's Cargo and the Emscripten target. This recipe re-links from a CMake
tree on the host, so it uses `task build-web-host`, which also installs the
pinned SDK and needs the demo level files listed in `CMakeLists.txt`. (The
normal `task build-web` builds in the Linux test container and leaves only the
four files to serve in `build-web/`.)

```bash
export PATH="$HOME/.cargo/bin:$PATH"
rustup toolchain install 1.97.1
export RUSTUP_TOOLCHAIN=1.97.1
rustup target add wasm32-unknown-emscripten
CMAKE_GENERATOR='Unix Makefiles' task build-web-host
```

## 2. Build the JavaScript version

```bash
howto=docs/howto/wf-game-without-webassembly
work=$(mktemp -d /tmp/wf-js.XXXXXXXX)
echo "Build and test output in $work"
source engine/vendor/emsdk-6.0.0/emsdk_env.sh
python3 "$howto/build.py" "$work"
ls -lh "$work/site"
```

Wait for `Identical level data`. The helper checks every byte of the new
`wf_game.data` against `build-web/wf_game.data`. It leaves the normal build
alone. The compiler uses WebAssembly internally and translates it to JavaScript
before writing the three files you serve.

| File in `$work/site` | Purpose | Size in the test build |
|---|---|---:|
| `wf_game.html` | Standalone player and canvas | 10.5 KiB |
| `wf_game.js` | Translated game, physics and browser integration | 25.6 MiB |
| `wf_game.data` | Level data and UI font | 6.7 MiB |

There should be **no `wf_game.wasm`**. Serve only the `site` directory.

## 3. Play it

```bash
python3 -m http.server 8080 --bind 127.0.0.1 --directory "$work/site"
```

Open [Snowgoons on localhost](http://127.0.0.1:8080/wf_game.html?level=snowgoons-standalone).
Click in the game, hold an arrow key and release it. Look for the snowy yard,
cabin and snowman. To try another bundled level, replace `snowgoons-standalone`
with `moon_site01-standalone` in the URL. Stop the server with Ctrl+C before
continuing.

## 4. Prove the game runs without native WebAssembly

An ordinary browser already has a `WebAssembly` object. The
[verification helper](wf-game-without-webassembly/verify.py) opens a fresh
Chrome page and deletes that global **before any player code runs**. It serves
a temporary copy on loopback, rejects requests for `.wasm` files and counts
WebGL draws on the game canvas. It holds and releases Right and waits for
another frame. Inspect the screenshot to check what the engine drew.

If Python cannot import `playwright`, install it in a virtual environment.
The helper uses the installed Chrome executable.

```bash
python3 -m venv "$work/venv"
source "$work/venv/bin/activate"
python3 -m pip install playwright==1.62.0
```

```bash
python3 "$howto/verify.py" "$work"
```

Expect `PASS`, `standalone.png` and `standalone.log` in `$work`. If Chrome
has a different name, append `--chrome /path/to/chrome`. The helper uses
SwiftShader for headless WebGL 2.

### Optional check with the website player

If [worldfoundry.org/v2/play/](https://worldfoundry.org/v2/play/) is checked
out in the sibling repository, run the same test with its player.

```bash
python3 "$howto/verify.py" "$work" --player ../worldfoundry.org
```

The helper reads `public/v2/play/component/manifest.json` to find the active
bundle and requires its data to match. The stock player stops immediately if
`WebAssembly` is missing, before loading `wf_game.js`. The helper skips just
that check in a temporary copy of `player.js`. The WebGL 2 check stays active.
The website checkout and deployed player remain unchanged.

The website run pictured above produced `player.png`, `player.log` and this
result with bundle `bgp1-e3bc78fafe4f6f1bb016b428`.

```text
{'boot': 'undefined', 'draws': 196, 'frames': 14, 'shim': True}
PASS — Snowgoons drew frames without requesting a .wasm file.
```

`boot` records the missing native API. `shim` confirms Emscripten later
installed its own JavaScript object named `WebAssembly`. This explains why
checking only `typeof WebAssembly` in the console *after* startup can mislead
you. Frame and draw counts vary. Each counted frame is a browser animation
interval with at least one game draw. Both test logs also showed the Jolt
self-test passing and the level loading 40 objects.

## Why the build takes extra steps

[Emscripten's `-sWASM=0` setting](https://emscripten.org/docs/tools_reference/settings_reference.html#wasm)
selects [Binaryen's `wasm2js` translator](https://github.com/WebAssembly/binaryen#wasm2js).
The setting is deprecated. Keep the tested SDK for this experiment.

| Symptom | What worked here |
|---|---|
| `wasm2js cannot convert (try` | Build `wf_attr_edit` as Rust LLVM bitcode with `panic=abort` and full link-time optimization. Run LLVM's `lower-invoke` and `simplifycfg` on the combined module, including library code. Use Emscripten's C and compiler runtime libraries for arithmetic helpers. |
| Assertion mentioning `curr->align` | Run `llvm-memory-copy-fill-lowering` and `alignment-lowering` before translation. Use `-O0` for the final conversion. |
| Missing `link.txt` | Check the generator in `build-web/CMakeCache.txt`. For an existing Ninja build, configure a separate Release build with Unix Makefiles and pass its directory with `--build`. |
| Level data differs | Check the preloaded levels and font. Refresh the ordinary build if the inputs changed. If only the website differs, use the standalone check. |

Read `cargo.log`, `clang.log` and `link.log` in `$work` for the exact commands.
Use a fresh empty `work` directory for each build. This recipe removes exception
unwinding paths and the translator can change some trap behavior. The startup
test covers one level. It cannot establish full gameplay equivalence or
production suitability.

## What an older Roku could test

This experiment answers one question from the [Roku feasibility report](../investigations/2026-12-17-roku-port-feasibility.md).
World Foundry can execute as JavaScript without a native WebAssembly runtime.
[Roku's RSG 2.0 SDK](https://developer.roku.com/dev/docs/rsg-sdk-standing-docs-getting-started)
runs JavaScript in Hermes and renders through SceneGraph. It supplies no
browser environment for the canvas, WebGL 2, input or audio used above.
**There is no Roku package in this build.**

For each available device, collect just the model and software version,
including the build number. A short request for a tester is enough.

> Could you open **Settings → System → About** on each Roku and send the
> model and software version, including the build number? Just those two
> lines are enough. You can leave out the serial number and device ID.

[Roku's model lookup](https://support.roku.com/article/roku-os-release-notes)
and [software update screen](https://support.roku.com/article/update-the-software-on-your-streaming-device)
show where to find those details. Check the exact model in
[Roku's hardware table](https://developer.roku.com/dev/docs/hardware).
Some older models still receive updates.

- **Roku OS 16.0 or newer** meets the [RSG 2.0 minimum for sideloading](https://developer.roku.com/dev/docs/rsg-sdk-standing-docs-getting-started-first-app).
  A useful first test would be a small app that runs one translated calculation
  in Hermes and displays a known result in SceneGraph. Record the model, OS
  build, app revision and result. Test graphics separately.
- **Earlier OS** means the TypeScript test must wait. If the device is
  updatable and the owner wants to update, check the installed version again
  afterward. A model capped below 16.0 could still help with a separate
  BrightScript sprite test.

No Roku hardware was used for the browser checks. Hermes compatibility,
memory use, rendering and playable frame rates remain open questions.
