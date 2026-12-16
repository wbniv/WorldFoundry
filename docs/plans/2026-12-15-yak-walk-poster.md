# How a yak walks: an A3 poster about animating four-footed animals

**Status: the landscape poster is built** (2026‑12‑16): [`yak-walk-a3-landscape.pdf`](../reference/yak-walk-poster/yak-walk-a3-landscape.pdf), one A3 page, 420 × 297 mm. Will chose landscape. The portrait mockup stays below for the record; it is not printed.

## Context

Will, 2026‑12‑15: "now i want you to make an a3 poster about animating and movement of 4-footed animals (yaks in this case)", and "use codex for artwork for this poster ;-)".

Cloudgate Gompa's yaks used to skate: each planted hoof slid 23.9 cm a step. Since 2026‑12‑03 (`a6dcd19ef`) a hoof stays exactly where it lands, and Will noticed on the TV: "the yaks don't seem to 'slide' like they did before!! :-D". That fix is the story of the poster. The [yak gait study](2026-12-03-yak-gait-study.md) holds the measurements; the sources for the rest are in the table below.

## The poster

One A3 page in the family of the [sea star](2026-11-20-sea-stars-poster.md), [lava lamp](../reference/lava-lamp-poster/README.md) and [tide](../reference/chao-phraya-tide-poster/README.md) posters. It is for someone who likes animals or animation and has never rigged a leg. It says: most people get this wrong, here is the order, here is why feet slide, here is the cure.

### Landscape: one cycle as a film strip

[![Landscape poster: Himalayan yak, film strip of eight frames](2026-12-15-yak-walk-poster/landscape.png)](2026-12-15-yak-walk-poster/landscape.html)

### Portrait: the four steps as a film strip

[![Portrait poster: Himalayan yak, film strip of four frames](2026-12-15-yak-walk-poster/portrait.png)](2026-12-15-yak-walk-poster/portrait.html)

Both follow Will's directions of 2026‑12‑15:

- **The big yak wears the Himalayan colours; the frames show the realistic one** ("make main yak the himalyan one and use realistic one in animation frames"). Codex repainted the realistic yak without legs ([`body-plate.png`](../reference/yak-walk-poster/art/body-plate.png)); the script puts legs posed by the level's walk under it. Codex draws no leg in any frame, so none can be wrong.
- **Eight frames across the landscape page** ("so you could have the original 8 frames of animation"), an eighth of a cycle apart. Portrait keeps four, one for each step, because the yaks would be too small with eight. An earlier 24-frame version was dropped.
- **A film strip after Muybridge** ("i was imagining a film strip decoration around the frames (think muybridge look)"): perforated film and a numbered grid behind the animal. The grid is fixed to the ground and the camera keeps abreast of the yak. Line 4 is red: the left hind hoof lands on it and stays on it while the yak walks on past.
- **Movement during each step, on both posters** ("this is what makes it realistic rather than sliding"). Panel 2 follows one step at lift-off, half way and landing, on one fixed ground. The body rolls 17.5 cm over three standing hooves; the fourth hoof covers 70 cm, starting and landing at almost no speed and reaching about 2.6 m/s half way.

