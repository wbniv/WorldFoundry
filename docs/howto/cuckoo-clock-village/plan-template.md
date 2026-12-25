# <Village name>: a <place> cuckoo clock village

> For an outline first, use the [short flowchart template](outline-template.md). Keep the outline above the detailed sections when expanding it.
>
> **How to use this template.** Copy it to `docs/plans/YYYY-MM-DD-<place>-cuckoo-village.md`, make the co-named bundle
> directory `docs/plans/YYYY-MM-DD-<place>-cuckoo-village/`, and replace every `<...>`. Delete this box. Keep every
> heading, so plans stay comparable; write "not applicable: <reason>" instead of removing one. Read the
> [village HOWTO](../cuckoo-clock-village.md) first: this template says what a plan must contain, the HOWTO says how
> each part is decided. Do not copy an older village's plan: its numbers and its mistakes come with it.
> A plan stops at **awaiting review**. The level is built only after Will approves it.

**Status:** plan awaiting review (or: revision in progress) · **Decisions so far:** <list, or none> · **Proposed level id:** `<place>_cuckoo_village` (a proposal: ids are permanent, so
Will decides) · **Display name:** <name> · **Concept art:** [link](<bundle>/concept.html)

## The idea

Two or three sentences: the place, the occasion, the mood, what calls the hour. Quote the brief in Will's words and
link the concept art. Say what is invented and what is real.

## Artist research and catalogue

If an artist inspired this village, complete this section before writing the first concept prompt, whatever the medium.
Link the searchable catalogue and give its sources, access date, coverage, gaps and attribution issues.
For each selected work, link the reference, describe what you observed and name the design decision it guides.
Carry the references into the relevant sections below and record how the mockups compare with them.

## Region and cultural care

- **Inspiration:** one or two real places, each with cited public sources. Candidates only, none verified until a
  source is read.
- **Customs and events:** what is researched, with citations; what is not certain (say so).
- **Avoid:** caricature, sacred objects used as toys, real family portraits, religious artwork, brands and logos.
- **Review:** who will give an informed cultural review before release, what it checks, and when. Put it in
  "Risks and open questions" if it is not arranged.

## Visual target

