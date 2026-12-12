# cast1: the largest perm texture page a Clocks level can hold

**Asked:** Will, 2026‑12‑12: "my directive is to figure out largest texture page you can make on cast1", and "this would be the only thing running. we should use all vram we can but still fit on cast1". TODO item: *Re-measure how much VRAM cast1 can carry, and raise the perm-page policy to match*.

**Before this:** the [perm-VRAM plan](2026-12-04-single-room-levels-use-perm-vram.md) kept four 2048 × 2048 RGBA8 pages on cast1 with no GL error, uploaded one 8192 × 8192 RGBA8 texture (256 MiB) for a moment, and read `GL_MAX_TEXTURE_SIZE` = 16383. The engine's `--vram-perm-*` limit is already 8192 × 8192 everywhere (that plan's review correction, 2026‑12‑05). What stayed 2048 × 2048 is the per-level *art budget* in the HOWTOs, a policy chosen from the 2026‑12‑04 measurements and not an engine limit. So this plan measures how much texture memory cast1 can actually carry; what it can change is that art budget and the docs' wording, not the engine default (unless the measurements show the 8192 × 8192 limit itself to be unsafe). Cloudgate Gompa already ships a 4096 × 3584 perm page in `GL_RGB5_A1` (`COMPACT_BINARY_ALPHA=1`; 28 MiB), and runs on cast1 at about 117 MB of `GL mtrack` ([2026‑12‑06 evidence](../diagnostics/2026-12-06-gompa-production-mip/)).

No visible surface changes: this is a measurement. The output is numbers and a proposed policy.

## Method

Two parts. They answer different questions.

1. **The probe** (WF Native Tests app, its own package, so the Clocks app is untouched): what the GPU driver and the memory system allow, with no level around it. The existing `gl-vram-probe` ([`android/native-tests/gl_vram_probe.cc`](../../android/native-tests/gl_vram_probe.cc)) gains two passes:
    - `keep:` one page at a time, at 2048 × 4096, 3072 × 3072, 4096 × 2048, 4096 × 4096, 8192 × 4096, 8192 × 8192 and 16383 × 8192 (never over `GL_MAX_TEXTURE_SIZE`), in both formats the engine uses (`GL_RGB5_A1` and `GL_RGBA8`). Each page is filled through a reused 256 KiB strip, as `PixelMap::Load` fills a slot, sampled by a draw, then held for 5 s with a draw and a `MemAvailable` read each second. Read: `glGetError`, smaps PSS, `MemAvailable` before, after and the lowest during the hold.
    - `stack:` 4096 × 4096 `GL_RGB5_A1` pages (32 MiB) kept one after another: how much texture memory one process can hold at once.
