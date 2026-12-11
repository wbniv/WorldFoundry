# Yule Lads' Cove: fifty progress-bar options

**Date:** 2026‑12‑11
**Status:** options for review, nothing built; pick one (or a short list) and it becomes a TODO item.
**Gallery:** [open the animated gallery](2026-12-11-yule-lads-cove-progress-bars/gallery.html). It shows all fifty running, with a progress slider and a simulated load that stalls, so you can see how each one behaves when progress holds still.

## What is being chosen

Yule Lads' Cove shows loading artwork from the moment it is selected until the first complete frame is presented (the concept art `village-day.png`, being wired by a separate task; see [the Gompa loading-screen plan](../plans/2026-12-06-gompa-loading-screen.md) for the mechanism). Over that art, a dark translucent panel along the lower edge carries the title and a progress indicator. Cloudgate Gompa's indicator is waving prayer flags. This note lists fifty themed alternatives for this level.

## Constraints every option has to meet

These come from the Gompa plan and from what the engine reports:

1. **Progress is not total time.** The engine reports measured permanent-asset counts when it has them, and unknown phases otherwise. A bar must not pretend a count is overall progress, so every option needs an honest form when progress is unknown.
2. **Ambient motion is independent of progress.** The Gompa wheels and flags keep moving while the value holds; so do all fifty here (a bob, a shimmer, a bubble, a flame). The gallery's "hold progress" switch shows it.
3. **Cheap to draw.** The earlier cast1 test saw the overlay's draw callbacks fall to about 15 per second with a single animation timer, and the level itself must load at the same time. All fifty are 2D shapes and glyphs; the *cost* column is my estimate (cheap: one fill and one sprite; medium: a few dozen shapes or small particles), not a measurement.
4. **Legible on the TV.** cast1 is a 1080p television; the Pixel and the tablet are close-up. Each option needs to read at a glance in a bar about 14 px of a 64 px strip at the gallery's scale, which is roughly the real proportion.
5. **Theme.** Each draws on something in the level: the thirteen Yule Lads, the turf houses, the puffin, the cliff, the sea, the aurora, Icelandic Christmas craft and food, the folklore, or the clock and its runes.

## The fifty

- **The thirteen Lads**: options 1 to 13
- **Village and place**: options 14 to 25
- **Christmas craft and food**: options 26 to 33
- **Folklore and weather**: options 34 to 40
- **Clock and runes**: options 41 to 50

