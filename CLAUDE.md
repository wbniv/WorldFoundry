# WorldFoundry-wbniv

> Project-specific conventions. Shared conventions cascade from `~/SRC/CLAUDE.md`.

## Stack

| Layer | Technology |
|-------|-----------|
| Engine | C++17 / CMake |
| Scripting | Forth (zForth) — `WF_FORTH_ENGINE=zforth` |
| Tools | Rust (iffcomp-rs, levcomp-rs, textile-rs) |
| Physics | Jolt |
| Graphics | OpenGL (Linux/Android), Metal (iOS) |
| Blender addon | Python (`wftools/wf_blender/`) |
| CI/CD | Codemagic (iOS); local CI (`scripts/local-ci.sh`, `wf-local-ci.timer`). No GitHub Actions (retired 2026‑11‑27) |
| Build | Taskfile + CMake |

## Key Commands

```
task build               # CMake build (Linux)
task build-cmake-android # Android NDK build (android-build container)
task build-apk           # Android APKs, one per game (android-build container; every APK task goes through scripts/android-gradle.sh)
scripts/android-gradle.sh :app:assembleQbertRelease  # any other Gradle task; never ./gradlew on the host: the release gate fails that APK
task build-wf-edit       # native collaborative editor (ASan; build-editor/)
task build-wf-edit-fast  # native editor, no ASan (build-editor-fast/) — for collab/RAM
task build-web           # engine → WASM/WebGL2 (build-web/), built in the linux-test container; fails if a release-gate check fails
task release-gate        # web engine + both Android libraries through every release check (scripts/release-gate.py); APK paths after --
task build-web-edit      # editor → WASM/WebGL2 (build-web-edit/), built in the linux-test container; check with scripts/web-edit/smoke.sh
task serve-web-edit      # serve the web editor at http://localhost:8081/wf-edit.html
task md -- <file>        # render Markdown
```

## Conventions

- Scripting language in level files: **zForth** (`WF_FORTH_ENGINE=zforth`). Never use Lua/WASM/other engines in new level scripts.
- All new `.sh` scripts: `set -euo pipefail` at the top.
- Blender addon lives in `wftools/wf_blender/`. Python files there are checked by py-syntax hook.
- Level source files: `.lev` (text) → `.lvl` (binary via levcomp-rs) → `.iff` (via iffcomp-rs).
- `cd.iff` is the asset bundle; all assets loaded via `HALGetAssetAccessor()`, never from raw file paths.
- Mesh actors that rest on a surface: author the **base (lowest vertex) at local z=0**, not centered — both placement and scale (mailboxes 3040-3042) pivot on the origin, so a centered mesh sinks/grows through the floor. See `docs/level-building.md` "Mesh origin". Exception: spheres / vertically-symmetric props.

## Containers

Builds, tests and engine runs happen in containers, never on the host. The one entry point is `scripts/in-linux-container.sh` (repo at `/src`, `build-docker/` at `/build`, memory capped, core dumps off); pick the image with `WF_CONTAINER_IMAGE`.

| `WF_CONTAINER_IMAGE` | Image (Dockerfile) | Base | Use it for |
|---|---|---|---|
| `linux-test` (default) | `wf-linux-test:local` ([`docker/Dockerfile.linux-test`](docker/Dockerfile.linux-test), `task linux-test-image`) | Ubuntu 24.04 | the C++ toolchain, ctest, pytest; the web builds (Emscripten 6.0.0 in `/opt/emsdk`, Rust 1.85.1 with the wasm target: `task build-web`, `task build-web-edit`); **running `wf_game` headless** under `xvfb-run` with Mesa llvmpipe (precedent: `scripts/planted-cycle-desktop-run.sh`). Build the engine inside it (`scripts/build-wf-game-container.sh`); the host-built `engine/wf_game` doesn't run there (glibc) |
| `android-build` | `wf-android-build:local` ([`docker/Dockerfile.android-build`](docker/Dockerfile.android-build), `task android-build-image`) | `wf-linux-test:local` | every APK, through `scripts/android-gradle.sh` (Android SDK 34, NDK 26.2.11394342, JDK 21; Gradle's cache in the volume `wf-gradle-cache`; signs with the host's `~/.android/debug.keystore`); `scripts/android-native-libs.sh`; `scripts/check-screensaver-apk-assets.py` |
| `blender` | `wf-blender:local` ([`docker/Dockerfile.blender`](docker/Dockerfile.blender), `task blender-image`) | Ubuntu 26.04, the host's Blender | `blender --background` level generation (`wflevels/*/build.sh`), Cycles renders for reviews. No GL: use CPU Cycles, not Workbench/EEVEE |
| `blender` + `WF_BLENDER_DOCKERFILE=Dockerfile.blender.public` | same, from bare `ubuntu:26.04` ([`docker/Dockerfile.blender.public`](docker/Dockerfile.blender.public), `task blender-image-public`) | Ubuntu 26.04 | CI and builds outside the lab |

The level tools (iffcomp, levcomp, textile, cdpack, catalog, oas2oad, prep) are compiled once per machine and shared by every checkout: `python3 scripts/level_tools.py [TOOL…]` puts them at their usual paths from `~/.cache/wf-level-tools`, inside a container or on the host. The Blender image also holds the versions it was built with, used when they match the checkout; `task blender-image-tools` refreshes them. Use it instead of `cargo build` for these crates ([plan](docs/plans/2026-12-31-shared-level-tools.md)).

`linux-test` is still on 24.04 while the host and the Blender image are on 26.04 (resolute).

## Coordinate Systems

### World Foundry (WF)

| Axis | Direction |
|------|-----------|
| X | right (screen-right in side-view) |
| Y | depth (into screen in side-view) |
| Z | up |

### Blender

Same orientation: Blender X=right, Y=depth, Z=up. The `bl_to_wf()` exporter function is an identity transform.

Euler angles map 1:1: `rotation_euler[0,1,2]` → WF Euler `a,b,c` with no additional rotation.

### WF Euler angles

The three angles are `a` (pitch / X-rot), `b` (roll / Y-rot), `c` (heading / Z-rot).

**`currentDir()` formula** (`wfsource/source/physics/physicalobject.hpi:52`):

```
currentDir() = (cos C, sin C, 0)
```

> The comment in `movement.cc:711` says `(sin C, cos C, 0)` — that comment is **wrong**. The implementation is authoritative.

| C value | currentDir | faces |
|---------|-----------|-------|
| 0 | (1, 0, 0) | +X (screen-right) |
| π/2 | (0, 1, 0) | +Y (into depth / away from camera) |

**StepRight** (doom-stick, TurnRate=0) = `(sin C, −cos C, 0)`.

| C | StepLeft | StepRight |
|---|----------|-----------|
| 0 | (0, +1, 0) = toward camera | (0, −1, 0) = away from camera |
| π/2 | (−1, 0, 0) = screen-left | (+1, 0, 0) = screen-right ✓ |

### Side-scroller recipe

Camera at Y=−20 looking toward +Y. Set player `rotation_euler.z = math.pi / 2` (WF Euler C=π/2) in the Blender script. This gives:

- `currentDir` = +Y (player faces into the scene, away from camera)
- LEFT joystick → kBtnStepLeft → −X (screen-left) ✓
- RIGHT joystick → kBtnStepRight → +X (screen-right) ✓
