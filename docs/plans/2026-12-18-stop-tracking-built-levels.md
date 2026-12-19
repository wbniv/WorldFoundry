# Stop tracking built levels and mesh pieces

## Context

Git tracks 1,357 `.iff` files, 453 MB at `HEAD`. Almost all of them are build output. Will (2026‑12‑18): "that seems excessive, heh".

Measured on `origin/2026-new-level` at `92c8c7a82`, 2026‑12‑18:

| Kind | Files at `HEAD` | Size at `HEAD` | Versions in history | Packed in `.git` | Changes since 2026‑11‑18 |
|---|---:|---:|---:|---:|---:|
| Level files in `wflevels/` (`NAME.iff`, `NAME-standalone.iff`) | 123 | 426.2 MB | 1,679 | 620.4 MB | 723 |
| Files inside level folders (`wflevels/NAME/*.iff`), mostly mesh pieces the exporter writes | 1,185 | 25.5 MB | 2,605 | 26.9 MB | 504 |
| Bundles (`*cd.iff`), untracked since 2026‑12‑15 | 0 | — | 197 | 260.6 MB | 110 |
| Outside `wflevels/`: test fixtures, the 1990s originals in `wfsource/levels.src`, Android resources | 49 | 1.2 MB | 150 | 14.3 MB | 6 |

