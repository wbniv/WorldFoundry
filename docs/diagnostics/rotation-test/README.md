# Aquarium rotation and movement sweep, 2026‑12‑04

Cast1 ran the corrected Aquarium Dream in Random mode with a one-minute
interval, using APK SHA‑256 `e3af19812ae79903edbd0448b89ac1a8400c095bb5b225a6a89aa64e095bca46`.
Remote session J‑1ba21f8c06a3 captured frames from 09:57:35 to
10:20:09 local time. All 12 roster entries appeared before the first repeat;
the sweep continued into the next shuffle. The paired stills below are about
20 seconds apart and show changes in the scene outside the FPS overlay.
The Lionfish pair is from the second shuffle. Camera motion can also contribute
to a changed image; the captures show that the affected scene is no longer
the identical frozen frame observed before the fix.

FPS values are individual readings from the on-screen engine counter, not
averages or worst-case measurements. The overlay was enabled by the Sea Stars
setting during the run and became visible after that tank loaded.

| Tank | Compared frames | Sample FPS |
| --- | --- | ---: |
| Tiger Barbs | `aquarium-fixed-01.png`, `aquarium-fixed-02.png` | 32.0 |
| Thai Reef Anime | `aquarium-fixed-05.png`, `aquarium-fixed-06.png` | 19.8 |
| Betta | `aquarium-fixed-07.png`, `aquarium-fixed-08.png` | 57.5 |
| Planted Urchin | `aquarium-fixed-10.png`, `aquarium-fixed-11.png` | 19.0 |
| Clownfish | `aquarium-fixed-13.png`, `aquarium-fixed-14.png` | 58.1 |
| Sea Stars | `aquarium-fixed-17.png`, `aquarium-fixed-18.png` | 21.2 |
| Discus | `aquarium-fixed-20.png`, `aquarium-fixed-21.png` | 29.6 |
| Jellyfish | `aquarium-fixed-23.png`, `aquarium-fixed-24.png` | 46.3 |
| Arowana | `aquarium-fixed-26.png`, `aquarium-fixed-27.png` | 60.9 |
| Blue Shrimp | `aquarium-fixed-29.png`, `aquarium-fixed-30.png` | 35.3 |
| Thai Reef | `aquarium-fixed-32.png`, `aquarium-fixed-33.png` | 22.0 |
| Lionfish | `aquarium-fixed-50.png`, `aquarium-fixed-51.png` | 51.8 |

The observation session ended before its planned final frame, after the full
roster and rollover were captured. It did not test interruption/resumption of
the corrected build. Restore jobs J‑32e51501b2fe, J‑bfef08a2e157 and
J‑d49e3d70bcf7 completed and returned the Sea Stars FPS setting, selected
screensaver and idle timeout to their previous values.

## Follow-up checks

- Pixel Clocks launcher check J‑97ebb2e6aaed completed using the corrected APK;
  its installed SHA‑256 matched `aa172af7505a4508a8feb91f243a3581fab013b73ae3916fe717cbd36ccedd0a`.
  Evidence: `pixel-clocks-check/`.
- On the tablet, Aquarium chooser job J‑abc83e86882e changed the interval from
  1 to 2 minutes and back by touch. On Pixel, Clocks chooser job J‑f83341268d10
  did the same. Frames and receipts are in `touch-settings/`; both coordinator
  sessions restored their temporary screen settings. Clocks on the tablet
  passed the same touch check in J‑bf576f56c65f. Aquarium on Pixel changed from
  1 to 2 in J‑5f3e17b81798; the screen changed before the return tap, so
  J‑38a2a80684c9 reopened the chooser and verified restoration to 1 minute.
- `RotationQueueTest` passed in the Linux test container, including its
  single-entry queue check. This is a policy test, not a device Dream run.
- The tablet's Aquarium Dream trigger J‑11d3015be2e5 failed because dream on
  sleep was disabled. Its 10-minute idle timeout and Clocks Dream selection
  were restored by J‑0d0ffaa6c469 and J‑b3bbe801c594.
