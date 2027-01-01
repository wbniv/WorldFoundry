# World Foundry feature studies

These are small, independent levels for **Features in action**. Each has its own Blender construction script, director and standalone IFF. None belongs to a game menu. See the [designs](../../docs/plans/2027-01-02-feature-studies.md) and [gallery build instructions](../../docs/release-2/README.md#build-the-studies).

## Play a study locally

From the root of the checkout, with Blender and the normal level tools installed, run the following.

```sh
python3 wflevels/build-study.py study_saturn
engine/wf_game -Lbuild/feature-studies/study_saturn-standalone.iff -width=960 -height=540 --no-fps
```

In Pocket Saturn, hold left or right to slide the lamp and release to freeze its position. Up shows the lamp, brass pieces and wall from the side. Space switches the calculated shadows. Down restores the opening alignment and restarts the sweep. The [catalog](../../docs/release-2/play/studies.json) lists the controls for every available study.

## How a level works

- [generate.py](generate.py) runs in a fresh Blender scene. A module named after the target builds the actors and returns zForth source. [scene.py](scene.py) resolves actor names only after construction and exports the scene through the regular Blender add-on. The ray shares the tested rig and mesh from [the POSE example](../../tests/fixtures/pose_ray/generate.py).
- Mailboxes 710 through 716 hold the clock, phase, switches and input history. Reserve 730 and above for the individual experiment. Direction keys drive the phase, Space switches the comparison, Up selects an alternate view or mode, and Down resets shared motion. For another run of a spawning experiment, close and reopen its card.
- Use native settings for features the renderer selects by property. Resolve field indices through the OAD catalog. For example, the mosaic switches **Static batching** on the existing rendering sheet. Kinetic bloom reads and writes the live **Palette** field. In the browser the action button edits the property directly.
- The physics experiment drops an actor onto the sloping static mesh used by Jolt. The [Physics mobility path](../../wfsource/source/game/actor.cc#L816) creates a virtual character. The director changes only the starting side and resets the fall. The engine handles gravity and contact.

## Check a comparison

Run the following with a current gallery web build. The tool serves only the chosen levels and runtime to a local Playwright page. It saves the opening WebGL canvas before composition, with the FPS display off.

```sh
python3 wflevels/feature_studies/capture.py study_canyon study_scales study_avenue
```

The camera starts at rest in these three levels. Press Space to compare first, then use left and right to explore. The [WebGL meter](../../docs/release-2/play/meter.js) counts calls and triangles on the level’s own context. For the avenue, it adds the current scene shader’s point-light count for each draw, including draws that reuse an earlier uniform upload. Each total describes one frame. The capture check compares the pixels from the two states and requires the relevant count to fall. These are workload measurements. A frame rate comparison would require replaying the full motion on the same device.

## Add a study

1. Choose a unique ID in [studies.json](../../docs/release-2/play/studies.json) and put that ID in the seventh field of its [feature row](../../docs/release-2/features.js). Keep it disabled during development.
2. Give it a module with a `build()` function and an optional producer in [build-levels.json](../build-levels.json). List the module, shared helpers and external dependencies. Build the standalone, exercise the controls and review the engine frame.
3. Register its poster and inputs in [sources.json](../../docs/release-2/sources.json). Refresh the media lock and add a visible action hint and image description to the catalog. Enable browser playback only where the demonstrated capability is available. The gallery keeps the feature card’s explanatory diagram when present.
