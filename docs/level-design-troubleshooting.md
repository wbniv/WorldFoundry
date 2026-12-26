# Level Design Troubleshooting

A running log of gotchas encountered building WF levels. Sorted roughly by "how long it takes to diagnose."

For new scenes, use the [baseline toolkit](../wflevels/baseline/README.md)
and its [coordinate guide](../wflevels/baseline/docs/coordinates-and-scale.md).
Run `task baseline:check` to compare movement, collision and camera behavior
with the [recorded desktop reference](diagnostics/baseline/default/README.md).
The older level-specific investigations below retain their original context.

---

## Why does changing Watercolor leave the image unchanged?

Check the running executable and the asset tools after a shader merge. An earlier desktop binary can display ordinary materials at every Wash setting. An earlier Textile executable can fail with `invalid MSHD shader slots or companion map` on a valid new material. From the same checkout run `task build`, rebuild Textile with `cargo build --release --locked --manifest-path wftools/textile-rs/Cargo.toml` and rebuild the level. Inspect the exported MSHD and texture inputs as well if the error persists.

Check the [camera, material and shared sheet](howto/shaders.md#camera-styles-and-watercolor) separately. A camera with Watercolor off or a Standard material should give identical captures. Fine line at 25% Wash gives only 7% pigment. Try 100% on a broad WCOL face first. Retain the four Watercolor fields together. A field called Wash in an unrelated group cannot control the camera.

## Why does Reset show one value and launch use another?

Android clears the override when the selected value matches the menu default. The level then uses its exported actor. Check the field ID and value in the generated settings JSON against the compiled OAD and exported actor. A generator assignment or saved Blender property can override an inherited default. Move the intended default into the level schema, clear the redundant assignment, then rebuild both outputs. See the [Under the Beech example](level-building.md#adding-a-settings-object-to-a-level) and the [device checks](howto/cuckoo-clock-village.md#verify-the-village-defaults).

---

## Why does a clock play alone but fail the rotation check?

**Symptom.** The clock animates normally on desktop, but
`test_every_committed_clock_has_the_rotation_timer` lists its standalone file
or the APK validator reports `rotation timer missing from <id>`.

**Cause.** The clock hands and the Dream's request to advance to another level
are independent. A direct rebuild can overwrite the rotating standalone with
a timer-free version, even for an art-only change. This happened to Færy
Garden. All 25 direct builds now enable rotation by default. The roster
check also covers newly added clocks. Run `task clocks-rotation-check`
to identify a bad script or standalone before repacking. If the commit
hook fails but the working tree passes, use `task clocks-rotation-check -- --staged`
and check which script and output versions you staged.

**Recovery.** Finish any concurrent builds writing the same files. Follow the
[rotation checks](howto/rebuild-aquarium-and-clocks.md#verify-clock-rotation)
using the reported level ID. If only the APK fails, check the exact APK path
and rebuild the bundle and APK from the verified inputs. If the direct build
reproduces the failure, [fix its timer default](level-building.md#rotation-in-wf-clocks-builds).
A temporary replacement in one bundle leaves the next build vulnerable.

## Coordinate systems — game, editor, and screen

### World coordinate system (WF / Jolt)

WF uses a **right-handed, Z-up** system, identical to Blender's default **Z-up** mode.
This means the same XYZ numbers in the Blender `.lev` export and in the game at runtime.

```
           Z (up / sky)
           |
           |
           o──────── Y (North / forward)
          /
         X (East / right)

Gravity acts in the −Z direction.
```

| Axis | World meaning         | Screen intuition (iso view from SW) |
|------|-----------------------|--------------------------------------|
| +X   | East / right          | Toward lower-right of screen         |
| +Y   | North / forward       | Toward upper-right of screen         |
| +Z   | Up                    | Toward top of screen                 |
| −Z   | Down (gravity)        | Toward bottom of screen              |

### Path headings

MM ROM path segments store heading as the lower byte of the `type` field —
**256ths of a full revolution, CCW from the +X (East) axis:**

```
         +Y (North)
         |   heading = 64/256 = 0.25 rev = 90°
         |
−X ──────o──────── +X   heading = 0/256 = 0° (East)
         |
         −Y (South)  heading = 192/256 = 0.75 rev = 270°

Heading 32/256 = 45° = NE diagonal (northeast)
Heading 13/256 ≈ 18° = ENE (Practice level)
```

### Player orientation — Euler C and `currentDir()`

`currentDir()` (`physicalobject.hpi:50`) returns **(cos C, sin C, 0)** —
**not** `(sin C, cos C, 0)` as the comment in `movement.cc:711` claims.
The comment is wrong; the implementation is authoritative.

| C (radians) | currentDir | faces |
|-------------|-----------|-------|
| 0 | (1, 0, 0) | +X |
| π/2 | (0, 1, 0) | +Y (into depth) |
| π | (−1, 0, 0) | −X |
| 3π/2 | (0, −1, 0) | −Y (toward camera) |

Doom-stick strafe (TurnRate=0): **StepRight = (sin C, −cos C, 0)** — 90° clockwise
from currentDir.

**Side-scroller recipe** (camera at Y < 0 looking toward +Y):

```python
player.rotation_euler.z = math.pi / 2   # C = π/2
```

| C | StepLeft | StepRight |
|---|----------|-----------|
| 0 (wrong) | (0, +1, 0) away from cam | (0, −1, 0) toward cam |
| π/2 (correct) | (−1, 0, 0) screen-left | (+1, 0, 0) screen-right |

See [`docs/investigations/2026-05-15-wf-coordinate-system-and-currentdir.md`](investigations/2026-05-15-wf-coordinate-system-and-currentdir.md)
for the full numeric chain (levcomp-rs u16 encoding → Angle::Sin/Cos → Scalar × 2π).

---

### Blender editor vs. WF game

Blender's default orientation matches WF exactly (both Z-up, Y-forward):

```
Blender viewport (front ortho, default):     WF game (iso camera from SW):

         Z                                              Z
         |  Y (into screen)                             |   Y (into screen)
         | /                                            |  /
         |/                                             | /
         o──── X                                        o──── X

No axis flip needed.  Numbers authored in Blender are correct in-game.
```

### Camera offset → screen view

The BungeeCam adds `CamShot` offset to the player's world position each frame.
Choosing the offset determines what part of the level the player sees:

```
Top-down view of path going North (+Y):

        N (+Y)
        ▲
        │  ← path runs this way
        │
 W ─────○───── E (+X)          ○ = player/marble
        │
        S

Offset (−8, −8, +10):          Offset (+8, −10, +10):
Camera is SW + above.          Camera is SE + above.
Looks NE + down.               Looks NW + down.
Path goes upper-right.         Path goes upper-left.

     SW camera view:                SE camera view:
  ┌─────────────────┐           ┌─────────────────┐
  │       /path     │           │  path\          │
  │      /          │           │       \         │
  │     ○ (marble)  │           │  (marble) ○     │
  │                 │           │                 │
  └─────────────────┘           └─────────────────┘

For a level going mostly North, the SE camera (+X, −Y, +Z) shows the path
receding to the upper-left — closest to the classic isometric arcade view.
```

### Room bbox = global bounding box of all actors

The room bbox must strictly contain:
- All renderable geometry (path mesh, decorations)
- The Camera entity position (`SPAWN_POS + CAMSHOT_POS`)
- The CamShot entity (absolute world position = `CAMSHOT_POS`)
- All lights
- All targets, trigger volumes (ActBox), etc.

**Rule:** Set room bbox = bounding box of all scene objects + ~2-unit margin.
A too-small room causes `fell out of room` crashes when actors drift near the edges.

The rule covers **scripted positions too**: an actor a director parks "off stage" must still be inside the room, or the engine aborts silently at certain clock times. See [the parked-actor entry](#parked-actor-outside-room).

```python
# Quick check: for each actor at world pos P,
# all of these must be true:
assert ROOM_POS.x - abs(ROOM_LOCAL_BBOX[3]) < P.x < ROOM_POS.x + abs(ROOM_LOCAL_BBOX[3])
assert ROOM_POS.y - abs(ROOM_LOCAL_BBOX[4]) < P.y < ROOM_POS.y + abs(ROOM_LOCAL_BBOX[4])
assert ROOM_POS.z - abs(ROOM_LOCAL_BBOX[5]) < P.z < ROOM_POS.z + abs(ROOM_LOCAL_BBOX[5])
```

---

## Object not appearing in-game (invisible)

### 1. Object centre outside every room bbox

**Symptom:** Object is in the level file, no crashes, but never renders.

**Cause:** `levcomp` assigns each actor to the first room whose bounding box contains the actor's bbox centre (`point_in_box` in [`rooms.rs`](../wftools/levcomp-rs/src/rooms.rs); the boundary counts as inside). An actor outside every room is in no room's render list.

**Fix:** Move the object inside a room, or expand the room.

---

### 2. Camera FOV culling — object behind or off to the side of the camera

**Symptom:** Object is in the correct room, Visibility Mailbox=1, but never visible.

**Cause:** The renderer frustum-culls objects outside the camera FOV. With FOV=50° the half-angle is 25°; an object more than 25° from the camera centre is culled even though it exists and has a mesh.

**Root cause in practice:** The BungeeCam `Target` / `TrackObject` objects were far from the player, causing the camera look direction to point away from the player. See the [BungeeCam section](#bungecam-target-placement) below.

---

### 3. ModelType = NONE → `CanRender()` returns false

**Cause:** `actor.cc CanRender()` checks `GetMeshBlockPtr()->ModelType != MODEL_TYPE_NONE`. If the mesh block's `Model Type` field is `None` (enum value 3), the actor is skipped entirely before any visibility check.

**Fix:** In the OAD / `.lev` mesh block, set `Model Type` to `Mesh` (for a `.iff` mesh file) or `Box` (AABB debug box). The field uses `SHOW_AS_DROPMENU`; in a `.lev` text block it looks like:

```
{ 'STR' "Mesh" }   // no { 'DATA' } needed for enum fields
```

---

### 4. Object too thin in camera-depth axis — invisible

> **Re-tested 2026‑11‑21: thickness alone is not the cause. Treat the explanation below as unproven.** Two
> counterexamples: Minute Machine's flap cards are boxes only **8 mm** thick along the camera's depth axis (y), and they
> render on the real Chromecast (the 09:33 reading was checked on the TV); and in the Tide Harbour spike a sky, nine veils
> and seven glows built as **single zero-thickness quads**, wound counter-clockwise as seen from the camera, render exactly
> as the same shapes built as boxes (identical pixels; `docs/diagnostics/tide-harbour-spike-2026-11-21/zero-thickness-quads.png`).
> So the 2026‑05 coin was invisible for another reason that the bisect below did not separate from thickness (its
> orientation or winding, which was not yet culled by default, or the thin axis it ended up with). If a thin mesh
> vanishes, check winding (`WF_CULL=0`) and the room first.

**Symptom:** Mesh actor has correct `Class Name`, `Model Type = Mesh`, `Visibility Mailbox` set to a true mailbox (or forced `=1`), valid `.iff` mesh on disk with a FLAT_SHADED MATL (`flags=0`, opaque color), and is comfortably inside a room bbox — but is invisible in-game. `RenderActor3DAnimates` log count matches the actor count (so the actor *did* get a renderer constructed). All the usual offenders below check out clean.

**Cause:** The mesh is **too thin along the camera-depth axis** for the rasterizer / depth pass to draw anything. For the SMB side-scroller (camera at Y=−20 looking +Y, X-Z is the screen plane), a coin disc authored as `(X half-extent 0.3, Y half-extent 0.04, Z half-extent 0.3)` — i.e. 8 cm thick in Y — never appears even though the 60 cm × 60 cm X-Z face *is* the camera-facing surface. The pre-shipped commit `8a4f822` SMB `?`-block coin hit this.

Note: this is distinct from the older "wrong-coordinate-system" variant where the *long* axis ended up along Y and the camera saw the thin edge; here the orientation is correct, but the thickness itself is too small.

**Fix:** Bump the thickness in the camera-depth axis until it renders. For SMB W1-1's camera at Y=−20 looking +Y, **Y half-extent ≥ ~0.2 m (40 cm total)** worked; 0.04 (8 cm) did not. The exact threshold is probably renderer + viewport dependent — bisect if you need the minimum.

**How to diagnose quickly:** force `wf_Visibility Mailbox = 1` (always-on hardwired) so script logic is taken out of the loop, blow the geometry up to a 3 m cube to confirm the actor reaches the render path, then shrink it down dimension by dimension until it disappears — the last dimension you shrunk is the camera-depth axis and the threshold lives there.

---

### 5. Per-actor collision mailboxes are dead under Jolt physics

**Status: fixed 2026‑05‑19** ([`6bb9a14a`](https://github.com/wbniv/WorldFoundry/commit/6bb9a14a)): `actor.cc` registers `JoltContactDispatch` through `JoltSetContactCallback`, so Jolt character contacts now call `Actor::Collision` on both actors and `COLLIDER_IDX` / `COLLISION_NORMAL_*` populate in interactive play. The entry below records the original failure.

**Symptom:** Forth script that reads `INDEXOF_COLLIDER_IDX`, `INDEXOF_COLLISION_NORMAL_X/Y/Z` (mailboxes 3044–3047, added by [`f4071a3`](https://github.com/wbniv/WorldFoundry/commit/f4071a3) — per-actor collision mailboxes) never sees a non-zero value during *interactive* play, even though the same script behaves correctly when the bridge directly `set_mailbox`'es those values. SMB W1-1's `?`-block "bump from below" trigger looks like this:

```forth
INDEXOF_COLLIDER_IDX read-mailbox 0<> if
  INDEXOF_COLLISION_NORMAL_Z read-mailbox 0 > if
    ... flip block to USED, spawn coin ...
  then
then
```

— the `0<>` guard fails every tick because `COLLIDER_IDX` stays 0.

**Cause:** [`wfsource/source/physics/collision.cc:513-520`](../wfsource/source/physics/collision.cc) explicitly *skips* populating the legacy collision event list whenever either object is Jolt-managed (has a valid `JoltCharacterID`). The skip avoids double-resolving physics — but `Actor::Collision()` is *only* called from the legacy event-list path (`collision.cc:309-310`), so for any Jolt-managed actor (the player, anything with a CharacterVirtual), `_lastColliderIdx` and `_lastCollisionNormal` are never written. They stay at their `Actor::StartFrame()` reset values (zero) forever.

`jolt_backend.cc` does not call `Actor::Collision()` or write the per-actor mailbox fields — there's no Jolt contact listener wired to that path.

**Fix:** Engine change — hook Jolt's character/contact callback to call `Actor::Collision(otherActor, normal)` for Jolt-managed actors. Tracked in [TODO.md](../TODO.md) under engine bugs. Until that lands, anything depending on per-actor collision mailboxes only works via bridge `set_mailbox` injection, not interactive play.

**Workaround for level scripts:** Don't rely on `COLLIDER_IDX` / `COLLISION_NORMAL_*` for trigger logic. Use alternatives like Z-velocity sign transitions, Z position thresholds, or pre-placed `ActBoxOr` trigger volumes that fire via their own activation mechanism.

---

### 6. `write-actor-mailbox` on `X/Y/Z_POS` is mesh-offset, not absolute world position

**Symptom:** A Forth script animates an anchored actor's position by writing `INDEXOF_Z_POS` (3011) — say, an SMB `?`-block coin that should pop up and fall back over 60 ticks — but the actor either teleports off-screen on the first write, or moves by twice the expected amount, or stays put.

**Cause:** `EMAILBOX_Z_POS` writes update `_position`, which the renderer concatenates onto the mesh vertices via the actor's physical matrix ([`renderassets/rendacto.cc:474`](../wfsource/source/renderassets/rendacto.cc)). The *visible* world Z is therefore `mesh_vertex_z + _position.z`. Two authoring patterns exist in the codebase, and they need *different* script conventions:

- **Mesh-in-local-space** (qbert popup pattern — [`wflevels/qbert_practice/blender_create_qbert.py`](../wflevels/qbert_practice/blender_create_qbert.py) `_make_popup_actor`): mesh vertices centered at origin, `actor.location` set separately. Exporter records `Position = actor.location`, mesh bbox is local. Z_POS writes are **absolute world Z**. Idle: `actor.location.z = baked`; on write: `_position.z = new_world_z` overrides.
- **Mesh-in-world-space** (SMB `add_box()` pattern — [`wflevels/smb_w1_1/blender_create_smb.py`](../wflevels/smb_w1_1/blender_create_smb.py)): `bpy.ops.mesh.primitive_cube_add(location=…)` + `transform_apply(scale=True)` bakes location into vertices; `actor.location` ends up at origin. Exporter records `Position = (0,0,0)` and mesh bbox in world coords. Z_POS writes are **additive offsets** on top of the world-baked mesh — writing `world_z` would push the actor to `world_z * 2`.

You can tell which variant any given actor is by reading its `.lev` entry: look at `Position` and the `Global Bounding Box`. If Position is `(0,0,0)` and the bbox is in real world coords, it's the world-baked variant. If Position is the world location and the bbox is centered near origin, it's the local variant.

**Fix:** Match the convention to the authoring style. For world-baked meshes, write just the *delta* (e.g. `0 → 3 → 0` for a 3 m up-then-down arc) and skip any "world Z" addition. For local meshes, write absolute world Z.

**Trap when copying patterns**: the SMB W1-1 coin originally copied the qbert popup_500 snippet *literally* (`7.5 + write-actor-mailbox`) without noticing the authoring difference, and the coin spent ~1 s at world z ≈ 15 m where nobody could see it. Now corrected in [`8a4f822`](https://github.com/wbniv/WorldFoundry/commit/8a4f822) → [`856f69c`](https://github.com/wbniv/WorldFoundry/commit/856f69c).

---

### 7. Visibility Mailbox value

**Cause:** `actor.cc isVisible()` reads `GetMeshBlockPtr()->VisibilityMailbox`. Mailbox 0 is *always false*; mailbox 1 is *always true* (hardwired in `mailbox.cc`). Actor-local mailboxes start at index 2000 (`EMAILBOX_LOCAL_START`).

| Value | Effect |
|-------|--------|
| 0 | Always invisible |
| 1 | Always visible |
| 2–1999 | Level-global mailbox (scripted) |
| 2000+ | Actor-local mailbox |

**Fix:** Set `Visibility Mailbox = 1` for any unconditionally visible object.

---

## "no animations" warning at runtime

**Symptom:** Console prints something like `RenderActor3DAnimates: no animations`.

**Cause:** The actor type uses `RenderActor3DAnimates` which expects skeletal animation data. A static mesh (UV sphere, simple geometry) has no animation tracks.

**This warning is harmless.** The mesh renders in its rest pose. Suppress it by switching the actor's render class to one that does not expect animations, or ignore it during level bringup.

---

## BungeeCam: target placement {#bungecam-target-placement}

The BungeeCam handler (`movecam.cc BungeeCameraHandler::update`) computes:

```
direction = (Target - Follow + TrackObject) - cameraPosition
```

where `Target`, `Follow`, and `TrackObject` are actor world positions.

**Common setup:** `Follow` at origin (0,0,0) world anchor, `TrackObject` = the player, `Target` = a fixed offset above the player's spawn point. The camera then looks from its current elastic position toward `(player_pos + offset)`.

**Gotcha:** If `Target` is placed far from the player (e.g. 10 units away in Y), the computed look direction tilts sharply toward `Target`, not toward the player, and the player ends up 30°+ off-screen.

**Rule of thumb:** `Target` should be within ~1 unit of the player's spawn position, with a small upward offset (e.g. `(0, 0, 0.5)`) so the camera looks slightly above the ball's centre.

### Marble Madness specific: CamShot Target = Player, not Target02

**Symptom:** Camera shows the path walls head-on (or looking through them) instead of looking down at the marble; the marble is off-screen or barely visible.

**Cause:** CamShot `Target` set to a fixed world-space empty (`Target02`). As the marble moves along the path the camera look direction stays pinned to the fixed point, not the ball. On a trough level the fixed point may end up inside or behind a wall.

**Fix:** Set CamShot `Target` to `'Player'`:

```python
obj['wf_Target'] = 'Player'
```

The BungeeCam then tracks the marble's actual position each frame, so the look direction always points at the ball regardless of where it is on the path.

---

## Camera sight line blocked by trough wall

**Symptom:** Marble is on the path and `Target` = `'Player'`, but the path geometry obscures the marble — the west or south wall fills the viewport.

**Cause:** With a SW isometric camera the sight line from the camera to the marble passes through the west trough wall. The wall top is at `Z = scale(h_left)` while the camera z at the wall's XY position is below that.

**Condition:** Sight line clears the wall when:
```
camera_z - 0.5 * (camera_z - marble_z) > wall_top_z
```
i.e. the midpoint of the camera-to-marble line is above the wall top.

**Fix:** Increase the CamShot Z offset until the condition holds. For `PATH_HALF=2.0` and `GAME_UNIT=0.05`, west wall tops reach z ≈ 4–5.5 m above the goal plane. A CamShot offset of `(-6, -8, 10)` from the marble puts the sight-line midpoint at z≈6.6, clearing walls of up to 6.6 m.

---

## Camera initial position (`SetCameraParametersFromShot`)

`CamShot01` sets the camera start position and initial look direction:

```cpp
outPos.direction = targetPos - camShotPos;  // Target02 - CamShot01
```

`Target02` is the look-at point at frame 0. Place `CamShot01` behind and above the player, `Target02` at or near the player spawn.

**Example that works for a ramp level:**

| Object | Position |
|--------|----------|
| Player | (0, 0, 4.5) |
| CamShot01 | (0, −2, 7) |
| Target01 (Follow) | (0, 0, 0) — origin anchor |
| Target02 (TrackObject / look-at) | (0, 0, 5.0) — just above player |

---

## "Blender build renders flat gray / untextured" → check the CamShot toggles first

A level can look completely untextured/gray when the textures are perfectly fine —
the culprit is often the **CamShot tracking toggles**, not the texture pipeline.
The BungeeCam `Rotation` (`Fixed|Track`) and `Position X/Y/Z` (`Absolute|Relative`)
enums decide whether the camera follows the player. With `Fixed`/`Absolute` the
camera parks at the CamShot's static pose and ignores `Track Object` — on a level
that's mostly white/gray (e.g. a snow level) that static view shows little colour,
which reads as "untextured."

Before suspecting textures: confirm faces are actually drawn textured (atlas bound,
white vertex colour) — e.g. force a known-good camera and look. If the *same* level
looks colourful from one camera and gray from another, it's the camera. (2026-05-22
snowgoons-blender investigation: the whole "untextured" symptom was `camshot_12`
exporting as Fixed/Absolute instead of Track/Relative.)

## "Vista camera renders flat mid-grey, chase camera looks fine" → snowgoons fog inheritance

Sibling failure mode to the CamShot-toggle gotcha above, but the symptom is
distance-dependent rather than camera-pose-dependent: zooming the camera out
fades distant terrain to uniform `(135, 135, 135)`, while a close third-person
shot looks textured. The cause is the **fog OAS fields on the `camera` actor**
(`FoggingColor`, `FoggingStartDistance`, `FoggingCompleteDistance`,
[`camera.oas`](../wfsource/source/oas/camera.oas)).

Levels scaffolded by importing snowgoons inherit its Earth-fog defaults:
`#888888` ramp 20 → 30 m. The engine reads these per-level at
[`game/camera.cc:68-69`](../wfsource/source/game/camera.cc) and calls
`SetFog` accordingly, so anything past 30 m fogs to flat mid-grey — and that
mid-grey happens to be close to the `v_color × v_lit` value an
unsuccessfully-textured primitive would render, so the symptom reads as
"texture missing" rather than "fogged."

Fix in the Blender level script (per-level data, no engine change):

```python
camera_actor['wf_FoggingColor']            = 0x000000   # match the sky
camera_actor['wf_FoggingStartDistance']    = 999.0      # past the 1000 m
camera_actor['wf_FoggingCompleteDistance'] = 1000.0     # far-clip plane
```

For airless settings (Moon, Mars, space) push past 1000 m and use sky-colour
fog. For Earth-style hazy outdoor, tune the ramp to the level's actual view
distance rather than leaving snowgoons' 20–30 m default. See
[`wflevels/moon_site01/blender_create_moon.py`](../wflevels/moon_site01/blender_create_moon.py)
for a vacuum template and [plans/2026-05-31-uninitialised-fog-defaults.md](plans/2026-05-31-uninitialised-fog-defaults.md)
for the full debugging trace.

## A decompiled `.lev` enum field whose DATA and STR disagree is corrupt

A `{ 'I32' { 'NAME' "Rotation" } { 'DATA' 0l } { 'STR' "Track" } }` is **invalid** —
`DATA 0` means index 0 (`Fixed`) but the label says `Track` (index 1). A stale/buggy
decompile can emit these; the Blender importer used to silently trust `DATA`, which
flipped Track→Fixed on round-trip. The importer now **hard-fails** on such a
mismatch (`export_level.py` enum branch) — regenerate the `.lev` from the binary
with the current levcomp if you hit it.

---

## A trigger overlaps a moving actor but its mailbox stays clear

Check the actor reference and inspect both boxes in the same frame. A mesh’s
average face normal can give the actor a slope plane that rejects contact even
when the boxes overlap. For an actor whose intended collision is a box, set
`obj["wf_collision_box_only"] = True` before export. Rebuild and check that
the actor has no generated slopeA through slopeD fields. Leave genuine ramps
alone. The [Færy Garden example](howto/blender-volume-colours.md) shows how
to check a trigger separately from planting helpers.

## Moving an ActBox has no effect on the Crabs layout

Check these in order before editing the script.

1. Save the Blender file. Run `task crabs`
   from the repository root. The default build reads `wflevels/crabs/placement.blend`.
   If you edited a copy, supply its path in `CRABS_PLACEMENT`. The value
   `scripted` bypasses Blender placement data.
2. In **Crab Settings**, select **Placement → Runtime** and enable
   **Shoreline → Scatter preview**. Authored and Pooled use the original
   numbered layouts. Preview shows the runtime bounds in Wide view.
3. If the outline is wrong, inspect `patches` in
   `build/crabs/crabs/actor-map.json`. The values are centimetres.
   Check the three [placement properties](howto/area-placement.md), mesh
   schema and parent transform. The volume must cross Z = 0. A tag on a
   regular gameplay actor has no effect outside this export workflow.
4. If the outline is right but a group is missing, check its population,
   footprint, gap and exclusions. At zero mud residents the fiddler
   close-up intentionally returns to Wide. Keep the seed fixed during review.

## `ActBox` aborts the instant it fires — "attempt to write to mailbox #0"

**Status: fixed.** [`actbox.cc:84`](../wfsource/source/game/actbox.cc) now writes the activator only when `Activated Actor Mailbox` is 2 or more, so the default 0 means "don't record". The entry below records the original failure.

**Symptom:** you place an `ActBox` trigger volume (e.g. to write `END_OF_LEVEL`), the player
enters it, and the engine aborts: `AssertMsg: attempt to write to mailbox #0, which is not
allowed` ([`mailbox.cc:68`](../wfsource/source/game/mailbox.cc) — mailboxes 0 and 1 are reserved,
`mailbox >= 2`).

**Cause:** `ActBox::activate` ([`actbox.cc:84`](../wfsource/source/game/actbox.cc)) writes the
activator's index to the **`Activated Actor Mailbox`** field *unconditionally* — and that field
**defaults to 0** ([`actbox.oas`](../wfsource/source/oas/actbox.oas)). So an ActBox configured
with only `MailBox`/`MailBoxValue` (leaving `Activated Actor Mailbox` at its default) crashes the
moment it triggers. The `MailBox` write (your real payload, e.g. `END_OF_LEVEL`) happens first
and *succeeds*; the very next line — the activator write to mailbox 0 — is what aborts.

**Fix (level-side):** set `Activated Actor Mailbox` to a valid mailbox (≥ 2). If you don't need
to record who triggered it, send it to a scratch slot — `SCRATCH_USER_START = 4005` (the 4000s
are the scratch range). Example from the SMB flagpole
([`blender_create_smb.py`](../wflevels/smb_w1_1/blender_create_smb.py)):

```python
flagtrig['wf_MailBox']                 = 1905   # INDEXOF_END_OF_LEVEL
flagtrig['wf_MailBoxValue']            = 1
flagtrig['wf_Activated By Actor']      = 'Player'
flagtrig['wf_Activated Actor Mailbox'] = 4005   # scratch — discard the activator (must be >= 2)
```

The engine-side guard (`0` means "don't record") is now in place, so this setting is only needed
when you want to record who triggered the box.

---

## `ActBox` crashes with `activate.cc:42` — `Activated By = 'Actor'` but no actor named

**Symptom:** A trigger volume fires and the engine aborts immediately with:

```
AssertMsg: object is activated by Actor but none is specified
activate.cc:42
```

**Cause:** The `ActBox` OAD field `Activated By` has four enum values: `All`, `Actor`, `Class`, `List`.
Default is `Actor` ([`activate.inc`](../wfsource/source/oas/activate.inc)). If the field is left at
`Actor` without setting `Activated By Actor` to a live object name, the activation check asserts.

This commonly surfaces when creating entry-trigger volumes programmatically and forgetting to set
`Activated By`:

```python
# Wrong — Activated By defaults to 'Actor'
trig['wf_MailBox']      = MOON_ACTIVE_VEHICLE
trig['wf_MailBoxValue'] = vehicle_id

# Correct — set Activated By explicitly
trig['wf_Activated By'] = 'All'   # fire for any actor that overlaps
```

**Fix:** always set `wf_Activated By` explicitly on every programmatically-created actbox. If
only the player should trigger it, use `'Actor'` + `wf_Activated By Actor = 'Player'`. For a
general entry volume that any actor can trip, use `'All'`.

---

## Added a mailbox to `mailbox.inc` but scripts using its `INDEXOF_` fail (`error 7 not_a_word`)

**Symptom:** you add a `MAILBOXENTRY( FOO, … )` row to
[`mailbox.inc`](../wfsource/source/mailbox/mailbox.inc), rebuild with `task build`, but every
Forth script referencing `INDEXOF_FOO` is silently rejected (`zforth compile error 7 (...):
not_a_word`) — and since zForth compiles each script as a unit, the *whole* script dies (even
unrelated lines), so e.g. an enemy stops moving entirely.

**Cause:** the script-side `INDEXOF_*` constants come from `mailboxIndexArray` in
[`engine/stubs/scripting_stub.cc`](../engine/stubs/scripting_stub.cc), which `#include`s
`mailbox.inc`. The incremental build keys on the `.cc` mtime, **not** the `#include`d `.inc`, so
editing only `mailbox.inc` relinks the binary with a **stale** `scripting_stub.o` — the new
constants never make it in. (Confirm: `strings engine/wf_game | grep INDEXOF_FOO` → MISSING.)

**Status:** this was the old `build_game.sh` sweep. The single CMake build (2026‑11‑14) tracks
`#include`d files, so a plain `task build` now picks up an edited `mailbox.inc`.

**Fix on an old binary:** force the recompile — `touch engine/stubs/scripting_stub.cc wfsource/source/mailbox/mailbox.cc`
then `task build`. Re-check `strings engine/wf_game | grep INDEXOF_FOO` → PRESENT. (Surfaced
2026-05-25 adding the SMB enemy/respawn mailboxes; see
[the plan](plans/2026-05-25-smb-enemy-walk-stomp.md).)

---

## Player↔enemy (and other CharacterVirtual↔CharacterVirtual) contact doesn't fire collision logic

**Symptom:** two `MOBILITY_PHYSICS` actors (e.g. Mario and a Goomba) collide *physically* (they
push each other) but neither's `COLLIDER_IDX`/`COLLISION_NORMAL_*` mailboxes populate, and any
`Actor::Collision`-driven logic never runs.

**Cause:** `MOBILITY_PHYSICS` actors are Jolt **CharacterVirtual** bodies, which aren't in
`gBodies`, so `JoltContactDispatch`'s `FindActorForBodyID` can't resolve the other party — the
character-vs-character contact is resolved for *movement* but never dispatched to
`Actor::Collision`. (Same reason the `Gold` coin uses proximity pickup, not `Collision`.)

**Fix:** use **proximity** instead — broadcast the player's X/Z to globals and have the other
actor compare against its own `X_POS`/`Z_POS` (squared distance avoids needing `abs`). The SMB
Goomba/Koopa stomp-vs-hurt detection works this way (`blender_create_smb.py` `ENEMY_SCRIPT`).
Collision mailboxes *do* work for character-vs-**static** (e.g. the `?`-block, an anchored
Generator in `gBodies`).

---

## How to run a standalone level

```bash
cd wfsource/source/game
LD_LIBRARY_PATH=../../../engine/libs DISPLAY=:0 ../../../engine/wf_game -L/abs/path/to/level-standalone.iff
```

The standalone wrapper format:

```iff
L4  standalone level
├── ALGN  sector alignment
├── RAM  object and asset memory configuration
├── ALGN  sector alignment
└── LVAS  included level.iff
```

The corresponding `iffcomp` source is:

```
{ 'L4'
    { 'ALGN' .align( 2048 ) }
    { 'RAM'
        'OBJD' 100000l
        'PERM' 300000l
        'ROOM' 300000l
        'FLAG' 1l 1l    // doomStickFlag, bungeeCamFlag
    }
    { 'ALGN' .align( 2048 ) }
    [ "../level.iff" ]
}
```

Build it from the repository root; the script also builds `<name>-standalone.iff` when
`wflevels/<name>/<name>-standalone.iff.txt` exists:

```bash
bash wftools/wf_blender/build_level_binary.sh <name>
```

---

## Building a new minimal level from scratch — the four-gotcha chain {#minimal-level-gotchas}

Authoring a tiny level (e.g. the `pilot_demo` in-engine PILOT demo —
`wflevels/pilot_demo/blender_create_pilot_demo.py`) by importing snowgoons infrastructure,
stripping it, and adding your own geometry hits four crashes in order. Each one's *visible*
symptom points away from its real cause:

1. **`level.cc:708` assert `plmc->tagRam == IFFTAG('R','A','M','\0')`** — you ran the inner
   `<name>.iff` instead of the L4-wrapped `<name>-standalone.iff`. The engine's `-L` loader
   expects the `RAM`-tagged standalone form. Fix: add a `<name>-standalone.iff.txt` wrapper
   (see "How to run a standalone level" above) so the pipeline emits `<name>-standalone.iff`,
   and run *that*. (`-L<level>` runs a level directly — no `cd.iff` needed.)

2. **`assets.cc:196` assert `roundedSize == entry._size`** (with a `DiskTOC: Entries=…` dump) —
   the level has **no renderable room geometry**, so levcomp emitted `nRooms = 0` (check
   `<name>.ini` → `[Rooms] nRooms`) and the room-slot loader reads a bogus TOC entry. A bare
   player isn't enough — its mesh goes to `PERM`. Fix: include ≥1 mesh actor whose
   **world-center is inside a room bbox** (levcomp assigns actors to rooms by center; widen
   the `room` actor's `wf_original_bbox` to contain it). Related: "Texture atlas empty /
   Room0.tga is 146 bytes" below.

3. **`textile` aborts the build (silently)** — reusing imported snowgoons/qbert meshes drags
   in their `.tga` textures, which aren't in your level dir; `textile` exits non-zero
   ("couldn't find texture G_…"), and because `build_level_binary.sh` pipes textile to
   `/dev/null` under `set -e`, the script dies at step 3 and **leaves the previous
   `-standalone.iff` stale** (its mtime is *older* than `<name>.lvl` — the tell-tale). Fix:
   build your own geometry from **flat-colored primitives** — a Principled-BSDF material with
   a base color and no texture image (mirror qbert's cubes / the `pilot_demo` floor). textile
   then has nothing to look up. Re-run `textile` *without* the `>/dev/null` to see its errors.

4. **CamShot `Target`/`Follow` dangle after deleting imported objects → camera assert.**
   Deleting imported objects shifts object indices, so a CamShot's `Target` (look-at) and
   `Follow` (anchor) `OBJREFERENCE`s can dangle → `SetCameraParametersFromShot` stops the game,
   naming `Target` or `Follow` (`RequireShotReference` in `movecam.cc`). Fix: set `camshot['wf_Target']` and
   `camshot['wf_Follow']` to a *live* object's name (e.g. the player's `obj.name`) and aim the
   shot to frame it.
   - As of 2026-06-13 a dangling/destroyed **`Track Object`** no longer crashes — the camera
     degrades to its shot position via `CameraHandler::ResolveTrackObject` (it just stops
     following). Still set `wf_Track Object` to a live object if you want the camera to track.
   - The masked `terminate called without an active exception` (SIGABRT at shutdown) this
     used to surface as is also gone: the debug-bridge listener thread is now detached and a
     shared `std::set_terminate` handler names the real cause, so you see the camera assert
     directly. See also "BungeeCam: target placement".

---

## Assembling the `cd.iff` bundle — feed cdpack the **standalone** IFFs, not the bare LVAS

**Symptom:** Running `wf_game` with no `-L` (default `cd.iff` path) aborts immediately
while opening the bundle:

```
AssertMsg: Attempted to read past end of chunk: ALGN  count = 12, _bytesLeft = 4
iff/iffread.cc:108
```

or, one layer deeper, after the bundle opens:

```
plmc->tagRam == IFFTAG('R','A','M','\0')   level.cc:708
```

**Cause:** `cd.iff` is a `GAME` form whose `TOC` lists `SHEL` + N level bodies
([cdpack-rs](../wftools/cdpack-rs/src/main.rs)). Two ways to get it wrong:

1. **No `GAME`/`TOC` envelope** (the `ALGN count=12` abort). The loader reads
   each 12-byte TOC entry as `{ tag, offset, size }` ([disktoc.cc](../wfsource/source/iff/disktoc.cc)).
   If the file is a bare level chunk (e.g. a single `L4`+`ALGN`, what you get by
   copying a `-standalone.iff` straight to `cd.iff`), the loader reads a phantom
   12-byte entry out of the alignment padding and runs off the end. Always build
   `cd.iff` through cdpack, never by hand.
2. **Wrong level-body flavor** (the `tagRam` abort). `game.cc:348` seeks to
   `tocLevelEntry._offsetInDiskFile + SECTOR_SIZE` — **one sector past** the TOC
   offset — before reading the `RAM`/`OBJD`/`PERM`/`ROOM`/`FLAG` config. So each
   level body needs a leading `ALGN` sector. The **`-standalone.iff`** (`L4`-rooted,
   `RAM\0` at its own offset 2048) has it; the bare **`*.iff`** (`LVAS`-rooted) does
   **not**. Feed cdpack the `-standalone.iff` files.

**Fix / reproducible build:** `task build-cd-iff` packs the levels listed in
[`wflevels/main-cd.manifest`](../wflevels/main-cd.manifest) with `scripts/build-main-cd.py`, which
feeds cdpack the `-standalone.iff` files.

Level order = TOC order: `GetTOCEntry` is a plain array index ([disktoc.hpi:48](../wfsource/source/iff/disktoc.hpi)),
so the TOC tags are cosmetic — the first level argument becomes level 0 (the
default `_desiredLevelNum`), the next is level 1, etc. `shell.fth` selects the
boot level via `INDEXOF_LEVEL_TO_RUN`.

> Regression note: commit `527c15f` (2026-05-16) rebuilt `cd.iff` by hand and
> dropped the `GAME`/`TOC`/`SHEL` envelope, producing the `ALGN count=12` abort.
> The `build-cd-iff` task exists so this can't recur silently.

---

## Mesh material: use FLAT_SHADED for simple geometry

**Symptom:** Mesh actor has correct `Model Type = Mesh`, `Visibility Mailbox = 1`, and a valid `.iff` file, but appears invisible or washed-out.

**Cause:** The `_MaterialOnDisk` struct in the mesh IFF has `_materialFlags = TEXTURE_MAPPED (2)` and references a texture (e.g. `G_SnowyGrass1.tga`) that isn't available in the level's atlas. The runtime falls back to `emptyTexture` (zero-size), which may render as black or be clipped by the depth pass.

**The `textile` tool** packs referenced textures into the room atlas (`Room0.tga`) and emits `Room0.ruv` for UV remapping. If the source mesh references a texture from a different level, the atlas won't contain it and the lookup silently returns `emptyTexture`.

**Fix:** Use `_materialFlags = FLAT_SHADED (0)` with a solid color for new geometry (no texture lookup, no atlas dependency). In the Blender export script, set material flags to 0 and pick an explicit RGB color. To patch an existing `.iff` binary:

```python
import struct
with open('ramp.iff', 'rb') as f: data = bytearray(f.read())
# MATL data offset: find 'MATL' tag, skip 8-byte header
# struct: 4(flags) 4(color=R<<16|G<<8|B) 256(texName)
# flags=0 → FLAT_SHADED; color=0x00FF8000 → orange
struct.pack_into('<I', data, matl_data_offset, 0)           # flags
struct.pack_into('<I', data, matl_data_offset + 4, 0x00FF8000)  # color
data[matl_data_offset+8:matl_data_offset+264] = b'\x00'*256  # no texture
with open('ramp.iff', 'wb') as f: f.write(data)
```

After patching rebuild the level IFF and standalone:

```bash
cd wflevels/<name>
../../wftools/iffcomp-rs/target/release/iffcomp -binary -o=../<name>.iff <name>.iff.txt
../../wftools/iffcomp-rs/target/release/iffcomp -binary -o=../<name>-standalone.iff <name>-standalone.iff.txt
```

---

## Distant textures shimmer or the frame rate drops

Check both the build and the runtime: the global Mipmapping checkbox cannot enable mip levels the level did not build. Inspect `textile.flags` for `MIPMAP_TEXTURES`, confirm the built IFF contains its mip assets, and verify the target backend actually samples them. Compare the live switch off/on/off at a fixed camera, reporting presented FPS over recorded windows and checking close and far atlas edges. Do not put black-key alpha-cutout textures on the mip-safe page; its key and sampling limitations are documented in [cloth and flags](howto/cuckoo-clock-village/cloth-and-flags.md). See [level building](level-building.md#materials-and-cast1-performance) for the full authoring procedure.

Mipmapping does not create geometry LOD. Verify that a level explicitly authors and switches its mesh variants before assuming distance-based detail reduction is active; check transitions and measure the feature with a live setting. Discuss engine changes separately.

## Texture atlas empty / Room0.tga is 146 bytes

**Status:** the first bug below is fixed: `rgba_555()` now makes only texels with alpha below 85
transparent, and an opaque black keeps bit 15 set, so 32-bit RGBA textures pack. The entry records
the original failure.

**Symptom:** After `textile-rs` runs, `Room0.tga` is only 146 bytes (4×16 pixels). The mesh
material has `TEXTURE_MAPPED` set and references a TGA file that exists, but the atlas
contains only zeros. The mesh renders as solid colour with no texture applied.

**Cause:** Two bugs in `wftools/textile-rs/src/bitmap.rs` interact:

1. `rgba_555()` returns `0x0000` (the BGR555 transparent key) when alpha > 170 — i.e. for
   every fully-opaque pixel in a standard RGBA (32-bit) TGA. Every pixel becomes 0x0000.

2. `find_existing()` compares the all-zero texture pixel data against the newly-initialized
   all-zero atlas. They match, so the texture is falsely considered "already present." The
   blit is skipped, the allocation map records no usage, and the atlas crops to its minimum
   no-data size.

`Room0.ruv` still records the correct texture name and dimensions (from the dedup-match path
before blitting), so the engine starts without errors but finds only transparent pixels.

**Fix:** Generate textures as **24-bit RGB** TGA, not 32-bit RGBA. PIL uses 24-bit when you
create the image with `Image.new('RGB', ...)`. `textile-rs` detects `bpp=24` and takes the
`try_load_tga_bgr555()` fast path which calls `br_colour_rgb_555()` with no alpha logic.

```python
img = Image.new('RGB', (W, H), (255, 255, 255))   # 24-bit RGB, no alpha channel
```

**Verification:**

```bash
ls -lh Room0.tga       # > 1 KB for a real texture
xxd Room0.tga | head   # first pixels should NOT be 0x0000
```

`Room0.ruv` having a correct entry does NOT prove the texture was blitted.

---

## Painted atlas looks correct in Blender but the textured level is black

Tulpenkade's solid-colour test drew the town, and an unlit copy of the
textured material still rendered black. Replacing the cooked atlas pixels
with a coordinate grid made the sampled rows visible. Blender had put the
brick and slate at the bottom of the image. The cooked texture read the same
numeric V coordinates from the top, where the atlas had unused black tiles.

Inspect the pixels of `Room0.tga` and the UVs of an identifiable face. For
this level's atlas, the generator converts Blender V to `1 - V` when it builds
the World Foundry mesh. Its Blender review render uses the original UVs.
Keep this conversion local to the asset that uses this layout. Existing
levels may already author UVs in cooked-image order. A solid-colour pass with
the same face indices also helps distinguish an atlas issue from a winding
issue. [Tulpenkade generator](../wflevels/dutch_cuckoo_village/generate.py)

---

## Texture colour disappears in-game (transparent key 0x0000)

**Symptom:** Texture looks correct in an image viewer but text or dark regions are invisible
in-game. Background colour renders fine; dark foreground disappears.

**Cause:** The engine uses BGR555 colour `0x0000` as the transparent pixel key.
`br_colour_rgb_555(r, g, b)` rounds each channel to 5 bits: any colour with all channels
below 8 produces `(0, 0, 0)` = 0x0000 = transparent.

```
(20, 20, 20) → br_colour_rgb_555 → (0, 0, 0) = 0x0000 → transparent (invisible)
(40, 40, 40) → br_colour_rgb_555 → (1, 1, 1) = 0x0421 → opaque ✓
```

**Fix:** Use a minimum channel value of 8 in any colour that must be opaque. For dark text,
`(40, 40, 40)` is a safe minimum that is visually near-black and rounds to a non-zero
BGR555 value.

**Rule:** no intentionally-opaque colour should have all three RGB channels below 8. (This applies to
24-bit and palettised textures; opaque black in a 32-bit RGBA texture stays opaque.)

Full root-cause analysis: [docs/investigations/2026-05-16-textile-rs-rgba555-dedup-bug.md](investigations/2026-05-16-textile-rs-rgba555-dedup-bug.md).

---

## Texture turns flat after adding vertex color, or alpha has no effect

**Textured mesh turns flat on tinted vertices:** The legacy texture mode uses
the sampled texture only when vertex color is white. A non-white vertex color
replaces it with flat color. Texture × vertex-color tinting needs
`TEXTURE_MODULATE` (mode 3); the current Blender exporter writes white vertex
colors and does not emit that flag, so it cannot author this effect yet. Paint
the shading into the texture or plan the exporter change before relying on
vertex-baked shading.

**Transparent texels appear opaque:** An ordinary opaque material ignores
texture alpha. Use `wf_alpha_cutout` for holes, then check the exported material
and an actual runtime frame. `wf_opacity < 1` blends the whole material; it does
not provide a separate blend amount for each texel.
These effects remain supported with the Cast1 opaque-texture speedup, but their
draws use the existing general shader. Large overlapping
surfaces can cost more; a sparse-use FPS cost has not been measured. See
[Materials and Cast1 performance](level-building.md#materials-and-cast1-performance)
for the modeler-facing tradeoff and current exporter controls.

---

## On Android a level takes many seconds to load, and the loading bar sits in its unknown phase {#android-slow-load-deflated-bundle}

**Symptom:** in the `check` logcat, `wf_dream: loading: start` → `loading: progress assets=0/N`
takes seconds (11.5&nbsp;s for the last Clocks level on cast1). `assets=0/N` → `N/N` is fast, and
the same level from a one-level bundle loads in a fraction of a second. Levels late in a big
bundle are slow; levels near its front are fast.

**Cause:** the APK holds the bundle (`assets/cd.iff` or `menu-cd.iff`) deflated. Every backward
`AAsset` seek re-inflates it from byte 0. The 5d2c651b9 reader made about 12 of them loading the
permanent assets; the current reader (A2) makes none there, but the UI font read and the seek to a
late level still inflate everything in front of it.
**Fix:** store `.iff` bundles uncompressed (`androidResources.noCompress += ".iff"`, already set
for every flavor); check the APK with `python3 scripts/check-screensaver-apk-assets.py --audit
APK`. Details, measurement and the sweep of every flavor are in the level guide's
[Load time on Android](level-building.md#load-time-on-android-bundle-compression-and-level-position).

---

## Level entry got longer, or play pauses when an ordinary surface first appears

**Symptom A — a one-time pause during play** (Cast1 or another GLES device):
the scene hitches once, the first time an ordinary opaque textured surface
(one without `wf_texture_palette`) becomes visible after the level started, for
example on a scripted reveal or a late spawn. **Cause:** the renderer links its
no-palette opaque program the first time it draws such a batch; a cold driver
compile took about 90 ms on Cast1. **Fix, if the pause matters more than a
longer level transition:** turn on **Prewarm No Palette Program** in the
**Rendering** sheet of the level's `levelobj` object and re-export. The level
then links the program while it loads.

**Symptom B — a level's transition became longer after opting in.** That is
the cost of the opt-in: in diagnostic Cast1 pairs the presented interval
across level loading rose from a median of about 184 ms to about 284 ms. If
the level never draws an ordinary opaque batch after entry, turn the setting
off: it then links nothing at all.

**Do not opt in because a level merely contains ordinary materials.** Faces on
hidden or never-shown actors are never drawn, so without the opt-in they cost
nothing; with it, the level pays about 90–100 ms of load time for an unused
program. Levels whose opaque textured faces all use palette recoloring never
create the program either way. Palette recoloring, `wf_alpha_cutout`,
`wf_opacity` blending and modulation keep working with or without the opt-in;
a batch that mixes palette and ordinary faces stays one draw on the
palette-capable program.

**Check:** run the level with `--frame-profile` and read
`level-object: … prewarm-no-palette-program=0|1` at load and
`no-palette-program: created reason=prewarm|lazy wall-ms=…` when the program is
linked. Levels compiled before the setting existed report `payload-bytes=568`
and read as off. See
[No-palette opaque shader and level prewarm](level-building.md#no-palette-opaque-shader-and-level-prewarm).

---

## Mesh face normals & backface culling

> **UPDATED 2026‑09‑21 — software backface culling is ON BY DEFAULT (`WF_CULL=0` opts out).**
> The `glpipeline`/Metal backends skip any triangle whose normal points away from the camera.
> It shipped opt‑in on 2026‑06‑13 because several shipped meshes were wound INWARD; those have
> since been rewound level by level (dome, qbert cubes, marble‑madness, `mm_practice_blender`)
> and the flip landed after a 20‑level A/B sweep — 15 levels byte‑identical cull‑on vs cull‑off,
> the other five differing only in 93–167 px of back‑face bleed the cull correctly removes.
> **Winding/normal direction is now load‑bearing** — a face wound the wrong way **vanishes**,
> it does not merely shade wrong. Plan:
> [2026-06-13 planetarium-dome + culling](plans/2026-06-13-planetarium-dome-view-engine-wide-backface-culling.md)
> ("Effort 2" for the sweep). Guard: `tests/test_backface_cull_invariant.py`.

**How it works.** Each face normal is computed once at load from winding order —
`CalculateNormal = (v1-v0) × (v2-v0)` (`gfx/face.hpi`). The cull (in
`gfx/glpipeline/backend_modern.cc::DrawTriangle`) transforms that normal + the face centre into
eye space via the modelview and skips the triangle when `dot(Ne, Pe) > 0` (normal facing away
from the camera at the origin). The same normal also drives one-sided lighting, so a wrong-way
normal both **culls** the face *and* (when it isn't culled) leaves it **dark/ambient-only**.

**The winding rule.** Author every face so its normal points toward where the surface is meant
to be **seen from**:
- **Exterior-viewed** geometry (props, towers, treemap cells, floors, ground, terrain seen from
  above) → normals point **outward / upward (+Z for a top face)**.
- **Interior-viewed** geometry (room boxes seen from inside, a dome/skybox the player stands
  within) → normals point **inward, toward the viewer**.

**Whose hand? Blender's.** The engine computes `(v1−v0)×(v2−v0)` directly from
the stored face indices. `export_level.py` writes Blender's triangulated loop
order and imports it unchanged, so what is outward in the viewport is outward
in the engine and import → export preserves face order. The hand-written box list
`[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]` (`add_solid_box` / `make_box_mesh`)
is an **exterior** box — do **not** reverse its tuples; `recalc_face_normals` is right for props;
only an interior (dome) gets `reverse_faces`. Hand-written `.iff` files use the
same Blender order. Checked-in meshes were reviewed and migrated; external old-hand
IFFs need offline conversion. Guard: `tests/test_blender_addon_export.py::test_exported_faces_are_wf_outward`.

**Hardware culling scope.** The built-in `rendacto.cc` cube already follows the engine's normal
rule. The tiled image matte was reordered to follow it on 2026‑10‑16 and remains exempt as a
two-sided surface. These checks do not certify every asset for GPU hardware culling. A GPU-skinned
mesh needs its own audit of cooked triangles, material sides, animated poses and transforms;
ordinary meshes still use software culling. Replacing software culling engine-wide would require
an audit of every distinct shipped mesh, procedural draw path and transform variant. See the
[GPU skinning experiment](plans/2026-10-16-gpu-skinning-chromecast-experiment.md).

**Diagnosing.** A face that **disappears** from the intended view is wound
backwards (toggle `WF_CULL` off and on — if the surface reappears with `WF_CULL=0`, it's a
winding bug, not a missing mesh). With culling off, a wrong-way prop is not invisible but **lit
from the far side**: walls and roofs come out one flat tone, easily mistaken for a depth-sort
fault. Do the recalc **per closed shell before merging** shells that share vertices (welded
shophouse rows turned into one non-manifold blob and the recalc flipped walls at random). Do not
use "a box survives culling" as the test: a box keeps its inner faces either way.

**Coplanar faces flicker — and the ground is the usual place.** Two faces in the same plane
sharing an edge (a prop's bottom face on the ground quad, a podium's face on a parapet's plane,
a slab bottom on a podium top) alternate per pixel along the shared edge as the camera moves
("z-buffer issues at the bottom of the buildings"). The 24-bit depth buffer is not the problem;
the geometry is. Omit faces that can never be seen (a prism standing on the ground needs no
bottom), and inset anything that would otherwise share a plane by a few centimetres.

**Escape hatch — two-sided surfaces.** A genuinely double-sided surface (the matte/HUD
background, a thin billboard/flag) should set the material's `DOUBLE_SIDED` flag
(`gfx/material.hp`), which exempts it from culling. The matte path passes this automatically;
the engine never culls the background.

**Enable / disable:** culling is **on by default** (since 2026‑09‑21); run with `WF_CULL=0` (env)
to turn it off engine-wide, and `WF_CULL=1` or unset to turn it on. Toggling it is the quickest
way to tell a culling/winding issue from a genuinely missing mesh.

---

## Marble actor OAD configuration (MarbleHandler)

A "marble" actor uses `MarbleHandler` instead of `GroundHandler`. The handler is selected automatically when the actor's `TurnRate` OAD field is exactly `0.0`; AirHandler transitions to MarbleHandler (rather than GroundHandler) on landing.

**Required OAD values for a marble actor:**

| Field | Value | Why |
|-------|-------|-----|
| `Turn Rate` | `0.0` | Selects MarbleHandler on landing |
| `Max Air Speed` | ≥ 50 | **Must not be 0** — see gotcha below |
| `Horiz Air Drag` | `0.0` | Marble keeps horizontal momentum while airborne |
| `Vert Air Drag` | `0.0` | Falling speed accumulates unimpeded |
| `Air Acceleration` | `0.0` | No mid-air steering |
| `Jumping Acceleration` | `0.0` | No jump |
| `Running Deceleration` | ~0.05 | Rolling friction (lower = less friction) |
| `Max Ground Speed` | ~20 | XY speed cap while rolling on ground |
| `Falling Acceleration` | ~9.8 | Gravity magnitude |

MarbleHandler carries the full 3D velocity each frame. Gravity accumulates in Z; Jolt projects the Z component onto the slope normal, producing downhill motion. `Max Ground Speed` caps only the XY components so the ball does not roll infinitely fast.

---

## Marble barely moves on a gentle slope — `Running Deceleration` too high

**Symptom:** Marble spawns on a downward slope but crawls or stops immediately; reducing friction has no effect.

**Cause:** `Running Deceleration` is applied as an artificial reverse-thrust every frame when the joystick is at rest.  On a 2.2° slope gravity ≈ 0.38 m/s². Any `Running Deceleration` above ~0.35 exceeds this and the net acceleration is negative — the ball decelerates to zero and stays there.

**Fix:** Set `Running Deceleration` to `0.0`.  Let surface friction alone determine rolling resistance.  Typical working values:

| OAD field | Value |
|-----------|-------|
| `Running Deceleration` | `0.0` |
| `Surface Friction` (player) | `0.3` |
| `Surface Friction` (mesh/statplat) | `0.2` |

Combined friction ≈ 0.06; the ball rolls down grades of 4°+ without joystick input.

> **Caveat (Jolt):** the `Surface Friction` rows above are effectively **dead under the Jolt
> backend** — `MarbleHandler::predictPosition` never reads `Surface Friction`, and the legacy
> wheel-friction path that did is skipped because `supportingObject` is never set for a Jolt
> `CharacterVirtual`. The only horizontal-velocity decay that actually applies to a
> doom-stick/marble actor is `Running Deceleration`. See the next section.

---

## "I set Surface Friction / Air Drag to 0 but the actor still stops dead on landing"

**Symptom:** A coin / projectile / marble has `Surface Friction = 0` **and** `Horiz Air Drag =
0`, drifts correctly while airborne, but **freezes its horizontal position the instant it lands**
— it won't slide.

**Cause:** Under Jolt, `Surface Friction` and the air-drag fields are **not consulted** for
doom-stick/`MarbleHandler` actors (TurnRate == 0). The *only* horizontal decay applied is
`Running Deceleration` (`movement.cc:680`, `MarbleHandler`: `vel.X *= 1 - RunningDeceleration *
dt * 30`; `:233`, `GroundHandler`: same). Its movebloc default is **0.90** — that's ≈ a full
stop within a single frame, so any actor that doesn't override it loses all horizontal momentum
on contact. (Airborne motion is fine because `AirHandler` doesn't apply this decay.)

**Fix:** Set **`Running Deceleration = 0`** on the actor. Setting `Surface Friction` / `Air
Drag` to 0 does **not** do it. Example: the SMB `?`-block coin (`blender_create_smb.py`
`_make_coin_template`) is meant to keep its generator-imparted +X drift and slide rightward
along the ground; it only does so with `Running Deceleration = 0` (with the 0.90 default it
froze the moment it landed — verified by [tests/verify_coin_slide.py](../tests/verify_coin_slide.py)).
See [the gold-value follow-up plan](plans/2026-05-25-smb-gold-value-wire-and-doc-fix.md).

---

## Marble frozen at spawn — `MaxAirSpeed = 0` kills gravity in AirHandler

**Symptom:** Marble spawns on the ramp but never moves; position is constant every frame.

**Cause:** `AirHandler::predictPosition` applies a speed cap:
```cpp
if (newSpeed > maxSpeed)
    newVelocity *= (maxSpeed / newSpeed);
```
When `MaxAirSpeed = 0`, `maxSpeed = 0`, and the condition `newSpeed > 0` is immediately true on the first frame that gravity accumulates any velocity. The entire `newVelocity` vector is zeroed, including the gravity component. The marble can never fall to the ramp surface, so `JoltCharacterIsOnGround` never returns true and MarbleHandler is never selected.

**Fix:** Set `Max Air Speed` to a value large enough that normal free-fall never hits it — `50.0` is a safe default. The value `0.0` does **not** mean "unlimited"; it means the speed cap is zero.

---

## Marble stuck in AirHandler — slope classified as `OnSteepGround`

**Symptom:** Marble spawns above a sloped surface, falls (position decreases in Z), but never transitions to MarbleHandler; it passes through or bounces off the slope indefinitely.

**Cause:** Jolt's `CharacterVirtual` classifies the contact surface as `OnSteepGround` when the slope angle exceeds `mMaxSlopeAngle` (set in `jolt_backend.cc`). `AirHandler` transitions only when `JoltCharacterIsOnGround` returns true, which requires `GetGroundState() == OnGround` — not `OnSteepGround`. With the old default of 45°, a ramp at exactly 45° was classified as steep and the marble never landed.

**Current setting:** `mMaxSlopeAngle = 80°` (raised 2026-04-30). Slopes up to 80° register as `OnGround`.

**Rule of thumb:** Keep ramp angles below 75° to stay safely under the limit. If you need steeper geometry (walls, near-vertical chutes), it will register as `OnSteepGround` and the marble will slide off rather than roll.

---

## Marble / sphere physics on slopes: velocity accumulation

*(Historical note: this section describes the `GroundHandler` approach that predates `MarbleHandler`. Marble actors now use `MarbleHandler` which is not affected by this issue. `jolt_backend.cc` has since replaced the fix below: it now takes all three velocity components from the position delta, on the ground and in the air.)*

**Symptom:** Character on a sloped surface moves extremely slowly (~0.001 WF-units/frame).

**Cause:** `JoltCharacterUpdate` clamped `vel_z` to 0 whenever `GetGroundState() == OnGround`. `GroundHandler` adds one frame of `−gravity × dt` to `newVelocity` each frame, but since `vel_z` was zeroed after the previous step, the slope only receives a single frame's worth of gravitational impulse per frame.

**Fix (implemented):** In `jolt_backend.cc:JoltCharacterUpdate`, only clamp `vel_z` when the ground normal is nearly vertical (`normal.z > 0.966`, i.e. slope < 15°). On inclined surfaces, `vel_z` accumulates between frames.

---

## Marble stops dead at ramp-to-floor junction

*(Historical note: this section describes a `GroundHandler` + `wheelVelocity` issue. Marble actors now use `MarbleHandler` which carries full 3D velocity directly and is not affected. The `velCache.Y` fix described here is still in `jolt_backend.cc`.)*

**Symptom:** Ball rolls freely down a slope but halts the instant it reaches flat ground.

**Cause:** `CharacterVirtual::GetLinearVelocity()` returns the *input* velocity, not Jolt's resolved post-constraint velocity. `GroundHandler`'s `wheelVelocity.Y` was never updated from the actual slope displacement, so Y velocity dropped to zero at the transition.

**Fix (implemented):** `jolt_backend.cc:JoltCharacterUpdate` computes effective Y velocity from the position delta:
```cpp
if (dt > 0.0f)
    e.velCache.SetY((newPos.Y() - e.posCache.Y()) / Scalar(dt));
```

---

## Actor falls out of room → `terminate called without an active exception`

**Symptom:** Game runs, then prints `Room::UpdateRoomContents: object N fell out of room 0; re-adding` followed by `is not in any room (or is in the wrong room at startup)` and then crashes.

**Cause:** The room's `Global Bounding Box` does not extend far enough in the direction the actor travels. `levcomp` assigns actors to rooms by checking whether the actor's bbox **centre** is inside the room bbox — but the room also defines the *containment volume* checked by `Room::UpdateRoomContents` each frame. If the actor drifts outside, the re-add fails and the engine terminates.

**Fix:** The room bbox and the playfield geometry are independent. Extending a ramp mesh does not grow the room — you must update the room `Global Bounding Box` separately to cover the full volume the player can reach.

**Rule:** Room bbox Z-min must be lower than the lowest point the player can reach. For a ramp ending at Z=−4, set room Z-min to −10 or lower to give headroom.

**Debugging the out-of-bounds position:** the `fell out of room` line from `Room::UpdateRoomContents` ([`room.cc`](../wfsource/source/room/room.cc)) already gives the object's kind and position and the room's position and box.

---

## Invalid editable object data at a sector boundary {#lvl-sector}

If a small script or actor change causes `Invalid editable object data in level` even though the settings table is intact on disk, check the byte length of the generated `.lvl` modulo 2048. [DiskTOC](../wfsource/source/iff/disktoc.cc) rounds the payload length up to the next sector. [LoadLevelData](../wfsource/source/game/level.cc) starts reading at the eight-byte chunk header. With a remainder of 2044, the last four bytes of the settings descriptor table fall outside the read.

The Midnight Painters reproduced this at 92,156 bytes. Sharing a repeated Forth visibility word brought it to 91,216 bytes and the same engine loaded the level. Check for a remainder greater than 2040 after building, as in [the village build](../wflevels/midnight_painters/build.sh). The underlying reader still has this limitation.

## Added a `<Name>Settings` holder, level aborts with `Missing editable descriptors for actor N` {#missing-editable-descriptors}

**Symptom:** The level stops at load with `Missing editable descriptors for actor 12` (the number is the settings object's actor index) and no other message. The same level built earlier ran.

**Cause:** The engine you are running was compiled before the settings type was registered, so it has no descriptor for that object type (`Level::` in `wfsource/source/game/level.cc` looks the type up in the engine's table and aborts when it is missing). The container's `/build/wf-game` and a device APK's engine are separate builds, and neither updates when you edit the `.oas` or the registry.

**Fix:** Rebuild the engine that runs the level: `scripts/in-linux-container.sh scripts/build-wf-game-container.sh` for desktop and capture runs, and a fresh APK build for a device (from a clean worktree of `HEAD` if other sessions have uncommitted engine edits). Check you added the `OBJECTENTRY` to `objects.mac`, ran `task gen-oas-headers`, added the one-line entries to `objects.col`, `objects.inc`, `objects.lc` and `objects.names`, and regenerated the `.oad`.

**Related traps** (the whole recipe is in [the level guide](level-building.md#adding-a-settings-object-to-a-level)): a type inserted anywhere but the end of the registry makes already-built levels read another type's fields, so rebuild every level that carries a settings object after any registry change or merge; a comma in a help string breaks `prep`'s argument split; field indices come from the `catalog` tool, never by hand.

---

## A scripted or hidden actor outside the room → silent abort, only at certain times {#parked-actor-outside-room}

**Symptom:** The engine exits with no message, no `fell out of room` line and no assert, and only at particular clock times or script phases: a level that runs for minutes, then dies at 10:00:03 every time, or only when a particular figure is "off stage". Looks like a flaky crash; it is not.

**Cause:** The room's containment test applies to **every actor, visible or not**, including one a script has parked out of sight. A director that hides an actor by moving it far away (a caravan whose progress runs far negative before its window opens, a figure sent "off stage", an animal sent below the floor) puts that actor outside the room bounds for exactly the part of the cycle when it is hidden. Nothing is wrong until the clock reaches that part of the cycle. This is the same room-bounds rule as [the room bbox section](#room-bbox--global-bounding-box-of-all-actors), applied to positions a script computes rather than positions the level file authors.

**Fix:**
1. **Clamp every parked position** inside the room, with the margin the bbox rule gives, and hide the actor another way (visibility mailbox, scale, or a spot behind scenery inside the room). Never use "far away" to mean "hidden".
2. **Put the bounds in the reference model's self-test.** A level whose director is a pure function of the clock has a Python reference model (`timeline.py` in the clock villages). Its self-test should sample many random times across the whole cycle, including midnight, noon and the seconds around every event, and assert that **every** actor's position, parked ones included, lies strictly inside the room. [Cloudgate Gompa's](../wflevels/monastery_village/timeline.py) and [Yule Lads' Cove's](../wflevels/iceland_cuckoo_village/timeline.py) do; a new level copies the idea, not the numbers.
3. **Check it against the real engine**, not only the model: the zForth director and the model must agree on every position (see the clock-village HOWTO's VM comparison), so a clamp that exists in one and not the other is caught.

**How to recognise it:** the abort time repeats on every run at the same clock time or phase; moving the clock past it makes the crash go away; printing the actor positions around that time (debug bridge, or a model sample) shows one outside the room box.

Related: the clock-village HOWTO's [pitfalls](howto/cuckoo-clock-village.md#pitfalls-the-engine-does-not-explain).

---

## Spawning a new OAD class → `terminate called without an active exception`

**Status:** the disguise is gone: the debug-bridge listener thread is now detached, so the failed
`kind()` assert shows directly. The cause and fix below still apply.

**Symptom:** The instant a newly-added actor class is *constructed* (e.g. a
`Generator` throws a new collectible), the engine prints
`terminate called without an active exception` and dies — with **no** assertion
message and **no** `fell out of room` line (distinguishing it from the room-bbox
crash above). The last useful log line is often a benign render warning like
`RenderActor3DAnimates constructed with no animations!`.

**Cause (the message is a red herring):** it's actually a **failed assertion**
wearing a disguise. Every actor's `kind()` asserts
`GetMovementBlockPtr()->MovementClass == <Name>_KIND`. If the new class was added
to [`objects.mac`](../wfsource/source/oas/objects.mac) but its **generated files
were hand-patched instead of regenerated** (or its `.ht` is a renamed-stopgap from
another class), the constructed object's `MovementClass` isn't `<Name>_KIND` and the
assert fails. `assert` calls `exit()`; during `atexit` the still-joinable debug-bridge
listener thread (`gListenerThread`) destructs while joinable → `std::terminate`,
which is what actually prints. The real failure is hidden one frame earlier.

**Confirm it:** run under gdb (`gdb -batch -ex run -ex bt -ex quit --args engine/wf_game …`).
The backtrace shows `Gold::kind` / `<Name>::kind` → `_sys_assert(... MovementClass == <Name>_KIND ...)`
→ `Actor::BindAssets` → `Level::ConstructTemplateObject`. (Repro harness:
[`tests/repro_gold_spawn_crash.py`](../tests/repro_gold_spawn_crash.py).)

**Fix:** don't touch the assert. Regenerate the OAD class properly — see
[Creating a new OAD (actor) class](level-building.md#creating-a-new-oad-actor-class)
in the building guide. The class is half-generated: regenerate `objects.*` and
`<name>.ht` from the masters, and add the `COLTABLEENTRY` rows (without them the
object also collides with nothing).

---

## Platform geometry must cover maximum ball overshoot distance

**Symptom:** Ball rolls down a ramp, transitions to a floor at the bottom, then flies off the far end of the floor into the void.

**Cause:** WF's game loop runs at a variable frame rate; when the machine is slow (dt capped at 0.2 s by `display.cc`), each physics step moves the ball further. A 45° ramp 8 m long gives the ball ~7.7 m/s horizontal velocity at the bottom. With a 0.2 s step, the ball travels 1.5 m per frame — it crosses a 7-unit floor extension in just five frames.

**Fix:** The landing zone after a ramp must be long enough to catch the ball at its maximum speed. For a 45° slope of length *L* metres, ball exit velocity is `sqrt(2 × g × sin(45°) × L) ≈ sqrt(13.8 × L)` m/s. At dt=0.2 s the ball moves `vel × 0.2` per frame; ensure the floor extends at least `vel × 1.0` m (five frames' worth) past the ramp base, plus gameplay space.

**Rule of thumb for marble-madness style ramps:** make the receiving floor at least 15–20 WF units deep before the next drop or wall.

---

## Mesh asset names are capped at 31 bytes — `assets.cc:278` `stringIter->BytesLeft() < 32`

**Symptom:** the level builds cleanly but `wf_game -L` asserts immediately while reading the
asset map:

```
|stringIter->BytesLeft() < 32                                                 |
|in file ".../wfsource/source/asset/assets.cc" on line 278
```

**Cause:** `AssetManager::ReadAssetMap` copies every `ASMP` name into a fixed 32-byte
`_assetStringMap[]._name`, so a mesh file name (the `Mesh Name` / exported `.iff` basename)
longer than 31 bytes aborts. The wf_blender exporter names the mesh after the Blender object
(`obj.name.lower() + '.iff'`), so any object named like
`640-midea-24k-master-outdoor-A-closet-wall` (43 chars) trips it.

**Fix:** keep the actor `NAME` (which has no such limit) and set a short mesh file name via
`obj['wf_original_mesh_name'] = '<slug>.iff'` (≤ 30 chars). `wflevels/condo_639_640/blender_create_condo.py`
`sanitize()` cuts long slugs to 21 chars + a 4-hex CRC of the full name so they stay unique.

---

## `Probably have a polygon which is too small` — sub-threshold triangles abort the level

**Symptom:** `wf_game -L` prints the Jolt vertex dump for one mesh, then

```
AssertMsg:Probably have a polygon which is too small, length = 1.777941361e-05
|length.Abs() > Scalar(0,4)                        math/vector3.hpi:243
```

**Cause:** face normals are computed at load as `(v1−v0)×(v2−v0)` and normalised in 1.15.16
fixed point; `Vector3::Normalize` asserts the cross-product length is > `Scalar(0,4)` ≈ 6.1e-5.
That is **twice the triangle's area**, so any triangle under ~3e-5 m² aborts. Bevelled Blender
curves (pipes, service runs) produce exactly those at sharp polyline corners; boolean cut-outs
can too.

**Fix:** clean every exported mesh in the authoring script — triangulate, drop faces with
`face.calc_area() < 8e-5`, remove the orphaned verts (bmesh; see `clean_mesh()` in
`blender_create_condo.py`). The log's last `jolt: mesh v… local=(…)` lines tell you which mesh.

When small triangles are necessary for a smooth, detailed object, consider **scaling the
whole level up** instead of discarding visible geometry. Triangle area grows with the
square of the scale factor, so a 2× scale makes each nondegenerate triangle 4× the area.
Scale actor positions and mesh geometry together, as well as camera positions and clip
distances, room bounds and any scripted distances or speeds; then rebuild and measure the
exported triangles and run the level on the PC. Scaling does not repair zero-area faces or
bad topology, which still need cleaning. Check the engine's coordinate and memory limits
and verify that the resulting camera framing and movement remain correct.

---

## Named "room" locators — use `target`, never a mesh-less `statplat`

**Symptom:** you want invisible, named actors marking areas (rooms of a building, zones) that
the player can walk through, and a `statplat` with `Model Type='None'` blocks the player with an
invisible box.

**Cause:** `StatPlat`'s constructor creates a Jolt **box** body from its BOX3 as a placeholder
(`actor.cc`), and `BindAssets` only swaps it for a trimesh when `Model Type == Mesh` — with
`None` the solid box stays for the life of the level.

**Fix:** copy the scaffold's `target` actor: `Mobility=Anchored`, `MovementClass 3`,
`Model Type='None'`, no Jolt body at all. Give it the area's bbox with
`obj['wf_original_bbox'] = (-hx,-hy,-hz, hx,hy,hz)` + `obj['wf_had_authored_bbox'] = True`
so the BOX3 is still emitted for a mesh-less object. Its centre must sit inside the WF room
bbox like any other actor. (`ActBox` is the upgrade when the area should also *fire* something.)

---

## Headless Blender exits 0 after a Python exception — pass `--python-exit-code 1`

`blender --background --python script.py` returns **0** even when the script raised, so a
`set -e` pipeline (or a Taskfile task) happily proceeds to `build_level_binary.sh` with a stale
`.lev`. Always run authoring scripts as
`blender --background --python-exit-code 1 --python script.py`, and have the task
`test -s <level>.lev` afterwards.

---

## Multiple face colors in one mesh — per-face materialIndex

A single mesh IFF supports multiple materials.  The `MATL` chunk stores an **array** of `_MaterialOnDisk` structs (one per material), and each face record has a `materialIndex` field (int16) that selects which material applies to that face:

```
_TriFaceOnDisk  (8 bytes)
  int16  v1Index
  int16  v2Index
  int16  v3Index
  int16  materialIndex   ← index into the MATL array
```

The renderer batches consecutive faces that share the same materialIndex, then switches when the index changes.  Faces are sorted by materialIndex at load time so all faces for a given material are contiguous.

**To use multiple colors in one mesh:** emit a MATL chunk with N `_MaterialOnDisk` entries, then set each face's `materialIndex` to the appropriate entry (0-based).  The Blender exporter writes materialIndex from Blender's face material slot index — assign different materials to different face selections in Edit Mode and the exporter handles the rest.

**Still need separate actors for:** geometry that must be independently visibility-culled, independently positioned/animated, or that references different OAD schemas.

---

## IFF mesh face record format

When editing mesh IFF binaries by hand, the `FACE` chunk stores **8 bytes per face**:

| offset | type    | meaning        |
|--------|---------|----------------|
| 0      | uint16  | vertex index 0 |
| 2      | uint16  | vertex index 1 |
| 4      | uint16  | vertex index 2 |
| 6      | int16   | materialIndex (0-based index into MATL array) |

Face count = `FACE chunk size / 8`. (Not 6 — a common off-by-one when assuming packed uint16 triples.)

---

## Non-mesh actors need Mobility + MovementClass or engine crashes

**Symptom:** Engine assertion `Actor #N has invalid renderActor` immediately after level load.

**Cause:** Every actor whose OAD inherits from `MovingObject` / `PhysicalObject` requires both `Mobility` and `MovementClass` fields. If these are absent, the engine cannot construct the physics body, and the `renderActor` pointer stays null.

This affects actors created programmatically (e.g., via MCP Python scripts) where only explicitly set properties are exported. Actors edited through the Blender OAD panel automatically populate all OAD defaults, so this bites only scripted creation.

**Fix:** Set `Mobility` and `MovementClass` explicitly for every non-geometry actor. Correct values from `mm_practice_blender.lev`:

| OAD class  | Mobility  | MovementClass | Model Type |
|------------|-----------|---------------|------------|
| `director` | Anchored  | 20            | None       |
| `camera`   | Camera    | 13            | Box        |
| `light`    | Anchored  | 23            | None       |
| `levelobj` | Anchored  | 15            | Box        |
| `matte`    | Anchored  | 11            | Box        |
| `camshot`  | Anchored  | 16            | Box        |
| `actboxor` | Anchored  | 17            | None       |
| `target`   | Anchored  | 3             | Box        |
| `player`   | Physics   | 22            | Mesh       |
| `statplat` | Anchored  | (auto)        | Mesh       |
| `enemy`    | Path      | 6             | Box        |
| `missile`  | Physics   | 8             | Box        |
| `tool`     | Anchored  | 19            | None       |
| `room`     | (not set) | (not set)     | (not set)  |

`room` is a container, not a `PhysicalObject`, and needs none of these.

---

## Bool/enum OAD I32 fields require string labels, not integers

**Symptom:** Boolean OAD field (e.g. `Script Controls Input`) exported as `DATA 0l` even though the Python script set it to `1`. Actor ignores the flag — Player joystick does nothing, or engine asserts "tried to set input ... but 'Script Controls Input' wasn't set".

**Cause:** The wf_blender exporter resolves I32 enum fields by looking up the `STR` value in the OAD's allowed-values list (`False|True`, `Absolute|Relative`, etc.). If the property is set as a Python integer (`obj['wf_Script Controls Input'] = 1`), the exported STR is `"1"`, which doesn't match any enum label, so DATA defaults to `0` (the first option, `False`).

**Fix:** Use the string label from the OAD comment, not a raw integer:

```python
# Wrong
obj['wf_Script Controls Input'] = 1
obj['wf_Moves Between Rooms']   = 1

# Correct
obj['wf_Script Controls Input'] = 'True'
obj['wf_Moves Between Rooms']   = 'True'
```

Applies to any I32 field with a `//ValueA|ValueB` OAD comment. Numeric I32 fields (mailbox indices, MovementClass, etc.) still use Python ints.

---

## Marble Madness: spikes or incorrect course shape from the legacy ROM decoder

**Symptom:** The old Blender converter produces tall spikes, an almost straight
track, or a course that differs substantially from the arcade layout.

**Cause (corrected 2026-09-22):** The table at `0x1DEC0` supplies object-spawn
rectangle lists and script pointers. The legacy decoder's `h_left`, `h_right`,
`h_center` and heading labels misidentify those fields. This affects the whole
course, not just records previously called “goal segments.”

**Fix:** Use the verified terrain sampler reconstruction described in the
[correction](investigations/2026-09-22-marble-madness-terrain-decoding-correction.md) and [Astra bundle guide](../wflevels/marble-madness-3d-astra.md).
The earlier advice to replace `h_center <= 5` records with flat platforms is
withdrawn: it hides one symptom without recovering the terrain. Changing scale,
winding or camera settings cannot repair the wrong source-data interpretation.

---

## Local lights and bloom

Hold the camera and stop animation. In **Lighting view** compare 1 (emission), 2 (filtered bloom), 3 (local light), then 0 (final). The [two-lamp study](howto/lighting.md) shows each control in isolation.

| Symptom | Check |
|---|---|
| A glowing wick leaves the floor dark | Look for a Point actor in the exported level. Check its power, distance, face orientation and **Receive local light** on the floor. A luminous material alone supplies no spill. |
| The floor brightens but the wick has no halo | In view 1 check the visible wick faces, `EMIS`, `ESTR`, instance scale and scene emission. If view 1 is bright and view 2 is dark, inspect bloom enable and intensity. |
| Glow seems detached from the hand | Inspect the exported **Light parent** and local offset. If the point has an owner, animate the owner. A bone parent cannot be exported. |
| Light crosses a wall or leaks through earth | Check range first. Only the primary source supports a box blocker. Inspect its world bounds and `POINT_SHADOW`. A mesh hiding the wick from the camera may still let the point illuminate the far side. |
| A lamp disappears when several turn on | Search the log for `Lighting capacity exceeded`. Resolve competing primary requests. Drive unused fixture powers to zero before choosing up to eight active fixtures. |
| A clock face washes out | Inspect view 3. Disable reception on the face and hands if they catch spill. If view 3 is dark, inspect scene bloom, exposure and halo radius. |
| The lamp is dark but the room still glows | Check the point separately from the emitting mesh. Restore each control in turn. Check other lamps and baked light too. |
| A light of type Lamp behaves like a sun | Check **Lamp reach**: 0 is a sun. Scene lighting, mirrors, mattes, reloaded custom shaders and Apple Metal also draw every Lamp as a sun. |
| A Lamp casts no shadow | Check **Lamp shadows** and that a **Blocker** stands for the part. Parts without one cast nothing. |
| A fifth Blocker does nothing, or a Debug build stops with `a room takes 4 shadow blockers` | Remove Blockers until the room has four. |
| The engine stops when a script moves a Lamp | The Lamp left every room, so it was removed, and the next write to it failed. Keep its path inside the room. |
| Lamps work on the desktop, and the engine stops on a TV or phone | A shader program may need more varying vectors than the device has. Compare the startup line `modern backend: N varying vectors` with `python3 tests/test_shader_varyings.py`. |

## A directional light lights nothing: every face at exactly the ambient term

**Symptom (2026‑11‑21).** The scene renders, and every face is the same flat tone: base colour times the
ambient value (0.50 for ambient 0.5), whatever its normal. Changing the sun's colour does nothing.

**Cause.** The light's direction is the vector `(cos B·cos C, cos B·sin C, −sin B)` from its Euler
`(0, B, C)`, and for the outward-wound geometry every level now has, a face is lit when its normal
**opposes** that vector. Following the older recipe (`B = −alt`) therefore aims the light away from every
face you can see. Measured with five settings and four faces of known normal: `B=+40 C=90` lit tops
(1.00) and camera-facing fronts (1.10); `B=−50 C=110` lit fronts (0.97) but not tops (0.50); `B=−50 C=−70`
lit neither (0.50, 0.50). The 2026‑09‑20 recipe predates the 2026‑10‑16 reversal of the engine's face-normal
hand; that is the likely cause and was not tested.

**Fix.** `B = +alt` and `C` = the bearing the light should travel toward: `C = 90°` lights faces a camera at
−y can see. See [Lighting](level-building.md#lighting--every-level-needs-directional-and-ambient). Verify
with a capture, not by reasoning: compare a face's rendered colour to its authored colour.

---

## A level-build knob (environment variable) has no effect

**Symptom.** You export `MY_KNOB=…` before `bash wflevels/<level>/build.sh` and the Blender script reads the
default. **Cause.** The build re-runs itself in the Blender container, and `scripts/level-build.sh` forwards only
`TANK_*`, `AQUARIUM_*`, `LIONFISH_*`, `BETTA_*`, `PLANTED_*`, `SHRIMP_*`, `ADVENT_*`, `LANTERN_*`, `DUTCH_*`,
`GOMPA_*` and `WF_ROTATION_TIMER`. **Fix.** Name the knob with one of
those prefixes (the spike used `TANK_SPIKE_SUN`), or set it inside the build script after the
`wf_level_build "$0" "$@"` line, where it already runs in the container. An experiment that sweeps a knob
this way produces identical output for every setting, which is the tell.

---

## Black screen — light orientation wrong

**Symptom:** Level loads and runs but the viewport is completely black. No geometry visible.

With exterior faces wound outward as in Blender, a horizontal sun at Euler
`(0, 0, 0)` sends light along +X. A roof facing +Z gets only the ambient
term. The renderer derives the light direction from Euler B and C. Rotating
around X (Euler A) leaves that direction unchanged.

For a camera on the −Y side of a model, this measured setup lights roofs and
front façades. Set an ambient light in the same room so shaded sides remain
visible.

```python
light_obj.rotation_euler = (0, math.radians(40), math.radians(90))
```

Compare a roof and a front wall of known colour in the engine. If the
background and both faces are still black, check the active camera, room
membership and visibility mailboxes before changing mesh winding. See the
[lighting measurements](#a-directional-light-lights-nothing-every-face-at-exactly-the-ambient-term)
and [face-normal convention](#mesh-face-normals--backface-culling).

---

## Actor renders pure black despite light — no ambient light authored

**Symptom:** A spherical (or other large-curvature) actor renders pure black on the side facing the camera, even though a directional Light actor is set up correctly and the terrain lights up fine. Especially obvious on the Moon level where the directional sun sits near the horizon (`SUN_ALT_DEG=2`); any sphere-like actor (an Earth globe, a planted flag base, a lunar lander dome) has at most a thin lit crescent and the rest disappears into the black sky.

**Cause:** WF's vertex shader (`wfsource/source/gfx/glpipeline/backend_modern.cc:124`) computes lighting as `lit = u_ambient + Σ u_light_color[i] * max(0, dot(N, u_light_dir[i]))`. There is **no implicit ambient term**: the `u_ambient` value comes from `Camera::SetAmbientColor`, which `wfsource/source/game/level.cc:1760` defaults to `Color::black`. With a grazing-angle directional light, the dot-product term is near-zero across most of any curved actor → the whole `lit` collapses to zero → the actor renders pure black, regardless of its material colour or texture.

**Fix:** Author an `Ambient`-type Light actor in addition to the Directional one. The Light actor's class supports `wf_lightType` enum values `Directional|Ambient`; the runtime path is `wfsource/source/game/light.hpi:67` (`AMBIENT_LIGHT` branch calls `camera.GetRenderCamera().SetAmbientColor(_color)`).

Pattern (Blender/MCP — duplicate the existing directional light, retype it):

```python
# Existing directional light setup ...
light['wf_lightType']  = 'Directional'
light['wf_lightRed']   = 1.0
light['wf_lightGreen'] = 1.0
light['wf_lightBlue']  = 1.0

# Second light: ambient — without it, anything not directly facing the sun
# renders pure black.
ambient = light.copy()
ambient.data = light.data.copy() if light.data else None
scene.collection.objects.link(ambient)
ambient.name = 'AmbientLight'
ambient.location = (0.0, 0.0, 50.0)         # any spot inside the room
ambient['wf_lightType']  = 'Ambient'
ambient['wf_lightRed']   = 0.4
ambient['wf_lightGreen'] = 0.42
ambient['wf_lightBlue']  = 0.5
```

**Tuning rule of thumb:** ~0.4 RGB ambient gives readable shaded faces without blowing out the dramatic terrain-shadow contrast that's a moon-scene's whole point. 1.0 over-exposes; below ~0.25 is too dim to help. A slight blue tint (B > R,G) reads as Earthshine on a lunar surface.

**Don't confuse with:** the *directional* light's color RGB. That's the lit-side intensity, not the shadow fill. Both can coexist (and almost always should).

Discovered while building the moon Earth/Sun pass — see [`docs/investigations/2026-06-01-moon-sky-earth-sun-stars.md`](investigations/2026-06-01-moon-sky-earth-sun-stars.md).

---

## The sky: wrong order, flat colour, or over the world {#sky-mattes}

How skies work is in [Backgrounds](level-building.md#backgrounds--the-matte). The symptoms:

| Symptom | Cause | Fix |
|---|---|---|
| The background is black | No Color matte, or its `Matte Type` is `None` | [Configure one](#black-screen--matte-actor-not-configured). Engines before 2026‑12‑16 ignored `Background Color` and always cleared to black |
| "Export refused: a level holds at most one Color matte" | Two Color mattes | Keep one. A second background that comes and goes is a Mesh matte |
| "Export refused: a Mesh matte draws its mesh round the camera, but these have no faces" | Matte Type Mesh on an empty | Put the mesh on the matte object itself |
| One sky layer hides another | The wrong `Distance` order: the farthest draws first, so an opaque layer must have the largest | Give the opaque night layer the largest Distance |
| The sky draws over the world | The dome is an ordinary mesh actor, sorted with the world's translucent faces | Make it a Mesh matte |
| The frame rate falls at dawn and dusk only | Part-transparent sky domes that are ordinary meshes: each triangle is sorted and sent every frame | Make them Mesh mattes and show only the layers the moment needs. Gompa at Dusk on cast1: 11 to 27 fps |
| The sky moves past as the camera travels, or the camera leaves it | Same: an ordinary mesh stands still in the world | Make it a Mesh matte, built round its own origin |
| The sky is tinted like the fog | The dome's radius is beyond the fog's start distance | Use a smaller radius: it changes nothing else |
| A tiny sky texture shows one flat colour, dark or at half brightness | Its u or v reaches 0 or 1, so the filter blends in the texture next to it in the atlas | Keep inside: at least 3 pixels across, n + 2 down for n colours, every u and v under 1 |
| A fading object costs uploads every frame | It is translucent and not a matte, so its triangles are sorted and sent each frame | A background fades for free as a Mesh matte. For anything else, keep it opaque except while it fades |

---

## Black screen — Matte actor not configured

**Symptom:** Level loads, geometry is present, but background is black and no background colour is visible.

**Cause:** The Matte actor requires explicit `Matte Type`, `Background Color`, and `Visibility Mailbox` OAD fields. With only `Mobility`/`MovementClass`/`Model Type` set, the matte renders nothing. (Until 2026‑12‑16 the engine ignored `Background Color` and cleared to black even with all of them set.)

**Fix:**

```python
make_empty('Matte', ROOM_POS, 'matte',
    props={
        'Mobility':           'Anchored',
        'MovementClass':      11,
        'Model Type':         'None',   # NOT 'Box' — see "debug box gotcha" below
        'Matte Type':         'Color',
        'Background Color':   0,
        'Visibility Mailbox': 1,
    })
```

> **Note:** Earlier guidance here suggested `Model Type='Box'`. That causes a
> random-coloured debug cube to render at the matte's world position, on top
> of the real geometry. Always use `'None'` for a Color matte (and any other
> infrastructure actor with no real mesh). See "Infrastructure actors render
> as random-coloured debug cubes" below.

---

## Infrastructure actors render as random-coloured debug cubes (Model Type=Box)

**Symptom:** A small, oddly-coloured cube (often magenta, lime, olive, or grey) appears in front of real geometry. Sometimes appears to "obscure" a cube, an apex, or a target.

**Cause:** `wfsource/source/game/actor.cc:422` (`MODEL_TYPE_BOX` branch in
`Actor::BindAssets`) instantiates `RenderActor3DBox(memory, min, max)` for any actor with `Model Type=Box`.  That class calls `MakeBoxMaterialList(memory, 6)`, so the actor draws as a cube in one flat colour taken from a fixed colour sequence. This is debug visualisation that was never gated off.

The OAS schemas for several "abstract" actor types (camera, levelobj, matte, camshot, target, etc.) default `Model Type` to `Box`. Any such actor inside the camera frustum will render as one of these random debug cubes.

In the Q✱bert MVP, the matte at `(0, 0, 6)` was inside the frustum and drew a magenta hex on top of the apex cube; four other Box actors (Camera, Level, cs_pyramid, cs_death) rendered offscreen but still occupied poly slots in the renderer.

**Fix:** Override `Model Type` to `'None'` on every infrastructure actor that has no real mesh:

```python
for obj in (levelobj, matte, camera, camshot, cs_death,
            target01, target02, director):
    obj['wf_Model Type'] = 'None'
```

The `player` and any `statplat`-mesh children should keep `Model Type='Mesh'` (they actually point at a `.iff`).

The proper long-term fix is to gate `RenderActor3DBox`'s coloured-box rendering behind a `SHOW_ABSTRACT_ACTORS_AS_BOXES` debug flag — but that is an engine change, out of scope for content-only level work.

---

## wf_blender exporter writes two `Mesh Name` fields per actor — the first wins

**Symptom:** Mesh actor that has both real Blender mesh data and a `wf_Mesh Name` property override (pointing at a hand-authored `.iff`) renders with the *Blender* mesh's material — not the override file's material. In the Q✱bert MVP this caused all 84 cubes to render white instead of their intended palette colours, even though `cube_state{0,1,2}.iff` had the right `MATL` chunks on disk.

**Cause:** `wftools/wf_blender/export_level.py:1459` writes a `Mesh Name` line **before** iterating the OAS schema fields, exporting the Blender geometry to `<obj_name>.iff` (overwriting any same-named file in the level dir!). The schema iteration then emits a *second* `Mesh Name` line from the `wf_Mesh Name` override. The engine's lev parser uses the first occurrence; the override is silently ignored.

**Fix (until the exporter is fixed upstream):** After `bpy.ops.wf.export_level`, overwrite the auto-generated per-actor `.iff` with the intended hand-authored content. Example from `wflevels/qbert_practice/blender_create_qbert.py`:

```python
import shutil
bpy.ops.wf.export_level(filepath=OUT_LEV)

for row in range(NUM_ROWS):
    for col in range(row + 1):
        N = cube_index(row, col)
        for state_idx in range(3):
            src = os.path.join(SCRIPT_DIR, f'cube_state{state_idx}.iff')
            dst = os.path.join(SCRIPT_DIR, f'cube_{N:02d}_s{state_idx}.iff')
            shutil.copyfile(src, dst)
```

Alternative: use Empty Blender objects (no `obj.data.polygons`). Untested, but the exporter's `has_mesh` guard should skip the Blender-mesh emit path entirely. Verify by checking the exported `.lev` for duplicate `{ 'NAME' "Mesh Name" }` entries — a properly-routed Empty actor should have exactly one.

If the exporter is later fixed (e.g. by skipping the Blender mesh emit when `wf_Mesh Name` is non-empty), the post-export `shutil.copyfile` workaround becomes redundant and should be removed.

---

## Texture assertion: `width < map.GetXSize()+1` (width = 320)

**Status: fixed.** `pal_x_page` in `wftools/textile-rs/src/config.rs` is now 256. The entry records the original failure.

**Symptom:** Engine crashes immediately at startup with assertion failure:

```
AssertMsg:width = 320, map.GetXSize()+1 = 257
|(ptrdiff_t)(width) < (ptrdiff_t)(map.GetXSize()+1)
|in file "wfsource/source/gfx/texture.cc" on line 74
```

**Cause:** `textile-rs` generates `pal0.tga` / `palPerm.tga` palette atlas files at 320 pixels wide by default (`pal_x_page = 320` in `config.rs`). On the PC/Linux build, the engine allocates palette PixelMaps at `VRAMPaletteWidth = 256` (see `vmem.hp`). Loading a 320-wide TGA into a 256-wide PixelMap asserts.

**Fix:** Change `pal_x_page` in `wftools/textile-rs/src/config.rs` from `320` to `256` and rebuild textile-rs:

```diff
-            pal_x_page:           320,
+            pal_x_page:           256,
```

This matches the engine's `VRAMPaletteWidth` on the PC path. The PSX path uses 320 (the value in `VIDEO_MEMORY_IN_ONE_PIXELMAP` branch of `vmem.hp`); set accordingly when targeting PSX.

---

## Textured asset looks correct in Blender but colors change in World Foundry

**Symptom:** a textured model previews correctly in Blender, but after export and
cook the pine turns brown or roof tiles pick up a blue tile. The geometry is
present and the texture page loads.

**Check the atlas V convention first.** In the reef and
[Cuckoo Village asset test](../wflevels/cuckoo_village_assets/README.md), UV
`v` is expressed from the **top** of the source atlas for the World Foundry
pipeline. Blender's image preview uses the opposite vertical direction. In the
village test, assigning bottom-origin UVs made the Blender render look right but
the engine sampled the opposite atlas row. The fix was top-origin UVs for
export, with a V-flip in the Blender image node's preview mapping. The actual
engine capture then showed a green pine and red roofs. This observation is for
this exporter/textile path; validate other importers separately.

Inspect the source TGA and generated `Room0.tga`, the texture name in the mesh,
the `UVMap` and the cooked level in the engine. Use distinct diagnostic colors
in the top and bottom atlas rows; a Blender screenshot alone cannot validate
runtime remapping. A missing texture, incorrect material flags, absent room
atlas or lighting can also change the result; see the neighboring texture
entries before attributing every color error to V orientation.

For independently switchable windows, the same asset test places a dark pane
in the wall mesh and a separate warm pane just in front. The warm-pane actors
use global visibility mailbox 200. The desktop bridge test writes 0 and 1,
captures both states, and compares the scene pixels. This proves an on/off
switch, not a smooth fade or automatic time-of-day control. Keep the panes'
transforms in step with each house instance.

---

## Texture assertion: `width < map.GetXSize()+1` (width = 1024) — texture bigger than the transient VRAM slot

Same assert as the `width = 320` palette case above, but here the number is your
**texture's own dimension** and the fix is a runtime switch, not a textile rebuild.

**Status:** applies only to levels cooked before 2026‑12‑04. Later cooks record their page sizes
(`VRPG`) and the engine sizes the slots from them; the `--vram-*` switches are then upper limits (see
[level building](level-building.md#textured-blender-assets-atlas-and-runtime-checks)).

**Symptom:** A level with a **high-resolution texture** (e.g. a 1024² terrain
composite) black-screens or aborts at load:

```
LoadTexture: 1024x1024 texture does not fit its 256x256 VRAM slot; launch with larger --vram-slot-width/height or --vram-perm-width/height
```

(`AssertMsg:` in front with assertions on; `Fatal Error:` and exit 1 in Release. Before
2026‑10‑16 a Release build had no check here: it wrote the texture past the slot buffer
and aborted at exit with `free(): invalid pointer`. See [BUGS.md](BUGS.md).)

**Cause:** `LoadTexture` (`texture.cc`) checks the TGA width against its
destination PixelMap — the **transient texture slot** in VRAM
(`VideoMemory::GetSlotTexturePixelMap`, `assslot.cc:113`). Without `VRPG` that slot is
**256×256** (`VideoMemory::VRAMTransientWidth/Height`, `vmem.cc:43-44`); the
total VRAM box defaults to **8192×8192** (`Display::VRAMWidth/Height`,
`display.cc:34-35`). Any texture larger than the slot overflows it, so a 1024²
texture in such a level needs a bigger slot. **This is platform-independent**
— it bites native and web identically; it is not a renderer/WebGL issue.

**Fix (runtime, per-level):** pass the VRAM-override switches sized for your
texture. For a 1024² texture (the moon Site 01 NAC terrain):

```bash
wf_game --vram-width=4096 --vram-height=2048 \
        --vram-slot-width=1024 --vram-slot-height=1024 \
        -L/abs/path/to/<name>-standalone.iff
```

`task run-moon` is the canonical recipe. On the **web** build the shell carries a
per-level arg map (`web/shell.html` → `LEVEL_ARGS`) that supplies these
automatically for `moon_site01`; add an entry there for any other high-res level.
Full switch list: [command-line-switches.md](command-line-switches.md); design
rationale: [plans/2026-05-30-runtime-vram-cli-overrides.md](plans/2026-05-30-runtime-vram-cli-overrides.md)
(moon also needs the int16-UV widening, [plans/2026-05-30-uv-int16-widening.md](plans/2026-05-30-uv-int16-widening.md)).

**Rule of thumb:** rebuild an old level so that it carries its page sizes; otherwise keep its
textures ≤ 256² or ship the matching `--vram-slot-*` overrides with it.

---

## Camera exits room → level crashes or stutters

**Symptom:** At runtime: `Room::UpdateRoomContents: object N kind=13 ... fell out of room 0`. Camera actor exits the room bounds and the engine crashes or forces level done.

**Cause:** The BungeeCam entity's world position at runtime is `CamShot_position_offset + player_world_pos`. If the CamShot Z offset is large and the player spawns near the room ceiling, the camera ends up above `room_max_Z` and falls outside the room bbox.

**Fix:** When setting `ROOM_LOCAL_BBOX`, add enough headroom to accommodate the camera at its maximum expected Z:

```
camera_max_Z = player_spawn_Z + camshot_Z_offset
room_max_Z   = ROOM_POS.Z + ROOM_LOCAL_BBOX[5]   # must be > camera_max_Z
```

For example, if spawn is at Z=7 and camshot offset is Z=5, camera can reach Z=12. Set `ROOM_LOCAL_BBOX[5]` so that `ROOM_POS.Z + ROOM_LOCAL_BBOX[5] > 12` with margin.

---

## Why does a true zForth comparison read back as −1? {#zforth-flags}

A test such as `assert cell(814) == 1` can fail even when the correct branch ran.
The [zForth flag definitions](../engine/vendor/zforth-41db72d1/src/zforth/zforth.h)
use zero for false and all integer bits set (−1) for true. A branch accepts any
nonzero flag. A checkbox can supply 1, so do not assume every producer returns
the same numeric representation.

| Intent | Use |
|---|---|
| Check truth in a VM test | `assert cell(814) != 0` for true and `assert cell(814) == 0` for false |
| Take a branch | Pass the flag directly to `if` |
| Produce a numeric weight, count or a mailbox specified as 0 or 1 | Normalize with `if 1 else 0 then` and test the exact result |
| Combine bit masks | Use `&` and `\|` only with intentional bit patterns. Two different nonzero bits can have a zero intersection. |

```forth
: above-horizon? ( elevation -- flag ) 0 > ;
: above-horizon-weight ( elevation -- weight ) above-horizon? if 1 else 0 then ;
```

Multiplying a positive intensity by a raw true comparison reverses its sign.
The [Shackleton VM test](../tests/test_shackleton_shift.py) checks the
ephemeris coverage flag by truth and the individual settings by exact value.

## zForth: `and`/`or` silently broken — use `&` and `|`

zForth's primitive word for bitwise AND is `&`, not `and`; for bitwise OR it is
`|`, not `or`.  Writing `and` or `or` in a zForth script compiles without a
lexer warning but fails at runtime with:

```
zforth compile error 7 (defs): : myword ... and ...
```

Error code 7 = `ZF_ABORT_NOT_A_WORD`.  The entire word definition is silently
discarded — every tick it does nothing.  If the word is `cam-remap` the
`INDEXOF_INPUT` mailbox stays at 0 and the marble is uncontrollable.

**Fix:** replace `and` → `&` and `or` → `|` throughout.

```forth
\ WRONG — compiles but silently fails at runtime
over 2048 and if 10240 or then

\ CORRECT
over 2048 & if 10240 | then
```

Other bitwise primitives: `^` (XOR), `<<` (shift left), `>>` (shift right).

Two more zForth renames fall in the same trap: **`<0` is `0<`**, and **`%` is `mod`** (integer
remainder). `mod` is now also aliased, so either works — but never spell mod as `over over / * -`:
cells are float, so `/` doesn't truncate and that "workaround" silently returns garbage.

Logical / CORE helpers defined in the WF bootstrap (expanded 2026-06-02): `not` (= `0=`),
`0= 0< 0> 0<>`, `< > <= >= <>`, `negate abs min max`, `?dup nip tuck -rot 2dup 2drop 2swap`,
`+!`, and `mod`. New scripts should use these directly instead of inlining `over over` / `swap drop`
/ `0 =`. Full vocabulary: [`docs/level-building.md` § Scripting System](level-building.md#scripting-system).

---

## Checklist: new actor not showing up

1. Is the actor's centre inside a room bbox?
2. Is `Model Type` set to `Mesh` (or `Box`), not `None`?
3. Is `Visibility Mailbox` = 1 (always visible) or a live mailbox that is currently true?
4. Is the camera actually pointing toward the actor? Check Target/TrackObject positions.
5. Is the mesh file (`sphere.iff`, etc.) present in the level's asset list and built into the `.iff`?
6. Does the mesh material use `FLAT_SHADED` (flags=0) or does it reference a texture in the level atlas?

---

## zForth scripts: `\n`, `\` comments, ASCII, dictionary size

Authoring `wf_Script` content from a Blender create-script (`blender_create_*.py`)
hits four traps that all silently break script execution. Fix all four together
when bringing up a new actor with non-trivial Forth.

**1. Use real `\n` newlines in Python strings, not `"\\n"` text.**
The wf_blender exporter (`export_level.py:1906`) escapes literal `\` to `\\` when
writing the .lev STR field. Python `"\n"` (1 char) round-trips to a real newline
at runtime. Python `"\\n"` (2 chars) round-trips to `\n` (backslash + n), which
zForth treats as an unknown word, so the script fails to compile.

**2. Comments: `\` to end of line, or `( ... )`.**
zForth has had a `\` line-comment primitive since 2026‑09‑25 (`PRIM_LINE_COMMENT`); before that only
the leading `\ wf` sigil line was skipped. The `\` must be a word on its own, followed by a space.

**3. Stay within ASCII inside script bodies.**
The tokenizer chokes on multi-byte UTF-8 (`→`, `—`, smart quotes, em-dashes).
Use plain `->`, `--`, `'`, `"`.

**4. `ZF_DICT_SIZE` is fixed and append-only.**
Every `: word ... ;` definition consumes dictionary slots; same word in two
actors compiles twice. If you see `zforth compile error 2` (`ZF_ABORT_OUTSIDE_MEM`)
at compile time, the dict is full. Remediation: bump `ZF_DICT_SIZE` in
`engine/stubs/zfconf.h` and rebuild the engine. Raised 2026‑05‑03 from
16 KB to 64 KB to fit the Q✱bert MVP director + player scripts; it is now 128 KB.

**Diagnosing all of the above:** watch engine stderr after each level boot for
`zforth compile error N` lines. Engine continues running with broken/missing
script handlers, so visual symptoms are misleading (e.g. "only one cube visible"
looks like a vis_mb misconfig but is actually rule 1).

**5. `if/else/then` only works inside a colon definition (compile mode).**
The script handler (`engine/stubs/scripting_zforth.cc` `RunScript`) splits the
Script field at the **last `;`**:
- Code **before** the last `;` is the "defs" section, eval'd directly in
  interpret mode.
- Code **after** the last `;` is wrapped in an auto-generated
  `: _wfsN ... ;` word that runs in compile mode.

zForth's `if/else/fi/then` are immediate words that emit jump targets — they
require compile mode. So this works:

```forth
\ wf
: stick INDEXOF_HARDWARE_JOYSTICK1_RAW read-mailbox ;
stick 0x0800 & if 1 411 write-mailbox then    \ <-- after the last `;`, OK
```

But this fails with `zforth compile error 7 (defs)`:

```forth
\ wf
416 read-mailbox 0 = if 1 414 write-mailbox then   \ <-- BEFORE the first `:`, FAILS
: stick INDEXOF_HARDWARE_JOYSTICK1_RAW read-mailbox ;
```

The error message is misleading — error 7 is `NOT_A_WORD`, but the actual
problem is `if` running in interpret mode where it doesn't know how to emit
its jump patch. Workaround: move the `if/else/then` lines *after* the last
`;`, or wrap them in their own `: name ... ;` definition.

## zForth standard-Forth gaps

The WF bootstrap is deliberately small. Since 2026‑06‑02 it defines `2dup`, `2drop`, `2swap`, `nip`,
`tuck`, `?dup`, `abs`, `negate`, `min`, `max`, `+!` and `mod` (the list is `kCoreBootstrap` in
[`scripting_zforth.cc`](../engine/stubs/scripting_zforth.cc)); older scripts inline the equivalents.
`inc` and `dec` are not defined: use `1+` and `1-`.

## Actor not rendering — "falls outside every room bbox" warning

**Symptom:** An actor is present in your `.blend` and exported to `.lev` but
invisible at runtime. The levcomp-rs build output contains a line like:

```
levcomp-rs: WARNING: actor "curse_bubble" world-center (0.00,0.00,-30.00)
falls outside every room bbox — it will not render in-game.
Expand the room actor in Blender to contain this actor.
```

**Cause:** levcomp-rs places each actor into the first room whose bounding box
contains the actor's world-space center point. If no room bbox covers that
center, the actor is omitted from all room render-entry lists. The engine never
constructs the actor's renderer, so it is completely invisible.

**Fix:** In Blender, select the room actor and enlarge its bounding box
(the room object's mesh, or its `wf_original_bbox`) until it encompasses the offending
actor's world-space position. Re-export and rebuild.

**Common cases:**
- Actor parked far off-screen at a "hidden" Z (e.g. Z = −30) while the
  room bbox only covers the visible play field.
- Actor added to the scene after the room bbox was last authored and the bbox
  was never updated to include it.

---

## Runtime actor indices do NOT match the .lev OBJECT ordering

**Symptom:** A Forth script uses `write-actor-mailbox` (or similar per-actor
write) with an actor index counted by hand from the `.lev` file's OBJECT
entries. The writes land on the wrong actor — usually one or two slots later
than expected — and the targeted actor visibly doesn't update (no position
change, no per-actor mailbox effect).

**Cause:** The engine's runtime actor list includes implicit actors at low
indices that are not OBJECT entries in the `.lev` (Level metadata actors,
Director, camera-internal actors, etc.). Indices in the `.lev` text are not the
indices the engine assigns. Off-by-one or off-by-two errors are common when
you count `.lev` OBJECTs in your head.

For example, SMB W1-1 currently yields this runtime ordering for the `?`-block
cluster — the first `?` block is at idx 12, not 8 or 9 (where it sits in the
`.lev`):

```
actor idx=12 mesh=qblock_00.iff
actor idx=13 mesh=qblock_00_used.iff
actor idx=14 mesh=qblock_00_coin.iff
actor idx=15 mesh=qblock_01.iff
```

**Fix:** *Always* read the index from `engine/wf_game --debug-print-actors`
output after a rebuild. The engine prints one `actor idx=N mesh=... pos=...`
line per actor at construction time, before the main loop. Grep for the mesh
filename — that's the canonical mapping.

**Don't:** trust an LLM/code agent's enumeration of OBJECT entries from the
`.lev` file. The agent will likely miscount and confidently report a wrong
index. (`feedback_check_class_names_before_comparing` covers the broader
"don't speculate, verify" principle.)

**Workflow if your hardcoded index might be stale:**

```bash
# After any level rebuild that adds/removes/reorders actors:
cd wfsource/source/game
LD_LIBRARY_PATH=../../../engine/libs DISPLAY=:0 \
  timeout 5 ../../../engine/wf_game \
    -L../../../wflevels/<level>-standalone.iff \
    --debug-print-actors --debug-port 7780 --debug-bind 127.0.0.1 \
    > /tmp/actorlist.log 2>&1
grep "actor idx=" /tmp/actorlist.log
```

Then update any `<index> write-actor-mailbox` literal in the Blender script.

**Qualification (2026‑11‑21).** For a level built by the Blender exporter from a script that names every
actor, the index is the actor's position among the exported objects that carry a schema, counting
from 1 (the order the script created them in). Minute Machine's director and the Tide Harbour spike
use exactly that (`actor-map.json`), and it held: the real engine agreed with the reference model on
all 75 Minute Machine actors to 0.015 mm (`scripts/check-minute-machine.py --compare`), and the spike's
bar 18 moved when its mapped index was written. The warning above stands for counting by hand from a
`.lev`, for imported levels, and for anything that spawns. When you build the map from the script, prove
it the same way: write one mailbox and watch that actor, or read `--debug-print-actors`.

## Spawned actor despawns instantly if it uses `startupData->currentTime` for TTL

**Symptom:** A generator fires and the spawned object appears for a single
frame (or is invisible entirely), then vanishes — even though the actor's TTL
(e.g. `kGoldTTL`, 5 s) should keep it alive for seconds. The object IS
being constructed (you may see a brief flash), but its `update()` calls
`SetPendingRemove` on the very first tick.

**Cause:** `SObjectStartupData::currentTime` is a **value-copy** of the level
clock taken at level-load time (`level.cc:390`):

```cpp
startupData.currentTime = LevelClock();   // frozen at t≈0
```

`Clock::Current()` returns `_nWallClock` — a stored `Scalar`, not a live
reference. An actor constructor that initialises a despawn timer as:

```cpp
_despawnTime = startupData->currentTime.Current() + Scalar(kGoldTTL)
```

…produces `_despawnTime ≈ 0 + 3 = 3 s` regardless of when the spawn occurs.
Any coin spawned after t > 3 s into the session satisfies
`LevelClock().Current() >= _despawnTime` on the very first `update()` call.

**Engine fix (2026-05-22):** `SafelyConstructTemplateObject` in `level.cc`
now stamps the current clock onto `startupData` immediately before calling
the actor constructor:

```cpp
startupData->currentTime = theLevel->LevelClock();   // actual spawn time
Actor* retVal = ConstructTemplateObject( ... );
```

All spawnable actors constructed via `Generator` now receive the correct
spawn-time clock. Actor constructors that store
`startupData->currentTime.Current()` for expiry timers work correctly
without change.

**If you bypass the engine fix** (e.g. constructing actors through a
different path), use `theLevel->LevelClock().Current()` directly in the
actor constructor instead of `startupData->currentTime.Current()`.

---

## Generator + Template Object spawn position must clear collidable objects by ≥ template half-size

**Symptom:** `Generator` actor activation mailbox fires, FIRING prints, but no
instance appears in the world. With debug fprintf around
`Level::ConstructTemplateObject`, you see:

```
Generato::FIRING objectToGenerate=12 _idxActor=15
Generato: calling ConstructTemplateObject(idx=12, pos=(11.88,-0.12,7.77), vel=(0,0,8))
Generato: ConstructTemplateObject returned NULL (collision blocked or out of mem)
```

**Cause:** `SafelyConstructTemplateObject` (`level.cc:2357`) runs a collision
check at the *spawn position* before instantiating. If the template's
collision box (`coarse.minX..maxZ` from the OAD) overlaps *any* collidable
object in the room at that position, spawn is rejected. If the template has
no Poof fallback (`commonData->Poof == -1`), NULL is returned and the
generator silently swallows the failure (no assert, no log without
instrumentation).

**Specific gotcha — generator anchor vs. spawn position:** the generator
spawns at `_physicalAttributes.GetColSpace().GetCenter(currentPos()) +
displacement` (`generator.cc:112`), **not** at the authored Blender `location`.
The collision-space centre includes the generator's own mesh-offset. In SMB
W1-1's `coin_spawner_NN`, authored Z = `block_top + 0.4` (= 7.9), but the
generator's actual spawn Z came out as **7.77** — a 0.13 m drop from the
anchor. The coin template's half-Z is 0.3, so coin extents reached Z=7.47
while block top sat at Z=7.5 — a 0.03 m overlap, enough to fail the spawn
check on every bump.

**Fix / authoring rule:** As of the 2026-05-22 engine fix in `generator.cc`,
the generator automatically queries the template's colspace half-Z and offsets
spawn Z upward by that amount, so the spawned object's **bottom** lands at
`topZ` rather than its centre. No manual clearance calculation is needed when
using the qblock-as-generator pattern.

If using a generator without the auto-offset (older build or a different
spawn axis), position the generator so the *spawn position* clears the nearest
collidable surface by **at least the template's half-extent on the relevant
axis, plus margin**. For SMB's coin template (half-Z=0.75 after the NES resize),
anchor Z = `block_top + 1.0` gives clearance for reliable spawns.

**Verification workflow:** add a temporary fprintf around
`SafelyConstructTemplateObject` and `Generato::update`'s spawn site that
prints the computed `pos` plus the NULL/non-NULL return. The "Mario's bump
fires the script but no coin appears" failure mode is invisible without it —
the generator happily fires every pulse and silently drops every spawn.

**Don't:** rely solely on the Blender `location` to predict spawn position.
The mesh-offset can easily eat your margin if you reuse an existing template
or schema that anchors below its centroid. Always measure the actual `pos=`
in the spawn fprintf during bring-up.

## Generator spawn crashes with `terminate called without an active exception` after `AddObject`

**Symptom:** A `Generator` actor fires (`mailbox != 0`), `ConstructTemplateObject` returns non-NULL, `Level::AddObject` completes, then the engine immediately aborts with:

```
terminate called without an active exception
Aborted (core dumped)
```

A gdb backtrace at the crash shows:

```
#13 0x... in Actor::update at actor.cc:869
#14 0x... in Missile::update at missile.cc:125
#15 0x... in ObjectUpdate::operator() at movement/movementobject.cc:135
```

with `Actor::update`'s first assert (`HasRunPredictPosition()`) failing.

**Cause:** Frame pipeline has two passes that iterate the active-room
UPDATE list:

1. **PredictPosition** pass — sets each actor's `HasRunPredictPosition` flag.
2. **UpdatePhysics** pass (`for_each(iter, ObjectUpdate(...))` in
   `movement/movementobject.cc:159`) — calls each actor's `update()`
   which asserts `HasRunPredictPosition`.

A `Generator` that spawns a template instance via
`Level::AddObject` *inside* the UpdatePhysics pass appends the new
actor to the room's UPDATE list. The same `for_each` iterator picks up
the freshly-added actor and calls its `update()` — but
PredictPosition has long since finished, so the new actor has
`HasRunPredictPosition == false` and the assertion fires.

(Confusingly, the assertion failure routes through `_sys_assert` →
`exit(-1)` → `__run_exit_handlers` → some module's `std::thread`
destructor on a joinable thread → `std::terminate`. The "terminate"
message is the *downstream* symptom; the actual cause is the
asserted-false-`HasRunPredictPosition` upstairs in `Actor::update`.)

**Fix:** `Level::AddObject` marks the freshly-spawned actor with both
per-frame flags set to "looks like already ran this frame":

```cpp
physAttrib.HasRunPredictPosition(true);
physAttrib.HasRunUpdate(true);
```

`ObjectUpdate` honours `HasRunUpdate` and skips it; `DoneWithPhysics`
clears both flags between frames, so the new actor enters the normal
PredictPosition→Update flow on the *next* frame. Net effect: a
template-spawned actor sits parked at its spawn position for one tick
before its own scripts/movement start.

**Don't:** call `actor->update()` manually from `AddObject` to "make
up for the missed pass" — that re-enters the assertion path. The
clean handoff to next frame's pipeline is correct.

**Why this surfaces specifically for template instances:** pre-placed
actors are constructed and added to rooms during level load, before
any frame pipeline runs. They get their first PredictPosition+Update
pair cleanly on frame 0. Only runtime-spawned actors (generators,
explosions, etc.) ever land mid-frame.

---

## Physics tunnelling — Template coins fall through the floor on slow machines

**Symptom:** A physics-mobility template coin (spawned by a Generator from
`ConstructTemplateObject`) appears to vanish immediately after spawning —
it never renders. Verified by log: `AddObject ok, coin actor_idx=N`, then
two frames later the actor is re-added from "fell out of room" with `Z ≈ -11`.

**Cause:** Jolt character physics accumulates velocity per-frame using the full
frame `dt`. On a slow dev machine running at ~1 fps, `dt ≈ 1.0 s`. With
`FallingAcceleration = 12`, the coin gains `-12 m/s² × 1 s = -12 m/s` in a
single frame, plus any initial upward velocity (e.g. 8 m/s), giving a net
downward displacement of 4–16 m in frame 1. The 1.5 m-thick floor trimesh
is skipped entirely — **Jolt's character sweep tests the capsule from A to B
but can miss geometry if the displacement is larger than the shape diameter**.

**Fix:** Give the coin a TTL despawn in `update()` using `LevelClock().Current()`.
With a 1.5-second TTL the coin self-removes before it can tunnel, and the
behaviour matches the SMB arcade coin (brief arc then vanish) regardless of
framerate.

```cpp
// In constructor:
_despawnTime = startupData->currentTime.Current() + Scalar(1.5f);

// In update():
if (theLevel->LevelClock().Current() >= _despawnTime) {
    theLevel->SetPendingRemove(this);
    return;
}
Actor::update();
```

Use `LevelClock().Current()` (seconds), never "N ticks" — WF's loop is
variable-dt; tick counts are meaningless.

**Why the coin was invisible (not just underground):** At ~1 fps the coin spent
its entire above-floor time within frame 0's `predictPosition` call, before
`Actor::isVisible()` was ever tested. From the camera's perspective, the coin
was never rendered at all.

---

## New OAD class — objects.mac / gold.oad order of operations

**Symptom:** Adding a new OAD actor class and running the game causes
`assert(GetMovementBlockPtr()->MovementClass == Actor::Gold_KIND)` to fire,
disguised as `"terminate called without an active exception"` because `exit(-1)`
from the failing assert tears down a still-joinable debug-bridge thread.

**Cause:** `gold.oad` was generated *before* `Gold_KIND` was added to
`objects.mac`. The `oas2oad` tool writes the `MovementClass` field using the
enum value from `objects.lc` at generation time. If Gold_KIND doesn't exist
yet, MovementClass defaults to 0 (NULL_KIND). At runtime, `Gold::kind()`
asserts `MovementClass == Gold_KIND` and fires.

**Additionally:** `objects.{car,ctb}` (collision tables) are derived from
`objects.mac` via `coltab.pl`. If you add `OBJECTONLYTEMPLATEENTRY(Gold,1)` to
`objects.mac` but forget to regenerate the collision tables, `Actor::CanCollide()`
indexes past the end of the collision table (global buffer overflow, caught by
ASan as a stack-smash or silent wrong-answer).

**Fix — correct order:**

1. Add `OBJECTONLYTEMPLATEENTRY(Gold,1)` + `COLTABLEENTRY(Gold,...)` rows to
   `objects.mac`.
2. Run `task gen-oas-headers` (regenerates `objects.{c,col,e,h,inc,lc,names}`; `objects.ctb` and
   `objects.car` still need `prep`/`coltab.pl` by hand, no task runs them).
3. Generate `gold.oad` with the `oas2oad` tool ([command](level-building.md#adding-a-settings-object-to-a-level),
   step 2): Gold_KIND now exists in objects.lc.
4. Rebuild the level binaries (`build_level_binary.sh <level>`).
5. Build the engine (`task build`).

Steps 3 and 4 must happen *after* step 1, not before.

---

## Blender re-export: Python changes don't land until you re-run Blender AND rebuild

**Symptom:** You edit `blender_create_<level>.py` (e.g. change a field assignment or add a
new actor), run `task build-level`, but the engine behaviour is unchanged. The compiled `.iff`
is current, yet the actor/field you touched has no effect.

**Cause:** The build pipeline has two stages:

1. **Blender export**: `blender --background --python blender_create_<level>.py` → writes `<level>.lev`
2. **Binary compile**: `levcomp-rs` + `iffcomp-rs` → writes `<level>.iff` / `<level>-standalone.iff`

`task build-level` only runs stage 2. If you change the Python script and skip stage 1,
the `.lev` is stale and stage 2 compiles the old data.

**Fix:** always re-run the Blender script first:

```bash
blender --background --python wflevels/<level>/blender_create_<level>.py
task build-level -- <level>
```

**Tell-tale:** if a field value in `<level>.lev` doesn't match what the Python sets, the export
was skipped. Check `grep "FieldName" wflevels/<level>/<level>.lev` vs the Python assignment.

---

## Blender re-export: stale object names from the imported base level

**Symptom:** After a headless `blender --background --python blender_create_smb.py`
re-export, the game crashes with a CamShot assertion, an actboxor "actor not found",
or a player-tracking failure.

**Cause:** `blender_create_smb.py` imports snowgoons.lev (or another base level) to
reuse meshes and camera rigs. That import carries the base level's object names —
`player_33`, `target_14`, etc. — into the `.lev` export. Any OAD `STR` field that
cross-references an object by name (Track Object, Target, Activated By Actor) will
reference the old base-level name, which `levcomp-rs` cannot resolve in smb_w1_1's
name table → silently falls back to index 0 → assert / wrong object selected.

**Affected fields and the fix pattern:**

After every `find_by_class()` / `find_by_name()` lookup in the Blender script, add
an explicit name and reference override:

```python
# Rename the imported player so CamShot Track Object + actboxor can find it
player = find_by_class('player')
if player:
    player.name = 'Player'            # override snowgoons "player_33"

# CamShot: set Target explicitly (imported base level had "target_14")
camshot['wf_Target'] = 'Target02'

# Actboxor: set Activated By Actor to match the renamed player
actboxor['wf_Activated By Actor'] = 'Player'
```

**General rule:** every object-reference `STR` field must be set explicitly in the
generator script. Never rely on the imported value surviving unchanged.

---

## Z-axis coin spin via `ROTATION_C` Forth script

**Goal:** Coin rotates about the WF Z-axis (up) at 1 rev/sec, stateless, no C++
changes.

**Script:**

```forth
\ wf
INDEXOF_TIME read-mailbox INDEXOF_ROTATION_C write-mailbox
```

**How it works:**

- `INDEXOF_TIME` (mailbox 1906) returns the current level time in seconds as a float.
- Writing that value to `INDEXOF_ROTATION_C` (mailbox 3014) sets WF Euler angle C
  (heading / Z-rotation) in revolutions.
- `Angle::Revolution(Scalar)` internally calls `AsUnsignedFraction()`, which strips
  the whole-number part. So time=1.7 s → 0.7 revolutions — wraps cleanly as time
  grows, no `fmod` needed in the script.
- Result: exactly 1 rev/sec Z-axis spin driven by absolute time, so even a coin that
  spawns late has a coherent orientation with no accumulated error.

**In `blender_create_smb.py`:**

```python
COIN_SCRIPT = "\\ wf\nINDEXOF_TIME read-mailbox INDEXOF_ROTATION_C write-mailbox\n"

def _make_coin_template():
    ...
    obj['wf_Script'] = COIN_SCRIPT
    return obj
```

**Note:** WF Euler C is the Z-rotation (heading), not `ROTATION_A` (pitch/X) or
`ROTATION_B` (roll/Y). See CLAUDE.md "WF Euler angles" for the axis mapping.

---

## LMalloc FileLine alignment invariant

**Symptom:** UBSan or ASan fires with "member access within misaligned address … for
type 'struct DMalloc'" immediately after the first `LMalloc::Allocate()` returns.

**Invariant:** `sizeof(FileLine)` must be a multiple of `WF_POINTER_ALIGN` (8 on
64-bit). The allocator layout is `[FileLine header | user data | int32 canary]`; the
user pointer is `block_start + sizeof(FileLine)`. Since `block_start` is already
8-byte aligned, user data is only aligned if `sizeof(FileLine) % 8 == 0`.

With `LMALLOC_TRACK_SIZE=1, LMALLOC_TRACK_LINE_AND_FILE=0`:

```
_state (int32, 4) + _size (int32, 4) = 8 bytes ✓
```

**Trap:** Adding *any* odd-sized field (e.g. `int32 _pad` on 64-bit only via
`#if SIZE_MAX > 0xFFFFFFFFUL`) makes `sizeof(FileLine) = 12`, breaking alignment for
every subsequent allocation. The fix is to leave the struct at the natural 8-byte
size; the comment in `lmalloc.cc` documents the invariant explicitly so it doesn't
get broken again.


## Per-actor scale: two paths with different collision behaviour

There are **two** ways an actor's `_scaleX/Y/Z` gets set, and they behave differently —
know which one you're using.

### (a) Load-time OAS / Blender object scale — renders AND box-collides

**This is the SMB mesh-sharing path.** A statplat shares one unit-cube datablock and
carries its real size as a Blender object scale → exported as a `{ VEC3 "Scale" }` field
**and** a pre-scaled `{ BOX3 "Global Bounding Box" }` (`export_level.py` multiplies the
bbox corners by scale; it does NOT bake verts or call `transform_apply`). At load the
`Actor` ctor reads `_scaleX/Y/Z` (`actor.cc:740-750`) and `BindAssets` now pushes them
into the render actor via `SetActorScale` (`actor.cc` just after `_renderActor->Validate()`).
So **render is scaled** (the fix, 2026-06-03 — before it, load-time scale rendered as a
unit cube while only the BOX3 collided, so wide shared-box statplats drew as 1-tile cubes;
W1-3's whole tree-top geometry exposed this) and **box-collision is scaled** (the exporter's
scaled BOX3, consumed via `GetColSpace()` for `MODEL_TYPE_BOX`). Use this freely for
axis-aligned platforms of varying size that share one datablock.

**Caveat:** the render scale column-multiplies the world matrix, so non-uniform scale on a
**rotated** actor shears — keep scaled statplats axis-aligned (SMB ones are). And it only
fixes **box** collision; a `MODEL_TYPE_MESH` Jolt-trimesh statplat builds its body from raw
verts with no scale multiply (`actor.cc` BindAssets trimesh block), so a scaled trimesh
statplat would still collide unit-sized — keep scaled statplats `MODEL_TYPE_BOX`/BOX3.

**For floor tiles that CharacterVirtual must stand on — use `build_textured_ground_mesh`.**
W1-4 showed Mario falling through `add_statplat` (unit-box datablock) floor tiles even with
no player input (ball pos X=3.0 constant, Z decreasing). Switching to `build_textured_ground_mesh`
(which bakes scale into mesh vertices via `transform_apply`) fixed it. Root cause not fully
traced — one observable difference is that `add_statplat` creates both a BOX_STATIC body
(correct, from the scaled OAD BOX3) and a MESH_STATIC body (local verts at ±0.5, not scaled
by actor scale), while `build_textured_ground_mesh` produces a MESH_STATIC with correct world
positions. Use `build_textured_ground_mesh` for any surface where the character must land.
Discovered 2026-06-04 while building W1-4.

### (b) Runtime `X/Y/Z_SCALE` mailboxes (3040–3042) — visual-only

**Symptom:** You stretch/squash an actor at runtime via the scale mailboxes (e.g. qbert)
and the mesh visibly changes, but it still collides/blocks as its original size.

**Why:** the mailbox write forwards to `SetActorScale` (`actor.cc:1660-1676`) at draw time;
nothing re-derives the collision bbox or Jolt shape mid-frame. This is fine and intended for
squash/stretch effects. For a gameplay-size change at **author time**, use path (a) above (or
a real mesh edit). A first-class runtime "scale that also rescales collision + physics" (Jolt
`ScaledShape`) is a tracked follow-up — see `TODO.md` § *Deferred until level / phase*.

**Pivot gotcha:** the scale column-multiplies the world matrix **about the actor's local
origin** (`rendacto.cc:489-491`), so a **center-pivot** mesh grows *symmetrically — downward
through the floor* — as Z-scale increases, even when it placed fine at scale=1. Author
surface-resting meshes **base-pivot** (lowest vertex at local z=0) so scale grows them
upward only. This is the general [Mesh origin convention](level-building.md#mesh-origin--base-lowest-vertex-at-local-z0); the FSN `filesys` towers hit exactly this (2026-06-12).


## Multi-room levels & cross-room warps (the SMB pipe warp)

The SMB W1-1 pipe → underground coin room ([plan](plans/2026-05-25-smb-pipe-warp-coin-room.md))
is the **first genuinely multi-room WF level**, and the room-transition path had several
non-obvious gotchas. If you build a second room or a room-to-room warp, read this first.

### How a cross-room warp actually works

A "warp" is just **teleporting the player into a different room's bounding box** — either
the `Warp` actor (`SetPredictedPosition`) or a script writing `INDEXOF_X/Y/Z_POS`. Both are
Jolt-safe (`jolt/physical.hpi::Update()` explicitly pushes WF-side warps into the Jolt
character). The room system then follows on its own:

- `ActiveRooms::UpdateRoom(watchObject)` ([actrooms.cc:327](../wfsource/source/room/actrooms.cc))
  runs each frame with `_camera->GetWatchObject()` — the active CamShot's **Track Object**
  (normally the player). When it leaves `_activeRooms[0]`'s bbox it loops over **every** room
  and switches to the first one whose bbox contains it. **Adjacency is NOT required for the
  switch** — it's a full scan. (As of 2026-06-13 `GetWatchObject` returns `null` — *not* the
  main character — when the Track Object is unset/invalid; the room-update simply skips that
  frame and the active rooms hold. The camera is not a special/global actor and no longer
  falls back to `mainCharacter()`.)
- **The rooms must partition space CONTIGUOUSLY — touching, NOT gapped.** Two competing
  constraints:
  - For the **switch**: the warp destination must be unambiguously inside the *target*
    room and outside the source room, so the player leaves `_activeRooms[0]`. SMB drops
    Mario to Z=−46.5, far below the surface room's Z=−10 floor.
  - For the **camera**: the rooms' bboxes must **touch with no gap** (SMB: surface
    Z[−10,25] meets coin Z[−58,**−10**] at the −10 plane). The camera entity *physically
    pans* between camshot poses; if there's an empty Z band between the rooms it lands in
    "no room" mid-pan, stops updating, and **freezes** there (it renders the destination
    room from a wrong, too-high angle, or a black screen). An earlier draft of this note
    said "disjoint with a gap" — **wrong**; a gap freezes the camera. Make them adjoin.
    (The shared boundary plane is harmless: the player is never parked exactly on it.)
- The one transition frame prints `Room::UpdateRoomContents: object N … fell out of room 0
  … re-adding` — **harmless**; `AddObjectToRoom` re-homes the actor to whatever room now
  contains it. A `… is not in any room` line is **also not a crash** — it's a graceful
  `SetPendingRemove` ([rooms.cc:197](../wfsource/source/room/rooms.cc); the old assert is
  `#if 0`). It means the destination coords missed every room bbox — fix the coords.

### Required objects / properties for a second room (each bit was a real bug)

1. **The player needs `Moves Between Rooms = True`.** Without it the player's mesh binds to
   the *source* room's transient asset slot and **unloads on the switch** → Mario vanishes
   underground. (Anchored markers — targets, camshots — have no asset and don't need it.)
2. **Each room needs its OWN light.** Lights are room-scoped; the surface light unloads on the
   switch, so the destination renders **pure black** (engine logs ` has no lights, gonna be
   hard to see!`, [level.cc:1809](../wfsource/source/game/level.cc)). Add a directional light
   inside each room's bbox. (No matte needed underground — black is SMB-faithful.)
3. **Each room that the camera visits needs a CamShot framing it.** The surface camera's
   Position Z is `Absolute`, so it will *not* follow the player down — the underground needs
   its own camshot (e.g. a static shot over the coin room).
4. **The rooms must be MUTUALLY ADJACENT for the camera to follow.** This is the subtle one:
   the **camera entity is updated only via the active room's update list**
   ([level.cc:1537](../wfsource/source/game/level.cc); `updateMainCharacter` merely sets
   `_mainCharacter` — the camera is *not* a special/global actor). With a hard switch the
   camera lives in the now-inactive source room and **freezes at its last pose**, never
   adopting the new shot → the destination room renders off-camera (black). Listing the two
   rooms as each other's `Adjacent Room 1` keeps **both** active simultaneously
   (`DEFAULT_ACTIVE_ROOM_SLOTS = 3`, [assets.hp](../wfsource/source/asset/assets.hp)),
   so the camera keeps ticking and follows. `adjacentRooms[0]=self` is implicit
   ([room.cc:156](../wfsource/source/room/room.cc)) — author only the neighbour.
   `levcomp-rs` resolves `Adjacent Room 1/2` by name ([rooms.rs](../wftools/levcomp-rs/src/rooms.rs)).

### `INDEXOF_CAMSHOT` is **1921**, not 1021

`MAILBOXENTRY( CAMSHOT, 1921 )` ([mailbox.inc:167](../wfsource/source/mailbox/mailbox.inc)).
An ActBoxOR (or Director) that switches cameras must write `MailBox = 1921`. The
`level-building.md` mailbox-scope table said 1021 — **wrong** (now corrected). Writing the
wrong slot fails *silently*: the camera keeps reading the bootstrapped shot and never
switches (it looks exactly like a frozen / dead camera). Verify against the engine's
`zforth: INDEXOF_CAMSHOT = 1921` boot line.

### ActBoxOR fires via C++ overlap, regardless of the script engine

`ActBoxOR::update` ([actboxor.cc](../wfsource/source/game/actboxor.cc)) activates through
`Activation::Activated()` (a pure AABB overlap test), like `ActBox` — **not** through a
script. The old `level-building.md` claim that "ActBoxOR zones never fire with scripting
disabled" is false (corrected). A fresh ActBoxOR switched the camera fine with Tcl disabled.
Size its activation volume to cover the player's reachable area in the room, centred on the
**play plane** (Y≈0), not the room-bbox Y-centre (which may sit far back where the camera is).

### `room.copy()` carries a stale `Adjacent Room`

Duplicating the imported room with `room.copy()` is the easy way to get a second room (it
inherits the room schema + Mobility/MovementClass), but it also copies the snowgoons room's
self-adjacency name (e.g. `room_6`). **Overwrite `Adjacent Room 1/2` explicitly** on both
rooms or you get a dangling reference.

### The down-press warp gate (pure composition, no engine change)

The `Warp` actor is **collision-only** — it teleports on overlap with no input gate, so it
can't do "press Down at the pipe." Compose it instead:

- an **`ActBox`** at the pipe mouth (a thin Z band *above* the pipe top so only standing on
  top triggers it, not walking past on the ground) sets a mailbox (`SMB_AT_PIPE`) on overlap,
  with `ClearOnExit=True` to reset it;
- the player's per-tick script ANDs that mailbox with the joystick **DOWN** bit
  (`EJ_BUTTONF_DOWN = 0x1000 = 4096`) and reuses the **respawn teleport** (write
  `X/Y/Z_POS` + zero the velocities) to drop into the coin room.

Use a pure `Warp` + `Target` for the *exit* pipe (walk-into, no gate needed) — that's exactly
what `Warp` does natively, and it validates the `Warp` class's Jolt teleport.

> **Warp renders its volume as a white box.** Unlike `actbox.oas`/`actboxor.oas` (which
> `@define DEFAULT_MODEL_TYPE 3` = None), `warp.oas` has no such override, so the box mesh
> you give the Warp for its activation volume draws as a white debug cube. Setting
> `wf_Model Type='None'` doesn't help (the exporter doesn't emit it for the warp schema).
> Force it invisible with **`wf_Visibility Mailbox = 0`** (mb[0] = always false) — activation
> is independent of rendering, so the Warp still fires.

### Verifying camera moves on the bridge — resume, don't step

In pause/`step` bridge mode each step advances a tiny `dt`, so camera **pans/slews barely
move** (a CamShot switch pans over its Pan Time, and the per-frame slew clamp is 10 units/axis
— see the camera-slew section in [level-building.md](level-building.md)). Drive the warp with
`step` for determinism, then **`resume`** and sleep real-time before screenshotting so the
camera pan to the new shot completes. (Headless GL is low-fps, so allow a few seconds.)
The same applies to **walking** the player a distance: in `step` mode each frame's `dt` is
tiny so he barely moves — `resume` + hold the joystick bit (`inject_input` with a long
`duration_frames`) and poll, instead of one `step` per injected frame.

### A warp-landing floor must be WIDE and THICK

The floor the player warps *onto* needs more margin than a normal walking floor. The teleport
can land the character a hair inside the slab; Jolt's `CharacterVirtual` then depenetrates him
— sometimes **sideways**. SMB's first coin-room floor was the usual narrow (Y±1.5) 1-tile-thick
slab; the warp-landing drifted Mario to Y≈−2.2, off the Y edge, and he fell out the room
bottom. Make a warp-landing floor wide (Y±5) and thick (≥4 units) so landing jitter can't push
him off it. (Adding actors elsewhere — e.g. coins → more Jolt static bodies → slower broadphase
→ bigger `dt` — makes the landing penetrate more, so don't tune this to the bare minimum.)

### Collectible coins in a room (the `gold` TTL blocks pre-placing)

`gold` coins can't be pre-placed: `Gold`'s despawn TTL is a hardcoded `kGoldTTL = 5.0f`
([gold.cc](../wfsource/source/game/gold.cc), no OAD field) stamped at construction, so a
coin placed at level-load vanishes 5 s in — long before the player reaches a warp room. Two
working alternatives:

- **Static disc + player-script proximity pickup** (used by the SMB coin room): a `statplat`
  gold disc with `Visibility Mailbox = <per-coin global mb>` (seeded to 1 once by the player
  script, like the lives seed), and the player script awards `GOLD` and flips that mailbox to
  0 (hides the coin) when close. Gate the proximity on **both** X *and* a player-Z band — the
  coin room shares the surface's X range, so the Z test (`|z − coinRoomFloorZ|` small) is what
  stops a surface coin at the same X from firing. **Float the discs clear above the player's
  head** — a collidable `statplat` at body height shoves him (and can push him through a thin
  floor); pickup uses the *player's* Z, not the coin's, so coin height is free.
- **Generator-on-entry**: an ActBox triggers a `Generator` (Object To Throw = a coin template)
  while the player is in the room, so coins spawn fresh (collectible within their 5 s).

## Script-driven bounce off the floor — read the contact normal, and consume it

A collectible/actor can bounce off the ground from its own Forth script (no engine
restitution exists — every `MOBILITY_PHYSICS` actor is a kinematic Jolt `CharacterVirtual`
that zeroes vertical velocity on landing; `mRestitution` is never set, and the
`Vertical/Horizontal Elasticity` OAS fields are dead pre-Jolt legacy). The SMB Starman bounce
does it by re-launching `ZSPEED` on the real landing contact. Three non-obvious facts make or
break this:

- **Landing on static ground gives `COLLIDER_IDX = 0`, not an actor index.** The ground has no
  WF `Actor`, so the contact routes through `Actor::JoltStaticCollision(normal)`
  ([`actor.cc`](../wfsource/source/game/actor.cc)), which sets `_lastColliderIdx = 0`. So a
  `COLLIDER_IDX != 0` gate (correct for *actor-vs-actor* hits like the `?`-block bump) will
  **never fire** on a floor landing. Gate on the normal instead.
- **The landing normal points DOWN: `COLLISION_NORMAL_Z < 0`.** The contact normal is "the
  direction the character pushes against the contacted body" — falling onto the floor pushes
  down, so `Z < 0` (a bump-from-*below* gives `Z > 0`). Floor-landing gate: `NORMAL_Z -0.5 <`.
- **`_lastCollisionNormal` is NOT cleared per-frame** (only `_lastColliderIdx` is, at
  `StartFrame`, `actor.cc:1147`). So the normal goes **stale** and a bare normal gate re-fires
  every frame — including mid-air. Either also require descent (`ZSPEED 0 <`) or, cleaner,
  **consume** it: `COLLISION_NORMAL_Z` is script-writable, so write `0` to it after acting, and
  it only goes non-zero again on a genuine new contact. This keeps the bounce ground-aware —
  over a pit there's no contact, the normal stays 0, and the actor falls in.

```forth
\ Starman: re-launch upward on a real floor contact, then consume the normal.
INDEXOF_COLLISION_NORMAL_Z read-mailbox -0.5 < if
  6.0 INDEXOF_ZSPEED write-mailbox
  0 INDEXOF_COLLISION_NORMAL_Z write-mailbox
then
```

## A fast Generator-thrown object won't spawn near another actor (velocity-expanded spawn box)

`SafelyConstructTemplateObject` ([`level.cc`](../wfsource/source/game/level.cc)) runs a collision
pre-check before constructing, and **expands the candidate's ColSpace by `velocity × LevelClock
delta`** before testing — so a *fast* spawned object reserves room in its direction of travel.
A fireball thrown at +12 reserves ~`12 × dt` ahead of its nominal spawn point (and under the debug
bridge, where a step can inject a larger dt, that reach grows). If that expanded box overlaps any
actor the template collides with, the spawn returns **NULL** (or constructs the template's `Poof`).
Symptom: the Generator logs `FIRING` but there's no `AddObject ok` — intermittently, depending on
dt and the other actor's exact position.

So when authoring runtime spawns (the SMB fireball pool generators), keep the spawn point clear of
other collidable actors by **more than `velocity × dt + both half-extents`**, not just the static
boxes. The SMB Fire Mario fireball spawns `1.8` ahead of Mario (not the original `1.2`) for exactly
this reason — `1.2` left only ~0.5 of slack, which Mario's idle +X drift plus the velocity
expansion intermittently closed.

## A killed actor (`ALIVE = 0`) is removed — its change-only mailbox watch freezes at stale values

Writing `0 INDEXOF_ALIVE` self-removes the actor at frame end. The debug bridge's `watch`
broadcasts are **change-only**, so once the actor is gone, no further updates arrive and the
watcher keeps reporting the **last pre-death value** — typically `ALIVE = 1` and a frozen position.
**Do not assert a kill by watching `ALIVE → 0`** (you'll see a stale `1` forever and conclude it
survived — this cost real debugging time on the SMB fireball-defeat test). Instead probe the
removal directly: `set_mailbox` on a removed actor replies `{"op":"error", "msg":"... actor not
found"}` ([`debug_server.cc:876`](../engine/stubs/debug_server.cc)). A frozen position + a
"not found" reply is the definitive "it died" signal.
(SMB Fire Flower + Star, 2026-05-26 — [plan](plans/2026-05-26-smb-fire-flower-and-star.md).)

## Bridge tests: drive timed windows by level-`TIME`, not by step count

The debug bridge's `step` op injects a **wildly variable `_deltaTime`** per step (it is *not* a
fixed frame). So "step N times" is not a fixed amount of level-time — sometimes N steps is a few
hundred ms, sometimes seconds. Any test that waits for a level-time-driven behaviour (an
oscillation phase on a `TIME` deadline, a cooldown, a countdown) with a fixed *step count* is
flaky: the behaviour may not have advanced within those steps. **Loop on elapsed level-`TIME`
(mailbox `1906`) instead.** The SMB Piranha test (a plant that toggles emerge/retract on a 1.5 s
`TIME` deadline) was flaky on step-count windows and rock-solid once every window became
"step until `TIME` advanced by N seconds." Pairs with the resume-don't-step dt-spike note above.

## Flag → next-level transition (and verifying it headlessly)

Advancing levels is a **`cd.iff`-only** feature, by construction: the meta-loop
(`game.cc:300-350`) that reads `_desiredLevelNum` and loads the next TOC level only runs when
booting `cd.iff`. `-L<path>` (`task run-level`/`run-smb`) sets `gLevelOverridePath`, runs **one**
level, and returns (`game.cc:238-262`) — no meta-loop, so a flag there just ends the process.
**To make a flag advance, the level must be inside `cd.iff` (build via `task build-cd-iff`), and
you must `task run` it — never `-L`.**

The flagpole composition: the visual `statplat` + an invisible `actbox` writing
`END_OF_LEVEL`(1905)=1 + a **second** invisible `actbox` at the same volume writing
`LEVEL_TO_RUN`(5000)=`<next TOC index>`. A level-side write of 5000 routes
`LevelMailboxes → GameMailboxes → WFGame::WriteSystemMailbox → _desiredLevelNum`
(`mailbox.cc:59-104`, `game.cc:1232`); `shell.fth` only seeds it on first boot (gated on mailbox
6000 in the **shell's** `GameMailboxes`), so `_desiredLevelNum` **persists** across the reload.
**A level's own writes to 6000+ do not persist:** each level gets a fresh `GameMailboxes`
(`game.cc:391`), deleted in `UnloadLevel` (`game.cc:484`), so only 5000 survives; the shell's
instance is the one `shell.fth` sees. (Corrected 2026-10-21 by the Planted Tank spike,
[S1/S2](plans/2026-10-21-planted-tank-screensaver/spikes/S1-S2.md).) **Never write 0 to
`END_OF_LEVEL`:** in `Level::WriteSystemMailbox` that case falls through to `CAMSHOT` when the value
is false (`level.cc:2153-2167`); write only 1. Death sets only `END_OF_LEVEL`, so dying
restarts the same level — only the flag advances. The last level loops back (index 0) so the meta-
loop never indexes past the TOC (`GetTOCEntry` asserts). (2026-05-31 —
[plan](plans/2026-05-31-smb-flag-next-level-transition-and-w1-2-scaffold.md).)

**Verifying transitions over the bridge — gotchas hit:**
- **Disable vsync or the engine throttles to ~1 FPS** when its window is unfocused/occluded
  (`delta too large: 1.004`, `timeofday` ticking ~1 s/frame). Launch with
  `env vblank_mode=0 __GL_SYNC_TO_VBLANK=0` (as the SMB playthrough tests do) — otherwise Mario
  can't walk far enough to reach a flag in any reasonable wall-clock time.
- **`Level Loaded: Object Count: N` (progress stream, `-ppe`) cleanly identifies which level
  loaded** — read the load *sequence* from the engine log as the transition proof
  (e.g. `120 → 18 → 120` = W1-1 → W1-2 → W1-1). The bridge has no actor-name/level-name op, and
  state-reads after a transition are flaky (the `DebugServer` stops in `UnloadLevel` and restarts
  in `LoadLevel`, so the socket drops and you must reconnect per level).
- **Don't teleport the player by writing `X_POS` to reach a far flag** — it glitches the Jolt body
  (fall/death → death reloads the *same* level, masking the transition). Walk the player in with
  `inject_input joystick1_raw=0x2000` on a short, hazard-free stretch instead.

---

## PERM pool OOM — size the pool for all prop models, not just the player

**Symptom:** Engine crashes at load with:
```
AssertMsg: Lmalloc based at address 0x… out of memory, request size = N.
lmalloc remaining = M, Named Room #4095
```
`Named Room #4095` is the PERM slot (room `0xFFF` in the asset system).

**Cause:** `<level>-standalone.iff.txt` has a hard-coded `'PERM' Nl` byte count.  The
initial value was sized for `player.iff` alone.  Each prop model added to PERM (via
`wf_Moves Between Rooms = 'True'`) consumes ~55 KB in the pool at runtime — roughly 2–3×
the on-disk IFF size, because the engine expands mesh geometry into float32 normals,
UV tables, and material lists.

**Fix:** Increase the `PERM` value in `<level>-standalone.iff.txt`:

```
'PERM' 1000000l   // 1 MB — fits ~18 prop models at current average
```

Rule of thumb: budget **≈ 2.5 × sum of prop `.iff` file sizes** for the PERM pool.
Never cross the 2048-byte sector boundary of a round number — use multiples of 2048 for
CD-sector alignment (1 MB = 1 048 576, round down to 1 000 000 is fine on PC dev; on real
target you'd align to 0x100000).

---

## Cutscene camera `Track Object` — must be a room actor, not a PERM actor

**Symptom:** With `wf_Track Object = 'some_perm_actor'` on a cutscene camshot, the camera
**silently fails to follow** the actor — it holds at the CamShot's own (Follow-relative)
position and never tracks.

> Before 2026-06-13 this was a hard crash: `ASSERTION FAILED: ValidPtr(trackObject)
> movecam.cc:1067`. `CameraHandler::ResolveTrackObject` now returns `null` for an
> unresolvable track index instead of asserting, so a bad `Track Object` degrades
> gracefully rather than aborting — but it still won't *track*, so the fix below still
> applies. (This is Track-Object-specific: a dangling `Target` or `Follow` still asserts.)

**Cause:** `GetObject(idx)` only searches the room object table. PERM actors are loaded
into a separate slot and are not returned by `GetObject`, so `ResolveTrackObject` sees no
object at that index and returns null every frame the camera is active.

**Fix:** Use a room-resident proxy actor as the track target.  Give the proxy a per-frame
Forth script that reads a shared mailbox (e.g. `MOON_LANDER_Z`) and writes to its own
`INDEXOF_Z_POS`, keeping its position in sync with the PERM actor:

```forth
\\ wf
INDEXOF_MOON_LANDER_Z read-mailbox INDEXOF_Z_POS write-mailbox
```

The PERM actor's script publishes its position to the global mailbox each frame, and the
room proxy mirrors it.  The camshot tracks the proxy, which `GetObject` always finds.

---

## `MOBILITY_PHYSICS` actor as a quick driveable vehicle

A real Jolt `VehicleConstraint` exists as `MOBILITY_VEHICLE` (`movement/movevehicle.cc`, since 2026‑06‑03, used by the moon level's Lunar Cruisers). For a quick hack without wheels you can still make any
`MOBILITY_PHYSICS` actor respond to the joystick like a humanoid by combining two things:

**1. Set `Script Controls Input = 'True'` on the vehicle actor.**  
This makes the engine create a `QInputDigital(InputScript*)` instead of `theNullInputDigital`.
Without it every tick is a no-op. The field is an **Enum**, not Bool — use the string label:

```python
vehicle_obj['wf_Script Controls Input'] = 'True'   # must be the string, not int 1
vehicle_obj['wf_Running Acceleration']  = 12.0     # heavier than a humanoid
vehicle_obj['wf_Running Deceleration']  = 0.3      # low friction — slides on regolith
```

**2. Route the global joystick to the actor's `INDEXOF_INPUT` mailbox in a Forth script.**  
`INDEXOF_INPUT` is a per-actor local system mailbox (base 3024). Writing to it from within the
actor's own script routes to `InputScript::setButtons`, which feeds the `GroundHandler` /
`MarbleHandler` that day's button read:

```forth
\ wf
INDEXOF_MOON_ACTIVE_VEH_IDX read-mailbox INDEXOF_ACTOR_INDEX read-mailbox = if
  INDEXOF_HARDWARE_JOYSTICK1_RAW read-mailbox INDEXOF_INPUT write-mailbox
then
```

The vehicle script must also publish its own position to shared globals each tick so the player
script can read them (see "Vehicle entry: one-frame position sync skip" below).

**Handler selection:** with a non-zero `Turn Rate` the actor uses `GroundHandler` (humanoid-style
directional movement), which is correct for a vehicle. With `Turn Rate = 0` it uses
`MarbleHandler` (momentum-carry ball-style), which is usually wrong for a vehicle. If the
platform OAD's default TurnRate is 0, set it explicitly:

```python
vehicle_obj['wf_Turn Rate'] = 0.5   # non-zero → GroundHandler, not MarbleHandler
```

**Limitation:** the vehicle stays a Jolt `CharacterVirtual` — it can climb steps, fall, and
collide with static geometry, but there's no suspension, steering angle, or wheel physics.
The hack is useful for top-down or side-view contexts where the distinction isn't visible.
For suspension, steering and wheels use `MOBILITY_VEHICLE` instead (see `wflevels/moon_site01/blender_create_moon.py`).

---

## Vehicle entry: one-frame position sync skip

**Symptom:** On the first frame after the player "enters" a vehicle (a script writes the vehicle's
actor index to a mailbox and the player script starts copying vehicle X/Y/Z to its own X/Y/Z),
the player teleports to world origin (0, 0, 0) for one frame then snaps back to the vehicle.

**Cause:** The vehicle position mailboxes (`MOON_VEHICLE_X/Y/Z`) are 0 at the start of the level
and are only updated by the vehicle script *each tick*. On the entry tick, the player script reads
those mailboxes before the vehicle has published its position — so the player teleports to (0,0,0).

**Fix:** use a one-frame "entering" flag mailbox:

```python
# In the player script — on vehicle entry, set the entering flag:
"1 INDEXOF_MOON_VEH_ENTERING write-mailbox\n"

# Each in-vehicle tick, skip position sync on the first frame:
"INDEXOF_MOON_VEH_ENTERING read-mailbox 1 = if\n"
"  0 INDEXOF_MOON_VEH_ENTERING write-mailbox\n"    # clear, don't sync this frame
"else\n"
"  INDEXOF_MOON_VEHICLE_X read-mailbox INDEXOF_X_POS write-mailbox\n"
"  INDEXOF_MOON_VEHICLE_Y read-mailbox INDEXOF_Y_POS write-mailbox\n"
"  INDEXOF_MOON_VEHICLE_Z read-mailbox INDEXOF_Z_POS write-mailbox\n"
"then\n"
```

The vehicle's own script publishes its position *this* tick; the player reads it *next* tick.
The flag ensures the player doesn't sample the stale zero values during the entry frame.

**Root cause:** WF script execution order within a frame is actor-list order. The vehicle actor
and the player actor run in the same pass; whichever is earlier in the actor list publishes first.
If the player is listed before the vehicle, the position is always one frame stale on the first
read after entry. The flag makes that one stale frame harmless.

---

## Script-driven ascent: despawn before the actor exits room z_max

**Symptom:** A script writes `INDEXOF_Z_POS` each frame to make an actor rise (e.g. a
rocket launch: `z = 0.5 × t²`).  After some time the engine prints:
```
Room::UpdateRoomContents: object N … fell out of room 0
```
…and then crashes (null GetObject return for any actor that was tracking the flyer).

**Cause:** The actor's Z coordinate eventually exceeds the room's `z_max` ceiling.
Raising `z_max` in `blender_create_<level>.py` only delays the crash — it's a timebomb.

**Fix:** Despawn the actor (`ALIVE = 0`) in its own Forth script **before** it can exit
the room.  Compute the expected exit altitude and despawn well below it:

```forth
\\ wf
INDEXOF_MOON_LAUNCH_PHASE read-mailbox 2 > if
  INDEXOF_MOON_LAUNCH_T_MINUS read-mailbox dup * 0.5 *   \ z = 0.5 × t²
  dup 500 > if
    drop 0 INDEXOF_ALIVE write-mailbox   \ despawn at 500 m, z_max = 2000 m
  else
    INDEXOF_Z_POS write-mailbox
  then
then
```

Choose the despawn threshold to be well below `z_max` and after any camera cutback that
references the actor, so the camera is never active and tracking a despawned actor.


## Rotation writes from scripts only half worked (fixed 2026‑11‑08)

**Symptom:** a script writing `INDEXOF_ROTATION_A` or `INDEXOF_ROTATION_B` saw no effect on its own actor, and a different actor tilted instead.

**Cause:** `Actor::WriteSystemMailbox` kept one `static Euler` shared by every actor and applied it only on a `ROTATION_C` write. An A or B write was held until *some* actor wrote C, and then landed on that actor. In the Thai reef, the sea fan's sway never applied, and the guard crab's threat tilt pitched the boxfish.

**Fix:** each of A, B and C now updates the writing actor's own rotation immediately (`wfsource/source/game/actor.cc`, guarded by `tests/test_actor_rotation_mailboxes.py`). All values are revolutions: write `.5` for a half turn, not `3.14159`. Levels that wrote only B and C (the urchin scripts) now keep their own A instead of inheriting another actor's.

## A level misses the refresh rate on a 4K TV or a Chromecast HD (the lava lamp, 2026‑11‑26)

**Symptom:** cast1 (Chromecast HD) runs well below 60 FPS, and a Chromecast 4K locks at 30 FPS at its native 3840 × 2160.

**Cause and fixes, measured** ([lava lamp plan, build record](plans/2026-11-26-lava-lamp.md#build-record-2026-11-26)): a translucent sheet over a large part of the screen is fill-bound, and meshes posed on the CPU every frame cost in proportion to their vertices. Fake glass with opaque highlight strips and edge bands; keep posed meshes light (the lava blob went from 610 to 314 vertices); let tint-only Morph actors bake (automatic). On a 4K TV set the hidden global **Maximum surface height** to 1080 on the level's settings object: the host draws 1920 × 1080 and the TV scales it (the log says `surface capped: 3840x2160 -> 1920x1080`). A level whose settings form opens on a picker instead of its sheet has two editable settings objects; keep one.
