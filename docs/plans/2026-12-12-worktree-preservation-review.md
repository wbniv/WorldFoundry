# Review of `.worktree-preservation/`: what landed, what can go

**Status:** review done 2026‑12‑12; class (d) committed and pushed on `2026-new-level`; **deletion waits for Will's
"yes, delete"**. TODO: the 2026‑12‑12 entry for the untracked Gompa investigations (the one follow-up found).

Will, 2026‑12‑12: "figure out what's going on with .worktree-preservation/, bring what's worth keeping to mainline,
merge and push, and get rid of the rest unless there's a future use (cache?)".

## What the directory is

`.worktree-preservation/` (untracked, 1,474,277,230 bytes) was made by the 2026‑12‑07 mainline cleanup, which removed
four worktrees after archiving their uncommitted and untracked files. It holds six archives, five manifests (original
path plus SHA‑256 per file), the reconciliation's merge report and conflict patch, a stale monastery atlas, a textile
log, three ctest logs, and an empty `main-incoming-overlaps/` tree (46 directories, no files: the 242 identical copies
and six superseded ones were already removed on 2026‑12‑07).

| Archive | Worktree | Base | Files | Unpacked |
|---|---|---|---:|---:|
| `advent-candles.tar.gz` | `~/WorldFoundry-wbniv-advent-candles` | `5c3163adb` | 651 | 148.9 MB |
| `advent-evidence.tar.gz` | same | — | 563 | 543.0 MB |
| `gompa-deploy.tar.gz` | `/tmp/wf-gompa-deploy` | `808a76f07` | 71 | 724.4 MB |
| `gompa-mipmap-production.tar.gz` | `/tmp/wf-gompa-mipmap-production` | `9a5cf10ef` | 413 | 424.9 MB |
| `perm-vram.tar.gz` | `.worktrees/perm-vram` | `e6ff6fc98` | 71 | 149.7 MB |
| `perm-vram-build-evidence.tar.gz` | same | — | 96 | 27.7 MB |

All four base commits are on `origin/2026-new-level`, and so are the perm-vram branch commits the plans name
(`e3ad88eb4`, `b7ebf8f5d`, `82310ac89`). Every manifest hash matched its extracted file (0 mismatches over 1,846 files).

## Method

No visible surface: this change has no UI, so there are no mockups.

```mermaid
flowchart TD
    X["Extract each archive into ~/tmp/preservation-review/ (never over the checkout)"] --> H["git hash-object every file"]
    H --> A{"Blob reachable from<br/>origin/2026-new-level,<br/>or same bytes at the same<br/>path in the main checkout?"}
    A -- yes --> CA["(a) redundant"]
    A -- no --> S{"Tracked path that<br/>mainline changed or<br/>reimplemented since?"}
    S -- yes --> CB["(b) superseded<br/>(patch reverse-applied against HEAD,<br/>git log checked per path)"]
    S -- no --> R{"Build output, APK,<br/>capture, log, generated<br/>history or transcript?"}
    R -- yes --> CC["(c) regenerable"]
    R -- no --> CD["(d) unique: committed,<br/>compacted where large"]
```

For tracked source the worktree's change (base to archive) was tested against HEAD with `patch --dry-run`, reversed
and forward, and each path's `git log` after the base was read. For untracked evidence, the job ids were matched
against the plans and investigations that cite them.

## Classification

| Class | Files | Bytes |
|---|---:|---:|
| (a) identical to mainline or to the main checkout | 595 | 164.4 MB |
| (b) superseded | 22 | 0.7 MB |
| (c) regenerable: build output, frozen APKs, captures, logs | 986 | 1,806.8 MB |
| (d) unique and valuable | 243 | 46.8 MB, committed as 4.5 MB |

Per archive (MB = 10⁶ bytes; the example is the first path of the group):

