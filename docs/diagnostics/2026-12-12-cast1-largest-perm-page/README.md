# cast1: the largest perm page, 2026‑12‑12

**Result:** every perm page up to the engine's 8192 × 8192 limit held in Cloudgate Gompa for 600 s on cast1 (128 MiB in `GL_RGB5_A1`, 29 fps, no kill). Will accepted a per-level art budget of 64 MiB of perm page, half that ceiling, on 2026‑12‑12; the engine defaults are unchanged.

Evidence for [cast1: the largest perm texture page a Clocks level can hold](../../plans/2026-12-12-cast1-largest-perm-page.md). Device: cast1 (chromecast-test-01, Chromecast HD, Android 14, Mali‑G31, MemTotal 1,431,172 kB).

## Probe (WF Native Tests app)

- `gl-vram-probe.txt`: the probe's whole output (`keep:` and `stack:` are the new passes). `probe-summary.json`: the suite's return codes (all 0). `probe-meminfo-end.txt`: `dumpsys meminfo` of the test app when the job ended.
- Coordinator job `J‑774b780340eb` (`check`, app `wf-native-tests`), APK `wf-native-tests-481faa02addf6ac3.apk`, sha256 `481faa02addf6ac3ac66c761594a4342ac528cbc8f23b107f2798d8faa9e6da4`, built by `python3 scripts/device_native_tests.py build` (linux-test container) at the probe commit `442ef21c1`.
- Reproduce: `python3 scripts/device_native_tests.py run --device chromecast-test-01 --duration 300`.

## Real level: Cloudgate Gompa at four perm pages

Each directory holds one 600 s coordinator `profile` (30 s warm-up), launched with `org.worldfoundry.screensaver.LEVEL=<id>`: `summary.json` (frame times), `meminfo.txt` (`dumpsys meminfo` of the Clocks process at the end of the run), `logcat.txt.gz`, and `digest.json` (the fields below plus a scan of logcat for kills, `FatalError`, ANR and `GL_OUT_OF_MEMORY`: no hits in any run).

| Directory | Perm page (`GL_RGB5_A1`) | Page MiB | Job | fps | p50 / p95 / worst ms | `GL mtrack` kB | TOTAL PSS kB | SWAP PSS kB | Load s |
|---|---|---|---|---|---|---|---|---|---|
| `base/` | 4096 × 3584 (the committed cook) | 28 | `J‑1e16627ed675` | 29.03 | 33.4 / 50.1 / 83.4 | 99,560 | 206,673 | 842 | 8.5 |
| `p4096x4096/` | 4096 × 4096 | 32 | `J‑836d57ed94fe` | 29.30 | 33.4 / 50.1 / 83.4 | 103,632 | 221,521 | 8,434 | 8.6 |
| `p8192x4096/` | 8192 × 4096 | 64 | `J‑e911e081dc9c` | 28.91 | 33.4 / 50.1 / 83.4 | 139,704 | 185,631 | 33,408 | 12.1 |
| `p8192x8192/` | 8192 × 8192 | 128 | `J‑75d9fe03eeae` | 29.10 | 33.4 / 50.1 / 83.4 | 215,456 | 256,592 | 31,776 | 23.5 |

Load s is logcat `loading: start` to the last `loading:` line of the run. `MemAvailable` when each level started (the Dream host's own log line): 480,036 / 489,108 / 471,076 / 448,924 kB.

**How the variants were made** (scratch only, nothing committed under `wflevels/`): `wflevels/monastery_village` copied to `build-docker/permvram/<variant>/`, `PERMPAGEX`/`PERMPAGEY` set in the copy's `textile.flags`, and a copy of `build_level_binary.sh` that passes textile-rs `-nocrop` (without it textile-rs crops the page back to the 4096 × 3584 the art uses). Built with `WF_ROTATION_TIMER=1` in the Blender container, palettes attached as `build.sh` does, packed with `scripts/pack-clocks-bundle.py --no-link` (linux-test container) into two test bundles, and put into a copy of the newest Clocks pack, `screensaver-clocks-release-dfhd1-4ba55744e.apk` (sha256 `2fe345c9…`), in place of its `assets/cd.iff` (stored) and `assets/levels.manifest`, then zip-aligned and re-signed with the same debug key. Native code is dfhd1's, unchanged: its engine already allows perm pages up to 8192 × 8192.

| Test APK | Levels | sha256 |
|---|---|---|
| `clocks-permvram-packA.apk` (220,113,177 B) | `permvram_gompa_base`, `permvram_gompa_4096x4096`, `permvram_gompa_8192x4096` | `00fcf55588c70e7af6599fe9e068b3865f23ece39ee074f11ba89450347a0623` |
| `clocks-permvram-packB.apk` (227,236,121 B) | `permvram_gompa_base`, `permvram_gompa_8192x8192` | `eeed0217ba37e6abd258c5a8c8866a9ed85de35a1687cdb0a88b0e37e523e502` |

Both pass `scripts/check-screensaver-apk-assets.py --audit` (cd.iff stored). The flavor check (`clocks APK`) does not apply: it compares against the committed roster, which these test bundles replace by design.
