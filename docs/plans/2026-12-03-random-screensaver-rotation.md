# Rotate random Aquarium and 3D Clocks screensavers

Status: implemented; Aquarium rotation and movement swept on cast1. Further device verification and cast2 deployment are pending.
Owner: World Foundry screensaver apps.

## Desired behavior

When the saved screensaver choice is Random, Aquarium and 3D Clocks start a
level from a shuffled list and, after the configured viewing interval, start
the next level from that list. Play every level once before repeating any.
When the list is exhausted, generate a new shuffle whose first entry differs
from the last entry played. Repeat for as long as the Dream remains active. A specifically selected level
continues to play without rotation. With fewer than two eligible levels, keep
the current one. Do not write the selected random level into saved settings.

Persist the shuffled list, the current position and current level separately
for each pack, so an interrupted Dream resumes the same sequence rather than
starting a new shuffle. Commit sequence changes atomically and use stable
manifest ids. On a roster change, reconcile the stored sequence against the
current roster without skipping new entries or replaying an already-played
entry before the remaining entries; document and test the chosen policy.
Persist a transition only once its target has actually started, so interruption
or a failed start cannot silently consume a level. On resumption, give the
resumed level a full interval unless elapsed-time persistence is implemented and
tested.

Add a **Change after** screensaver setting in minutes to both packs, defaulting
to **1 minute** (60 seconds) for now. Save it separately per app and expose it in
the device's screensaver settings, including the phone/tablet settings flow and
the existing provider used by Homeboard. It applies only to Random; a pinned
choice remains pinned. Propose an integer range of 1–60 minutes, validated on
every write. Read the saved value when the Dream starts; changes take effect
when the next Dream starts unless a safe live-update path is implemented and
tested. Do not expose a setting that has no effect before rotation works.

Each level gets the configured interval of actual running time; cancel scheduled work on
Dream stop or detach and do not start another level after the Dream ends. Apply
the new level's own launch settings on every transition. A missing saved level
already falls back to Random; treat that fallback consistently. Preserve the
existing behavior of explicit level launches, the playable menu and previews.

## Existing lifecycle and constraint

Both `AquariumDreamService` and `ClocksDreamService` call
`LevelLaunch.startChosen`; `LevelCatalog` draws from each package's manifest.
`TankPlayer` runs the native engine on a thread and kills its dedicated process
when the player stops because renderer and engine globals live for the process.
Calling `stop()` followed by `start()` in the same process is therefore not a
safe transition. However, the game already has a level loop: `RunLevel`
unloads the finished level and the shell chooses the next. Investigate that
existing path first; it may let Forth end each level and select its successor
without restarting the process. The current Android host passes a positional
level override, which `WFGame::RunGameScript` reapplies on every loop. Random
rotation must avoid that override and arrange a Dream-specific shell without
changing pinned launches or the playable menu.

Engine code changes require Will's explicit permission. First test the existing
level loop and a Dream-specific shell, using content and app-level changes
where possible. If engine changes prove necessary, document the smallest
change and obtain permission before editing engine code.

### Transition integration investigation

The current app passes a positional level, and `WFGame::RunGameScript` reapplies
that fixed override before every level load. The shell can select a successor
only when that override is absent. The persistent Forth mailboxes survive a
level transition but not process death, and the shell has no verified access to
Android's saved preferences or to a uniform random source. The native call
blocks until the engine exits; the Java Dream has no existing callback proving
that a new level actually loaded. Consequently the Forth sketch alone cannot
persist and acknowledge the shuffle across interruptions.

One possible engine change for discussion is an **opt-in level-loop bridge**:
when random Dream rotation is enabled, obtain the next manifest index from an
Android-owned, persisted queue rather than reapply the fixed startup override;
notify the Android host after the selected level finishes loading, so it can
commit that queue position. A timed exit may use the level's Forth director;
the host must supply its configured interval and reapply per-level settings.
Ordinary menus, pinned levels and non-Android backends retain their existing
path. Implement only after Will explicitly authorizes the engine changes.
An app-owned disposable renderer process is an alternative to assess; it
would need its own proven first-frame acknowledgment, surface and lifecycle
handling, and must not be assumed safe without testing.

