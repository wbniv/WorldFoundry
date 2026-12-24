# Walden Pond · A year in Mirror Cove

**Implementation plan · 23 December 2026** · [Original design and catalogue](2026-12-22-walden-pond.md) · [Current level](../../wflevels/walden_pond/README.md)

Let the first clear patch in March reveal a moving pine. By summer the locomotive crosses its own reflection. In November the reflected train breaks into fragments between tongues of ice. In January five pale bubble marks complete the dial. **The clock keeps local time throughout.**

[**Scrub the year or play it in 20 seconds**](2026-12-23-walden-pond/year.html) · Try half frozen at 5 minutes, then 60. This is a timing diagram. The pictures below are current desktop captures.

![Seasonal cycle with thaw at the start of spring and freeze across late autumn and early winter](2026-12-23-walden-pond/year.svg)

**First review** · Select Cycle, 5 minutes, Dusk and Calm. A viewer sees ice retreat for 37.5 seconds, open water for 175 seconds, ice advance for 37.5 seconds and a frozen pond for 50 seconds. Hold the same view for the whole loop. The hands move five minutes. An hour strikes only if the actual clock crosses an hour.

## Implementation status · 24 December

See the [design audit](2026-12-22-walden-pond.md#implementation-audit), [live controls](../../wflevels/walden_pond/README.md) and [shared renderer guide](../howto/shaders.md#planar-reflections). The comparisons below preserve the original design and starting conditions.

**To reproduce the seasonal loop above**, enable Seasonal ice, leave Manual ice off and choose Patches or Continuous. The default is open water even in winter. The clock follows local time independently of the season and daylight loops.

**Partial ice** · The edge advances from the shallows. The reflected dial fades into the ice dial over a range derived from the [shore map](../../wflevels/walden_pond/shore_ice.py). The flock disappears as soon as coverage exceeds zero. Diving and rain impacts stop at 1%. A future change should test each route or impact against the local ice pattern.

**Reflections** · Low uses authored copies. Medium through Ultra render selected opaque scenery and optionally the train on supported modern GL paths. Full ice disables the extra view. The lower dial retains dedicated full-resolution geometry. The fixed eye, threshold mask and fallback when scene lighting is active remain constraints.

## 1 · What changes on screen

![Existing summer view at six](2026-12-22-walden-pond/desktop/summer.png)

**Summer today** · The train already has a moving counterpart. The sky, shore and lower dial depend on a fixed viewpoint. The new live view should first match this framing, including the narrow railway gap.

![Existing winter view at six](2026-12-22-walden-pond/desktop/winter.png)

**Winter today** · Keep the frost, bubble arc and counted light. The missing shot is the transition between these two pictures, when half the pond reflects moving trees and the other half holds still.

| Part | Current build at 95f92710e | First acceptance shot |
|---|---|---|
| Season | Local selects one of four looks at a calendar boundary | Scrub across December without the whole lake changing in one frame |
| Daylight | Local holds a painted sunset. Four preview tints sit behind the dial | A dawn without a western sun, then a gold path under the setting sun that disappears by night |
| Weather | Breeze moves the reeds. Ripples move glints | Mist crossing the distant train, rain dimpling open water, snow clearing the wing tips |
| Reflection | Inverted actors redraw the banks and train | One moving train seen through a break in the ice, with its wheels correctly occluded |
| Ice | Winter hides open water and the swimming loon together | The centre stays open after the banks freeze. The loon enters only while the whole route is safe |

## 2 · Give the landscape its own calendar

**Local** stays the default. Sample the device date at entry, including the fractional day, and calculate the current appearance immediately. With Seasonal ice enabled, the pond reflects the current stage of freezing on the first frame. Use the same New England seasonal sequence everywhere. These are art-directed dates, independent of measured conditions in Concord.

**Fixed** keeps the four existing choices. Sample spring on 1 April, summer on 15 July, autumn on 15 October and winter on 15 January. Hold that date while the weather, daylight and real clock can still move.

**Cycle** advances one illustrated year in 5, 15, 30 or 60 minutes. Give each month equal screen time. Start at 1 March for the review above. For normal rotation derive the phase from seconds since local midnight modulo the chosen period. All four periods divide a day. Returning to Walden during a short rotation then shows a different point in the year unless the rotation is synchronized with the cycle. Include a manual phase control for repeatable shots.

| Year length | One season | Each ice transition | Full winter ice |
|---|---:|---:|---:|
| 5 min | 75 s | 37.5 s | 50 s |
| 15 min | 3 min 45 s | 1 min 52.5 s | 2 min 30 s |
| 30 min | 7 min 30 s | 3 min 45 s | 5 min |
| 60 min | 15 min | 7 min 30 s | 10 min |

Use the March-based calendar in [performance.py](../../wflevels/walden_pond/performance.py). Convert the local day to a month index and fraction using the actual month length, including leap February. In Cycle use twelve times the cycle fraction directly. Blend the surrounding foliage keys continuously, with bare winter branches under the first buds. Distribute leaf changes across stable tree groups so the forest keeps its silhouette.

| Sample once each frame | Drives | On resume or clock correction |
|---|---|---|
| Wall hour, minute, second | Wing angles, hourly count, flashes, train and dive choreography | Seek directly to the current pose. Never replay missed counts |
| Landscape month and fraction | Canopy, frost, ice extent, weather choices and length of the illustrated day | Recompute from the selected mode |
| Local time of day or fixed light preset | Sky, bank contrast, glints and light reflected on the pond | Resolve the same light for every pass |
| Animation time | Gusts, smoke turbulence, ripples and falling particles | Keep their ordinary speeds even in a five-minute year |

A time-zone or daylight-saving jump may move the calendar and lighting. Re-evaluate the entire scene together. A comparison override freezes only its selected input. Selecting Night at 11:58 AM still gives twelve counts at noon.

## 3 · Changing daylight

Build this before the live mirror. [maps.py](../../wflevels/walden_pond/maps.py) paints the bright path near 70% of the image width into the lake and ice. Extract it before blending the sky or the sunset will survive under heavy cloud at midnight. Keep grain, brushwork, bark, feathers and the horizon registered as the light moves.

| Starting light key | Sky and woods | Pond and dial |
|---|---|---|
| Dawn | Pale peach on the upper clouds, violet ridge in the west | Blue-grey water, fine warm edge along the sapling |
| Day | Luminous broken sky, greens separated across three ridge depths | Short pale ripples, dark wings against the lake |
| Dusk | Preserve the current Church-inspired opening on the right | Narrow gold path beneath it, kept away from the hub |
| Night | Deep indigo with a faint horizon and quiet silhouettes | Cool rim on wing tips, pale cuts, no residual sun stripe |

1. Author matched sky and neutral lake textures. Separate the sun, glow and broken highlight into independently weighted layers. Keep only the adjacent light keys visible. Compare a small cloud opacity layer against repainting four complete skies.
2. For Local start with an illustrated 12-hour day at the equinoxes, varying smoothly from 9 hours in December to 15 in June, centred on local noon. Blend for 45 minutes on each side of dawn and dusk. This is a lighting schedule without location access or an astronomical accuracy claim.
3. Use the same interpolation weights for the upper sky, ridge haze, reflected sky and ice sheen. Retire the current tint cards when the matching keys work. Preserve Dusk as a way to see the original sunset. Keep the shared Time of day choices and add a separate optional accelerated daylight loop for review.
4. Compare four static keys first. Then play a continuous day and inspect the horizon, hub and lower marks for brightness jumps. Keep the warm stroke thinner than the wing silhouette at their closest approach.

## 4 · Weather that belongs to the pond

Start with **Calm**. Offer authored weather locally, with an optional Changing sequence. Select a deterministic pair of neighbouring states every 90 seconds, blend over the final 20 seconds and reuse the same seed when seeking. Keep this rhythm independent of the year length. Bias toward mist and rain in spring and snow in winter. Let an inappropriate storm fade through cloud as the season turns.

| Effect | Implementation trial | Interaction to check |
|---|---|---|
| Cloud and mist | Drift a soft cloud mask across the bright opening. Put shallow mist strips between existing ridge layers | Haze softens the reflected bank once. Steam still reads against the trees |
| Breeze | Use the existing strength and travelling phase for reeds, cloud drift, rain slant and plume deflection | With Breeze at zero, Ripples can still rock the reeds |
| Rain | Reuse small groups of streaks and seeded impact rings. Limit foreground overlap | Only open water takes impacts. Suppress small rings near the count so six remains six |
| Snow | Reuse sparse flake groups at two depths and fade a dusting onto bank and bark | Keep a clear band over the dial. Snow does not instantly freeze the lake |
| Clearing | Fade precipitation first, then lift the cloud veil | Sky and water regain the same opening together |

Use a small shared alpha atlas for mist, streaks and flakes. Inspect dark fringes against dawn before enabling mipmaps on transparent cards. Batch by depth where ordering permits. Log the added texture storage and translucent coverage. Keep weather out of the reflected draw list until the opaque pass is correct.

## 5 · One ice edge for water, reflections and wildlife

The [current director](../../wflevels/walden_pond/generate.py) uses mailbox 774 for the open-water look. That single decision also controls the warm sky, reflected wood, ripples and the dive. Split those decisions before adding any in-between states. A clear winter afternoon should be possible above a half-frozen pond.

**Coverage rule** · Count months from March as zero. Over months 0 to 1.5 ease from solid to open. Hold open until 8.5, then freeze through month 10. Hold solid through the end of February. For a transition fraction x clamped to [0, 1], use `x^2 × (3 − 2x)` for freeze and its complement for thaw. The loop meets at full coverage with zero slope. These windows are adjustable art choices.

1. Paint a 512 × 512 trial map in pond coordinates. Give each point a freeze order based on distance to the bank, sheltered coves and a little irregular noise. Rank it by surface area so the 50% setting covers half the authored pond. Reserve a separate channel for frost grain. Keep the colour map free of permanent ice margins.
2. **Level-only trial** · Cut the pond into matching irregular pieces from the same map. Start with 16 groups ordered by coverage. Switch water to ice group by group, feathering the leading edge with a narrow textured strip. Use the same boundaries to cut the fixed reflected scenery and lower arc at their projected water intersections. If the moving train proxy cannot be clipped correctly, hide its reflection during partial ice and flag that limit for the live pass.
3. **Continuous version** · Sample that order map at the visible water point. Derive one soft ice weight and its complement for water. Apply it to reflected colour, ripple amplitude, the gold streak, rain impacts and the transition from bark to bubbles. Force exact endpoints. Keep the five lower cuts on one set of anchors throughout. Avoid a second translucent dial.
4. **Wildlife** · Sample a widened swim corridor against the same map over the whole performance from −2 to +24 seconds. Suppress the dive and wake if any part will close, including at the fastest cycle. Compute this from the event start even on late entry. If a manual override closes the lane immediately, hide the swimmer and wake together. Keep the pivot bird, count and flashes.
5. **Count** · Draw one ring per beat. Shade the water portion as a ripple and the frozen portion as a travelling light. Preserve the existing 1.4-second spacing and 0.2-second flashes. Disable the extra scenery view when no visible water remains.

## 6 · Live reflections with a sharp clock

![The mirrored eye sees the same bank below the waterline](2026-12-22-walden-pond/reflection.svg)

**Keep the existing camera for the first comparison.** The dial currently relies on points placed along fixed eye rays. A moving view also needs fresh projection of the hands, hub and lower arc. Defer camera travel until those anchors pass an off-axis test.

| Layer | First version | Live version |
|---|---|---|
| Distant scene | Painted sky and inverted banks | Reflect sky, shore and train from a second eye. Use the current frame’s actor transforms |
| Clock | Full-detail authored lower arc and marks | Keep the proxy in the fixed view. Test reflected rigid geometry at main resolution for a moving view |
| Water | Painted base, local glints and ripples | Composite through visible open water. Sample once for weather colour and once for ice coverage |
| Foreground | Independent wings, bird and cuts | Exclude from mirrored draws. Reeds still occlude the pond in the main view |

**Generic engine work authorized.** The proposed design uses a generic planar receiver, plane transform, reflection membership per instance, resolution selection and an optional mask input. The renderer should know about surfaces and draw lists. Walden owns the freeze calendar, performers and clock. Keep the fallback usable on every backend.

1. Start with desktop GL. Reflect the eye across the plane, reverse winding, clip submerged geometry and cull from the reflected eye. Skip the receiver itself, proxy actors, smoke, hands and recursive views. Evaluate actors once. Restore viewport, clipping, winding, depth and target state after the pass.
2. Composite the reflected scene only where the visible pond permits it. Hide the corresponding proxy in the same frame. Check a reed in front of the water and a moving blocker visible only to the reflected eye. Skip allocation when disabled and skip rendering when frozen or outside the frame.
3. Compare direct mirrored geometry with a cropped detail target only if distortion needs an image. Keep selected geometry out of the coarse colour pass. Include opaque blockers in the crop depth. See the [detail and occlusion design](2026-12-22-walden-pond.md#selective-planar-reflections). Verify with a second scene using two instances of a beam and a passing boat.
4. Validate Android on Cast1, compare Cast2, then verify WebGL 2 and Metal. Unsupported paths, failed allocation and context recreation must preserve the complete dial. Reuse the authored reflection and report an unsupported feature once.

## 7 · Live settings and delivery order

Extend [WaldenSettings](../../wfsource/source/oas/waldensettings.oas) and regenerate the settings catalogue from it. Keep the [shared time choices](../../wfsource/source/oas/clocktime.inc) intact. These proposals refine the earlier controls for the fixed view.

| Control | Initial value | Alternatives |
|---|---|---|
| Season | Local | Spring, Summer, Autumn, Winter, Cycle |
| Year length | 5 min in Cycle | 15, 30, 60 min |
| Year position | Automatic | Hold a fraction of the illustrated year for comparisons |
| Time of day | Local | Dawn, Day, Dusk, Night. Fixed keys override the daylight loop |
| Daylight loop | Off | 5, 15, 30, 60 min per day, independent of year length |
| Weather | Calm | Changing, Mist, Rain, Snow, Overcast |
| Mist, precipitation, impact rings, cloud shading | Each on when applicable | Switch each off independently. Keep Breeze at 15 and Ripples on |
| Ice coverage | Seasonal | Manual 0–100%. Overrides season for the surface alone |
| Ice transition | Patches initially | Abrupt for comparison, Continuous after renderer support |
| Reflection quality | Low, current proxies | Off, Medium 480 × 270, High 960 × 540, Ultra 1920 × 1080 |
| Shore reflection, Train reflection | Both on | Retain independent train suppression. Shore off also hides the reflected train |
| Detail path | Authored | Direct or Cropped after approval. Keep the dial at main-view detail |
| Dial protection | On | Off for glare and distortion comparisons |

**Milestones reviewed on 24 December**

| Milestone | Implemented | Verification or development still needed |
|---|---|---|
| A · Calendar | Local, fixed seasons, accelerated year and independent wall clock. The [director tests](../../tests/test_walden_pond_settings.py) exercise calendar overrides and the five-minute loop. | Compare reset, launch and mid-show resume across standalone and bundle builds. |
| B · Sky and weather | Daylight loop, seasonal sky, mist, precipitation, cloud and impact controls | Review a complete day and clearing storm with reeds, smoke and clock hands moving together. |
| C · Ice | Abrupt, Patches and Continuous. The director tests sweep both gradual modes forward and backward at every quality. | Review the rendered edge in both directions, including small residual openings and the dial transition. Capture a complete five-minute loop. |
| D · Renderer | Opaque planar pass, selectable train, mask, fallback and full-detail fixed dial | Moving-eye detail crop, independent occlusion, scene lighting interaction, Metal live path and WebGL comparison |
| E · Devices | Cast1 reflection and smoke measurements. The bundle passed installation and launcher checks on both TVs and Pixel. | Matched Cast2 run, rotation, resource failure, teardown and sustained playback. Use the [capture script](../../wflevels/walden_pond/verify.py) for visual comparisons. |

## 8 · What would convince us

**Readability** · At 3:15, 6:00, 7:35, 11:55 and midnight count seven upper and five lower marks. Check both hands below water, a mirrored train behind the ring and a snow shower. Compare the pivot and tips against the clear frame within one pixel at 1080p. Watch the fastest freeze through a full twelve-count show and start again at +10 seconds. A late start must skip earlier beats.

**Performance** · Report FPS over time on Cast1 first. Keep the main view at 1920 × 1080 on both Cast devices, Show framerate on, fixed eye, recorded light, season, weather seed and clock phase. Warm up for 15 seconds, record 60 seconds, then repeat in reverse order. Use the same build and live controls. Record median FPS, worst one-second FPS, draw counts, texture and target memory, and cold-load cost. Aim for sustained 30 FPS at that main resolution. Desktop captures establish visual correctness only.

| Run | Change one variable at a time | Question |
|---|---|---|
| Baseline | Calm, Dusk, open water, scenery Off → Low | What do the existing proxies cost? |
| Lighting | Fixed Dusk → matched Local → accelerated day | Does interpolation keep too many full-screen layers active? |
| Weather | Add mist, cloud shading, precipitation and impacts separately | Which layer causes the largest FPS drop? |
| Ice | Hold 50%, compare patches and continuous, then sweep to 100% | Does the extra view disappear at full ice? |
| Reflection | Low → Medium → High → Ultra, then toggle train reflection at fixed quality | Where is the first visible improvement worth its cost? |
| Combined | Half ice, snow, moving train and twelve flashes, then repeat the five-minute year | Does the complete effect hold up through rotation and repeated loops? |

**Cast1 follow-up · 24 December** · The [reflection sweep](../diagnostics/walden-ceiling-2026-12-24/README.md) measured 29.92 FPS on Low and 19.98 FPS on Medium and High in calm weather. With Low and rain, the [train controls](../diagnostics/walden-train-2026-12-24/README.md) isolated the original plume as the largest cost during the crossing. See the [smoke plan and comparisons](2026-12-24-walden-smoke.md).

Keep the best measured configuration as a candidate until the clock remains readable at every boundary. If a renderer comparison needs a new engine switch, describe the missing control and obtain approval before adding it.
