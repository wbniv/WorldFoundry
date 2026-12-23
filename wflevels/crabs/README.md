# Crabs

On Android TV, choose **WF Crabs** as an independent screensaver or select
**Crabs** inside **WF Aquarium**. Both open in Tour. Build them with
`task build-crabs-apk` and `task build-aquarium-screensaver-apk` respectively.

Both apps encode [the mangrove painting](../../docs/plans/2026-12-17-aquarium-title-concept-art/art/crabs.png)
as `loading/crabs.jpg` at quality 90 with 4:4:4 sampling. Look for the orange
fiddler crab on the shore and the blue crab in the water. The [sunset painting](../../docs/plans/2026-12-15-aquarium-about/art/crabs.png)
belongs on the About page. Update the shared `aquariumLoadingArt` mapping once
for both loading screens.

The standalone launcher uses the [shared WF badge](../../docs/reference/android-brand-badge.md#adding-a-standalone-android-screensaver).
After changing either clean image in `android/screensaver/art-src/crabs-*.png`,
run `python3 scripts/gen-screensaver-android-icons.py crabs`, then rebuild the APK.
The build checks the TV banner, adaptive foregrounds, square and round icons.
Aquarium keeps its own launcher artwork.

Run `task crabs` from the repository root. The level opens on a cutaway
shore with 18 crabs. **Tour** opens wide and visits the western nursery
at 13 seconds and eastern cove at 37 seconds. Both trips finish by 48 seconds
so the default one-minute Aquarium rotation includes both. The rest of
the 165-second loop follows the fiddler, blue crab and decorator twice.
[See the tour frames](../../docs/plans/2026-12-21-crabs.md#play-the-desktop-level).

- Press **Right** or **Left** to visit the fiddler, ghost, sand bubbler,
  blue, Japanese spider, decorator and Christmas Island red crabs in order.
  A held direction moves once. Release it to move again. A manual shot
  takes over from the tour until you return to the wide view.
- Tap **A / OK** to switch between the selected crab and the whole shore.
  During a signature close-up, tapping selects that crab. Returning to the
  shore waits for the next complete camera move.
  Hold it for a second to open **Crab Settings**. Back applies and closes.
- Under **Shoreline**, set **View** to Tour, Wide or one of the seven
  crabs. Choose a numbered layout. Turn on
  **Scatter preview** for yellow inclusion and red exclusion outlines.
  The three exported guides also mark accepted and rejected samples.
  Scatter preview keeps the tour camera wide.
- Under **Animation**, switch walking and swimming, claws, mouth morphs
  and the decorator's algae wave independently. **Animated reds** sets
  how many of the eight red crabs receive a new pose each tick.

## Placement

**Authored** (default) shows one of three combined decoration meshes.
**Pooled** places individual shared meshes at those same homes.
**Runtime** samples a new set of homes in the director. Use **Fixed** and
**Seed 1** for replay or **New on entry** for a fresh visit. To change seed
or minimum gap while watching, enable **Scatter preview**. Otherwise edits
wait for the next entry into Runtime or the level. Population sliders work
immediately in Pooled and Runtime. A missing subject returns the view to Wide.

![Five placement volumes and accepted footprints at seed 1](../../docs/howto/crabs-placement.svg)

See the [area placement walkthrough](../../docs/howto/area-placement.md)
for a 25 cm edit you can verify in the game and the offline Python example.

### Edit Runtime areas in Blender

1. Open [placement.blend](placement.blend). The locked shoreline is a
   reference. Select a wireframe ActBox in the Shells, Mud or Forest collection.
   Mint wires mark Include areas and vermilion wires mark Exclude areas.
2. Move or scale it in top view. Duplicate a box to add another area. Under
   **Object Properties → Custom Properties**, choose the values below.
   The collection and object names are labels. The properties control placement.
3. Save and run `task crabs`. Choose **Placement → Runtime** in Crab Settings.
   Enable **Shoreline → Scatter preview** to inspect the outlines.
   These edits affect Runtime. Authored and Pooled keep the three reviewed layouts.

| Custom property | Values |
|---|---|
| `placement_family` | `shells`, `mud`, `forest` |
| `placement_operation` | `Include`, `Exclude` |
| `placement_shape` | `Rectangle`, `Circle` |

ActBox and ActBoxOR meshes both work. The exporter reads the world-aligned
bounds, rounded to centimetres. Keep the volume crossing Z = 0. A circle
uses equal X and Y dimensions. Rotating a rectangle expands its aligned
bounds. Keep one Include per family at minimum. Exclusions take precedence.
The level compiler uses these actors for placement and preview only. They
never fire triggers in the running scene.

### Scripted and alternate sources

The default build reads the saved Blender file. To test another layout,
use `CRABS_PLACEMENT=/absolute/path/to/layout.blend task build-crabs`.
For fully scripted generation use `CRABS_PLACEMENT=scripted task build-crabs`.
This reads [placement.py](placement.py), where rectangles use centre X,
centre Y and two half extents in centimetres. Circles use centre X, centre Y
and radius. Each build selects one source. Both feed the same preview and sampler.

[placement.fth](placement.fth) reserves 14 pairs, two central burrows
and eight red homes in independent patches. Up to 64 candidates run per
tick and each patch stops after 1,500 attempts. If fewer sites fit, only
accepted groups appear. Once complete the director switches all homes
together. Seed and gap edits during preview replace pending requests.
The director exposes the requested seed at mailbox 285, active mode at
288, accepted capacities at 289–291 and attempts at 492–494. Shell,
mud and forest counts appear in that order. Use the debug bridge for
these diagnostics.

## Build and check

Use the Linux desktop toolchain with Blender on PATH. On a fresh checkout,
run `task tools-build` and `task build-test-tools` for the level compilers
and settings catalog. The native game must include the CrabSettings object.

| Command | Output |
|---|---|
| `task build-crabs` | Generate and pack `build/crabs/crabs-standalone.iff`. |
| `task crabs` | Rebuild the level and run the native game at 1280 × 720. |
| `task test-crabs` | Run the placement and zForth tests, then drive the packed level on offscreen GL. |
| `python3 wflevels/crabs/check.py --port 17890` | Repeat the desktop check on another port. Add `--tour` to capture the nursery, cove and wave. |

Run `python3 wflevels/crabs/check.py --placement runtime` or use `--placement pooled` to check the other modes.

The test needs pytest and a C++ compiler. The desktop check uses the
debug bridge on localhost, saves PNGs in `build/crabs/captures/` and checks
the returned POSE status for each actor. The zForth test writes a stance
plot to `build/crabs/stance.svg`. The wide screenshot and a close-up of each
species are in the [review sheet](../../docs/plans/2026-12-21-crabs/views.jpg).

## How the level is authored

[generate.py](generate.py) builds the scene in Blender. [model.py](model.py)
makes a single weighted mesh for each crab, with a shared 27-joint hierarchy.
The blue crab adds a joint in each paddle. Its lateral spines bind to the
root. Each blue crab uses the same mesh, as do the two pairs of fiddlers
of matching sex and size and the eight red actors. The Blender exporter supplies the bone order used by
[director.py](director.py) to write POSE channels. The director combines
[movement.fth](movement.fth) with actor numbers, joint indices, settings
fields and seeded sites. Inspect the generated `actor-map.json` and
`director.fth` under `build/crabs/crabs/` when changing the template.

[shore.py](shore.py) builds a sloping beach and a channel 1.44 units deep.
Two moving groups of glints slide across the surface above the swimmers.
Refracted light moves independently across the bottom, and each swimmer
casts a shadow on the bed. A small swash moves continuously. A larger
wave clears the pellets once per 27-second cycle.

For Authored and Pooled, the level has three scatter patches. The shared
[scatter helper](../scatter.py) draws circular group footprints inside a
polygon with spacing, circular exclusions and an optional ground predicate.
Its random stream is local to a seed and patch name. Each site includes a
heading in radians. The helper returns the sites that fit and up to 20 rejected
centres. The level build checks the count for each patch before exporting.
Layouts 1–3 use seeds 1–3 and property values 0–2. Edit `shore.py`’s `PATCHES`
to change these polygons and rebuild. For Runtime, edit the Blender
volumes or the scripted bounds in `placement.py`. Both runtime sources
use the pool sizes and footprint radii from `placement.py`. Changing
pool capacity also requires updating the actor allocation, mailbox
ranges, settings and tests.

Walking uses alternating two-link leg solves. The spider's second right foot
samples a scripted ridge. The decorator's sprig follows its claw pivot before
settling into the back tufts. The bubbler fills six spokes of seven pellets,
which disappear individually as the wash passes. These contacts are authored
for this terrain. The scatter clearances apply to starting sites. Moving
crabs do not navigate around one another.

## Profile one change at a time

For Cast1, use the standalone WF Crabs release or pin Crabs in Aquarium
so rotation cannot end a sample. Select **Wide**, **Layout 1**, **Scatter
preview off**, **Show framerate on**. Leave the animation controls enabled
and **Animated reds** at 8. Record the APK hash and device. In the same
running scene, switch one setting off under **Profiling**, close the menu,
allow 10 seconds to settle and record six consecutive five-second FPS
windows. Restore it before the next comparison. Repeat the baseline last.

| Live setting (all on by default) | What turning it off isolates |
|---|---|
| Rig updates | Skips pose calculation and submission on all 18 crabs. The last pose holds while routes continue. |
| Crab meshes | Hides all 18 bodies while the director still submits poses. The two swimmer shadows and loose props remain. |
| Shore dressing | Hides the Garden mesh, including the arch, roots and kelp. Terrain and scattered sites remain. |
| Water layers | Hides tide, wash, glints, ripples and caustics together. Their motion scripts continue. |

With rig updates enabled, compare **Animated reds** at 8, 0 and 4.
Expect 18, 10 and 14 pose submissions respectively. The individual limb,
claw, feeding and algae switches neutralise channels and retain rig work.

Run `python3 wflevels/crabs/measure.py` after building for the desktop
matrix. It restarts the same binary and level for matching initial conditions.
For a shorter run use `--cases baseline no-rigs repeat`. To isolate
placement use `--cases baseline pooled runtime repeat` with all 18 crabs,
fixed seed 1 and the same Wide view. Each case takes
about 43 seconds. The logs and `desktop.json` in `build/crabs/` record
settings, hashes, FPS windows, draws, triangles, deformation counts and
upload bytes. Run on an idle machine. Keep desktop and TV results separate.
