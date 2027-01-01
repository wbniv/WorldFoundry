# Japanese maple

A standalone measuring scene. [Illustrated plan and captures](../../docs/plans/2026-12-31-japanese-maple.md) · [Trunk comparison and proposed settings](../../docs/plans/2026-12-31-japanese-maple-trunk.md) · [Leaf development](../../docs/investigations/2026-12-31-japanese-maple-growth.md)

The level starts with autumn foliage, seed 42 and a 120-second growth tour. The Baseline player is 1.8 units tall. Long ticks mark metres, intermediate ticks half metres and the smallest ticks tenths. The horizontal ruler spans eight metres. The upright is four metres tall. The grid has one-metre divisions and a heavier line every ten metres.

Walk with the directional controls. B returns to spawn. Hold Space to open the desktop settings. Under **View → Camera view**, **Growth tour** follows the first fork and outer branches, rises above the canopy and finishes at the measuring view. **Full tree** holds that view at any age. **Orbit** circles the tree even when growth is paused. **Follow player** tracks the walker. Returning to the tour picks up at the current age. The camera can take a moment to settle after a large seek. Switch off the player and rulers independently. Hiding the floor leaves its collision active. Tree and ruler meshes are visual guides.

**Growth** changes playback from paused through 8×. Changing Initial age seeks to that time. A seed change restarts at the selected initial age. Try **Seed 42** and **43** in Winter. The seed selects one of two prepared trunks and branching patterns. It also sets orientation and wind phase. The director mixes the two seed bytes into 256 possible phases and uses the low bit to choose the specimen. Different seeds can repeat a tree. Random seed on entry is an authored option. **Tree** switches wood, leaves, extra textured leaf sprays and sway. **Tree → Leaf colour** starts on **Autumn** and previews each season at the current age. Winter hides foliage. Leaves do not fall individually.

**View → Tree detail** switches between Garden (default) and Full at the current age and camera position. Garden is the same tree used by [Bamboo Tipper and Pond](../bamboo_tipper_pond/). It keeps the sweeping trunk, eight roots, main forks and early leaf pairs. At the ends of the branches it uses tapered faces and textured shoots. Full shows the individual leaf blades, stalks and cylindrical twigs. Switch off Leaf sprays to remove the extra fill between shoots. The inactive set stays hidden and receives no morph calls.

### Retiming the tour

Both levels share these **Growth** settings. They specify ages in seconds. Changes preserve the playback age and immediately update the pose. The growth tour follows the same timeline. The pond camera and clock remain independent.

| Stage | Default | Range |
|---|---:|---:|
| Sapling end | 10 | 1–19 |
| Branching end | 30 | 20–44 |
| Canopy end | 60 | 45–89 |

Try **Canopy end** at 75 and pause at age 45. The tree has covered one third of the interval from the branching pose to the canopy pose. Thickening and maturity stay at 90 and 120 seconds.

![Growth tour with stage endpoints set to 19, 44 and 89 seconds](../../docs/diagnostics/2027-01-02-maple-density/stages.jpg)

![Winter views of seed 42 on the left and seed 43 on the right](../../docs/diagnostics/2027-01-02-maple-density/forks.jpg)

The camera turns with each tree. Compare the bend above the low fork and the lengths of the lower limbs. Both Garden trees have 7,001 vertices at full density. To fit both in the measuring scene, Full detail uses 55,370 vertices for seed 42 and 29,850 for seed 43. The second specimen has one leaf pair per terminal twig and a single cylindrical segment per twig. These changes preserve the attachment points at all six poses.

### Isolate the foliage

On **Garden**, change these live **Tree** controls without restarting the growth tour. The pond has the same controls. **Leaves** hides every layer, and Winter hides all foliage while remembering the switches.

