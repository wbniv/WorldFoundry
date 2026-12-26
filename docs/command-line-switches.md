# WorldFoundry Engine — Command-Line Switches

```
wf_game {switches} [level#]
```

`level#` — starting level number (integer); selects from `cd.iff`.

## Switches

| Switch | Condition | Description |
|--------|-----------|-------------|
| `-h`, `-help`, `--help` | `SW_DBSTREAM` | Print help and exit |
| `-l N` | unavailable | Legacy documented spelling; use positional `level#` |
| `-L<path>` | always | Override level file path |
| `-zb` | parsed legacy flag | No active renderer reader; unavailable in Runtime Options |
| `-zs` | parsed legacy flag | No active renderer reader; unavailable in Runtime Options |
| `--no-fps` | always | Hide the default bottom-right frame-rate number (one decimal place) |
| `--open-form[=Sheet]` | always | Open the level's settings form once the level runs, on the named sheet or the first one. For measuring or picturing the form without pressing buttons. If the level has no single form with that sheet, the engine says so and exits with status 2 |
| `-rateN` | always | Simulate fixed frame rate of N Hz |
| `-nologo` | unavailable | Legacy documentation; no active parser branch |
| `-sound` | unavailable | Legacy documentation; no active parser branch |
| `-cd` | unavailable | Legacy documentation; no active parser branch |
| `-lmalloc` | debug | Use linear malloc instead of C runtime malloc |
| `-record_tga` | unavailable | Legacy documentation; no active parser branch |
| `-f` | `DESIGNER_CHEATS` | Print frame rate |
| `-joy<filename>` | `JOYSTICK_RECORDER` | Play back joystick input from file |
| `-profmemload` | `DO_PROFILE` | Profile memory usage during load |
| `-profmainloop` | `DO_PROFILE` | Profile CPU usage during main loop |
| `-breaktime=<t>` | `DO_DEBUGGING_INFO` | Break into debugger at wall-clock time `t` |
| `-paranoid` | unavailable | Legacy documentation; no active parser branch |
| `-width=N` / `-height=N` | Linux (X11), web | Window size in pixels — and, with `-record_video` / `WF_GAME_SCREENSHOT_PPM`, the capture size (default 640 × 480). Parsed by the platform layer (`hal/linux/platform_init.cc`); since 2026‑09‑19 the game parser recognises them too (before that `-height=` was mistaken for `-h` and exited with usage). |
| `-xpos=N` / `-ypos=N` | Linux (X11) | Window position |
| `-fullscreen` / `-window` | Linux (X11) | Fullscreen at the screen's size (`_NET_WM_STATE_FULLSCREEN`; `-width/-height` still override the capture size) / windowed |
| `--vram-width=N` | always | Total VRAM box width (default 8192) |
| `--vram-height=N` | always | Total VRAM box height (default 8192) |
| `--vram-slot-width=N` | always | Transient texture slot width (default 256) — raise for textures > 256² (e.g. 1024 for moon Site 01) |
| `--vram-slot-height=N` | always | Transient texture slot height (default 256) — raise for textures > 256² |
| `--vram-perm-width=N` / `--vram-perm-height=N` | always | Permanent texture page limit (default 8192) |

> **High-res textures:** this applies to levels cooked without their page sizes (`VRPG`); for later
> cooks the engine sizes the slots from the level and these switches are upper limits. In an older
> level a texture wider/taller than the transient slot (256²)
> aborts at load (`texture.cc:88`). Size `--vram-width/height` and
> `--vram-slot-width/height` to fit — see `task run-moon` and the
> [level-design troubleshooting note](level-design-troubleshooting.md). Not
> web-specific; native needs the same switches.

## Headless / CI switches

These drive `wf_game` without a window or a human, and are what the `ctest`
targets and the mobile/desktop CI workflows invoke. All exit with a status code
so a red is detectable (`0` = pass).

