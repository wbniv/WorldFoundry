# Bamboo Tipper and Pond

**Updated 2 January 2027.** The stone lantern on the rim marks twelve. The floating paper lantern tells the hour. The garden now has a rounded bank, misty hills and adjustable bamboo groves. [Compare the garden views and cast1 frame rates](../diagnostics/2026-12-31-pond-sky/index.html) or [jump to the screenshot checks](#build-and-verification).

![The current garden with the stone lantern, maple, koi and floating hour marker](../release-2/captures/bamboo_tipper_pond.png)

## Experience and appearance

A Japanese maple overhangs a circular garden pond. Twelve stones mark the hours. A small bamboo shishi-odoshi fills, tips silently on the minute and returns to rest against its stone. The moving camera follows a closed path from the wide view to the bamboo and back.

[![Concept illustration of the bamboo tipper, lantern and pond](2026-11-24-bamboo-tipper-pond/concept-mockup.png)](2026-11-24-bamboo-tipper-pond/concept-mockup.png)

*Original concept illustration. The verification steps below use screenshots from the running level.*

## Level settings

| Section | What to try |
|---|---|
| Clock | Switch **Camera drift** between **Slow** and **Off**. |
| Time | **Local** uses Night from 18:00 until 06:00. **Dawn**, **Day**, **Dusk** and **Night** preview the lighting while the clock keeps local time. |
| Pond | **Lantern light**, **Water motion**, **Ripples** and **Japanese maple** start on. **Koi size** starts at Normal. |
| Pond · Sky dome and Rim lantern | Both start on. Switch them off individually to compare the earlier backdrop and brass marker. |
| Pond · Bamboo | Start with 5 clusters of 3 stalks. Try 0–8 clusters and 1–6 stalks per cluster. **Bamboo row** overrides both counts with the original 15 stalks. |
| Growth and Tree | The [Garden maple](../../wflevels/bamboo_tipper_pond/README.md) starts at 120 seconds with autumn leaves and sway. Set **Initial age** to zero to watch it grow. Change **Leaf colour** to [compare all four seasons](../diagnostics/2027-01-02-pond-maple/seasons.jpg). |
| Display | Keep **Mipmapping** on. Enable **Show framerate** for performance checks. |

## Reading the time

The floating lantern takes twelve hours to circle the pond. The koi takes one hour. At noon both line up with the fixed lantern on the far bank. Turn **Rim lantern** off to see the earlier brass sun on the stone.

```text
                         12
                    11        1
                10    lantern    2
               9    round pond    3       water spout
                8      koi       4             |
                    7   6   5               bamboo → stone
```

| Marker | Position or motion |
|---|---|
| Floating lantern | (hour mod 12 + minute / 60 + second / 3600) / 12 turns clockwise |
| Koi | (minute + second / 60) / 60 turns clockwise |
| Bamboo | The tube tips during the first second, holds through the second and returns by the third. Water then fills it over the remaining 57 seconds. |

<a id="build-and-verification"></a>

## Build and verification

Use the [standalone build and capture instructions](../../wflevels/bamboo_tipper_pond/README.md#build-and-check). Start with the current garden. Check [noon alignment](../diagnostics/2026-12-31-pond-sky/noon.jpg), [the bank from above and beside the tipper](../diagnostics/2026-12-31-pond-sky/bank.jpg) and [the night view](../diagnostics/2026-12-31-pond-sky/night.jpg). At night the stationary lantern’s panes glow. **Lantern light** controls the moving pool of light around the floating hour marker. Compare [no bamboo](../diagnostics/2026-12-31-pond-sky/bare.jpg) with [eight clusters of six](../diagnostics/2026-12-31-pond-sky/dense.jpg). The working tipper remains visible in both.

The following six steps preserve the earlier floating-lamp experiment. Their screenshots and performance figures predate the new garden. Use the [current garden measurements](../diagnostics/2026-12-31-pond-sky/README.md) for the sky, rim marker and bamboo comparison.

### 1 · Find the two lighting controls

Open **Time → Time of day** and select **Night**. Then open **Pond** and find **Lantern light** directly below **Japanese maple**. Leave **Ripples** on so the three rings catch the light.

| Time · Local is the default | Pond · Lantern light starts on |
|---|---|
| [![Time menu with Local, Dawn, Day, Dusk and Night](2026-11-24-bamboo-tipper-pond/verification/time.png)](2026-11-24-bamboo-tipper-pond/verification/time.png) | [![Pond menu with the Lantern light switch below Japanese maple](2026-11-24-bamboo-tipper-pond/verification/pond.png)](2026-11-24-bamboo-tipper-pond/verification/pond.png) |

### 2 · Check where the light lands

Hold the clock at **18:13:14** and switch **Lantern light** off and on. With it off, the paper stays bright enough to read the hour. With it on, look for a warm pool under the raft, highlights on the three ripple crests and light on the inward faces of the two nearest stones. The koi, moonlight and camera should stay in place.

| Night · Lamp off | Night · Lamp on |
|---|---|
| [![The paper remains visible over dark water](../diagnostics/2026-12-31-pond-lantern/off.png)](../diagnostics/2026-12-31-pond-lantern/off.png) | [![The lantern lights the water, the ripple crests and two nearby stones](../diagnostics/2026-12-31-pond-lantern/on.png)](../diagnostics/2026-12-31-pond-lantern/on.png) |

[Slide between these two frames](../diagnostics/2026-12-31-pond-lantern/index.html). The desktop counters in the corners reflect the capture machine. Step 6 gives the cast1 measurements.

Select **Dusk** without changing the clock. The garden takes on the evening light and the lamp runs at 45% power. The lantern should still sit just past six. **Dawn** and **Day** switch off the local light.

[![Dusk at 18:13:14 with the lantern still at the near bank](2026-11-24-bamboo-tipper-pond/verification/dusk.jpg)](2026-11-24-bamboo-tipper-pond/verification/dusk.jpg)

### 3 · Follow the hour marker after dark

Return to **Local**. Compare **10:08:11** with **22:08:11**. Twelve hours apart, the lantern and koi occupy the same positions. The maple is on the left and the lamp now lights the stone beside the ten o’clock position. The light should move with the lantern from the near bank in step 2.

| 10:08:11 · Daylight | 22:08:11 · Night |
|---|---|
| [![The lantern passes the left bank beneath the maple during the day](2026-11-24-bamboo-tipper-pond/verification/day.jpg)](2026-11-24-bamboo-tipper-pond/verification/day.jpg) | [![At night the light has followed the lantern to the left bank](2026-11-24-bamboo-tipper-pond/verification/late.jpg)](2026-11-24-bamboo-tipper-pond/verification/late.jpg) |

The [clock script tests](../../tests/test_clocks_settings_forth.py) also check Local at hours 05, 06, 17 and 18. They verify the lamp power, reach, colour, paper and maple brightness. The screenshots show the resulting scenes.

### 4 · Compare the two camera views

At **10:08:30**, switch **Clock → Camera drift** from **Off** to **Slow**. Off holds the wide view of the dial. Slow brings the camera beside the tipper at this point in its one-minute route. Watch the spout and pivot while the marker positions stay fixed in the world.

| Off · Wide view | Slow · Tipper pass |
|---|---|
| [![The still camera frames the pond and the maple](2026-11-24-bamboo-tipper-pond/verification/wide.jpg)](2026-11-24-bamboo-tipper-pond/verification/wide.jpg) | [![The moving camera approaches the bamboo spout and pivot](2026-11-24-bamboo-tipper-pond/verification/close.jpg)](2026-11-24-bamboo-tipper-pond/verification/close.jpg) |

### 5 · Watch the minute roll over

Keep **Slow** selected and run from **11:59:55** through noon. Watch the right side of the pond. The tube should tip, empty and return level without a knock. At noon the hour and minute markers meet at the far end of the dial on separate orbits.

| 11:59:59 · Full | 12:00:01 · Tipped | 12:00:03 · Level again |
|---|---|---|
| [![Bamboo tube horizontal before noon](2026-11-24-bamboo-tipper-pond/verification/fill.jpg)](2026-11-24-bamboo-tipper-pond/verification/fill.jpg) | [![Bamboo tube tilted as the markers pass twelve](2026-11-24-bamboo-tipper-pond/verification/tip.jpg)](2026-11-24-bamboo-tipper-pond/verification/tip.jpg) | [![Bamboo tube returned to its horizontal position](2026-11-24-bamboo-tipper-pond/verification/reset.jpg)](2026-11-24-bamboo-tipper-pond/verification/reset.jpg) |

The [rollover test](../../wflevels/bamboo_tipper_pond/rollover_pc.py) checks the tip and water reset during continuous playback. These three desktop frames use fixed clock times so the motion can be inspected one stage at a time.

### 6 · Check the moving view on cast1

This frame comes from the first cast1 diagnostic run. Look for the lit ripple rings on the near bank, the red maple on the left and the visible koi against the water. The image shows one instant. Use the graph below to judge the whole route.

[![Cast1 capture of the pond at night with the illuminated lantern and koi](2026-11-24-bamboo-tipper-pond/verification/cast1.jpg)](2026-11-24-bamboo-tipper-pond/verification/cast1.jpg)

The lamp averaged **29.29 FPS** at 1080p. The slowest repeatable stretch was **11–16 seconds**, when the camera approaches the lantern. Both passes slowed there, to 25.0 and 24.2 FPS. The paired average was **24.6 FPS** with the lamp on and **30.0 FPS** off. This falls short of the 30 FPS target. At 37–42 seconds both settings held 29.9 FPS.

[![Measured FPS by camera second with the 11–16 second interval shaded and separate results for both passes](2026-11-24-bamboo-tipper-pond/verification/fps.png)](2026-11-24-bamboo-tipper-pond/verification/fps.png)

Coordinator job **J‑4290ae696166** used one diagnostic build for two 128-second runs. It repeated 18:13, alternating the lamp each minute while keeping the camera, autumn maple, wind, water and mipmapping matched. The complete runs include the switches. [Inspect the traces and measurement windows](../diagnostics/2026-12-31-pond-lantern/index.html).

## Earlier checks

The [November daytime](2026-11-24-bamboo-tipper-pond/day-night-sweep.png) and [nighttime](2026-11-24-bamboo-tipper-pond/night-night-sweep.png) views show the original glowing insert. It brightened the lantern itself. The December version also lights nearby surfaces with the engine’s [Lamp](../howto/lighting.md#lamps-in-a-place). The [15 December Clocks pack check](../diagnostics/clocks-aquarium-cast1-2026-12-15/README.md) predates the new maple and lamp.

Earlier desktop checks also covered small and large koi, still water and hidden ripples. The koi uses the Aquarium’s fish animation. The outdoor pond uses moving water texture and ripple geometry. The December desktop checks covered the new settings and the moving clock. The cast1 comparison used a separate diagnostic package. The installed regular clock was unchanged by that test.
