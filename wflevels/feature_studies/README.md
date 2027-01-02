# World Foundry feature studies

These are small, independent levels for **Features in action**. Each has its own Blender construction script, director and standalone IFF. None belongs to a game menu. See the [designs](../../docs/plans/2027-01-02-feature-studies.md) and [gallery build instructions](../../docs/release-2/README.md#build-the-studies).

## Play a study locally

From the root of the checkout, with Blender and the normal level tools installed, run the following.

```sh
python3 wflevels/build-study.py study_saturn
engine/wf_game -Lbuild/feature-studies/study_saturn-standalone.iff -width=960 -height=540 --no-fps
```

In **Soda fizz**, hold left or right to take over from the automatic run. The lamp moves opposite the requested direction, so the bubble shadow moves faster than the ring shadows. Aim for the opening in each hoop. Up shows the lamp, hoops, sphere and screen from the side. Space switches calculated shadows. Down restarts the automatic run. The level keeps the original study_saturn build target. The [catalog](../../docs/release-2/play/studies.json) lists the controls for every available study.

## Face to face

![The same star from Pepe’s and Ember’s sides of the observatory](../../docs/release-2/captures/studies/study_pair.webp)

Build `study_pair` and open **Face to face** under **Embedded rendering** on the playable page. Pepe looks at Ember on the left. Ember looks back on the right. Press ↑ to swap the cameras, Space to pause or resume, ← or → to guide the star and ↓ to reset. On desktop the standalone shows one view at a time. Use ↑ to switch sides.

The [browser player](../../docs/release-2/play/paired-view.js) downloads one IFF and runs it in two separate World Foundry instances. The first handles input and advances the phase. The second reads that phase and the camera switch from mailboxes 721 and 722 before each step. Its mailbox 720 selects the opposing view. The [director](study_pair.py) uses the same phase for the star and both characters. Mailbox 730 reports camera Y and 731 reports star Y. The player test checks for opposite camera positions and matching star positions. Each view draws the full scene independently.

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

Left and right lower and raise the launch height and Space fires. Down rebuilds the entire stack. In the playable gallery you can also tap a row to fire at it. Each shot reuses the ball and keeps the blocks in motion.

[The level](study_striker.py) is complete on its own. The nine blocks use Mobility **Rigid box** and the ball uses **Rigid ball**, so the engine's Jolt world moves them. The director aims, fires and resets them by writing the ordinary position, rotation and speed mailboxes. It behaves the same on desktop, in the browser and on TV.

Mailbox 730 counts the shots and 740 holds the launch height. Write a height to 741 to fire there; the gallery does this after a tap. In 737, bit *i* is set while block *i* is away from its starting place, counted from left to right with the bottom row first. Keep the camera and the pointer projection in [the page controls](../../docs/release-2/play/study-controls.js) in sync when changing the framing.

`capture.py study_striker` takes the poster 31 frames after a low shot, on a fixed clock. The original [studio render](../../docs/plans/2026-12-31-world-foundry-2-card-artwork/jolt-physics.webp) uses reflective materials. The WF version uses a shaded floor and an enamel mark to show the ball spinning.

## Loose cargo

A tray runs up and down a sloping track with six loose crates. Left and right take over the tray, Space drops another crate and Down loads it again. Driven gently, the load stays on. A hard start or stop slides it off.

[The level](study_cargo.py) needs no engine code of its own. The tray is an ordinary platform that the director moves through its position mailboxes, and the crates are **Rigid box** actors held by friction. Mailbox 730 counts the dropped crates, 731 the crates that left the tray, and 740 holds the tray's position. The seventh dropped crate reuses the oldest one.

## Ragdoll pile

Jointed human figures fall in one column onto a ruined yard, after Jolt's sample [160 Ragdolls in a Pile](https://www.youtube.com/watch?v=pwyCW0yNKMA). Left and right circle the pile, Space lets the muscles go limp or hold again, and Down drops a new pile. The page's slider picks 1 to 160 figures.

To use ragdolls or rigid bodies in another level, follow [Add physics to a level](../../docs/howto/physics-actors.md).

[The level](study_ragdoll_pile.py) spawns one figure per frame from five templates with different clothes. Each starts where it would be after falling since the start of the drop, so the column arrives as if it had been released at once. The number of figures and **Hold pose** are live settings (`RagdollPileSettings`); changing the number starts a new drop. Mailbox 730 counts the figures. Write a number to 736 to ask for that many.

When a physics step takes longer than the 1/60 s it simulates, the engine runs one step per frame and the pile falls in slow motion. The page then shows the speed.

The figure and the yard come from Jolt's sample data. They were made for Horizon Zero Dawn, and Guerrilla Games released them under [Jolt's MIT license](JOLT-ASSETS-LICENSE.txt). To make them again after building the [converter](../../wftools/jolt_assets/README.md):

```sh
assets=engine/vendor/jolt-physics-5.5.0/Assets
"$tool" figure "$assets/Human.tof" wflevels/feature_studies/human.json "$assets"/Human/dead_pose{1,2,3,4}.tof
"$tool" ground "$assets/terrain2.bof" build/ground.json 30
blender -b --factory-startup --python wflevels/feature_studies/pile_ground.py -- build/ground.json wflevels/feature_studies/pile_ground.json
```

[pile_ground.py](pile_ground.py) reduces the yard from 187,000 triangles to 35,000. It flattens flat sides and drops pieces that are too small to see at their distance. The yard is a `statplat`, because a `platform` collides as its bounding box.

`capture.py --gpu study_ragdoll_pile` takes the poster with 160 figures on a fixed clock.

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