| Switch | Available | Meaning |
|---|---|---|
| `--frame-step-smoke=N` | always | Load the `-L` level, step `N` frames, unload. Requires `-L<path>`. The engine's main smoke test. |
| `--cycles=M` | always | Run the `--frame-step-smoke` load/step/unload sequence `M` times (default 1). Catches teardown and re-entry bugs that a single cycle hides. |
| `--memory-test` | always | Allocator self-check only (`memory/pooltest.cc`) — no level, no window, no assets. Exits with the failure count. Pins the invariant that a WF pool array carries **no** compiler array cookie, so the `MEMORY_NEW_ARRAY` / `MEMORY_DELETE_ARRAY` pair stays correct on every ABI (see [BUGS.md](BUGS.md), 2026‑09‑20). |
| `--wfmut-smoke` | `WF_DEBUG_BRIDGE` or `WF_ENABLE_EDITOR` | Run the mutation-API smoke suite against the loaded level; exits with the failure count. |
| `--wfmut-thread-test` | `WF_DEBUG_BRIDGE` or `WF_ENABLE_EDITOR` | Cross-thread death-test — expected to abort inside the X5 guard. |
| `--debug-port N` | `WF_DEBUG_BRIDGE` | Debug-bridge listen port (default 7777). `0` disables the bridge. |
| `--debug-bind ADDR` | `WF_DEBUG_BRIDGE` | Debug-bridge bind address (default `127.0.0.1`). |
| `--debug-print-actors` | `DO_TEST_CODE` | Dump the actor table after level load. |
| `--editor` | `WF_ENABLE_EDITOR` | Start the collaborative editor instead of the game. |
| `-record_video` | `DESIGNER_CHEATS` | Capture frames to video (size from `-width`/`-height`). |

> **The double dash is required on this group, not stylistic.**
> `ParseCommandLine` (`wfsource/source/game/main.cc`) matches on `argv[i]+1` —
> one leading character is already consumed — against a pattern that itself
> starts with `-`. So `--memory-test` runs the test and `-memory-test` silently
> does not (verified: the single-dash form produces no test output and falls
> through to the single-letter fallbacks). The older switches in the table above
> take one dash; these take two.

## Environment variables

| Variable | Effect |
|---|---|
| `WF_WALL_CLOCK=[YYYY-MM-DDT]HH:MM:SS[.mmm][+HH:MM\|-HH:MM\|Z][@rate]` | Desktop only. Starts the date and time of day that the `WALL_HOUR`, `WALL_MINUTE`, `WALL_SECOND`, `WALL_DAY` and `WALL_UTC_OFFSET` system mailboxes (1922 to 1926) report, and runs it at `rate` times real time (default 1; `@0` freezes it; `@600` runs ten minutes a second). A missing date means today's and a missing offset means this machine's own; years 2000 to 2099. `WALL_DAY` is whole calendar days since 2000-01-01 (that day is 0, 2026-11-21 is 9821) and `WALL_UTC_OFFSET` is local time minus UTC in minutes (Bangkok is 420), so for example `WF_WALL_CLOCK=2026-11-21T10:08:22+07:00@0` freezes Bangkok at that moment. All five are latched together once a frame, so a script never sees a new day beside an old hour. Without the variable the mailboxes follow the device's clock in its time zone. A malformed value stops the engine at start-up with exit status 2 and a message; it is never ignored. Android has no override. Plans: [Minute Machine](plans/2026-11-21-sixty-second-chain-reaction.md#engine-the-wall-clock) (time of day), [Tide Harbour](plans/2026-11-21-tide-harbour-clock.md#engine-changes-needing-permission) (date and offset). Tests: `task test-wall-clock`, `tests/test_wall_clock.py`. |

## Stream Redirection

Three families of debug output streams can be redirected independently.
Each takes the form `-X<initial><output>` where:

- **`-p`** — platform/standard streams
- **`-s`** — game streams
- **`-l`** — library streams

### Stream initials

**Standard (`-p`):**

| Initial | Stream | Default |
|---------|--------|---------|
| `w` | warnings | stderr |
| `e` | errors | stderr |
| `f` | fatal | stderr |
| `s` | statistics | null |
| `p` | progress | null |
| `d` | debugging | null |

