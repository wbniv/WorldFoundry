# Crab Tanks on Android · 31 December 2026

## Cast1 rendering baseline

**27.7 → 28.1 → 27.5 → 27.3 → 27.6 → 27.6 FPS** in consecutive ten-second windows. The standalone activity averaged **27.63 FPS** with the default settings and no playback session. That falls short of the 30 FPS target. This run covers the quiet scene. A moving-camera run with all eight bands active is still needed to assess the busiest view.

The slowest five-second window starting on a whole second was 1–6 seconds at 26.8 FPS. The longest gap started at 3.72 seconds and lasted about 5,625 scanlines, normalized to a 59.94 Hz display with 1,125 scanlines per refresh. These are equivalents derived from presentation timestamps. We did not measure physical scanout.

Coordinator profile J‑9ac2db78efcb recorded [1,665 SurfaceView presentations](cast1-presents-ns.json) across 60.227 seconds with no sampling holes. The windows count presentations relative to the first timestamp and omit the fraction after 60 seconds. The full average uses all 1,664 intervals.

## Release 0.1 · org.worldfoundry.game.crabtanks

The APK contains the tested standalone level, both ARM libraries and the launcher art. Its SHA-256 is `fff273f43831f3f198ea324dd5c54c6def73c24c914fce12fb39392d98cdaf9f`.

| Device | Install job | Result |
|---|---|---|
| Cast1 | J‑feeee85e2171 | Installed hash verified |
| Cast2 | J‑35b229f2789b | Installed hash verified |
| Pixel 8 Pro | J‑eebc128f48c6 | Installed hash verified, no interactive test |
| Lenovo Tab P11 Pro | J‑730e892ebe6c | Queued for reconnection |

| Cast1 · J‑93134364bd91 | Cast2 · J‑16970caca1c1 |
|---|---|
| ![Cast1, all eight waterlines at rest](cast1.png) | ![Cast2, crabs resting on the eight coloured surfaces](cast2.png) |

Both 1920 × 1080 captures show the standalone activity with no incoming bands. The app remained in front through 15 observations on each TV over approximately 35 seconds. An earlier Cast2 check (J‑506614560f47) ended with Homeboard in front. The repeat captured a successful load and no crash. The cause of the first interruption is unknown.

See the [level guide](../../../wflevels/crab_tanks/README.md) for the native band-by-band checks and the [design](../../plans/2026-12-31-crab-tanks.md) for the planned playback and performance comparisons.

## Local playback on Cast1

| Quiet opening | First passage | Different bands rise | Quiet ending |
|---|---|---|---|
| ![Eight crabs at rest](playback-quiet.png) | ![Red and yellow rise while green stays low](playback-music.png) | ![Green and blue lift their riders as yellow falls](playback-pulse.png) | ![All eight crabs settle at the low waterline](playback-rest.png) |

The muted Homeboard decoder fixture drove the actual eight-band session in J‑109f49eace89. Follow the green crab in the fourth tank. It stays at the bottom of its range during the first passage, rises near the rim in the next and settles back when the sound stops. The [return screen](playback-return.png) records playback at 49,204 ms. Homeboard’s debug recipe is `dev/device/crab-tanks.json`. The test launches the companion directly from the decoder and leaves the saved screensaver alone.

The coordinator marked the job **runtime-log-failure**. The captured Homeboard log contains four earlier fatal exceptions in MainActivity, the last at 22:20:11. All four belong to other processes. The foreground record shows the same Homeboard process (21717) before and after Crab Tanks, with no fatal exception from that process. The screenshots support the playback result despite the failed job status. This test did not exercise the settings picker or an unattended Android Dream.

Homeboard 0.1.502 was built with the allowlist change and the debug playback probe. Its SHA-256 is `e0aa676936e3852cdb1e0884ff4175692385f5945df7b545245a037ff66696cd`.

| Device | Homeboard job | Result at deployment |
|---|---|---|
| Cast1 | J‑fc3f00e6ebbe | Installed hash verified |
| Cast2 | J‑fc556c5561d0 | Installed hash verified |
| Pixel 8 Pro | J‑10d9a752765e | Installed hash verified. The coordinator reported a foreground change and marked the job failed. |
| Lenovo Tab P11 Pro | J‑bf00875a4e63 | Queued for reconnection |
