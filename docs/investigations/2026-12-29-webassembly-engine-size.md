# The WebAssembly engine: how big it is, and how small it can get

**Measured 2026‑12‑29** at commit `ae3567626` (branch `2026-new-level`), with [Emscripten](https://emscripten.org/) 6.0.0 in the `linux-test` container. Asked by Will: "how small is the webassembly version of world foundry? (independent of the data cd.iff file) give detailed breakdown. what can we do to make it smaller? how small can we make it (without sacrificing capability, ofc, BUT at the same time, once a level set cd.iff is known, i'm not against rebuilding the engine without features that we don't use; how could we do that??)" and, while the builds ran: "i want to establish baselines for web pages and flutter and android apps, btw. webassembly and something closer to the native c++? is that possible?"

Every size here is in bytes, or in decimal KB and MB (1 KB = 1,000 bytes). "gzip" is `gzip -9` and "Brotli" is quality 11: the two forms a web server sends. Every number in a table was measured today unless its row says otherwise. The level data (`wf_game.data`, or a `cd.iff`) is left out throughout, as asked.

## Short answer

**The engine is 2.56 MB on disk and 1.00 MB over the wire with gzip, or 0.76 MB with Brotli.** That is three files: `wf_game.wasm` (2,414,728 bytes), `wf_game.js` (142,452) and `wf_game.html` (4,678).

**Where it goes.** [Jolt Physics](https://github.com/jrouwe/JoltPhysics) is 41% of the `.wasm`. The engine's own code is 33%. The language runtimes (C, C++ and Rust) are 13%, audio is 7%, and string literals are 4%, a third of them shader source.

**What makes it smaller without giving anything up**, each one built, measured and run in a browser today:

| Step | `.wasm`, bytes | Engine download, Brotli | Cost |
|---|---|---|---|
| Today | 2,414,728 | 759 KB | |
| Register only the Jolt shapes the engine creates | 1,956,420 | 636 KB | none found: 12 lines, three levels run |
| The step above, plus `-Os`, whole-program LTO, a minified browser-only JavaScript runtime and `emmalloc` | 1,685,844 | 574 KB | speed: not measured |
| The same with `-Oz` | 1,471,618 | 531 KB | speed: not measured, and `-Oz` gives up more of it than `-Os` |

**Built for one level set**, the same engine drops what that set never names. For the nine web demo levels that is 1,437,728 bytes, 521 KB on the wire. The larger prize needs two switches that do not exist yet: no audio (160 KB of today's file) and no physics (up to 988 KB), for level sets that use neither.

**How to build for a level set.** Three mechanisms, in [section 5](#5-an-engine-built-for-one-level-set). The one to build first: a scan of the packed levels writes a feature list, CMake turns that list into the engine's few dispatch tables (which actor kinds, which script words, which collision shapes), and the linker removes everything those tables no longer reach. The engine refuses, loudly, a level that needs something it was built without. A second mechanism needs no source change at all: Snowgoons runs 760 of the engine's 3,224 functions, and [Binaryen](https://github.com/WebAssembly/binaryen)'s `wasm-split` can ship those first (1.1 MB of the 2.4 MB) and fetch the rest only if it is ever called.

**Baselines.** The same engine as native C++ in the Android app is 4.2 MB (ARM64) and 3.4 MB (ARMv7), as shipped on 2026‑12‑26 (3.3 MB and 2.8 MB since the export fix of section 6), so the WebAssembly build is the smallest form we have, at 57% of the ARM64 library as shipped and 72% of the fixed one. Yes, both forms are possible, but where depends on the host: an Android app and a Flutter mobile app can load the native library; a web page and a Flutter web app can only run WebAssembly. The table is in [section 2](#2-baselines).

## 1. The baseline

### What a browser downloads

| File | What it is | Raw | gzip | Brotli |
|---|---|---|---|---|
| `wf_game.wasm` | the engine: all C, C++ and Rust code and its constant data | 2,414,728 | 961,516 | 724,239 |
| `wf_game.js` | Emscripten's JavaScript runtime: WebGL, file system, audio and input bindings, the loader for `wf_game.data` | 142,452 | 37,725 | 33,327 |
| `wf_game.html` | the page shell ([`web/shell.html`](../../web/shell.html)) | 4,678 | 2,050 | 1,677 |
| **Engine in all** | | **2,561,858** | **1,001,291** | **759,243** |

For scale only: `wf_game.data`, which holds the nine demo levels and the 2.8 MB UI font atlas, is 6,981,120 bytes raw and 1,065,314 with gzip. A visitor downloads more level data than engine.

The configuration is the one `task build-web` uses: CMake `Release` with `-O3` and thin LTO for the engine, `-O2` without LTO for Jolt, and Binaryen `-O3` at the link. No scripting language but [zForth](https://github.com/zevv/zForth); no REST API, debug bridge or editor.

### Inside the `.wasm`

| Section | Bytes | Share |
|---|---|---|
| Code (3,224 functions) | 2,210,924 | 91.6% |
| Data (1,409 segments) | 191,640 | 7.9% |
| Element (the indirect-call table) | 6,482 | 0.3% |
| Function, type, import, export and the rest | 5,682 | 0.2% |

The link already garbage-collects unused functions and strips names and debug information, so there is no dead weight of that kind to remove.

### Code and data by component

Each function is attributed to the object file or system library that defines it, and each data byte to the object that contributed it, with [`scripts/wasm-size-breakdown.py`](../../scripts/wasm-size-breakdown.py). The attributed build is byte-for-byte the same code as the shipped one, linked a second time with function names kept. Code that the optimiser inlined counts as its caller's.

<!-- gen:chart:components -->
<svg viewBox="0 0 820 460" width="820" height="460" role="img" aria-label="wf_game.wasm by component: code plus data, KB (2,415 KB in all)" style="max-width:100%;height:auto;font-family:system-ui,sans-serif;font-size:13px">
<text x="2" y="18" font-weight="600" font-size="15" fill="currentColor">wf_game.wasm by component: code plus data, KB (2,415 KB in all)</text>
<text x="320" y="47" text-anchor="end" fill="currentColor">Jolt Physics</text>
<path d="M330,34 h376.0 a4,4 0 0 1 4,4 v10 a4,4 0 0 1 -4,4 h-376.0 z" fill="#257de0"><title>Jolt Physics: 988 KB</title></path>
<text x="718.0" y="47" fill="currentColor">988 KB</text>
<text x="320" y="75" text-anchor="end" fill="currentColor">Game layer (level load, actors, frame loop)</text>
<path d="M330,62 h114.6 a4,4 0 0 1 4,4 v10 a4,4 0 0 1 -4,4 h-114.6 z" fill="#257de0"><title>Game layer (level load, actors, frame loop): 308 KB</title></path>
<text x="456.6" y="75" fill="currentColor">308 KB</text>
<text x="320" y="103" text-anchor="end" fill="currentColor">Renderer and mesh deformers</text>
<path d="M330,90 h74.8 a4,4 0 0 1 4,4 v10 a4,4 0 0 1 -4,4 h-74.8 z" fill="#257de0"><title>Renderer and mesh deformers: 205 KB</title></path>
<text x="416.8" y="103" fill="currentColor">205 KB</text>
<text x="320" y="131" text-anchor="end" fill="currentColor">Audio (miniaudio and the engine’s audio)</text>
<path d="M330,118 h57.6 a4,4 0 0 1 4,4 v10 a4,4 0 0 1 -4,4 h-57.6 z" fill="#257de0"><title>Audio (miniaudio and the engine’s audio): 160 KB</title></path>
<text x="399.6" y="131" fill="currentColor">160 KB</text>
<text x="320" y="159" text-anchor="end" fill="currentColor">C++ runtime (libc++, libc++abi)</text>
<path d="M330,146 h40.1 a4,4 0 0 1 4,4 v10 a4,4 0 0 1 -4,4 h-40.1 z" fill="#257de0"><title>C++ runtime (libc++, libc++abi): 115 KB</title></path>
<text x="382.1" y="159" fill="currentColor">115 KB</text>
<text x="320" y="187" text-anchor="end" fill="currentColor">Rust attribute validator and Rust std</text>
<path d="M330,174 h35.0 a4,4 0 0 1 4,4 v10 a4,4 0 0 1 -4,4 h-35.0 z" fill="#257de0"><title>Rust attribute validator and Rust std: 101 KB</title></path>
<text x="377.0" y="187" fill="currentColor">101 KB</text>
<text x="320" y="215" text-anchor="end" fill="currentColor">String literals (all components)</text>
<path d="M330,202 h30.8 a4,4 0 0 1 4,4 v10 a4,4 0 0 1 -4,4 h-30.8 z" fill="#257de0"><title>String literals (all components): 90 KB</title></path>
<text x="372.8" y="215" fill="currentColor">90 KB</text>
<text x="320" y="243" text-anchor="end" fill="currentColor">C runtime (musl, dlmalloc, compiler-rt)</text>
<path d="M330,230 h29.7 a4,4 0 0 1 4,4 v10 a4,4 0 0 1 -4,4 h-29.7 z" fill="#257de0"><title>C runtime (musl, dlmalloc, compiler-rt): 88 KB</title></path>
<text x="371.7" y="243" fill="currentColor">88 KB</text>
<text x="320" y="271" text-anchor="end" fill="currentColor">main() and static constructors</text>
<path d="M330,258 h24.7 a4,4 0 0 1 4,4 v10 a4,4 0 0 1 -4,4 h-24.7 z" fill="#257de0"><title>main() and static constructors: 75 KB</title></path>
<text x="366.7" y="271" fill="currentColor">75 KB</text>
<text x="320" y="299" text-anchor="end" fill="currentColor">Script bridge (Forth words, level helpers)</text>
<path d="M330,286 h23.5 a4,4 0 0 1 4,4 v10 a4,4 0 0 1 -4,4 h-23.5 z" fill="#257de0"><title>Script bridge (Forth words, level helpers): 71 KB</title></path>
<text x="365.5" y="299" fill="currentColor">71 KB</text>
<text x="320" y="327" text-anchor="end" fill="currentColor">Rest of the engine</text>
<path d="M330,314 h23.0 a4,4 0 0 1 4,4 v10 a4,4 0 0 1 -4,4 h-23.0 z" fill="#257de0"><title>Rest of the engine: 70 KB</title></path>
<text x="365.0" y="327" fill="currentColor">70 KB</text>
<text x="320" y="355" text-anchor="end" fill="currentColor">Runtime properties and settings forms</text>
<path d="M330,342 h18.1 a4,4 0 0 1 4,4 v10 a4,4 0 0 1 -4,4 h-18.1 z" fill="#257de0"><title>Runtime properties and settings forms: 58 KB</title></path>
<text x="360.1" y="355" fill="currentColor">58 KB</text>
<text x="320" y="383" text-anchor="end" fill="currentColor">zForth interpreter</text>
<path d="M330,370 h12.7 a4,4 0 0 1 4,4 v10 a4,4 0 0 1 -4,4 h-12.7 z" fill="#257de0"><title>zForth interpreter: 43 KB</title></path>
<text x="354.7" y="383" fill="currentColor">43 KB</text>
<text x="320" y="411" text-anchor="end" fill="currentColor">Neural Forth</text>
<path d="M330,398 h4.0 a4,4 0 0 1 4,4 v10 a4,4 0 0 1 -4,4 h-4.0 z" fill="#257de0"><title>Neural Forth: 21 KB</title></path>
<text x="346.0" y="411" fill="currentColor">21 KB</text>
<text x="320" y="439" text-anchor="end" fill="currentColor">Other sections and segment headers</text>
<path d="M330,426 h4.5 a4,4 0 0 1 4,4 v10 a4,4 0 0 1 -4,4 h-4.5 z" fill="#257de0"><title>Other sections and segment headers: 22 KB</title></path>
<text x="346.5" y="439" fill="currentColor">22 KB</text>
<line x1="330" y1="30" x2="330" y2="448" stroke="currentColor" stroke-opacity="0.35"/>
</svg>
<!-- /gen:chart:components -->

<!-- gen:table:components -->
| Component | Code | Data | Total | Share of file |
|---|---|---|---|---|
| Jolt Physics | 979,547 | 8,021 | 987,568 | 40.9% |
| Game layer (level load, actors, frame loop) | 297,004 | 11,262 | 308,266 | 12.8% |
| Renderer and mesh deformers | 202,107 | 2,589 | 204,696 | 8.5% |
| Audio (miniaudio and the engine’s audio) | 154,635 | 5,345 | 159,980 | 6.6% |
| C++ runtime (libc++, libc++abi) | 104,951 | 9,770 | 114,721 | 4.8% |
| Rust attribute validator and Rust std | 78,611 | 22,746 | 101,357 | 4.2% |
| String literals (all components) | 0 | 90,446 | 90,446 | 3.7% |
| C runtime (musl, dlmalloc, compiler-rt) | 68,248 | 19,395 | 87,643 | 3.6% |
| main() and static constructors | 74,516 | 0 | 74,516 | 3.1% |
| Script bridge (Forth words, level helpers) | 68,441 | 2,997 | 71,438 | 3.0% |
| Rest of the engine | 69,017 | 1,255 | 70,272 | 2.9% |
| Runtime properties and settings forms | 49,998 | 7,538 | 57,536 | 2.4% |
| zForth interpreter | 43,139 | 181 | 43,320 | 1.8% |
| Neural Forth | 20,703 | 158 | 20,861 | 0.9% |
| Other sections and data segment headers | | | 22,108 | 0.9% |
| **Total** | **2,210,917** | **181,703** | **2,414,728** | 100% |
<!-- /gen:table:components -->

Read in four groups:

- **Physics, 41%.** One library.
- **The engine itself, 33%** (787 KB): game layer, renderer, script bridge, settings forms, `main()` and the rest.
- **Runtimes, 13%** (304 KB): the C++ library (115 KB), the C library (88 KB) and the Rust standard library that comes with the attribute validator (101 KB).
- **Audio, 7%** (160 KB), nearly all of it [miniaudio](https://miniaud.io/).

### Inside Jolt

Jolt's functions grouped by what they are for, from their names (the first matching keyword wins, so the split is approximate). The third column is the same build with the one-step fix from [section 3](#3-what-makes-it-smaller).

<!-- gen:table:jolt -->
| Part of Jolt | Code today | With minimal registration | Change |
|---|---|---|---|
| Joint constraints (hinge, slider, six-DOF, path, gear …) | 140,472 | 3,178 | -137,294 |
| Compound and decorated shapes | 137,967 | 23,466 | -114,501 |
| Mesh shape and its tree builder | 83,811 | 79,285 | -4,526 |
| Contact solver | 82,418 | 71,332 | -11,086 |
| Narrow phase and queries | 73,654 | 71,180 | -2,474 |
| Height field shape | 62,728 | 0 | -62,728 |
| Simulation core (system, islands, bodies) | 62,636 | 64,627 | +1,991 |
| Primitive shapes (box, sphere, capsule, cylinder, plane …) | 57,039 | 27,203 | -29,836 |
| Vehicles | 53,746 | 43,013 | -10,733 |
| Soft bodies | 53,194 | 33,255 | -19,939 |
| Everything else in Jolt | 50,468 | 32,875 | -17,593 |
| Broad phase | 41,738 | 42,898 | +1,160 |
| Convex hull shape and builder | 40,213 | 2,770 | -37,443 |
| Character controllers | 39,463 | 40,863 | +1,400 |
| **Jolt code in all** | **979,547** | **535,945** | **-443,602** |
<!-- /gen:table:jolt -->

The engine creates boxes, spheres, capsules, triangle meshes, and scaled or rotated copies of them. It uses one constraint type, the wheeled vehicle, and the virtual character controller. It never creates a height field, a soft body, a compound shape, a cylinder, a plane, or any of the twelve joint constraints. Those are in the file because `JPH::RegisterTypes()` names every type Jolt has, for a serialisation system this build does not use.

### Inside the engine's own code

| Object file | Code | What is in it |
|---|---|---|
| `game/game.cc` | 155,946 | `WFGame::LoadLevel` (96,336, the largest function in the file) and `StepFrame` (52,876): most of level loading is inlined into these two |
| `gfx/glpipeline/backend_modern.cc` | 64,156 | the OpenGL ES 3 / WebGL 2 backend |
| `engine/stubs/scripting_zforth.cc` | 61,454 | the Forth words, and the level-specific helpers behind them: file-system navigator, treemap, plant growth, profiling |
| `main()` | 53,048 | start-up, with option parsing inlined |
| `game/actor.cc` | 44,451 | the actor base class |
| zForth's `run` | 39,470 | the interpreter loop |
| `gfx/rendobj3.cc` and `gfx/camera.cc` | 58,173 | 3D render objects and the camera |
| `renderassets/mesh_deformer.cc` | 26,861 | the deformers (fish, fins, plants, poses) |
| `game/runtime_options.cc` | 26,264 | the options file reader |
| `game/level.cc` | 25,706 | the level, and the actor factory |
| All 108 actor kinds apart from `Actor` | about 20,000 | each class is 0.3 to 2.7 KB |

The actor classes are small. A build that drops unused actor kinds saves little by itself; what matters is what each kind and each script word *pulls in*: physics, audio, deformers, settings forms.

### Data

Half of the data section is string literals, 90,145 bytes of them:

| Strings | Bytes | Note |
|---|---|---|
| GLSL shader source | 32,018 | one shader is 22,664 bytes; 19 of its lines were Metal (`__METAL_VERSION__`) branches, removed since (section 6) |
| Names and plain words | 22,706 | property names, option names, C library messages |
| Other text | 17,697 | much of it Rust panic messages |
| `printf` formats and log lines | 12,299 | includes test and diagnostic output such as `static-mesh-check:` |
| Forth source for the built-in words | 3,397 | |
| The rest | 2,028 | includes absolute build paths such as `/src/wfsource/source/memory/mempool.cc` |

The other half is tables: the Rust library's (22,746), the C library's (19,391), the engine's (about 31,000), the C++ library's (9,770) and Jolt's (8,021).

### The JavaScript runtime

Of `wf_game.js`'s 142 KB, about 45 KB is Emscripten's virtual file system (`FS`, `MEMFS`, `IDBFS`, `TTY`, paths), which the engine uses to read `wf_game.data` and to keep high scores. About 10 KB is the `Browser` helper, 6 KB is the JavaScript that miniaudio's Web Audio backend embeds, and there are 160 WebGL functions. The file is not minified beyond whitespace.

## 2. Baselines

### The same engine in each form

| Form | Where it runs | File | Raw | gzip | Brotli |
|---|---|---|---|---|---|
| **WebAssembly** | any browser, a WebView, Flutter web | `wf_game.wasm` | 2,414,728 | 961,516 | 724,239 |
| **Native C++, ARM64** | Android app, Flutter Android app | `libwf_game.so` (arm64-v8a) | 4,205,256 | 1,798,868 | 1,397,570 |
| **Native C++, ARMv7** | the same, 32-bit (the Chromecast HD's ABI) | `libwf_game.so` (armeabi-v7a) | 3,399,400 | 1,777,318 | 1,491,812 |
| JavaScript, no WebAssembly | browsers without WebAssembly | `wf_game.js` | 25.6 MiB | not measured | not measured |

The two native libraries are from the release APK built on 2026‑12‑26 (`worldfoundry-condo-release.apk`, 9,184,982 bytes), which stores them deflated at 1,804,109 and 1,780,391 bytes. The JavaScript figure is from the [how-to that built it](../howto/wf-game-without-webassembly.md) on 2026‑12‑18, not from today.

**WebAssembly is the smallest form: 57% of the ARM64 library raw, 53% compressed.** The comparison is close but not exact. The Android build compiles Jolt with `-O3` and LTO where the web build uses `-O2`; the native library carries 600 KB of dynamic-linking and unwinding tables that a `.wasm` has no equivalent of; and its `.text` alone, 2,880,296 bytes, is 30% larger than the whole `.wasm` code section, partly because WebAssembly's stack-machine encoding is denser than ARM64 instructions, and partly because of those flags and of the Rust code the Android library is made to keep ([section 6](#6-side-findings)).

### Can a host have WebAssembly and something closer to native C++?

| Host | WebAssembly | Native C++ | What "closer to native" means there |
|---|---|---|---|
| **Web page** | yes: this build | **no** | Nothing. WebAssembly *is* the closest a browser gets: the same C++ compiled by the same Clang, running at near-native speed. The only other form is the JavaScript translation above, which is ten times larger and further from native, not closer |
| **Android app** | possible, in a WebView | **yes: what the APKs ship** | The NDK build, `libwf_game.so`, loaded by a `NativeActivity`. This is the native C++ engine with OpenGL ES 3, and it is what every World Foundry APK uses now |
| **Flutter app on Android or iOS** | possible, in a WebView widget | **yes** | The same native library, called through [`dart:ffi`](https://dart.dev/interop/c-interop) and drawing into a texture or platform view. Flutter adds its own engine: a minimal Flutter Android app was 4.3 MB (ARM) and 4.6 MB (ARM64) compressed in Flutter's last published measurement, from 2019 |
| **Flutter web app** | **yes** | no | `dart:ffi` cannot be imported when Dart compiles to the web. The engine would be this same `.wasm`, on its own canvas, called through [`dart:js_interop`](https://dart.dev/web/wasm). Flutter's own web renderer adds 1.2 to 1.6 MB with Brotli |

So one engine source gives two binaries, and each host takes the one it can run. An Android app *could* carry the WebAssembly build in a WebView and save 2.6 MB of APK (1.0 MB against 3.6 MB for both ABIs), at the price of WebGL 2 in place of OpenGL ES 3, a slower engine, and a second code path to test. Nothing measured today argues for that.

### What other things weigh

Read from each source on 2026‑12‑29 by a research pass. "Measured" means the file was downloaded and counted that day.

| Thing | Size | Kind of number | Source |
|---|---|---|---|
| **World Foundry engine, web** | **1.00 MB gzip, 0.76 MB Brotli** | measured, engine without level data | this report |
| Median web page, desktop / mobile | 2,862 KB / 2,559 KB | whole page, transfer size, July 2025 crawl | [Web Almanac 2025, Page Weight](https://almanac.httparchive.org/en/2025/page-weight) |
| JavaScript on the median page, desktop / mobile | 697 KB / 632 KB | compressed | the same chapter |
| Flutter web renderer: CanvasKit / skwasm | 1,567,012 / 1,233,041 | measured, Brotli, Flutter 3.50.4's files; the renderer only, without the app | [Flutter web renderers](https://docs.flutter.dev/platform-integration/web/renderers) |
| Minimal Flutter Android app, ARM / ARM64 | 4.3 MB / 4.6 MB | compressed APK, measured by Flutter in 2019; the current FAQ says only "a few megabytes" | [Flutter FAQ, archived 2021‑06‑03](http://web.archive.org/web/20210603003603/https://flutter.dev/docs/resources/faq) |
| [Godot](https://godotengine.org/) 4.8.0 web export, near-empty project | 32,012,415 raw; 6,653,149 Brotli | third-party demo, the `.wasm` alone | [Godot web test build](https://deml.io/experiments/godot-webgl/4.8.0-webgl2/) |
| [Unity](https://unity.com/) 6000.6 web build, minimal project | 3.76 MB (built-in pipeline), 7.52 MB (URP) | third-party, whole build, Brotli | [Unity WebGL loading test](https://github.com/JohannesDeml/UnityWebGL-LoadingTest) |
| [Defold](https://defold.com/) 1.14.2 web engine | 3,143,389 | vendor's table, apparently uncompressed | [Defold build-size report](https://raw.githubusercontent.com/defold/build-size/master/engine_report.csv) |
| [PlayCanvas](https://playcanvas.com/) 2.25.0, whole library | 2,918,355 minified; 753,077 gzip | JavaScript, no physics | [Bundlephobia](https://bundlephobia.com/api/size?package=playcanvas@2.25.0) |
| [three.js](https://threejs.org/) r180, whole library | 720,032 minified; 179,261 gzip | measured; a renderer only, no physics, audio or scripting | [three.js on jsDelivr](https://cdn.jsdelivr.net/npm/three@0.180.0/build/three.module.min.js) |
| Jolt as a stand-alone web library, all features and bindings | 2,027,832 raw; 746,288 gzip | measured, `jolt-physics` 1.1.2 | [JoltPhysics.js](https://github.com/jrouwe/JoltPhysics.js) |
| [Rapier](https://rapier.rs/) 3D physics, web | 3,082,103 raw; 1,168,707 gzip | measured, 0.21.0 | [rapier3d on jsDelivr](https://cdn.jsdelivr.net/npm/@dimforge/rapier3d@0.21.0/rapier_wasm3d_bg.wasm) |
| Bullet physics, web (`ammo.js`) | 750,028 raw; 289,886 gzip | measured, third-party package | [ammojs-typed on jsDelivr](https://cdn.jsdelivr.net/npm/ammojs-typed@1.1.0/ammo/ammo.wasm.wasm) |
| Play Store limit for an app's base module | 500 MB, with a mobile-data warning above 200 MB | compressed download | [Play Console Help](https://support.google.com/googleplay/android-developer/answer/9859372) |

Three readings. The whole engine, with physics, audio, scripting and a renderer, downloads in about a third of the weight of the median web page (1.00 MB against 2.86 MB with gzip), though it is more than that page spends on JavaScript (697 KB). It is about a ninth of a Godot export and a fifth of a minimal Unity one, with Brotli. And the physics library is the place to look: the stand-alone Jolt package is 746 KB with gzip, and our whole engine including Jolt is 962 KB.

No vendor publishes a figure for Godot or Unity, so those two rows are third-party measurements. No authoritative figure was found for [Bevy](https://bevyengine.org/), nor a current official one for a minimal Flutter app on Android or on the web.

## 3. What makes it smaller

Every row is a real build of today's tree. "Runs" means it loaded Snowgoons in headless Chromium (WebGL 2 on SwiftShader), drew 240 frames and threw nothing.

<!-- gen:table:variants -->
| Build | `.wasm` | Change | `.wasm`, gzip | `.wasm`, Brotli | Runs |
|---|---|---|---|---|---|
| **Today** (`-O3`, thin LTO; Jolt `-O2`, no LTO) | 2,414,728 |  | 961,516 | 724,239 | yes |
| Link step at `-Oz`, same objects | 2,385,439 | -29,289 (-1.2%) | 950,497 | 716,444 | not run |
| `emmalloc` in place of `dlmalloc` | 2,407,532 | -7,196 (-0.3%) | 958,462 | 722,038 | not run |
| Jolt under thin LTO too | 2,421,150 | +6,422 (+0.3%) | 957,850 | 722,771 | not run |
| Everything at `-Os`, whole-program LTO | 2,178,544 | -236,184 (-9.8%) | 887,409 | 678,999 | yes |
| Everything at `-Oz`, whole-program LTO | 1,927,761 | -486,967 (-20.2%) | 803,027 | 624,211 | yes |
| **Minimal Jolt registration** | 1,956,420 | -464,730 (-19.2%) | 776,926 | 601,478 | yes, three levels |
| Without Neural Forth | 2,393,358 | -27,792 (-1.1%) | 948,136 | 715,536 | not run |
| Actor factory for the WF Clocks set (39 kinds) | 2,393,654 | -27,496 (-1.1%) | 949,177 | 716,921 | no: the web bundle has no Clocks level |
| Actor factory for the web demo set (20 kinds) | 2,398,041 | -23,109 (-1.0%) | 951,805 | 718,687 | yes, two levels |
| Legacy physics in place of Jolt | did not build | | | | |

The last five rows are compared with the row "Jolt under thin LTO too", which is the same build tree with every feature on.

| JavaScript runtime | `wf_game.js` | gzip | Brotli | Runs |
|---|---|---|---|---|
| Today | 142,452 | 37,725 | 33,327 | yes |
| Closure compiler (`--closure 1`) | 61,065 | 23,699 | 21,112 | not run |
| Closure, browser-only (`-sENVIRONMENT=web`), `TextDecoder` only, `emmalloc`, no GL error tracking or automatic extensions | 57,320 | 22,438 | 19,958 | yes |
<!-- /gen:table:variants -->

What the table says:

1. **The physics registration is the one large, free step.** Replacing `JPH::RegisterTypes()` with the nine registration calls for the shapes the engine creates removes 464,730 bytes, 19% of the file, with no flag changed. Snowgoons, the first Mario level and Marble Madness all ran on it, with the snowman, Mario and the marble resting on their floors as before. It applies to Android as well, where Jolt is the same share of the library.
2. **Compiler flags give about 10% for `-Os` and 20% for `-Oz`**, and only when the whole program is compiled that way. Asking only the *link* step for `-Oz` gives 1.2%, because the code was already generated for speed. The price is speed, which this investigation did not measure.
3. **LTO over Jolt gives nothing by itself** (0.3% larger). The linker already drops unreferenced functions without it.
4. **The JavaScript halves with the Closure compiler** (142 KB to 61 KB; 38 KB to 24 KB with gzip), and loses a little more when told it only ever runs in a browser. `emmalloc` in place of `dlmalloc` saves 7 KB.
5. **Actor kinds and Neural Forth are small**: an actor factory for the WF Clocks set saves 27,496 bytes (1.1%), one for the web demo set 23,109 (1.0%), and leaving out Neural Forth 27,792 (1.1%).

Three things were looked at and not built:

- **Audio** has no off switch. Its attributed size is 159,980 bytes (miniaudio 140,768 of code, the engine's audio layer 9,818, the MIDI player 4,049, and 5,345 of data), plus about 6 KB of JavaScript. That is the saving for a level set with no sound, less whatever stub replaces it.
- **The C++ stream library** is in the build for five files that use `<fstream>`, `<sstream>` or `std::cout` (`runtime_options.cc`, `level_menu_host.cc`, `level.cc`, `loading_catalog.h`, `runtime_oad_adapter.cpp`). The locale and stream classes are 69,815 bytes of the C++ runtime's code. Reading those files with `fopen` and formatting with `snprintf` would remove most of that and some of the C++ runtime's 9,770 bytes of data.
- **The Rust validator** brings 101,357 bytes for two entry points (`wf_attr_check` and `wf_attr_oad_visit`), because it brings Rust's formatting and panic machinery: `<f64 as Display>::fmt` alone is 13,587 bytes. Its Cargo profile is already `opt-level = "s"`, `lto = true`, `panic = "abort"`. It is needed only where a level has live settings.

## 4. How small it can get

<!-- gen:chart:stack -->
<svg viewBox="0 0 760 196" width="760" height="196" role="img" aria-label="Engine download (wasm + JavaScript + HTML), Brotli, KB" style="max-width:100%;height:auto;font-family:system-ui,sans-serif;font-size:13px">
<text x="2" y="18" font-weight="600" font-size="15" fill="currentColor">Engine download (wasm + JavaScript + HTML), Brotli, KB</text>
<text x="240" y="47" text-anchor="end" fill="currentColor">Today</text>
<path d="M250,34 h396.0 a4,4 0 0 1 4,4 v10 a4,4 0 0 1 -4,4 h-396.0 z" fill="#257de0"><title>Today: 759 KB</title></path>
<text x="658.0" y="47" fill="currentColor">759 KB</text>
<text x="240" y="75" text-anchor="end" fill="currentColor">Minimal Jolt registration</text>
<path d="M250,62 h331.3 a4,4 0 0 1 4,4 v10 a4,4 0 0 1 -4,4 h-331.3 z" fill="#257de0"><title>Minimal Jolt registration: 636 KB</title></path>
<text x="593.3" y="75" fill="currentColor">636 KB</text>
<text x="240" y="103" text-anchor="end" fill="currentColor">General, -Os</text>
<path d="M250,90 h298.5 a4,4 0 0 1 4,4 v10 a4,4 0 0 1 -4,4 h-298.5 z" fill="#257de0"><title>General, -Os: 574 KB</title></path>
<text x="560.5" y="103" fill="currentColor">574 KB</text>
<text x="240" y="131" text-anchor="end" fill="currentColor">General, -Oz</text>
<path d="M250,118 h275.6 a4,4 0 0 1 4,4 v10 a4,4 0 0 1 -4,4 h-275.6 z" fill="#257de0"><title>General, -Oz: 531 KB</title></path>
<text x="537.6" y="131" fill="currentColor">531 KB</text>
<text x="240" y="159" text-anchor="end" fill="currentColor">Web demo level set, -Oz</text>
<path d="M250,146 h270.4 a4,4 0 0 1 4,4 v10 a4,4 0 0 1 -4,4 h-270.4 z" fill="#257de0"><title>Web demo level set, -Oz: 521 KB</title></path>
<text x="532.4" y="159" fill="currentColor">521 KB</text>
<line x1="250" y1="30" x2="250" y2="168" stroke="currentColor" stroke-opacity="0.35"/>
<text x="250" y="184" fill="currentColor" fill-opacity="0.7" font-size="12">Level data is not included.</text>
</svg>
<!-- /gen:chart:stack -->

<!-- gen:table:stack -->
| Build | What changed | `.wasm` | Engine, gzip | Engine, Brotli | Status |
|---|---|---|---|---|---|
| Today | the current configuration | 2,414,728 | 1,001,291 | 759,243 | runs |
| Minimal Jolt registration | only the shapes the engine creates; flags as today | 1,956,420 | 816,702 | 636,447 | runs: three levels |
| General, `-Os` | minimal Jolt registration, `-Os`, whole-program LTO, minified browser-only JavaScript, `emmalloc` | 1,685,844 | 724,542 | 574,161 | runs: two levels |
| General, `-Oz` | the same with `-Oz`: minimal Jolt registration, whole-program LTO, minified browser-only JavaScript, `emmalloc` | 1,471,618 | 657,698 | 530,656 | runs: four levels |
| Web demo level set, `-Oz` | the row above, plus the actor factory for its 20 kinds and no Neural Forth | 1,437,728 | 644,765 | 520,855 | runs: two levels |
<!-- /gen:table:stack -->

What is left in the smallest general build, against today's, by group (code only):

| Group | Code today | Smallest general build | Change |
|---|---|---|---|
| Jolt Physics | 979,547 | 498,331 | −49% |
| The engine itself | 692,642 | 378,624 | −45% |
| Runtimes (C, C++, Rust) | 251,810 | 218,322 | −13% |
| Audio | 154,635 | 104,730 | −32% |
| Forth (zForth, script bridge, Neural Forth) | 132,283 | 87,365 | −34% |
| **Code in all** | **2,210,917** | **1,287,372** | **−42%** |

Jolt is still the largest part, and the runtimes hardly moved: the Rust library is compiled by Cargo with its own settings, and the C and C++ libraries were already built for size.

Below the last measured row the numbers are arithmetic on that attribution, not builds:

- **A level set with no sound** would lose about 105 KB more.
- **A level set with no physics**, behind a null physics backend, would lose up to 498 KB more. That could not be measured: the only other backend, `-DWF_PHYSICS_ENGINE=legacy`, no longer compiles, because `movement/movevehicle.cc` calls Jolt directly. The switch has to be built first.
- **A level set with neither** would therefore be near 0.87 MB of `.wasm`, roughly 320 KB on the wire with its JavaScript. That is an estimate.
- **The floor for this architecture** is the code that every level runs: level loading, the renderer, the script interpreter, the C runtime. Snowgoons executes 38% of today's code in its first 600 frames, and Snowgoons with the Moon level together 42%. Going much below the estimate above would mean rewriting, not removing.

## 5. An engine built for one level set

### What a level set fixes

A packed level names everything it can ever ask the engine for. Three facts make that usable:

1. **Every actor is built by one switch.** `ConstructOadObject` in the generated [`oas/objects.c`](../../wfsource/source/oas/objects.c) maps the level's object type to a constructor. Templates that are spawned later (shadows, tools, missiles, explosions) are objects in the level too, so the level's object table is the complete list.
2. **Every script word is one case of one switch.** Level scripts are Forth text stored in the level. Each engine word is a `sys` number (`: fish-deform 171 sys ;`) handled in `zf_host_sys` in [`scripting_zforth.cc`](../../engine/stubs/scripting_zforth.cc).
3. **Physics, audio and deformers are reached only through those two**, plus fields of the objects: mobility and mass, a sound or music reference, a deformer chunk on a mesh.

A census of the actor kinds, with `lvldump -analysis` over each level:

| Level set | Levels | Actor kinds used, of 108 | What is absent |
|---|---|---|---|
| Web demo (Moon, Snowgoons, Q*bert, four Mario levels, Marble Madness, PILOT demo) | 9 | 20 | every level-specific `…Settings` kind; only the generic `LevelSettings` appears |
| WF Clocks | 27 | 39 | enemies, missiles, tools, shields, gold, generators, warps: every game-play kind |
| Aquarium | 13 of 14 scanned | 23 | the same game-play kinds |

### Mechanism A: the level set chooses the roots, the linker does the rest

<!-- gen:diagram:pipeline -->
<svg viewBox="0 0 860 340" width="860" height="340" role="img" aria-label="From a level set to an engine built for it" style="max-width:100%;height:auto;font-family:system-ui,sans-serif;font-size:13px">
<defs><marker id="wsz-a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="currentColor"/></marker></defs>
<g fill="none" stroke="currentColor" stroke-width="1.5">
<rect x="10" y="30" width="180" height="64" rx="8"/><rect x="230" y="30" width="180" height="64" rx="8"/><rect x="450" y="30" width="180" height="64" rx="8"/><rect x="670" y="30" width="180" height="64" rx="8"/>
<rect x="450" y="150" width="180" height="64" rx="8"/><rect x="230" y="150" width="180" height="64" rx="8"/><rect x="10" y="150" width="180" height="64" rx="8"/>
<rect x="10" y="266" width="840" height="60" rx="8" stroke-dasharray="6 4"/>
<path d="M190,62 H226" marker-end="url(#wsz-a)"/><path d="M410,62 H446" marker-end="url(#wsz-a)"/><path d="M630,62 H666" marker-end="url(#wsz-a)"/>
<path d="M540,94 V146" marker-end="url(#wsz-a)"/><path d="M450,182 H414" marker-end="url(#wsz-a)"/><path d="M230,182 H194" marker-end="url(#wsz-a)"/>
<path d="M100,214 V262" marker-end="url(#wsz-a)"/><path d="M760,94 V262" marker-end="url(#wsz-a)"/>
</g>
<g fill="currentColor" text-anchor="middle">
<text x="100" y="56" font-weight="600">Level set</text><text x="100" y="76">manifest, standalone .iff</text>
<text x="320" y="56" font-weight="600">Feature scan</text><text x="320" y="76">at pack time</text>
<text x="540" y="56" font-weight="600">features.json</text><text x="540" y="76">kinds, words, shapes, flags</text>
<text x="760" y="56" font-weight="600">cdpack</text><text x="760" y="76">required list in cd.iff</text>
<text x="540" y="176" font-weight="600">CMake</text><text x="540" y="196">header + actor factory</text>
<text x="320" y="176" font-weight="600">LTO link</text><text x="320" y="196">unreached code leaves</text>
<text x="100" y="176" font-weight="600">Engine</text><text x="100" y="196">built list recorded in it</text>
<text x="430" y="291" font-weight="600">At load: the bundle's required features must all be in the engine's built list,</text><text x="430" y="311">or the engine stops with a fatal error that names the missing one</text>
<text x="630" y="126" font-size="12">-DWF_FEATURE_MANIFEST</text>
</g>
</svg>
<!-- /gen:diagram:pipeline -->

1. **Scan.** A small tool beside `cdpack` and `lvldump` (Rust, run at pack time, in line with resolving at export and not at run time) reads the levels of a bundle and writes `features.json`: the actor kinds, the `sys` numbers its scripts reach, the collision shapes and movement types its objects ask for, and yes-or-no facts: any sound, any music, any deformer, any settings object, anything that moves under physics.
2. **Generate.** CMake takes `-DWF_FEATURE_MANIFEST=features.json` and writes one header of `#define WF_FEAT_… 0|1` plus the filtered actor factory.
3. **Cut at the roots only.** The engine tests those macros in a handful of places: the actor factory, the `sys` switch, the Jolt registration, the audio start-up, the deformer and settings registries. Nothing else in the engine gets an `#ifdef`. With LTO, a class nobody constructs and a function nobody calls leave the binary by themselves.
4. **Refuse loudly.** The engine build records its feature list. `cdpack` writes the bundle's required list into the `cd.iff`. At load, a level that needs a feature the engine lacks is a `FatalError` that names the feature, in Release as well as Debug. Today the factory's default branch is `assert(0)`, which a Release build compiles out; that has to become a real error before any kind is ever dropped.

Two of the roots were prototyped today, both off by default:

- `-DWF_LEVEL_SET_KINDS=<file>` builds the actor factory from a list of kinds ([`scripts/filter-object-factory.py`](../../scripts/filter-object-factory.py)). For the WF Clocks set it keeps 39 kinds and saves 27,496 bytes. For the web demo set it keeps 20 and saves 23,109, and Snowgoons and the first Mario level ran on that build. The Clocks set saves more with fewer kinds dropped because what it drops is the game-play classes; the web demo set drops settings classes, which are tiny.
- `-DWF_JOLT_MINIMAL_TYPES=ON` is the shape registration. Today it registers what the *engine* can create, which is the no-capability-lost version; driven by a manifest it would register what the *level set* uses, and drop the vehicle code (43 KB) and the character controller (41 KB) where no level has a car or a walking player.

What each root is worth, from today's attribution (the code reachable through it; upper bounds, because some of it is shared):

| Root | A level set decides it by | Code and data behind it |
|---|---|---|
| Physics on or off | any object that moves under physics or collides | up to 988 KB (536 KB after minimal registration) |
| Collision shapes, vehicles, character controller | shape and movement fields | 465 KB measured for the general case; about 84 KB more for vehicles and characters |
| Audio | any sound or music reference | 160 KB |
| Rust validator and settings forms | any `…Settings` object | 101 KB + 58 KB + 26 KB |
| Script words and their helpers | the words in the level's Forth text | up to 100 KB: navigator and treemap, plants, deformers, lava, fire |
| Mesh deformers | deformer chunks on meshes | 45 KB |
| Neural Forth | its `sys` number in a script | 28 KB measured |
| Actor kinds | the object table | 23 to 27 KB measured |

### Mechanism B: run the levels, then split the engine

This needs no change to the engine. Binaryen's `wasm-split` instruments the `.wasm`; the level set is played once (here by headless Chromium); the profile lists the functions that ran; and the tool writes a primary module with those and a secondary module with the rest. The page loads the primary. The secondary is fetched only if something in it is called, so no capability is lost.

| Profile | Code in the primary module | Share of today's 2,210,917 bytes |
|---|---|---|
| Snowgoons, 600 frames | 845,774 | 38% |
| Snowgoons and the Moon level, 600 frames each | 939,117 | 42% |

Split by a 300-frame Snowgoons profile, in which 760 of the 3,224 functions ran, the primary module is 1,108,055 bytes (436,994 with gzip) and the secondary is 1,404,143.

What Snowgoons runs, by component: 76% of the game layer, 72% of the renderer, 21% of Jolt, 35% of miniaudio, 16% of the C++ runtime, 2% of the deformers, 1% of the Rust library and none of Neural Forth.

Its limits: a profile covers what the run exercised, so an attract-mode run misses game-play paths, and those then cost a second download and a pause the first time they are hit. Emscripten's own support for loading the second module (`-sSPLIT_MODULE`) is [marked experimental](https://emscripten.org/docs/optimizing/Module-Splitting.html). It suits the screensaver bundles, whose levels have no branches a profile run cannot reach, better than the games.

### Mechanism C: named presets of the switches that exist

The coarse switches are already CMake options: the scripting languages and `WF_NEURAL_FORTH` today, and, once built, audio and physics on or off. A preset per product (`web-demo`, `clocks`, `aquarium`) in `CMakePresets.json` costs an afternoon and captures the large items without any scanning. It is also what the manifest of mechanism A would generate, so it is a first step toward it and not a detour.

## 6. Side findings

Six of these were fixed the same day, and each now has a check in the release gate (`task release-gate`, [plan](../plans/2026‑12‑29‑release-gate.md)). They stay here, struck through, with what was done.

- ~~**The Android library exports 1,808 Rust symbols.**~~ Fixed, and it was worse than reported: the screensaver library `libwf_dream.so`, the one on the Chromecasts, never had the trim and exported 3,961 symbols. Both libraries now link with an allow-list the linker enforces ([`scripts/android_exports.py`](../../scripts/android_exports.py)): 26 and 13 exports. arm64 `libwf_game.so` went from 4,205,256 to 3,332,624 bytes and `libwf_dream.so` from 4,724,816 to 3,250,624. Gate check: `exports`.
- ~~**The web build cannot be built in a container as the repository stands.**~~ Fixed: the `linux-test` image carries Emscripten 6.0.0 and the wasm target for Rust 1.85.1, and `task build-web` builds there. Gate check: `container-build`.
- **`-DWF_PHYSICS_ENGINE=legacy` no longer builds.** `movement/movevehicle.cc` uses the Jolt vehicle interface without a guard (eight errors). The option should be removed, or become the null backend that a level set without physics needs.
- ~~**`memory/pooltest.cc`, an allocator self-test, is compiled into the release engine.**~~ Fixed: `WF_SELF_TESTS` is off for Android, web and iOS, which also leaves out a Jolt self-test that ran on every start. Gate check: `no-self-tests`.
- ~~**The release build prints constantly.**~~ Fixed: 240 frames of Snowgoons now print 17 lines, all at start-up, where they printed 147 to 1,087. Gate check: `quiet-run`.
- ~~**Build paths are in the binary.**~~ Fixed with `-fmacro-prefix-map` and Rust's `--remap-path-prefix`. The Android libraries carried `/home/<user>/…` paths. Gate check: `no-build-paths`.
- **`setjmp` goes through JavaScript.** zForth and miniaudio use `setjmp`/`longjmp`, which Emscripten implements by default with JavaScript trampolines (`invoke_…` imports). `-sSUPPORT_LONGJMP=wasm` uses WebAssembly exceptions instead. Not measured.
- ~~**The one large shader carries its Metal half into the web build.**~~ Fixed, and the claim was overstated: the Metal branches were 19 lines of two shared files, not half the shader. Each backend now defines the type aliases itself; the GLSL fragment shader went from 22,664 to 22,305 bytes. Gate check: `no-foreign-shader`.

Together the fixes took the web engine from 2,414,728 to 2,390,632 bytes (718,095 with Brotli, from 724,239). Part of that difference is the Rust standard library: the container builds with Rust 1.85.1, the earlier builds used the host's 1.97.1.

## 7. Order of work

1. **Minimal Jolt registration, on every platform.** 465 KB of the web build for 12 lines. It needs the full test suite and a device run, because today's check was three levels in a browser.
2. **Closure, web-only runtime and `emmalloc` for the web link.** Link flags only. Closure needs the shell's own JavaScript checked against name minification.
3. **Decide `-Os` or `-Oz` by frame rate.** Build both, and measure on the slowest target that runs the web build. Jolt and the renderer can stay at `-O2` if they are what the frame rate depends on, with the rest at `-Oz`.
4. **Audio off and physics off as switches**, then presets per product (mechanism C).
5. **The feature scan and manifest** (mechanism A), starting with the two roots prototyped here and the fatal error for a missing feature.
6. **A size baseline that fails the build when it grows.** One JSON file with today's numbers for the web engine and both Android libraries, and a test like `tests/test_android_size_trim.py` that compares each release build against it. That turns this report into the baseline Will asked for, kept honest by CI.
7. **Module splitting** (mechanism B) for the screensaver bundles, if download size on the web starts to matter more than it does today.

## 8. How to reproduce

Everything ran in containers: the builds in `linux-test` with the pinned Emscripten 6.0.0 and a private Emscripten cache, the browser runs in the [Playwright](https://playwright.dev/) image.

| Script | What it does |
|---|---|
| [`scripts/wasm-size-breakdown.py`](../../scripts/wasm-size-breakdown.py) | attributes a `.wasm`'s code and data to objects, libraries and components |
| [`scripts/wasm-size/run.sh`](../../scripts/wasm-size/run.sh) | runs one of the scripts below in the `linux-test` container, which carries the SDK and the Rust toolchain (the first runs mounted the host's) |
| [`scripts/wasm-size/variant.sh`](../../scripts/wasm-size/variant.sh) | configures and builds one variant, and keeps its three files |
| [`scripts/wasm-size/matrix.sh`](../../scripts/wasm-size/matrix.sh) | the variants of this report, by group |
| [`scripts/wasm-size/measure.py`](../../scripts/wasm-size/measure.py) | raw, gzip and Brotli sizes of every variant |
| [`scripts/wasm-size/analyze.sh`](../../scripts/wasm-size/analyze.sh) | runs the breakdown on a variant linked with `--profiling-funcs` |
| [`scripts/wasm-size/smoke.sh`](../../scripts/wasm-size/smoke.sh) | proves a variant runs: headless Chromium, a frame count, a screenshot |
| [`scripts/wasm-size/profile.sh`](../../scripts/wasm-size/profile.sh) and [`split.sh`](../../scripts/wasm-size/split.sh) | record which functions a level runs, and split the module by it |
| [`scripts/filter-object-factory.py`](../../scripts/filter-object-factory.py) | writes an actor factory for a list of kinds |

The CMake switches behind the variants are all off or unchanged by default: `WF_REL_OPT`, `WF_JOLT_OPT`, `WF_WEB_LINK_OPT`, `WF_WEB_EXTRA_LINK`, `WF_JOLT_MINIMAL_TYPES` and `WF_LEVEL_SET_KINDS`.

**Limits of this measurement.** Speed was not measured for any variant. "Runs" is a start-up and 240 frames of one to three levels under software WebGL, not a play-through and not the test suite. The Jolt topic split is by keyword. Attribution follows symbol names, so inlined code is counted where it landed.

## Sources

- [Emscripten: Optimizing Code](https://emscripten.org/docs/optimizing/Optimizing-Code.html): "-Os and -Oz are similar to -O2, but reduce code size at the expense of performance"; on `--closure 1`: "This can hugely reduce the size of the support JavaScript code, and is highly recommended."
- [Emscripten: Module Splitting](https://emscripten.org/docs/optimizing/Module-Splitting.html) and the [settings reference](https://emscripten.org/docs/tools_reference/settings_reference.html) (`SPLIT_MODULE`: "This is an experimental setting"; `MALLOC`: "you should use emmalloc since it's smaller"; `ENVIRONMENT`: "it can be limited to reduce overall code size").
- [Web Almanac 2025, Page Weight](https://almanac.httparchive.org/en/2025/page-weight). Its prose gives 2,362 KB for the mobile median in one place and its figures give 2,559 KB; the figures are used here.
- [Flutter: Bind to native code](https://docs.flutter.dev/platform-integration/bind-native-code), [Dart: C interop](https://dart.dev/interop/c-interop) and [Dart: WebAssembly compilation](https://dart.dev/web/wasm).
- [Android size trim, iteration 2: results](2026-10-01-android-size-trim-iter-2-results.md) and [Run World Foundry in a browser without native WebAssembly](../howto/wf-game-without-webassembly.md), for the native and JavaScript forms.
