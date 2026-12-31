# World Foundry 2.0 card artwork

Give every card in the [release preview](../release-2/index.html) a picture that explains what the reader can do or see. The first test is whether someone can tell **which way a face points, what rotated, or what changed** at phone size.

**172 cards** at the December 31 inventory comprise 98 [features](../release-2/features.js) and 74 [demos](../release-2/demos.js). The features currently use 23 images, 68 shared symbol treatments and seven code samples. All demos have images. This plan supersedes the symbol and code fallback in the [release page plan](2026-12-31-world-foundry-2-release-page.md#artwork-and-maintenance).

![Blender round trip pairs the same lighthouse in wireframe and shaded views with export and import arrows.](../release-2/media/blender_round_trip.webp)

*Blender round trip sets the scale. The silhouette stays fixed while the rendering changes. Both arrows carry meaning.*

## First proof sheet

Start with six real cards in a working gallery. Review them together at desktop and phone widths before making the rest.

1. **Backface culling** establishes the camera, face winding, outward normals and the distinction between visible and discarded geometry. Check facing against the actual camera and winding convention.
2. **Deformed surfaces** reuses that visual language for changing face normals. Construct each normal from the triangle edges after deformation. Keep the two poses registered.
3. **Transform gizmos** uses the editor’s axis directions and colours. Draw the rotation arc in the plane perpendicular to the active axis. Leave the pivot fixed.
4. **Phong highlights** tests a fresh 3D render with a vector overlay. Check the highlight against the World Foundry shader with matched lighting.
5. **Forth** tests a diagram above selectable code. All seven language cards keep their comparable mailbox 100 → 101 examples and equal prominence.
6. **Touch controls** tests a real interface capture on the single condo walkthrough. Check the controls remain recognizable at the smallest width.

## How to make the pictures

- **50 diagrams.** Draw editable SVGs with the established [World Foundry palette](../release-2/palette.html). Use line weight, dashes, arrowheads and silhouettes alongside colour. Put labels next to their targets. Reuse drawing primitives and vary the composition to fit each subject.
- **11 renders.** Build new scenes, poses and camera angles in Blender or World Foundry. Save camera, lighting and material settings with each reproducible scene. Use Blender for explanatory geometry and World Foundry for claims about shader output. Match the views and describe any approximation in the enlarged caption.
- **36 captures.** Review the existing source first. Reframe or recapture whenever the subject is too small or the comparison needs another state. Keep exposure, pose, camera and scale fixed across comparisons. Use actual UI, remove private information and disable FPS overlays at capture time.
- **One retained illustration.** Keep the [editable lighthouse](../release-2/blender_round_trip.svg) as a reference. A generic icon, a logo, or code alone leaves a card unfinished.

## Feature art list

### Graphics

| Card | Artwork | Composition |
|---|---|---|
| Impasto shading | Render | Rake a narrow light across the café wall. Enlarge a patch of raised paint so the ridges cast visible shadows. |
| Light filtering | Diagram | Draw two lamps beside a mushroom house. Only one radius reaches the roof. Dim the excluded lamp. |
| Translucent materials | Capture | Frame overlapping Blue Jelly shrimp against a striped leaf so the leaf remains visible through both shells. |
| Mipmapping | Capture | Compare distant Gompa roof tiles with mipmapping off and on at identical scale. Preserve a native pixel crop in the enlarged view. |
| Cel shading | Render | Light a faceted teapot with three discrete shade bands. Leave a smoothly shaded sphere beside it for comparison. |
| Watercolor wash | Capture | Frame the beech canopy against the sky. Crop in on the wash around leaf edges. |
| Phong highlights | Render | Sweep a tight highlight across a low-poly sphere. Overlay two vertex normals and the interpolated direction inside one face. |
| Brushed metal | Render | Compare circular and elongated reflections on the same tourbillon ring under one lamp. |
| Local lamps | Render | Place two lamps at opposite ends of a dark corridor. Outline one lamp’s reach on the floor. |
| Strip lights | Render | Reflect a long luminous strip in a curved metal rail alongside a point reflection. |
| Calculated shadows | Render | Put a ring and a capsule between a lamp and a plane. Show each projected shadow and one boundary ray. |
| Ambient light from Blender | Capture | Match a Blender camera to the runtime camera. Compare the same shaded alcove with identical ambient settings. |
| Key lighting | Capture | Split a Snowgoons character down the centre with directional light off and on. Keep the silhouette fixed. |
| Backface culling | Diagram | Show a camera facing a folded pair of triangles. Put a normal on each face and dash the face rejected in the camera view. |
| Deformed surfaces | Diagram | Bend a triangular strip. Show an old dashed normal and a new perpendicular normal rooted at the same face centre. |

### Settings

| Card | Artwork | Composition |
|---|---|---|
| Time of day | Capture | Lock the Walden camera and split the pond between noon and sunset along the clock hand. |
| Live level settings | Capture | Show the Japanese Maple age control between two growth stages from one camera. |
| Shared TV scene picker | Capture | Crop to the focused tile, its immediate neighbours and the transition between Clocks and Aquarium. |
| Object picker | Capture | Keep the selected object, highlight and corresponding property row together in one crop. |
| Color picker | Capture | Show a picker selection beside the same object before and after the change. Keep the selected swatch visible. |
| Show framerate | Capture | Crop to the graphics setting and its switch. Keep the gameplay counter outside the picture. |
| About sheets | Capture | Pair an Aquarium subject with its own open information sheet. Crop to its heading and first readable fact. |
| Hold to repeat | Diagram | Draw one sustained key press over a slider. Space the first step, initial delay and repeating steps along the track. |
| Desktop navigation | Diagram | Connect a pointer selecting a menu row with the Backspace key returning to the parent screen. |
| Short menu presses | Diagram | Place a narrow input pulse between two frame ticks and mark the next menu response. |
| Readable menus | Render | Typeset similar glyphs such as I, l and 1 in the actual menu face at large scale above one real menu row. |
| Loading progress | Capture | Sample two points from one Clocks load. Keep the progress indicator and scene identity aligned. |
| Property catalog | Diagram | Connect one property definition to two objects with independent sliders set to different positions. |
| Level menu | Capture | Frame a bundle menu over gameplay with a highlighted destination and a small inset of that level. |

### Platforms

| Card | Artwork | Composition |
|---|---|---|
| Browser player | Capture | Keep enough browser chrome around the running player to identify the host. Crop empty margins. |
| Automatic TV resolution | Diagram | Nest an 800 × 450 sample grid in a TV outline beside the Auto selection. Mark it as the starting resolution. |
| Android player | Capture | Place a real Android gameplay capture inside a simple landscape phone outline with a paired controller. |
| Chromecast with Google TV | Diagram | Connect the remote’s OK button to button A and show a selected scene opening on TV. |
| Google TV screensavers | Capture | Pair the same approved scene in portrait and landscape screensaver layouts. Preserve both compositions. |
| Individual game apps | Capture | Show a game’s launcher icon and matching TV banner using actual packaged artwork. |
| Touch controls | Capture | Frame the condo walkthrough with its touch controls visible. Mark the active thumb area without covering the door. |

### Editor

| Card | Artwork | Composition |
|---|---|---|
| Edit together | Capture | Frame two collaborators selecting different objects in the same viewport. Use test identities. |
| Browser editing | Capture | Keep the address bar, scene tree and selected actor visible. Use a clean local test session. |
| Shared documents | Diagram | Split one room into two parallel edits, a moved chair and a new light. Reunite both in the merged room. |
| Play in the editor | Capture | Frame gameplay between the editor panels. Show a selected live actor alongside its inspector. |
| Voice and video | Capture | Keep the call controls beside a shared scene. Use consented test footage or avatars and remove private details. |
| Markdown chat | Capture | Show a short formatted test message with emphasis and inline code next to its scene reference. |
| Transform gizmos | Diagram | Wrap a selected mesh in labelled axis handles and a rotation arc. Ghost the starting pose and mark the pivot. |
| Undo and redo | Diagram | Draw three object poses along an edit history. Trace one undo and a forward redo with separate arrows. |
| Actor editing | Capture | Compare the actor tree before and after an addition. Show the preserved property after reopening the saved level. |
| Level picker | Capture | Place the selected compiled level in the editor picker beside its newly opened scene. |
| Scene debugging | Capture | Pair a bridge connection indicator and a watched field with the corresponding highlighted scene object. |

### Engine

| Card | Artwork | Composition |
|---|---|---|
| Jolt Physics | Render | Show three successive positions of a rolling marble striking stacked blocks. Use poses sampled from a physics run. |
| Static mesh culling | Diagram | Look down on a camera frustum cutting through grouped buildings. Fade groups fully outside the view. |
| Static mesh batching | Diagram | Colour-code compatible roof meshes and route them into a shared draw command. Leave a different material separate. |
| Explicit engine limits | Diagram | Fill a row of actor slots. Connect the next attempted insertion to a real limit name from a diagnostic. |
| Per-object scale | Render | Instance one wireframe chair at three sizes on a shared measuring grid. Keep the mesh topology visible. |
| Frame stepping | Capture | Freeze three consecutive frames around a bouncing ball’s first contact. Mark the middle frame with a playhead. |
| Embedded rendering | Capture | Frame a running level inside its host window. Preserve the boundary and one host control. |
| Live object changes | Capture | Use the same camera for an empty plinth, a new prop and the prop after a live edit. |
| Texture memory | Diagram | Follow a checker texture from CPU to GPU. Empty the source slot after upload while the textured cube stays visible. |
| Device performance tiers | Capture | Use matched views of a chimney with smoke defaults from two verified device tiers. |
| Resource diagnostics | Diagram | Plot lifetimes for three allocations from a trace. Highlight the resource still open at the end of the interval. |
| Memory checks | Diagram | Draw a write crossing the end of a buffer into a patterned guard region. Flag the first invalid byte. |
| Level memory budgets | Diagram | Compare the same level’s allocation bars before and after a video memory override. Label only verified sizes. |
| Packed audio | Diagram | Show a waveform travelling with a level into the player. Use a package illustration without inventing binary fields. |
| Sound banks | Diagram | Connect two scene triggers to distinct waveform strips in the same bank. Highlight the playing strip. |

### Tools

| Card | Artwork | Composition |
|---|---|---|
| Blender round trip | Keep | Keep the paired wireframe and shaded lighthouse. Preserve both arrows and labels. |
| Release checks | Diagram | Route a release APK through named checks from the build log. Mark the first failed check on an example branch. |
| Containerized Android builds | Diagram | Cut away a build container to show the Android tools inside and a signed or unsigned APK leaving as appropriate. |
| SoundFont subsets | Diagram | Extract the used instrument rows from a full bank. Preserve their identities and order in the smaller bank. |
| Rust compilers | Diagram | Show iffcomp and levcomp on separate paths from real source file types to their respective outputs. |
| Room bounds warnings | Diagram | Draw adjacent wireframe rooms in plan view. Flag one misplaced actor beyond its assigned boundary. |
| Blender add-ons | Capture | Zoom in on the installed World Foundry controls and the selected Blender object they apply to. |
| Blender in a container | Diagram | Send a Blender scene through the pinned container and show the exported level alongside its build record. |
| Baseline level | Capture | Frame the player on the measuring grid from a low angle that makes the grid spacing obvious. |
| Asset browser | Capture | Follow a selected licensed asset from a browser tile into the viewport. Verify redistribution rights for the chosen model. |
| Video capture | Capture | Arrange three adjacent frames from a real capture into a filmstrip ending in an MPEG-4 file. |
| Debian packages | Diagram | Draw one repository branching into the authoring tools and Blender add-on packages. Use actual package names. |
| Desktop builds | Diagram | Show a CMake configuration generating a build tree and a desktop executable opening its first scene. |
| Local CI | Diagram | Branch a local change into the actual integration checks before they converge on a result at the workstation. |
| Blender test matrix | Diagram | Build a small grid of tested Blender versions and exporter fixtures. Use results from a dated run. |
| Level recreation | Diagram | Trace a mesh, texture and script from their authoring files into one rebuilt scene. Match each source to a visible detail. |
| Incremental screensaver builds | Diagram | Highlight the changed clock in a bundle. Reuse muted cached outputs for the other clocks and show the final package. |

### Scripting

| Card | Artwork | Composition |
|---|---|---|
| Live script changes | Diagram | Trace one moving actor before and after a live script swap. Put the edit at the bend in its path. |
| neural-forth | Diagram | Plot overlapping near and far distance curves. Feed distance and health into a flee decision from the fuzzy NPC example. |
| Math words | Diagram | Project a rotating unit vector onto a sine wave. Align its height with the marked sample. |
| Per-script language | Diagram | Fan three actual script declarations into their selected interpreters. Keep the language name readable on each route. |
| Lua debugger | Capture | Pair the current Lua line and one watched value with the affected actor in the running scene. |
| Remote input | Diagram | Translate a short press, hold and release sequence into a path through a top-down room. |
| Mailbox writes | Diagram | Show a debug tool writing one mailbox value and the corresponding door changing position. |
| Actor mailboxes | Diagram | Trace a read from actor A to a highlighted slot on actor B. Point the value arrow back to A. |
| Collision reports | Diagram | Freeze two touching shapes. Mark the contact point and connect each actor to its recorded collision fields. |
| Spawn templates | Render | Show a transparent wireframe template and three solid instances placed at separate spawn points. |
| Display dimensions | Diagram | Draw the same anchored control inside portrait and landscape frames. Indicate the queried width and height. |
| Frame rate mailbox | Diagram | Feed a row of frame ticks into a mailbox and a script read. Keep performance numbers off the artwork. |

### Languages

| Card | Artwork | Composition |
|---|---|---|
| Forth | Diagram | Illustrate the data stack just before the mailbox store. Match the operand order to the sample. |
| Lua 5.4 | Diagram | Put two actors beside their own variable slots. Show the same local name holding two different values. |
| PILOT | Diagram | Draw a prompt with a matching response following one branch and a retry looping to the prompt. Keep the demo link. |
| Fennel | Diagram | Unfold a nested expression tree into the generated Lua mailbox call. |
| JavaScript | Diagram | Trace a generator pausing at a yield and resuming on a later actor update. Label the QuickJS example. |
| Wren | Diagram | Draw two fibre timelines with a handoff and return. Tie each lane to its actor. |
| WebAssembly | Diagram | Route the two imported mailbox calls across the module boundary into the host. Keep the WebAssembly excerpt labelled. |

## Demo review

Make a labelled contact sheet from every key in [demos.js](../release-2/demos.js), grouped by menu. Record keep, recapture or illustrate for each ID, with the selected source and reason. Reconcile the inventory again whenever a level is added or removed.

- Start with **Marble practice, Blender ramp and Ramp round trip**. Inspect the dark thumbnails at actual card size. Reframe the ball and slope under legible lighting. Where the important difference is topology, render a matching wireframe inset from the actual mesh.
- Keep **Condo walkthrough** as one demo. Choose a wide view through a doorway with the balcony visible. Reserve the touch overlay for its feature card.
- For similar subjects, vary the moment and framing. Choose the distinctive mechanism of each clock and a clear species silhouette for each tank. Check that the hero, feature and demo crops serve their separate purposes.
- Use a real gameplay view wherever the image represents what the player will see. Identify explanatory renders and diagrams in their captions. Reject frames with FPS counters, debug text, accidental loading states or unreadable subjects.

## Source tracking and delivery

1. Give every feature a stable artwork key in [features.js](../release-2/features.js). Keep the level IDs for demos. Reuse an approved source when useful and give different crops or overlays their own recipes. Keep one editable source per drawing, plus any generator, scene, camera preset and referenced assets needed to regenerate it.
2. Extend [sources.json](../release-2/sources.json) and [media.py](../release-2/media.py) to track those inputs, the recipe, renderer version and output digest in the [lock file](../release-2/media-lock.json). A changed shared mesh should flag every dependent view. Rebuild deterministic diagrams and renders selectively. Mark affected manual captures for review until a replacement or an explicit visual recheck is recorded. Keep full render tools out of the static preview.
3. Update the gallery to show an enlargeable graphic on every card. Keep language code below the image. Supply concise alternative text and a useful expanded caption per use. Replace the universal lower-edge crop in the dialog with full artwork after cleaning source images. Reserve space for zoom and close buttons.
4. Deliver the first proof sheet, then remaining graphics and engine cards, languages and scripting, platforms and settings, tools and editor, and finally the demo review. Verify and commit each batch. Retire unused symbols and update the [maintenance guide](../release-2/README.md) when the last placeholder goes.

## Acceptance checks

- Compare the live catalog with the art list. Extend [gallery tests](../../tests/test_release_gallery.py) to require an image and description for every card, preserve all seven samples and check that changing a shared input flags only its dependents.
- Run `python3 docs/release-2/media.py --check` and `python3 -m pytest -q tests/test_release_gallery.py`. Open the local page offline and verify image decoding, search, filters, keyboard activation and enlarged views.
- Inspect contact sheets and the real 1.95∶1 cards at viewport widths of 320, 375, 768 and 1440 pixels. Check labels, normals, axis directions, contrast and controls. Keep critical details visible at every crop. Review the complete enlarged picture separately.
- Require a distinct, readable composition on every feature, an approved visual on every demo, and no stale dependencies. Record the final counts against the catalog at review time.
