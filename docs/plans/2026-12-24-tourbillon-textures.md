# Painted textures for the Triple-axis Tourbillon

**Status:** built 2026‑12‑24 on branch `tourbillon-textures` (worktree `.worktrees/tourbillon-textures`), shipped 2026‑12‑25 with the Codex set in the full WF Clocks pack on cast1 and cast2; the Pixel’s install is queued until it reconnects. To be replaced if the [runtime lighting study](2026-12-25-tourbillon-runtime-lighting.md) succeeds. · **Asked:** "put texture maps on the device, replicating as closely as possible the concept artwork"

## What changed

The clock was flat colours on thin tubes, so a texture had nowhere to show. Every surface is now a painted texture on a face big enough to carry it, in the [concept picture](2026-11-24-triple-axis-tourbillon/concept-mockup.png)'s colours.

[![The concept picture beside the engine](2026-12-24-tourbillon-textures/compare.png)](2026-12-24-tourbillon-textures/compare.html)

![Engine captures by day and by night](2026-12-24-tourbillon-textures/engine.png)

| Part | Before | Now |
|---|---|---|
| Three rings | Two thin rails and ribs | A flat band: brushed metal, polished bevels, open slots or holes, and a ruby in a gold setting at every pivot |
| Wheels | Tubes and bars, about 48,000 vertices | Painted discs with teeth, spokes and hubs; the gaps are open |
| Balance | Tubes and 100 little bars | A gilt wheel with timing screws, three arms and a blued hairspring |
| Dial | Three flat colours | A sunburst face, gold batons, a minute track and a gold bezel, with a drum behind it |
| Base | A dark slab | Black leather sides with a brass belt; a brushed slate top with a brass border, a sunk well and screws |
| Arms | Plain bars with a ball on top | Brushed brass with two sunk panels, and a round cover over each bearing |

Counted in the built level files, sky included, the scene went from 59,798 triangles and 36,940 vertices (`1802323e4`) to 11,664 triangles and 16,043 vertices. The simpler shapes, not the textures themselves, made it faster: the processor's work fell from about 50 ms a frame to 9 ms ([measured on cast1](2026-12-25-tourbillon-runtime-lighting.md#results-of-phases-0-and-1)). An earlier version of this line said 90,000 vertices to 8,300; that counted the generator's meshes before the exporter shares their vertices, without the sky.

## The textures

![The fourteen painted textures, holes in magenta](2026-12-24-tourbillon-textures/texture-sheet.png)

[`textures.py`](../../wflevels/triple_axis_tourbillon/textures.py) paints all fourteen with numpy from one seed, so the build is repeatable and nothing is drawn by hand. The engine has no highlights of its own, so bevels, lips and shadows are painted in. The colours are sampled from the concept picture and lifted to daylight, because the engine's lights darken them again.

```mermaid
flowchart LR
    C["Concept picture<br/>colours sampled"] --> T["textures.py<br/>14 textures"]
    J["joints.py<br/>faces and their<br/>texture corners"] --> G["generate.py"]
    T --> G
    G --> A["Textile atlas<br/>1024 x 1024 page"]
    G --> L["Level meshes"]
    A --> E["Engine"]
    L --> E
```