| Archive | Class | What | Files | MB | Example |
|---|---|---|---:|---:|---|
| `advent-candles` | a | identical to a blob on origin/2026-new-level | 16 | 0.0 | `wflevels/advent_24_buildings_looks/Perm.cyc` |
| `advent-candles` | a | identical to the untracked or ignored file at the same path in the main checkout | 243 | 11.8 | `wflevels/advent_24_buildings_looks/advent_24_buildings_looks-standalone.iff.txt` |
| `advent-candles` | c | level build output (iff, blend, lev, atlas) regenerable from tracked generators | 392 | 137.1 | `wflevels/advent_24_buildings-standalone.iff` |
| `advent-evidence` | a | identical to a blob on origin/2026-new-level | 22 | 16.4 | `build-docker/advent-24/haze/day12-haze-off-wide.png` |
| `advent-evidence` | a | identical to the untracked or ignored file at the same path in the main checkout | 220 | 11.4 | `wflevels/advent_24_buildings_screensaver/awning10.iff` |
| `advent-evidence` | c | build output, device-test logs and review captures | 219 | 389.7 | `build-docker/advent-24/haze/day12-haze-off.log` |
| `advent-evidence` | c | frozen APKs and coordinator artifacts | 6 | 114.6 | `build-docker/tod-apk/aligned.apk` |
| `advent-evidence` | c | level build output (iff, blend, lev, atlas) regenerable from tracked generators | 96 | 10.9 | `wflevels/advent_24_buildings_screensaver/Room0.ruv` |
| `gompa-deploy` | a | identical to a blob on origin/2026-new-level | 3 | 3.2 | `docs/plans/2026-05-30-quick-tunnel-named-tunnel.md` |
| `gompa-deploy` | b | older version of a tracked file; mainline has since changed or reimplemented it | 1 | 0.0 | `docs/plans/.deferrals-seen` |
| `gompa-deploy` | c | build output, device-test logs and review captures | 2 | 0.0 | `build-docker/clocks-levels.log` |
| `gompa-deploy` | c | frozen APKs and coordinator artifacts | 18 | 519.9 | `build/coordinator-artifacts/05ceaff4f7f474390c71c346e9130caa4938ac0c6e1719b01135edbed37673b0.apk` |
| `gompa-deploy` | c | level build output (iff, blend, lev, atlas) regenerable from tracked generators | 12 | 157.3 | `wflevels/bamboo_tipper_pond/bamboo_tipper_pond.blend` |
| `gompa-deploy` | c | plan history table, regenerated from git log | 2 | 0.0 | `docs/plans/.history/2026-12-04-free-texture-cpu-copy.md` |
| `gompa-deploy` | d | cast1 FPS frames, saved as one contact sheet | 23 | 43.7 | `docs/diagnostics/input-frame-J-048d6f943fa5-002.png` |
| `gompa-deploy` | d | engine spike, saved as gompa-deploy-renderer-spikes.patch | 10 | 0.3 | `wfsource/source/game/game.cc` |
| `gompa-mipmap-production` | a | identical to a blob on origin/2026-new-level | 3 | 0.0 | `android/screensaver/src/main/java/org/worldfoundry/screensaver/LoadingGeneration.java` |
| `gompa-mipmap-production` | a | identical to the untracked or ignored file at the same path in the main checkout | 22 | 59.8 | `docs/diagnostics/2026-12-06-gompa-production-mip/long-evidence/installer-session-preflight.txt` |
| `gompa-mipmap-production` | b | older version of a tracked file; mainline has since changed or reimplemented it | 19 | 0.7 | `android/screensaver/build.gradle.kts` |
| `gompa-mipmap-production` | c | 2026‑12‑07 loading evidence bulk left out (engine-log tails, PNGs, samples, installer dumps) | 59 | 125.6 | `docs/diagnostics/2026-12-07-gompa-loading-ab/art-on/run-1/idle.png` |
| `gompa-mipmap-production` | c | frozen APKs and coordinator artifacts | 12 | 194.4 | `build/coordinator-artifacts/gompa-loading-no-art.apk` |
| `gompa-mipmap-production` | c | patch reject file | 1 | 0.0 | `tests/pixelmap_context_loss_gl.cc.rej` |
| `gompa-mipmap-production` | c | plan history table, regenerated from git log | 1 | 0.0 | `docs/plans/.history/2026-12-06-production-mipmapping.md` |
| `gompa-mipmap-production` | c | raw remainder of 2026‑12‑06 cast1 runs whose summaries mainline already holds | 86 | 41.5 | `docs/diagnostics/2026-12-06-gompa-settings-cast1-recipe.json` |
| `gompa-mipmap-production` | d | 2026‑12‑07 loading evidence, committed (compact set) | 208 | 2.6 | `docs/diagnostics/2026-12-07-gompa-loading-ab/apk-installations.json` |
| `gompa-mipmap-production` | d | test-loading-events task, re-added to the Taskfile | 1 | 0.1 | `Taskfile.yml` |
| `gompa-mipmap-production` | d | worktree plan version, saved in the plan bundle | 1 | 0.0 | `docs/plans/2026-12-06-gompa-loading-screen.md` |
| `perm-vram` | a | identical to a blob on origin/2026-new-level | 44 | 58.8 | `wflevels/anamorphic_shards-standalone.iff` |
| `perm-vram` | a | identical to the untracked or ignored file at the same path in the main checkout | 1 | 0.6 | `build/coordinator-artifacts/wf-native-tests-05c5d91738e43a87.apk` |
| `perm-vram` | b | older version of a tracked file; mainline has since changed or reimplemented it | 2 | 0.0 | `docs/plans/.deferrals-seen` |
| `perm-vram` | c | build output, device-test logs and review captures | 1 | 0.1 | `build-docker/clocks-levels.log` |
| `perm-vram` | c | frozen APKs and coordinator artifacts | 1 | 0.7 | `build/coordinator-artifacts/wf-native-tests-895a156afec7222d.apk` |
| `perm-vram` | c | level build output (iff, blend, lev, atlas) regenerable from tracked generators | 19 | 89.5 | `wflevels/bamboo_tipper_pond/bamboo_tipper_pond.blend` |
| `perm-vram` | c | plan history table, regenerated from git log | 2 | 0.0 | `docs/plans/.history/2026-12-04-free-texture-cpu-copy.md` |
| `perm-vram` | c | transcript slice, regenerable from the surviving session log | 1 | 0.0 | `docs/transcripts/2026-12-04-0c637c54-a402-4523-8311-82f1e7b6c67f.md` |
| `perm-vram-build-evidence` | a | identical to a blob on origin/2026-new-level | 2 | 0.0 | `build/device-native-tests/chromecast-test-01/gl-vram-probe.txt` |
| `perm-vram-build-evidence` | a | identical to the untracked or ignored file at the same path in the main checkout | 19 | 2.3 | `build-docker/native-tests/gen/suite_inputs.inc` |
| `perm-vram-build-evidence` | c | build output, device-test logs and review captures | 55 | 9.6 | `build-docker/losstest/run.sh` |
| `perm-vram-build-evidence` | c | frozen APKs and coordinator artifacts | 1 | 15.8 | `build-docker/apk-frozen/screensaver-clocks-release-perm-vram-e6ff6fc98.apk` |