The concept art, labelled as a visual target and not a capture. The painting's day, dusk and night looks, and what
must not appear (see the HOWTO's "Concept art" for the Codex recipe). Keep the prompts in the bundle. The day,
dusk and night looks themselves are listed under Mockups, which says what stands in for them when there is no art.

### Palette study

Run the [palette study](palette-study/README.md) on the concept art (HOWTO, "Palette study"), commit its page, `palette.json` and `palette.gpl` in `<bundle>/palette-study/`, and link the page here. State the measured palette (12 colours with coverage and names), the contrast results for the pairs the level must read (numerals, hands, lit windows, flags against sky and walls, accents against walls) and which pairs are weak with the fix chosen for each, and where an earlier colour guess differs from the measurement and which wins. Every later colour decision (texture prompts, flag and string banks, mockup colours, day and night grades) cites this palette.

## Shape and camera

- Footprint (at least as large as the German village, 38 × 24 units), the clock building, the plaza, bays and routes.
- **Dial at least 10 % of picture height** from the held performance view, nothing standing in front of dial, hatch or
  parade.
- Held performance view, Journey keyframes, and a separate path for the touring camera.
- House sites in placement order, as many as the place calls for: no cap and no minimum count (the Houses
  setting). Judge "enough" by the grey-box rendering at maximum settings. Organically scattered by default; some places are
  properly laid out in rows (an arcaded street, a canal frontage), and then the plan says why and passes
  `rows_max=None` to the layout checks.

The numbers live in `layout_data.py` in the bundle, which runs the layout checks and writes `layout.json`. Every
drawing and 3D mockup reads it.

## The cast

- [ ] Choose rigid pivots or [POSE](../pose-rigging.md) per performer. Record forward, up, hinge, bind roll and expected tip direction.
- [ ] Verify neutral, signed joint pulses, opposite-side isolation and four headings on export. For walkers measure planted-foot drift through a turnaround.

A table: each performer, its role, its resting bay, its pivots (arms, head, instrument), its return route. At least
four distinct performers unless the plan has an exceptionally clever or comical reason (HOWTO C1). Plus the hour
animal, its hatch and its doors. **Prefer a bird** (it is a cuckoo clock); any other animal needs a very clever or
iconic reason, stated here (HOWTO C2).

## The show

The hourly show as a sequence (Mermaid `sequenceDiagram`): who appears when, how many calls, the quarter-hour solos,
the exit and return. A state diagram (`stateDiagram-v2`) for any actor with modes. What happens at entry mid-show
and when the clock jumps.

## Time, dial and numerals

Which half of the day the dial shows (HOWTO D6), the numerals, how night reads, and the timeline's source of truth
(`timeline.py`).

## Lessons reused

A table of every element an earlier village already solved (cloth on strings, water, smoke, loading, numerals,
seasonal events, and so on): the element, the earlier village and its write-up, what was reused (mechanism, code,
numbers), and what is assumed to carry over untested. Grep `docs/plans/` and `docs/investigations/` for each element
first (HOWTO, "Assets and care"). Cloth on strings (prayer flags, papel picado, bunting) follows the cloth sub-HOWTO
(`cuckoo-clock-village/cloth-and-flags.md`) and uses its `cloth/` module; the row says which numbers are assumed
(its cost table separates measured from assumed).
Water follows the water sub-HOWTO (`cuckoo-clock-village/water.md`) and its `water/` module; smoke, steam, cloud seas, snow, translucent materials and the coplanar and stacked-face checks follow `cuckoo-clock-village/smoke-and-translucency.md` and its module. The dial (label styles, legibility, numerals composited by script) and scene-level day/night cues follow `numerals-and-dial.md`; seasonal events (table, windows, statuses, swaps) follow `seasonal-events.md`; day, night and the skydome follow `day-night-and-sky.md` and `wflevels/clock_common/sky_dome.py`. Loading art and load time follow `loading-and-load-time.md` (`loading_art.py`, `load_timeline.py`); cost on cast1 follows `measuring-on-cast1.md` (every effect's live setting is measured A/B/A, each in a filled-in `measurement-log.md`). Each row says which numbers are measured for this village and which are estimates carried over from the sub-HOWTO.

## World and life

The ground, hillside, sky (shared skydome builder), day and night recipe, lights, water, effects, the small ambient
life. Which effects are optional settings and why.

## Settings

A table of every Level Settings field: name, default, range, purpose. Include **Houses** (0 to the number of sites designed; no fixed cap), Camera, Time of
day, Parade, any density or effect switches, and **Seasonal events** (On by default), with the candidate events for
this place: date window, source, and "candidate, unverified" until checked. Sound stays off until original or
licensed audio exists. Add the **About** sheet: Name, Version (`1.0.0` to start) and the concept thumbnail chosen for it (see the HOWTO's "About sheet"). Plain read-only rows, no padlock. If the concept art that will supply the thumbnail is not painted yet, name the stand-in, say what it shows that the village must not, and record when it is replaced (Marigold Plaza's open question 17). A mockup replica of the real Level Settings form shows them, About sheet included (never page widgets).

## Models and texture maps

**Every model and kit piece, listed, with its texture map generated and catalogued here.** A plan is not ready
without this section. Codex renders every raster 2D image (texture maps above all, then concept art, sky panorama, loading art, dial blank); plan drawings and mockups are drawn by script from `layout.json` (HOWTO, "Codex renders every raster 2D image").

1. **Model catalogue.** A table: each model or kit piece (façade variants, roofs, arches, steps, doors and windows,
   props, effects, the dial and hands, hatch, the animal, each performer, ground, hillside, skydome), its triangle
   estimate, and the texture page it uses.
2. **Texture pages.** A table: page name, size, tiles or not, UV layout grid, palette, which models use it.
   Palette comes from the concept art's measured palette (the palette study above). State the perm page size chosen: 2048 × 2048 (16 MiB) is the art budget, not an engine limit (the engine's perm limit is 8192 × 8192), and textile-rs can grow it to
   4096 × 4096. The level is the only thing running, so use all the VRAM that still fits on cast1: say what a bigger
   page would buy and cost, and how the largest page that fits will be found by measurement (HOWTO, "Assets and
   care").
3. **Generated.** Codex's image generator renders every page from prompts that Claude writes (never painted by hand
   or procedurally). Prompts live in `wflevels/<id>/textures/prompts/`, the full-resolution PNGs in
   `wflevels/<id>/textures/src/`, and `PROVENANCE.md` records tool, date and prompt. Each result is checked by eye;
   failures are redone and noted. Text and numerals are composited by script, because image generators misdraw them.
4. **Catalogue in the plan.** Small quantized thumbnails inline, a link to each prompt and source image, and the total
   size committed.
5. **Respect.** No real portraits or religious artwork, and no literal copy of the concept's figures.

## Mockups

All are self-contained 1440 × 900 pages with a same-basename PNG, under 512 KB each and 8 MB per bundle, rendered with
`render_pngs.sh` and looked at:

- Overhead plan, front elevation, and the Houses drawing at three counts with sites numbered.
- **Grey-box renderings of the layout at maximum settings**, from **2 to 4 camera angles**: a live 3D page of
  flat-shaded blocks for façades, roofs, the clock building, the plaza, the hillside, the bays, and stand-ins for the
  dial, hatch and animal. Maximum settings means Houses at its maximum and every density and effect switch at its
  fullest, so the page shows the busiest the village gets. Choose the angles to answer different questions: the held
  performance view (dial, hatch and parade unobstructed), a Journey keyframe, a high oblique view of the whole
  footprint, and the touring camera's hillside path or a street level view. Each angle is its own page with a
  same-basename PNG, and the plan names the angle and what to check in it.
- **Wireframe** view of the same scene, at least from the performance view and the oblique view.
- The palette study page (`palette-study/palette-study.html`, from the concept art).
- Day, dusk, night and performance looks: the concept art where it exists, labelled as a target; where it does not,
  drawings from the layout data, labelled as drawings (say which).
- The settings form replica, with its About sheet (name, version, concept thumbnail).

**Defects the grey-box found:** a short list of what the grey-box and wireframe views showed that the drawings did
not (a lookout that cannot see the square, strings that cover the arches, a route through a house): what, in which
view, and the fix or the open question. A plan that finds none says so.

## How it fits together

Mermaid diagrams of the mechanism: a flow from clock time to the show, the settings path, the build pipeline. Render
the page and confirm each one drew (quote labels that contain `@`; use `<br/>` for line breaks).

## Cost and budget

How triangles, draws and overdraw will be measured on cast1, and the budget they are measured against. Do not state
a measured number the plan has not measured. Candle glow, marigolds, water and other independently benchmarkable
features each get their own live switch, compared by the [pack HOWTO's procedure](../combine-levels-chooser-and-screensaver-launch.md#2-use-the-same-list-in-a-screensaver) (one APK, repeatable view, FPS visible, several timed windows, transitions excluded).

Measure with the [cast1 measurement module](measuring-on-cast1.md): `frame_profile.py` for the engine's windows and the A/B/A comparison, `presented.py` for a `profile` job's presented frames and its gate. Fill in its [measurement log](measuring-on-cast1/measurement-log.md) for each effect and report the numbers in the module's table shape, so plans stay comparable.

### Minified surfaces

A table of the village's big tiled surfaces (ground, terraces, hillside, roofs, long walls, water): the surface, the view it is seen from (the held view, which Journey keyframes), whether its texture is minified there (more texels than screen pixels), the mip and atlas risk (bleeding at lower mips, alpha cutouts, palettes), and the A/B/A measurement planned in Phase 0: the global Mipmapping setting off and on in the same build on cast1, presented FPS, frame pacing and GPU memory (HOWTO, "Minified surfaces"). If no surface is minified, say why.

Record the actual `MIPMAP_TEXTURES` build inputs and verify the built assets and target backend; a default-on global switch alone does not add mip levels. Separately state whether the level has distance-based geometry LOD, how its variants switch, and how close and distant views, popping and performance will be checked. Mipmaps are texture filtering, not mesh LOD. Keep independently tested features live-switchable in the same build and seek permission for any needed engine change.

## Build and gates

The directory (`wflevels/<id>/` with `build.sh`, `timeline.py`, `forth.py`, the Blender generator, `README.md`), the
order of work (the HOWTO's Process), and the gates: the layout checks print "layout holds together", the timeline
self-test, the VM test, the PC run, then device checks in the HOWTO's batch order.

Two gates that every plan needs, from the [level checklist](../screensaver-level-checklist.md#design-and-authoring):
an engine capture beside the visual target, checked against a written list of what must match; and, for every moving
part, what it is mounted on, with a test of the model that the mounts hold. A check that the engine matches the model
does not count: it passes when the model is wrong.

## Implementation phases

Divide the build into phases after the HOWTO's Process, each ending at a gate that Will reviews before the next starts. Give a Mermaid flowchart of the phases and their gates, and a table with, for each phase: the deliverable; the gate (the checks that must pass); what is measured on cast1; the tier of agent that builds it (T0 to T4, with a one-line reason); the estimated agent runs; what Will reviews before the next phase; and what can run in parallel. The usual split, to adjust to what the plan found:

0. **Approval and risk spikes:** the open questions answered, the cultural review arranged, and on cast1 whatever could change the design (cloth, overdraw, the perm page, a doubtful sightline).
1. **Grey-box level:** layout, cameras, clock building, bays as boxes, every house site; the layout checks in the engine; a cast1 baseline at maximum settings.
2. **The clock first:** `timeline.py`, the director, the VM test, hands, hatch and calls; entry-time and clock-jump tests.
3. **The troupe** and the hour animal: pivots, the show, the solos, the return routes.
4. **The village:** the kit, the houses and their order, the texture maps cooked into the perm page.
5. **Life and effects**, each behind its own live setting, and the seasonal sets.
6. **Settings and phones:** the holder, the form, the phone asset, the tests, and the About sheet (version constant, thumbnail in the level's chunks).
7. **Verify, pack and devices:** the acceptance checklist, a sustained cast1 run; the cultural review is the release gate.

The parent TODO entry carries the phases as an inline checklist, not as separate items.

## Acceptance

The HOWTO's acceptance checklist, copied here with this village's specifics, plus anything particular to this
place. Then the general verification checklist from the shared plan template
([`~/python-tui-lib/templates/todo/plan.md`](../../../../python-tui-lib/templates/todo/plan.md), "Verification →
Checklist"), ticked as the work lands.

## Risks and open questions

The questions for Will, the cultural review, anything the plan could not decide, and what would change the design.
Mark decisions as they are made: `Decisions (Will, YYYY‑MM‑DD: "...")`.