Slots, holes and the gaps between spokes are **holes in the texture** (alpha 0, drawn with the engine's existing cut-out material), not geometry. No engine change, and no new setting.

## Decisions for you

| I did | Because | If not |
|---|---|---|
| **Rebuilt the surfaces as flat bands and discs.** | A texture cannot show on a tube three pixels wide. The joints, radii and motion are unchanged, and the joint tests still pass. | Keep the tubes; then only the base, arms and dial gain much. |
| **Painted the textures in code.** | Repeatable, and tied to the model's sizes so round things stay round. | Have Codex's image generator render them, as for the Advent calendar. |
| **Kept the starry sky,** not the concept's workshop. | You liked the sky, and the first plan said not to add the workshop. | A workshop backdrop is a separate job. |
| **Left the shapes of the base and dial alone.** | You asked for textures. In the concept the base is taller and the dial is set into its front. | A second pass on the base's shape. |

## Files

| File | Change |
|---|---|
| `wflevels/triple_axis_tourbillon/textures.py` (new) | The fourteen textures. `python3 textures.py sheet.png` writes the contact sheet. |
| `wflevels/triple_axis_tourbillon/joints.py` | Bands, discs, wheels, arms, base and dial as faces with texture corners. Joints and rotations untouched. |
| `wflevels/triple_axis_tourbillon/generate.py` | One material a texture; corners kept one texel inside each texture. |
| `wflevels/triple_axis_tourbillon/textile.flags` | Perm page 512 × 512 → 1024 × 1024. |
| `tests/test_tourbillon_textures.py` (new) | See Verification. |
| Level files | Rebuilt. |

## A second set, painted by Codex

**This is the set that ships.** It was made on branch `tourbillon-textures-codex`: the same clock, with the fourteen textures repainted by Codex's image generator at its highest effort, to the same sizes and layouts. They are the `<name>-source.png` files beside the generator; `generate.py` takes the colour from them and keeps the code's own holes, so the cut-outs still fit the faces. Codex's own view: the dial, the ruby settings, the large brass wheel and the bearing covers gained most, the two smallest wheels and the plain brass least.

![Codex's fourteen textures, holes in magenta](2026-12-24-tourbillon-textures/codex-sheet.png)

![Code-painted on the left, Codex on the right, in the engine](2026-12-24-tourbillon-textures/codex-engine.png)

## Test pack

`task build-clocks-tourbillon-test-apk` builds a WF Clocks pack with three entries: **Tourbillon, this tree** (under the real level name so its settings work), **Tourbillon, untextured** (commit `1802323e4`, at its defaults) and **Tourbillon, code-painted textures** (commit `ad17493c7`, at its defaults). It uses the shipped app's package, so it replaces the full pack on a device until that is installed again.

## Docs

[Painted textures made in code](../howto/painted-textures.md) and [parts that turn inside turning parts](../howto/nested-rotations.md) are new HOWTOs; the level has a [README](../../wflevels/triple_axis_tourbillon/README.md); the [level guide](../level-building.md), the [math words](../forth-math-words.md) and the [sky HOWTO](../howto/cuckoo-clock-village/day-night-and-sky.md) point to them.

## Verification

1. `python3 -m pytest tests/test_tourbillon_textures.py`: textures are powers of two, repeatable, never black where solid; only the cut-out ones have holes; band tiles end on a jewel; every face stays inside its texture.

    ```console
    $ python3 -m pytest -p no:cacheprovider -q tests/test_tourbillon_textures.py
    6 passed in 12.26s
    ```

    **PASS**

2. `python3 -m pytest tests/test_tourbillon_joints.py`: the joints, clearances, one-piece checks and the director still pass on the new surfaces.

    ```console
    $ python3 -m pytest -p no:cacheprovider -q tests/test_tourbillon_joints.py -k "test_joints or clearance or director or class"
    7 passed, 8 deselected in 39.09s
    $ python3 -m pytest -p no:cacheprovider -q tests/test_tourbillon_joints.py -k one_piece
    8 passed, 7 deselected in 71.57s (0:01:11)
    ```

    **PASS** (run as two halves in parallel; 15 of 15).

3. The other tourbillon and clock tests still pass.

    ```console
    $ python3 -m pytest -p no:cacheprovider -q tests/test_triple_axis_tourbillon.py tests/test_tourbillon_sky.py
    15 passed in 39.94s
    $ python3 -m pytest -p no:cacheprovider -q tests/test_clocks_settings_forth.py tests/test_clock_time_of_day.py
    47 passed in 150.12s (0:02:30)
    ```

    **PASS**

4. Desktop engine: `capture_pc.py` at five times by Day and three at Night, and `rollover_pc.py`.

    ```console
    verified 00:00:00
    verified 00:00:37
    verified 00:00:15
    verified 00:00:37
    verified 10:08:22
    verified 00:00:15
    verified 00:00:37
    verified 10:08:22
    rollover crossed in 10 samples, at cycle seconds [344.5, 346.4, 347.7, 349.7, 352.1, 353.7, 355.2, 357.2, 359.0, 1.0]
    ```

    **PASS.** The slots and holes are open, and the jewels sit on the pivots (pictures above).

5. cast1, three launches: frame rate against 17.9 to 18.3 fps before.

    ```console
    $ task chromecast:profile DEVICE=chromecast-test-01 APP=clocks APK=clocks-tourbillon-test-3d90d39b.apk   (LEVEL alternated)
    J-002906c1eaed textured    fps 37.84  p50 33.4 ms
    J-c16f041a921e untextured  fps 18.12  p50 50.1 ms
    J-bd12d52d11e8 textured    fps 36.54  p50 33.4 ms
    J-281a0a92cf8c untextured  fps 18.00  p50 50.1 ms
    J-a1c5467d63bc textured    fps 46.88  p50 16.7 ms
    J-25ef9b8f026b untextured  fps 18.24  p50 50.1 ms
    $ task chromecast:profile DEVICE=chromecast-test-01 APP=clocks APK=clocks-tourbillon-test-8d328f6e.apk   (LEVEL triple_axis_tourbillon_codex)
    J-ef55c5527161 codex       fps 32.66  p50 33.4 ms
    J-68a81e27fa5a codex       fps 43.69  p50 16.7 ms
    J-ff99282a5128 codex       fps 34.73  p50 33.4 ms
    ```

    **PASS:** 36.5 to 46.9 fps painted against 18.0 to 18.2 fps untextured, in the same pack with the runs alternated; Codex's set 32.7 to 43.7 fps. The spread between launches is the frame time moving between two and three display frames. Installs verified by hash on cast1, cast2 and the Pixel.

6. On the TV: it looks like the concept picture. That is your call.

    Will, 2026‑12‑25: "for the bundle, ship the codex version until we've developed a real runtime replacement".

    **PASS:** your call. The full pack on cast1:

    ```console
    $ task chromecast:profile DEVICE=chromecast-test-01 APP=clocks APK=clocks-full-47c5293a.apk LARGE_APK=336182131   (LEVEL triple_axis_tourbillon, ×3)
    J-67e8dd8f0c41 installed 47c5293a  fps 43.50  p50 16.7 ms
    J-36d4a45089dd installed 47c5293a  fps 49.48  p50 16.7 ms
    J-4ed384cdff3d installed 47c5293a  fps 50.10  p50 16.7 ms
    ```

    <img src="2026-12-24-tourbillon-textures/shipped-cast1.png" width="700">

    Still up on cast1 after the computer’s reboot at 00:40 on 2026‑12‑25, at 30.5 fps in the
    [captured frame](../diagnostics/chromecast-capture-J-968752fefb31/screenshot.png); the saved clock choice was the Codex set.

**Not verified:** the look in motion (cut-out edges can shimmer when small, because cut-out textures have no mipmaps); OpenGL ES.

### Checklist

- [x] **Tests.** 6 new, 15 joint tests, 62 other tourbillon and clock tests.
- [x] **Baseline failures.** None in the tests run.
- [x] **Generated files.** The tourbillon level files only.
- [x] **Real target.** cast1: nine launches across the three versions, then three of the full pack.
- [x] **Evidence.** Output under steps 1 to 4, pictures beside this plan.
- [ ] **Shared state restored.** The full pack (`47c5293a`) is back on cast1 and cast2, checked by hash, and cast1's clock is Random again. The Pixel still has the test pack: its install (J‑750dce57f506) waits for it to reconnect.
- [x] **Docs.** This plan, two HOWTOs, the level's README and pointers from three guides.
- [x] **TODO.** `[verify T3]`.
- [x] **Commits.** Merged into `2026-new-level`. Moon Lantern had borrowed this level's `brass-source.png`, which the Codex set replaced; it now has its own copy (`ec41cb453`).
- [x] **Cleanup.** Both worktrees and branches removed after the merge.
