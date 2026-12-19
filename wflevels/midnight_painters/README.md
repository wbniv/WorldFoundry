# The Midnight Painters

The standalone 3D clock follows the [Auvers plan](../../docs/plans/2026-12-19-midnight-painters.md). The [concept and catalogue](../../docs/investigations/van-gogh-clock-concept.md) explain the paintings behind the village. Version 0.2.0 uses [painted maps](textures/README.md), jointed painters and sliding owl shutters. The [renderer study](../../docs/investigations/midnight-painters-rendering.md) evaluates further work. The Android clock roster is unchanged.

![The owl and the painters at ten at night](../../docs/plans/2026-12-19-midnight-painters/engine/hour.png)

## Run from the repository root

Use a desktop engine built with the MidnightPaintersSettings actor. The launcher uses the container-built Linux executable. Set WF_GAME to an absolute path to use a different build.

```sh
scripts/in-linux-container.sh scripts/build-wf-game-container.sh
WF_ROTATION_TIMER=1 bash wflevels/midnight_painters/build.sh
wflevels/midnight_painters/run.sh
```

For the night show, launch with `WF_WALL_CLOCK=2026-12-19T21:59:58@1`. Without an override the director follows local time. The first three quarters feature soloists. All four painters lift their panels together on the hour. The owl counts from one to twelve.

Journey makes four eased laps each quarter and holds at the clock during the show. Still keeps that composition. Houses adds one farm for every two cottages. Cypresses adds individual trees up to 96. The 37 stacks stay beyond the village boundary in every mode. Time of day changes the sky and light independently of the clock.

## Verification

```sh
python3 -m pytest -q tests/test_midnight_painters.py
scripts/in-linux-container.sh xvfb-run -a -s "-screen 0 1280x720x24" python3 wflevels/midnight_painters/capture.py /build/painters
```

The generator checks the layout and samples 2,001 points on the spline against the site envelopes. The VM test exercises clock jumps, density changes, time of day and the show. The capture script checks the camera against the spline and saves the engine frames and summary under build-docker/painters. Desktop review views use mailbox 690, with 0 for normal operation, 1 for the front and 2–7 for the café, farm, cypresses, ridge, lane and aerial views.
