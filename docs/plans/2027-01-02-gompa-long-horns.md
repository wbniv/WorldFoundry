# Cloudgate Gompa: long horns beside the prayer wheels, swelling as they sound

**Status:** built 2027‑01‑02, Will agreed to all three suggestions. In the Clocks app on cast1 and cast2. · **Asked:** "move them out so they also show beside the prayer wheels", then "do slight mesh deformations when the speakers would be producing sound (every 15 minutes?)"

I read "the speakers" as the two long horns.

## What you get

1. **The horns show beside either clockface.** They stand on the corners of the hall roof, outside the prayer wheels.
2. **They swell while they sound.** A slight bulge runs from the mouthpiece to the bell every 1.2 s, and the bell flares as it arrives.
3. **They sound every 15 minutes.** Today it is only :00 and :15; this adds :30 and :45.

[![Before and after at the quarter past, and at rest](2027-01-02-gompa-long-horns/before-after.png)](2027-01-02-gompa-long-horns/before-after.html)

These wireframes are drawn from the level's own meshes and cameras, with hidden lines removed. The performers are left out.

## Why it needs doing

The prayer wheels became the default clockface on 2026‑12‑25. Their rack stands 1.65 m in front of the tower and is 13.8 m wide, and the horns were placed for the dial. At rest they are behind the rack. Played out, only the ends clear it.

Two more things turned up while drawing this:

- **The hour show hides its own horns.** They fold away from 20 s to 22 s, just as the camera pulls back from the yak far enough to see them.
- **Moving them sideways is not enough.** The cameras look up from the courtyard, so the rack's lower rail would still cover them. They have to go up as well.

## The new position

[![With the dial, and a side view of the sightline](2027-01-02-gompa-long-horns/dial-and-side.png)](2027-01-02-gompa-long-horns/dial-and-side.html)

| | Now | Proposed |
|---|---|---|
| Distance from the tower's centre line | 4.0 m | 6.95 m |
| Height of the horn | 26.3 m | 27.5 m |
| Depth | level with the rack | 1.5 m further back, behind the rack |
| Held up by | nothing | a carved red and gold stand on the hall roof |
| Turns on | its mouthpiece | the stand, so it never lifts off its cradle |

The length (5.2 m), the slide out and the 22° lift stay as they are.

## When they sound

[![The horns in all four quarter shows](2027-01-02-gompa-long-horns/quarters.png)](2027-01-02-gompa-long-horns/quarters.html)

| Quarter | Scene | Horns today | Proposed |
|---|---|---|---|
| :00 | Yak, dancers, drums | 0 to 22 s | 0 to 28 s, so they still sound when the camera reaches them |
| :15 | The horns | 0 to 7.5 s | the same |
| :30 | Drummer and cymbals | at rest | 0 to 7.5 s, behind the drummer |
| :45 | Solo dancer | at rest | 0 to 7.5 s, behind the dancer |

The level has no audio, so the swell shows when the horns *would* sound. If sound is added later, the same timing can drive it.

```mermaid
stateDiagram-v2
    [*] --> Rest
    Rest --> Out: a quarter begins
    Out --> Sounding: fully out
    Sounding --> Sounding: a swell every 1.2 s
    Sounding --> In: the call ends
    In --> Rest: back on the stand
```

## The swell

