# cast1: the largest perm texture page a Clocks level can hold

**Asked:** Will, 2026‑12‑12: "my directive is to figure out largest texture page you can make on cast1", and "this would be the only thing running. we should use all vram we can but still fit on cast1". TODO item: *Re-measure how much VRAM cast1 can carry, and raise the perm-page policy to match*.

**Before this:** the [perm-VRAM plan](2026-12-04-single-room-levels-use-perm-vram.md) kept four 2048 × 2048 RGBA8 pages on cast1 with no GL error, uploaded one 8192 × 8192 RGBA8 texture (256 MiB) for a moment, and read `GL_MAX_TEXTURE_SIZE` = 16383. The engine's `--vram-perm-*` limit is already 8192 × 8192 everywhere (that plan's review correction, 2026‑12‑05). What stayed 2048 × 2048 is the *budget* in the HOWTOs. Cloudgate Gompa already ships a 4096 × 3584 perm page in `GL_RGB5_A1` (`COMPACT_BINARY_ALPHA=1`; 28 MiB), and runs on cast1 at about 117 MB of `GL mtrack` ([2026‑12‑06 evidence](../diagnostics/2026-12-06-gompa-production-mip/)).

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

(Filled in from the runs; numbers in [`docs/diagnostics/2026-12-12-cast1-largest-perm-page/`](../diagnostics/2026-12-12-cast1-largest-perm-page/).)