- Cast1 Clocks capture J‑375208b229a0 ended early after frames 00–26. These
  frames are a partial sequence, not the requested complete rotation test;
  they do not display FPS. The device was then occupied by another job.
- Replacement captures J‑a14e43a311f5 and J‑9de7de31b9fe also ended early;
  the latter has 15 frames in `clocks-mcp-partial/`. J‑e63e960aefd1 captured
  59 frames over approximately 27 minutes in `clocks-full-cycle/`. Visual
  review found at least 25 scene changes, exceeding 19 transitions. The
  observation started partway through an existing shuffle and does not
  establish that all 18 distinct entries occurred before a rollover.
  The timeline also has a 112-second gap between frames 043 and 044, during
  which one or more intermediate scenes could have been missed.
  The first captured frame of each distinct visible run, in order, is 002,
  005, 007, 009, 011, 013, 016, 018, 020, 023, 025, 027, 030, 031, 033,
  036, 038, 040, 042, 044, 045, 048, 050, 053, 056 and 058. Frame 001 shows
  Home before the Dream started. The capture records no FPS overlay; the
  separate tablet frame-rate measurements below do not supply cast1 FPS.
  Paired stills also show changing scene content: the colored hands in frames
  018/019, the displayed time and domino sequence in 013/015, digital time
  in 025/026, and lava blobs in 045/047. These observations establish motion
  in those scenes; they do not establish that every mechanism in every clock
  is animated correctly.
- A follow-up with the existing `--frame-profile` switch enabled captured
  38 stills at approximately 20-second intervals in J‑081fb4460c0d before a
  transport failure. Coordinator readd J‑ca3a67fe7d0d recovered cast1; the
  partial evidence is in `clocks-profile-partial/`. Later jobs had launched
  Clocks before J‑f64ab87651a9 collected its log, so that log cannot provide
  FPS for this run. The earlier 25-transition observation remains the longer
  sequence evidence, and the separately measured FPS figures below are not
  from a Dream rotation. J‑2ee0efb701af and J‑f41eadea759a restored the
  prior 11-minute change interval and 10-minute idle timeout. At collection,
  the selected clock was already Cloudgate Gompa.
