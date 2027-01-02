# Add physics to a level

Three kinds of actor can be moved by physics: a **rigid box**, a **rigid ball** and a **ragdoll**, which is a whole jointed figure. You choose the kind with the actor's `Mobility` field. The same compiled level runs on desktop, in the browser and on TV, and it needs no engine change.

This guide builds a scene step by step. For every rule, see [Rigid bodies](../level-building.md#rigid-bodies-2027-01-02) and [Ragdolls](../level-building.md#ragdolls-2027-01-02).

| You want | Mobility | Needs | Example |
|---|---|---|---|
| A crate, a brick, a plank | `Rigid box` | `Mass` above 0 | [Block stack](../../wflevels/feature_studies/study_striker.py) |
| A ball | `Rigid ball` | `Mass` above 0 | [Block stack](../../wflevels/feature_studies/study_striker.py) |
| A figure that tumbles and bends | `Ragdoll` | a mesh with a rig | [Ragdoll test level](../../tests/fixtures/ragdoll/ragdoll.py) |
| Hundreds of moving parts | any of these, spawned | a figure count your device can carry | [Ragdoll pile](../../wflevels/feature_studies/study_ragdoll_pile.py) |

The examples below use the [study helpers](../../wflevels/feature_studies/scene.py). In a level made by hand, set the same fields on the object in Blender.

## 1. Give it ground to land on

```python
Shape().box(slate, (0, 0, -0.5), (60, 40, 1)).place("Floor", **{"Surface Friction": 0.5})
```

- A flat floor or a simple block can be a `platform`. It collides as its **bounding box**.
- Anything with a shape, such as terrain, stairs or a table, must be a `statplat`. It collides as its **mesh**. Terrain made as a `platform` becomes one big box and figures sink into what you see.
- If a visible floor has raised decoration, give it explicit `bounds` whose top is the real surface.

## 2. Drop a crate

```python
Shape().box(wood, (0, 0, 0), (1, 1, 1)).place(
    "Crate", (0, 0, 3), Mobility="Rigid box", Mass=2.0,
    **{"Surface Friction": 0.5, "Vertical Elasticity": 0.0})
```

Run the level. The crate falls and comes to rest with no script. Use `Rigid ball` for a sphere.

`Surface Friction` decides how soon it stops sliding. `Vertical Elasticity` decides how much it bounces: 0 lands dead, 1 returns to its drop height.

## 3. Push it from a script

Physics owns the actor after the first frame. Your script acts on it through the ordinary mailboxes:

```forth
6 INDEXOF_XSPEED {Crate} write-actor-mailbox     \ throw it along X
3 INDEXOF_Z_POS {Crate} write-actor-mailbox      \ move it; it keeps its speed
0 INDEXOF_ROTATION_A {Crate} write-actor-mailbox \ turn it; this also stops its spin
```

Write once, when something happens. A script that writes the position every frame holds the actor in place. To reset a scene, write position, rotation and all three speeds. Block stack's `rack` word does this.

Physics steps 60 times a second whatever the frame rate. Keep that in mind if you place something where it "would be by now", as the pile does.

### Carry things on a moving platform

Move an ordinary `platform` by writing its position mailboxes every frame. It carries and pushes the crates it touches, held by friction:

```forth
t 7 / sin-rev 3 * INDEXOF_X_POS {Tray} write-actor-mailbox
```

A load slides when the platform speeds up or brakes harder than friction can hold: about 9.8 times the `Surface Friction`, so 4.9 units per second squared at 0.5. [Loose cargo](../../wflevels/feature_studies/study_cargo.py) is a complete example.

## 4. Spawn more

Mark the actor as a template, and give the level room for the copies:

```python
Shape().box(wood, (0, 0, 0), (1, 1, 1)).place(
    "Crate", (0, -40, 0), Mobility="Rigid box", Mass=2.0, **{"Template Object": "True"})
bpy.data.objects["Level"]["wf_Number Of Temporary Objects"] = 60
```

```forth
0 0 5 {Crate} spawn-template 800 write-mailbox           \ x y z template -- actor number
0 INDEXOF_ALIVE 800 read-mailbox write-actor-mailbox     \ remove it and its body
```

Keep each actor number in a mailbox so you can move or remove that copy later.

**`Number Of Temporary Objects` also sizes the physics world.** Set it to the most copies you will have at once, plus a few. Far too high wastes memory on TV, because each ragdoll copy reserves 30 bodies. If you spawn more than it allows, a debug engine stops with `Too many temporary objects`. Test with the debug engine: a release engine does not stop there.

## 5. Add a figure

A figure needs a **rig**: JSON that gives each bone a mass, its collision shapes, and the limits of its joint. [human.json](../../wflevels/feature_studies/human.json) is ready to use, with 23 parts and four poses. It carries [Jolt's license notice](../../wflevels/feature_studies/JOLT-ASSETS-LICENSE.txt), so keep that with it.

```python
from figure import figure

human = json.loads((HERE / "human.json").read_text())
figure("Man", human, lambda bone: skin if "Head" in bone else cloth, (0, 0, 2.5),
       sides=6, **{"Surface Friction": 0.5, "Vertical Elasticity": 0.0})
```

[`figure()`](../../wflevels/feature_studies/figure.py) draws the mesh from the collision shapes, makes the armature and attaches the rig. The function you pass chooses a material for each bone.

To use your own character mesh, do by hand what `figure()` does:

1. Bind the mesh to an armature as in [Rigging a character with POSE](pose-rigging.md), and set `obj["wf_pose"] = True`.
2. Write a rig with one part per bone and the same bone names. The format is at the top of [ragdoll_chunk.py](../../wftools/wf_blender/ragdoll_chunk.py).
3. Set `obj["wf_ragdoll"] = json.dumps(rig)` and `Mobility` to `Ragdoll`.
4. Put the mesh origin at the pelvis. The actor's position is the pelvis.

Start with few parts. The `DOLL` in the [ragdoll test level](../../tests/fixtures/ragdoll/ragdoll.py) is a complete four-part rig that you can copy. To convert a figure from Jolt's samples, use the [asset converter](../../wftools/jolt_assets/README.md#make-a-ragdoll-for-a-level).

## 6. Hold a pose, then let go

A figure starts limp. If its rig has poses, a script can make its muscles hold one:

```forth
0 INDEXOF_KEYFRAME {Man} write-actor-mailbox     \ take pose 0 and hold it
-1 INDEXOF_KEYFRAME {Man} write-actor-mailbox    \ go limp
```

A pose turns the limbs only. To lay a figure down, turn the actor. Writing its speed throws the whole figure at once.

## 7. Check what it costs

Measure on cast1 first. These are its timings with three cores, from a [test without drawing](../plans/2027-01-02-jolt-interface.md#what-cast1-can-carry):

| Falling together | Time per physics step on cast1 |
|---|---:|
| 5 figures | 4.0 ms |
| 10 figures | 8.0 ms |
| 20 figures | 18.7 ms |

A step must finish within 16.7 ms to run at full speed, and drawing needs time too. In the finished pile level, 10 figures ran at about 25 FPS during the fall and 44 FPS at rest.

- Run with `--frame-profile` and read the `physics` line.
- Bodies at rest go to sleep and cost almost nothing. The fall is the expensive part.
- From 100 moving parts, physics uses three threads on desktop and Android. The browser has one.
- When a step takes too long, the scene moves in **slow motion** instead of freezing.

For a level with many figures, make the number a live setting, as the pile does. You can then find the limit of each device without a rebuild.

## 8. Test it

Run with `-rate60`. Every run then takes the same steps and ends the same way on that build, so a test can compare positions. The [rigid-body tests](../../tests/test_rigid_bodies.py) and [ragdoll tests](../../tests/test_ragdoll.py) print positions from the level script and read them back.

Check each of these:

- Things rest **on** the ground, neither sinking nor floating.
- Resetting or replaying ten times leaves the actor count and memory where they started.
- The level loads a second time in the same run.
- It works in the browser as well as on desktop.

## When something is wrong

| What you see | Cause | Fix |
|---|---|---|
| Figures sink into the terrain or slide off an invisible box | The ground is a `platform` | Make it a `statplat` |
| `a rigid body needs a Mass above zero` | `Mass` is missing | Set it |
| `a rigid body needs a box with a size` | The actor's box is flat | Give the mesh thickness, or set `bounds` |
| `needs a mesh with a rig (wf_ragdoll)` when exporting | The mesh has no rig | Set `wf_pose` and `wf_ragdoll` |
| `RAGD parts must match the armature's bones` | A bone name differs | The message lists the names |
| `Too many temporary objects` | More copies than the level allows | Remove old copies or raise the number |
| `out of room for contacts`, and bodies sink into each other | Too many things touching | Spawn fewer |
| The player walks through a crate | `Physics` characters collide only with static ground for now | Design around it |
| A crate stays still in another room | Actors in an inactive room are not updated | Keep physics scenes in the active room |
| Everything moves slowly | A physics step takes more than 16.7 ms | Use fewer moving parts |