[![The horn's swell, with a slider for its size](2027-01-02-gompa-long-horns/pulse.png)](2027-01-02-gompa-long-horns/pulse.html)

**Move the slider to choose the size.** I propose 12 %: about 2 cm on the tube and 6 cm on the bell. At the shows' distance that is subtle on the tube and visible at the bell.

The engine already bends meshes this way for the lava lamp and the Japanese maple, so no engine change is planned. Each horn gets six stored shapes, one for each place the bulge passes. The director fades from one to the next.

```mermaid
flowchart LR
    A["Clock: quarter and second"] --> B["timeline.py:<br/>how far out, where the bulge is"]
    B --> C["Six shape weights"]
    C --> D["Engine morph deformer"]
    E["town.py: horn with more rings"] --> F["generate.py:<br/>six shapes in the mesh file"]
    F --> D
    D --> G["Horn on screen"]
    B --> H["VM test: same weights in zForth"]
```

Today's horn has rings only at its ends and the start of the bell, so there is nothing in the middle to bend. It gets a ring at each of the bulge's six places. Both horns use the same timing. At rest nothing is recalculated.

## Steps

1. **Position.** `HORNS` in [`layout.py`](../../wflevels/monastery_village/layout.py); the stands and the new pivot in [`town.py`](../../wflevels/monastery_village/town.py).
2. **Timing.** All four quarters, and a longer window on the hour, in [`timeline.py`](../../wflevels/monastery_village/timeline.py). The show itself ends at 24 s, so the horns get a window of their own.
3. **Swell.** More rings, and the six shapes through [`mrph_chunk.py`](../../wftools/wf_blender/mrph_chunk.py). [`clockexpr.py`](../../wflevels/clock_common/clockexpr.py) gains one statement for the morph call, and the VM test learns to record it.
4. **Build and ship files.** Version 1.4.0, README, the picker preview if the horns show in it.

**One risk.** This deformer also sets the horn's colours, and it was made for meshes that are not lit by the sun. Step 3 starts with one horn in the engine, by day and by night. If its shading changes, I will make the bell a separate piece that grows and shrinks instead. That loses the travelling bulge but keeps the flare.

## Your decisions

| | Question | I suggest |
|---|---|---|
| 1 | Sound at all four quarters? | Yes |
| 2 | How big is the swell? | 12 % |
| 3 | Keep the horns out until 28 s on the hour? | Yes |

No settings or controls change, so there is no interface design review.

## Built, 2027‑01‑02

![Engine frames: all four quarters with the prayer wheels, the dial, night, and at rest](2027-01-02-gompa-long-horns/engine-frames.png)

Real frames from the desktop engine: :15, :30, :45 and :00 with the prayer wheels, then :15 with the dial, :15 at night, and at rest.

Two faults in the old horns came to light and are fixed, each with a test:

- **They drooped.** The tilt had the wrong sign, so the horns pointed down when they should have lifted. The wireframes show them lifting, and now the level does too.
- **The right-hand horn was inside out.** Its faces pointed inwards, so the camera saw into it.

The risk did not come true: the morph keeps the horn's own colours by day and by night, so the travelling bulge stays.

## Verification

1. The horns are in the picture and uncovered with both clockfaces, at all four quarters and at rest: `python3 -m pytest tests/test_monastery_layout.py` in the container. The horn test must fail on the old position.

    ```
    1 passed, 34 deselected in 145.37s    (-k no_walker_passes)
    34 passed, 1 deselected in 205.38s    (-k "not no_walker_passes")
    ```

    **PASS.** On the old position: 1 failed, hidden by `WheelRack`.
2. The bulge travels one way, stays within the chosen size, and is zero whenever the horns are at rest: new tests beside the horn test.

    ```
    n  s-dur weights (HornL, desktop engine, one run)      bell's gold pixels at 1280 x 720
    2  0.20  [0, 0, 0, 0, 0.25, 0.91]                      819
    6  0.40  [0, 0, 0, 0, 0, 0]                            703
    ```

    **PASS.** `test_the_long_horns_swell_from_mouthpiece_to_bell_as_they_sound`, and seen in the engine: the bell grows and settles.
3. The engine's own Forth computes the same values: `python3 tests/verify_monastery_village_forth.py`, 0 mismatches.

    ```
    5970 frames; worst position 0.930 mm, rotation 9.00e-05 rev, fin-deform 4.76e-05; 0 mismatches
    ```

    **PASS.**
4. Desktop captures at :00 (24 s), :15, :30 and :45 with both clockfaces, compared with these wireframes, plus one at night.

    **PASS for what was shot:** the prayer wheels at all four quarters, at night and at rest, and the dial at :15 (picture above). The dial at the other quarters was checked by test 1 only.
5. Frame rate on cast1 at :15, old build against new, three launches each. The new build is no slower than the spread between launches. Restore the Clocks pack and check its hash.

    The hour show replayed every minute ([`cast1_probe.sh`](2027-01-02-gompa-long-horns/cast1_probe.sh)), 20 windows of 5 s per launch:

    ```
    old  J-6ffb8f6ac2bf  median 26.5 fps  32.57 ms CPU
    new  J-9742ad100bc7  median 24.9 fps  34.92 ms CPU
    old  J-6c129417215a  median 26.0 fps  33.48 ms CPU
    new  J-b3c72b356d4d  median 25.5 fps  34.53 ms CPU
    old  J-345c7616c326  median 26.2 fps  33.02 ms CPU
    ```

    **FAIL on the first build:** about 1.2 ms a frame slower, from reshaping and redrawing 13 rings of 10 sides. The horns now have 7 rings of 8 sides:

    ```
    new  J-60a296239d5e  median 27.3 fps  31.85 ms CPU
    old  J-dfc59664c260  median 27.3 fps  31.80 ms CPU
    new  J-25da3106b33d  median 27.0 fps  32.46 ms CPU
    new  J-f493870c9a83  median 25.8 fps  33.45 ms CPU
    ```

    **PASS with the lighter horns:** 32.6 ms on average over three launches, against 32.7 ms over the old level's four. The hour show is under 30 fps on cast1 with either. Clocks pack restored, hash `8af23968…` confirmed (`J‑8cdf15dc5166`).

### Checklist

- [x] **Steps recorded.** Steps 1 to 5 above.
- [x] **Tests.** Layout 35, other Gompa and Clocks files 180 passed; VM 0 mismatches over 5,970 frames.
- [x] **Regression guard.** The horn test fails on the old position (seen 2027‑01‑02: 1 failed, with the prayer wheels) and passes on the new.
- [x] **Baseline failures.** `test_clock_dependencies.py` failed from 2027‑01‑02’s move of `texture_geometry.py`; fixed here.
- [x] **Generated files fresh.** `task build-clocks-apk` rebuilt every clock. Thirteen others changed, only in their sky domes’ texture positions (the seam fix in `8b14978a6`).
- [x] **Real target.** The new Clocks pack, hash `74a00fcf…`, is confirmed on cast2 (`J‑90c2e8a698a9`) and cast1 (`J‑38eab0c49807`). cast1 first refused it twice for lack of storage, until a smaller test build was put in its place. Its check then ended early because the screensaver, already the new version, started over the test.
- [x] **Before and after evidence.** The wireframes and `engine-frames.png`.
- [x] **Shared state restored.** cast1 has the Clocks pack it had before the runs, and its screensaver wait is back to 1 minute.
- [x] **Docs.** The level’s README and this plan.
- [x] **TODO.** Moved to Done.
- [x] **Commits.** `3c4e4c170`, `2cab93746` and this one.
- [ ] **Cleanup.**

**Not verified:** the horns’ look on a TV by eye (the swell is about 2 pixels across the bell at 720p). The dial at :00, :30 and :45 was tested but not photographed.
