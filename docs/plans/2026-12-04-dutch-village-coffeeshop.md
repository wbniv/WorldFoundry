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
| Blade sign | `Coffeeshop` | `spar` bracket from the right wall; a 0.36 m green board hung beneath with a cream leaf emblem (a flat `prism_xz` polygon) and the word COFFEESHOP as `board` letters |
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
