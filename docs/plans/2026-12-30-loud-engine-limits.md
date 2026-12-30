# Engine limits that stop loudly in every build

**Status:** built and checked on the desktop; all five steps pass. Will approved it on 2026‑12‑30. Not yet in an Android pack.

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

- **Memory.** A larger index range does not make a large level fit. The 10,000-gnome probe ran out of room pool before geometry was shared, and has not been repeated since. That stays in `TODO.md`.
- **Other arbitrary limits.** The order table, mailbox and render-object checks still use 10,000.

## Verification

1. `pytest tests/test_translucent_queue.py tests/test_actor_capacity.py`: below, at and above each limit, with assertions on and off.

    ```
    $ scripts/in-linux-container.sh bash -c '… python3 -m pytest -q tests/test_translucent_queue.py tests/test_actor_capacity.py'
    .......................................                                  [100%]
    39 passed in 61.61s (0:01:01)
    ```

    **PASS.** Before the fix both queue-limit cases failed, and the actor cases did not compile because the checks did not exist.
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
- [ ] **Real target.** Needs an Android pack with this engine.
- [x] **Before and after evidence.** n/a: nothing visible changes.
- [x] **Shared state restored.** Nothing was put on a device.
- [x] **Docs.** This plan.
- [x] **TODO.** The queue item is `[verify T3]`; the actor item keeps its memory question.
- [x] **Commits.** `41dde7e48`, and the commit that records these results, on `2026-new-level`.
- [x] **Cleanup.** The worktree, its builds and the branch are removed after the push.

**Not verified:** Android, and levels at their highest settings or over a long run, where more see-through faces may be drawn.
