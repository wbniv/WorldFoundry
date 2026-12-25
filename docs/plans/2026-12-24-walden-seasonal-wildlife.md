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

The seven matched on/off comparisons passed, including both the fish and its rings, and dusk and night fireflies. Run `python3 wflevels/walden_pond/verify.py --out /tmp/walden-review --seasonal-only` after building. Autumn, winter and summer Blender files reopened with the expected actors. The autumn preview also passed the canopy, water and timed flight checks after reopening.

### Repeat the review

1. At six with ice, compare the jay against the open-water dive. Count six rings and six flashes. Repeat at midnight and enter midway through a show.
2. Follow a fish from launch through the last ring. Disable the switch mid-flight and confirm both fish and rings disappear.
3. Fade summer daylight through dusk and night. Inspect the glow against reeds and dark water. Check that the sky and clock exposure stay unchanged.
4. Compare spring and autumn flights. Inspect wing motion and the clearance over XII. Watch the leaves as a wake passes, then replay without wakes.
5. Rebuild both level files. Exercise live switches, seasonal boundaries and visibility in the exported zForth director. Use desktop captures for visual review.

## 4 · Cast1 performance

**The three active autumn features together cost about 1.30 FPS over a minute.** The strongest recurring slowdown was at 36–41 seconds in both autumn runs. Summer dusk had the lowest sustained FPS. None of the five runs held 30 FPS throughout.

![Cast1 presented FPS over sixty seconds for five runs](../diagnostics/walden-seasonal-2026-12-24/fps.svg)

| Cast1 at 1920 × 1080 | Average FPS | Slowest 5 s, FPS | Train phase 4–9 s, FPS | Worst gap, scanlines | Job |
|---|---:|---:|---:|---:|---|
| Autumn, geese + fish + leaves | 27.85 | 24.6 at 36–41 s | 26.79 | 5,625 at 41.88 s | J‑43a658cab2d1 |
| Autumn, all three off | 29.09 | 27.6 at 11–16 s | 28.27 | 4,500 at 11.45 s | J‑0c51ba5a8a05 |
| Autumn, repeat | 27.74 | 24.2 at 36–41 s | 26.87 | 6,750 at 38.56 s | J‑6ebc1b5182b7 |
| Summer, fireflies + fish | 26.72 | 25.4 at 0–5 s | 25.57 | 5,625 at 24.84 s | J‑77350a9895cf |
| Winter, ice + jay in Review | 29.36 | 28.6 at 18–23 s | 29.33 | 4,500 at 21.07 s | J‑7a24abea4c41 |

Scanlines are normalized equivalents at 59.94 Hz and 1,125 scanlines per refresh. The measurement uses gaps between presented frames. It does not measure physical scanout.

**Two clocks affect the comparison.** The wildlife follows elapsed scene time. The train follows wall time. Both autumn repeats started within half a second of the same train phase. The control started about seven seconds later in the train cycle. Its 29.6 FPS at 36–41 seconds includes this timing difference. To compare the train directly, align each complete wall second modulo 20 and pool the crossing passes. The slowest recurring five-second phase across both autumn runs was 4–9 seconds. There, enabling all three features cost about 1.44 FPS. The earlier smoke study’s 3–8 second window gave 27.00 FPS in both enabled runs and 28.47 FPS with the switches off.

**Next test** · Isolate the seven animated geese first. Repeat the 36–41 second window with only Migrating geese toggled and match the train phase. Then isolate the summer fireflies. No individual feature cost can be inferred from these grouped runs. Use the original presentation timestamps for the worst gaps. The one-second chart smooths them out.

### Reproduction

Use the [coordinator procedure](../diagnostics/walden-ceiling-2026-12-24/README.md#method-and-reproduction) with [prepare.py](../diagnostics/walden-seasonal-2026-12-24/prepare.py) and [analyze.py](../diagnostics/walden-seasonal-2026-12-24/analyze.py) in `docs/diagnostics/walden-seasonal-2026-12-24`. Build from `67f4af7fb`. Run fall1, bare1, fall2, summer1 and winter1 in order. Each label’s last digit is the run number. The diagnostic APK uses four entries in one build, preserving the release native libraries. Each entry selects live field defaults in a scratch copy of the level. The normal level retains its original season, lighting, duck count and train schedules.

Each foreground run used Pan + zoom, visible FPS, the hidden settings panel, Low reflections, Dusk, Rain, Balanced smoke, steam, train reflection and a crossing every 20 seconds. Open water had four adults and twelve ducklings. Seasonal ice in Winter hides the flock, surface impacts and fish. Review repeats the jay and quarter-hour visitors, so the winter row represents a different workload. Each run warmed up for 15 seconds before 60 seconds of measurement. All five passed the viewport, package, foreground and sampling checks with thermal status zero.

[Second-by-second FPS](../diagnostics/walden-seasonal-2026-12-24/fps.csv) · [Train phases](../diagnostics/walden-seasonal-2026-12-24/phase.csv) · [Presentation timestamps and device records](../diagnostics/walden-seasonal-2026-12-24/measurements.json)

The coordinator verified the full 27-clock release after the sweep in J‑e0c0cd4fcd6c. Other tests used diagnostic builds on Cast1 between these runs. The seasonal update is in the repository and the diagnostic package. It awaits a full bundle release.
