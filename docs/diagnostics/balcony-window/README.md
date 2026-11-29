# Balcony window native evidence

Final standalone native build: 12 scenarios passed with live mailbox readbacks, actual engine PNG captures and no Forth compile/runtime errors. [acceptance.json](acceptance.json) records the tested engine/level hashes. [scenarios.json](scenarios.json) records launch properties.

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