| Control | Default | Effect |
|---|---|---|
| Early leaves | On | Show the 14 pairs of individual blades. These stay on the tree as it matures. |
| Tip leaves | On | Show the 440 textured shoots at the ends of the twigs. |
| Leaf sprays | On | Fill gaps with another 440 shoots. |
| Shoot density | 100% | Keep 440, 330 or 220 shoots per card layer at 100%, 75% or 50%. [Compare the bank views](../../docs/diagnostics/2027-01-02-maple-density/README.md). |
| Leaf cards | Square | Choose Trimmed to remove transparent corners from both sets of textured shoots. |

Try turning **Tip leaves** and **Leaf sprays** off together to inspect the early pairs. Turn one back on to see its contribution to the crown. Switching to Full uses its own blades and twigs. Only Leaves and Leaf sprays change its foliage visibility.

[Compare six views of the crown](../../docs/diagnostics/2026-12-31-maple-foliage/index.html) or [read the cast1 measurements](../../docs/investigations/2026-12-31-maple-foliage.md). The performance runs use the moving pond camera.

The Trimmed option uses a trapezoid with the same attachment, texture scale and vertex count. It removes 18.62% of the card area before wind and perspective. The two specimens and density variants together increase the standalone file by 8.32 MiB and the pond by 4.00 MiB. Only the visible set receives pose updates. The saved Blender scene previews Square. The suffixes 75 and 50 select reduced sets. The prefix S43 identifies the second specimen. Hide GardenTips and GardenSprays and reveal TrimTips and TrimSprays to preview the other shape. The material flips the texture vertically for Blender so that both views read it from the same edge.

**Display → Mipmapping** filters the grid at a distance. The leaf cutouts keep their original texture. [Compare the two views and cast1 frame rates](../../docs/diagnostics/2026-12-31-maple/index.html).

## Rebuild and inspect

Run from the repository root with the standard level tools. Use a runtime built after the MapleSettings registration.

```sh
bash wflevels/japanese_maple/build.sh
blender --background --factory-startup --python-exit-code 1 --python wflevels/japanese_maple/check_garden.py
scripts/in-linux-container.sh scripts/build-wf-game-container.sh --out /build/maple-engine
scripts/in-linux-container.sh xvfb-run -a -s '-screen 0 1600x900x24' python3 wflevels/japanese_maple/check.py
```

The local alternative is `WF_LEVEL_BUILD_HOST=1 bash wflevels/japanese_maple/build.sh` with Blender, Pillow, the Rust tools and the matching Blender extension installed. Run the generated `wflevels/japanese_maple-standalone.iff` with the engine’s `-L` option. The desktop test writes to `build-docker/maple-evidence/`. It exercises live settings through the existing property setter and debug bridge, plus native player input. It does not navigate the on-screen form.

The generator appends selected actors from Baseline, then exports the scene. `task blend -- japanese_maple` opens it in Blender. Scrub frames 1–3601 at 30 fps. The Blender Review camera samples the [growth tour](tour.py) every half second and previews the autumn tint for seed 42. The director uses piecewise linear weights, live tints and an additive wind pose. Blender interpolates between samples and approximates the tint of the textured sprays. The wind pose is available as a shape key. The source generator owns the scene. `task blend` keeps a copy of a scene you edited when it makes a new one.

## Cast1 build

Run `bash wflevels/japanese_maple/device_apk.sh` after rebuilding the standalone level. It packs the level, invokes the opt-in Maple release variant in the Android container, checks that the bundle matches, and prints the frozen APK path. The launcher resources are tracked. Regenerate them with `python3 wflevels/japanese_maple/launcher.py` if the leaf design changes.

The separate app is `org.worldfoundry.wf_game.maple`. The coordinator knows its launcher as `japanese-maple`. Set `apk` to the frozen path. Register the replacement when the APK changes, check the queue and use a complete coordinator session.

```sh
task -d ../chromecast-coordinator chromecast:app:register APP=japanese-maple APK="$apk" ACTIVITY=android.app.NativeActivity REPLACE=true
task chromecast:queue
task chromecast:record DEVICE=chromecast-test-01 APP=japanese-maple APK="$apk" DURATION=150 ASYNC=true
```

Use the job ID the coordinator prints to watch the run and collect evidence. It cleans up at the end of the session.