### Proposed implementation and platform boundaries

This is a concrete proposal for review, not an implemented API. It needs
explicit engine-change authorization before editing the files under `wfsource`.

1. Define a small **platform-neutral, optional** level-loop interface in the
   game layer. It provides a next-level request and a level-loaded notification;
   callbacks carry a host context and the integer bundle index. No callback
   means the present behavior. Do not introduce JNI, Android types, a random
   generator, a clock or preference storage into the engine interface.
2. In `wfsource/source/game/game.cc`, after the shell executes and before
   `_overrideLevelNum` is applied, use the host-provided index only when the
   optional rotation hook is active. Otherwise keep the existing override and
   menu behavior exactly as today. Validate the supplied index against the
   bundle's actual level count before opening it; a bad or unavailable request
   must stop or keep the current level safely, never select an arbitrary one.
3. Notify the host after `LoadLevel` has completed successfully, before the
   first tick. The host uses that acknowledgment to atomically persist the
   prepared queue position; a failed load leaves the previous position intact.
   Whether construction alone is sufficient evidence of a successful start,
   or the acknowledgment must wait until a first rendered frame, must be
   proven in testing. Define thread ownership, callback lifetime, error handling
   and shutdown before implementing; never call Android UI code directly on the
   game thread.
4. The Android app owns a shared queue controller and storage for each package.
   It uses a cryptographically strong random source and unbiased Fisher–Yates,
   stores manifest ids and the current position in one atomic preference update,
   and prepares but does not commit the next position before the acknowledgment.
   It supplies indices by resolving ids against the actual manifest; changing
   roster entries is handled explicitly. The app owns the one-minute default,
   1–60-minute validated setting and user interface.
5. For the Forth timer, choose and audit a common per-level mailbox or a shared
   settings field for the interval. The host supplies seconds after each load,
   before the first tick; Dream variants include the timer alongside each
   existing director without replacing the original behavior. For Clocks this
   may require separate Dream variants rather than altering the playable bundle.
   Confirm that elapsed level time and suspend/resume behavior meet the stated
   interval. If a per-level injection cannot be made safe, update this proposal
   before implementing rather than silently changing the playable levels.
6. Android registers the hook only for Random Aquarium and Random Clocks Dreams;
   stop/detach unregisters it and invalidates pending work. A pinned Dream,
   launcher, preview and single-entry roster do not enable rotation. Build and
   runtime tests must verify their behavior remains unchanged.

Other platforms (Linux, macOS, iOS and Web) **do not gain automatic rotation**
from this change. They see the existing level loop with no registered host hook
and no Android dependencies; they must still compile and retain their current
launch, menu and level-transition behavior. A future platform may implement the
same optional host interface with its own persistence, random source and
settings UI; that is separate work. The Web backend has its own inverted level
loop, so no support there should be assumed from the native-loop hook alone.
Add platform-neutral tests for the absent-hook path and build checks for affected
backends, as well as the full Android device rotation test.

## Forth transition sketch

The build appends the following timer to each Dream level's director without
replacing the existing script. The optional engine hook exposes the configured
interval and active elapsed time as read-only mailboxes; both read as zero when
rotation is disabled. The saved shuffle and selection happen in the host.

In each Dream level's director, called every tick:

```forth
: wf-rotation-tick ( -- )
  1935 read-mailbox dup 0 > if
    1936 read-mailbox <= if
      1 INDEXOF_END_OF_LEVEL write-mailbox
    then
  else drop then ;
wf-rotation-tick
```

Mailbox 1935 is the interval in seconds (60 by default), and mailbox 1936 is
active monotonic elapsed time, reset on each level load. A zero interval leaves
pinned and non-Dream launches alone. The host supplies one index at a time and
commits it after the engine reports a successful load. It resumes the saved
current level first, then advances through the persisted sequence. Fisher–Yates
uses Java's bounded random draw; on a new cycle it reshuffles if the first entry
equals the last played, keeping all permissible shuffles equally likely. The
Forth timer has a real-VM test; full device verification remains required.

### Verification so far

