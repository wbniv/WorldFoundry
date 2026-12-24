# Mirror Cove · Seasonal wildlife

**24 December 2026** · [Walden design](2026-12-22-walden-pond.md) · [Level controls](../../wflevels/walden_pond/README.md) · [Seasonal cycle](2026-12-23-walden-pond.md)

A blue jay takes the hour on ice. When the pond is open, a fish breaks the surface to the right of the dial. Fireflies gather in the reeds at dusk. Geese cross high over the sapling in spring and autumn. Floating leaves reveal the passage of a duck even after it has moved on.

## 1 · Where to look

![Autumn flight above the clock with leaves in the near water](2026-12-24-walden-seasonal-wildlife/fall.png)

**Autumn** · Seven geese fly left above XII. The V changes width while the birds beat their wings out of phase. Look just to the right of the hen for floating leaves. Ten small groups follow the current and react to the nearest adult wake.

| Height in the 960 × 540 study | Left bank | Arch and hands | Open cove on the right |
|---|---|---|---|
| Upper sky | Geese enter or depart | V passes above XII | Formation opens and closes |
| Far bank | Oak and squirrel | Keep upper cuts clear | Leave room for the train and deer |
| Waterline | Blue jay on ice at the hour | Keep pivot visible | Fish arcs and two expanding rings |
| Near water | Fireflies over roots | Counted waves and five lower marks | Wakes turn leaves beside the reeds |

The fixed eye keeps the dial whole. Keep the perch, fish and insects out of the hand sweep. Preserve the open right bank. No new branch, cabin interior, sapling drips or local ice tests. Any ice hides the duck flock. Rain impacts and diving stop at 1% coverage.

## 2 · Live controls and animation

Each row has an independent switch, enabled by default. Seasonal conditions determine when the performer appears. Leave Seasonal ice off by default. The three quarter-hour performances and clock hands keep their own schedules.

| Control | When | Motion and construction |
|---|---|---|
| Blue jay | Hourly show with ice, Parade on | A crested bird arrives, folds its wings, tilts its head on the count and leaves. The clock’s central loon stays. Share the count timing so late entry never adds a beat. |
| Fish rises | Open water | Alternate quiet rises and jumps. Bend the spine and tail in flight. Expand and fade rings at the point of entry, independently of the hour signal. |
| Fireflies | Summer dusk and night | Offset slow flights and short pulses over the reeds. Use a bright core with a soft, local halo. Keep the planar reflection path available. |
| Migrating geese | Spring and autumn | Reverse travel by season. Stagger the wing strokes, vary spacing and let the two arms of the V breathe around the leader. |
| Floating leaves | Open autumn water | Replace the single sliding sheet with drifting groups. Sample the moving adult wakes for rotation and displacement. With Wakes or Ducks off, leave only the current. |

Use the existing Blender POSE exporter and runtime joint channels for the jay, fish and geese. Reuse the fixed-eye placement helper and share repeated meshes. Keep actor gates separate from animation scratch mailboxes. Update the settings schema, Android controls, Blender preview and both packages together.

## 3 · Cooked level review

The [director](../../wflevels/walden_pond/seasonal_fauna.py) and [settings](../../wfsource/source/oas/waldensettings.oas) ship in both level packages. The standalone grew by 132 KiB. The seven geese share one exported skin and use independent joint poses. The fourteen fireflies and ten leaf groups each reuse one mesh per type. No renderer changes are required.

These are desktop GL captures at 960 × 540. Screen drift and the FPS overlay are off for pixel comparisons. The [Blender preview](../../wflevels/walden_pond/README.md#seasonal-wildlife) uses the same director samples. The [24 director tests](../../tests/test_walden_pond_settings.py) passed. The [image checks](../../wflevels/walden_pond/verify.py) sample all twelve markers and the wood between them because a missing rim can leave the markers intact.

**Winter at six** · The jay lands beside the exposed roots. The ice carries the five lower marks. The upper arch, centre loon and train keep their own schedules.

![Jay on the left bank during the frozen hour](2026-12-24-walden-seasonal-wildlife/jay.png)

**Summer** · The trout rises to the right of the dial. The next rise is shallower. Its landing rings use a separate timer from the counted hourly waves.

![Trout at the top of its leap](2026-12-24-walden-seasonal-wildlife/fish.png)

**Dusk and night** · Small translucent layers make the firefly cores brighter than their edges. Each insect pulses independently. The glow stays local to the insect and does not illuminate nearby surfaces.

![Summer dusk with fireflies on both banks](2026-12-24-walden-seasonal-wildlife/dusk.png)

![Night flight over the reeds](2026-12-24-walden-seasonal-wildlife/night.png)

**Spring thaw** · The geese travel right behind the tree canopy. Ice suppresses swimming and fish rises even while open water remains.

![Spring geese seen through the canopy](2026-12-24-walden-seasonal-wildlife/spring.png)

### Repeat the review

1. At six with ice, compare the jay against the open-water dive. Count six rings and six flashes. Repeat at midnight and enter midway through a show.
2. Follow a fish from launch through the last ring. Disable the switch mid-flight and confirm both fish and rings disappear.
3. Fade summer daylight through dusk and night. Inspect the glow against reeds and dark water. Check that the sky and clock exposure stay unchanged.
4. Compare spring and autumn flights. Inspect wing motion and the clearance over XII. Watch the leaves as a wake passes, then replay without wakes.
5. Rebuild both level files. Exercise live switches, seasonal boundaries and visibility in the exported zForth director. Use desktop captures for visual review.

## 4 · Cast1 performance

Use the [smoke study](2026-12-24-walden-smoke.md) as a reference. Run the same 1920 × 1080 main view with FPS visible, normal screen drift, Low reflections, four adult ducks, twelve ducklings, Balanced smoke, rain and a crossing every 20 seconds. Match timing across comparisons. Use autumn for the overlapping flock, leaves and fish, summer dusk for fireflies, and a separate frozen hour for the jay. Preserve the natural season gates.

Compare the busiest open-water combination with its switches off and repeat the busy case. Report FPS over time, the full run, the slowest repeatable stretch and spikes. Record the exact settings and windows. Keep device results separate from desktop image checks. Restore the release after diagnostic runs.
