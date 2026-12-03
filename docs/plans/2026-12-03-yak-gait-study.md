# Yak gait study

**2026‑12‑03.** Will: "make a new 'study' by placing the camera and recording". A small standalone level, in the manner of [`flag_spike`](../../wflevels/flag_spike/generate.py), that shows Cloudgate Gompa's caravan yak walking with its four independent legs (commits `150847bc4`, `8faa3d1c8`), filmed in the real engine so the gait can be seen moving. TODO: the Cloudgate Gompa item in [TODO.md](../../TODO.md) (its "articulated legs" thread); parent plan [2026‑12‑02 Himalayan monastery](2026-12-02-himalayan-monastery-cuckoo-village.md).

## Design

- **The village's gait, imported, not copied.** [`gait.py`](../../wflevels/yak_gait_study/gait.py) imports `wflevels/monastery_village/timeline.py` and calls its `yak_legs` on a one-programme clockexpr director, as the village does. The same statement list is the Python reference (`frame`) and the zForth director (`script`); [`verify_yak_gait_study_forth.py`](../../tests/verify_yak_gait_study_forth.py) runs the director in the engine's VM against it (HOWTO T4).
- **The village's yak.** `generate.py` builds `CaravanYak0` through the village's `town.walker_yak` and `town.yak_legs` (the same name seeds the same fur), with the village's yak sheet and materials.
- **A seamless loop from the clock.** The yak walks at 0.42 m/s (a 3.6 s cycle per 1.5 m stride, near the caravan's 3.5 s), crosses a 6 m track (four strides) in 14.4 s and jumps back. The camera tracks it and the ground repeats every stride, so the footfalls and the ground repeat exactly; the lane runs wall to wall so its ends never show. The shots alternate lap by lap, side-on then three-quarter front, so in the running level the jump always falls on the cut; 28.8 s divides the hour.
- **A ground that measures.** Stripes of 25 cm in two tones and a red marker every stride, so a planted hoof's slide shows.
- **Rejected:** a treadmill (the yak fixed, the ground scrolling under it). It needs a moving ground actor and shows nothing the tracking camera does not. Also rejected, recording on a Chromecast: `chromecast:record` takes only registered apps, and a study does not belong in a shipped bundle.

```mermaid
flowchart LR
    W["Wall clock<br/>mm*60 + ss"] --> G["gait.py programme"]
    V["monastery_village/timeline.py<br/>yak_legs, STRIDE, GAIT, LIFT"] --> G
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
