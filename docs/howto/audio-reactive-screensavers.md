# Make a World Foundry screensaver react to Homeboard audio

Use Crab Choir’s receiver when eight frequency bands and a reduced-motion flag
are enough to drive your level. Signal Cathedral and [Crab Tanks](../../wflevels/crab_tanks/README.md) share the receiver. Crab Tanks drives one water surface and one Point light per band. A fast rise can toss its crab into the air.
[Walk through Homeboard Preview on both TVs](../diagnostics/2027-01-01-crab-tanks/verification/picker.md) · [Compare Blender with the native renderer](../diagnostics/2027-01-01-crab-tanks/verification/README.md)

[Compare full and light crab detail on both Chromecasts](../diagnostics/2027-01-01-crab-tanks/README.md).

[Android verification](../diagnostics/2026-12-31-crab-tanks/README.md) covers both Chromecast displays and the quiet scene’s frame rate.

You can give it a separate Android package, art and Director without changing
the engine. The existing receiver has a specific class name because JNI binds
to it. Keep that class name even when you change the app ID.

**No TV at hand?** The [WF 2.0 gallery](../release-2/README.md#music) plays music
into these levels in a browser. It writes the same inputs, 600 to 608 and 620 to
639, from the same formulas. Add your level’s ID and a piece to
[pieces.json](../release-2/play/music/pieces.json) to try it there.

## See the difference first

Install Homeboard with the companion allowlist change and **WF Signal Cathedral**
on the same device. Play music **locally in Homeboard**. Open **Home settings →
Screensaver → WF Signal Cathedral → Preview**. Try a track with a strong kick,
then a quiet passage. Preview leaves the saved choice alone.

| Quiet | Lowest band only |
| --- | --- |
| ![The hall at rest](audio-reactive-screensavers/quiet.png) | ![Bass lighting one part of the hall](audio-reactive-screensavers/bass.png) |
| **All eight bands** | **A predicted beat goes missing** |
| ![Illuminated windows and floor](audio-reactive-screensavers/all.png) | ![The inward error ring at slot 37](audio-reactive-screensavers/miss.png) |

These are desktop World Foundry captures with controlled inputs. The first
three isolate sound response. The last uses a repeatable rhythm to test the
predictor separately. See the [native reproduction steps](../../wflevels/signal_cathedral/README.md).

## Follow one frame

```text
Homeboard player on this device
    │ local PCM analysis
    ▼
CrabBands → CrabChoirSession ◀── request from ChoirActivity
                 │                 ▲
                 └── eight levels ─┘  plus reduced motion
                                   │ nativeBands()
                                   ▼
                        dream_host.cc / pumpChoir()
                                   │ game thread
                                   ▼
                       level mailboxes 600…608
                          ├── envelopes → glass and lamps
                          └── bass attacks → forecast and error
```

Homeboard launches the preview activity for a result. The explicit intent
carries a session Messenger under `org.worldfoundry.screensaver.CHOIR_V1`.
The activity accepts it from `net.biohack.homeboard` or
`net.biohack.homeboard.debug`. The sender checks the requesting UID against
the installed target package, requires message 1 and a reply address, then
returns `bands` as eight floats and reduced motion in `arg1`.
No PCM crosses the app boundary. No microphone, network listener or
exported audio service is needed.

Homeboard’s `CrabBands.sample` requests 100 ms of audio. Missing or inactive
input, fewer than 128 samples, or a frame at least 300 ms old produce eight
zeroes even if the Messenger connection is healthy. A new frame uses the louder
channel in each band and computes `clamp((dB + 58 + 1.25 × i) / 50, 0, 1)`
for band index i from 0 to 7. These are display levels. A value of 0.5 does
not mean half the acoustic power.

The activity asks again about 50 ms after a reply. Several frames can carry
the same analysis. The native host clamps levels to 0…1, replaces non-finite
values with zero and publishes zeros when its last packet is 300 ms old.
Closing the Homeboard session unsubscribes from the player. Launching from
the app grid or Android Dream supplies no session. Design a good resting view.

## Add a companion

1. Follow the [Homeboard integration checklist](homeboard-screensaver-integration-checklist.md).
   In [build.gradle.kts](../../android/screensaver/build.gradle.kts) give the
   flavor a unique application ID. Add `java.srcDir("src/choir/java")` to
   its source set. Give it its own generated assets directory. Share only
   the Java receiver. Keep the Choir debug inspector scoped to Choir.
2. Use [Cathedral’s manifest](../../android/screensaver/src/cathedral/AndroidManifest.xml)
   as the template. Keep `.ChoirActivity`, `.ChoirDreamService` in its
   separate Dream process and the service metadata
   `org.worldfoundry.screensaver.PREVIEW_ACTIVITY` pointing at
   `org.worldfoundry.screensaver.ChoirActivity`. The package Homeboard targets
   is the new application ID. The class still lives in the shared namespace.
3. Stage the packed `cd.iff` and a flavor-specific [levels.manifest](../../android/screensaver/src/cathedral/assets/levels.manifest).
   Match the roster entry to the standalone filename inside the pack.
   Register the flavor in the [launcher art generator](../../scripts/gen-screensaver-android-icons.py)
   and [APK checker](../../scripts/check-screensaver-apk-assets.py).
   Regenerate the bundle before assembling. Gradle copies the staged bytes.
4. In Homeboard’s `launcher/app/src/main/java/com/gathin/tvhome/CrabChoirSession.java`,
   add the exact application ID to `supports` and retain the exact activity check.
   Extend `AudioCompanionTest` with an accepted pair and rejected component
   cases. Discovery alone only gets the scene into the picker. Both updated
   apps must be installed to exercise the feed.
5. Run the [level build and bridge check](../../wflevels/signal_cathedral/README.md).
   From the repository root run `scripts/android-gradle.sh :screensaver:assembleCathedralRelease`,
   which builds in the Android build container and runs the release gate. Then run
   the following check, in the same container, before distributing the APK.

```sh
WF_CONTAINER_IMAGE=android-build scripts/in-linux-container.sh \
  python3 scripts/check-screensaver-apk-assets.py cathedral \
  android/screensaver/build/outputs/apk/cathedral/release/screensaver-cathedral-release.apk
```

## Read the level mailboxes

| Mailbox | Frequency range in Hz | Cathedral envelope |
| --- | --- | --- |
| 600 | 32–70 | 350 |
| 601 | 70–150 | 351 |
| 602 | 150–330 | 352 |
| 603 | 330–710 | 353 |
| 604 | 710–1550 | 354 |
| 605 | 1550–3350 | 355 |
| 606 | 3350–7300 | 356 |
| 607 | 7300–16000 | 357 |
| 608 | Reduced motion, 0 or 1 | Hold camera, shorten travel, suppress ripples |
| 620–629 | Left channel, ten ranges from 32 to 16000 | Left wall's bars, 650–659 |
| 630–639 | Right channel, the same ten ranges | Right wall's bars, 660–669 |
| 640 | 1 once the sender has sent wall levels | Use 620–639 instead of spreading 600–607 over the bays |

Homeboard sends the wall levels only to Signal Cathedral, as a second array named
`walls`. The ten ranges meet at 60, 111, 206, 384, 716, 1332, 2480, 4617 and 8595 Hz.
A level of 0 is −65 dB and 1 is −5 dB.

Treat 600…608 and 620…640 as read-only in the level. For a first experiment put this
word in the Director and call it once per tick. Reserve 350 for its state
and bind a lamp’s height or intensity to that value.

```forth
: bass-envelope
  600 read-mailbox 0 max 1 min 350 read-mailbox -
  dup 0 > if 18 else 5 then *
  INDEXOF_DELTA_TIME read-mailbox .05 min *
  350 read-mailbox + 350 write-mailbox ;
```

A fast rise and slower release keep a kick visible across frames. Capping the
time step keeps the interpolation from overshooting after a stall.
[Cathedral’s Director](../../wflevels/signal_cathedral/director.fth) repeats this
for eight bands. A floor light turns on above 0.20 and stays on until the envelope
falls to 0.12. A brighter layer uses 0.63 and 0.48. This gap stops flicker
near a threshold.

The walls are meters. Each bay's bar is a flat sheet whose Z scale, mailbox 3042,
is its level, behind dark leading that never moves. A peak line above it holds for
a second and then falls a third of the wall each second. Bass is by the rose window.

The forecast is an independent path. A rise greater than 0.115 in
`max(B0, B1, 0.65 × B2)` latches an attack. Six past hit flags feed eight
hidden units and one output. The dotted ring shows the forecast before the
observation at 52% of a slot. Gold marks the observation. An error above
0.45 expands outward and one below −0.45 contracts inward. The fixed grid
runs at 96 slots per minute. The glass still follows music that falls off
that grid. After about 0.9 seconds below the activity threshold the Director
stops scoring silence and clears transient effects. Learned weights survive.

## Locate a quiet scene

| Observation | Next check |
| --- | --- |
| No picker entry | Check the Dream service, permission and preview metadata in the installed APK. |
| App opens but stays quiet | Start from Homeboard Preview. Check that playback is local. An external player or remote receiver provides no local samples. |
| Sound Check is also flat | In a debug Homeboard build, check the player and its analysis first. Try a known loud local passage. |
| Sound Check moves but the scene stays quiet | Check the exact target pair, calling package, session extra and request UID. Verify replies reach nativeBands and the roster loads the intended IFF. |
| Levels change but nothing lights | In a desktop bridge run drive 600 alone to 1. Watch 350 rise and 500 and 508 turn on. Return 600 to zero and verify both clear. |
| Both walls always match | The Homeboard build does not send `walls`, or the music is mono. Mailbox 640 is 0 in the first case. |
| Glass moves but the ring seems wrong | Check for rising bass edges and compare forecast 304, hit 305 and signed error 306. Sustained high frequencies light glass without a kick. |

Eight zeroes alone cannot distinguish silence from a disconnected sender.
Crab Choir’s inspector uses sequence 609, acknowledgment 610 and its own
Director state including 330…337. Cathedral uses some of that space for
scratch values. Do not interpret those as a Cathedral diagnostic strip.

Finish with a real Preview session. Pause and resume local playback, test
reduced motion, exit, then launch directly. Verify the quiet view returns
and no test rhythm starts. A desktop injection proves the scene can respond.
Only the paired device run checks the Android handoff end to end.
