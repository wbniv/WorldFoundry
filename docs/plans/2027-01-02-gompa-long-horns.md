# Cloudgate Gompa: long horns beside the prayer wheels, swelling as they sound

**Status:** proposed 2027‑01‑02, waiting for Will. The new position is drafted in the working tree, not built or committed. · **Asked:** "move them out so they also show beside the prayer wheels", then "do slight mesh deformations when the speakers would be producing sound (every 15 minutes?)"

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

Today's horn has rings only at its ends and the start of the bell, so there is nothing in the middle to bend. It needs about ten more rings, roughly 200 triangles per horn. Both horns use the same timing. At rest nothing is recalculated.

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

## Verification

1. The horns are in the picture and uncovered with both clockfaces, at all four quarters and at rest: `python3 -m pytest tests/test_monastery_layout.py` in the container. The horn test must fail on the old position.
2. The bulge travels one way, stays within the chosen size, and is zero whenever the horns are at rest: new tests beside the horn test.
3. The engine's own Forth computes the same values: `python3 tests/verify_monastery_village_forth.py`, 0 mismatches.
4. Desktop captures at :00 (24 s), :15, :30 and :45 with both clockfaces, compared with these wireframes, plus one at night.
5. Frame rate on cast1 at :15, old build against new, three launches each. The new build is no slower than the spread between launches. Restore the Clocks pack and check its hash.

### Checklist

- [ ] **Steps recorded.**
- [ ] **Tests.**
- [ ] **Regression guard.** The horn test fails on the old position (seen 2027‑01‑02: 1 failed, with the prayer wheels) and passes on the new.
- [ ] **Baseline failures.**
- [ ] **Generated files fresh.**
- [ ] **Real target.**
- [ ] **Before and after evidence.**
- [ ] **Shared state restored.**
- [ ] **Docs.**
- [ ] **TODO.**
- [ ] **Commits.**
- [ ] **Cleanup.**

**Not verified:** nothing has been built yet. Installing the result on the TVs waits for Will.
