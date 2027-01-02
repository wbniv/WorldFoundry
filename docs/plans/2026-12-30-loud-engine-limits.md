# Engine limits that stop loudly in every build

**Status:** built and checked on the desktop, where all five steps pass, and run on cast1. Will approved it on 2026‑12‑30. The shipped Clocks pack does not have this engine yet; the next pack built will.

## Why

Some engine limits were checked only by assertions, which release builds leave out. Past the limit, a release build wrote beyond the end of an array and carried on. Other limits were arbitrary round numbers (5,000 and 10,000) that stopped debug builds well before anything was full.

## What changes

```mermaid
flowchart LR
  A[levcomp-rs] -->|more than 32,767 objects| X1[export fails]
  A --> B[Level load]
  B -->|objects + temporary past index 32,767| X2[FatalError]
  B --> C[Room load]
  C -->|object, count or adjacent room out of range| X3[FatalError]
  C --> D[Running]
  D -->|actor list full| X4[FatalError]
  D -->|8,193rd see-through triangle or 65th state in a frame| X5[FatalError]
```

`FatalError` is the engine's existing always-on stop. It prints the message and exits on the desktop and the web, and logs it and aborts on Android and iOS.

| Limit | Before | Now |
|---|---|---|
| See-through triangles a frame (`CompositingBackend`) | 8,192, debug only | 8,192, every build |
| See-through shading states a frame | 64, debug only | 64, every build |
| Actor index (`Int16List`) | under 5,000, debug only | 1 to 32,767, every build: what 16 bits hold, with −1 for a hole |
| Entries in an actor list | under 5,000, debug only | the list's own size, every build |
| `Array` count, capacity and iterator | under 10,000, debug only | the array's own size, debug only (every element access goes through it) |
| Objects in a level, with temporary ones | under 10,000 and under 4,000, debug only | highest index at most 32,767, at load, every build |
| Object numbers, object count and adjacent rooms in a room record | debug only | checked at load, every build |
| Objects at export (`levcomp-rs`) | none: the index wrapped | at most 32,767, or the export fails |

A room's actor list has space for the actors it starts with plus the level's temporary ones. Actors that move in from another room can fill it. That is why adding to a list is checked in every build.

Two faults in the containers came up on the way. `Array::end()` returned the beginning for a writable array, and the writable iterator's `Validate()` was declared but never written, so nothing could use it. `Int16List[0]` failed its range check. All three are fixed.

## Not covered

- **Other arbitrary limits.** The order table, mailbox and render-object checks still use 10,000.

## Under consideration: the spawn limit

**Not approved.** Will, 2027‑01‑03: consider it, and explain how it fits the World Foundry philosophy.

A level says how many extra actors it may have at once in **Number Of Temporary Objects**. When a script, generator or tool spawns one more, `Level::AddObject` finds no free slot. A debug build stops with “Too many temporary objects”. In a release build that check is compiled out, so the engine carries on with an actor that has no index and belongs to no room.

**What the philosophy says** ([coding conventions, section 7](../coding-conventions.md)):

| Principle | What it means here |
|---|---|
| Never hide a fault behind a fallback | Rules out dropping the spawn quietly, or logging it and going on. A release build does something close to that today, by accident |
| Mistakes in level data are found during development, and the data is debugged by the time it ships | Points to **no change**: the debug build already names the fault, and a release build should not pay for checks on finished data |
| The designer owns the numbers in the level | The stop must name the field to raise, and the engine must not grow the list by itself |

**Why this limit may be an exception.** The second principle works when testing a level once shows its faults. A camera target is either there or missing. A spawn count depends on play: how often someone presses a button, or how long a screensaver has run. A level can pass every debug test and go past its limit a week later on a TV. The limits above became always-on for a similar reason, and a full actor list already stops every build with advice to raise this same field.

**The case against.** Stopping means the app closes. On a TV that is worse to look at than an actor that misbehaves, if it misbehaves visibly at all. Nobody has yet seen a released level reach the limit.

**What decides it:**