### Why the (b) files are superseded

- **gompa-mipmap-production source (19 files).** Its Android loading bridge (`dream_host.cc`, `TankPlayer.java`,
  `LoadingProgress`, `assslot.cc` progress, `android_window.cc` swap signal) was reimplemented on mainline in
  `1e08e3ec8` and extended since. Its per-tank **Mipmapping** row (`plantedtanksettings.*`) became the global row
  in `global_settings.inc`. The HOWTO section it added was replaced by the HOWTO's "Loading screens" table.
- **`docs/plans/.deferrals-seen`** in three worktrees: a hook's state file, rewritten on every commit.

### Loose items outside the archives

| Item | Class | Why |
|---|---|---|
| `local-conflict-changes.patch` | b | Local side of the 2026‑12‑07 conflicts. Every addition is on HEAD or was reworked since (`RestoreTextureMip` became `RestoreTextureMips`; the Mipmapping row went global). Its one TODO item was rewritten on purpose in `e66cae746`. Its two plan-index rows sit uncommitted in the main checkout's `docs/plans/README.md`, as another session's hunks |
| `main-merge-conflicts.txt` | b | The list of 75 conflicted paths, all resolved; the recovery refs keep both sides |
| `monastery-stale-Perm-2026-12-05.tga` | b | The stale atlas the cooked-atlas test failed against. No fixture use: the test is checked against a fresh build |
| `monastery-verification-textile.log.htm` | a | Byte-identical (SHA‑256 `51364784…`) to `wflevels/monastery_village/textile.log.htm`, the current ignored build output |
| `gompa-mip-build-test-results/` | c | ctest bookkeeping from a deleted temporary build (one earlier `opaque_material_programs` failure; the verification below records the later pass) |
| `main-incoming-overlaps/` | a | 46 empty directories |
| `README.md`, `verification-2026-12-07.md` | — | Records, folded into this plan (next section) |

