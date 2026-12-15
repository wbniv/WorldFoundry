# Balcony window inspection level

A standalone World Foundry level with an editable, reusable six-position window assembly. The selected solar geometry is **Invictus SRF-ME-60, 350 × 885 mm, 60 W, 4.4° inward tilt**. Mesh-only is the default. Rain inserts and solar cassettes use independent inner seats; screens retain their own supports and neighbour magnets.

From the repository root:

```sh
task balcony:build
task balcony:verify
task balcony:run
task balcony:capture
```

Use the numbered inspection keys in the running level:

| Key | Action |
|---|---|
| **2** | Cycle Mesh only → Rain and screen → Invictus 60 W |
| **3** | Cycle the eight camera views; head/sill/joint presets now frame the attachment |
| **↑ / ↓** | Hold to zoom closer / farther, up to 40× closer; detail cameras stop at 25 mm from the target |
| **← / →** | Hold to orbit around the current detail target |
| **0** | Tap to reset camera distance and orbit; hold for 0.6 seconds to toggle cutaway |
| **4** | Toggle fitted/exploded presentation |
| **5** | Advance fitted → release → lift → remove inward → return/reseat |
| **6** | Cycle Whole window and C1–C6 |
| **7** | Toggle labels |
| **8** | Toggle PV isolation/connection |
| **9** | Toggle battery-fed 24 V strips |
| **Escape** | Close the application |

Numbered mode controls are edge-triggered. Arrows move continuously with elapsed time. A long hold of 0 changes cutaway once and does not reset the zoom; a short tap restores the preset distance/orbit without changing configuration or selection. Hold Space suppresses these controls while using the settings form. Selecting a carrier limits presentation/handling changes to it; Whole window applies to all six. The shared Balcony window settings form also exists (hold Space), and launch overrides use `--property=BalconySettings.Configuration=2` etc. The automated keyboard Apply probe for the generic form did not confirm a change, so use the verified direct keys or launch options for inspection. The form's rendering is captured separately; its Apply/Cancel input path remains a follow-up. Applied property changes override quick-control state when detected.

In solar mode, the outer screens disappear independently. The vertical rim stays at the rain-seat datum while its internal supported PV tray tilts. Labels and a one-metre ruler identify scale; an amber overlay marks the selected position. The electrical view shows indicative MPPT, battery/BMS, protection, regulated 12 V and 24 V objects and wiring. PV isolation and battery-fed 24 V strips have independent visual states. These are circuit-state illustrations, not an electrical/energy simulator. Existing solar-powered strings are labelled voltage-TBD.

## Editable source and reusable object

Open [balcony_window.blend](balcony_window.blend). `WINDOW` contains the reusable assembly; context, guides and electrical objects are separate collections. The geometric source is [window-spec.json](window-spec.json), with millimetres and confidence labels. [model.py](model.py) derives the parts, mounting datums and reversible poses; [build_window.py](build_window.py) loads a copy of the reviewed baseline infrastructure, creates the assembly and exports it without saving the baseline source. Regeneration replaces the generated balcony scene; preserve intentional manual edits before rebuilding.

The level uses **100 WF units per model metre** uniformly. Minimum physical-part triangle area is checked against the engine threshold, and exported bounds are checked independently against the millimetre dimensions. This avoids inflating individual 2 mm/6 mm features. Parts use local-space geometry and explicit origins; scripts use exporter-resolved actor names. [part-inventory.json](part-inventory.json) records actual world bounds and minimum polygon areas.

Build outputs include `wflevels/balcony_window-standalone.iff`, the standalone `build/cd.iff`, exported meshes, settings-field indices and actor map. It does not change the main CD manifest. Rain-sheet rendering is a colour-coded 6 mm envelope, not an optical transmission simulation.

The level registers the value-only `BalconySettings` holder through the existing pre-authorized settings mechanism; no new geometry, physics or rendering engine behavior was introduced. OAS masters and generated registration/header files accompany the level. `task build` rebuilds the native executable when those change.

## Validation and limits

`task balcony:verify` checks the opening/pitch, six screens/rain/PV inserts, selected 60 W only, every physical part's fitted depth, actual tilted-module projection, minimum triangles, independent mode/removal behavior, consumed settings and resolved actor references. Native capture evidence is under [docs/diagnostics/balcony-window](../../docs/diagnostics/balcony-window/).

Profile faces, hardware markers, side seals and connection envelopes remain provisional design geometry. The 20 mm complete solar stack is an assumption; the model is not approval of a manufactured junction box, extrusion, fastener, wind rating or water performance. Mesh texture and cell grid are indicative. Electrical equipment is shown with labelled illustrative envelopes and functional connections, not measured product dimensions. Exploded/removed inspection poses intentionally exceed the installed 100 mm envelope and are identified as inspection states. Fixed head/sill supports and their load paths stay in place when an insert and its edge rim are removed.