1. Find the released levels that spawn actors, and the most each can have at once. Scripts can keep their own cap, as Loose cargo does with its six extra crates.
2. If none can reach its limit, leave the engine alone: the debug check is enough, and the philosophy is satisfied as it stands.
3. If one can, fix that level first. Then make the stop always-on, because play and not only data can reach the limit. It would be one `FatalError` in place of the assertion, run once for each spawn.

## How close the levels come

Checked on 2026‑12‑30. Each level's see-through faces were counted from its `.lev` and mesh files, leaving out Mesh mattes, which never enter the queue. No setting can draw more than that. A temporary counter in the engine then measured the peak with every slider at its maximum, for the 33 levels with sliders. Where everything see-through was on screen, the two agree exactly: Blue Shrimp, Crabs, Tide Harbour, Bruegel, Faery Garden and Iceland.

| Level | Ceiling | Measured peak |
|---|---:|---:|
| Jellyfish | 7,982 (13 animals of 614; the slider stops at 12 companions) | 7,982 |
| Walden Pond | about 7,124 (rain and snow never show together) | 3,194 |
| Lionfish | 6,720 | not run at maximum: no sliders |
| Blue Shrimp | 6,528 | 6,528 |
| Crabs | 6,310 | 6,310 |
| Every other level read | 5,888 or less | 1,432 or less |

- Walden Pond was measured in five weathers against no ice, patchy ice and continuous ice, with the other effects turned up. Rain with no ice drew the most.
- Scripts can also fade solid objects, which the file count leaves out. Only Advent, Tide Harbour, the Tourbillon and the two Walden levels do it, on parts too few to matter: the largest is Tide Harbour's skyline, 4,155 triangles, which with everything else there comes to about 5,000.
- Faery Garden and Under the Beech ran out of time at maximum on a busy PC. Their peaks are for part of the run.
- Not counted: `marble-madness-3d-astra`, `snowgoons`, `teleport_regression` and `unloaded_actor_regression` (no `.lev` beside them), and the four Mario levels and `yak_gait_study` (meshes the script could not read). They ran at their defaults without a stop.

## Memory at 10,000 actors

The gnome benchmark was built with 10,000 gnomes (10,015 slots) and run in the release engine. It fits.

| Object pool | Room pool | Gnomes shown | Loads | Result |
|---:|---:|---:|---:|---|
| 10 MB | 48 MB (as authored) | 1 | 1 | stops: the 64 MB engine heap is 7,088 bytes short |
| 10 MB | 40 MB | 1 | 1 | runs |
| 10 MB | 20 MB | 10,000 | 3 | runs |
| 10 MB | 20 MB | 0 | 1 | runs |
| 10 MB | 12 MB, 8 MB | 1 | 1 | runs |
| 10 MB | 5 MB, 1 MB | 1 | 1 | stops: room pool full |
| 7 MB | 20 MB | 1 | 1 | runs |
| 6.2 MB | 20 MB | 10,000 | 1 | runs |
| 5.5 MB | 20 MB | 1 | 1 | runs |
| 4 MB | 20 MB | 1 | 1 | stops: object pool full |

Every stop names its pool. The earlier failure, a 193,136-byte allocation in a 48,000,000-byte room pool, came from each gnome holding its own geometry. Shared geometry removed it. A level this size has to ask for a smaller room pool, because the engine heap is 64 MB on Android too. The shipped benchmark stays at 0–4,000 gnomes. Frame rate at 10,000 was not measured.

`wflevels/beech_bench/generate.py` no longer built: the gnome data gained a fourth value for each part. That is fixed.

## On cast1

2026‑12‑30. Both Android libraries were built from `b56dd8f0e` and pass all 16 checks of the release gate. They were
swapped into a copy of the shipped Clocks pack `466f4a05`, cut down to five levels. Each level ran for 20 seconds and
drew its picture; none stopped.

| Level | Job | Presented |
|---|---|---|
| Walden Ducks | J‑87c20c1c6e8f | 31.3 fps |
| Walden Pond | J‑3065d1df3eb6 | 30.0 fps |
| Tide Harbour | J‑24b6ccb5124f | 31.0 fps |
| Cuckoo Village | J‑b1f8eb232a07 | 30.0 fps |
| Triple-axis Tourbillon | J‑adfed6b27191 | 44.8 fps |

