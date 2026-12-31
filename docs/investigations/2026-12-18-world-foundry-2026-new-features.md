<div class="wf-masthead"><img class="wf-logo" src="../../wflogo.png" width="108" alt="World Foundry logo"><span class="wf-wordmark">World Foundry</span></div>

# World Foundry in 2026: every new feature

**Written:** 2026‑12‑18. **Covers:** 2026‑04‑11, the first commit of the year, to 2026‑12‑18.
**Sources:** the 540 plans in [docs/plans](../plans/README.md) (399 of them feature, platform, tooling or infrastructure plans), the level manifests in [wflevels](../../wflevels/), the [porting status](../porting-status.md), and `git log` on `2026-new-level` (4 839 commits this year).

Within each section, rows run from the most important or far-reaching feature to the least, not by date; the order is my judgment of impact on the engine and its apps, and each row keeps the date its plan started. Each row links to its plan. **Status** comes from the plan's own status line, where it has one:
✅ shipped; 🟡 partly done, or done and still being verified; 📝 plan only; ⏸ parked; ✗ retired.
Where a plan has no status line and the feature is in use in the repository, it is marked ✅.

## At a glance

| Area | Headline |
|---|---|
| Engine | Jolt Physics finished, frame-step and mutation APIs, translucency, production mipmapping, 4K on Android, frame rate and display mailboxes, a lifetime-diagnostics layer, 43.7 % of the old source removed |
| Scripting | The debug bridge writes mailboxes, sends input and swaps scripts while a level runs. zForth is the level language, with standard, trig and math words. |
| Platforms | Play in a browser through Emscripten and WebGL 2, on Chromecast with Google TV or on Android phones and tablets. macOS and iOS use Metal. |
| Tools | Rust rewrites of the level tools, a Blender add-on with a round trip, a licensed-asset browser, Blender in a container, apt packages, local CI |
| Editor | `wf-edit`: a level editor several people can work in at once, each on their own computer, seeing each other's changes as they happen; voice and video calls built in; also runs in a web browser |
| Settings | A standard Level Settings form for every level: field types, touch, mouse, hold-to-repeat, Show framerate, Time of day, About sheets |
| Apps | WF Clocks (19 clocks), Aquarium (12 tanks), Advent 24 Buildings, the condo walkthrough, screensavers on Google TV |
| Content | A multi-level menu, the lunar south-pole site, Snowgoons and four filesystem views |

## Engine

<img class="wf-strip" src="2026-12-18-world-foundry-2026-new-features/engine.png" width="2400" alt="Top row: mipmapping off and on in Cloudgate Gompa; see-through Blue Jelly shrimp; a marble finishing the Astra course under Jolt physics; the editor showing the live Snowgoons level with a selected object; the on-device object picker. Bottom row: Snowgoons before and after real key lighting; Advent 24 Buildings with Detail LOD on, where far houses drop their side walls, and off">

