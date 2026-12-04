# cast1 texture limits, 2026‑12‑04

The VRAM plan's phase 4 probe on cast1 (chromecast-test-01, Chromecast HD, Mali‑G31). Plan: [single-room levels use perm VRAM](../../plans/2026-12-04-single-room-levels-use-perm-vram.md#measured-on-cast1-2026-12-04).

- `gl-vram-probe.txt`: the probe's output, as collected from the app's `wf.log`.
- `summary.json`: the suite's per-test return codes (all 0).
- Coordinator job `J‑5b7a652fb450` (`check`, app `wf-native-tests`), APK `wf-native-tests-05c5d91738e43a87.apk`, sha256 `05c5d91738e43a87169425744931f11d8e36bda2b3c5e71085fae91176e9a77d`, built by `python3 scripts/device_native_tests.py build` at commit `d97f1be63`.
- Reproduce: `python3 scripts/device_native_tests.py run --device chromecast-test-01 --duration 180`.

An earlier attempt, `J‑6b9bb8691b3f`, was refused before it ran (`INSTALL_FAILED_UPDATE_INCOMPATIBLE`): the worktree build had made a new signing key. The build was redone with the established key from the main checkout's `build/device-native-tests/signing/`.