On 2026‑12‑04, device observation exposed a rotation-injection regression:
the Forth loader treated the original Director tick as one-time setup because
the injected definition came after it. This froze fish and other Director-driven
animation while the independent timer continued. The injector now places the
timer definition before the authored script and appends only its call to the
per-frame body. A regression check uses the engine's actual source splitter on
all 12 Aquarium and 18 Clocks Directors. Corrected APKs have been built; the
corrected Aquarium sweep on cast1 (J‑1ba21f8c06a3) showed all 12 tanks and
changes between paired captures for each, including Discus, Clownfish and the
reefs. Discus sampled 29.6 FPS, Sea Stars 21.2 FPS, Jellyfish 46.3 FPS and
Arowana 60.9 FPS. These are individual on-screen samples, not averages. The
[sweep record](../../diagnostics/rotation-test/README.md) lists all tanks,
paired captures and available FPS samples. The full roster appeared before
the first repeat; the session continued into the next shuffle.

Both Android APKs build with the timer in their bundled levels, and their
bundle asset checks pass. The rotation queue, interval handling, engine hook,
and Forth timer have local tests. The corrected APKs installed and passed the
launcher check on cast1 and the tablet. Both corrected APKs installed and
passed launcher checks on Pixel; the Clocks recheck was J‑97ebb2e6aaed. Cast2
installations await coordinator recovery.

Before the animation fix, Random Clocks on cast1 advanced at one-minute intervals and resumed the same
Cuckoo Village after dismissal. Sessions J‑e0584458170f and J‑3e5b9d61e4c3
captured the run in `docs/diagnostics/rotation-test/`. There is a three-minute
gap between sessions and the queue logs were not retained, so the screenshots
do not establish every entry of a complete cycle. The corrected Clocks build
subsequently showed at least 25 transitions on cast1 in J‑e63e960aefd1, and
Tide Harbour appeared both before dismissal and after restart in J‑5386ff952d10.
Because the longer capture began partway through a saved shuffle, it did not
prove all 18 entries before rollover; the interruption frames do not prove the
exact saved queue position. Corrected Aquarium returned to Jellyfish after
Home and a delayed idle restart (J‑f17473072f20 and J‑034993b63353).
A later run confirmed Aquarium restored Lionfish at the same saved position 7
of 12 and then advanced through positions 8, 9 and 10 (J‑ac153644da31).
A subsequent cast1 test of the newer installed Clocks APK restored Cuckoo
Village at the same saved queue position, 15 of 18, after Home and idle restart
(J‑66125d8f514b). That session did not advance during the next approximately
83 seconds; its installed APK has not yet been inspected, so this is a possible
rotation regression, not a diagnosis of its cause.
On cast1, pinned Aquarium stayed on Clownfish and pinned Clocks stayed on
Cloudgate Gompa for over two minutes. A single-entry Aquarium test fixture
also displayed moving Clownfish for over two minutes. A single-entry Clocks
fixture displayed animated Minute Machine for over two minutes; stills alone
do not exclude a same-level reload in either case.
Follow-up cast1 checks held each single-entry Dream in the same activity over
135 seconds, with no subsequent engine initialization markers in the captured
log (J‑5e247801fcae and J‑ed579abcab2e). The Clocks display advanced and the
Aquarium fish changed position. The log does not exclude a silent reload.
Touch settings were exercised for both packs on Pixel and tablet. Four
30-second cast1 Aquarium profiles confirmed 19.58–22.13 FPS for the lowest
sampled tanks; render CPU time was the largest measured component. Separate
cast1 one-level launcher profiles measured Clocks at 29.97–57.98 FPS across
three sampled levels. Details,
limitations and evidence are in the [sweep record](../../diagnostics/rotation-test/README.md).
An instrumented Dream also produced ten bounded FPS-log collections alongside
the scene captures. The samples ranged from 7.37 to 60.06 engine FPS; a
20-minute capture gap means this evidence does not prove a continuous shuffle.
The slowest window straddled a transition; four windows after the load marker
for Cuckoo Village measured 20.10–23.49 engine FPS on cast1.
A subsequent 580-second instrumented run recorded seven further transitions,
including a non-repeating shuffle boundary, with 91 isolated five-second
engine FPS windows (J‑88132683dd0a). A subsequent current-source release build
passed packaged timer checks, was installed on cast1 and advanced through two
Dream transitions (J‑f5566938d0dd). See the sweep record for hashes, timing
method and limits.
On cast1, the original chooser could not reach the interval controls with a
remote. The shared chooser focus fix passed increase, decrease and return to
the list in both packs (J‑a8e2afbfcbc2 and J‑4ca813b3abe9).
Cast1's earlier temporary Aquarium FPS,
selected screensaver and idle timeout were restored by jobs
J‑32e51501b2fe, J‑bfef08a2e157 and J‑d49e3d70bcf7, respectively. The
subsequent tests temporarily set the Clocks interval and idle timeout to one
minute; J‑17a8e395bbf8 and J‑f981399cd977 restored their prior values of 11
and 10 minutes, and J‑62cf0257b273 restored the pinned Gompa choice.
Saved values take precedence over the one-minute default.

