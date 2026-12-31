# Bamboo Tipper and Pond · A seamless sky, a lantern at twelve and bamboo groves

**Implemented · 31 December 2026 · `ea7be0623` and `0014f75f2`**

[Compare the finished views and cast1 frame rates](../diagnostics/2026-12-31-pond-sky/index.html)

![The new bank and misty hills from the tipper](../diagnostics/2026-12-31-pond-sky/tipper.jpg)

The level geometry uses 48 meridians and 11 latitude bands, with 960 triangles in the active sky. The original design study below shows the denser proposal. Three 1024 × 256 panoramas share a 1024 × 1024 permanent page with the surface textures. The comparison settings preserve the old backdrop, inset sun and bamboo row.

[Turn the wireframe, scrub the camera path and try the bamboo controls](2026-12-31-pond-skydome/index.html)

The garden should feel like a clearing in a larger landscape. Leave a gap between two stands of bamboo so the stone lantern reads as twelve against distant mist. Keep the floating paper lantern easy to follow as it crosses the water.

![Cutaway of the proposed sky, garden and camera path](2026-12-31-pond-skydome/orbit.png)

## 1 · Carry the landscape below the horizon

In `wflevels/bamboo_tipper_pond/generate.py`, the current GardenBackdrop is a single rectangle at y = 18 m. The moss floor is a 60 m square. Both have edges. The camera travels up to 13.34 m from the pond centre and ranges from 3.58 to 10.06 m high over one 60-second Slow lap.

**Wide view, 0 seconds.** Even the top centre of the frame looks down 12.2°. Paint a continuation of the garden below eye level so the steepest view catches treetops and mist.

![Wide camera section with downward top ray](2026-12-31-pond-skydome/wide.png)

**Tipper view, 30 seconds.** The upper ray now reaches 5.2° above horizontal. Let the viewer see a ridge through the bamboo, with a second, softer ridge behind it.

![Tipper section with upward top ray](2026-12-31-pond-skydome/slice.png)

- Use `wflevels/clock_common/sky_dome.py` for an inward-facing, closed sphere. Start with 34 m radius, 64 segments and 24 latitude bands. Follow camera translation while holding compass bearings fixed. The cutaway in the drawing is for inspection only.
- Wrap a continuous panorama of cedars, foothills and cloud around the viewer. Match the first and last columns, blend the join with `_seamless`, soften the zenith and use `_flat_nadir` beneath the garden. Keep sharp landmarks away from the poles. Check the join through mip transitions.
- Anchor the near bank in world space. Replace the square outline with an irregular moss rise roughly 9–12 m out, scattered low shrubs and a sloping outer skirt. Extend the skirt beneath every exposed sightline, especially where the high camera passes outside the rise. Avoid a visible circular wall.
- Match Time of day with pale morning mist, warm dusk ridges and a moonlit night silhouette. Inspect the shared day and night textures at 1024 × 256 and warm at 512 × 256 against the pond’s 512 × 256 permanent page. Check packing and actual exported resolution before resizing anything. Retain mipmapping. Avoid drawing hidden layers where the current visibility controls allow it.

## 2 · Put twelve on the dry rim

![Original concept showing a stone lantern on the bank and paper lantern on the water](2026-11-24-bamboo-tipper-pond/concept-mockup.png)

Use the concept’s broad, mossy roof, pierced windows and carved stone pedestal. Place the lantern on the clock’s **+Y axis** so the twelve position stays exact, even though the concept frames it to the left.

![Proposed dial and measured stone lantern elevation](2026-12-31-pond-skydome/dial.png)

Remove the gold sun marking from the inner stone. Keep all twelve stones plain at radius 4.20 m. Seat the lantern at (0, 5.12) m on a level rim stone. A 0.38 m base half-width leaves 4 cm of dry clearance beyond the 4.70 m water radius. Start with a 0.84 m roof span and 1.68 m total height. Adjust the seat and silhouette after checking the noon alignment.

