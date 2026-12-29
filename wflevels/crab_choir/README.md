# WF Crab Choir

A standalone World Foundry level and Android Dream. The only shared content
with Crabs is its model factory and Blender export helpers. No shore, menu,
Crabs APK or Aquarium bundle is needed.

See [Make a World Foundry screensaver react to Homeboard audio](../../docs/howto/audio-reactive-screensavers.md) to reuse this receiver in another level.

## Build and check

From the World Foundry root, use the Blender build container for
`bash wflevels/crab_choir/build.sh`. The level compiler tools and cdpack
must already be built. The result is `build/crab_choir/crab_choir-standalone.iff`
and the Android bundle under `android/screensaver/build/choir-assets`.
Run `python3 -m pytest -q tests/test_crab_choir.py` in the Linux test
container. Run `xvfb-run -a python3 wflevels/crab_choir/check.py` in that
container with WF_GAME pointing at a debug-bridge-enabled native executable.
The test checks the visible actors and pose results, then captures three frames.

Run `scripts/android-gradle.sh :screensaver:assembleChoirRelease` from the
repository root (it builds in the Android build container). Check the APK with
`WF_CONTAINER_IMAGE=android-build scripts/in-linux-container.sh python3 scripts/check-screensaver-apk-assets.py choir android/screensaver/build/outputs/apk/choir/release/screensaver-choir-release.apk`.
Use the coordinator for device installs and tests.

## Audio

Homeboard starts ChoirActivity for result. The versioned CHOIR_V1 Messenger
is passed only with this explicit launch. One request at a time asks for the
latest eight normalized levels. Each reply also carries reduced motion.
The Android host copies levels on the game thread into shared mailboxes
600 through 607 and the motion preference into 608. Missing updates expire
in 300 ms. Standalone launches and Android Dreams stay in quiet mode.

The Director reads the eight bands in order from bass to treble. Visibility
uses 240 through 263. The first companion joins above 40% and leaves below
27%, the second above 70% and below 57%. Pose results are available at
800 through 823. Use the desktop editor bridge for deterministic input.

## Sound Check

Add `-PsoundCheck=true` to the `scripts/android-gradle.sh` command to include the
diagnostic strip. Launch from Homeboard debug's Sound Check screen. The
Director echoes input sequence 609 in mailbox 610. The host reads that
sequence with smoothed levels 330 through 337 on the next game thread
pump. The strip compares the matching input with the level response.
Down runs the PCM sweep. Up drops updates for three seconds between
Ghost and Blue. OK freezes the strip. Left returns to the reference panel.