2. **The real level:** Cloudgate Gompa cooked in a scratch copy (`build-docker/permvram/`, never the committed level) at four perm pages: the committed flags (cropped, 4096 × 3584), and uncropped 4096 × 4096, 8192 × 4096 and 8192 × 8192 (`PERMPAGEX`/`PERMPAGEY` in the copy's `textile.flags`, plus textile-rs `-nocrop` from a scratch copy of `build_level_binary.sh`, since textile-rs otherwise crops the page to what the art uses). The variants are packed into a test bundle with their own ids and put into the newest Clocks pack (`dfhd1`) in place of its `cd.iff` and `levels.manifest`, re-signed with the same debug key. No native code changes: the engine already allows pages up to 8192 × 8192. Each variant runs as a coordinator `profile` (launch with `org.worldfoundry.screensaver.LEVEL=<id>`) for 600 s, which records frame times, `dumpsys meminfo` (TOTAL and `GL mtrack`) and logcat. The largest variant that holds then runs once as the real Dream (`screensaver-show`), with everything cast1 normally has running in the background.

```mermaid
sequenceDiagram
    participant H as Host (containers)
    participant C as Coordinator
    participant T as cast1
    H->>C: screensaver-list (starting state)
    H->>H: build gl-vram-probe (linux-test container)
    H->>C: check wf-native-tests
    C->>T: run probe: keep, stack
    T-->>H: wf.log (errors, PSS, MemAvailable)
    H->>H: cook Gompa variants, pack test bundle, repack dfhd1 (containers)
    H->>C: install test pack (Clocks app)
    loop each variant, 600 s
        H->>C: profile LEVEL=variant
        C->>T: launch, sample frames, meminfo, logcat
        T-->>H: fps, GL mtrack, TOTAL, kills
    end
    H->>C: screensaver-show (largest that held)
    H->>C: install dfhd1, setting-set clock, screensaver-list
    H->>H: compare with the starting state, field by field
```

### Stop rules

- **GL error** on allocation, upload or draw: that size fails; no larger size is tried.
- **Floor:** the probe never allocates a page that would leave `MemAvailable` under 256 MiB, so it cannot push lmkd into killing what else runs on the TV. A skipped size is reported as skipped, not as failed.
- **A kill or `FatalError`** in a real-level run (lmkd, OOM, or the engine's own limit check): that size fails.
- **Frame rate:** a variant "holds" only if its median frame rate stays within 10 % of the committed page's over the sustained run.
- **Disk:** stop and report below 4 GB free on the host; cast1 had 929 MB free storage at the start, so the test bundle goes in two packs rather than one.

### Safety margin

A size that holds in isolation is not the policy. The margin is set from the real-level runs: the TV needs room for the launcher and Google services that come back when the Dream ends, and lmkd on Android 14 kills by memory pressure, not by a fixed line. The proposed budget is the largest page whose sustained run kept `MemAvailable` at or above the 256 MiB floor, one step below the largest that loaded.

## Results

Numbers and evidence: [`docs/diagnostics/2026-12-12-cast1-largest-perm-page/`](../diagnostics/2026-12-12-cast1-largest-perm-page/).

### The probe, 2026‑12‑12 (job J‑774b780340eb)

APK `wf-native-tests-481faa02addf6ac3.apk` (sha256 `481faa02…`), built in the linux-test container at the probe commit, armeabi‑v7a on cast1. `MemAvailable` at the start was 447,408 kB (MemTotal 1,431,172 kB); `GL_MAX_TEXTURE_SIZE` 16383 again.

| Page | `GL_RGB5_A1` | `GL_RGBA8` |
|---|---|---|
| 2048 × 4096 | 16 MiB, `GL_NO_ERROR`, held 5 s | 32 MiB, `GL_NO_ERROR`, held 5 s |
| 3072 × 3072 | 18 MiB, `GL_NO_ERROR`, held | 36 MiB, `GL_NO_ERROR`, held |
| 4096 × 2048 | 16 MiB, `GL_NO_ERROR`, held | 32 MiB, `GL_NO_ERROR`, held |
| 4096 × 4096 | 32 MiB, `GL_NO_ERROR`, held | 64 MiB, `GL_NO_ERROR`, held |
| 8192 × 4096 | 64 MiB, `GL_NO_ERROR`, held | 128 MiB, `GL_NO_ERROR`, held; `MemAvailable` 424,228 → 366,852 kB |
| 8192 × 8192 | 128 MiB: skipped by the floor rule (366 MB available) | 256 MiB: skipped; the `single:` pass at the end uploaded, sampled and freed it with `GL_NO_ERROR` |
| 16383 × 8192 | skipped by the floor rule | skipped by the floor rule |

- **The driver never refused a page.** No GL error at any size tried, in either format; the largest page uploaded and sampled is 8192 × 8192 RGBA8 (256 MiB), the same as on 2026‑12‑04.
- **`MemAvailable` is not a texture meter.** It moved by less than the page in most rows, and in some it rose, because the kernel reclaims page cache and lmkd trims cached apps as the process grows. Nine 32 MiB pages held at once (`stack:`, 288 MiB) lowered it only from 365,736 to 280,320 kB before the floor rule stopped the pass. A single-page reading from inside the process therefore cannot set the budget; the real level's `GL mtrack` and the sustained runs do.
- **smaps PSS does not see texture memory** (it stayed at about 23.6 MB throughout), as on 2026‑12‑04.

### The real level: Cloudgate Gompa, 600 s each

Profile jobs on the test packs (APKs and how they were made: [diagnostics README](../diagnostics/2026-12-12-cast1-largest-perm-page/README.md)). Every variant is the same level, same art and same `GL_RGB5_A1` format; only the perm page's size changes.

| Perm page | Page MiB | fps (600 s) | p50 / p95 / worst ms | `GL mtrack` kB | TOTAL PSS kB | SWAP PSS kB | Load s | Holds? |
|---|---|---|---|---|---|---|---|---|
| 4096 × 3584 (committed) | 28 | 29.03 | 33.4 / 50.1 / 83.4 | 99,560 | 206,673 | 842 | 8.5 | yes |
| 4096 × 4096 | 32 | 29.30 | 33.4 / 50.1 / 83.4 | 103,632 | 221,521 | 8,434 | 8.6 | yes |
| 8192 × 4096 | 64 | 28.91 | 33.4 / 50.1 / 83.4 | 139,704 | 185,631 | 33,408 | 12.1 | yes |
| 8192 × 8192 | 128 | 29.10 | 33.4 / 50.1 / 83.4 | 215,456 | 256,592 | 31,776 | 23.5 | yes |

- **Every size held.** No `FatalError`, no kill, no ANR, no GL error in any run's logcat; the frame rate stayed at the level's own 29 fps (about 29 fps on cast1 at every page size, the same as the 2026‑12‑05 and 2026‑12‑06 runs of the committed cook, so frame time does not discriminate between sizes here). The screenshots show the level correctly textured at 8192 × 4096 and 8192 × 8192.
- **`GL mtrack` follows the page.** It grew by 4.1 MB from 3584 to 4096 rows, by 40 MB to 8192 × 4096, and by 116 MB to 8192 × 8192 (page delta 100 MiB, so about 11 MB more than the texture alone).
- **The cost is elsewhere.** Load time goes from 8.5 s to 12.1 s at 64 MiB and to 23.5 s at 128 MiB (the page is read from the stored `cd.iff` and uploaded in strips). From 64 MiB up, about 30 MB of the app's native heap sat in zram swap at the end of the run (SWAP PSS), the kernel making room. And the page is stored raw in the pack: 8192 × 8192 at 16 bits is 128 MiB of APK per level, on a TV that had 929 MB of free storage at the start.
- **The largest that holds is 8192 × 8192**, which is also the engine's own perm-page limit (`--vram-perm-*` 8192). Nothing larger can be tried without an engine change: 16383 × 8192 is over that limit (the probe skipped it at its memory floor as well). An 8192 × 8192 page in `GL_RGBA8` (256 MiB, a level without `COMPACT_BINARY_ALPHA`) was uploaded by the probe for a moment but not held in a level; it is not proven.

## Policy

**Decided, 2026‑12‑12:** Will accepted the 64 MiB per-level art budget ("accept the 64 MiB budget"). The engine's defaults and the Dream host's arguments are not changed.

### As proposed

What changes is the **per-level art budget and the docs' wording**. The engine's defaults stay as they are: `--vram-perm-width/height` 8192 × 8192 held on cast1 for 10 minutes in a real level, so the measurements do not show that limit to be unsafe.

| | Now | Proposed |
|---|---|---|
| Engine `--vram-perm-*` default | 8192 × 8192 | unchanged |
| Measured ceiling on cast1 | (2048 × 2048 budget, from 2026‑12‑04) | **128 MiB perm page**: 8192 × 8192 `GL_RGB5_A1` held 600 s, 29 fps, `GL mtrack` 215 MB |
| Per-level art budget | 2048 × 2048 (16 MiB) | **64 MiB of perm page**: 8192 × 4096 `GL_RGB5_A1` (`COMPACT_BINARY_ALPHA=1`) or 4096 × 4096 `GL_RGBA8` |
| Above the budget, up to the ceiling | not allowed | allowed for one heavy level when its plan measures it on cast1 (load time, `GL mtrack`, a 10-minute run) |
| textile-rs growth limit | 4096 × 4096 | unchanged; a level asks for more with `PERMPAGEX`/`PERMPAGEY` and `-nocrop` is not needed for real art |

**The margin is one power-of-two step (half the ceiling), and why.** At 128 MiB the level still ran, but the load took 23.5 s, almost three times the committed cook's, and every megabyte is in the APK too. The kernel already swapped about 30 MB of the app at 64 MiB and at 128 MiB, which is the first sign that the TV is out of slack; a pressure kill is decided by lmkd at run time, so one 10-minute run per size cannot prove the edge. Halving keeps room for an `RGBA8` level (which costs twice the bytes for the same page), for mip chains and the CPU-side level data, and for what the TV brings back when the Dream ends. If Will prefers "all we can", 128 MiB is the measured ceiling, at the load-time and APK cost above.