- **The levels are where the size is.** There are only 123 of them, but they hold 426 MB, and they changed 723 times in a month. Every rebuild of a level commits another copy, and `.git` is 4.8 GB.
- **The mesh pieces are where the clutter is.** There are 1,185 of them, but they are small: `wflevels/balcony_window/` alone holds 220. The exporter rewrites them from the level's `.blend` and build script on every build.
- **There is a precedent.** On 2026‑12‑15 Will asked that the bundles stop being committed and be rebuilt from what is committed. Commit [`e32da1324`](https://github.com/wbniv/WorldFoundry/commit/e32da1324) did that: `task bundles-build` packs them from the committed levels, and `task bundles-check` builds them twice and compares hashes. This plan does the same one step earlier, for the levels.

### The levels

The 123 level files are 66 levels. Most are stored twice: `NAME.iff` (L) and `NAME-standalone.iff` (S), which carries the level plus its shared assets. Size is both files together. `monastery_village` (Cloudgate Gompa) alone is 124 MB of the 426 MB.

| Level | Files | Size | Level | Files | Size | Level | Files | Size |
|---|---|--:|---|---|--:|---|---|--:|
| `anamorphic_shards` | L+S | 3.1 MB | `cuckoo_village` | L+S | 23.5 MB | `moon_lantern` | L+S | 6.9 MB |
| `aquarium` | L+S | 6.7 MB | `dome` | L+S | 0.1 MB | `moon_site01` | L+S | 6.0 MB |
| `aquarium_arowana` | L+S | 3.6 MB | `dutch_cuckoo_village` | L+S | 21.4 MB | `pilot_demo` | L+S | 49 KB |
| `aquarium_betta` | L+S | 3.3 MB | `filelight` | L+S | 0.1 MB | `qbert_practice` | L+S | 0.7 MB |
| `aquarium_blue_shrimp` | L+S | 3.5 MB | `filesys` | L+S | 0.1 MB | `seahorse_grid` | L+S | 2.2 MB |
| `aquarium_discus` | L+S | 4.3 MB | `globe_sun_ring` | L+S | 7.5 MB | `smb_w1_1` | L+S | 0.3 MB |
| `aquarium_idle` | L+S | 0.2 MB | `hour_tree` | L+S | 8.6 MB | `smb_w1_2` | L+S | 0.3 MB |
| `aquarium_jellyfish` | L+S | 3.2 MB | `iceland_cuckoo_village` | L+S | 11.9 MB | `smb_w1_3` | L+S | 0.3 MB |
| `aquarium_lionfish` | L+S | 4.1 MB | `lantern_bridge` | L+S | 9.0 MB | `smb_w1_4` | L+S | 0.3 MB |
| `aquarium_plants` | L+S | 6.3 MB | `lava_lamp` | L+S | 6.1 MB | `snowgoons` | L+S | 0.4 MB |
| `aquarium_sea_stars` | L+S | 6.9 MB | `lighthouse` | L+S | 8.1 MB | `snowgoons-blender` | L+S | 0.3 MB |
| `aquarium_thai_reef` | L+S | 16.2 MB | `marble-madness` | L+S | 0.1 MB | `style_flat_anime` | S | 4.6 MB |
| `aquarium_thai_reef_anime` | L+S | 15.8 MB | `marble-madness-2` | L+S | 0.1 MB | `style_flat_realistic` | S | 4.9 MB |
| `aquarium_tiger_barbs` | L+S | 3.4 MB | `marble-madness-3d-astra` | S | 0.3 MB | `style_geom_anime` | S | 4.6 MB |
| `balcony_window` | L+S | 5.1 MB | `metronome_forest` | L+S | 6.3 MB | `style_geom_realistic` | S | 4.9 MB |
| `bamboo_tipper_pond` | L+S | 6.0 MB | `mexican_cuckoo_village` | L+S | 1.3 MB | `teleport_regression` | S | 0.1 MB |
| `baseline` | L+S | 2.8 MB | `minute_machine` | L+S | 4.4 MB | `tide_harbour` | L+S | 8.4 MB |
| `cd_full` | L | 4.7 MB | `mirror_haze` | L+S | 5.3 MB | `train_loops` | L+S | 5.4 MB |
| `condo_639_640` | L+S | 4.9 MB | `mm_practice` | L+S | 49 KB | `treemap` | L+S | 0.1 MB |
| `condo_639_640_touch` | L+S | 4.9 MB | `mm_practice_blender` | L+S | 0.1 MB | `triple_axis_tourbillon` | L+S | 7.3 MB |
| `condo_639_640_tour` | L+S | 4.8 MB | `mm_practice_blender_rt` | L+S | 0.1 MB | `unloaded_actor_regression` | S | 0.1 MB |
| `corolla_gauge` | L+S | 14.7 MB | **`monastery_village`** | L+S | 124.0 MB | `yak_gait_study` | S | 1.5 MB |

Inside level folders, 10 more level files, several of them older copies of top‑level ones:

`wflevels/full_cd/L5` (L, 3.4 MB), `wflevels/main_game/main_game` (L, 3.4 MB), `wflevels/marble-madness/mm_fromscratch` (S, 49 KB), `wflevels/marble-madness/mm_intermediate` (S, 47 KB), `wflevels/marble-madness/mm_practice_rom` (S, 0.1 MB), `wflevels/marble-madness-2/marble-madness-2` (S, 0.1 MB), `wflevels/mm_practice/mm_practice` (S, 27 KB), `wflevels/mm_practice/mm_practice_blender` (S, 29 KB), `wflevels/qbert_practice/qbert_practice` (L+S, 2.2 MB), `wflevels/snowgoons-blender/snowgoons` (S, 0.2 MB).

What reads the committed levels today, and so must get them some other way:

- `task bundles-build` and the bundle scripts (`scripts/build-main-cd.py`, `scripts/pack-game-bundle.py`, `scripts/pack-clocks-bundle.py`).
- About 40 test files that open `wflevels/*.iff` directly, for example `tests/test_generated_bundles.py`, `tests/test_aquarium_menu.py` and `tests/test_snowgoons_arena_faces_up.py`.
- **Codemagic.** The iOS and macOS builds read `wflevels/aquarium-standalone.iff`, `wflevels/NAME-standalone.iff` and `wflevels/snowgoons-blender/snowgoons-standalone.iff` straight from the clone ([`codemagic.yaml`](../../codemagic.yaml) lines 465–1190). Codemagic Macs have no Blender, and the free tier is 250 Mac minutes a month.
- **Local CI.** `aquarium-check` and `clocks-check` rebuild the levels in the Blender image and compare them with the committed copies ([`scripts/local-ci.sh`](../../scripts/local-ci.sh)). That is a freshness check, and it only works while there are committed copies.

Some levels cannot be rebuilt today. `mm_practice_blender` and `mm_practice_blender_rt` are known ([todo-prune](../todo-prune-2026-11-01.md)). Nobody has tried rebuilding all 123 from a fresh clone, so nobody knows how many more there are, or how long a full rebuild takes.

## Approach

Four phases. Phase 0 changes nothing in Git: it decides how much of the rest is safe.

### Phase 0 — Census: what makes each file, and does it rebuild the same?

A new script, `scripts/level-census.py`, run by `task levels-census`. For each tracked `.iff` it records:

- **Kind:** level, standalone level, level inside a subfolder (11 exist, for example `wflevels/qbert_practice/qbert_practice-standalone.iff`), mesh piece, or fixture.
- **Producer:** the task or script that writes it. Many are written by loops, such as the tank loop in `scripts/aquarium-levels.sh`, so the census asks each producer what it writes, rather than searching for the file name. A first search by name found no producer for 22 of the 123 level files, most of them Aquarium tanks.
- **Rebuild:** whether the file rebuilds byte for byte. In a fresh `--local` clone, inside the Blender image, the census runs every producer once and compares sha256 against the committed copy. It also records the time each producer takes.

The output is `build-docker/level-census/census.json` and a terminal table (mockup below). The table puts every file in one of four rows: rebuilds identical, rebuilds different, producer failed, or no producer found.

The existing pieces it reuses:

- The rebuild-in-a-scratch-copy approach of `scripts/aquarium-levels.sh check` and `scripts/clocks-levels.sh check`.
- The hash comparison in `scripts/check-bundle-reproducibility.py`.
- The host-versus-container comparison in `scripts/compare-level-build-routes.sh`.

### Phase 1 — Untrack the mesh pieces

Only for the level folders where the census proved the build rewrites every piece:

- `git rm --cached` those pieces, and ignore them in `.gitignore` with one `wflevels/*/*.iff` rule.
- Add `!` exceptions for the 11 levels inside subfolders, and for any piece the census found nothing else writes.
- The freshness checks (`aquarium-check`, `clocks-check`) stop listing the pieces among the files they compare.

This removes 1,185 files from `git status` and diffs, and the merge conflicts on them. It saves little space (25 MB).

### Phase 2 — Untrack the levels

1. **`task levels-build`.** Builds every level in the Blender image from the census's producer map. It skips a level whose inputs have not changed, using the input-hash state `task aquarium-update` already keeps.
2. **`task levels-check`.** Builds each level twice from one commit and compares hashes, as `bundles-check` does. `aquarium-check` and `clocks-check` become this check for their own levels.
3. **Tests.** A pytest session fixture fails loudly when a level is missing, and its message names `task levels-build`. Missing levels never become skips: Will's rule is that a skip is a failure.
4. **Local CI.** Its fresh clone runs `task levels-build` before the tests.
5. **Codemagic gets its levels from a level cache (decision D1).** After a green run, local CI uploads each level under the hash of its inputs. Codemagic downloads the levels for its commit before it builds. If one is missing, it fails and names the commit. It never builds Blender levels on a Mac.
6. `git rm --cached` the levels, and add `.gitignore` rules beside the bundle rules from `e32da1324`. Any level that cannot be rebuilt stays tracked (decision D2), listed by name in `wflevels/tracked-levels.txt`, and `task levels-check` refuses any other tracked level.

### Phase 3 — Documents

These describe committed levels and must change in the same commits:

- [`docs/level-building.md`](../level-building.md)
- [`docs/howto/rebuilding-screensaver-bundles.md`](../howto/rebuilding-screensaver-bundles.md)
- the containers table in [`CLAUDE.md`](../../CLAUDE.md)
- the Taskfile descriptions of `aquarium-regenerate`, `clocks-regenerate` and `bundles-build`, which today say "commit changed standalone levels"

### Decisions

Both decided by Will on 2026‑12‑18 ("D1, D2: as you recommend"): D1 is the level cache in R2, D2 is keeping each unbuildable level tracked and listed.

- **D1 — Where Codemagic gets its levels.** Recommended: a level cache that local CI fills, in an R2 bucket like the one behind `apt.worldfoundry.org`, so no Mac minutes go on Blender. The alternatives:
  - Install Blender on the Codemagic Mac and build there. This uses up the 250-minute budget.
  - Keep tracking only the levels Codemagic reads: the Aquarium tanks, Snowgoons, and the levels in the per-level app loop. That is about 30 files.
- **D2 — Levels that cannot be rebuilt.** Recommended: keep each one tracked, listed in `wflevels/tracked-levels.txt` with a TODO item to fix its build, and untrack it once its build is fixed. The alternative is to fix them all first, which makes Phase 2 wait on an unknown amount of work.

**Not done:** history stays as it is. The 0.9 GB of old level and bundle versions already in `.git` could only be removed by rewriting history and force-pushing every branch, which every worktree and session would then have to recover from. Untracking stops the growth, and that is the part that matters. Git LFS was ruled out because GitHub's free LFS quota (1 GB of storage, 1 GB of transfer a month) is smaller than one month of level churn.

## Diagrams

**Where each file comes from, today and after.** Grey boxes are tracked today. Green boxes are tracked after Phase 2. Everything else is built.

```mermaid
flowchart LR
  subgraph SRC["Source: tracked before and after"]
    B[".blend + build.py<br/>(wflevels/NAME/)"]
    LEV[".lev / generators<br/>(scripts/*-levels.sh)"]
  end
  B --> EXP["wf_blender exporter<br/>(Blender image)"]
  EXP --> P["mesh pieces<br/>wflevels/NAME/*.iff<br/>1,185 files, 25 MB"]
  LEV --> LC["levcomp-rs + iffcomp-rs"]
  P --> LC
  LC --> L["levels<br/>wflevels/NAME(-standalone).iff<br/>123 files, 426 MB"]
  L --> CD["cdpack-rs<br/>task bundles-build"]
  CD --> BUN["bundles *cd.iff<br/>(untracked since 2026-12-15)"]
  BUN --> APK["APK / iOS app / desktop"]
  L --> T["~40 test files"]
  L --> CM["Codemagic Mac builds"]
  classDef tracked fill:#d0d0d0,stroke:#555,color:#000
  classDef keep fill:#c8f0c8,stroke:#2a7a2a,color:#000
  classDef built fill:#fff,stroke:#999,color:#000
  class B,LEV keep
  class P,L tracked
  class BUN,APK,T,CM,EXP,LC,CD built
```

**What happens to one tracked file in the census.** Only a file that rebuilds identically leaves Git.

```mermaid
stateDiagram-v2
  [*] --> Tracked
  Tracked --> Identical: producer rebuilds it,<br/>same sha256
  Tracked --> Different: producer rebuilds it,<br/>sha256 differs
  Tracked --> Failed: producer errors
  Tracked --> Orphan: no producer found
  Identical --> Untracked: Phase 1 or 2
  Different --> Investigate: stale copy, or the build<br/>is not deterministic
  Investigate --> Identical: fixed
  Failed --> Exception: D2, listed in<br/>tracked-levels.txt
  Orphan --> Exception
  Exception --> Identical: build fixed later
  Untracked --> [*]
```

**A local CI run after Phase 2, and how Codemagic gets the same levels (D1).**

```mermaid
sequenceDiagram
  participant CI as Local CI (this PC)
  participant BI as Blender image
  participant C as Level cache (R2)
  participant CM as Codemagic Mac
  CI->>CI: git clone --local (no levels)
  CI->>BI: task levels-build
  BI-->>CI: 123 levels (unchanged inputs skipped)
  CI->>CI: task bundles-build, pytest
  CI->>C: upload each level under its input hash
  CM->>CM: clone the same commit
  CM->>C: fetch levels by input hash
  alt every level present
    C-->>CM: levels
    CM->>CM: build iOS / macOS app
  else a level missing
    CM->>CM: fail and name the commit<br/>local CI has not built
  end
```

## Mockups

The visible surface is terminal output: the census report, and the error a test gives when a level has not been built.

[![levels-census and missing-level output](2026-12-18-stop-tracking-built-levels/census-output.png)](2026-12-18-stop-tracking-built-levels/census-output.html)

Three states side by side:

1. **Clean census.** Every file is accounted for.
2. **Mixed census.** This is the likely first result. Some files rebuild differently, one producer fails, and some files have no producer. Each row says what to do next.
3. **Test without levels.** A test run on a fresh clone with no levels fails and names the command to run.

[Open the interactive mockup](2026-12-18-stop-tracking-built-levels/census-output.html).

## Out of scope

- Rewriting history to remove the 0.9 GB of old `.iff` versions already in `.git`. That would mean force-pushing every branch and recovering every worktree and session.
- Fixing the builds of levels that cannot be rebuilt. Each one gets its own TODO item under D2.
- The 49 fixtures and 1990s originals outside `wflevels/` (1.2 MB). They are inputs, not build output.

## Verification

1. **Census on a fresh clone.** `task levels-census` accounts for every tracked `.iff`: the four rows add up to `git ls-files '*.iff' | wc -l`, and every file of kind *level* or *piece* has a producer or is listed as an exception.

    2026‑12‑19, commit `3f21ea05b`, `python3 scripts/level-census.py --keep-clone --min-free-gb 40`, then `--ref 3f21ea05b573 --reuse-clone --keep-clone --update --only clocks:…` for the seven clocks whose first retry was wrong (see Phase 0 results, below):

    ```
      Result                       Files
      ● rebuilds identical           368
      ◆ rebuilds different           149
      ✗ producer failed              524
      ○ no producer                  316
      ──────────────────────────────────
      accounted for                1,357 / 1,357
    ```

    **PARTIAL.** The four rows add up to all 1,357 tracked `.iff` (PASS). The exceptions are named in Phase 0 results, below, but `wflevels/tracked-levels.txt` does not exist yet (Phase 2), so "listed as an exception" is open.
2. **Pieces rebuild.** After Phase 1, `git ls-files 'wflevels/*/*.iff'` lists only the exceptions. In a fresh clone, `task build-level -- qbert_practice` writes the pieces, and the level it builds has the same sha256 as before Phase 1.
3. **Levels rebuild.** After Phase 2, in a fresh clone: `task levels-build`, then `task bundles-build`, then `task bundles-check`, all pass. Each built level matches the sha256 of the copy committed just before Phase 2.
4. **`task levels-check`.** It passes on `HEAD`. It fails, naming the file, when a level's generator is changed so that its output is no longer reproducible. It also fails when a level not listed in `wflevels/tracked-levels.txt` is tracked.
5. **Tests fail loudly.** Remove one level from a fresh clone and run its test. The test fails, and its message names `task levels-build`. It does not skip.
6. **Local CI.** `scripts/local-ci.sh` on the Phase 2 commit passes every step, and its log shows `levels-build` before the tests.
7. **Codemagic.** One iOS build of the Phase 2 commit fetches its levels from the cache and passes. Record the build ID and its Mac minutes, and check the month's total stays under 200 first.
8. **Real target.** A Clocks APK built from a fresh clone of the Phase 2 commit installs on cast1, verified by installed hash, and launches Minute Machine.

### Checklist

- [ ] **Steps recorded.** Every numbered step above has its raw output and a PASS/FAIL.
- [ ] **Tests.** Added or updated, then run where the project runs them (its container, its CI). Record the command and the counts.
- [ ] **Regression guard.** A fixed bug gets a test that fails before the fix and passes after.
- [ ] **Baseline failures.** Name any failure that already existed before the change, so nobody takes it for a new one.
- [ ] **Generated files fresh.** Run the generator's `--check` or rebuild from a clean tree. Any drift is recorded and its cause is either explained or filed.
- [ ] **Real target.** The change ran where it ships (device, browser, deployed host), not only in a simulation. Record the job or run IDs.
- [ ] **Before and after evidence.** Anything visible has saved captures from both sides, with their paths.
- [ ] **Shared state restored.** Anything changed for the test (settings, selections, a device's mode, test data) is put back and confirmed by reading it back.
- [ ] **Docs.** Every document that describes the changed behaviour is updated in the same change: HOWTO, README, CLAUDE.md, script headers.
- [ ] **TODO.** The item is moved to Done, or marked `[verify T<n>]`, and links this plan. Related items it settles are updated.
- [ ] **Commits.** Only your own files are staged (`git diff --cached` checked). List the commits and push.
- [ ] **Cleanup.** Worktrees, branches, scratch files and test builds are removed, or kept with a reason.

**Not verified:** step 1 is partial (above); steps 2 to 8 belong to Phases 1 and 2, which have not started.

## Phase 0 results (2026‑12‑19)

**What ran.** `scripts/level-census.py` on commit `3f21ea05b` (branch `level-census`: `2026-new-level` at `c963480bd` plus the census script) in a fresh `--local` clone, image `wf-blender:local` `32a0a1a28a9b`, Blender 5.0.1. 77 producer runs took 46 min 36 s; with the clone (2 min 19 s) and the tool build (2 min 33 s) the run took 1 h 02 min. The slowest producers are the two Thai reef tanks (331 s and 191 s). Every file's row, kind and producer is in [`census-3f21ea05b573.tsv`](2026-12-18-stop-tracking-built-levels/census-3f21ea05b573.tsv). The full `census.json`, every producer's log and copies of everything a producer built differently are in `build-docker/level-census/` of the `level-census` worktree.

Two census bugs were fixed before the numbers below were taken:

- Every producer now starts without any `build-docker/build-nodes/` state.
- A clock whose update route fails is now retried the way `clocks-levels.sh regenerate` runs it, with `WF_ROTATION_TIMER=1`. The first full run retried seven clocks without that variable, and all seven came out exactly 148 bytes short in their `LVL` chunk. The missing bytes are the `wf-rotation-tick` word (`scripts/rotation_timer.py`'s `TIMER`). Rerun with the variable, all seven are identical.

### The four rows

| Result | Level | Standalone | Level in subfolder | Mesh piece | Fixture | Total |
|---|--:|--:|--:|--:|--:|--:|
| ● Rebuilds identical | 32 | 32 | 0 | 304 | 0 | **368** |
| ◆ Rebuilds different | 24 | 29 | 0 | 96 | 0 | **149** |
| ✗ Producer failed | 1 | 1 | 6 | 516 | 0 | **524** |
| ○ No producer | 1 | 3 | 9 | 254 | 49 | **316** |
| **Total** | 58 | 65 | 15 | 1,170 | 49 | **1,357** |

`git ls-files '*.iff' | wc -l` at `3f21ea05b` is 1,357. 166 of the files are symlinks, for which Git stores the target text. All 166 are in the "no producer" row; 152 of them are the style scenes' pieces.

### Clocks and Aquarium: the drift is gone at `HEAD`

All 19 clocks and all 14 Aquarium tanks rebuild **byte for byte**: 38 clock level files, 28 tank level files and every tank piece their builds write. The drift in the TODO item was real when it was found, but it has since been committed. Its causes, with evidence:

| Drift seen | Cause | Evidence | Verdict |
|---|---|---|---|
| Clocks +2048 bytes (2026‑12‑10); Aquarium `.lvl` +1496 bytes (2026‑12‑11) | The **Mipmapping** global setting, added 2026‑12‑06 ([`5d2c651b9`](https://github.com/wbniv/WorldFoundry/commit/5d2c651b9), [`b7620040b`](https://github.com/wbniv/WorldFoundry/commit/b7620040b)). The clocks had last been built on 2026‑12‑05 ([`20365e1f0`](https://github.com/wbniv/WorldFoundry/commit/20365e1f0)). One object's OAD grows by the 4‑byte field, and the common data grows by 1,492 bytes of the field's name and help text. In most levels the `LVAS` then crosses a 2048‑byte boundary | `lvldump` of `balcony_window`, committed against rebuilt: `OADSize: 72` → `76` and `Common Data Length 104032` → `105524`. The only new strings in the common data are `Mipmapping` and `Use filtered textures at a distance when available` | Expected. Committed for the tanks by [`84c65459b`](https://github.com/wbniv/WorldFoundry/commit/84c65459b) ("rebuilt with Mipmapping", 2026‑12‑15), and for the clocks by the rebuilds of 2026‑12‑13 to 2026‑12‑17 |
| Aquarium `Room0.tga` becomes an 18‑byte page, and the perm page grows | A one‑room level now cooks its textures into the perm page and gives Room0 an empty 0×0 page ([`b7ebf8f5d`](https://github.com/wbniv/WorldFoundry/commit/b7ebf8f5d), 2026‑12‑04) | Chunk diffs of every older level that still differs: `RM0/ASS[1]` shrinks to 22 bytes, and the perm page takes the texture. For example `seahorse_grid`: `RM0` −131,072, `RM0/ASS[1]` 131,094 → 22 | Expected. Committed for the tanks by `84c65459b` (`Room0.tga` 18 bytes and `Room0.ruv` 108 bytes there) |
| Aquarium `.ruv` 60 → 108 bytes | Committed in the same rebuild; the format change was not decoded | `git log` of `wflevels/aquarium_sea_stars/Room0.ruv`: last changed by `84c65459b`, and rebuilt identical today | Committed; the cause of the format change was not traced |
| Planted Tank `.lev` without `Show framerate 1` | Committed by [`f7d411732`](https://github.com/wbniv/WorldFoundry/commit/f7d411732) (2026‑12‑14) | `grep -c 'Show framerate' wflevels/aquarium_plants/aquarium_plants.lev` → `1` | Committed |
| Cloudgate Gompa 37.3 → 55.8 MB | The Gompa's **About card** ([`52e3ee0b5`](https://github.com/wbniv/WorldFoundry/commit/52e3ee0b5), 2026‑12‑12). The perm page gains a 2048×4096 16‑bit texture with three mip levels, and the main page shrinks from 4096×4096 to 4096×3584 | Chunk diff of the standalone at `20365e1f0` against `52e3ee0b5`: `PERM/ASS[1]` 33,554,454 → 8 bytes. New chunks: `ASS[2]` 29,360,150 (4096×3584×2), `ASS[3]` 16,777,238 (2048×4096×2), and the mips `ASS[4]` 4,194,326, `ASS[5]` 1,048,598 and `ASS[6]` 262,166. `PERM` +18,109,920 bytes | Expected growth, not an exporter regression. The committed Gompa (63,295,488 bytes) rebuilds identical today. Whether 22 MB for an About card is acceptable on cast1 is a separate question |

**What is broken is the tooling that rebuilds them**, not the levels. There are three regressions, each reproduced:

1. **`clocks-levels.sh update` refuses six clocks.** Its dependency audit, `scripts/clock_dependencies.py`, does not know two HOWTO modules that the generators import from `docs/howto/cuckoo-clock-village/`: `day_night` ([`22ca51d7b`](https://github.com/wbniv/WorldFoundry/commit/22ca51d7b), 2026‑12‑18) and `season_calendar` ([`ff67335ec`](https://github.com/wbniv/WorldFoundry/commit/ff67335ec), 2026‑12‑18). Tide Harbour, Cuckoo Village, Dutch Cuckoo Village, Cloudgate Gompa, Lantern Bridge and Yule Lads' Cove fail in both census runs. A typical error: `ValueError: /src/wflevels/monastery_village/timeline.py: import of 'day_night' is not audited`. So `task clocks-update` and `task build-clocks-apk` fail for these six at `HEAD`. Their `build.sh` route rebuilds them identically.
2. **`clocks-levels.sh update corolla_gauge` fails in a fresh tree** with `build inputs changed while the command was running; retry`.
    - The cause: `palette_assets.py` writes `wflevels/corolla_gauge/tulip-palettes.json` during the build. `clock_dependencies.py` lists that file as an input, because `generate.py` names it, and `generated-assets.txt` does not declare it.
    - The evidence: a `build_node.py` instrumented to print the changed inputs said `CENSUS-CHANGED-INPUTS: ['wflevels/corolla_gauge/tulip-palettes.json']`.
    - It fails on every fresh tree (census run 1, the instrumented run and census run 2). It passes on a second run in the same tree, because the ignored file is already there.
3. **`task clocks-check` and `task aquarium-check` fail at `HEAD` before they build any level.** Run with `--ref 3f21ea05b573`, both stop right after `prep built successfully`, with the same error as above.
    - The cause: the `prep` build node in `scripts/prepare-schema-view-in-container.sh` (since [`d0069369b`](https://github.com/wbniv/WorldFoundry/commit/d0069369b), 2026‑12‑03) takes the directory `wftools/prep` as an input, and writes its output, `wftools/prep/prep`, inside that directory. `build_node.py` drops only outputs whose path equals an input, and its `fingerprint()` walks the directory. So in a scratch copy that has no `prep` yet, the input set changes during the build.
    - This is the "`prep` compiled mid-run in a fresh tree" that the TODO item mentions.
    - Logs: `~/tmp/level-census/clocks-check.log` and `~/tmp/level-census/aquarium-check.log`.

**`.lev` drift beside identical levels.** 30 tracked `.lev` files come out different.

- In 21 of them, every changed line is the comment after `Matte Type`: `//None|Color|Image` becomes `//None|Color|Image|Mesh`. [`3e70d2b52`](https://github.com/wbniv/WorldFoundry/commit/3e70d2b52) (2026‑12‑16) added the Mesh label. The change is cosmetic and leaves the binaries alone.
- In `triple_axis_tourbillon.lev`, the committed copy has also lost its trailing spaces.
- The other 8 belong to levels that rebuild different.

### Other levels that rebuild different: stale, not random

The "different" row holds 24 level files, 29 standalones and 96 pieces. They all belong to levels last committed between 2026‑10‑16 and 2026‑12‑03:

`aquarium_idle`, `balcony_window`, `condo_639_640`, `condo_639_640_touch`, `condo_639_640_tour`, `dome`, `filelight`, `filesys`, `marble-madness`, `marble-madness-2`, `mm_practice`, `mm_practice_blender`, `mm_practice_blender_rt`, `moon_site01`, `pilot_demo`, `qbert_practice`, `seahorse_grid`, `smb_w1_1` to `smb_w1_4` (with the 65 shared `wflevels/smb/` pieces), `snowgoons`, `snowgoons-blender`, the four style scenes, `treemap` and `yak_gait_study`.

`balcony_window` is the exception to the dates: it was committed on 2026‑12‑15, but built without the two changes below.

Their chunk diffs show the Mipmapping field and the one‑room perm cook from the table above. They also show whatever else changed since they were built: new `WaterAbsorb*` fields in the `.lev`, and more mip levels in the style scenes, which come out 1.4 MB smaller each.

**These builds are deterministic.** A second build from the same commit of `smb_w1_1`, `qbert_practice`, `seahorse_grid`, `mm_practice`, the style scenes, `treemap` and `snowgoons` gave the same bytes as the first: 65 of 66 files were identical, and the odd one out was `qbert_practice.blend`. So the committed copies are simply old. Rebuilding and committing them changes their content, and that needs a look on a device, not a census decision.

### The `.blend` files: never the same twice

Both Advent levels were built twice from `3f21ea05b`, each through its own `build.sh`. (A `build.sh` on its own also needs `wftools/wf_attr_edit/target/release/catalog`, which `advent-levels.sh update` builds first.)

- **Identical** between the two runs: `.lev`, `.lvl`, `.iff`, `-standalone.iff` and `actor-map.json`. The `.lev` also matched the committed one.
- **Different**: only the `.blend`. Compressed, the interactive level's was 1,498,072 bytes in one run and 1,492,224 in the other; the Dream's was 1,471,667 and 1,485,840.

Decompressed with zstd, the two interactive `.blend` files are the same length, 18,515,698 bytes. They have the same 96,029 blocks in the same order, with the same codes, lengths and pointer IDs. Inside, 826 blocks differ:

- The `GLOB` block (`FileGlobal`) holds raw heap and stack addresses: `90b6a942aa7b0000` against `9076661beb7a0000`, and `e05f36b4fd7f0000` against `f010bab4fd7f0000`.
- Every one of the 338 `ME` (mesh) blocks has a different 8‑byte value at offset +1560.
- 487 `DATA` blocks hold uninitialised bytes. In one, one run has the ASCII `ling` where the other has zeros.

So Blender writes process memory into the file, and no two runs can match, even though the scene is the same. The Dream's file behaves the same way. The comparison script is `~/tmp/level-census/blenddiff.py`, and the files are in `~/tmp/level-census/advent-twice/`.

**What reads them.** No build does:

- `scripts/advent_dependencies.py` classes `.blend` as a generated extension, and `tests/test_advent_dependencies.py` asserts it is never an input.
- Two viewing aids open `advent_24_buildings.blend` in Blender: `wflevels/advent_24_buildings/find_inspect_shots.py` and `docs/plans/2026-12-17-advent-inspect-houses/build_mockup.py`.
- The level's README lists it as an output.

The census also found builds rewriting 12 more tracked `.blend` files: eight clocks' plus `balcony_window`, `pilot_demo`, `qbert_practice` and `corolla_gauge`. It also found a tracked Blender backup file, `wflevels/qbert_practice/qbert_practice.blend1`.

**Proposed handling.** Phase 1 untracks every `.blend` a producer rewrites (14 files) and `qbert_practice.blend1`, and ignores each by name. Source `.blend` files made by hand, which builds only read, stay tracked; one example is `wflevels/cuckoo_village_assets/village_assets.blend`. The two viewing aids then need a build first, which is how they are already used.

### Levels that cannot be rebuilt today (the D2 list)

| Level or files | Producer | Why it fails | Fix, or keep tracked |
|---|---|---|---|
| `balcony_window` (220 pieces), `baseline` (L+S) | `build.py` | It writes the level, then hashes `engine/wf_game` for a receipt, and the Blender image has no engine: `FileNotFoundError: '/src/engine/wf_game'`. Balcony had already written all 220 pieces, identical, when it stopped | Fix: make the engine hash optional in the receipt, or build the engine first |
| `condo_639_640`, `condo_639_640_touch`, `condo_639_640_tour` (278 pieces) | `blender_create_condo.py` | Its source, `~/docs/aircon/units-639-640.blend`, is outside the repository and not mounted in the container. (It exists on the host: 142,555 bytes.) The three levels do rebuild from their committed `.lev` through `build-level`, but they come out different, because the committed copies are stale | Keep tracked (D2), or move the source into the repository |
| `moon_site01` (16 pieces) | `blender_create_moon.py` | Blender aborts in `wf-blender:local`: `Couldn't open libEGL.so.1`. The level rebuilds from its `.lev`, and comes out different (perm page) | Fix the image: add `libegl1` to `docker/Dockerfile.blender` |
| `basic`, `cube`, `cyber`, `primitives`, `whitestar` (levels in subfolders, 1990s conversions) | `task build-level` | `levcomp` fails: `the level has editable objects but no Level Object to list them in` | Keep tracked (D2) |
| `main_game` | `task build-level` | It fails at the `textile-rs` step | Keep tracked (D2) |
| No producer (list below the table) | none | Nothing in the repository writes them | Keep tracked (D2). The 14 Aquarium pieces look like orphans to delete, which needs Will's yes |
| The style scenes' 152 symlinked pieces | none | They are links to other levels' pieces, and Git stores the link | Keep tracked; they cost nothing |

The files with no producer:

- `cd_full.iff` and the 7 files in `full_cd/`;
- the `marble-madness*` and `mm_practice*` standalones and pieces inside level folders;
- the copies inside level folders `qbert_practice/qbert_practice.iff`, `qbert_practice/qbert_practice-standalone.iff` and `snowgoons-blender/snowgoons-standalone.iff`, and 17 `snowgoons-blender` pieces;
- `marble-madness-3d-astra-standalone.iff`, `teleport_regression-standalone.iff` and `unloaded_actor_regression-standalone.iff`;
- the 28 files in `oad/`;
- 3 `smb/` pieces and 1 `filesys` piece;
- 14 Aquarium pieces that no tank build writes any more: 3 in `aquarium`, 1 in `aquarium_jellyfish`, 6 in `aquarium_lionfish` and 4 in `aquarium_plants`.

### What Phase 1 would remove

13 level folders have every tracked piece rewritten by a producer that succeeded:

- eight Aquarium tanks: `aquarium_arowana`, `aquarium_betta`, `aquarium_blue_shrimp`, `aquarium_discus`, `aquarium_sea_stars`, `aquarium_thai_reef`, `aquarium_thai_reef_anime` and `aquarium_tiger_barbs`;
- `dome`, `filelight`, `lava_lamp`, `qbert_practice` and `treemap`.

Between them they hold 226 pieces: 205 identical, and 21 different (in the stale `dome`, `filelight` and `treemap`). Phase 1 as written would untrack those 226 pieces and the 15 `.blend` files above.

Later, more folders can follow:

- `balcony_window`'s 220 pieces, once its receipt no longer needs the engine.
- The `condo_*` folders' 278, once their source is in the repository.
- Eleven folders whose builds rewrite only some of their pieces, for example `aquarium` (20 of 23), `aquarium_plants` (43 of 47) and `smb` (65 of 68). The pieces their builds do not write are the orphans and exceptions above, so these folders can be untracked once those are dealt with.

For Phase 2, the 64 level files that rebuild identical can go first: all clocks, all tanks, `mexican_cuckoo_village`, `minute_machine` and the rest. The 53 stale ones need a rebuild committed first, or a place on the D2 list.

**Not decided here:** whether to commit the stale rebuilds, and what to do with the orphan pieces. Both are Will's call. No file was untracked; Phases 1 and 2 have not started.

## After Phase 0 (2026‑12‑19)

The three tooling regressions are fixed, each with a test: [`clock_dependencies.py`](../../scripts/clock_dependencies.py) audits `day_night` and `season_calendar`; Corolla's `tulip-palettes.json` is declared generated; `build_node.py` no longer counts a node's own output as part of an input directory. A fourth was found by the first rerun of `task clocks-check`: the check's hand-kept export list lacked five shared village modules, and a test now compares it with the audit of every clock. Eleven generated `.blend` files (nine clocks, both Advent levels) are untracked and ignored by name; 17 `.lev` files (14 clocks, three tanks) were brought up to date after checking they differ from their rebuilds only in the `Matte Type` comment and trailing spaces. **`task clocks-check` passes** (`level outputs fresh: all 2266 tracked files rebuild identically`) and **`task aquarium-check` passes** (all 2556), both at HEAD, in the Blender container. Still to do: Phase 1 for the pieces, the rest of the `.blend` files and `qbert_practice.blend1`; Phase 2; the D2 list; Will's decisions on deleting the 14 orphan Aquarium pieces and the old census clones.

### Phase 1 (2026‑12‑19)

221 mesh pieces in 12 folders (the eight Aquarium tanks Arowana, Betta, Blue Shrimp, Discus, Sea Stars, Thai Reef, Thai Reef Anime and Tiger Barbs; `dome`, `filelight`, `treemap`, `qbert_practice`) and `qbert_practice.blend1` are untracked; the files stay on disk. `.gitignore` gained `wflevels/*/*.iff`. `task aquarium-check` (all 2 374 tracked files rebuild identically) and `task clocks-check` (all 2 266) pass on the commit. **Two corrections to the census's proposal.** Five pieces stay tracked because tests read them straight from the tree: `aquarium_arowana/ar_body.iff` and `lava_lamp/blob.iff`, `liquid.iff` (`tests/deformer_golden.cc`), `aquarium_discus/discus.iff` (`tests/test_discus_palettes.py`), `qbert_practice/cube.iff` (`tests/test_prelit_winding_invariant.py`); a later step gives those tests their pieces from a build. And the three further `.blend` files stay tracked: the census found no build that reads them, but `qbert_practice.blend` is the fixture of `tests/test_blender_addon_export.py` and `scripts/blender-matrix.sh`, `balcony_window.blend` is the file its README tells the reader to open, and `pilot_demo/.gitignore` calls `pilot_demo.blend` a golden source.

