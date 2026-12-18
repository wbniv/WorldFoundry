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

**Not verified:** nothing yet; Phase 0 is under way.
