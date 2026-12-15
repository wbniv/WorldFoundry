# Balcony window native evidence

Current flicker-fix build: three native views passed (equipment labels, control labels and head handle), with twelve successive review frames. [acceptance.json](acceptance.json) records the current build hashes and geometric/script checks; [label-scenarios.json](label-scenarios.json) records launch properties. The preceding six-scenario ordered-removal run is retained with its exact earlier hash in [sequence-acceptance.json](sequence-acceptance.json).

Earlier full-runtime and close-inspection captures below are retained as historical evidence, with their hashes in [prior-runtime-acceptance.json](prior-runtime-acceptance.json) and [prior-close-acceptance.json](prior-close-acceptance.json). They do not establish current-bundle acceptance.

- [Mesh-only inside](mesh-inside.png)
- [Rain inserts inside](rain-inside.png)
- [Selected 60 W solar, oblique](solar-oblique.png)
- [Solar insert detail](solar-detail.png)
- [Exploded selected cassette](solar-exploded.png)
- [Selected rain insert removed inward](rain-removed.png)
- [Head catch released](catch-released.png)
- [Solar outside](solar-outside.png)
- [Electrical equipment / PV isolated](electrical.png)
- [PV connected](solar-connected.png)
- [Battery-fed strips off](battery-loads-off.png)
- [Direct keyboard controls exercised](quick-controls.png)

`*-readback.json` files show applied configuration, camera, handling and electrical-state mailboxes, plus the selected actors' Y positions. Geometric/bytecode verification is in `wflevels/balcony_window/build/verification.json`. All captures are from World Foundry, not Blender renders.

The optional generic settings-form Apply probe remains unverified; its earlier diagnostic files are retained separately as evidence, not counted as a passing scenario. The delivered level uses tested direct keys 2–9 or launch properties for inspection. The final validation includes the actual exported Forth compiled in the repository's script VM, settings changes, held-key edge behavior and 100-frame stability.

## Close inspection revision

The current scene uses 100 units/metre uniformly; the native fixed near plane is therefore 10 mm. The new close scenarios cover fitted/released head catch, head and sill cutaways, separate exploded solar layers, PV edge cutaway, and C1/C6 neighbour details. Arrows zoom/orbit; tap 0 resets the camera, hold 0 toggles cutaway once. Readbacks include camera and focus coordinates so selection alignment is checked independently of appearance. `acceptance.json` records the current bundle hash and final native scenario count; the generic settings form Apply remains unverified.

## Current labelled mounting and removal

- [Head receivers and quarter-turn cams](labelled-head.png)
- [Lifted foot and lower lip](labelled-sill-lift.png)
- [Solar laminate/support edge](labelled-pv-edge.png)
- [Screen tilted, lifted and withdrawn](screen-removal.png)
- [Solar removed with PV isolated](solar-removed-isolated.png)
- Keyboard sequence: [fitted](removal-step-0.png), [release](removal-step-1.png), [lift](removal-step-2.png), [withdraw](removal-step-3.png), [reseat](removal-step-4.png).

Geometry checks cover 171 fitted parts, matching rain/solar feet, head receiver/cam clearance, four screen locks per carrier, 2 mm screen head gap and the tilt/lift path. Labels project true part anchors onto a camera-facing annotation plane; the physical parts and dimension witnesses retain their actual scale. The six native scenarios have no Forth compile/runtime errors. Earlier test-run X focus-restoration warnings did not affect the owned game window, screenshots or readbacks; the harness now skips restoring focus to unmapped windows.

## Flicker fix evidence

- [Equipment labels, oblique](labels-equipment-oblique.png)
- [Control/header labels, oblique](labels-controls-oblique.png)
- [Head handle and part keys](labels-head-pointer.png)

All twelve successive capture frames contain the rendered scene. Frame differences are recorded for review, without claiming pixel-identical output. Actual geometry checks reject overlapping coplanar text boards and exposed shaft/handle faces. The exported script checks include all three configurations and eight views for bounded annotation projection, in addition to removal/return and navigation checks. No engine code changes.
