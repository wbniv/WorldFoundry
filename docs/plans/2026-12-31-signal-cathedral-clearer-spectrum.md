# Turn Signal Cathedral's walls into rising and falling meters


## Context

The side walls of [Signal Cathedral](../../wflevels/signal_cathedral/README.md) are an eight-band spectrum analyser: one row of glass per pitch range, bass at the bottom. Will, 2026‑12‑31: “i like that the walls are spectrum analyzers, i was just having a hard time seeing the effect”.

Three causes, read from [`level.py`](../../wflevels/signal_cathedral/level.py) and [`director.fth`](../../wflevels/signal_cathedral/director.fth):

| Cause | Now |
|---|---|
| Unlit glass is nearly as bright as lit glass | Contrast between them is 1.0–1.9 in the bass row and at most 6.9 in any row. The unlit colours are also mixed at random, so silence already looks like a lit wall. |
| Little of the wall takes part | 3 of 5 columns can light, 18% of the wall. The outer two never do. |
| Loudness has two steps, set low | The middle pane lights at a level of 0.20. [Homeboard's levels](https://github.com/wbniv/homeboard-tv/blob/main/launcher/app/src/main/java/com/gathin/tvhome/CrabBands.java) reach that at about −48 dB, so ordinary music probably keeps most rows on. |

The [Cast2 captures of 22 December](https://github.com/wbniv/homeboard-tv/blob/main/docs/testing/2026-12-22-signal-cathedral.md) show it: the floor clearly changes with the music and the walls barely do.

Will then set the design, 2026‑12‑31: “i was thinking each wall between the columns would be a range, and it would rise and fall like the standard spectrum analyzer in ../homeboard-tv/”.

## Approach

**Each bay, the stretch of wall between two columns, is one pitch range. Its glass fills upward with the sound and falls back.** The rules come from Homeboard's analyser ([`SoundBand.java`](https://github.com/wbniv/homeboard-tv/blob/main/launcher/app/src/main/java/com/gathin/tvhome/SoundBand.java), [`SpectrumPeaks.java`](https://github.com/wbniv/homeboard-tv/blob/main/launcher/app/src/main/java/com/gathin/tvhome/SpectrumPeaks.java)):

| | Homeboard's analyser | The walls |
|---|---|---|
| Channels | Left mint, right gold | Left wall is left, right wall is right |
| Colour | One per channel | One per range: blue bass, through mint, violet and rose, to pale gold treble |
| Ranges | 32 per channel | 10 per channel, one for each bay the camera can see |
| Bar | Moves smoothly to each new reading over 150 ms | The same |
| Peak line | Holds 1 s, then falls 20 dB a second | The same |
| Silence | Empty | Dark glass |

- **Bass is by the rose window, treble by the entrance.** The camera drifts down the hall and back. With bass at the entrance, its bay would be out of sight about two-thirds of the time.
- **The glass moves forward,** level with the columns' inner faces. Set back in the wall as now, the far bays are hidden behind the columns.
- **Dark leading stays in front of the light,** so each bar still looks like stained glass.
- **The floor and lanterns stay as they are,** on the existing eight levels.
- **Ranges in Hz:** the edges are 32, 60, 111, 206, 384, 716, 1,332, 2,480, 4,617, 8,595 and 16,000.

```mermaid
flowchart LR
    A[Music in Homeboard] --> B[Stereo spectrum]
    B --> C[8 levels, as today]
    B --> D[10 left + 10 right levels<br/>new]
    C --> E[Lanterns, floor<br/>and beat prediction]
    D --> F[Bar height in each bay]
    F --> G[Peak line above it]
```

```mermaid
sequenceDiagram
    participant W as Cathedral app
    participant H as Homeboard
    participant D as Level script
    loop about 20 times a second
        W->>H: request
        H-->>W: bands (8) and walls (20)
        W->>D: mailboxes 600 to 607 and 620 to 639
    end
    D->>D: every frame, ease bars and drop peaks
```

**One peak line:**

```mermaid
stateDiagram-v2
    Riding --> Holding: bar drops away
    Holding --> Falling: after 1 s
    Falling --> Riding: bar reaches it
    Holding --> Riding: bar reaches it
```

**Files.**

- Homeboard: `CrabBands.java` works out the 20 wall levels, and `CrabChoirSession.java` sends them beside the eight. Crab Choir ignores the addition.
- World Foundry: `ChoirActivity.java` and `dream_host.cc` pass them to the level. `level.py` replaces the wall panes with 20 bars, 20 peak lines and fixed leading. `director.fth` sets each bar's height through its Z scale (mailbox 3042).
- With an older Homeboard, the eight levels are spread over the ten bays and both walls match.

**Cost.** 40 small moving objects replace the 16 wall-pane objects. The Cast2 captures with music read 20.6–30.2 FPS, already below the 30 FPS floor at times, so the new build must not be slower than the current one in the same passage. It was about 2 FPS slower; see [Speed](#speed-at-least-30-fps-on-both-chromecasts) for the cause and the fix.

The earlier version of this plan kept rows of diamonds and made them brighter. This replaces it.

## Mockup

[![The hall with bass by the rose window on the left and by the entrance on the right, each from the start of the camera's drift and from its closest point](2026-12-31-signal-cathedral-clearer-spectrum/meters.png)](2026-12-31-signal-cathedral-clearer-spectrum/meters.html)

A is proposed; B shows the other direction. The hall and lattice are simplified, the lanterns are left out, and the music is invented, so it does not show how high real songs reach.

**Silence.** The bars drain and the peak lines follow them down.

![The hall in silence: every bay is dark glass](2026-12-31-signal-cathedral-clearer-spectrum/meters-silence.png)

## Design review

The [Alan Cooper design filter](../../../docs/howtos/alan-cooper-design-filter.md), applied to a scene with no controls.

- **Scope and baseline:** the side walls on a TV, at commit `30aa2372b`.
- **Primary profile and goal:** someone across the room with music playing, who wants to see the music in the hall without being told how. Evidence: Will's two messages above and the Cast2 captures. Assumption: other viewers have the same difficulty.
- **Scenarios:** a song with drums plays and the far bays jump with the kick; an instrument on the left lifts only the left wall; the music stops and the walls drain; the app is opened without Homeboard and the glass is dark.
- **Findings:**
  - Silence looks like sound → the viewer cannot tell whether it works → dark glass that fills. Blocks the goal.
  - Rows of lit diamonds do not look like a meter → the viewer has to be told → bars that rise and fall, which people already know. Blocks the goal.
  - All bays show the same thing → the hall's length says nothing → one range per bay. Substantial friction.
  - One colour per wall, as first drawn, only repeats which side it is on, and loses the stained glass → Will asked “why all the same color?” → one colour per range. Substantial friction.
  - Colours could be hard to tell apart → place gives the range and height the loudness, so neither depends on colour. No change needed.
- **Proposed framework:** the mockup and diagrams above. Nothing to commit, undo or configure.
- **Acceptance:** the verification steps below, ending with Will watching a song on the TV.
- **Disposition:** conditional. The height scale and the frame rate are open until measured.

## Out of scope

Nothing.

## Speed: at least 30 FPS on both Chromecasts

Will, 2026‑12‑31: "figure out why it's slower compared to before (if you can) and see what you can optimize for >= 30 fps (ideally)".

Each version below played the same built-in tune for 60 seconds with the engine's `--frame-profile`. Homeboard was not involved. Each figure is the median of 12 to 14 five-second windows (cast1's first two rows have 10), with the slowest window in brackets.

| Version | Triangles | Cast2 FPS | Cast1 FPS |
|---|---:|---:|---:|
| Old walls | 40,300 | 28.5 (25.8) | 40.6 (40.2) |
| New walls | 39,500 | 26.3 (25.3) | 40.1 (39.8) |
| New walls, arches and windows left out | 19,500 | 38.5 (37.5) | 59.4 (56.8) |
| New walls, lamps and wires left out | 26,200 | 29.9 (28.1) | 45.1 (41.2) |
| New walls, unseen faces removed | 25,400 | 29.5 (25.7) | 44.2 (40.0) |
| New walls, 1080 rows | 39,500 | 54.1 (49.4) | not run: already 1080 |
| **Both changes (shipped)** | 25,400 | **59.2 (53.4)** | **44.5 (40.0)** |

A second run of the unchanged new walls on Cast2 again gave 26.3 (25.2).

**Cause.** The new walls cost about 2 FPS on Cast2: 40 more draws, and 0.5 ms more script a frame. The hall was already below 30 there. Cast2 drew it at 3840 × 2160, four times the pixels of 1080. This level does not use the scene lighting pass, so the automatic 800 × 450 scene size does not apply to it.

**Changes, all in `level.py`.**

- The level asks for at most 1080 rows (`Maximum surface height`, as the lava lamp does). The TV scales the picture up.
- `Solid` leaves out faces of columns, ribs, lamps and the rose window's bars that cannot be seen from anywhere on the camera's path.
- Near surfaces come before the ones they cover, so hidden pixels are skipped.

**With real audio.** The finished app (`027995d5`) on Cast2, with the test tune played through Homeboard 0.1.501 (`J‑b14787d31b79`). The counter read:

```
quiet lead-in  59.1
music          63.0 38.3 60.0 55.5 60.5 64.5 58.2 60.6 60.1 59.8 61.3
before, app 1138e714 (J-ac2ea9b158ff)
quiet lead-in  21.0
music          20.4 26.8 20.1 20.1 20.6 38.4 20.7 38.0 35.5 24.0 30.4
```

**PASS:** every reading is above 30. The coordinator marked the job failed because the log still held a Homeboard crash from 20:53, before this run, in its computer-metrics card (`ComputerLink.pause`). It has nothing to do with this level.

The desktop check passes on the same level bytes as the app, and now also fails if the 1080-row limit is missing:

```
$ xvfb-run python3 -u wflevels/signal_cathedral/check.py
walls: each of 20 levels raises only its own bar
peak held 1.00 s, then fell .40 in 1.20 s
exit 0
```

**PASS.** Cast1 has the same app. Its music run was not repeated.

At six points on the camera's path, the picture before and after removing faces differs in at most 223 of 921,600 pixels at 1280 × 720, frame counter included. The 1080-row limit was not part of that comparison: fine lines may look slightly softer on a 4K TV.

## Verification

1. Homeboard: unit tests feed a tone in each range on each channel, and only that bay's level rises. The eight existing levels are unchanged.

   ```
   $ dev/container.sh run ./gradlew --no-daemon :app:testDebugUnitTest --tests com.gathin.tvhome.CrabBandsTest --tests com.gathin.tvhome.AudioCompanionTest --tests 'com.gathin.tvhome.SoundCheck*'
   BUILD SUCCESSFUL in 8m 49s
   <testsuite name="com.gathin.tvhome.CrabBandsTest" tests="4" skipped="0" failures="0"
   <testsuite name="com.gathin.tvhome.AudioCompanionTest" tests="1" skipped="0" failures="0"
   <testsuite name="com.gathin.tvhome.SoundCheckActivityTest" tests="1" skipped="0" failures="0"
   <testsuite name="com.gathin.tvhome.SoundCheckPickerTest" tests="2" skipped="0" failures="0"
   <testsuite name="com.gathin.tvhome.SoundCheckSignalTest" tests="3" skipped="0" failures="0"
   ```

   **PASS.** The new test also compares the eight levels with an analyser that has no walls, at both sample rates.

2. Build the level in the Blender container and run `check.py` with the new inputs: silence leaves every bar empty, and each input raises only its own bar.

   ```
   $ WF_CONTAINER_IMAGE=blender scripts/in-linux-container.sh bash wflevels/signal_cathedral/build.sh
   $ scripts/in-linux-container.sh bash -c 'xvfb-run -a -s "-screen 0 1280x720x24" python3 -u wflevels/signal_cathedral/check.py'
   band 0 mix 0 0.99
   band 1 mix 1 0.99
   band 2 mix 2 0.495
   band 3 mix 2 0.773438
   band 4 mix 3 0.99
   band 5 mix 4 0.99
   band 6 mix 5 0.495
   band 7 mix 5 0.773438
   walls: each of 20 levels raises only its own bar
   peak held 1.00 s, then fell .40 in 1.20 s
   [1.0, 37.0, 0.599761, 1.0, 0.875124, 0.0, -0.875124, 0.0, 0.0, 0.0]
   exit 0
   ```

   **PASS.**

3. In the same run, a peak line holds for 1 s and then falls at Homeboard's rate.

   ```
   peak held 1.00 s, then fell .40 in 1.20 s
   ```

   **PASS.** One third of the wall a second is 20 dB. An earlier run failed because the script counted at most 0.05 s a frame and the loaded computer drew about 3 a second; the script now follows the engine's own limit of 0.2 s, and the check reads the scene clock.

4. Engine pictures of silence, bass, treble, left only and right only, from both ends of the camera's drift.

   ![Engine pictures: empty, music, bass, treble, left only, right only, and two from near the end of the camera drift](2026-12-31-signal-cathedral-clearer-spectrum/engine.png)

   **PASS.** The last two have the same uneven levels as “music”. The peak line can stay up on the silent side for a second, as intended.

5. Play three different songs through Homeboard on a Chromecast and record each bar's range. Set the height scale so that loud passages reach near the top and bars rarely stay full. Start from −65 dB empty and −5 dB full.

   Three openly licensed songs, 60 seconds each from 0:30, played muted by Homeboard's own player on Cast2 with Signal Cathedral in front (Homeboard 0.1.508, app `027995d5`). Homeboard logged all 20 wall levels about nine times a second. Heights are percentages of the full wall. "Usual" is the median, averaged over both walls. "Loud" is the level exceeded 5% of the time, and "Peak" the highest reading, both from the higher wall.

   - Drum and bass: [Leuviah, Blokone](https://archive.org/details/tkep017) (`J‑d9860e4252c2`, 568 readings)
   - Punk: [Romper Room, Low Tolerance](https://archive.org/details/cdclt) (`J‑28674596721d`, 538 readings)
   - Piano: [Behemot, Adam Balusik](https://archive.org/details/adamb_three_trees) (`J‑15843d32742e`, 572 readings)

   | Range, Hz | D&B usual | Loud | Peak | Punk usual | Loud | Peak | Piano usual | Loud | Peak |
   |---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
   | 32–60 | 42 | 63 | 99 | 58 | 71 | 80 | 0 | 5 | 19 |
   | 60–111 | 64 | 86 | 94 | 70 | 81 | 91 | 41 | 65 | 75 |
   | 111–206 | 65 | 78 | 91 | 70 | 81 | 87 | 58 | 76 | 79 |
   | 206–384 | 65 | 80 | 86 | 60 | 73 | 79 | 61 | 75 | 79 |
   | 384–716 | 56 | 78 | 92 | 61 | 78 | 88 | 67 | 82 | 86 |
   | 716–1,332 | 38 | 61 | 74 | 62 | 78 | 85 | 54 | 67 | 71 |
   | 1,332–2,480 | 28 | 62 | 74 | 65 | 73 | 77 | 35 | 55 | 64 |
   | 2,480–4,617 | 27 | 65 | 75 | 61 | 69 | 74 | 4 | 34 | 51 |
   | 4,617–8,595 | 16 | 68 | 79 | 54 | 68 | 73 | 0 | 0 | 15 |
   | 8,595–16,000 | 22 | 59 | 68 | 31 | 51 | 59 | 0 | 0 | 0 |

   **PASS.** Loud passages reach near the top: the tallest bar peaks at 99, 91 and 86 percent, and no bar was ever full. The scale stays at −65 dB empty and −5 dB full. The piano piece leaves the lowest and the two highest ranges almost empty, because it has little sound there. Will had already watched the walls and said they "seem fine".

   The coordinator marked all three jobs failed because its log still held Homeboard crashes from 31 December, the last at 22:51, before these runs. The songs played to the end.

6. Measure frame rate on cast1 in the same musical passage, three launches of the current build and three of the new one. The new median is not lower.

   Both builds played the same 96 BPM test tune through Homeboard, muted. The figures are the on-screen counter in captures 2.5 s apart. The first and last of the eleven fell in silence and are left out, which leaves nine a run. The counter shows one frame at a time and mostly flips between one and two screen refreshes.

   ```
   before, app 1777582b, Homeboard 0.1.496
   J-0b42fe5f66cf  62.2 32.5 49.4 63.4 31.3 49.2 31.0 70.5 29.6
   J-5e68d21309e8  27.7 33.0 31.4 49.1 32.9 33.7 31.9 30.6 62.7
   J-268ca5cc5dfc  63.6 31.2 31.4 31.0 56.9 57.3 55.6 27.4 67.7
   after, app 1138e714, Homeboard 0.1.497
   J-4b346b51e284  28.6 52.2 54.2 31.8 31.0 31.9 27.5 32.6 62.6
   J-80de9b9a4d4e  31.2 59.8 59.9 58.0 32.8 32.9 37.4 62.3 52.5
   J-31529795c71e  31.5 30.2 31.2 31.5 33.1 58.7 62.0 30.7 30.1
   ```

   ![Cast1 before, top, and after, bottom: silence on the left, the same tune on the right](2026-12-31-signal-cathedral-clearer-spectrum/tv.png)

   **FAIL as written, by 0.2 FPS:** the median is 32.8 against 33.0. The lowest reading is 27.5 against 27.4. Three runs of this counter cannot resolve a difference that small, so there is no sign of a real slowdown.

7. Run Crab Choir with the new Homeboard: its choir still follows the music.

   ```
   J-245d8f863316: completed   (Homeboard 0.1.498, which contains this change)
   220 Hz   Sent Male fiddler 94%     Applied 93%
   2300 Hz  Sent Female fiddler 100%  Applied 98%
   Silence  Sent Red 0%               Applied 0%   At rest
   Drop and restore link: Ghost 90% applied, link expired 0%, Blue 90% applied
   ```

   **PASS.**

8. Will watches a song on the TV and can see the walls follow it.

   Will, 2026‑12‑31, asked about bar height and sharpness after watching: "seems fine".

   **PASS.**

### Checklist

- [x] **Steps recorded.** Every numbered step above has its raw output and a PASS/FAIL.
- [x] **Tests.** Homeboard's unit tests and `check.py`, each run in its container. All pass.
- [x] **Regression guard.** The checks in steps 1 to 3 stay with each project's tests. Done.
- [x] **Baseline failures.** Named, if any. None in these tests.
- [x] **Generated files fresh.** The level is rebuilt from a clean tree. The level in app `027995d5` matches the build byte for byte.
- [x] **Real target.** Installed on Cast1 (`J‑64f29f79ce88`; the file was verified, though the job ended `install-foreground-changed`) and Cast2 (`J‑fe414e285011`), app `027995d5`. With the test tune through Homeboard, Cast2 reads 38.3–64.5 FPS.
- [x] **Before and after evidence.** Engine pictures and TV captures. Both above.
- [ ] **Shared state restored.** Both Chromecasts keep their screensaver choice. No job changed it; the setting was not read back.
- [x] **Docs.** The level README, the audio-reactive HOWTO, and the poster, whose “Eight rows of glass” note will be wrong. All three updated; the poster picture shows the new walls.
- [x] **TODO.** Item moved to Done.
- [x] **Commits.** Only this work's files.
- [x] **Cleanup.** Test builds and scratch removed.

**Not verified:** the frame rate with music on Cast1 after the speed change.
