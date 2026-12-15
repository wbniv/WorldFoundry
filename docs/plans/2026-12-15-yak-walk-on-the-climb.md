# Yaks that really walk: hooves pinned to the ground on every trip

**Status: done.** Will watched it on cast1: "they look ok". Follows the [yak gait study](2026-12-03-yak-gait-study.md).

## Why

Will, 2026‑12‑15: "now that i look at them closer, they sure still look slidey to me (better than before, yes, but still not correct). am i right?" He is. The study's fix holds for a yak walking straight ahead. The village's yaks do more than that, and the tests only looked at the stable yak and one straight stretch of the bridge. Measured over a quarter of an hour, while visible:

| Fault | Planted hoof slides | Cause |
|---|---|---|
| Return trips (caravan outbound, pack yak down) | median 83 to 91 cm a step | distance counts down, so the legs step backwards under a yak walking forwards; since layout 2, `18fca127c`, 2026‑12‑03 |
| Bends | up to 60 cm | the legs are fixed to the body's heading, so all four hooves swing round with it |
| Pace | none, but the legs whirr | the caravan walks at 0.8 m/s; the gait was worked out for 0.43 m/s |

## What changes

```mermaid
flowchart TD
    T["time in the quarter"] --> U["u: metres walked, out and back<br/>0 to 2L, only ever rising"]
    U --> B["body: place and heading at u"]
    U --> N["each leg: which stance is it in?"]
    N --> A["that stance's fixed spot:<br/>the hip's place at mid-stance"]
    N -->|"in the air"| S["glide from the last spot to the next"]
    A --> L["leg: pitch and roll<br/>from hip to hoof"]
    S --> L
    B --> L
```

1. **One journey coordinate.** A trip there and back is one distance `u` that only rises, so the gait never runs backwards.
2. **A planted hoof is a fixed point in the world,** not an offset from the body. The leg pitches and rolls to reach it. On a straight this gives exactly the old walk.
3. **Pace 0.4375 m/s** for the caravan and the pack yak. The crossings start at 35, 325 and 610 s of each quarter so that they still end before the hour show. The pack yak sets out at 230 s, not 330 s, or the villager coming down would walk into it.
4. **The body's rise is tied to the steps,** as the stable yak's already is.

5. **Corners a yak can take.** The sharp corners in the stable corridor and outside the byre are rounded, and a yak leaving its stall turns the short way round. Before, the caravan spun 270 degrees.
6. **The camera.** The slower caravan moved the bridge shot to moments when the camera would have flown through the hall; the build's clearance check stopped it. `BRIDGE_SHOT` now uses times that a map of the whole lap showed to be clear, and the move to the gate starts 4 s earlier. Closest: 3.17 m.

All 16 legs share one zForth word (`clockexpr.routine`), so the director keeps 25.7 KB of its dictionary; with a copy for each leg it was 7.2 KB.

No engine change. The walk has no visible surface beyond the level itself, so there is no mockup; the [poster](2026-12-15-yak-walk-poster.md) shows the intended movement.

## Not changed

The legs stay rigid, with no knee: a knee needs four more actors for each yak, and cast1's frame rate is already low. People's legs still swing as simple pendulums.

## Verification

1. `python3 wflevels/monastery_village/timeline.py`: every visible route yak, whole quarter, both ways, bends included: no planted hoof moves.

    ```text
    $ python3 wflevels/monastery_village/timeline.py
    timeline selftest: OK (closest dancers 2.40 m; dial 10.5 % of picture height; camera moves at most 3.13 m/s; planted hooves slide at most 0.0000 mm/s (stable yak), 0.0000 mm in 4642 steps on the routes; the stable yak walks out in 8.0 s at 0.40 m/s, peak 0.60 m/s, shortest swing 0.38 s, and back in 6.5 s, shortest swing 0.31 s)
    ```

    PASS

2. Mutation: run the same check on the old legs; it fails.

    Measured on the old legs before the change (median, worst slide of a planted hoof): caravan outbound 90.9 cm, 136.8 cm; pack yak down 82.9 cm, 104.0 cm. The test now alters the new legs both ways and must notice:

    ```text
    $ pytest -v tests/test_monastery_yak_walk.py
    tests/test_monastery_yak_walk.py::test_a_planted_hoof_stays_put[span0] PASSED [ 20%]
    tests/test_monastery_yak_walk.py::test_a_planted_hoof_stays_put[span1] PASSED [ 40%]
    tests/test_monastery_yak_walk.py::test_legs_running_backwards_are_noticed PASSED [ 60%]
    tests/test_monastery_yak_walk.py::test_hooves_that_turn_with_the_body_are_noticed PASSED [ 80%]
    tests/test_monastery_yak_walk.py::test_the_pace_is_the_one_the_gait_was_worked_out_for PASSED [100%]
    ============================== 5 passed in 7.07s ===============================
    ```

    PASS

3. The Forth VM agrees with the model, and the dictionary still fits.

    ```text
    $ python3 tests/verify_monastery_village_forth.py; python3 tests/forth_dict_usage.py
    5881 frames; worst position 0.930 mm, rotation 9.00e-05 rev, fin-deform 4.76e-05; 0 mismatches
    dictionary: 2118 bytes before the director, 105362 after; director 103244 bytes; 25710 of 131072 left
    ```

    PASS

4. Level build, camera clearance and the monastery tests pass.

    ```text
    $ bash wflevels/monastery_village/build.sh
    Whole-hour camera: 3.17 m closest outside the hour show, at 10:18:01; hours (10, 11, 22, 23)
    Yak head clearance: 1.80 m from the camera at its closest (hour 12, 1.2 s); near plane 1.0 m
    Journey clearance: 1.29 m minimum eye distance; 42642 near-plane samples clear
    $ pytest -q tests/test_monastery*.py tests/test_gompa*.py tests/test_yak_gait_study.py
    153 passed in 283.98s (0:04:43)
    ```

    PASS

5. Look at the yaks in the running level, then on cast1.

    Desktop engine: [the caravan walking home over the bridge](2026-12-15-yak-walk-on-the-climb/caravan-home.mp4), 33 frames a tenth of a second apart. Standing hooves keep to their planks. PASS

    cast1, with the Clocks app built from `d5eac20ea`: Will, "they look ok". PASS

### Checklist

- [x] Tests: new `tests/test_monastery_yak_walk.py`; 153 passed
- [x] Baseline failures: 6 in `test_clock_dependencies.py`, from a folder missing in the sparse checkout
- [x] Generated files: the level rebuilt
- [x] Real target: cast1, watched by Will
- [x] Evidence pasted under each step
- [x] Shared state restored: n/a, no device was used
- [x] Docs: this plan, the poster
- [x] TODO
- [x] Commits merged to `2026-new-level` (`cfcc50707`); the rebuilt level is byte-identical to the checked one, 172 tests passed
- [ ] Cleanup: worktree

**Not verified:** from the side, the fur hides most of each leg, so a lifted hoof shows only briefly. The herder's and villagers' feet were not measured.