**Game (`-s`):**

| Initial | Stream | Description |
|---------|--------|-------------|
| `a` | `cactor` | actor system |
| `f` | `cflow` | game flow |
| `l` | `clevel` | level system |
| `t` | `ctool` | tool set code |
| `e` | `ccamera` | camera code |
| `n` | `cframeinfo` | frame info |

**Library (`-l`):**

| Initial | Stream | Description |
|---------|--------|-------------|
| `m` | `cmem` | memory system |
| `A` | `casset` | asset ID system |
| `g` | `cgfx` | graphics system |

### Output targets

| Output | Description |
|--------|-------------|
| `n` | null (discard) |
| `s` | stdout |
| `e` | stderr |
| `m#` | monochrome display window # |
| `f<filename>` | write to file |

**Example:** `-sas` routes the actor stream to stdout.

## `wf-edit` (editor) switches

The `wf-edit` editor has its own switches, distinct from the engine's above: `--level=<name>`, `--leveltree=<name>`, `--room=<id>` (join a voice + video call), `--frames <N>` and `--screenshot <path>` (headless — **these take a space, not `=`**), and `--select=<N>`. See the [wf-edit user manual](wf-edit-manual.md#running-wf-edit) for the full option table plus the headless automation env-vars.

## Baseline Runtime Options

The baseline's **Runtime settings** owner carries the Runtime Options sheet, once.
The engine reads the cooked RPRP catalog and snapshots process state when the
editor opens. Runtime values are process-wide: every owner that carries the sheet
shows the same values (the descriptor-gallery test fixture checks this with two). Apply changes supported values,
Cancel discards them, and stale process snapshots are rejected.

Show FPS and the fixed simulation clock are live controls. The rate is bounded
from 1 to 1000 Hz and uses the existing slider; presentation rate is independent.
Frame and script profiling can be enabled once when supported. An active
profiler becomes read-only because stopping is not implemented. Debug-stream
redirection is conditional on SW_DBSTREAM; available targets are null, stdout,
stderr, and files only when DO_DEBUG_FILE_SYSTEM is enabled. Preparation errors
retain existing sinks. Current CMake configurations disable debug file output.

Renderer, surface, allocator, connection and launch options are focusable
read-only rows. They show effective values where an accessor exists and
"unavailable" otherwise, with focused help explaining the limit. The generated
[option inventory](../wflevels/baseline/runtime-options.json) lists stable IDs,
parser spellings, capabilities and adapters. It includes legacy options as
unavailable and excludes the six plant launch overrides from the baseline sheet.

The six `--plant-seed`, `--plant-age`, `--plant-speed`, `--plant-texture`,
`--plant-sway` and `--plant-water` interfaces are removed. Stale `--plant-*`
arguments fail with an explicit migration error. No replacement launch aliases
or plant environment overrides are provided.

`--property=Schema.Key=Value` (repeatable) is the generic launch override. It
sets a field of every object whose actor type is `Schema` each time a level
loads, before any script runs, including read-only fields; `Key` is the field
key (the OAS field name), for example
`--property="PlantedTankSettings.Growth speed=6"`. A schema the level lacks is
skipped; an unknown key or an invalid value logs
`PROPERTIES launch-override rejected: …` and keeps the cooked value. Hosts such
as the screensaver fill the same table through `wfprops::launchOverrides()`
([plan](plans/2026-10-21-planted-tank-screensaver.md), Phase 2c).

Plant values come from the level's `PlantedTankSettings` actor. Seed is in the
range 0–2,147,483,647. Water type, growth speed, textures, sway and the
screensaver's Hold seconds can be changed live. Initial age and random-entry
policy are authored, read-only entry settings. Defaults retain random entry,
age zero, freshwater, 1x growth, textures and sway. Seed or water changes on
Apply regenerate at age zero; speed, texture and sway changes do not reset
growth. Cancel retains committed values.

Profiling recipes use [plant_settings_actor.py](../scripts/plant_settings_actor.py)
to update the actor in a compiled level while preserving unrelated level data.