### Pending verification

- Verify a complete 18-clock shuffle and its boundary on the current release
  build. The Dream FPS samples are intermittent and do not cover every scene.
- Verify no same-level reload in either single-entry case.
- Complete pinned, single-entry and touch dismissal checks on a touch device.
  The tablet reconnected and reported the Dream service running while charging,
  but the trigger's screenshot showed the launcher and the connection dropped;
  its original settings were restored. See the sweep record for the jobs.
- Complete the queued cast2 installs after recovery and verify the builds there.
- Investigate the confirmed low cast1 Aquarium frame rates if performance work
  is requested; the profiles do not isolate the underlying cause.

## Work

1. Prototype the existing level-loop transition and Dream-specific shell,
   including its initial selection and the positional-override constraint.
   Measure the visible gap, memory behavior and reliable Dream shutdown.
   Document the result and any engine permission needed.
2. Add a shared, testable rotation policy: an unbiased persisted shuffle, no
   repeat until all levels have played, and no immediate repeat across shuffle
   boundaries; a monotonic configurable interval; no timer
   for a pinned choice or a one-level roster; and cancellation on stop. Handle
   a missing current entry and settings changes without writing a choice.
3. Implement and expose the shared interval setting in both packs and connect
   it to the proven Dream lifecycle and Forth timer. Keep pack-specific settings and
   the screensaver bundle's existing roster order and ids intact. Guard against
   stale timer callbacks, surface loss, repeated start/stop and engine failure.
4. Update the screensaver README, the combined-pack HOWTO, and any actual
   screensaver creation templates or instructions so new multi-level packs
   inherit or deliberately opt into the same policy. Describe pinned choices,
   Random, timing and the single-level case.
5. Test deterministic draws, no immediate repeats, roster edge cases, saved
   preferences, persistence, interruption, failed start, roster changes and
   timer cancellation using an injected clock/random source.
   Run Android lifecycle and build checks. Freeze the two APKs and use the
   shared coordinator for real Dream sessions on the available devices;
   set Change after to **1 minute** for device testing, and run each pack for
   **num_levels + 1 transitions**. Record the level sequence and confirm one
   complete cycle, rollover to a fresh shuffle and no boundary repeat; interrupt
   and resume partway through to verify persistence. Verify correct settings, continued animation,
   cleanup, and no relaunch after dismissal. Also verify the saved default is
   1 minute and the timer receives 60 seconds. Respect personal
   reservations and record any untested device.

## Acceptance

- Random Aquarium and Random 3D Clocks each follow a persisted, unbiased
  shuffled roster, transition after the saved interval (1 minute by default),
  and play every entry before a repeat. A new shuffle avoids an immediate
  repeat across the boundary; interruptions resume the persisted sequence.
- The setting is discoverable and editable on TV, Pixel and tablet, persists
  across restarts, validates its range and supplies the timer in both packs.
- Pinned levels remain pinned; single-entry rosters do not spin or restart.
- The Dream stays visible and responsive to dismissal throughout transitions;
  no native state leak, crash or orphaned process appears across repeated runs.
- Tests, documentation, authoring instructions and applicable templates agree
  with the behavior; device evidence and any remaining limitations are recorded.
