# How a yak walks: an A3 poster about animating four-footed animals

**Status: plan, awaiting Will's go-ahead.** The mockups below are real layouts with real artwork and computed diagrams; the poster itself is not built.

## Context

Will, 2026‑12‑15: "now i want you to make an a3 poster about animating and movement of 4-footed animals (yaks in this case)", and "use codex for artwork for this poster ;-)".

Cloudgate Gompa's yaks used to skate: each planted hoof slid 23.9 cm a step. Since 2026‑12‑03 (`a6dcd19ef`) a hoof stays exactly where it lands, and Will noticed on the TV: "the yaks don't seem to 'slide' like they did before!! :-D". That fix is the story of the poster. The [yak gait study](2026-12-03-yak-gait-study.md) holds the measurements; the sources for the rest are in the table below.

## The poster

One A3 portrait page in the family of the [sea star](2026-11-20-sea-stars-poster.md), [lava lamp](../reference/lava-lamp-poster/README.md) and [tide](../reference/chao-phraya-tide-poster/README.md) posters. It is for someone who likes animals or animation and has never rigged a leg. Read top to bottom it says: most people get this wrong, here is the order, here is why feet slide, here is the cure.

**Option A, natural-history plate (recommended).** It reads as a real animal, so the diagrams below it look like facts about one.

[![Poster with the natural-history plate](2026-12-15-yak-walk-poster/poster-plate.png)](2026-12-15-yak-walk-poster/poster-plate.html)

**Option B, Himalayan mineral colours.** Closer to the level's prayer flags and painted beams, and bolder from across a room; less like a real coat.

[![Poster with the Himalayan-style painting](2026-12-15-yak-walk-poster/poster-thangka.png)](2026-12-15-yak-walk-poster/poster-thangka.html)

| Part | What it says | Where it comes from |
|---|---|---|
| Painting | one yak, three hooves down and one in the air | Codex, following leg positions from our walk |
| 46.6 % | how many walking animals in museums, textbooks and toy shops are posed wrong, of 307 checked | [Horváth et al. 2009](https://arago.elte.hu/sites/default/files/QuadrupedGaitErrors_CB.pdf) |
| Strip | the four steps of a cycle, one hoof in the air in each; the lift is drawn three times higher than the level's 6 cm, and says so | computed from `timeline.leg_pose` |
| 1 Four beats | left hind, left fore, right hind, right fore, a quarter cycle apart | Horváth et al.; `YAK_LEGS` |
| 2 A planted hoof stays put | 23.9 cm before, 0.0 cm now | the gait study |
| 3 One leg, one cycle | ¾ down, ¼ up, 26° each way, and why it is an arcsine | `DUTY`, `REACH`, `LIFT` |
| 4 Distance, not time | hooves stay planted at any speed | `yak_legs` |
| 5 Stopping | end each walk on a quarter cycle | `rest_stride` |
| 6 Uphill | the body tilts, the legs stay upright | `yak_legs`, `grade` |
| 7 Other gaits | pace and trot are the same legs with other start times | [University of Minnesota, pace](https://vanat.ahc.umn.edu/gaits/pace.html) and [trot](https://vanat.ahc.umn.edu/gaits/trot.html) |
| 8 Cow and yak | measured cattle beside our numbers | [Tijssen et al. 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC8294546/) |
| 9 Forth | one leg, in the level's own script | `monastery_village.lev` |
| QR code | the gait study's film | [gait-study.mp4](2026-12-02-himalayan-monastery-cuckoo-village/yaks/gait-study.mp4) |

**What the poster must admit.** We found no study of how yaks walk, so the figures come from 17 dairy cows, and the poster says so. The cows' 0.45 s swing is worked out from their stance time and share of the cycle, not printed in the paper; it stays marked "about". The level's yaks only walk: pace and trot are general knowledge, not something we animated.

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

Both test paintings passed that check at the first attempt, by eye. The knee of the raised leg is the painter's: our legs are rigid and hide under the fur, and the guide draws a bend only so the painting looks alive. Prompts, pictures and provenance are in [`docs/reference/yak-walk-poster/`](../reference/yak-walk-poster/art/PROVENANCE.md). At 167 mm wide on the page the painting prints at about 234 dpi.

## Steps

1. `make_poster.py` in `docs/reference/yak-walk-poster/`, from the mockup script: chosen painting at full resolution, the Forth read out of the shipped `.lev` instead of typed, print sizes in millimetres.
2. `export_poster.py`, from the sea-star poster's: one A3 page, bottom margin at least 6 mm, clickable links and QR code.
3. `tests/test_poster_yak_walk.py`: the printed numbers equal the walk's; the Forth matches the level line for line; every source number has a source; the PDF is one A3 page.
4. `task poster-yak-walk` and `task test-poster-yak-walk`; the poster's README; the docs index.

## Verification

1. `task poster-yak-walk` writes one 297 × 420 mm page with at least 6 mm at the bottom.
2. `task test-poster-yak-walk` passes.
3. Mutation: change `DUTY` to 0.70 in a copy; the test fails.
4. Compare the painting's legs with the pose guide, hoof by hoof.
5. Open every source link, and scan the QR code from the PDF.
6. Read the page at full size: no clipped or overlapping text.

### Checklist

- [ ] Tests
- [ ] Generated files rebuilt
- [ ] Real target: the PDF looked at, page edges included
- [ ] Evidence pasted under each step
- [ ] Docs: README, index
- [ ] TODO
- [ ] Commits pushed
- [ ] Cleanup

**Not verified:** a paper print; that needs a person and a printer.

## Out of scope

- Trotting or galloping yaks in the level.
- Changing the walk itself. If drawing a panel shows a fault, it gets its own TODO item.

## For Will to decide

1. **Which painting?** A, the natural-history plate, unless you say otherwise.
2. **The title.** "How a yak walks", unless you want one that puts all four-footed animals first.
