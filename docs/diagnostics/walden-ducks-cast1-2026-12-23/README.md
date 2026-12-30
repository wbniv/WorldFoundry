# Walden Ducks on cast1, 2026‑12‑23

First device runs of the [Walden Ducks level](../../plans/2026-12-23-walden-ducks-level.md) in the Clocks pack. Three coordinator `profile` jobs on `chromecast-test-01` (cast1, Chromecast HD, 1080p), each a fresh launch by level id with the default settings: Time of day Local with Fast day On, Season Summer, Ducklings 7, Camera motion Journey, Paddle and Wakes On.

APK: `clocks-walden-ducks-4156984b.apk`, 355,090,439 bytes, sha256 `4156984ba823c053c16129f9b1d99eb101280d2c3f9cd39c8b2256dea9334d2b`. It was built from the shared working tree, so it also holds another session's uncommitted Færy Garden change ("Skip unreachable lights" defaulting on).

| Job | Install | Presented | Median frame | Worst frame | Frames in 12 s | PSS |
|---|---|---|---|---|---|---|
| J‑c01a0d4fa352 | installed over `915a683e`, verified | 29.97 fps | 33.37 ms | 33.37 ms | 362 | 119 MB |
| J‑22dce077082f | installed over `ce450497`, verified | 30.18 fps | 33.37 ms | 33.37 ms | 365 | 121 MB |
| J‑c00d03fa0fa7 | already installed, exact match | 29.97 fps | 33.37 ms | 33.37 ms | 368 | 122 MB |

Every frame took exactly two refreshes of the 59.94 Hz panel. That is the 30 fps floor, held without a slower frame in any window. Each window is only 12 seconds.

Each [screenshot](J-c01a0d4fa352/screenshot.png) shows the level, not the menu: the hen leading seven ducklings in file, and in the second run the wood duck pair under the bank.

**Main-thread CPU, from the engine's own `frame-profile` lines in the device log.** The log is appended across launches, so these are medians over all windows, not per run.

| Section | Median p50 |
|---|---|
| update | 9.1 to 10.1 ms |
| of which the Forth director | 5.3 to 6.4 ms |
| of which actors | 3.2 ms |
| render | 21.4 to 21.7 ms |
| update plus render | about 31 ms of the 33.4 ms the floor allows |

**The margin is thin.** With seven ducklings the level uses about nine tenths of the CPU budget for 30 fps. Twelve ducklings were not measured here and may drop it to 20 fps.

**The device afterwards.** I changed no setting. The selected screensaver, read once after the first job, is the Clocks pack (`ClocksDreamService`), enabled, idle timeout 10 minutes, stay-on 0; see [screensaver-state.txt](screensaver-state.txt). I did not get a reading from before the first job: my first query kept only its last lines. After the third job the installed Clocks APK was `4156984b`. A Codex session was profiling Færy Garden on cast1 throughout and reinstalls its own Clocks build with each of its jobs, so this build will not stay installed.

**Not measured then:** Ducklings at 12, Paddle off, the whistle and a full four-minute loop (all measured on 2026‑12‑30, below); the other seasons and times of day, memory over time, cast2.

## After the capture review

Build `ef4de472` (355,090,236 bytes) has the thinner wake crests and the redrawn wing patch. One launch, job
J‑19b75200601b: installed over `ae2f1cfa` (another session's build) and verified by hash; 32.41 fps presented, p50 and
worst 33.37 ms, 398 frames in 12.28 s. [Screenshot](J-19b75200601b/screenshot.png).

## Twelve ducklings, 2026‑12‑30

Six launches with twelve ducklings, Paddle on and off, all held 30 fps, including two full four-minute loops and the whistle. The table is in [the plan](../../plans/2026-12-23-walden-ducks-level.md#twelve-ducklings-on-cast1).
