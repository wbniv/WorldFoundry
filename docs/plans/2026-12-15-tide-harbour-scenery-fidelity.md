# Tide Harbour: bring the far shore up to the concept artwork

**Date:** 2026‑12‑15 · **Level:** `tide_harbour` · **Follows:** [temples and Bangkok skyline](2026-12-15-tide-harbour-temples-skyline.html)

Will, 2026‑12‑15: "Artwork fidelity: The implemented scenery is a low-poly first pass and is simpler than the concept artwork."

## Target and starting point

| Target: the About artwork | Today: the first pass on the desktop engine |
|---|---|
| <img src="2026-11-21-tide-harbour-clock/mahanakhon-concept.png" width="430"> | <img src="../diagnostics/tide-skyline-2026-12-15/mahanakhon/20261122T095930-1280x720.png" width="430"> |

The target is the concept's shapes, proportions and colours in the level's own flat-colour low-poly style (D9 of the
[clock plan](2026-11-21-tide-harbour-clock.md)). It is not a texture pass, and it does not promise the painting's surface detail.

## What is wrong today

| Part | Today | Concept |
|---|---|---|
| Bank | Grass top at 2.2 m, below the 3.33 m highest tide, so buildings stand in the water | A stone quay with steps and jetties |
| Halls | One box and two crossed prisms, all facing the same way, twelve alike | Stacked tiled roofs with green borders, gold edges and finials, seen at three-quarter view |
| Wat Arun | Four red and green boxes and a wedge | A tall pale prang on terraces with four smaller ones |
| Chedis | Four gold boxes | A golden bell with a ringed spire |
| Trees | Dark boxes | Round green crowns, light on top |
| Skyline | Plain grey boxes taller than the temples | Blue hazed towers with floors and windows, lower than the prang, in two depths |
| Mahanakhon | Boxes of varying width | A glass tower with a pixelated cut winding round it |
| Missing | | State Tower's gold dome, Rama VIII Bridge, riverside pavilions |

## Decisions

| # | Decision | Why |
|---|---|---|
| F1 | All far-shore geometry moves to `wflevels/tide_harbour/far_shore.py` | `parts.py` keeps the foreground and the actors that move |
| F2 | Ten actors of at most three colours each, in place of three | The director can re-colour only slots 0 to 2 of a mesh |
| F3 | Facades are **flush panels of different colours**, never a panel floating in front of a wall | Android asks EGL for a 16‑bit depth buffer. With the near plane at 1 m it resolves about 0.37 m at 155 m, so the first pass's 0.05 to 0.18 m overlays can flicker |
| F4 | Faces no camera position can see are dropped at build time | The camera stays inside a known box; dropping them is invisible and cuts the cost by about half |
| F5 | A new colour kind, `haze`, mixes a colour towards the horizon by distance | The far towers take the sunset's orange and the night's blue, like the sky behind them |
| F6 | The bank rises to 4.6 m | Above the highest tide, level with the pier deck |
| F7 | Windows are lit at night in a few towers, houses and halls, using the existing `lit` kind | "Restrained windows at night" in the parent plan |
| F8 | `Temples` and `Skyline` keep their meaning: each hides its own actors. The prang belongs to the bank and stays | Same as the first pass |
| F9 | The moon's arc rises to 50 m, from 30 m | At 30 m it ran at the height of the towers: they hid its centre in 33 to 36 of 71 samples of a night (29 to 30 with the first pass) and the clock tower hid it in 8 more. At 50 m it is 17 to 19 and 1. The moon's place makes no astronomical claim (D12 of the clock plan) |

No engine change and no new setting.

```mermaid
flowchart LR
  A["far_shore.py<br/>solids by colour"] --> B["drop faces no<br/>camera can see"]
  B --> C["parts.py<br/>actors and slots"]
  C --> D["forth.py<br/>re-colour words"]
  C --> E["Blender build<br/>.lev and .iff"]
  D --> E
  E --> F["tide_harbour-standalone.iff"]
  F --> G["desktop captures<br/>day, dusk, night, wide"]
  F --> H["Clocks APK<br/>cast1 frame rate"]
```

## Result

| Before | After |
|---|---|
| <img src="../diagnostics/tide-skyline-2026-12-15/mahanakhon/20261122T095930-1280x720.png" width="430"> | <img src="../diagnostics/tide-scenery-fidelity-2026-12-15/day.png" width="430"> |

Dusk, night, 21:9, board-off and settings-off pictures: [verification record](../diagnostics/tide-scenery-fidelity-2026-12-15/README.md).
The far shore is 10,584 faces (19,812 triangles) after the hidden ones are dropped.

## Verification

1. `task test-tide-harbour` passes, with new tests: no two near-parallel far-shore faces closer than the 16‑bit depth step, no visible face dropped, every primitive wound outward, the quay above the highest tide, coverage of every view at 4:3, 16:9 and 21:9.

   ```text
   $ task test-tide-harbour
   .................sss.................................................... [ 85%]
   ............                                                             [100%]
   81 passed, 3 skipped in 155.94s (0:02:35)
   ```

   **PASS.** The three skips are sun checks at times the sun is out of frame (`test_tide_harbour_timeline.py:251`).

2. `task check-tide-harbour` passes: the director still agrees with the model, and both settings still hide their actors.

   ```text
   $ scripts/check-tide-harbour.py --compare --options
   2026-11-21T10:08:22 : 122 actors; settings answered 15; worst position 0.144 mm (panel_drum_0_h10/3011)
   ... 116 comparisons, worst position 0.353 mm
   PASS
   ```

   **PASS**, after a fix to the check. It first failed on the 70 hidden krathongs, as it did on the unmodified level (`a1919ddd4`) by the same 191.019 mm: it compared positions the model does
   not simulate. [Log](../diagnostics/tide-scenery-fidelity-2026-12-15/engine-check.txt).

3. Desktop captures on the real engine: day with the board left and right, dusk, night, board off, 21:9, Temples Off and Skyline Off. Compare the day view with the concept.

   **PASS.** Nine captures in the [verification record](../diagnostics/tide-scenery-fidelity-2026-12-15/README.md); compared with the concept under Result.

4. cast1, Release, short windows: at least 30 FPS median by day and by night, compared with the first pass.

   | Scene | First pass, median FPS | New, median FPS |
   |---|---|---|
   | Day (4 launches each) | 47.5 | 43.9 |
   | Night (3 launches each) | 48.4 | 41.4 |
   | Festival night, 30 krathongs (1 launch each) | 40.7 | 34.1 |
   | Festival night, 70 krathongs, the maximum (2 launches each) | 28.6 | 25.9 |

   **PASS by day and by night.** A festival night at the 70-krathong maximum is below 30, as it already was with the first pass.
   [Every launch](../diagnostics/tide-scenery-fidelity-2026-12-15/README.md#frame-rate-on-cast1).

### Checklist

- [x] Tests: 81 passed, 3 skipped
- [x] Engine check: every time and setting passes, after fixing the check's krathong comparison
- [x] Captures and comparison with the concept
- [x] cast1 frame rate, before and after: 20 launches
- [x] Docs: the parent plan's status, `TODO.md`, the plan index, the first pass's record
- [x] Commits, worktree removed

## Not in this plan

The foreground (pier, houses, boats, clock tower), the sky bands and clouds, and the water: the About artwork paints those in more detail too, but this request is about the temples and the skyline.
