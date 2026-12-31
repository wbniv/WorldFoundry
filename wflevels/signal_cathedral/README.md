# Signal Cathedral

Play music locally in Homeboard and open **Home settings → Screensaver → WF Signal Cathedral → Preview**.
Listen for a kick. The walls and hanging lights follow the sound immediately.
Each bay between two columns is one pitch range, bass by the rose window and treble
by the entrance. Its glass fills upward with the sound, and a bright line marks the
recent peak. The left wall is the left channel and the right wall the right.
The dotted ring shows the forecast. Gold marks a detected attack. Mint expands
when a hit surprises the network. Coral contracts when an expected hit is missing.
Starting the app directly or selecting it as an Android Dream gives a quiet hall.

[Audio handoff and troubleshooting](../../docs/howto/audio-reactive-screensavers.md) ·
[Design study](../../docs/plans/2026-12-22-signal-cathedral.md) ·
[A3 poster](../../docs/reference/signal-cathedral-poster/README.md)

## Reproduce the native run

From the World Foundry root, with the local Blender and Linux test images, release
cdpack, the level tools and a debug-bridge build of wf_game in place, run

```sh
docker run --rm --network none -v "$PWD:/src" -w /src wf-blender:local bash wflevels/signal_cathedral/build.sh
docker run --rm --network none --ulimit core=0 -v "$PWD:/src" -w /src wf-linux-test:local bash -c '
  Xvfb :78 -screen 0 1280x720x24 -nolisten tcp & sleep 1
  DISPLAY=:78 python3 -u wflevels/signal_cathedral/check.py'
```

The first command regenerates the scene and standalone IFF under
`build/signal_cathedral/`, packs the shell and stages `cd.iff` for Gradle.
The second uses `build-docker/wf-game-dev/src/engine/wf_game` by default.
Override with `-e WF_GAME=/src/…` on the test container. Inspect
`quiet.png`, `bass.png`, `air.png`, `all.png`, `reduced.png`, `flight.png`,
`flight-near.png`, `miss.png` and the `walls-*.png` files in the output directory. The test writes levels directly to the
desktop bridge. It exercises the renderer and director independently of Android.

## Keep it above 30 FPS

With a built-in test tune the hall runs at about 59 FPS on Chromecast 4K and 44 on Chromecast HD
([measurements](../../docs/plans/2026-12-31-signal-cathedral-clearer-spectrum.md#speed-at-least-30-fps-on-both-chromecasts)).
It draws at most 1080 rows: at 2160 a Chromecast 4K fell to 26. Build round shapes with `Solid`, which
leaves out faces the camera never sees. If you change the camera's path in `lens`, update `Solid.eyes`
to cover it, or shapes will show holes. Put near surfaces before the ones they cover.

## Read the prediction

On actor 3 watch 301 (slot), 302 (phase), 303 (scored), 304 (forecast),
305 (observed hit) and 306 (observed minus forecast). The network uses six
previous hit flags, eight hidden units and one output. Its pulse grid is fixed
at 96 slots per minute. It can learn a repeating attack pattern on that grid.
It does not estimate the tempo of a song.

For the repeatable missing beat, set 320 to 1 to hold the view, 321 to 1
to enable the test pattern and 300 to 0 to reinitialize. Set 308 to 1 when
slot 37 is scored. Expect a forecast above 0.7, zero observed and error below
−0.7. Restore 321 and 308 to zero and reinitialize before checking silence.
The test pattern is opt-in and never starts on loss of audio.