- A second instrumented Dream run collected frames in two-minute remote
  sessions and the engine log between sessions. The temporary APK is the
  corrected Clocks APK with `--frame-profile` added to `assets/wf_args.txt`;
  it has SHA-256 `cdccffe7dcd3467668f4a72bd88584dbc1085b34c1871391417e2c8816198fc9`.
  Its profiler reports a monotonic start and end for each roughly five-second
  window and a frame count; dividing the count by the measured window length
  gives engine frames per second, not a presented-frame measurement. The ten
  collections are in `clocks-periodic-round-00/` through `-09/`, each
  with six stills, an input timeline, and a `frame-profile.log` excerpt.
  The first four excerpts contain five, eight, six and six complete windows,
  with ranges 29.96–37.98, 49.71–52.88, 29.96–39.51 and 34.54–59.96 FPS.
  Collection jobs are J‑e0a1c9c76af7, J‑0faaf8a0622c, J‑93748e28ca00 and
  J‑800fb4d58b24. The sampled windows do not cover every moment of the run.
  The fifth and sixth collections, J‑7ec23d520008 and J‑75740fbb6f86, have
  eight and three windows spanning 39.84–42.75 and 29.57–59.92 FPS. The next
  remote session initially encountered a competing coordinator probe; capture
  then resumed. The last frame of round 5 and first frame of round 6 are
  20 minutes 36 seconds apart, so transitions in that gap are unobserved and
  the two portions do not establish a continuous shuffle or its boundary.
  The last four collections, J‑2f1746d39eba, J‑5be63b244f95,
  J‑2dbab2e29740 and J‑613380e4d3c1, have four, seven, eight and five
  windows spanning 58.30–59.95, 30.42–53.10, 59.83–60.06 and 7.37–23.49
  FPS. In the last collection, the 7.37 FPS window straddles a level load:
  its `level-load: index=5` marker identifies Cuckoo Village in the frozen
  catalog. The four subsequent windows, entirely after that load, measured
  20.10, 23.49, 22.87 and 22.39 engine FPS. Their mean render CPU times were
  37.42, 29.51, 30.56 and 30.83 ms respectively. The transition window also
  includes the outgoing scene and cannot be attributed to Cuckoo alone; the
  excerpts do not identify every other sampled level.
  Other windows wholly after recorded loads identify Dutch Cuckoo Village
  (29.96–37.98 FPS in round 0 and 30.42–33.85 in round 7), Train Loops
  (59.73–59.96 in round 3), and one Lantern Bridge window (29.57 in round 5).
  These indices were checked against the test APK's bundled manifest.
  The first frame of each visibly different scene, by round and frame, is
  00-00, 00-04, 01-00, 01-02, 01-05, 02-01, 02-04, 03-00, 03-03, 04-00,
  04-02, 04-05, 05-01, 05-04, 06-01, 06-04, 07-00, 07-03, 08-00, 08-02,
  08-05, 09-00 and 09-03. Paired stills show movement in multiple scenes,
  but camera movement alone does not verify every animated mechanism.
  J‑86dbcdc73b0b restored and launcher-verified the APK installed immediately
  before this run (`e0fc8205dd63520f35e6b953b3e2069c88c23d9798c4e3950527cf437a5cda98`);
  J‑46d342bbc256, J‑9e28672008d1 and J‑a691481c6a6d restored Cloudgate
  Gompa, the 11-minute interval and the ten-minute idle timeout.
  A later attempt to collect older queue logs was cancelled when it was found
  to target that older APK after another session had installed a newer build.
  J‑e55aac4421c5 reinstalled and launcher-verified that newer APK
  (`013272602f9381578e9f39aa841d44e1eb44a3a2d61f32576c842da3ccad3d8c`).
  `python3 scripts/summarize-dream-fps.py <frame-profile.log> ...` reproduces
  these window counts and ranges from the saved monotonic timestamps.
- Clocks resume session J‑5386ff952d10 showed Tide Harbour before Home and
  after idle restart, with Home visible in between (`clocks-resume/`). There
  was a 23-second gap between the pre-dismissal frame and the Home input, so
  this does not independently establish the exact persisted queue position.
- Aquarium session J‑f17473072f20 showed Jellyfish immediately before Home,
  then Home for the next two minutes (`aquarium-resume/`). The engine log
  collected by J‑eb12a88e7e13 ends with `HALStart returned`; its selected
  Aquarium Dream was not running at collection time. The separate idle trigger
  J‑034993b63353 eventually observed Aquarium and captured Jellyfish again
  (`aquarium-resume/restarted-jellyfish.png`). This
  confirms the same tank after restart; it does not prove later queue order.
  Restart took several minutes despite the one-minute idle setting.
- A later six-minute cast1 run J‑ac153644da31 reused the installed corrected
  Aquarium APK with the TV chooser fix (SHA-256
  `37f0ad297a1f9e3372c76b6f742e6634cd2230d1d352f04f07d2ff16623d6f20`).
  The rotation log records Lionfish at position 7 of 12 before Home and again
  at position 7 after idle restart, followed by Planted Urchin, Blue Shrimp
  and Clownfish at positions 8, 9 and 10, approximately 60 seconds apart.
  The frames, foreground timeline and extracted log are in
  `aquarium-resume-queue/`. J‑2ca239ce5f28 and J‑f3a031816f34 restored the
  previous ten-minute idle timeout and Clocks screensaver selection.
- Single-entry fixtures were prepared by retaining only the first catalogue
  entry in each corrected APK, which maps to bundle index zero. All other
  archive entries except signing metadata were byte-compared against the
  corrected APKs. Aquarium fixture J‑cc7e037e9a1e ran on cast1 in Random;
  J‑bb9dd5a452cf frames 017 and 023 show Clownfish with movement over 135
  seconds. Stills establish the displayed tank, not absence of a same-tank
  reload. The corrected Aquarium APK restoration is J‑061a26a28c37.