### The 2026‑12‑07 verification, kept here

From `verification-2026-12-07.md`: mainline commit `2d047c1ee`; Textile Rust tests 5 passed; rebuilt renderer tests
`opaque_material_programs` and `pixelmap_context_loss` 2 passed; monastery tests on the original checkout 24 passed,
with the cooked-atlas test failing against the stale `Perm.tga`, then passing against a fresh isolated build (host
Blender 5.0.1). Fresh-build SHA‑256: `monastery_village.lev` `0662daba…`, `.ini` `e1d17e1a…`, `flags.tga` `c6973b0f…`,
`Perm.tga` `d6628cc5…` (the main checkout's current `Perm.tga` has this hash), `textile.log.htm` `51364784…`.

## What landed on `2026-new-level`

| Class (d) item | Now at | Size |
|---|---|---:|
| Three engine spikes (mipmapping test, shader repeat in a packed tile, page-flip profile scopes) | [`docs/investigations/2026-12-06-gompa-renderer-spikes/`](../investigations/2026-12-06-gompa-renderer-spikes/README.md), as a `git diff` from `808a76f07` | 25 KB |
| 23 cast1 input frames (44 MB) the FPS ranges were read from | [`docs/diagnostics/2026-12-05-gompa-input-frames/`](../diagnostics/2026-12-05-gompa-input-frames/README.md), one 256‑colour contact sheet | 1.6 MB |
| Five 2026‑12‑07 loading runs (J‑2a4c821893b2, J‑24eb30b687e1, J‑640b1a15a8f8, J‑d6015b3edca8, J‑a87916d61bf1) | `docs/diagnostics/2026-12-07-gompa-*`, 208 of 267 files (receipts, commands, summaries, presents, segments, logcat); [startup investigation](../investigations/2026-12-07-gompa-startup-performance.md) relinked | 2.6 MB |
| The worktree's version of the loading-screen plan (13 lines in no mainline version) | [`2026-12-06-gompa-loading-screen/worktree-plan-2026-12-07.md`](2026-12-06-gompa-loading-screen/worktree-plan-2026-12-07.md) | 25 KB |
| `task test-loading-events`: `tests/loading_events_test.cpp` existed with no local task (only Codemagic ran it) | `Taskfile.yml` | 5 lines |

Left out on purpose: the loading runs' 4 MB engine-log tails, idle screenshots, raw `samples.json` and installer dumps
(125.6 MB, in the deletion list), and the full-size input frames.

## Keep list

| Keep | Size | Why |
|---|---:|---|
| `refs/wf-recovery/main-before-reconciliation`, `refs/wf-recovery/main-reconciled-candidate` (local refs, on no remote) | 302 objects in `.git` | The main checkout's state before the 2026‑12‑07 reconciliation. It includes other sessions' work that is still uncommitted today, for example the balcony-window plan and RFQ files. Deleting the refs frees nothing until a gc, and those sessions may need the snapshot. Revisit once the main checkout's balcony hunks are committed |

No archive file has a cache or fixture use. Checked candidates:

- **Monastery atlas and textile log.** The fresh atlas and log are the current build outputs in the checkout, and the
  stale atlas is what the test must not see.
- **perm-vram APK** (`screensaver-clocks-release-perm-vram-e6ff6fc98.apk`). Built from `e6ff6fc98`, which is on mainline.
- **Coordinator APKs.** The one possible use was the startup investigation's "compare a genuinely older pre-mipmap Gompa
  build". The gompa-deploy APKs predate Textile-packed mips (`808a76f07` does not contain `5d2c651b9`), and
  `c936f737….apk` is the release those jobs restored afterwards. Whether its engine is free of the spike code is
  **unknown**: the strings that would tell it apart are not in the binaries. The 8.25 s question that comparison was
  meant to answer was settled on 2026‑12‑12 by the A2 work, so the list below includes it. Say so if it should be kept.

## Deletion list (needs Will's "yes, delete")

Everything below is (a), (b) or (c), or (d) already committed in compact form. Together it is the whole directory,
1,474,277,230 bytes.

| Path under `.worktree-preservation/` | Bytes | Class |
|---|---:|---|
| `gompa-deploy.tar.gz` | 625,041,172 | c (18 APKs, level builds), a; its d is committed |
| `advent-evidence.tar.gz` | 450,426,469 | c (review captures, ToD APKs), a |
| `gompa-mipmap-production.tar.gz` | 270,796,580 | c, b, a; its d is committed |
| `advent-candles.tar.gz` | 59,563,114 | c (variant level builds; `nohaze_build.sh`, `looks_build.sh` are tracked), a |
| `perm-vram.tar.gz` | 46,650,828 | a (45 of 71), c, b |
| `perm-vram-build-evidence.tar.gz` | 19,850,478 | c (frozen APK, native-test objects and device logs), a |
| `monastery-stale-Perm-2026-12-05.tga` | 1,572,882 | b |
| five `*.tar.manifest.json` | 275,163 | record of the archives above |
| `local-conflict-changes.patch` | 65,558 | b |
| `main-merge-conflicts.txt` | 19,540 | b |
| `monastery-verification-textile.log.htm` | 11,498 | a |
| `README.md`, `verification-2026-12-07.md` | 3,723 | folded into this plan |
| `gompa-mip-build-test-results/` | 225 | c |
| `main-incoming-overlaps/` (46 empty dirs) | 0 | a |

The scratch extraction `~/tmp/preservation-review/` was deleted when the review finished.

## Verification

1. Every manifest hash matches its extracted file.

    ```
    files with a manifest hash: 1769  matching: 1769  mismatching: 0
    ```

    PASS. The other 77 extracted files come from `perm-vram-build-evidence.tar.gz`, which has no manifest; they
    were hashed and classified the same way.

2. The spike patch applies to `808a76f07`: `GIT_INDEX_FILE=… git read-tree 808a76f07 && git apply --cached --check`.

    ```
    Checking patch wfsource/source/gfx/material.cc...
    Checking patch wfsource/source/gfx/material.hp...
    Checking patch wfsource/source/gfx/renderer_backend.hp...
    ```

    PASS (no `error:` line, for all 10 files; against the working tree it fails at `game.cc:716` and `display.cc:5`,
    as the README says).

3. `task test-loading-events` passes in `wf-linux-test:local`.

    ```
    task: [test-loading-events] docker run --rm --ulimit core=0 -v "$PWD":/src:ro wf-linux-test:local bash -c '…'
    loading-events-test PASS
    ```

    PASS.

4. Each commit's `git diff --cached` held only this review's paths, and the push reached `origin/2026-new-level`.

    ```
    fc843b3b5  5 staged: spike README + patch, input-frames README + contact-sheet.png,
               2026-12-05-gompa-path-to-30-fps.md (the hook added its .history sidecar: 6 files)
    ed892ad7f  212 staged: 208 docs/diagnostics/2026-12-07-gompa-*, Taskfile.yml,
               2026-12-07-gompa-startup-performance.md, 2026-12-06-gompa-loading-screen.md,
               its worktree-plan-2026-12-07.md (plus two .history sidecars: 214 files)
    this commit  2 staged: this plan, TODO.md (HEAD plus one line; the other session's two TODO hunks stay unstaged)
    ```

    PASS for the staging. The push result is in the review's report and in `git log origin/2026-new-level`.
