# Yak gait study

**2026‑12‑03.** Will: "make a new 'study' by placing the camera and recording". A small standalone level, in the manner of [`flag_spike`](../../wflevels/flag_spike/generate.py), that shows Cloudgate Gompa's caravan yak walking with its four independent legs (commits `150847bc4`, `8faa3d1c8`), filmed in the real engine so the gait can be seen moving. TODO: the Cloudgate Gompa item in [TODO.md](../../TODO.md) (its "articulated legs" thread); parent plan [2026‑12‑02 Himalayan monastery](2026-12-02-himalayan-monastery-cuckoo-village.md).

## Design

- **The village's gait, imported, not copied.** [`gait.py`](../../wflevels/yak_gait_study/gait.py) imports `wflevels/monastery_village/timeline.py` and calls its `yak_legs` on a one-programme clockexpr director, as the village does. The same statement list is the Python reference (`frame`) and the zForth director (`script`); [`verify_yak_gait_study_forth.py`](../../tests/verify_yak_gait_study_forth.py) runs the director in the engine's VM against it (HOWTO T4).
- **The village's yak.** `generate.py` builds `CaravanYak0` through the village's `town.walker_yak` and `town.yak_legs` (the same name seeds the same fur), with the village's yak sheet and materials.
- **A seamless loop from the clock.** The yak walks at 0.4375 m/s (a 1.6 s cycle per 0.70 m stride, near the caravan's 0.434 m/s; until the planted-hoof fix below it was 0.42 m/s, a 3.6 s cycle per 1.5 m stride), crosses a 6.3 m track (nine strides) in 14.4 s and jumps back. The camera tracks it and the ground repeats every stride, so the footfalls and the ground repeat exactly; the lane runs wall to wall so its ends never show. The shots alternate lap by lap, side-on then three-quarter front, so in the running level the jump always falls on the cut; 28.8 s divides the hour.
- **A ground that measures.** Stripes of a quarter stride (17.5 cm; 25 cm before the fix) in two tones and a red marker every stride, so a planted hoof's slide shows.
- **Rejected:** a treadmill (the yak fixed, the ground scrolling under it). It needs a moving ground actor and shows nothing the tracking camera does not. Also rejected, recording on a Chromecast: `chromecast:record` takes only registered apps, and a study does not belong in a shipped bundle.

```mermaid
flowchart LR
    W["Wall clock<br/>mm*60 + ss"] --> G["gait.py programme"]
    V["monastery_village/timeline.py<br/>yak_legs, STRIDE, DUTY, LIFT"] --> G
    G -->|frame| R[Python reference and self-test]
    G -->|script| D[zForth director]
    R -.->|VM test compares| D
    D --> Y["CaravanYak0 body"]
    D --> L["Four leg models<br/>FL FR RL RR"]
    D --> C["Camera, cs_wide, LookAt<br/>side or three-quarter"]
```

## Recording

The engine's wall clock follows real time (`wallclock.hp`), and stepping the engine over the debug bridge does not step it, so one running engine cannot be shot at exact clock instants. [`capture.py`](../../wflevels/yak_gait_study/capture.py) runs **one engine per frame** with the clock frozen at that instant (`WF_WALL_CLOCK=10:MM:SS.mmm@0`), waits until the yak and camera report the reference pose, takes the screenshot, and runs six engines at once in the Linux container under xvfb. ffmpeg then cuts the frames on the host (neither container image has ffmpeg).

```mermaid
sequenceDiagram
    participant C as capture.py frames
    participant E as wf_game (frozen clock)
    participant B as debug bridge
    loop each instant, 6 at a time
        C->>E: start, WF_WALL_CLOCK=10:00:SS.mmm@0
        C->>B: watch Camera, CaravanYak0, Player TIME
        B-->>C: mailbox values
        C->>C: wait until both match gait.at(t)
        C->>B: screenshot
        B-->>C: screenshot_done
        C->>E: terminate
    end
    C->>C: encode: mp4, GIF, strip (ffmpeg, PIL)
```

**Mockups:** none; the change's only visible surface is the recording itself, shown below from the real engine.

## Engine facts the study ran into

- The desktop view is a fixed 60° vertical field with a 1 m near plane (`gfx/authored_view.hp`, `display.cc`); the camshot's `FOV` and `Hither` fields are not used. A camera 36 cm off the ground therefore loses the ground within 1 m of the lens: a black band along the bottom of the side shot, below the hooves. Measured on three probes (camera height 0.32 to 0.55 m): the band's edge is the ground 1.03 to 1.05 m from the lens each time. The video crops it away.

## Verification

1. `python3 wflevels/yak_gait_study/gait.py` (self-test: speed, lane, seamless loop, shot change, four legs a quarter cycle apart, hoof lift, no hoof below ground, everything inside the room).
2. `python3 tests/verify_yak_gait_study_forth.py` in the Linux container (the director in the real VM against the reference).
3. `python3 -m pytest -q tests/test_yak_gait_study.py` in the Linux container.
4. `bash wflevels/yak_gait_study/build.sh` builds `wflevels/yak_gait_study-standalone.iff`.
5. `bash wflevels/yak_gait_study/capture.sh --jobs 6` renders both laps (576 frames at 20 fps) and writes the media below.
6. Watch the result: all four hooves visible in both shots; the footfalls repeat each stride; no jump at the lap wrap.
7. Mutation check: the VM test fails a director whose cycle is 3.7 s instead of 3.6 s.

## Results (2026‑12‑03)

Built and filmed from a clean sparse worktree of `8faa3d1c8`; engine `scripts/in-linux-container.sh scripts/build-wf-game-container.sh` (Release).

1. `python3 wflevels/yak_gait_study/gait.py`

    ```
    gait.py selftest: OK
    CaravanYak0LegsFL: planted hoof slides 23.9 cm per step (stride 150 cm)
    CaravanYak0LegsFR: planted hoof slides 23.9 cm per step (stride 150 cm)
    CaravanYak0LegsRL: planted hoof slides 23.9 cm per step (stride 150 cm)
    CaravanYak0LegsRR: planted hoof slides 23.9 cm per step (stride 150 cm)
    ```
    PASS (the slide is a finding about the village's gait, reported in the parent plan, not a failure of the study).
2. `python3 tests/verify_yak_gait_study_forth.py` (Linux container)

    ```
    108 frames; worst position 0.071 mm, rotation 2.08e-05 rev; 0 mismatches
    ```
    PASS
3. `python3 -m pytest -q tests/test_yak_gait_study.py` (Linux container)

    ```
    3 passed in 3.29s
    ```
    PASS
4. `bash wflevels/yak_gait_study/build.sh`

    ```
    Yak gait study: 16 actors, 4768 yak triangles
    ✓ built /src/wflevels/yak_gait_study-standalone.iff (1390592 bytes)
    ```
    PASS
5. `bash wflevels/yak_gait_study/capture.sh --jobs 6` (about 7 min)

    ```
    576 frames to render with 6 engines
    …/yaks/gait-study.mp4 1.61 MB
    …/yaks/gait-study-side.gif 2.46 MB
    …/yaks/gait-study-strip.png 1.06 MB
    …/yaks/gait-study-hooves.png 0.59 MB
    …/yaks/gait-study-three-quarter.png 0.30 MB
    exit 0
    ```
    `ffprobe`: `width=960|height=540|r_frame_rate=20/1|nb_frames=576`, `duration=28.800000`. PASS
6. Looked at the strip, the hoof strip and the three-quarter frame: all four hooves show below the skirt in both shots, at four different places at each eighth of the cycle. Frames one cycle apart (side `f0000` and `f0072`) differ in only 525 of 921 600 pixels. Across the lap wrap (side `f0287` to `f0000`), the frame-to-frame change matches an ordinary step everywhere except one band at the horizon (2 576 changed pixels against 667), where the sky box's far corners at the frame's sides move with the camera. Live, the wrap falls on the shot cut, so it is only seen if the video of one shot is looped. PASS, with that note. The GIF and mp4 were not watched in a player by me (no display): Will's eye is the remaining check.
7. Mutation: the same VM test against a director whose cycle is 3.7 s:

    ```
    mutated director (cycle 3.7 s): 810 mismatches of 108 frames; first: 36420.013 CaravanYak0.z: forth 0.032678 reference 0.035086
    ```
    PASS (the test catches it).

## Planted hooves (2026‑12‑03, second pass)

Will: "i have no idea what to say about the gait; that's why i told you to research it". The study above found every planted hoof sliding **23.9 cm** a step: the hip swing was a sinusoid of ±0.07 rev on a 1.5 m stride, and a sine of the leg angle cannot carry a hoof backwards at the body's constant speed (it only could at duty factor 0.5, and even then the angle would have to follow an arcsine, not a sine). This pass replaces the sinusoid with a stance/swing walk taken from measured cattle, in `timeline.yak_legs` (the village and the study share it). TODO: the Cloudgate Gompa item in [TODO.md](../../TODO.md), its "articulated legs" thread.

### What the data says

| Source | Measured | Used for |
|---|---|---|
| [Tijssen et al. 2021, PLoS ONE 16: e0253479](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC8294546/), 17 sound dairy cows, own pace, limb IMUs | stance 0.87 s; duty factor 0.66 overall (fore 0.68 to 0.69, hind 0.64), so a 1.32 s stride with a **0.45 s swing**; distal limb **protraction 25°**, retraction −36° (fore −46°, hind −30°); three‑foot support 16 % and two‑foot 10 % of the stride | the swing time, the leg's reach |
| [MSU Extension, "Stride and step science of dairy showmanship"](https://www.canr.msu.edu/news/stride-and-step-science-of-dairy-showmanship) | a sound dairy animal's walk is four‑beat: left hind, left fore, right hind, right fore | the footfall order |
| Reviews of quadruped walking ([Yamaguchi University](https://petit.lib.yamaguchi-u.ac.jp/1456/files/146280); [MIT Cheetah, Kim 2014](https://dspace.mit.edu/bitstream/handle/1721.1/90290/Kim_Quadruped%20Bounding.pdf?sequence=1)) | swing duration is nearly constant across speeds; the stance shortens as speed rises, so the duty factor is highest at the slowest walk | the duty factor at our speed |
| [Kim & Breur 2008](https://pmc.ncbi.nlm.nih.gov/articles/PMC2117367/) (the PMC link first suggested; it is **sheep**, not cattle) | stance 66.3 % (fore) and 68.9 % (hind) of the cycle at 1.06 m/s | agrees with the cattle figure |

### The choice

- **Footfall order: kept, re‑labelled.** The old lags already gave the lateral sequence LH, LF, RH, RF (the docstring's "LF, RH, RF, LH" is the same cycle from another start). `YAK_LEGS` now lists each leg's **touchdown phase**: `RL` 0, `FL` ¼, `RR` ½, `FR` ¾.
- **Duty factor 0.75.** The village's yaks amble: the caravan at 0.434 m/s, the pack yak at 0.347 m/s, the study at 0.4375 m/s (Froude number v²/gh 0.02 to 0.04 on the 0.6 m leg). Holding the swing near the cows' 0.45 s while the stance grows at that pace gives 0.72 to 0.79; 0.75 is in that band and buys one more property: with quarter‑cycle footfalls, at every quarter phase one hoof has just landed and the next not yet lifted, so **all four hooves are on the ground**. A yak that stops there needs no leg to move while it stands (below).
- **Stride 0.70 m at size 1** (`STRIDE`; a yak of size s strides 0.70·s). With duty factor 0.75 the hoof sweeps 0.525 m under the hip in stance, a **25.9°** reach either side of the vertical on the 0.6 m leg (`REACH` = 0.4375), the cows' measured 25° protraction. The cycle follows from speed: 1.61 s for the lead caravan yak (a 0.40 s swing), 1.45 to 1.53 s for the smaller ones behind it, 1.82 s for the pack yak (0.45 s swing).
- **Ground speeds unchanged.** The phase is the distance walked over the stride, never time, so every yak walks exactly where and when it did, and a hoof stays planted however the walk accelerates.
- **Stance:** the hoof's offset ahead of the hip falls linearly with distance, from +0.4375 to −0.4375 leg lengths; the leg's pitch is its arcsine (`asin-rev`, added to clockexpr with `sqrt`; both are shipped Forth words), and the hip rides at L·√(1 − r²) above the ground, so the sole neither slides nor lifts. The hip drops up to 6.2 cm at touchdown and lift‑off, inside the fur skirt.
- **Swing (0.25 of the cycle):** the hoof returns on a cubic Hermite whose end slopes equal the stance's, so it leaves and meets the ground at zero ground speed; it lifts on a sin² arc to `LIFT` (6 cm). The cubic overshoots by 1.4 % (26.3° at most). Peak hoof speed over the ground 2.62 m/s in the study (6 × body speed; the mean over the swing is v/(1 − β), 4 × body speed).
- **Starts and stops: rest on a quarter phase.** The stable yak and the pack yak used an amplitude fade (`ywalk`, `pkmove`) that shrank the leg swing while the body still moved, which slides every planted hoof by (1 − amp) × speed: about 0.7 m per leg over the stable yak's walk‑out. Now `rest_stride` picks each one's stride so its walk is a whole number of quarter cycles: the stable yak 0.914 m (3.2 m in 3.5 cycles), the pack yak 0.632 m (24.3 m of stair in 38.5 cycles). Standing, its four hooves stay where they landed, in a mid‑stride stance.

```mermaid
stateDiagram-v2
    direction LR
    [*] --> Stance: touchdown at its quarter phase
    Stance --> Swing: lift-off after 0.75 cycle<br/>(hoof 26 degrees behind the hip)
    Swing --> Stance: touchdown 0.25 cycle later<br/>(hoof 26 degrees ahead, ground speed 0)
    note right of Stance
        hoof fixed on the ground
        angle = -asin(r), hip at L sqrt(1 - r^2)
    end note
    note right of Swing
        cubic Hermite forward
        lift 6 cm, sin squared
    end note
```

```mermaid
flowchart LR
    D["distance walked<br/>(caravan sd, stair s, walk-out)"] --> P["phase = distance / stride"]
    S["stride = 0.70 m x size<br/>or rest_stride"] --> P
    P --> Q["per leg: q = frac(phase - touchdown)"]
    Q -->|q below 0.75| ST["stance: r linear in q"]
    Q -->|q from 0.75| SW["swing: Hermite r, sin squared lift"]
    ST --> W["write a = -asin(r), z = ground + L sqrt(1 - r^2) + lift"]
    SW --> W
```

**Rejected:**
- The first sketch's duty factor 0.65 with a 1.1 m stride: a 36° reach (the hip would drop 12 cm), and below 0.75 some hoof is always in the air, so a yak that stops either freezes with a hoof raised or slides its feet square.
- Keeping the sinusoid and widening it (0.107 rev) or shortening the stride (1.02 m), the two options the study offered: a sinusoid's hoof speed is not constant, so the hoof still slides within each step, only less on average.
- Stretching each leg along its axis (per‑axis scale) to keep its top at the body's hip line: how the engine composes a non‑uniform scale with the pitch is unverified, and the skirt hides the drop.

**Not changed (out of scope or Will's call):**
- ~~The stable yak's walk‑out keeps its speed (3.2 m in a 2.6 s smoothstep: 1.23 m/s on average, **1.85 m/s at its peak**, a Froude number of 0.45, close to the 0.5 at which quadrupeds generally change from a walk to a trot, Alexander & Jayes 1983). At the 0.914 m stride its swing is 0.19 s on average, 0.12 s at the peak: a hurried walk in the hour‑call close‑up. Stretching the walk‑out to about 6 s would bring it to the caravan's pace; that moves the hour show's timing, so it is left for a decision.~~ **Resolved 2026‑12‑03** (Will: "Hour‑call walk‑out: stretch, yes ... perhaps even longer?"): the yak now walks out in the 8 s before the hour (0.40 m/s on average, 0.60 m/s at its peak, shortest swing 0.38 s, Froude number 0.05) and backs in over 6.5 s after the count. See the [Gompa plan, "Hour‑call walk‑out, stretched"](2026-12-02-himalayan-monastery-cuckoo-village.md).
- The pack yak still turns 180° in place at the top of the stair (6 s) and turns at the stair's corners with its legs fixed to its heading, so its hooves swing round sideways then; the caravan's 1.6 m grow‑in and grow‑out at the rock faces scale the hoof's reach with the yak (it grows from a point). The herder's and villagers' legs keep their sinusoid. `yak_preview.py` (Blender close‑ups, being changed by another session) still poses the old sinusoid from `timeline.GAIT`.

### Verification (planted hooves)

1. `python3 wflevels/yak_gait_study/gait.py`: self‑test (duty factor, zero planted slide, sole on the ground, lift, footfall order LH LF RH RF a quarter apart, swing speed, reach, four independent legs) and the measurements.
2. `python3 wflevels/monastery_village/timeline.py`: the village self‑test, now with the stable yak standing on four planted hooves and no planted slide on its walk‑out and back or on the lead caravan yak crossing the bridge.
3. Mutation: the village slide check fails a gait whose reach is 0.8 of the right one.
4. `python3 tests/verify_yak_gait_study_forth.py` and `python3 tests/verify_monastery_village_forth.py` in the Linux container: 0 mismatches.
5. Mutation: the study's VM test fails a director built with duty factor 0.70.
6. `python3 -m pytest -q tests/test_yak_gait_study.py tests/test_monastery_village.py` in the Linux container.
7. `bash wflevels/yak_gait_study/build.sh`, then `bash wflevels/yak_gait_study/capture.sh --jobs 6`; the old media are kept as `*-before-slide`.
8. `python3 wflevels/yak_gait_study/hoof_plot.py`: hoof along the ground against time, before and after.
9. Look at the frames: hooves still against the stripes while planted, no leg top showing below the skirt.

### Results (planted hooves, 2026‑12‑03)

From the sparse worktree, branch `yak-gait-no-slide` on `8f68571c4`; engine as for the first pass (Release, Linux container).

1. `python3 wflevels/yak_gait_study/gait.py`

    ```
    gait.py selftest: OK
    stride 70 cm, cycle 1.6 s, 0.4375 m/s; swing 0.40 s
    CaravanYak0LegsRL: duty factor 0.7506; planted hoof slides 0.0000 cm per step (fastest 0.0000 mm/s); touchdown at 0.6875 of the cycle; lift 6.0 cm; swing peak 2.62 m/s; angle up to 26.3 degrees
    CaravanYak0LegsFL: duty factor 0.7506; planted hoof slides 0.0000 cm per step (fastest 0.0000 mm/s); touchdown at 0.9375 of the cycle; lift 6.0 cm; swing peak 2.62 m/s; angle up to 26.3 degrees
    CaravanYak0LegsRR: duty factor 0.7506; planted hoof slides 0.0000 cm per step (fastest 0.0000 mm/s); touchdown at 0.1875 of the cycle; lift 6.0 cm; swing peak 2.62 m/s; angle up to 26.3 degrees
    CaravanYak0LegsFR: duty factor 0.7506; planted hoof slides 0.0000 cm per step (fastest 0.0000 mm/s); touchdown at 0.4375 of the cycle; lift 6.0 cm; swing peak 2.62 m/s; angle up to 26.3 degrees
    ```
    Touchdowns 0.25 apart in the order RL, FL, RR, FR (LH, LF, RH, RF; the 0.6875 is the sampling start, 0.3125 of a cycle in). Duty factor 0.7506 is 0.75 plus one boundary sample of 1 600. PASS
2. `python3 wflevels/monastery_village/timeline.py`

    ```
    timeline selftest: OK (closest dancers 2.40 m; dial 10.7 % of picture height; camera moves at most 4.96 m/s; planted hooves slide at most 0.0000 mm/s (stable yak), 0.0000 mm/s (caravan))
    ```
    PASS
3. Mutation, the village slide check against a gait with 0.8 of the right reach:

    ```
    mutated reach x0.8: worst planted slide 0.369 m/s
    ```
    PASS (caught; the limit is 0.01 m/s).
4. VM, Linux container:

    ```
    98 frames; worst position 0.147 mm, rotation 6.29e-05 rev; 0 mismatches          (verify_yak_gait_study_forth.py, now two whole cycles)
    3777 frames; worst position 0.865 mm, rotation 2.90e-05 rev; 0 mismatches        (verify_monastery_village_forth.py)
    ```
    PASS
5. Mutation, the study's VM test against a director built with duty factor 0.70:

    ```
    mutated director (duty factor 0.70): 710 mismatches of 98 frames; first: 36420.013 CaravanYak0LegsRL.z: forth 0.589700 reference 0.592719
    ```
    PASS (caught).
6. pytest, Linux container (`tests/test_yak_gait_study.py` gains a slide regression test):

    ```
    tests/test_yak_gait_study.py: 4 passed
    tests/test_monastery_village.py: 10 passed, 1 skipped in 215.12s (skip: "build oas2oad and prep first", the OAS check, untouched here)
    ```
    PASS
7. `bash wflevels/yak_gait_study/build.sh` then `bash wflevels/yak_gait_study/capture.sh --jobs 6`

    ```
    ✓ built /src/wflevels/yak_gait_study-standalone.iff (1454080 bytes)
    /src/build-docker/yak-gait-study/frames: frames are from another level or engine build: rendering them all again
    576 frames to render with 6 engines
    …/yaks/gait-study.mp4 1.85 MB
    …/yaks/gait-study-side.gif 1.40 MB
    …/yaks/gait-study-strip.png 1.11 MB
    …/yaks/gait-study-hooves.png 0.75 MB
    …/yaks/gait-study-three-quarter.png 0.30 MB
    exit 0
    ```
    `ffprobe`: `width=960|height=540|r_frame_rate=20/1|nb_read_frames=576`, `duration=28.800000`. The first capture attempt printed `0 frames to render` and encoded the previous build's frames: `capture.py` now fingerprints the level, engine and frame size and re‑renders when they change (the line above). PASS
8. `python3 wflevels/yak_gait_study/hoof_plot.py`: before, every planted hoof creeps forward and slides up to 23.9065 cm a step; after, each planted hoof is a flat line, largest move 0.0000 cm. PASS

    ![Each hoof along the ground against time, before and after](2026-12-02-himalayan-monastery-cuckoo-village/yaks/gait-study-hoof-slide.png)
9. Looked at the strip and the hoof band: only the hooves show below the skirt at every eighth of the cycle, no leg top or gap under it; the hooves sit at four different places along the stripes. The motion itself was not measured from the pixels (the reference and the VM agree to 0.15 mm, and the engine places the leg models where the director writes them) and the video was not watched in a player by me: Will's eye is the remaining check. PASS, with that note.

[Video after](2026-12-02-himalayan-monastery-cuckoo-village/yaks/gait-study.mp4) · [GIF after](2026-12-02-himalayan-monastery-cuckoo-village/yaks/gait-study-side.gif) · [video before](2026-12-02-himalayan-monastery-cuckoo-village/yaks/gait-study-before-slide.mp4) · [GIF before](2026-12-02-himalayan-monastery-cuckoo-village/yaks/gait-study-side-before-slide.gif)

**Director cost.** Cloudgate Gompa's director grows from 578 to 627 statements, 99 to 148 scratch cells and 15 957 to 16 907 tokens (+6 %), with 20 `asin-rev` and 20 `sqrt`; each leg runs only one of its stance or swing branches. Against the 13.8 ms cast1 frame (the Gompa plan's Gate 2) this is expected to be well under 0.1 ms; not measured on cast1.