- The corrected Aquarium Dream was pinned to Clownfish with a one-minute
  rotation setting. J‑68e0bafd7957 frames 005 and 011 show Clownfish more
  than two minutes apart, with fish movement; frame 015 shows Home after
  dismissal. This confirms the choice stayed pinned, while stills alone do
  not prove that no reload occurred. J‑4f8d7465ead6 restored Random.
- Pinned Clocks stayed on Cloudgate Gompa with moving camera and snow for
  171 seconds in J‑72e9a925151c (frames 004 and 011); frame 015 shows Home
  after dismissal. Stills alone do not exclude a same-level reload.
- A one-entry Clocks fixture held Minute Machine for 136 seconds, with
  animation visible in J‑6e96454f8a9e frames 005 and 011. J‑87c1f797f4f9
  restored the corrected APK. Stills alone do not rule out a same-level
  reload; the one-entry queue test also passes and the Dream only enables
  timed rotation for catalogs with more than one entry.
- Follow-up single-entry checks J‑5e247801fcae (Clocks) and J‑ed579abcab2e
  (Aquarium) each captured the same Dream activity at 90, 155 and 225 seconds
  after the input script began, with a one-minute change interval. The first
  and last captures are 135 seconds apart. The Clocks display advanced from
  21:12 to 21:14; the Aquarium fish changed position. In both logs, the Dream
  process emitted its initialization markers once at startup and no further
  initialization markers during the observation. This strengthens the
  no-reload evidence; it does not independently rule out a reload that emits
  no initialization markers. Captures, timeline and extracted markers are in
  `clocks-single-stability/` and `aquarium-single-stability/`.
- The local queue test now also checks, across 100 shuffled cycles, that a
  restored queue retains its saved order and next unplayed level. This covers
  the policy in isolation; the device captures above establish same-level
  resume but do not independently inspect the saved queue on Android.
  A deterministic 120,000-draw sample each for initial shuffles and cycle
  rollovers checks that all allowed three-level orders occur within 3.34% of
  equal counts, with the previous level excluded from the first position at
  rollover. This is a regression check, not a mathematical proof of fairness.
- Tablet retry J‑01dbbdd28101 restored wireless control. A pinned Clocks
  idle test required charging and temporarily disabled the tablet's powered
  stay-awake setting. J‑29fcf3c6d345 observed the Dream service running,
  but its screenshot showed the launcher; the coordinator restored the
  launcher during job cleanup, and the later frame also showed the launcher.
  This is not evidence of pinned behavior or touch dismissal. J‑3982918257a1,
  J‑2e292e564e19 and J‑287fc2c18fe5 restored powered stay-awake value 3,
  Random Clocks and the original sleep settings. A subsequent setup attempt
  failed at transport connection, and its remaining queued changes were
  cancelled. Touch Dream checks remain pending a stable wireless connection.
- The original TV chooser trapped directional focus in the level list, so the
  interval buttons could not be reached. A shared Android chooser fix was
  tested on cast1 using APKs that differ from the corrected test builds only
  in `classes.dex` and signing metadata. In both Clocks J‑a8e2afbfcbc2 and
  Aquarium J‑4ca813b3abe9, Up reached the plus button, Center changed the
  interval from one to two minutes, Left and Center restored one minute, and
  Down returned focus to the first row. Frames 002, 004 and 006 in the
  respective `cast1-*-tv-settings/` directories document those steps.
  The shared chooser's Java model checks passed (72 checks); the metadata
  suite had 11 passes and one failure because the separately developed Advent
  flavor declares `@xml/advent_dream` instead of the test's `@xml/dream`.

The lowest Aquarium readings were 19.0 FPS (Planted Urchin), 19.8 (Thai Reef
Anime), 21.2 (Sea Stars) and 22.0 (Thai Reef). These correspond to roughly
45–53 ms per frame if sustained, but they are individual overlay samples;
they do not establish the average, frame-time distribution or cause. A sustained
same-device profile is needed before drawing a performance conclusion.