The [physical plan](../../docs/plans/2026-11-09-condo-639-balcony-screen-frame.md) and [level plan](../../docs/plans/2026-11-29-balcony-window-world-foundry-level.md) describe the shared interface, depth equations and unresolved fabrication details. Retail pricing is a sourcing decision separate from the implemented geometry.

## Seeing the attachment fit

Choose **2** for rain or solar, **6** for one carrier, then **3** for carrier/head/sill/joint detail. Hold **Up** to inspect millimetre features and use **Left/Right** to look around the joint. Camera motion changes viewing distance only; all parts keep their physical scale. Tap **0** to recover from an awkward camera position.

Hold **0** to expose the selected interface: the architectural perimeter cover and selected mesh/large infill faces disappear, while rain/PV edge sections, screen-frame sections, rim, rails, shoe lips and catches remain. At magnet height the inspection section omits the inward frame skin to reveal the magnet marker; this is not a proposed machining hole. The central missing material is an inspection cutaway, not a hole proposed in the actual rain sheet/PV. Toggle it off with another long hold. Whole-window selection cuts all six; C1–C6 cuts only that carrier's removable parts.

**4** now separates the screen, rain/rim, wedge fillers and supported PV tray into successive layers, instead of moving the entire cassette as one lump. Use Carrier detail to frame the group in exploded/removed states. Head/sill presets stay focused on the stationary mounting interface. Fitted geometry stays within 100 mm; exploded inspection offsets are intentionally outside that envelope.

The seat is represented by a provisional folded 3 mm profile; shoes show a lower bearing and inward retaining lip, and catches distinguish the fixed base/pivot from the hand-turn tab. These illustrate the proposed engagement and load paths. They are not measurements of a purchased extrusion/latch or fabrication approval; verify actual section, retention/clearance and stock sheet dimensions with the fabricator. Brown = rain sheet, silver = rim/seat/support stack, orange = hand-turn tab/shoes, blue = PV face. Existing hardware and PV support/bonding details remain assumptions where marked.

The uniform 100-units/metre scene scale fixes the native renderer's fixed one-unit near plane: it now represents 10 mm, rather than the old scene's 100 mm. Context, cameras, labels and one-metre ruler use the same conversion. Camera distance is bounded at 25 mm from the focus target; physical geometry is not individually exaggerated. The native near-plane source is `wfsource/source/gfx/gl/display.cc` (`SetProjection`, near = 1). Actual profile/load/attachment dimensions remain provisional. Detail views default to C3 when Whole window is selected; C6's neighbour view focuses its left joint with C5.

In solar mode, Carrier detail plus cutaway focuses the PV side edge/support section rather than the empty central cutout. Neighbour views show copper magnet markers through the cutaway frame skin; their final recess, fastening and supplier dimensions remain unresolved.

## Labelled mounting and ordered removal

With labels enabled (**7**), camera-facing legends identify A hand-turn tab, B fixed pivot/base, C edge cap/receiver, D lower bearing (or lower screen lock), E lip, F neighbour magnet, G seal and J PV laminate. Physical dimension witnesses retain their actual lengths. All dimensions marked P are proposed interfaces.

**5** advances five steps. Rain/solar inserts release two captive head cams, lift 8 mm above the 6 mm shoe lip, then move 300 mm inward for inspection. Return moves back before lowering; lock only after reseating. Solar handling displays PV isolation while battery lighting remains independent; illuminated modules remain live upstream of isolation. **4** switches to a separate exploded illustration and cancels the removal sequence.

For a screen, remove its inner insert first. Four independent screen locks release; the top tilts 150 mm inward before an 18 mm lift clears the inner shoes. Return reverses this order. The 1058 mm screen has a 2 mm nominal head gap. Upper and lower service profiles keep the fixed bases and open cams clear of these paths.

The common insert foot is 10 mm deep, with 1 / 2 mm compressed EPDM pads in a 13 mm lower pocket. The head uses two-sided receivers on the removable cap and quarter-turn cams at Z1095, capturing both pressure and suction. Raised receiver top Z1083 clears fixed hardware Z1085 by 2 mm. Actual hardware capacity, extrusion/backing, thermal allowances, drainage and fixings remain shop details.

`task balcony:capture -- --sequence-only` verifies actual keyboard step transitions, completed lift/withdrawal/return readbacks, independent screen handling, PV isolation and labelled head/sill/PV views.

## Flicker prevention

World-space text boards stack using their actual cropped-atlas aspect ratio and a gap; fixed baseline intervals caused coplanar overlap. Part-key leader ribbons stop before their cards. Fixed latch shafts terminate inside thumb handles. The verifier rejects coplanar world-label overlap and exposed shaft/handle face overlap. Hidden, behind-camera and offscreen keys park safely at the bounded annotation plane; the room covers the permitted zoom/orbit.

`task balcony:capture -- --labels-only` captures oblique equipment/control labels, the head handle and successive frames for visual review. Pixel differences are recorded rather than assumed to be identically zero.