| # | Option | Style | Theme basis | Cost |
|--:|---|---|---|---|
| 1 | Stekkjastaur: stiff-legged climb | steps | Crook and stiff legs | cheap |
| 2 | Giljagaur: the milk pail fills | wave | Milk pail, peeks from behind it | cheap |
| 3 | Stúfur: the broad pan | bar | Short figure with a broad pan | cheap |
| 4 | Þvörusleikir: the long spoon | bar | Oversized wooden spoon | cheap |
| 5 | Pottasleikir: the pot rim | ring | Pot as wide as his middle | cheap |
| 6 | Askasleikir: the covered bowl | seg | Covered wooden bowl | medium |
| 7 | Hurðaskellir: doors slam shut | seg | Portable little door | medium |
| 8 | Skyrgámur: the skyr tub | wave | Big skyr tub and spoon | cheap |
| 9 | Bjúgnakrækir: reeling in the sausage | bar | Curved sausage on a pole | cheap |
| 10 | Gluggagægir: windows light up | seg | Small window frame, peeks side to side | medium |
| 11 | Gáttaþefur: following the scent | trail | Long nose and loaf | cheap |
| 12 | Ketkrókur: the long hook | bar | Long hook with a small parcel | cheap |
| 13 | Kertasníkir: thirteen candles | seg | Tall candle lantern | medium |
| 14 | Turf-house windows | seg | The cuckoo-clock village row | medium |
| 15 | Puffin in flight | bar | The puffin that calls the hour | cheap |
| 16 | Pufflings to the sea | trail | Westman Islands puffling rescue | cheap |
| 17 | Fishing boat on the swell | wave | The boat at the pier | cheap |
| 18 | Pier planks | seg | The wooden pier | medium |
| 19 | Waterfall | wave | The waterfall behind the village | cheap |
| 20 | Basalt columns | grow | Dark basalt cliff | medium |
| 21 | Volcano glow | fuse | Volcano on the horizon | medium |
| 22 | Aurora ribbon | bar | Northern lights in the night version | cheap |
| 23 | Lupine meadow | grow | Purple lupines in the foreground | medium |
| 24 | Black-sand footprints | trail | Black volcanic sand | cheap |
| 25 | Sheep round-up | trail | Autumn sheep round-up (réttir) | cheap |
| 26 | Laufabrauð lace | stitch | Leaf bread, Icelandic Christmas | medium |
| 27 | Lopapeysa yoke | stitch | Icelandic wool sweater pattern | medium |
| 28 | Advent wreath | seg | Advent wreath | cheap |
| 29 | Smoked lamb | fuse | Hangikjöt, Christmas dish | cheap |
| 30 | Shoes on the sill | seg | Children's shoes in the window | medium |
| 31 | Book flood | grow | Jólabókaflóð, the Christmas book flood | medium |
| 32 | Lantern path | trail | The lit cobbled path in the night art | cheap |
| 33 | Star lamps | seg | Advent star lamps | medium |
| 34 | Grýla's cauldron | ring | Grýla, the Lads' mother | cheap |
| 35 | The Yule Cat | trail | Jólakötturinn | cheap |
| 36 | Hidden-folk stones | seg | Huldufólk lore | medium |
| 37 | Stars appear | seg | Long winter nights | medium |
| 38 | Snow drifts | grow | Winter at the cove | medium |
| 39 | Hot-spring steam | wave | Geothermal pools | medium |
| 40 | Low winter sun | dial | Short December day | cheap |
| 41 | Rune dial sweep | dial | Runes as the default numerals | cheap |
| 42 | Rune inscription | seg | The 24-rune dial idea | medium |
| 43 | Cuckoo hand | dial | Cuckoo clock | cheap |
| 44 | Pendulum count | steps | Clock mechanism | cheap |
| 45 | Thirteen chimes | seg | The hourly procession | medium |
| 46 | Puffin door | bar | The puffin's door above the clock | cheap |
| 47 | Sundial shadow | dial | Time without a clock | cheap |
| 48 | Parade of Lads | trail | The hourly procession | medium |
| 49 | Lantern dial | dial | Lit dial at night | medium |
| 50 | Plain Nordic line | bar | Control | cheap |

*Style* is the drawing method in the gallery: `bar` (a fill with a rider), `seg` (segments lit in turn), `ring`, `steps`, `wave` (liquid edge), `trail` (dots with a walker), `stitch` (knitted rows), `grow` (columns), `fuse` (a burning line) and `dial` (ticks and a hand). Many options share a method and differ in art, so the real work in picking one is the art, not the code.

## My view, for what it is worth

These are opinions, not measurements:

- **13 (Kertasníkir, thirteen candles)** reads in the dark, ties to the thirteen Lads, and the segment count suits a measured 13-step asset count if the level reports one. Keep an unknown-progress form (the current candle flickers) so it never claims more than it knows.
- **14 (turf-house windows)** echoes the lit windows of the night scene and costs almost nothing.
- **41 (rune dial sweep)** matches the dial's default numerals once the Numerals setting lands; it is the one that makes the loading screen and the level feel like the same object.
- **22 (aurora ribbon)** is the best-looking for unknown progress, because a shimmer is natural while a value is not moving.
- **50 (plain Nordic line)** is included as the control: if none of the others beats it on the TV, use it.

## What picking one costs

Today the host's loading view has a hard-wired prayer-flag indicator for Gompa and a generic one for other levels, so the choice needs a small host change: select the indicator by level id, with the style and palette as data, then device checks on cast1 (visibility, progress, first presented frame) as for Gompa. That is a T3 task once an option is picked. The art for options with glyphs (puffin, Lads) would be drawn in the level's own style, since the emoji in the gallery are stand-ins; a puffin or Lad sprite should be original, matching the level's models.

## Rebuild

`python3 docs/investigations/2026-12-11-yule-lads-cove-progress-bars/build_gallery.py` regenerates this table and the gallery from the one list of options in the script.
