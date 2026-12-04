# Dutch village: add a coffeeshop

**Date:** 2026‑12‑04 · **Tier:** T3 (one level, settled design) · **Level:** `wflevels/dutch_cuckoo_village` (Tulpenkade)

Will, 2026‑12‑04: "add coffeeshop to dutch village", then, when I first read that as a café: "not a coffee house, a coffeeshop. something which is totally legal and normal". So this is the Dutch kind of coffeeshop, a licensed shop of the sort every Dutch town has. It is drawn the way a passer‑by sees it from the street: a sign, a leaf emblem, a menu board, a bicycle outside. Nothing is shown being used, so there is no smoke; the only steam comes from a coffee cup. Smoke wisps would be one more small animated mesh if you want them.

[![Coffeeshop mockup](2026-12-04-dutch-village-coffeeshop/coffeeshop.png)](2026-12-04-dutch-village-coffeeshop/coffeeshop.html)

## Where it goes

The front quay row is `rows[0] = (y −0.22, x = −10.7 … 4.29)` in `town.py:build`. House number 3 (`x −4.08`, width 1.38, height 2.31, a stepped gable) stands beside the bridge landing, one gap away from the footbridge at x −5.9. That is the natural corner: people walk off the bridge straight onto its terrace.

Its front wall is at `y −0.995` and the quay edge is at `y −1.70`, so the terrace is 0.7 m deep. Tables are 0.28 m across, in scale with the 1 m figures. The bollard at (−2.9, −1.38) is clear.

**Keep the house.** Its mesh `Gable03` stays where it is, so actor indices, the lit-pane stagger and `actor-map.json` do not move. The coffeeshop is *added around it* in two new meshes.

```mermaid
flowchart LR
    B[build: rows loop] --> G[Gable03<br/>house unchanged]
    B --> K[Coffeeshop<br/>static dressing]
    B --> S[CupSteam<br/>animated]
    K --> A[awning, tables,<br/>chairs, sign, board, pots]
    S --> D["director: rise loop"]
```

## What gets built

| Part | Mesh | Recipe |
|---|---|---|
| Awning | `Coffeeshop` | 11 slats of 0.25 m, red and cream, sloping from 1.15 m down to 1.00 m, projecting 0.55 m; the weigh house's slat loop, rotated |
| Terrace | `Coffeeshop` | two `column_z` tables (r 0.14, brass top), four `board` chairs, one cup (`cylinder_y`) |
| Fascia sign | `Coffeeshop` | a green board above the awning, a cream leaf emblem and the word as a row of letter bars. **Changed from a hanging blade sign:** the neighbouring house starts 0.2 m from this one's right wall, so a blade sign would have cut into it |
| Menu board | `Coffeeshop` | an A‑frame of two `board`s in `dark` with `cream` chalk lines |
| Bicycle | `Coffeeshop` | two thin `cylinder_y` wheels, a frame of `spar`s, leaning on the wall by the door; the most Dutch detail in the plan |
| Planters | `Coffeeshop` | two `oak` boxes with the village's tulip ellipsoids in `red` and `yellow` |
| Steam | `CupSteam` | three small cream ellipsoids above the table cup; each rises 0.22 m and fades by scale over a 3 s loop, offset by a third |
| Window glow | existing `LitWindows` | already comes with `house()`; no new visibility actors |

No new material keys (the atlas has a fixed 8‑column layout), no new settings object (an engine‑permission change), no new VRAM textures.

```mermaid
stateDiagram-v2
    [*] --> Day
    Day --> Evening: lit-window stagger on
    Evening --> Night
    Night --> Day
```

Steam loops at all hours, as the weigh house's balance and the barge do. Window glow follows the village's existing day/night stagger, so the coffeeshop lights up with its neighbours.

## Risks and checks

- **Camera clearance.** The build samples every Journey leg against the mesh. The awning (1.0–1.15 m up, 0.55 m out) is low enough that the quay‑level legs must clear it; the build fails loudly if not, and I would move the awning rather than the route.
- **Frame budget.** About 1 500 triangles, one extra animated mesh. Cast1 has its budget pass for Dutch Cuckoo Village; re‑measure after the change.
- **Winch.** House 3 is taller than 1.7 m and so carries a hoist; keep it, it suits a shopfront loft.

