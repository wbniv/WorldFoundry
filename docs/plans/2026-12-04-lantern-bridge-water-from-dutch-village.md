# Lantern Bridge water: take the Dutch village's

**Date:** 2026‑12‑04 · **Tier:** T3 (one level, one mesh, settled approach) · **Branch:** `lantern-bridge-water`, own worktree

Will, 2026‑12‑04: "lantern bridge level water still has seam issues. just take the one from the dutch village, including the water motion".

## Cause

`lantern_bridge/town.py:water` builds the lake from about 1000 separate 2 m quads, plus 3 m cell quads over the canal and basin. Neighbouring quads share an edge but not their vertices. The two cell sizes also meet in T‑junctions. At 25 m the device's rasteriser leaves hairline cracks between them, and the sky shows through. The Dutch village avoids this by building the water as **one** surface (`dutch_cuckoo_village/town.py:waterways`, a single board at z −0.15) with the ripples floating on it.

```mermaid
flowchart LR
    A[Today: ~1000 quads, two cell sizes] --> B[T-junctions and shared edges]
    B --> C[hairline seams on device]
    D[Dutch: one water face] --> E[no edges inside the sheet]
    A -. replace with .-> D
```

## Change

| Part | Dutch village | Lantern Bridge now | Lantern Bridge after |
|---|---|---|---|
| Water surface | one face | grid of 2 m and 3 m quads | **one convex disc face** at `WATER_Z`, radius 33 m (past the 32.5 m the grid reached) |
| Glints | 64 boards, 3 cm up | 46 quads, 4 cm up | same recipe: 3 cm up, same random scatter style, kept on `WaterGlints` |
| Motion | `WaterGlints` sways `sin(t/12)·0.13` | `sin‑rev(t/12)·0.12` | director already drives this; set to the Dutch amplitude 0.13 and period. Boat bob unchanged |

Land blocks stand above `WATER_Z` over the footprint, so the sheet shows only where the canal, basin and lake are open, as the grid did. No change to `layout.py`, the clearance checks or the timeline.

```mermaid
sequenceDiagram
    participant G as generate.py
    participant T as town.py water()
    participant D as director.py
    G->>T: build Water, WaterGlints
    T-->>G: 1 face + glint quads at WATER_Z+0.03
    G->>D: mesh indices
    D-->>D: lb-life: WaterGlints x = sin(t/12)*0.13
```

## Roofs do not meet the house tops (added 2026‑12‑04)

Will: "the roofs don't connect correctly to the tops of the houses". In `house()` the gable triangle rises from `h` with slope `rise/(d/2)`. The tile slab began 0.2 m under the wall top with a shallower pitch, so its underside floats 0.05 m over the apex and 0.16 m over the wall at the eave: a gap that shows sky.

**Fix:** the slab's underside now lies on the gable's own slope, carried out to the eave (`h − slope·over` at the edge, `h + rise` at the ridge), 0.23 m thick. The upturned eave ends start from the new eave height.

```mermaid
flowchart LR
    W[wall top at h] --> S[gable slope: rise over half-depth]
    S --> U[slab underside on that slope]
    U --> E[eave drops slope x overhang]
```

## Mockups

No UI. The visible surface is the level; renders at 12:00:00, default camera, desktop engine built in the container.

| Before | After |
|---|---|
| <img src="2026-12-04-lantern-bridge-water-from-dutch-village/before.png" width="460"> | <img src="2026-12-04-lantern-bridge-water-from-dutch-village/after.png" width="460"> |

Before: the canal texture restarts at every cell edge, and a pale strip separates the tile slabs from the walls. After: one flat sheet, and the slabs sit on the walls. The desktop render of the old level shows no hairline cracks, so the device cracks are not reproduced here.

## Verification

1. `bash wflevels/lantern_bridge/build.sh` succeeds in the worktree.
2. `python3 -m pytest tests -k lantern` passes (clearance and timeline unchanged).
3. A render of the canal and lake from the default camera shows no cracks; compare with the pre‑change render.
4. Pack the APK and look at the TV or tablet. Check the seam spots at the canal edge and the lake corners.
