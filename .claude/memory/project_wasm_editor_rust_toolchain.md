---
name: project_wasm_editor_rust_toolchain
description: "WASM wf-edit builds in the Linux test container (task build-web-edit); it needs a yrs submodule patch and a pinned Cargo target."
metadata: 
  node_type: memory
  type: project
  originSessionId: 47cbad87-4933-4a9c-b7a5-10f189a51d27
---

Building the browser/WASM editor (`wf_edit_web`, see [[project_world_foundry]] and
docs/plans/2026-06-12-wf-edit-in-the-browser.md): `task build-web-edit` runs
`scripts/build-web-edit-container.sh` in the Linux test container, with the image's Emscripten
6.0.0 and Rust 1.85.1 (`wasm32-unknown-emscripten` added). Nothing is installed on the host
(since 2026-12-29; before that the build used a host rustup and emsdk).

**Why it still needs care:** Corrosion's vendored `FindRust.cmake` has no Emscripten branch and
**silently falls back to the host triple** under `emcmake`, and yrs does not build for
emscripten unpatched.

**How to apply:**
- Keep `-DRust_CARGO_TARGET=wasm32-unknown-emscripten` on the configure line, so Corrosion
  cross-compiles.
- **1.85.1** matches the distro rustc the native build is known-good with against vendored
  yrs 0.26; newer stables drift.
- `wftools/y-crdt` is an **upstream submodule** (remote `y-crdt/y-crdt`, can't push). yrs gates
  `undo::Options::default()` on `not(target_family="wasm")`, which wrongly excludes emscripten
  (its dep `SystemClock` IS present there). Fix ships as a tracked patch
  `docs/patches/yrs-0.26-undo-options-default-emscripten.patch`, applied by the build script
  (NOT committed into the submodule — that would orphan the pointer). Patching the submodule
  leaves it showing ` m wftools/y-crdt` in parent `git status` — expected, don't "clean" it.
  Inside the container the submodule's `.git` points outside the mount, so the script runs
  `GIT_DIR=/dev/null git apply`.
- The native `levtree` that pre-parses the demo level, and its wasm staticlib, go to
  `build-docker/web-edit-levtree` (`-DWF_LEVTREE_TARGET_DIR`), so a host-built one is never reused.
- Proven 2026-06-12: yrs→yffi→libyrs.a→wfcrdt C++ wrapper cross-compiles and runs under node
  (14/14 wrapper tests).