Let recessed amber panes glow softly at dusk and night. Use a prelit surface initially to keep the moving paper lantern the brightest light. Keep **Lantern light** attached to the floating hour hand at radius 3.55 m. Preserve the koi minute path at 2.85 m and the hourly tipper motion.

## 3 · Grow a grove in clusters

[Try the two proposed sliders](2026-12-31-pond-skydome/index.html#groveControls). The dots below come from the project’s seeded scatter helper. The current grove has 15 stems in a jittered row. The proposed default keeps the same count and opens gaps between groups.

![Seed 42 with five clusters of three stalks](2026-12-31-pond-skydome/grove.png)

| Live Pond setting | Proposed range | Default | Visible result |
|---|---|---|---|
| Bamboo clusters | 0–8 | 5 | Reveal groups on alternating banks. Zero clears the grove. |
| Stalks per cluster | 1–6 | 3 | Fill each visible group from the centre outward where practical. |

**Placement.** Borrow the independent random streams and irregular patches from [Planted Tank](2026-10-03-aquatic-plant-clumps-and-poster.md). Follow `wflevels/faery_garden/planting.py` for inclusion polygons, exclusions, support checks and interleaving beds. Use `wflevels/scatter.py` twice.

1. Reserve the water, the lantern sightline, maple roots, tipper sweep and camera route. Place four centres per bed with a 0.68 m footprint radius and 0.45 m gap. Verify dry support across the footprint. Interleave left and right so sparse settings keep both banks in play.
2. Inside each group scatter six stalks in a 0.65 m patch with 0.11 m root radius and 0.05 m gap. Use separate seed keys for bed, cluster and stalk appearance. Check the mature lean and leaf spread against the reserved views. Fail generation with a placement count if capacity falls short.
3. Generate the full stable pool once. Show a stalk when both its zero-based cluster and stalk indices are below their respective settings. Changing one slider preserves all surviving roots, shapes and the maple seed. Use the existing visibility mechanism and update on setting changes. Check actor and draw cost before accepting the 48-stalk maximum.

**Shape.** Vary height around the existing 3.4–5.6 m range. Mix slim young culms with taller tapered stems, subtle outward lean, raised node rings and short branches above the midpoint. Turn narrow drooping leaf sprays around each culm to break the current flat, alternating fans. Keep gaps through the lower stems. The working bamboo tipper and supports stay independent of both sliders.

**Integration.** Add the two counts plus independent **Sky dome** and **Rim lantern** switches to `bamboopondsettings.oas` and regenerate the settings schema. Default both art switches on. Keep the current backdrop and marked stone available for matched comparisons during development. Preview the same meshes, camera and lighting in Blender, with planting guides wire-only. Scope the work to level generation, assets, scripts and established settings. Discuss any required engine changes separately before editing.

## Verification · Capture the same views after each phase

**Cast1 PASS · 1080p.** [FPS over time and both full runs](../diagnostics/2026-12-31-pond-sky/index.html) show the default at 29.03 FPS after cutting shrub overlap, up from 25.32. The 11–16 second window rose from 19.9 to 25.3 FPS. Keep 5 × 3 as the default. At 8 × 6 the average fell to 24.79 FPS. The benchmark repeats 18:13 for each lap. The regular build reads device time.

**Desktop PASS.** The engine preserved the hour and minute orbits, passed a continuous minute rollover and placed the glass on the rim in the dark. The camera checks sampled 20 poses at each aspect ratio, twelve bearings and both poles. [16:9](../diagnostics/2026-12-31-pond-sky/route169.jpg) · [4:3](../diagnostics/2026-12-31-pond-sky/route43.jpg) · [Full turn](../diagnostics/2026-12-31-pond-sky/turn.jpg)

| Noon | Night | Eight clusters of six |
|---|---|---|
| ![Noon](../diagnostics/2026-12-31-pond-sky/noon.jpg) | ![Both lamps](../diagnostics/2026-12-31-pond-sky/night.jpg) | ![Full density](../diagnostics/2026-12-31-pond-sky/dense.jpg) |

The screenshots below are **existing baselines**. Pair each with a new full-resolution capture from the same pose, clock time and settings. Record the build, seed, camera phase and settings beside each pair.

### 1 · Find the edges

| Wide | Tipper approach |
|---|---|
| [![Wide garden before changes](2026-11-24-bamboo-tipper-pond/verification/wide.jpg)](2026-11-24-bamboo-tipper-pond/verification/wide.jpg) | [![Approach before changes](2026-11-24-bamboo-tipper-pond/verification/close.jpg)](2026-11-24-bamboo-tipper-pond/verification/close.jpg) |

Repeat the 10:08:30 Off and Slow views. Record an entire Slow lap at 16:9 and 4:3. Save frames at 0 and 30 seconds, at the highest view and on both sides of the panorama join. Sweep a diagnostic camera through 360° and inspect both poles. Reject any straight lawn edge, seam, exposed underside, sliding peak or clipped foreground. Compare Blender and runtime from the same poses.

### 2 · Read noon

| 11:59:59 | 12:00:01 | 12:00:03 |
|---|---|---|
| [![Before noon](2026-11-24-bamboo-tipper-pond/verification/fill.jpg)](2026-11-24-bamboo-tipper-pond/verification/fill.jpg) | [![Tip at noon](2026-11-24-bamboo-tipper-pond/verification/tip.jpg)](2026-11-24-bamboo-tipper-pond/verification/tip.jpg) | [![After noon](2026-11-24-bamboo-tipper-pond/verification/reset.jpg)](2026-11-24-bamboo-tipper-pond/verification/reset.jpg) |

Repeat all three captures with the rim lantern enabled. Count twelve plain stones. Check that the fixed roof, floating lantern and koi remain distinguishable when aligned. Confirm the tipper fills, tips and resets unobstructed.

### 3 · Check light and planting density

| 10:08:11 | Dusk | 22:08:11 |
|---|---|---|
| [![Day baseline](2026-11-24-bamboo-tipper-pond/verification/day.jpg)](2026-11-24-bamboo-tipper-pond/verification/day.jpg) | [![Dusk baseline](2026-11-24-bamboo-tipper-pond/verification/dusk.jpg)](2026-11-24-bamboo-tipper-pond/verification/dusk.jpg) | [![Night baseline](2026-11-24-bamboo-tipper-pond/verification/late.jpg)](2026-11-24-bamboo-tipper-pond/verification/late.jpg) |

Capture the same views with 0, 1 × 1, 5 × 3 and 8 × 6. Compare 3 × 5 with 5 × 3 to isolate grouping at equal count. Save the settings screen and matching garden view. Step each slider separately and return to the default. Overlay the captures to verify surviving stalks stay put. Check for floating roots, crossed stems, blocked hands and a second distracting highlight at night.

### 4 · Measure the moving camera on cast1

| Existing device capture | Existing FPS trace |
|---|---|
| [![cast1 baseline](2026-11-24-bamboo-tipper-pond/verification/cast1.jpg)](2026-11-24-bamboo-tipper-pond/verification/cast1.jpg) | [![Baseline FPS over time](2026-11-24-bamboo-tipper-pond/verification/fps.png)](2026-11-24-bamboo-tipper-pond/verification/fps.png) |

Use a coordinator-owned cast1 session. Show FPS and capture the slowest repeatable view for each run. Hold 1080p, the mature maple at 120 seconds, seed 42, mipmapping, floating light and clock start fixed. Replay repeated 60-second Slow laps from 18:13:14 in one build. Compare all four sky and rim switch combinations at default density, then vary bamboo with both enabled. Include the original row as a development comparison at 15 stalks.

Plot FPS over time for the full route and the worst repeatable stretch, checking 11–16 seconds from the earlier lighting test as well as any new dips. Report frame spikes and settings alongside the screenshots. Tune geometry or cap density if the new worst stretch regresses. Restore normal defaults and capture the final garden.
