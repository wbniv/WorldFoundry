# Crabs

On Android TV, choose **WF Crabs** as an independent screensaver or select
**Crabs** inside **WF Aquarium**. Both open in Tour. Build them with
`task build-crabs-apk` and `task build-aquarium-screensaver-apk` respectively.

The standalone launcher uses the [shared WF badge](../../docs/reference/android-brand-badge.md#adding-a-standalone-android-screensaver).
After changing either clean image in `android/screensaver/art-src/crabs-*.png`,
run `python3 scripts/gen-screensaver-android-icons.py crabs`, then rebuild the APK.
The build checks the TV banner, adaptive foregrounds, square and round icons.
Aquarium keeps its own launcher artwork.

Run `task crabs` from the repository root. The level opens on a cutaway
shore with 18 crabs. **Tour** starts wide, moves in on the fiddler’s wave,
tracks the blue crab’s paddle stroke and follows the decorator’s sprig
pickup. The 165-second loop also visits a mangrove nursery to the west
and a sheltered cove under a sandstone arch to the east. It returns to the
central shore between visits. [See the tour frames](../../docs/plans/2026-12-21-crabs/tour.jpg).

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
  **Scatter preview** for yellow patch edges, mint accepted centres,
  red sample rejections and the red exclusion area by the roots.
  Scatter preview keeps the tour camera wide.
- Under **Animation**, switch walking and swimming, claws, mouth morphs
  and the decorator's algae wave independently. **Animated reds** sets
  how many of the eight red crabs receive a new pose each tick.

## Build and check

Use the Linux desktop toolchain with Blender on PATH. On a fresh checkout,
run `task tools-build` and `task build-test-tools` for the level compilers
and settings catalog. The native game must include the CrabSettings object.

| Command | Output |
|---|---|
| `task build-crabs` | Generate and pack `build/crabs/crabs-standalone.iff`. |
| `task crabs` | Rebuild the level and run the native game at 1280 × 720. |
| `task test-crabs` | Run the placement and zForth tests, then drive the packed level on offscreen GL. |
| `python3 wflevels/crabs/check.py --port 17890` | Repeat just the desktop camera and settings check on another local debug port. |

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

The level has three scatter patches. The shared
[scatter helper](../scatter.py) draws circular group footprints inside a
polygon with spacing, circular exclusions and an optional ground predicate.
Its random stream is local to a seed and patch name. Each site includes a
heading in radians. The helper returns the sites that fit and up to 20 rejected
centres. The level build checks the count for each patch before exporting.
Layouts 1–3 use seeds 1–3 and property values 0–2. Edit the polygons, counts
and radii in `PATCHES` and rebuild to change the available layouts.

Walking uses alternating two-link leg solves. The spider's second right foot
samples a scripted ridge. The decorator's sprig follows its claw pivot before
settling into the back tufts. The bubbler fills six spokes of seven pellets,
which disappear individually as the wash passes. These contacts are authored
for this terrain. The scatter clearances apply to starting sites. Moving
crabs do not navigate around one another.

## Rig comparison

Select **Wide** for comparisons and keep the layout and other animation
settings fixed. The normal scene
uses all eight red rigs and shows FPS. Lowering **Animated reds** skips
POSE submissions above the chosen count. Their routes continue and their
last poses remain visible. Other animation switches neutralise channels
while leaving the deformation stages present. The shared engine profiler
calls its deformation counter `fish-deformations`.

See the [level plan and desktop measurements](../../docs/plans/2026-12-21-crabs.md)
for the measurement windows, device coverage and pending checks.

After building, run `python3 wflevels/crabs/measure.py` to replay the desktop
comparison. It forces View to Wide and launches the same level and engine four times with matching
initial conditions, saves the frame profiles in `build/crabs/` and writes
`desktop.json`. Allow about three minutes for the four runs.
