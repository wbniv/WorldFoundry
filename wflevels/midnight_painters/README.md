# The Midnight Painters

The standalone 3D clock follows the [Auvers plan](../../docs/plans/2026-12-19-midnight-painters.md). The [concept and catalogue](../../docs/investigations/van-gogh-clock-concept.md) explain the paintings behind the village. Version 0.2.0 uses [painted maps](textures/README.md), jointed painters and sliding owl shutters. The [renderer study](../../docs/investigations/midnight-painters-rendering.md) evaluates further work. The Midnight Painters is clock 21 in the Android bundle. Desktop GL, Android GLES and WebGL 2 share the impasto shaders. See the [renderer plan](../../docs/plans/2026-12-20-impasto-all-platforms.md) for the verification sequence.

![The owl and the painters at ten at night](../../docs/plans/2026-12-20-midnight-painters-sky/hour.png)

## Run from the repository root

Use a desktop engine built with the MidnightPaintersSettings actor. The launcher uses the container-built Linux executable. Set WF_GAME to an absolute path to use a different build.

```sh
scripts/in-linux-container.sh scripts/build-wf-game-container.sh
WF_ROTATION_TIMER=1 bash wflevels/midnight_painters/build.sh
wflevels/midnight_painters/run.sh
```

For the night show, launch with `WF_WALL_CLOCK=2026-12-19T21:59:58@1`. Without an override the director follows local time. The first three quarters feature soloists. All four painters lift their panels together on the hour. The owl counts from one to twelve.

Journey makes four eased laps each quarter and holds at the clock during the show. Still keeps that composition. Houses starts at 16 with twelve village cottages and four outlying farms. At 24 all sixteen cottages and eight farms are visible. Cypresses adds individual trees up to 192. The 37 stacks stay beyond the village boundary in every mode. Time of day changes the sky and light independently of the clock.

## Selective impasto

The renderer reads the [paint slope map](relief.py) for the bodies of the 37 haystacks, six cypresses framing the square and southern approach, and the café’s yellow plaster. Strength is 80%, 51% and 35% respectively. The loose straw and branch tips retain their original shading to avoid highlights along their UV seams. The terrain uses the same hay pigment as the stacks and stays flat.

The 512 × 512 linear companion map fits the existing permanent texture page. Both IFF builds grew by 12,288 bytes with the new material slots and extra review camera. The dial and animated figures retain their original materials.

For visual review, pass `Detail DetailFlat Cafe CafeFlat Cypresses CypressesFlat Farm hour` after the output directory in the capture command below. Mailbox 690 value 8 selects the close haystack view. Use `--level PATH` to capture a separate reference build at the same poses.

## Church and painted sky

The [church elevation](../../docs/plans/2026-12-20-midnight-painters-sky.md) keeps the owl hatch and dial at their original heights. The spire narrows from 2.3 m at the 8.5 m eaves to 1.2 m at 10 m, then rises another 15 m to a single point. The front camera looks up from the southern approach. The final waypoint avoids a cypress on the way back into the hold.

The [panorama generator](painted_sky.py) follows two large currents in the front view with short brushstrokes. The starless 2048 × 512 pigment and the 1024 × 256 map of slopes and star paint share their UVs. The canvas painting remains independent.

- **Surface relief** scales the selected haystacks, cypresses and café from flat at 0 to their authored strengths at 100. It leaves the sky alone.
- **Painted sky** selects the dynamic shader or the prelit comparison. A backend without the shader uses the prelit domes.
- **Sky relief** sets sky impasto strength from 0 to 100, initially 95. Setting zero preserves the time palette and stars.
- **Night stars** controls the cores and halos. They fade in from 18:30 to 19:00 and out from 05:00 to 05:30. The clock show keeps its own moving star.
- **Time of day** selects Local, Dawn, Day, Dusk or Night independently of the clock hands. The prelit fallback follows the shared daylight fade and the same star schedule.

Pass `midnight first sunrise dawn midday evening twilight sunset bluehour night late` to capture the time sequence. Compare `late` with `flat nostars fallback` and `midday` with `daynostars fallbackday`.

## Verification

```sh
python3 -m pytest -q tests/test_midnight_painters.py
scripts/in-linux-container.sh xvfb-run -a -s "-screen 0 1280x720x24" python3 wflevels/midnight_painters/capture.py /build/painters
```

The generator checks the layout and samples 2,001 points on the spline against the site envelopes. The VM test exercises clock jumps, density changes, time of day and the show. The capture script checks the camera against the spline and saves the engine frames and summary under build-docker/painters. Desktop review views use mailbox 690, with 0 for normal operation, 1 for the front and 2–7 for the café, farm, cypresses, ridge, lane and aerial views.
