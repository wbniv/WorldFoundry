# Engine lifetime validation — 2026-11-13

The opt-in engine tracker and a separate ASan/UBSan/LeakSanitizer build each passed
five load/unload cycles of Qbert and the planted tank, four frames per cycle,
followed by clean process shutdown. Tracker logs report zero level survivors and
zero persistent survivors at shutdown. This does not revise the earlier PSS soak
verdict or explain its process-accounting variation.

The tracker exposed a real missing destructor: Actor teardown reclaimed
NonStatPlatData through its arena without destroying its movement/message-port
members or script-controlled input device. The fix destroys the owned device
(which owns its input script), then the per-actor data, leaving shared StatPlat
data alone. See the [bug entry](../../BUGS.md) and
[plan](../../plans/2026-11-13-engine-lifetime-diagnostics.md).

The implementation also tracks logical Jolt handles, clears destroyed character
listeners/actor references, releases static-mesh C scratch storage explicitly,
and waits for debug workers' local destruction before reporting worker completion.
Persistent caches have explicit owners. GL driver calls run outside engine heap
ownership; engine GL handles remain tracked across that boundary. Bulk LMalloc
raw blocks may be reclaimed together, but live object tokens still fail.

## Evidence

- `qbert-tracker.txt`, `planted-tracker.txt`: filtered lifecycle output.
- `pool-fault-*.txt`: real allocator deliberate-failure output (exit 86).
- `tracker-ctest.txt`: eight deliberate registry failures detected; listener and
  FPS overlay regressions pass.
- `qbert-sanitizers.txt`, `planted-sanitizers.txt`: filtered independent cycles.
- `sanitizers-ctest.txt`: separate C malloc leak and use-after-free fixtures
  demonstrate that external sanitizer detection is active.
- `validation.json`: binary/log hashes, configuration and full local log paths.

Filtered logs retain lifecycle lines; full logs remain under `build-docker/`.
Raw build logs in this directory are local build output, not required evidence.

## Reproduction

Use `scripts/in-linux-container.sh`. Both builds use Debug, Jolt, zforth, and
disable other script engines. Configure one build with
`-DWF_LIFETIME_DIAGNOSTICS=ON -DWF_ASAN=OFF`; configure another with
`-DWF_LIFETIME_DIAGNOSTICS=OFF -DWF_ASAN=ON`. Combining both modes is rejected:
the registry's retained addresses could otherwise hide leaks from LSan.
Freeze each executable separately because the normal build output path is shared.

Run the focused CTests in the corresponding build directories:

```sh
ctest --test-dir /build/lifetime-check --output-on-failure -R 'lifetime_diagnostics_faults|fps_overlay_layout|debug_listener_reconnect'
ctest --test-dir /build/lifetime-sanitizers --output-on-failure -R lifetime_external_sanitizers
```

Within the container, run each frozen engine with the headless lifecycle helper:

```sh
python3 /src/tests/run_lifetime_headless.py python3 /src/tests/check_engine_lifetimes.py --binary /build/lifetime-check/wf_game-diagnostic --out /build/lifetime-check/checks --level /src/wflevels/qbert_practice-standalone.iff
python3 /src/tests/run_lifetime_headless.py python3 /src/tests/check_engine_lifetimes.py --binary /build/lifetime-sanitizers/wf_game-asan --out /build/lifetime-sanitizers/checks-final --level /src/wflevels/qbert_practice-standalone.iff --sanitizers
```

Repeat with `aquarium_plants-standalone.iff`, a different output directory, and
append `-- --vram-slot-width=1024 --vram-slot-height=512
--vram-perm-width=1024 --vram-perm-height=512`. The helper explicitly enables
leak detection and fatal sanitizer errors.

## Scope and limits

The shared worktree contained unrelated unfinished rendering edits that did not
compile. Validation used `build-docker/lifetime-source/`: committed source plus
the scoped lifetime implementation, preserving the unrelated worktree edits.
This validates that source snapshot, not every current shared-worktree change.

NDK 26.2 ARM32 and ARM64 syntax checks passed for the registry, heap interception
and GLES shim with exceptions/RTTI disabled. No Android APK runtime check was run.
Other script engines and backends were not exercised. Selected core objects are
instrumented; this is not automatic tracking of every C++ constructor. External
sanitizers complement scoped C++ heap and pool tracking, particularly for direct
C allocation in third-party code. GPU byte counts describe requested payload,
not driver residency. Four-frame cycles test teardown, not a long-running soak.