| Part | What it says | Where it comes from |
|---|---|---|
| Painting | one yak, three hooves down and one in the air | Codex, following leg positions from our walk |
| 46.6 % | how many walking animals in museums, textbooks and toy shops are posed wrong, of 307 checked | [Horváth et al. 2009](https://arago.elte.hu/sites/default/files/QuadrupedGaitErrors_CB.pdf) |
| Film strip | one cycle in eight frames (portrait: four); standing hooves stay on the numbered grid; the lift is drawn three times higher than the level's 6 cm, and says so | computed from `timeline.leg_pose` |
| 1 Four beats | left hind, left fore, right hind, right fore, a quarter cycle apart | Horváth et al.; `YAK_LEGS` |
| 2 During each step | body +17.5 cm, swinging hoof +70 cm, standing hooves 0 | computed from `timeline.leg_pose` |
| 3 A planted hoof stays put | 23.9 cm before, 0.0 cm now | the gait study |
| 4 One leg, one cycle | ¾ down, ¼ up, 26° each way, and why it is an arcsine | `DUTY`, `REACH`, `LIFT` |
| 5 Distance, not time | hooves stay planted at any pace; never count down, because our yaks' legs ran backwards on the way home | [the yak walk fix](2026-12-15-yak-walk-on-the-climb.md) |
| 6 Round a bend | seen from above: a leg fixed to the body sweeps its hoof, up to 60 cm in our level; a pinned hoof stays | `leg_routine`; the yak walk fix |
| 7 Uphill | the body tilts, the legs stay upright | `yak_legs`, `grade` |
| 8 Other gaits | pace and trot are the same legs with other start times | [University of Minnesota, pace](https://vanat.ahc.umn.edu/gaits/pace.html) and [trot](https://vanat.ahc.umn.edu/gaits/trot.html) |
| Footer | the timing is fitted to 17 dairy cows | [Tijssen et al. 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC8294546/) |
| 9 Forth | lines from the level's shared `leg` word, with names in place of its numbers (Will, 2026‑12‑15); they are temporary mailboxes, listed in `make_mockup.py` | `timeline.leg_routine` |
| QR code | the gait study's film | [gait-study.mp4](2026-12-02-himalayan-monastery-cuckoo-village/yaks/gait-study.mp4) |

**What the poster must admit.** We found no study of how yaks walk, so the figures come from 17 dairy cows, and the poster says so. The level's yaks only walk: pace and trot are general knowledge, not something we animated.

## How it is made

```mermaid
flowchart TD
    W["monastery_village/timeline.py<br/>leg_pose, YAK_LEGS, DUTY, STRIDE"] --> G["pose_guide.py<br/>leg positions for the painter"]
    G --> C["run_codex.py<br/>Codex paints the yak"]
    P["prompts/*.txt"] --> C
    C --> E{"Legs match<br/>the guide?"}
    E -->|no| C
    E -->|yes| M["make_poster.py"]
    W --> M
    F["monastery_village.lev<br/>the shipped Forth"] --> M
    M --> X["export_poster.py<br/>headless Chrome"]
    X --> O["A3 PDF, PNG<br/>and layout check"]
    O --> T["test_poster_yak_walk.py"]
```

Only the painting is generated. Every diagram is drawn by script from the walk the level runs, so a changed gait changes the poster, and no text or number comes from an image generator.

## Artwork

Nearly half of human illustrators get a walking animal's legs wrong, and an image generator learns from their pictures. So Codex gets a [leg-position drawing](../reference/yak-walk-poster/art/pose-guide.png) computed from our walk at ⅝ of a cycle, the moment that shows a raised foreleg most clearly.

```mermaid
sequenceDiagram
    participant W as Level's walk
    participant G as Pose guide
    participant C as Codex
    participant R as Reviewer
    W->>G: four hip and hoof positions at 5/8 cycle
    G->>C: drawing, pose prompt, style prompt
    C->>R: painting
    R->>R: 4 legs, 3 down, right fore raised, hind pair apart
    alt legs wrong
        R->>C: same guide, name the wrong leg
    else legs right
        R->>W: keep, log prompt and SHA-256
    end
```

Both test paintings passed that check at the first attempt, by eye. The knee of the raised leg is the painter's: our legs are rigid and hide under the fur, and the guide draws a bend only so the painting looks alive. Prompts, pictures and provenance are in [`docs/reference/yak-walk-poster/`](../reference/yak-walk-poster/art/PROVENANCE.md). At 220 mm wide on the landscape page the painting prints at about 177 dpi.

## Steps

1. ~~`make_poster.py` in `docs/reference/yak-walk-poster/`, from `make_posters.py`: hero painting at full resolution, the Forth read out of the shipped `.lev` instead of typed, print sizes in millimetres.~~ Done 2026‑12‑16. It reuses the reviewed layout (`make_posters.page(full=True)`), scales the 1680‑pixel sheet to 420 mm and gives it a 26‑pixel bottom pad in print. `make_mockup.forth()` reads the Forth for the mockups too. Reading it found a mistake in the typed version: the leg it leans is object 183, `CaravanYak0LegsRL`, the left hind, not the right hind.
2. ~~`export_poster.py`, from the sea-star poster's: one A3 page for each layout, bottom margin at least 6 mm, clickable links and QR code.~~ Folded into `make_poster.py`, landscape only.
3. ~~`tests/test_poster_yak_walk.py`~~ (done): the printed numbers equal the walk's; the Forth matches the level line for line once the names are turned back into numbers; every source number has a source; each PDF is one A3 page.
4. ~~`task poster-yak-walk` and `task test-poster-yak-walk`; the poster's README; the docs index.~~ Done.

## Verification

1. `task poster-yak-walk` writes the approved page or pages, landscape 420 × 297 mm and portrait 297 × 420 mm, each with at least 6 mm at the bottom.

```
$ task poster-yak-walk
task: [poster-yak-walk] python3 docs/reference/yak-walk-poster/make_poster.py
{'pages': 1, 'page_mm': [420.2, 297.0], 'bottom_margin_mm': 6.5, 'links': 10}
```

PASS: landscape only, as approved. The first print left 3.7 mm at the bottom and failed the check; the print bottom pad fixed it.

2. `task test-poster-yak-walk` passes.

```
$ task test-poster-yak-walk
tests/test_poster_yak_walk.py::test_layout_is_one_a3_landscape_page_with_a_bottom_margin PASSED [ 25%]
tests/test_poster_yak_walk.py::test_the_printed_numbers_are_the_walks PASSED [ 50%]
tests/test_poster_yak_walk.py::test_the_forth_is_the_shipped_level_once_names_go_back_to_numbers PASSED [ 75%]
tests/test_poster_yak_walk.py::test_every_source_mark_has_a_source PASSED [100%]
============================== 4 passed in 3.59s ===============================
```

PASS.

3. Mutation: change `DUTY` to 0.70 in a copy; the test fails.

```
$ sed -i 's/^DUTY = .75 /DUTY = .70 /' <copy>/wflevels/monastery_village/timeline.py; pytest tests/test_poster_yak_walk.py
E       AssertionError: assert ('24° behind' in '     How a yak walks  Animating four-footed animals, ...')
FAILED tests/test_poster_yak_walk.py::test_the_printed_numbers_are_the_walks
1 failed, 3 passed in 2.20s
```

PASS. Patching `DUTY` in memory does not work, because `tests/level_modules.py` reloads `timeline`; the mutation has to be in a copy of the files.
4. Compare the painting's legs with the pose guide, hoof by hoof.

```
$ python3 -c 'import pose_guide as G; ...legs(G.PHASE)'      # PHASE 0.625
RL left hind (far) hoof x -0.78 m, height 0.000 m, down
FL left fore (far) hoof x 0.55 m, height 0.000 m, down
RR right hind (near) hoof x -0.42 m, height 0.000 m, down
FR right fore (near) hoof x 0.55 m, height 0.060 m, AIR
```

| Hoof | Guide | `hero-thangka.png` | |
|---|---|---|---|
| left hind (far) | down, furthest back | down, furthest back | match |
| right hind (near) | down, 0.36 m ahead of it | down, ahead of the far hind | match |
| left fore (far) | down, under the chest | down, under the chest | match |
| right fore (near) | in the air, mid‑swing | in the air, hoof just ahead of the planted fore | match; lifted higher than 6 cm, with a bent knee: the painter's, as the plan allows |

PASS, by eye, guide and painting stacked at the same width. The page's claim "three hooves down, right fore in the air" and the alt text "the near foreleg is raised" agree with the guide: the near legs are the right ones.

5. Open every source link, and scan the QR code from the PDF.

```
$ curl -sIL -o /dev/null -w '%{http_code} %{url_effective}' <each /URI in the PDF>
https://arago.elte.hu/sites/default/files/QuadrupedGaitErrors_CB.pdf  200 (no redirect)
https://github.com/wbniv/WorldFoundry/blob/2026-new-level/docs/plans/2026-12-02-himalayan-monastery-cuckoo-village/yaks/gait-study.mp4  200 (no redirect)
https://pmc.ncbi.nlm.nih.gov/articles/PMC8294546/  200 (no redirect)
https://vanat.ahc.umn.edu/gaits/pace.html  200 (no redirect)
$ git cat-file -e origin/2026-new-level:docs/plans/2026-12-02-himalayan-monastery-cuckoo-village/yaks/gait-study.mp4 && echo video-on-origin
video-on-origin
$ pdftoppm -r 600 … ; compare the printed QR's grid with qrcode's matrix for the video URL
QR box 319x319 px at 600 dpi; 49x49 modules (version 8); cell 6.51 px; mismatched modules: 0 of 2401
```

PASS, with one difference from the step as written: no QR decoder exists on the host or in either container image (`zbarimg`, `cv2` missing), so instead of decoding, the QR was read from the PDF at 600 dpi and compared module by module with the code for the video URL; all 2401 match. It is 13.5 mm wide (0.28 mm a module): fine for a phone held close, small from a distance. Not scanned with a phone.
6. Read the page at full size: no clipped or overlapping text.

PASS: the whole page at 90 dpi, and the bottom edge and the Forth panel at 150 dpi, read by eye. Nothing is clipped; the longest Forth line fits its panel.

### Checklist

- [x] Tests: 4 pass; the DUTY mutation fails one
- [x] Generated files rebuilt: the PDF, `poster.png`, both mockups (the Forth now names the left hind)
- [x] Real target: the PDF looked at, page edges included
- [x] Evidence pasted under each step: all six
- [x] Docs: README, index
- [x] TODO: moved to Done
- [x] Commits pushed to `2026-new-level`
- [x] Cleanup: scratch crops and the mutation copy deleted

**Not verified:** a paper print, and a phone scan of the printed QR code; those need a person, a printer and a phone.

## Out of scope

- Trotting or galloping yaks in the level.
- Changing the walk itself. If drawing a panel shows a fault, it gets its own TODO item.

## Decisions

1. **Paintings:** Himalayan colours for the big yak, the realistic yak in the frames (Will, 2026‑12‑15, replacing the opposite choice earlier that day).
2. **Film strip after Muybridge, and movement during each step on every poster** (Will, 2026‑12‑15).
3. **Landscape** (Will, 2026‑12‑16: "landscape poster").
4. **Open: the title.** "How a yak walks", unless Will wants one that puts all four-footed animals first.
