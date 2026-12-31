# One condo walkthrough

**Original review, 31 December 2026.** Ship one interactive walkthrough. Retire the separate touch and tour builds after their controls and tests work in the main level. Preserve the balcony design source and its inspection tools. The [release gallery](../release-2/index.html#demos) already shows one condo. The review below describes the starting point.

## Follow-up

The [walkthrough settings](../../wflevels/condo_639_640/condo_639_640.md#walkthrough-settings) now select the controls, guided tour and balcony fitting in one bundle. The old touch and tour builds are retired. The full-size inspection workflow remains available separately for design work. The walkthrough uses an architectural representation without moving retainers or electrical diagrams.

## Packaging before consolidation

The [Android bundle test](../../tests/test_condo_android.py) checks that the condo app packs the ordinary `condo_639_640` level byte for byte. Removing the other three builds would save **no space in that app**. Their tracked directories and root level files total about 28.4 MB of checkout data before deduplication. Removing generated copies would save less if we retain the design sources.

The [walkthrough](../../wflevels/condo_639_640/condo_639_640.md) already has camera inspection, remembered positions in both units, telescoping doors, a motorised balcony shade and site lighting. The [generator](../../wflevels/condo_639_640/blender_create_condo.py) chooses the controls and route at build time. The [November review](../diagnostics/2026-11-27-unreachable-levels/README.md) identified the tour as a regression test and touch as an unshipped experiment.

## What to move before retirement

| Current build | What a deletion would lose | Proposed destination |
|---|---|---|
| Touch | Walk, Look and Zoom labels, two-button controls, tap versus hold and staggered button releases | A Controls choice in the walkthrough settings. Keep the default controller mapping, including OK for doors. |
| Guided tour | A repeatable 39-leg route, door operation, 11 room checks and caption timing for recordings | A start/stop tour action in the walkthrough using the existing [waypoints](../../wflevels/condo_639_640/tour-639.path.json). |
| Balcony window | Six individually selectable carriers, rain and solar inserts, cutaways, removal sequences and wiring views | A selectable window at the recessed patio, with detailed inspection available from the walkthrough. Keep the editable model and verifier independently usable. |

### Controls and guided tour

Both interactive bundles already contain the [Forth input handlers](../../wflevels/condo_639_640/camera_controls.fth). Their compiled `cc-touch` constants differ and only the touch level exports the three label meshes. Export them once, initially hidden. Switch handlers through the existing level settings mechanism. Clear held buttons and pending taps on each change. Check that the controls can be selected using only the two-button interface.

The tour replaces the player script. Its generator also changes spawn, acceleration and door handling. Give the route exclusive movement control while active. Start from its recorded spawn with the door closed, preserve room holds and the opening action, and restore manual control on cancellation or completion. Preserve the recorder’s leg and completion mailboxes and generate its leg metadata from the same route. The existing recording is [documented as stale](../../wflevels/condo_639_640/condo_639_640.md#room-tour-video). Re-record once the combined route passes.

### Balcony placement

The [window specification](../../wflevels/balcony_window/window-spec.json) and the condo generator agree on a **2,680 × 1,110 mm** opening. The condo opening spans x = 2.75 to 5.43 m and z = 1.04 to 2.15 m before the floor lift. The inspection model uses 100 world units per metre. Generate a correctly scaled architectural representation from the specification and verify the smallest parts survive export.

The current shade cassette occupies the full 100 mm depth at the head and the guides occupy both edges. Show the existing shade by default and offer the assembly as an alternative. Check clearance before showing both together. The [original plan](../plans/2026-11-29-balcony-window-world-foundry-level.md#conditional-follow-up) already calls for a placement check. Keep the [standalone inspector](../../wflevels/balcony_window/README.md) as a development tool until the combined view can demonstrate the same details without conflicting with the walkthrough keys.

## Removal checklist

1. Run the desktop control, apartment switching, door, shade, touch and tour checks against one bundle. Test real touch input and remote controls separately. Verify cancel, restart and returning to manual control during a door action.
2. Point [touch verification](../../tests/verify_condo_camera_touch.py) and the [recorder](../../tests/record_condo_639_tour.py) at that bundle. Update the [build tasks](../../Taskfile.yml), [level producers](../../scripts/level_producers.py), [culling checks](../../tests/test_backface_cull_invariant.py) and [renderer fixture](../../tests/fixtures/renderer/style-scene.json). Rebuild from the external architectural Blender source and compare before removing generated variants.
3. Preserve the balcony specification, editable Blender source, model generator and geometry checks. If the inspection build is retired, account for [balcony tasks](../../Taskfile.balcony.yml), [build rules](../../scripts/levels-build.py) and settings registration. The [Lantern Bridge test](../../tests/test_lantern_bridge.py) checks the type immediately after BalconySettings. Keep that registration in place unless a separate review establishes how to preserve later object IDs.

## Checks on the existing builds

| Check | Result |
|---|---|
| Release gallery in Chrome | One condo, 74 demos, 91 features. Five viewport widths and all five menu manifests passed. |
| `python3 -m pytest -q tests/test_condo_android.py` | Seven passed. |
| `python3 tests/verify_condo_camera_forth.py` | Desktop camera checks passed across 10,091 frames. |
| `python3 tests/verify_condo_camera_touch.py` | All 17 checks passed with injected desktop input. Captures were redirected to temporary storage. |
| `python3 tests/record_condo_639_tour.py --verify-only` | All 11 room holds were inside their bounds in order. The glass door finished open. |
| `python3 wflevels/balcony_window/verify.py` | Geometry checks and exported control script passed. |

These checks used the existing desktop executable and level files. Physical phone and TV input, a clean regeneration, and the proposed combined level remain untested.

## Integrated checks

The combined desktop level passed two-button input, desktop camera inspection, shade and door checks, all eleven tour holds, and the [live switching test](../../tests/verify_condo_walkthrough.py). That test changes fittings, switches input with a button held, cancels as the door opens, walks away, restarts, waits for completion and switches units. The culling comparison now switches off the live framerate property so counter digits cannot change the result. The Android release build passed its nine gate checks, APK alignment and the bundle contents test. Physical touch and remote input have not been rechecked on this build.