| Date | Feature | Status |
|---|---|---|
| 2026‑04‑16 | [Jolt Physics integration finished](../plans/2026-04-16-jolt-physics-finish.md); later [scripted positions synced into Jolt](../plans/2026-09-20-jolt-kinematic-position-sync.md) | ✅ |
| 2026‑12‑03 | [Level of detail by distance](../plans/2026-12-03-advent-building-detail.md): far buildings swap to simpler models, with a Detail LOD setting (Advent 24 Buildings); the [flower LOD plan](../plans/2026-11-22-cuckoo-village-flowers-lod.md) for Cuckoo Village | 🟡 done by the level's own script, which hides and shows models by camera distance; the engine has no LOD of its own yet; flower plan ⏸ |
| 2026‑12‑06 | [Production mipmapping](../plans/2026-12-06-production-mipmapping.md) | ✅ |
| 2026‑05‑18 | [The engine can draw into another program's window](../plans/2026-05-18-engine-external-gl-context.md) and [be run one frame at a time](../plans/2026-05-18-engine-frame-step-api.md), so the editor can show the live game inside itself | ✅ |
| 2026‑05‑19 | [Change a level while it runs](../plans/2026-05-19-engine-mutation-api.md): add, change and remove objects without restarting | ✅ |
| 2026‑10‑16 | [Edit any object's settings while the game runs](../plans/2026-10-16-runtime-object-editing.md), from the description every object type already has; the [general object editor](../plans/2026-10-06-runtime-oas-oad-object-editor.md) | ✅ |
| 2026‑10‑02 | [Translucency](../plans/2026-10-02-condo-translucency.md): material opacity and a compositor | ✅ Linux, Android, macOS Metal and WebGL checked; iOS not run |
| 2026‑06‑03 | [Per-actor scale through the export pipeline](../plans/2026-06-03-smb-export-scale-pipeline-and-mesh-collapse.md), shared unit meshes and a [game-wide mesh directory](../plans/2026-06-03-smb-shared-mesh-dir.md) | ✅ |
| 2026‑04‑15 | [Dead-code removal](../plans/2026-04-15-dead-code-removal.md): 64K to 36K lines in `wfsource/source` | ✅ |
| 2026‑10‑03 | [Frame rate through a system mailbox](../plans/2026-10-03-engine-framerate-system-mailbox.md) and an [FPS counter](../plans/2026-10-03-demo-fps-overlay-chromecast.md) in every demo | ✅ |
| 2026‑05‑09 | [Blender-authored ambient lights](../plans/2026-05-09-blender-authored-ambient-lights-and-friends-in-wf.md); [real key lighting](../plans/2026-09-20-relight-swept-levels.md) for older levels | ✅ |
| 2026‑05‑17 | [Per-actor collision mailboxes](../plans/2026-05-17-per-actor-collision-mailboxes.md) | ✅ |
| 2026‑06‑13 | [Engine-wide backface culling](../plans/2026-06-13-planetarium-dome-view-engine-wide-backface-culling.md) | ✅ |
| 2026‑12‑04 | [Texture CPU copies freed after upload](../plans/2026-12-04-free-texture-cpu-copy.md); [single-room levels keep textures in the permanent page](../plans/2026-12-04-single-room-levels-use-perm-vram.md) | ✅ |
| 2026‑12‑05 | [Device performance tier](../plans/2026-12-05-device-performance-tier-and-smoke-default.md), with smoke on by default only where the device can afford it | ✅ |
| 2026‑11‑13 | [Object, allocation and resource lifetime diagnostics](../plans/2026-11-13-engine-lifetime-diagnostics.md) | ✅ |
| 2026‑04‑18 | [Audio assets come from `.iff`](../plans/2026-04-18-audio-assets-from-iff.md), not loose files; [sound effects without Lua](../plans/2026-10-01-sfx-without-lua.md), a per-level sound bank; a [reproducible soundfont](../plans/2026-10-01-soundfont-subset.md) | ✅ |
| 2026‑06‑13 | [`spawn-template`](../plans/2026-06-13-spawn-template-forth-primitive.md) and [`read-actor-mailbox`](../plans/2026-06-13-add-read-actor-mailbox-to-the-scripting-engines.md) for scripts | ✅ |
| 2026‑11‑22 | [Display mailboxes](../plans/2026-11-22-display-mailboxes.md): the screen's shape for level scripts | ✅ |
| 2026‑10‑30 | [Modern level memory settings](../plans/2026-10-30-level-memory-settings-modernization.md) | ✅ |
| 2026‑10‑17 | [Atkinson Hyperlegible Next](../plans/2026-10-17-settings-editor-font.md) as the UI font everywhere | ✅ |
| 2026‑05‑31 | [The existing HUD scales with the window](../plans/2026-05-31-hud-scale-with-window.md), and [one place to ask the window's size](../plans/2026-05-31-display-getsurfacesize-refactor.md) | 🟡 the HUD is not yet a general feature levels can build on |
| 2026‑04‑16 | [Engine directory reorganised](../plans/2026-04-16-engine-directory-reorganization.md) into a top-level `engine/` | ✅ |
| 2026‑11‑01 | [Face normals for deformers](../plans/2026-11-01-deformer-face-normals.md) | ✅ |
| 2026‑10‑06 | [Runtime colour picker](../plans/2026-10-06-runtime-colour-picker.md) | ✅ |
| 2026‑05‑30 | [VRAM size overrides on the command line](../plans/2026-05-30-runtime-vram-cli-overrides.md) | ✅ |
| 2026‑05‑17 | [Memory-overrun detection in debug builds](../plans/2026-05-17-engine-caps-lmalloc-debug-canary.md), [`--debug-print-actors`](../plans/2026-05-17-debug-print-actors-flag-for-wf-game.md) | ✅ |
| 2026‑12‑12 | [Material animation mailboxes](../plans/2026-12-12-material-animation-mailboxes.md) (animated texture coordinates) | 📝 request, waiting for a decision |

## Scripting

<img class="wf-strip" src="2026-12-18-world-foundry-2026-new-features/scripting.png" width="2400" alt="The swarming poster and its Forth data flow, mailboxes and frame budget, and the schooling tank it drives">

| Date | Feature | Status |
|---|---|---|
| 2026‑05‑03 | [Debug bridge](../plans/2026-05-03-debug-bridge-gap-features.md): mailbox writes, input injection, script hot-swap | ✅ |
| 2026‑04‑14 | [Forth as a scripting engine](../plans/2026-04-14-forth-scripting-engine.md): zForth by default, five other Forths as options | ✅ zForth is the level language |
| 2026‑11‑21 | [Trig words](../plans/2026-11-21-forth-trig-words.md) and [exponentials, logarithms and rounding](../plans/2026-11-26-forth-math-words.md) on the hardware FPU | ✅ |
| 2026‑05‑17 | [Standard Forth words, tiers 1 and 2](../plans/2026-05-17-add-tier-1-2-standard-forth-words-to-the-wf-zforth.md) | ✅ |
| 2026‑04‑16 | [Each script says which language it is in](../plans/2026-04-16-script-language-oad-field.md), as a field of its object, instead of the engine guessing | ✅ |
| 2026‑04‑13 to 04-16 | [Lua 5.4](../plans/2026-04-13-lua-interpreter-spike.md), [Fennel](../plans/2026-04-14-fennel-on-lua.md), [Wren](../plans/2026-04-14-wren-scripting-engine.md), [QuickJS and JerryScript](../plans/2026-04-14-pluggable-scripting-engine.md), [wasm3](../plans/2026-04-14-wasm3-scripting-engine.md) then [WAMR](../plans/2026-04-14-wamr-dev-aot-ship.md) | ✅ landed as compile-time options; new levels use zForth only; wasm3 ✗ replaced |
| 2026‑05‑22 | [neural-forth](../plans/2026-05-22-neural-forth.md): fuzzy logic and neural networks for game AI | 🟡 core and tests shipped, in-game use deferred |
| 2026‑05‑10 | [Lua remote step debugger](../plans/2026-05-10-lua-default-on-linux-debug.md) | ✅ |
| 2026‑05‑30 | [PILOT](../plans/2026-05-30-pilot-for-world-foundry-in-engine-object-script-la.md) as an object-script language | see plan |
| 2026‑05‑03 | [A step-through script debugger usable from ordinary code editors](../plans/2026-05-03-script-debugger-dap.md) | 📝 deferred |

## Platforms

<img class="wf-strip" src="2026-12-18-world-foundry-2026-new-features/platforms.png" width="2400" alt="Google TV, Web, Android, macOS, iOS, Linux, Steam (integration pending) and Jolt Physics">

| Date | Feature | Status |
|---|---|---|
| 2026‑04‑23 | [Chromecast with Google TV](../plans/2026-04-23-chromecast-google-tv-port.md): the remote's [OK is button A](../plans/2026-10-01-chromecast-ok-button.md); the release APK holds 60 fps on a Chromecast HD | ✅ |
| 2026‑06‑11 | [Web port](../plans/2026-06-11-web-canvas-port.md) through Emscripten and WebGL 2 | ✅ [Play in a browser](https://worldfoundry.org/v2/play/) |
| 2026‑04‑16 | [Android port](../plans/2026-04-16-android-port.md): arm64 APK, GLES 3, touch and gamepad; [HAL lifecycle](../plans/2026-04-17-android-phase-2.md), [size trims](../plans/2026-04-18-android-size-trim-iter-2.md), [adaptive icons](../plans/2026-04-18-android-launcher-polish.md) | ✅ |
| 2026‑10‑17 | [Screensavers (Dreams) on Google TV](../plans/2026-10-17-aquarium-screensaver.md), [landscape by default](../plans/2026-10-24-screensaver-landscape-orientation.md), a [shared 3D Clocks app](../plans/2026-11-21-screensaver-app-and-remediation.md), [random rotation](../plans/2026-12-03-random-screensaver-rotation.md) and a ["use for screensaver" chooser](../plans/2026-11-27-screensaver-chooser.md) | ✅ |
| 2026‑05‑26 | [macOS runtime](../plans/2026-05-26-macos-port-runtime-bringup.md) and the [Metal renderer](../plans/2026-09-20-macos-metal-renderer.md), pixel-matching Linux; [clean quit paths](../plans/2026-09-21-macos-close-paths.md) | 🟡 no real Mac yet |
| 2026‑04‑21 | [iOS through Codemagic](../plans/2026-04-21-ios-port-codemagic.md); [iOS CI revived](../plans/2026-09-30-ios-ci-revival.md) on iPhone and iPad simulators | 🟡 simulators only |
| 2026‑10‑29 | [Touch settings on phones and tablets](../plans/2026-10-29-touch-settings-phone-tablet.md), [touch controls over story cards](../plans/2026-11-01-touch-controls-over-cards.md), an [on-screen controller](../plans/2026-11-22-aquarium-clocks-touch-controls.md) | ✅ |
| 2026‑10‑01 | [One Android app per game](../plans/2026-10-01-split-cd-iff-one-app-per-game.md), [new launcher icons and TV banners](../plans/2026-10-01-android-icons.md), a [World Foundry badge](../plans/2026-10-02-android-wflogo-badge.md), a [window icon](../plans/2026-09-21-world-foundry-window-icon.md) | ✅ |
| 2026‑11‑25 | [4K rendering on Android](../plans/2026-11-25-android-4k-rendering.md) with [verified fallback](../plans/2026-11-25-android-4k-verification-and-fallback.md) | 🟡 verification open |
| 2026‑11‑26 | [32-bit ARMv8 build](../plans/2026-11-26-armv8-32bit-build.md) for the Chromecasts; a [route to run native tests on devices](../plans/2026-11-26-device-native-test-route.md) | ✅ |
| 2026‑04‑17 | [Steam release](../plans/2026-04-17-steam.md) | 🟡 Steamworks not integrated |

## Level settings (the standard form)

<img class="wf-strip" src="2026-12-18-world-foundry-2026-new-features/settings.png" width="2400" alt="TV field controls, the Clock Time page, Blue Shrimp Display settings, the Cloudgate Gompa About page and phone field controls">

| Date | Feature | Status |
|---|---|---|
| 2026‑12‑15 | [Shared settings pages](../level-building.md#standard-level-settings) put Show framerate and Mipmapping under [Display](../plans/2026-12-15-aquarium-about/display-sheets.png). About shows the level name, version and artwork. [All 19 clocks](2026-12-14-clocks-common-settings.md) also include camera movement and a time-of-day preview. | ✅ |
| 2026‑11‑01 | [Field presentations](../plans/2026-11-01-field-presentations.md): a distinct control for every field type | ✅ |
| 2026‑10‑16 | [Per-object settings](../plans/2026-10-16-runtime-object-editing.md) share a type definition and store values per actor. The [RP02 catalog proposal](../plans/2026-10-11-rp02-property-catalog.md) was superseded. | ✅ |
| 2026‑12‑15 | [Time of day on every Clocks level](../plans/2026-12-15-clocks-time-of-day-all-levels.md) | ✅ |
| 2026‑11‑22 | [Global level settings](../plans/2026-11-22-global-level-settings.md): Show framerate in every level | ✅ |
| 2026‑12‑12 | About sheets: [Cloudgate Gompa](../plans/2026-12-12-gompa-about-sheet.md), [every Aquarium tank](../plans/2026-12-15-aquarium-about.md), [full-screen artwork](../plans/2026-12-15-about-artwork-viewer.md) | ✅ |
| 2026‑12‑03 | [Hold to repeat](../plans/2026-12-03-form-hold-to-repeat.md), [slider steps up and down](../plans/2026-12-03-slider-up-down-steps.md) | ✅ |
| 2026‑11‑24 | [Backspace and mouse on PC](../plans/2026-11-24-pc-level-settings-mouse-and-back.md) | ✅ |
| 2026‑12‑14 | [Measured loading progress](../plans/2026-12-14-clocks-measured-loading-progress.md) for Clocks | ✅ |
| 2026‑11‑21 | [Menu key latch](../plans/2026-11-21-menu-key-latch.md): a short press is never lost | ✅ |
| 2026‑11‑27 | [Settings that persist across launches](../plans/2026-11-27-persist-level-settings.md) | 📝 draft |

## Tools and pipeline

<img class="wf-strip" src="2026-12-18-world-foundry-2026-new-features/tools.png" width="2400" alt="Cloudgate Gompa’s PERM texture map flanks the baseline level, teapot detail levels, licensed-asset browser and a nested IFF diagram of the monastery level">

| Date | Feature | Status |
|---|---|---|
| 2026‑04‑16 | [Blender ↔ level round trip](../plans/2026-04-16-blender-level-roundtrip.md) | ✅ |
| 2026‑04‑15 | [`iffcomp` rewritten in Rust](../plans/2026-04-15-iffcomp-rs-rewrite.md) (after a [Go attempt](../plans/2026-04-11-iffcomp-go-rewrite.md)); `levcomp-rs`, `textile-rs`, [`levtree-rs`](../plans/2026-05-20-iff-lev-ydoc-translator.md) | ✅ |
| 2026‑04‑28 | [Blender add-on packaging and manual](../plans/2026-04-28-blender-addon-packaging.md), [split into two add-ons](../plans/2026-04-29-addon-split.md), a [Run in Engine operator](../plans/2026-04-29-blender-run-operator.md) | ✅ |
| 2026‑10‑16 | [Blender in a container](../plans/2026-10-16-blender-in-container.md) | ✅ |
| 2026‑10‑05 | [The World Foundry baseline level](../plans/2026-10-05-world-foundry-baseline.md), the start point for new levels; [a ladder of Utah teapots](../plans/2026-10-31-baseline-utah-teapots.md) | ✅ |
| 2026‑11‑14 | [One desktop build](../plans/2026-11-14-single-desktop-build.md) through CMake; [local CI](../plans/2026-11-14-local-ci.md) on this PC; [GitHub Actions retired](../plans/2026-11-27-retire-github-actions.md) | ✅ |
| 2026‑05‑17 | [apt.worldfoundry.org](../plans/2026-05-17-apt-worldfoundry-org-bootstrap.md): the add-on and tools as Debian packages | ✅ |
| 2026‑04‑28 | [Licensed-asset browser](../plans/2026-04-28-blender-asset-browser-plugin.md), a [pure-Python provider](../plans/2026-04-28-wf-asset-provider-pure-python.md), the [Godot Asset Library](../plans/2026-05-28-godot-asset-library-provider.md) | ✅ |
| 2026‑05‑01 | [Frame capture to MPEG-4 video](../plans/2026-05-01-frame-capture.md) | ✅ |
| 2026‑05‑21 | [Test matrix across Blender versions](../plans/2026-05-21-blender-version-test-matrix.md); [the editor's list of object fields generated from the object descriptions](../plans/2026-05-21-oad-kpropmap-codegen.md), not kept by hand | ✅ |
| 2026‑05‑01 | [Level recreation workflow](../plans/2026-05-02-level-recreation-workflow.md) | ✅ |
| 2026‑12‑03 | [Incremental screensaver builds](../plans/2026-12-03-screensaver-incremental-builds.md) | ✅ |
| 2026‑05‑12 | [Codemagic budget monitor](../plans/2026-05-12-codemagic-budget-monitor.md) | ✅ |
| 2026‑05‑16 | [levcomp warns on actors outside the room](../plans/2026-05-16-levcomp-actor-outside-bbox-warning.md) | ✅ |

## The collaborative editor, `wf-edit`

<img class="wf-strip" src="2026-12-18-world-foundry-2026-new-features/wf-edit.png" width="2400" alt="Collaborators, the docked editor, the transform gizmo and two live WebRTC test-pattern video tiles in the browser">

| Date | Feature | Status |
|---|---|---|
| 2026‑05‑21 | [Several people editing the same level at once](../plans/2026-05-21-realtime-coediting.md); [see what the others have selected and where each one is looking](../plans/2026-05-31-shared-cursors-b2-viewport-rings-frustums.md) | ✅ |
| 2026‑05‑18 | The shared level document: [a library that merges everyone's edits without conflicts](../plans/2026-05-18-yrs-c-abi-binding.md), [made safe to use from the engine's code](../plans/2026-05-19-wfcrdt-cpp-raii-wrapper.md), and [every change to the document shown at once in the running level](../plans/2026-05-20-crdt-engine-bridge.md), [however deep in the level it is](../plans/2026-05-25-observe-deep-bridge.md) | ✅ |
| 2026‑05‑20 | [The editor window](../plans/2026-05-20-editor-app-shell.md), with the live game in the middle, [property panel](../plans/2026-05-20-editor-property-panel.md) with [sections](../plans/2026-05-22-property-panel-displayname-sections.md) and [collapsible sheets](../plans/2026-05-31-collapsible-property-sheets.md) | ✅ |
| 2026‑06‑12 | [`wf-edit` in the browser](../plans/2026-06-12-wf-edit-in-the-browser.md), with [voice and video](../plans/2026-06-13-web-editor-audio-video.md) ([live test streams](../plans/screenshots/2026-06-13-web-av-video-overlay.png)) | ✅ |
| 2026‑05‑21 | [Save round trip](../plans/2026-05-21-editor-save-roundtrip.md), [lossless schema](../plans/2026-05-21-lossless-doc-schema.md), [add and delete actors](../plans/2026-05-22-add-actor.md), [grouped outliner](../plans/2026-05-31-outliner-prefix-grouping.md) | ✅ |
| 2026‑05‑21 | [Voice and video calls](../plans/2026-05-21-voice-video-collab.md), [over the Internet, not only at home](../plans/2026-05-26-internet-voice-video-webrtc.md), [through strict home and office networks](../plans/2026-05-27-webrtc-phase3-turn-generic-client.md), ["share a link" tunnels](../plans/2026-05-27-webrtc-phase4-quick-tunnel-reachability.md), [named tunnels](../plans/2026-05-30-quick-tunnel-named-tunnel.md), [video that recovers quickly after a glitch](../plans/2026-06-13-rtcp-pli-keyframe-request.md) | ✅ |
| 2026‑04‑29 | [Live editor bridge](../plans/2026-04-29-live-editor-bridge.md): play in editor, scene debugger, remote device debugging | ✅ |
| 2026‑05‑22 | [Translate and rotate gizmo](../plans/2026-05-22-viewport-gizmo.md); [native undo and redo](../plans/2026-05-22-yrs-upgrade-and-native-undo.md) | ✅ |
| 2026‑05‑25 | [Level picker](../plans/2026-05-25-wf-edit-cdiff-level-picker.md), [binary `.iff` loading](../plans/2026-05-25-wf-edit-load-binary-iff.md), [Markdown chat](../plans/2026-05-25-wf-edit-chat-sidebar-markdown.md) and [notes](../plans/2026-05-26-wf-edit-notes-markdown.md) | ✅ |
| 2026‑07‑05 | [glTF import and export](../plans/2026-07-05-gltf-import-export.md); a [virtual tabletop](../plans/2026-07-07-vtt-wedge.md) | 📝 plan only |

## Apps

### WF Clocks: 19 clocks that tell the real time

[Tide Harbour](../plans/2026-11-21-tide-harbour-clock.md) started the bundle on 2026‑11‑21; the roster is in [clocks-menu.manifest](../../wflevels/clocks-menu.manifest).

| Screenshot | Clock | Plan |
|---|---|---|
| <img src="../diagnostics/tide-scenery-fidelity-2026-12-15/day-1080p.png" width="280" alt="Tide Harbour"> | Tide Harbour, with [Loy Krathong](../plans/2026-11-24-tide-harbour-loy-krathong.md), [panel numerals](../plans/2026-11-24-tide-panel-numeral-design.md) and [scenery up to the concept art](../plans/2026-12-15-tide-harbour-scenery-fidelity.md) | [plan](../plans/2026-11-21-tide-harbour-clock.md) |
| <img src="../diagnostics/clocks-checklist-2026-12-13/clock-boundaries-pc/cuckoo_village-120000.png" width="280" alt="Cuckoo Village"> | Cuckoo Village: a glockenspiel clock, with [models](../plans/2026-11-21-cuckoo-village-models.md), [candle flicker](../plans/2026-11-22-cuckoo-village-candle-flicker.md), [flowers](../plans/2026-11-22-cuckoo-village-flowers.md), [Alpine hills](../plans/2026-11-24-german-cuckoo-village-alpine-hills.md), [day and night](../plans/2026-11-24-german-cuckoo-village-day-night.md) | [plan](../plans/2026-11-21-cuckoo-village.md) |
| <img src="../plans/2026-12-15-gompa-village-climb/engine/still.png" width="280" alt="Cloudgate Gompa"> | Cloudgate Gompa: a monastery above the clouds; [layout 3, the village is the climb](../plans/2026-12-15-gompa-village-climb.md), [yaks that walk](../plans/2026-12-15-yak-walk-on-the-climb.md), [a loading screen](../plans/2026-12-06-gompa-loading-screen.md) | [plan](../plans/2026-12-02-himalayan-monastery-cuckoo-village.md) 🟡 layout 3 in verification |
| <img src="../diagnostics/yule-pc-review-2026-12-14/18-00-00-stillrevised.png" width="280" alt="Yule Lads' Cove"> | Yule Lads' Cove: an Icelandic village, its river round the houses | [plan](../plans/2026-12-02-icelandic-cuckoo-village.md) 🟡 in verification |
| <img src="../diagnostics/clocks-checklist-2026-12-13/clock-boundaries-pc/dutch_cuckoo_village-120000.png" width="280" alt="Dutch Cuckoo Village (Tulpenkade)"> | Dutch Cuckoo Village (Tulpenkade), with the [De Dampkring coffeeshop](../plans/2026-12-04-dutch-village-coffeeshop.md) and the [Vleminckx fry shop](../plans/2026-12-04-dutch-village-coffeeshop.md#vleminckx-as-it-is-today-and-its-menus-2026-12-06) | [plan](../plans/2026-11-24-dutch-cuckoo-village.md) |
| <img src="../diagnostics/clocks-checklist-2026-12-13/clock-boundaries-pc/lantern_bridge-120000.png" width="280" alt="Lantern Bridge"> | Lantern Bridge: a Chinese water town | [plan](../plans/2026-12-02-chinese-water-town-cuckoo-village.md) |
| <img src="../diagnostics/clocks-checklist-2026-12-13/clock-boundaries-pc/minute_machine-120000.png" width="280" alt="Minute Machine"> | Minute Machine: a sixty-second chain reaction | [plan](../plans/2026-11-21-sixty-second-chain-reaction.md) |
| <img src="../diagnostics/clocks-checklist-2026-12-13/clock-boundaries-pc/triple_axis_tourbillon-120000.png" width="280" alt="Triple-axis Tourbillon"> | Triple-axis Tourbillon | [plan](../plans/2026-11-24-triple-axis-tourbillon.md) |
| <img src="../diagnostics/clocks-checklist-2026-12-13/clock-boundaries-pc/lighthouse-120000.png" width="280" alt="Lighthouse"> | Lighthouse, with [moving water](../plans/2026-11-24-lighthouse-water-motion.md) | [plan](../plans/2026-11-24-lighthouse.md) |
| <img src="../diagnostics/clocks-checklist-2026-12-13/clock-boundaries-pc/train_loops-120000.png" width="280" alt="Train Loops"> | Train Loops | [plan](../plans/2026-11-23-train-loops.md) |
| <img src="../diagnostics/clocks-checklist-2026-12-13/clock-boundaries-pc/globe_sun_ring-120000.png" width="280" alt="Globe in a 24-hour Sun Ring"> | Globe in a 24-hour Sun Ring | [plan](../plans/2026-11-23-globe-sun-ring.md) |
| <img src="../diagnostics/clocks-checklist-2026-12-13/clock-boundaries-pc/lava_lamp-120000.png" width="280" alt="Lava lamp"> | Lava lamp, [with the time in its base](../plans/2026-11-26-lava-lamp.md) | [plan](../plans/2026-11-24-lava-lamp-digits.md) |
| <img src="../diagnostics/clocks-checklist-2026-12-13/clock-boundaries-pc/bamboo_tipper_pond-120000.png" width="280" alt="Bamboo Tipper and Pond"> | Bamboo Tipper and Pond | [plan](../plans/2026-11-24-bamboo-tipper-pond.md) |
| <img src="../diagnostics/clocks-checklist-2026-12-13/clock-boundaries-pc/metronome_forest-120000.png" width="280" alt="Metronome Forest"> | Metronome Forest | [plan](../plans/2026-11-24-metronome-forest.md) |
| <img src="../diagnostics/clocks-checklist-2026-12-13/clock-boundaries-pc/moon_lantern-120000.png" width="280" alt="Moon Lantern"> | Moon Lantern | [plan](../plans/2026-11-24-moon-lantern.md) |
| <img src="../diagnostics/clocks-checklist-2026-12-13/clock-boundaries-pc/hour_tree-120000.png" width="280" alt="Hour Tree"> | Hour Tree | [plan](../plans/2026-11-23-hour-tree.md) |
| <img src="../diagnostics/clocks-checklist-2026-12-13/clock-boundaries-pc/anamorphic_shards-120000.png" width="280" alt="Anamorphic Shards"> | Anamorphic Shards | [plan](../plans/2026-11-23-anamorphic-shards-clock.md) |
| <img src="../diagnostics/clocks-checklist-2026-12-13/clock-boundaries-pc/mirror_haze-120000.png" width="280" alt="Mirror and Haze"> | Mirror and Haze | [plan](../plans/2026-11-24-mirror-haze.md) |
| <img src="../diagnostics/clocks-checklist-2026-12-13/clock-boundaries-pc/corolla_gauge-120000.png" width="280" alt="The Corolla Gauge"> | The Corolla Gauge | [plan](../plans/2026-11-24-corolla-gauge.md) |

Not in the bundle: [Versailles topiary clock](../plans/2026-11-24-versailles-topiary-clock.md) (see plan), [Marigold Plaza](../plans/2026-12-12-mexican-cuckoo-village.md) (open), [Moon Colony](../plans/2026-12-01-moon-colony-cuckoo-village.md) ⏸ and [Yukemuri Onsen](../plans/2026-12-02-japanese-onsen-cuckoo-village.md) ⏸.

### Aquarium: 12 tanks

The [Aquarium menu](../../wflevels/aquarium-menu.manifest) lists these 12 tanks.

| Screenshot | Tank | Plan |
|---|---|---|
| <img src="../diagnostics/2026-12-06-aquarium-first-level/clownfish-profile/screenshot.png" width="280" alt="Clownfish & Sea Anemone"> | Clownfish & Sea Anemone | [plan](../plans/2026-09-30-aquarium-level.md) |
| <img src="../diagnostics/2026-12-06-blue-shrimp-level/baseline/screenshot.png" width="280" alt="Blue Shrimp"> | Blue Shrimp | [plan](../plans/2026-10-02-aquarium-levels-blue-shrimp.md) |
| <span style="display:block;width:280px;max-width:100%;aspect-ratio:16/9;overflow:hidden"><img src="../plans/2026-10-02-betta-poster-and-flowing-fins/engine/upgraded.png" width="280" alt="Calm Betta" style="display:block;width:100%;height:100%;margin:0;object-fit:cover;transform:scale(1.65)"></span> | Calm Betta | [plan](../plans/2026-10-02-betta-poster-and-flowing-fins.md) |
| <img src="../diagnostics/2026-12-07-jellyfish-level/baseline/screenshot.png" width="280" alt="Jellyfish"> | Jellyfish | [plan](../plans/2026-10-02-aquarium-three-more-tanks.md) |
| <span style="display:block;width:280px;max-width:100%;aspect-ratio:16/9;overflow:hidden"><img src="../plans/2026-10-05-lionfish-realism/runtime/chromecast2-final.png" width="280" alt="Lionfish" style="display:block;width:100%;height:100%;margin:0;object-fit:cover;transform:scale(2.6)"></span> | Lionfish | [plan](../plans/2026-10-05-lionfish-realism.md) |
| <span style="display:block;width:280px;max-width:100%;aspect-ratio:16/9;overflow:hidden"><img src="../plans/2026-10-03-aquarium-dense-planted-tank/engine/plants/rest-after-crawl.png" width="280" alt="Planted Tank" style="display:block;width:100%;height:100%;margin:0;object-fit:cover;transform:scale(1)"></span> | Planted Tank | [plan](../plans/2026-10-02-aquarium-three-more-tanks.md) |
| <img src="../diagnostics/2026-12-07-arowana-level/one-slot-device-fixed/screenshot.png" width="280" alt="Asian Arowana"> | Asian Arowana | [plan](../plans/2026-10-02-asian-arowana.md) |
| <img src="../diagnostics/2026-12-07-tiger-barbs-level/device-fixed/screenshot.png" width="280" alt="Tiger Barbs"> | Tiger Barbs | [plan](../plans/2026-10-02-aquarium-tiger-barbs.md) |
| <img src="../diagnostics/2026-12-07-thai-reef-level/device/screenshot.png" width="280" alt="Gulf of Thailand Reef"> | Gulf of Thailand Reef | [plan](../plans/2026-11-02-gulf-of-thailand-reef-tank.md) |
| <img src="../diagnostics/2026-12-07-thai-reef-anime-level/device/screenshot.png" width="280" alt="Gulf of Thailand Reef - Anime"> | Gulf of Thailand Reef - Anime | [plan](../plans/2026-11-08-reef-tanks-finish.md) |
| <img src="../diagnostics/2026-12-07-sea-stars-level/device-retry/screenshot.png" width="280" alt="Sea Stars"> | Sea Stars | [plan](../plans/2026-11-10-starfish-tank.md) |
| <img src="../diagnostics/aquarium-discus-2026-11-22/macos-discus-0.png" width="280" alt="Discus"> | Discus | [plan](../plans/2026-11-22-discus-tank.md) |

#### Aquarium features

| Date | Feature |
|---|---|
| 2026‑09‑30 | [The first tank](../plans/2026-09-30-aquarium-level.md), [its own Chromecast app](../plans/2026-09-30-aquarium-chromecast.md), [on every platform](../plans/2026-09-30-aquarium-platforms.md); [clownfish idle animation](../plans/2026-09-30-clownfish-idle-animation.md) |
| 2026‑10‑17 | [Screensaver](../plans/2026-10-17-aquarium-screensaver.md) with [live players and tray settings](../plans/2026-10-18-aquarium-screensaver-player-and-tray-settings.md); [one Aquarium app](../plans/2026-11-21-one-aquarium-app.md) and [one APK](../plans/2026-11-22-one-aquarium-apk.md) |
| 2026‑10‑02 | Tanks: [Blue Shrimp](../plans/2026-10-02-aquarium-levels-blue-shrimp.md) and [its varieties](../plans/2026-10-03-aquarium-blue-shrimp-varieties.md), [Betta, Jellyfish, Lionfish, Planted Tank](../plans/2026-10-02-aquarium-three-more-tanks.md), [Tiger Barbs](../plans/2026-10-02-aquarium-tiger-barbs.md), [Asian Arowana](../plans/2026-10-02-asian-arowana.md), [Gulf of Thailand Reef](../plans/2026-11-02-gulf-of-thailand-reef-tank.md) ([finished](../plans/2026-11-08-reef-tanks-finish.md)), [Sea Stars](../plans/2026-11-10-starfish-tank.md), [Discus](../plans/2026-11-22-discus-tank.md) with a [palette selector](../plans/2026-11-23-discus-palette-selector.md) |
| 2026‑10‑01 | [Schooling](../plans/2026-10-01-aquarium-schooling.md), [startled by a dart](../plans/2026-10-02-school-dart-startle.md); [movement and controls for all players](../plans/2026-10-02-aquarium-movement-and-controls.md) |
| 2026‑10‑02 | Realism: [flowing betta fins](../plans/2026-10-02-betta-poster-and-flowing-fins.md), [lionfish](../plans/2026-10-05-lionfish-realism.md) and [their feeding](../plans/2026-10-02-lionfish-goldfish-feeding.md), [sea anemone](../plans/2026-10-05-sea-anemone-realism.md), [sea urchin](../plans/2026-10-05-sea-urchin-realism.md), [plant clumps](../plans/2026-10-03-aquatic-plant-clumps-and-poster.md), a [rainbow goby](../plans/2026-10-06-freshwater-rainbow-goby.md), [seahorses](../plans/2026-10-16-saltwater-seahorses.md) |
| 2026‑12‑11 | [Settings for every tank](../plans/2026-12-11-aquarium-tank-settings.md), [About and mipmapping](../plans/2026-12-15-aquarium-about.md), [a concept-art title screen for every tank](../plans/2026-12-17-aquarium-title-concept-art.md) |

A3 research posters went with several tanks: [moon jellies](../plans/2026-10-02-jellyfish-biomechanics-poster.md), [swarming](../plans/2026-10-01-swarming-poster.md), [sea stars](../plans/2026-11-20-sea-stars-poster.md).

### Advent 24 Buildings

<img class="wf-strip" src="2026-12-18-world-foundry-2026-new-features/advent.png" width="2400" alt="Advent 24 Buildings on a Pixel, at 18:00, a chimney at night, and a modelled house">

A 3D Advent calendar of 24 buildings ([plan](../plans/2026-12-01-advent-24-buildings.md)), with [camera motion and an Inspect houses mode](../plans/2026-12-03-advent-camera.md), [a forest, flickering candles and Time of day](../plans/2026-12-04-advent-candles-and-time-of-day.md), [stars and a moon](../plans/2026-12-13-advent-night-sky.md) and [modelled detail](../plans/2026-12-03-advent-building-detail.md) (🟡 in verification).

### Condo walkthrough

<img class="wf-strip" src="2026-12-18-world-foundry-2026-new-features/condo.png" width="2400" alt="The condo walkthrough from above, a pull-back view, wall shading, and the master-bedroom window">

A [walkthrough of two condo units](../plans/2026-09-19-condo-639-640-level.md) with a [guided tour video](../plans/2026-09-19-condo-639-tour-video.md), [the real sun position](../plans/2026-09-20-condo-sun-solar-position.md), [the site's sky and surroundings](../plans/2026-09-19-condo-site-surroundings.md), [walkthrough camera controls](../plans/2026-09-25-condo-camera-controls.md), [teleport between units](../plans/2026-09-25-condo-unit-teleport.md), and [on the Chromecast](../plans/2026-10-01-condo-chromecast.md). A [balcony window assembly](../plans/2026-11-29-balcony-window-world-foundry-level.md) became a level object.

## Games and other levels

<img class="wf-strip" src="2026-12-18-world-foundry-2026-new-features/games.png" width="2400" alt="WF Aquarium tank selector, lunar launch, Snowgoons backyard, filesystem browser and treemap">

| Date | Feature | Status |
|---|---|---|
| 2026‑10‑01 | [A level menu for multi-level bundles](../plans/2026-10-01-level-menu-selector.md) | ✅ |
| 2026‑05‑30 | A [walkable lunar south-pole site](../plans/2026-05-30-moon-surface-tier2.md) with a [lander](../plans/2026-05-31-moon-artemis-lander.md), [launch sequence](../plans/2026-06-02-moon-lander-launch-sequence.md), [vehicles](../plans/2026-06-03-moon-ground-clamping-extra-cruisers-entry-exit.md) and a [minimap](../plans/2026-05-31-position-display-hud-overlay-on-the-moon-level-tex.md) | ✅; [chunk streaming](../plans/2026-06-04-moon-overhead-map-and-chunk-texture-streaming.md) 🟡 phase 1 of 5 |
| 2026‑11‑13 | Snowgoons: a [one-acre backyard](../plans/2026-11-13-snowgoons-one-acre-arena.md) and a [rigged snowgoon](../plans/2026-11-14-snowgoon-character.md) | ✅ |
| 2026‑06‑12 | Filesystem viewers: [FSN-style browser](../plans/2026-06-12-filesys-browser-level.md), [sunburst](../plans/2026-06-13-filesystem-viz-on-a-flat-table-forth-policy-core-f.md), [treemap](../plans/2026-06-13-kdirstat-treemap-view.md), [planetarium dome](../plans/2026-06-13-planetarium-dome-view.md) | ✅ |

## Notes on this report

- It lists features, not fixes or investigations: the 141 plans the index files as Fix, Investigation or Docs are left out.
- Every plan has one of the index's seven categories. Until 2026‑12‑18, 13 hand-written rows had drifted to labels outside that list (Proposal, Engine, Infrastructure, Build) or had none; they are corrected, and [check-plan-index.sh](https://github.com/wbniv/python-tui-lib/blob/main/scripts/check-plan-index.sh), run after every commit, now reports any row whose category is not one of the declared seven.
- "See plan" means the plan has no status line, and I did not check the code to decide whether it shipped.
- The pictures come from the plans, test captures and the monastery level’s packed `Perm.tga`. The platform symbols follow [Indri’s device icons](https://indri.studio/) using [Google Material Symbols](https://github.com/google/material-design-icons) under [Apache 2.0](https://www.apache.org/licenses/LICENSE-2.0). The [Jolt Physics logo](https://github.com/jrouwe/JoltPhysics/blob/master/Docs/LogoDark.png) comes from the project’s repository. The page uses [World Foundry’s stylesheet](../../scripts/wf-brand-html.py) and [brand kit](../brand/README.md).
- Duplicate plans for the same feature (for example two Chromecast port plans) are linked once.
