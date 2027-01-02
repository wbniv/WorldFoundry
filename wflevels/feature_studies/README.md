# World Foundry feature studies

These are small, independent levels for **Features in action**. Each has its own Blender construction script, director and standalone IFF. None belongs to a game menu. See the [designs](../../docs/plans/2027-01-02-feature-studies.md) and [gallery build instructions](../../docs/release-2/README.md#build-the-studies).

## Play a study locally

From the root of the checkout, with Blender and the normal level tools installed, run the following.

```sh
python3 wflevels/build-study.py study_saturn
engine/wf_game -Lbuild/feature-studies/study_saturn-standalone.iff -width=960 -height=540 --no-fps
```

In Pocket Saturn, hold left or right to slide the lamp and release to freeze its position. Up shows the lamp, brass pieces and wall from the side. Space switches the calculated shadows. Down restores the opening alignment and restarts the sweep. The [catalog](../../docs/release-2/play/studies.json) lists the controls for every available study.

## Three pines

Drag the slider or hold Left or Right to resize the center pine. Space pauses or resumes automatic growth, Up toggles the rulers and Down resets the size to 1×. The outside pines keep their authored sizes. All three use the same mesh.

The [director](scalecard.py) takes the requested size from mailbox 730 and writes it to the center actor's X, Y and Z scale mailboxes. It reads the results back into 732, 733 and 734. The live display uses the X readback. The gallery build verifies the displayed zForth definitions against the standalone IFF, including the resolved actor number.

The release card scrubs through 51 engine captures. The playable card carries the selected size into the running level. To refresh both posters and the slider frames, run these commands with a current gallery web build.

```sh
python3 wflevels/build-study.py scalecard
python3 wflevels/feature_studies/scale_frames.py
python3 docs/release-2/media.py
```

The [capture script](scale_frames.py) checks all three axes for every size before saving the sheet.

## Block stack

In the playable gallery, tap a row to fire from the left. Left and right lower and raise the launch height and Space fires. Down or Reset rebuilds the entire stack. Each shot replaces the previous projectile while keeping the blocks in motion.

[The level](study_striker.py) owns the geometry, materials and camera. The [web host](../../docs/release-2/play/stack.js) runs [a small Jolt simulation](stack/stack.cpp) linked from the same Jolt archive as the browser player. The director applies the positions and rotations to ten actors. Opening the IFF by itself shows the starting arrangement. The live simulation requires the gallery host.

The host reads input from 716 and reports the number of shots in 730. Once 799 is set, mailboxes 800 through 859 contain six values per actor, the three position coordinates followed by the three Euler angles in revolutions. The blocks are ordered from left to right, bottom row first. The projectile comes last. Keep the camera and pointer projection in sync when changing the framing.

Run the normal web build before staging. The gallery builds the module in the Linux test container when the Jolt archive, C++ source or build script changes. Only opening this study loads the additional WebAssembly. Build the module before running `capture.py study_striker`. The poster uses a fixed number of Jolt steps after a low shot. The original [studio render](../../docs/plans/2026-12-31-world-foundry-2-card-artwork/jolt-physics.webp) uses reflective materials. The WF version uses a shaded floor and an enamel mark to show the ball spinning.

## How a level works

- [generate.py](generate.py) runs in a fresh Blender scene. A module named after the target builds the actors and returns zForth source. [scene.py](scene.py) resolves actor names only after construction and exports the scene through the regular Blender add-on. The ray shares the tested rig and mesh from [the POSE example](../../tests/fixtures/pose_ray/generate.py).
- Mailboxes 710 through 716 hold the clock, phase, switches and input history. Reserve 730 and above for the individual experiment. Direction keys drive the phase, Space switches the comparison, Up selects an alternate view or mode, and Down resets shared motion. In Clockwork hatchery, tap a cup to add or remove a chick. Space fills the next empty cup and clears a full set.
- Use native settings for features the renderer selects by property. Resolve field indices through the OAD catalog. For example, the mosaic switches **Static batching** on the existing rendering sheet. Kinetic bloom reads and writes the live **Palette** field. In the browser the action button edits the property directly.

## Check a comparison

Run the following with a current gallery web build. The tool serves only the chosen levels and runtime to a local Playwright page. It saves the opening WebGL canvas before composition, with the FPS display off.

```sh
python3 wflevels/feature_studies/capture.py study_canyon study_scales study_avenue
```

The camera starts at rest in these three levels. Press Space to compare first, then use left and right to explore. The [WebGL meter](../../docs/release-2/play/meter.js) counts calls and triangles on the level’s own context. For the avenue, it adds the current scene shader’s point-light count for each draw, including draws that reuse an earlier uniform upload. Each total describes one frame. The capture check compares the pixels from the two states and requires the relevant count to fall. These are workload measurements. A frame rate comparison would require replaying the full motion on the same device.

## Browser and desktop

Keep each director’s zForth definitions at the start of the script. The engine compiles through the last definition once and calls the remaining body every frame. The generator inserts the shared clock and view selection at that boundary. The capture tool checks for script errors and verifies that the clock advances before saving.

- **The instant of impact** uses the WebAssembly main loop. After Pause, Step resumes until the next completed frame. The player can still suspend the level when it loses focus.
- **Bathysphere** connects a depth slider to mailbox 730 in both directions. The level moves the wreck relative to the sub. **Unpacking the circus** counts bytes from the real compressed response and measures elapsed time from the request to the first engine frame. It keeps those figures visible even on a warm load.
- **Cabinet of wonders** carries its own versioned artwork from [the specimen capture](ammonite.webp). The build adds it with [about_art.py](../../scripts/about_art.py). The browser reads the label and thumbnail from the downloaded IFF. To update the art, review the cabinet’s new engine poster, copy it over the specimen capture, rebuild and verify the sheet.
- **First footprint** shares the [baseline generator](../baseline/generate.py) and its grid spacing. [The one-unit plinth](study_footprint.py) gives the little walker a jump target. The study keeps its own character and director.
- **The flipbook** plays a [desktop recording](../../docs/release-2/play/study_flipbook.mp4) beside the live wheel on request. The video uses a separate timeline so the visitor can pause or scrub it. Record into a fresh directory to keep other recordings intact.

```sh
root=$PWD
take=$(mktemp -d)
(cd "$take" && WF_REST_PORT=0 "$root/engine/wf_game" \
  -L"$root/build/feature-studies/study_flipbook-standalone.iff" \
  -width=960 -height=540 -rate30 --no-fps -record_video --frame-step-smoke=150)
ffprobe -v error -count_frames -show_entries stream=codec_name,width,height,duration,nb_read_frames "$take/output.mp4"
```

Wait for the encoder to finish before inspecting the file. Check the index at several points, then replace the reviewed clip and refresh the media inventory.

## Android TV

Build `study_beacon` and `study_reeds`, then run `python3 wflevels/feature_studies/check_signals.py`. It compares three WebGL renders with different Turn and Spread values and writes them to `build/feature-studies/lamp-*.webp`. It also pulses each Homeboard input from 600 through 607 separately and checks the corresponding envelope from 730 through 737. This local check covers the scene side of both interfaces.

Run `bash wflevels/feature_studies/pack-tv.sh` with the [Impasto game](../impasto_study/README.md) and [Crab Tanks companion](../crab_tanks/README.md) release APKs built. It creates signed test copies under `build/feature-studies/<id>-tv/probe.apk`, verifies the bundles and leaves the source APKs in place. **The probes retain their hosts’ application IDs. Installing them replaces the host apps.** Keep the originals for restoration. Use the [device coordinator](../../docs/device-coordinator.md) for the entire TV session.

1. **Remote lighthouse** needs an owned phone-controller session that can edit the Tourbillon **Lighting** sheet. Set Turn from 40 to 0 and back, then widen Spread from 48 to 100. Apply, return from Home and verify the values on reconnect. Keep the session address, PIN and QR code out of published footage.
2. **Spectrum garden** needs the [Homeboard Preview session](../../docs/howto/audio-reactive-screensavers.md) in the companion. Check band isolation, pause, resume, reduced motion and disconnect. The reeds stay at rest when a direct launch has no sender.
3. Record the input and visible result on Android and review the footage before enabling a labeled recording on the gallery. Leave the ordinary release cards visible throughout.

## Add a study

1. Choose a unique ID in [studies.json](../../docs/release-2/play/studies.json) and put that ID in the seventh field of its [feature row](../../docs/release-2/features.js). Keep it disabled during development.
2. Give it a module with a `build()` function and an optional producer in [build-levels.json](../build-levels.json). List the module, shared helpers and external dependencies. Build the standalone, exercise the controls and review the engine frame.
3. Register its poster and inputs in [sources.json](../../docs/release-2/sources.json). Refresh the media lock and add a visible action hint and image description to the catalog. Enable browser playback only where the demonstrated capability is available. The gallery keeps the feature card’s explanatory diagram when present.