Four 30-second cast1 profiles after a 10-second warmup corroborated the low
readings. They use the corrected APK with only the existing frame-profile
switch added and run each selected level through the launcher, not the Dream:

| Tank | Presented FPS | p95 frame interval | Missed refreshes | Job |
| --- | ---: | ---: | ---: | --- |
| Planted Urchin | 19.58 | 66.73 ms | 100.00% | J‑8639600197a5 |
| Thai Reef | 22.13 | 66.73 ms | 94.61% | J‑9158a566eb3f |
| Thai Reef Anime | 20.36 | 66.73 ms | 93.10% | J‑c624e9dbf766 |
| Sea Stars | 22.11 | 50.05 ms | 98.80% | J‑bfd897a54f4b |

The last engine profiler window in each run reports mean render CPU time of
39.8, 33.5, 36.2 and 36.5 ms respectively; Planted Urchin additionally has
17.2 ms mean Director time in that window. Render is the largest measured
component in these samples, though the result does not isolate the underlying
cause or establish a regression. Coordinator summaries and extracted engine
profiler lines are in the corresponding `cast1-*-profile/` directories;
full raw logs remain in the coordinator evidence. The corrected APK
restoration is J‑39b5033d7249.

As a cross-device reference, J‑389ab30f7e43 ran Planted Urchin on the tablet
for 30 seconds after a 10-second warmup: 60.82 presented FPS, 16.58 ms p95,
and zero missed refreshes in the coordinator's sample. The temporary APK
differs from the corrected APK only by `--frame-profile` in `assets/wf_args.txt`;
the original APK was restored and launcher-verified by J‑32e6eaf18e53. This
different device and test do not explain or validate the cast1 sample. The
measurement and profiler excerpt are in `tablet-plants-main-profile/`.
Sea Stars measured 60.78 FPS and 16.57 ms p95 over the same 30-second
profile window on the tablet (J‑5e537cf68fac); evidence is in
`tablet-seastars-main-profile/`. These use one-level launcher runs, not Dream
rotation, and are not substitutes for a cast1 measurement.
Thai Reef Anime measured 60.79 FPS and 16.48 ms p95 (J‑91b4efabe095), in
`tablet-reef-anime-main-profile/`. The initial Thai Reef profile was blocked
by disconnection; retry J‑c5200a2bbc50 measured 60.79 FPS and 16.53 ms p95
(`tablet-reef-main-profile/`). J‑b53307eb59d8 restored and launcher-verified
the original APK after the first profiles; J‑4b592f061bd6 restored and
launcher-verified it again after the retry.

For reference, 30-second tablet profiles of the Clocks test APK measured
60.67 FPS / 16.52 ms p95 for Cloudgate Gompa (J‑69e24299519c) and 60.81 FPS /
16.49 ms p95 for Lantern Bridge (J‑6c9680dbbbb6). The APK adds only the
existing frame-profile switch; these are one-level launcher measurements,
not measurements from the cast1 rotation.
Cuckoo Village measured 60.10 FPS / 16.53 ms p95, with 1.16% missed refreshes
in the same 30-second window (J‑1c2ad2d62fc7,
`tablet-cuckoo-profile/`).

The same 30-second one-level launcher profiles on cast1 measured Cloudgate
Gompa at 30.00 FPS / 33.37 ms p95 (J‑b9b4697463ed), Cuckoo Village at
29.97 FPS / 33.37 ms p95 (J‑d3f54d9997bf), and Lantern Bridge at 57.98 FPS /
16.68 ms p95 (J‑06d71e4ce174). These are separate from the Dream rotation,
using a test APK with only the existing frame-profile switch added. The
corrected Clocks APK was restored and verified by J‑06fc50e488b6.