## Verification

1. `bash wflevels/dutch_cuckoo_village/build.sh` succeeds, including the camera clearance check.
2. `pytest -q tests/test_dutch_cuckoo_village.py` passes.
3. `python3 wflevels/dutch_cuckoo_village/capture.py build-docker/coffeeshop 10:00:10 18:00:08` in the container engine: the awning, tables and sign are visible at 10:00 and the windows glow at 18:00.
4. A still capture shows steam above the table cup; two captures a second apart show it at different heights.
5. Profile on cast1 or the tablet: frame time unchanged within noise.

## Result (2026‑12‑04, branch `dutch-coffeeshop`)

Built with `build.sh` (camera clearance check passed) and `pytest -q tests/test_dutch_cuckoo_village.py` (2 passed). Captures from the container engine, default Journey, rain on:

| 10:00:10 | 18:00:08 |
|---|---|
| <img src="2026-12-04-dutch-village-coffeeshop/built-10-00.png" width="460"> | <img src="2026-12-04-dutch-village-coffeeshop/built-18-00.png" width="460"> |

The coffeeshop is the yellow house left of the clock tower with the red and cream awning. The original Journey passed too far away to read the sign.

## Journey adjusted (2026‑12‑04)

A new knot after the landing, `(−3.30, −4.10, 2.90)` looking at `(−4.05, −1.00, 0.95)`, takes the camera low over the canal and 3 m from the coffeeshop's awning, then on towards the footbridge as before. The build's clearance check passes (1.22 m minimum eye distance, all near‑plane samples clear). The lap now has 11 legs, so each leg is a little shorter. The coffeeshop pass falls about 20 s into each 219 s lap (10:00:44 on the first).

<img src="2026-12-04-dutch-village-coffeeshop/journey-close-10-00-48.png" width="700">

Awning, leaf sign, terrace tables and the tulip planters read clearly. The bicycle sits behind the left planter and the steam is too small to see at this distance; the cast1 profile is still to do.

## Leaf signs (2026‑12‑04)

Will: "i thought there was going to be a leaf sign". The first leaf was two small ellipsoids and read as a ring. It is now a cream disc with a seven‑finger leaf (seven thin triangles and a stem), on the fascia and again on a flag sign hanging from an arm off the landing‑side wall, so it reads from the bridge and the canal. Clearance check unchanged (1.22 m).

<img src="2026-12-04-dutch-village-coffeeshop/journey-close-leaf.png" width="700">

## More bicycles and a mill fix (2026‑12‑04)

Will: "seems like there should be more bicycles, too (dutch style bikes, ofc)". A `bicycle()` helper builds an *omafiets*: ring wheels, a low step‑through frame, upright handlebars, saddle, mudguards, rear rack, kickstand, and a front crate on some. It is drawn 1.35 times its real proportion because the village is toy scale and the first, true‑size bikes read as scribbles on the paving. Seven bikes in one static `Bicycles` mesh: two at the coffeeshop's landing wall, one at the east quay lamp post, two in the courtyard and by the pump, two in front of the weigh house. Brighter frames (yellow, red, cobalt, green) so they show against the pavement. A bike by the quay's west lamp post was dropped: it overlapped the coffeeshop's terrace table.

<img src="2026-12-04-dutch-village-coffeeshop/bikes-square.png" width="700">

The same pass moved the polder mill south: its gallery ran 0.17 m into the back‑row house at x 9.8 (Will: "windmill directly in front of the house, perhaps even touching it"). The first move, to y 1.13, still left only 0.27 m ("still seems rather close ... when you have space in front of it"), so it now stands at y 0.45, centred in the free strip between the quay edge and the house: 0.96 m from the house and 1.03 m from the quay edge.

## Roof texture tiling (2026‑12‑05)

Will: "adjust tiling on roof textures; shingles/tiles present too big". Each roof texture covers 2 m of roof from a 256 px atlas tile, so a pantile or slate course looked large against 0.64 m figures. `house_textures.build_atlas` now repeats each roof texture 2×2 inside its tile (`ROOF_REPEAT = 2`), so shingles and tiles are half the size at the same texel density per metre. Walls are unchanged. The textures are tileable, so the repeats show no seams. If 2 is still too coarse, 3 is possible at the cost of sharpness (85 px per repeat).
