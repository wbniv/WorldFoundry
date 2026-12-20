# Numerals and the dial

A supplement to [How to build a cuckoo clock village](../cuckoo-clock-village.md). It is the standard for the clock dial: its size in the held view, which half of the day it shows, the hour labels and their styles, how numerals reach a texture, and the hands. Its attached resources are in [`numerals-and-dial/`](numerals-and-dial/) ([README](numerals-and-dial/README.md)); a plan copies or imports them rather than linking to older plans.

**Use it when** a village has a dial, which every cuckoo clock village does.

## The standard

1. **D1: the dial is at least 10 % of picture height** in the held performance view, with high contrast and both hands moving continuously. Measure it with `dial_fraction` in [village_layout_checks.py](village_layout_checks.py) from the plan's front eye; the engine draws every view at 60° vertical.
2. **D6: make day and night apparent in the scene.** A changing sky is sufficient; nighttime windows, lanterns, a lit face or a dial aperture can add useful cues. Readable 24-hour Arabic digits are also a cue. The sky need not switch at a fixed hour, and the cue need not be on the dial. Check the complete scene by day and night at the intended viewing size. See [Which half of the day](#which-half-of-the-day).
3. **One ring of labels at a time.** A 24-hour dial (Arabic or runes; there is no 24-hour Roman) draws the 00-11 ring before noon and the 12-23 ring after, each in the same twelve places; it never draws both at once.
4. **Numerals are drawn by script, never by an image generator.** Either as geometry (strokes or segments) or composited onto a generated blank dial ([`compose_numerals`](numerals-and-dial/dial_numerals.py)). Image generators misdraw numerals and lettering.
5. **Labels fit:** every label stays 4 cm clear of its neighbours, the minute ticks and the hands' boss (`fit`), and reads at the target resolution ([Legibility](#legibility)).
6. **Hands are a pure function of the clock** (HOWTO T2): minute `(minute + second/60)/60` and hour `((hour mod 12) + minute/60 + second/3600)/12` revolutions from twelve (`hand_revs`). The minute hand is longer and sits in front of the hour hand, so they do not z-fight at 12:00.
7. **The dial stays readable at night:** a prelit face or lit labels (see [Night](#night)).

## Which half of the day

The clock's day/night appearance can come from the sky, a readable 24-hour display, a lamp, a ring, a backdrop or a dial aperture. Will accepts the sky colour and time-of-day appearance as sufficient for Tide Harbour, Dutch Cuckoo Village, Cloudgate Gompa, Lantern Bridge and Yule Lads' Cove. Village window lights and other nighttime details are desirable complementary cues. A design may include multiple cues; a separate dial aperture is not required when the sky already supplies one. Readable Arabic `00`–`23` labels are also sufficient; runes alone are not readily interpreted.

| Layout | Labels | Day/night appearance | Example |
|---|---|---|---|
| **Roman I–XII** | One ring, the same all day | The scene's sky can provide the cue; a dial aperture and lit face are optional design choices | Marigold Plaza's approved design includes an aperture and lit face; Yule Lads' Cove |
| **24-hour Arabic** | `00`–`11` before noon, `12`–`23` after | The readable ring itself is a cue; scene lighting can add to it | German village; Yule Lads' Cove |
| **24-hour runes** | Rune *n* represents hour *n*, 00 the 24th | Use a scene cue such as the sky; runes alone are not readily readable | Yule Lads' Cove, Runes default |

The module's `aperture` and `unambiguous` helpers are useful when a design chooses a fixed-hour dial cue. Its existing `require_cue(style, cue)` checks a narrower rule: a cue must distinguish every reading twelve hours apart and switch at 06:00 and 18:00, with an exception for readable Arabic. It cannot establish whether a changing sky or nighttime windows are sufficient; do not use a failure as evidence that a scene violates D6. Assess scene-level cues with representative captures and their actual transitions. The module's check is unchanged and is not a required test for a sky-led design.

## Labels and styles

![The worked example: Roman I–XII, runes and Arabic, each with the sun and moon aperture above VI, by day at 10:08 and at night at 22:08 with the moon and the lit face; the runes and Arabic dials show their 00–11 ring by day and their 12–23 ring at night](numerals-and-dial/example-dial.png)

The [worked example](numerals-and-dial/example_dial.py), drawn from the module's own strokes on Yule Lads' Cove's enlarged dial (stand-in colours, not art). This example deliberately includes an aperture on each dial and calls `require_cue` for that fixed-hour design.

- **Arabic, seven-segment.** Each digit is half its height wide, segments 0.14 of the height thick, upright and unmirrored even on a reversed dial (`seven_segment_boxes`). Seven-segment `0` and `8`, and `1` and `7`, are the pairs most easily confused at small sizes.
- **Runes.** No historic system numbered clock hours in runes, so this is a **design choice**, not a custom: the Elder Futhark's 24 runes in the Kylver stone's order, counted as runic calendars count (rune *n* is the number *n*), hour *n* the *n*-th rune for 01 to 23 and 00 the 24th (ᛟ), as Roman writes midnight XXIV. It is the only candidate found with 24 distinct glyphs in an attested order; it predates Iceland's settlement, which a plan must say. Its sources (Wikipedia's Elder Futhark, Runic calendar and Pentadic numerals articles) were read for the Yule Lads' Cove plan; a source on Icelandic *fingrarím* could not be loaded, so whether it wrote numbers in runes is **unverified**.
- **Roman: I–XII only,** with the scene’s day/night appearance (no XXIV, no XIII…XXIII): `labels('roman')`, one ring, the same all day, one visibility cell (`ring_cells` takes a single cell for it). Subtractive (IV, IX); no serifs (a serif closes the gap between neighbouring I's at dial size); V and X a little condensed, so VIII fits beside VII at the foot of the dial. Clock faces often write IIII; the villages so far use IV. Yule Lads' Cove uses this single Roman ring.
- **Strokes, no font.** Runes and Roman letters are flat straight strokes, two triangles each (`strokes`, `quad`); no font or text texture is embedded. A front-only dial needs only a front face per stroke.
- **Reversed dials** (the German village's Bavaria mode): labels run anti-clockwise with 12 still at the top, the digits upright, and both hands turn anti-clockwise (`position_angle(i, reverse=True)`, `hand_revs(..., sign=-1)`).

### The Numerals setting (optional)

Only **Roman** and **Arabic** are global numeral styles (Will, 2026‑12‑19).
Choose any additional script for its connection to the particular village.
**None** hides the labels and leaves the hands and hour marks visible.
It is the default for Mondriaan.

A village with more than one fitting style may offer them as a live radio setting. Yule Lads' Cove's, on its settings holder:

```
TYPEENTRYINT32(Numerals,,0,2,0,"Runes|Roman|Arabic",SHOW_AS_RADIOBUTTONS|SHOW_AS_LIVE,"Hour labels on the dial: ...")
```

- **Append the field after the existing ones**, so earlier fields' saved values stay where they were.
- The director reads the radio index. Pin the mapping in a test. Yule Lads’ Cove uses the module’s `STYLES` order. Villages with their own list map indices to the selected styles explicitly and hide every label ring for None.
- The director reads it with `property@` and falls back to the `.oas` default when the holder or the field is absent.
- Each 24-hour style has its own two ring actors and visibility cells, Roman I–XII one (Yule Lads' Cove: Runes 287 and 288, Arabic 281 and 282, and Roman 289); only one ring of one style shows.
- **Cost:** only one ring is drawn in every style, so draws do not change; triangles per ring (from Yule Lads' Cove's meshes) are Arabic 1 452 / 1 140, Runes 66 / 88 (early / late), and Roman I–XII 70. Hidden ring actors draw nothing but do count as actors.

The ring switch in the director, three lines a style (Yule Lads' Cove's pattern; zForth `&` is a bitwise and of the two flags, which is why each comparison yields a flag first):

```
nu 0 = hr 12 <  & if 1 else 0 then 287 ic!   nu 0 = hr 12 >= & if 1 else 0 then 288 ic!
```

## Legibility

Heights on screen in the held front view, Yule Lads' Cove (eye at 31.6 m from the dial). The Runes and Arabic rows are its original 1.95 m dial; Roman I–XII is sized for the enlarged 2.83 m dial (`LABEL_SIZES`):

| Style | Label height | Stroke | Radius | Pixels at 720p / 1080p | Verdict in renders |
|---|---|---|---|---|---|
| Runes | 0.54 m | 7 cm | 1.25 m | 11 / 16 | read cleanly at both |
| Arabic, seven-segment | 0.40 m | 5.6 cm | 1.42 m | 8 / 12 | reads, only just, at 720p; 0/8 and 1/7 confusable |
| Roman I–XII (enlarged dial) | 0.58 m | 9.3 cm | 1.80 m | 11 / 17 (estimate) | [Desktop day/night captures](../../diagnostics/yule-roman-i-xii-2026-12-14/README.md); Read on cast1 from the sofa (Will, 2026‑12‑15) |
| *Legacy:* Roman 24-hour | 0.31 m | 5 cm | 1.30 m | 6 / 9 | reads at 1080p; at 720p XXIV, IX and IV smudge (no longer a style) |

**How these were found.** The pixel heights are `label_pixels` (a pinhole estimate from the front eye and the dial, 60° vertical), which agrees with the plan's figures to within a pixel (a test checks it). The verdicts are **from desktop-engine renders** at 720p and 1080p, enlarged with 1:1 crops, in one level; they are not a measured threshold. **Assumed guideline:** aim for at least 10 px of label height at the target resolution (cast1 runs 1080p), more for narrow multi-letter labels such as XXIV. Check in a capture; never claim TV readability from a desktop image alone.

**Sizes.** `label_fit` and `tallest` find what fits: on Yule Lads' Cove's original 1.95 m dial with ticks at 0.86 of the radius and a 0.1 m boss, the tallest runes were 0.58 m (and the tallest legacy 24-hour Roman 0.32 m, XVII against XVIII). The dial and its labels were subsequently enlarged together (× 1.45) for 720p legibility. On the enlarged dial Roman I–XII fits up to 0.635 m tall (at radius 1.85 m; VII against VIII binds), and 0.58 m fits from radius 1.70 to 1.90 m, so `ROMAN_12_SIZE` is 0.58 m at 1.80 m. Choose near the tallest that fits, at a radius in the middle of the range that fits.

**Two rings at once** would leave the inner ring at about 5 px in Yule Lads' Cove's view: one reason the standard draws one ring at a time.

## Numerals on a texture

When the dial face is a painted texture (Marigold Plaza's Codex dial), the image generator paints a **blank** dial and a script composites the numerals ([`compose_numerals`](numerals-and-dial/dial_numerals.py), from Marigold Plaza's `compose_dial.py`):

1. Ask Codex for a blank dial face on a pure black ground, with no numerals, letters or hands.
2. `dial_circle` finds the dial from the image (the bounding box of everything brighter than near-black), so the ring follows wherever the generator drew it.
3. Draw the twelve labels upright on a ring at 0.58 of the radius, 0.15 of the radius tall (Marigold Plaza: Liberation Serif Bold, ink #1D1A22).
4. **Ink is never pure black (0, 0, 0)**: the cook turns pure black into the transparent key.
5. Quantise to 256 colours if the page is indexed, save beside the source, and record the step and the output's SHA-256 in the level's texture provenance.

## Night

- **The face stays readable at night.** Marigold Plaza's plan: a prelit dial face, lit after dusk. The German village brightened its clock markings after a 23:00 capture showed them dim; prelit materials keep their colour when the scene's lights dim ([Day, night and the sky](day-night-and-sky.md) has the lighting recipe).
- A lit face helps reading and can complement the sky, window lights and other day/night cues ([above](#which-half-of-the-day)).

## Verification

1. **Plain-Python tests** (the Linux container): labels unique per style, every label inside its box, `label_fit` passes and hands are continuous across the hour. If the design uses a fixed-hour aperture, `require_cue(style, cue)` can check that cue; it does not validate the sky. [`test_dial_numerals.py`](numerals-and-dial/test_dial_numerals.py) is the pattern.
2. **The reference model** (`timeline.py`) asserts the ring cells for both halves and every Numerals value, and the hands at 10:08 (minute 48°, hour 304°); the real-VM test compares the director with it (HOWTO T4).
3. **D1** from the layout data (`dial_fraction`), and again on the grey-box render.
4. **Captures** (desktop engine, then cast1 at 1080p): 10:08 and 22:08 (or 14:40) for each style, at 720p and 1080p with a 1:1 crop; 05:59, 06:00, 17:59, 18:00 for an aperture dial; 11:59:59 and 12:00:00 for a ring dial; dusk and 23:00 for night readability; a reversed dial if the village has one.

## Pitfalls

- **D6's old wording** ("00-11 on the outer ring, 12-23 inside") is not what either village ships: both draw one ring at a time in the same places (the German village's cells 280 to 283, Yule Lads' Cove's 281 and 282).
- **A lit face switching at dusk and dawn** may be similar during both transitions; assess it together with the sky and the rest of the scene.
- **Pure black ink** on a composited or painted dial becomes a hole.
- **Roman at 720p** smudged at Yule Lads' Cove's legacy 24-hour size (0.31 m, XXIV); size Roman I–XII labels for the resolution with `tallest`.
- **Serifs** close the gap between neighbouring I's at dial size.
- **The minute and hour hands at the same depth** z-fight at 12:00; offset them (the German village puts the minute hand 2.5 cm in front).

## Open items

- Marigold Plaza's aperture and lit face are decided but not built or captured.
- The Liberation Serif reproduction test skips in `wf-linux-test:local` until the image is rebuilt with `task linux-test-image` (the Dockerfile has had `fonts-liberation` since 2026‑12‑13; the test passed that day in a one-off container with the package).
- TV readability of each style has not been checked on a real television at viewing distance.
- The 10 px guideline comes from one level's renders; no village has measured a threshold.

---

Provenance: the HOWTO's "Dial and camera" (D1, D6) and "Time"; the German village plans (`docs/plans/2026-11-21-cuckoo-village.md`, `docs/plans/2026-11-24-german-cuckoo-village-day-night.md`) and its `bavaria.py`, `forth.py` and `timeline.py`; the "Dial: which half of the day" and "Numerals" sections of the Yule Lads' Cove plan (`docs/plans/2026-12-02-icelandic-cuckoo-village.md`) and its `numerals.py`, `scene.py`, `timeline.py` and `director.py`; the dial section and decisions of the Marigold Plaza plan (`docs/plans/2026-12-12-mexican-cuckoo-village.md`) and its `textures/compose_dial.py`. The Tide Harbour panel-numeral plan (`docs/plans/2026-11-24-tide-panel-numeral-design.md`) concerns side-panel digits, not a dial; its lesson (one shared scale and baseline for every digit, never each glyph fitted on its own) is kept in the seven-segment geometry.