J‑66125d8f514b exercised interruption on the newer Clocks APK already installed
on cast1 (SHA-256 `013272602f9381578e9f39aa841d44e1eb44a3a2d61f32576c842da3ccad3d8c`).
Its log records Cuckoo Village at queue position 15 of 18 both before and
after Home and the idle restart. The third capture, approximately 83 seconds
after the second load, still showed Cuckoo and no later load was logged; this
session did not establish a subsequent transition. The installed APK's contents
were not inspected, so the cause is unconfirmed. Captures, timeline and the
extracted rotation log are in `clocks-resume-queue/`. The prior Gompa selection,
11-minute interval and 10-minute idle setting were restored by J‑a89ded82e545,
J‑bb2643380462 and J‑c2173ef33c0d.

J‑88132683dd0a ran the corrected Clocks APK with the existing frame-profile
switch on cast1 for a further 580 seconds. Its rotation log records Cuckoo
Village, Tide Harbour, Lantern Bridge, Hour Tree, Tide Harbour, Anamorphic
Shards, Mirror and Haze, and Metronome Forest at queue positions 15, 16, 17,
0, 1, 2, 3 and 4, respectively. The boundary moved from Lantern Bridge to
Hour Tree, with no immediate repeat. Twenty timed frames and the extracted
rotation log are in `clocks-profile-long/`.

The engine log is append-only and contains earlier sessions. To isolate this
run, `frame-profile.log` retains complete frame windows whose monotonic start
and end fall between the input timeline's device-uptime anchor and 580 seconds
after it. Its 91 windows range from 17.36 to 59.99 engine FPS; these are not
presented FPS, and individual windows can straddle level loads. The TV's
previous pinned Gompa, 11-minute rotation interval and 10-minute idle timeout
were restored by J‑9c78d334882d, J‑caf0143eb740 and J‑47aba7f4e611. The APK
previously installed was SHA-256
`b7edca09348d8065c284aaec7c3d140d13d897007ebceaf013bf9bada9d50c66`;
its exact artifact was unavailable in coordinator staging and the workspace,
so the instrumented APK initially remained installed.

Using only windows wholly between the logged load times, the same run sampled
Cuckoo Village at 29.78–30.05 FPS, Tide Harbour at 44.65–52.33 and 54.54–57.75
on its two visits, Lantern Bridge at 42.57–54.53, Hour Tree at 39.48–41.24,
Anamorphic Shards at 59.73–59.96, Mirror and Haze at 59.89–59.99, and
Metronome Forest at 49.27–50.53. These are five-second engine windows, not
presented FPS. The following command reproduces the ranges, aligning logcat
wall times with the device uptime anchor in the input timeline:

```sh
TZ=Asia/Bangkok python3 docs/diagnostics/rotation-test/summarize-scene-fps.py docs/diagnostics/rotation-test/clocks-profile-long
```

The prior artifact had been superseded by ongoing level updates. The current
sources were rebuilt with `task build-clocks-apk`; its packaged-roster and
per-level rotation-timer checks passed. The frozen release APK SHA-256
`8422f9be1fff91479c6d3b3c288d573349df5176867e0da3c7227039124cb7cf`
was installed and launcher-checked on cast1 by J‑b5f6ff5499df, replacing the
instrumented APK. In J‑f5566938d0dd, its Dream resumed Metronome Forest at
position 4, then advanced to Triple-axis Tourbillon and Moon Lantern at
positions 5 and 6, approximately 60 seconds apart. The extracted log and
captures are in `clocks-current-rotation/`. The pinned Gompa selection,
11-minute interval and ten-minute idle timeout were restored by J‑8724c33bb308,
J‑503000966841 and J‑2e008fe76e4f.

A further current-build profiling attempt, J‑ef6b8fd7ef98, captured the
launcher in all 20 frames and no running Dream. The Clocks Dream was selected
and enabled, with activation on sleep and a one-minute idle timeout before the
run (J‑c7a2f65ccf25). The cause of the missing idle start is unknown; this run
does not add rotation or Dream FPS evidence. The two following capture jobs
were cancelled, and J‑27e6c9684ce2 restored the current release APK. Original
timing and pinned settings were queued for restoration by J‑6d8db6976b34,
J‑e81c7ce50af2 and J‑281e8af4dfed.