The full 339 MB pack with this engine would not install over the shipped one: cast1 answered
`INSTALL_FAILED_INSUFFICIENT_STORAGE` five times. Replacing one full pack with another needs a small pack in between,
which frees the room; the five-level pack (81 MB) went on, and the full one went back over it.

## Verification

1. `pytest tests/test_translucent_queue.py tests/test_actor_capacity.py`: below, at and above each limit, with assertions on and off.

    ```
    $ scripts/in-linux-container.sh bash -c '… python3 -m pytest -q tests/test_translucent_queue.py tests/test_actor_capacity.py'
    .......................................                                  [100%]
    39 passed in 61.61s (0:01:01)
    ```

    **PASS**, and again on 2026‑12‑30 with the benchmark fix (39 passed in 54.58s; cargo 27 passed). Before the fix both queue-limit cases failed, and the actor cases did not compile because the checks did not exist.
2. `cargo test` in `wftools/levcomp-rs`.

    ```
    $ scripts/in-linux-container.sh cargo test --manifest-path wftools/levcomp-rs/Cargo.toml
    test result: ok. 27 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.05s
    ```

    **PASS.**
3. The engine builds as Release and with assertions, and passes `--memory-test`.

    ```
    Release:     [452/452] Linking CXX executable /build/wf-game/src/engine/wf_game
                 memory pool-array test: 0 failure(s)      rc 0
    Assertions:  [456/456] Linking CXX executable /build/wf-game-dbg/src/engine/wf_game
                 memory pool-array test: 0 failure(s)      rc 0
    ```

    **PASS.** Six levels, with the largest among them, also run for 60 frames in the assertions build: wind_orchard, faery_garden, aquarium_jellyfish, marble-madness-3d-astra, triple_axis_tourbillon, gnome_cuckoo_village.
4. Every built standalone level runs in the release engine without reaching a limit.

    ```
    $ wf_game --frame-step-smoke=120 --cycles=1 -L/levels/<level>-standalone.iff      (95 levels)
         88 0
          7 1
    the 7: "LoadTexture: 1024x1024 texture does not fit its 256x256 VRAM slot" (one says 1024x512)
    $ the same 7 with --vram-slot-width=1024 --vram-slot-height=1024 --vram-perm-width=2048 --vram-perm-height=2048
    rc 0, seven times
    ```

    **PASS.** The seven stopped on an older check, for launch options the first run left out. This covers 120 frames of each level at its default settings, not every setting or a long run.
5. A level with a damaged object number stops with the message in the release engine.

    ```
    == good rc 0
    == bad-object rc 1
    Fatal Error: bad level data in room 0: object is 16, outside 0 to 10
    == bad-count rc 1
    Fatal Error: bad level data in room 0: object count is 20, outside 0 to 11
    == bad-adjacent rc 1
    Fatal Error: bad level data in room 0: adjacent room is 99, outside 0 to 0
    ```

    **PASS.**

### Checklist

- [x] **Steps recorded.** All five.
- [x] **Tests.** 39 in pytest and 27 in cargo, in the Linux test container.
- [x] **Regression guard.** `test_queue_limits_stop_every_build` failed before the fix.
- [x] **Baseline failures.** None in these suites.
- [x] **Generated files fresh.** n/a: no generated file changes.
- [x] **Real target.** Five levels on cast1 with this engine, see [On cast1](#on-cast1).
- [x] **Before and after evidence.** n/a: nothing visible changes.
- [x] **Shared state restored.** cast1 has its Clocks pack back (`466f4a05`, hash read from the device) and the same 422 saved values as before.
- [x] **Docs.** This plan.
- [x] **TODO.** The queue item is `[verify T3]`; the actor memory item is done.
- [x] **Commits.** `41dde7e48`, and the commit that records these results, on `2026-new-level`.
- [x] **Cleanup.** The worktree, its builds and the branch are removed after the push.

**Not verified:** a stop set off on purpose on Android (the messages are in both libraries, and the stop itself is the one Android already uses); the other Clocks levels on cast1 with this engine; the 64-bit library on a device.
