# Walden ducks study

**Status: built 2026‑12‑23.** The [poster](../reference/duck-poster/walden-ducks-a3.pdf) is one landscape A3 page. The [study](../reference/duck-research.md) holds the findings and sources. Panel 05 of the poster is a proposal and waits for Will's review.

## Context

Will, 2026‑12‑22: "we need a study for ducks (in the walden pond area). what do they look like? how do they swim? how do ducklings follow? how many? make an a3 poster and open".

The [Walden Pond clock](2026-12-22-walden-pond.md) has a loon, a jay, a fishing bird and a flock of geese in its cast. It has no ducks. Before anyone models one we need to know which ducks belong on a Concord pond in 1845–47 and how a brood moves.

## Approach

Follow the [crab poster](../reference/crab-biomechanics-poster/README.md), the most recent of the A3 family: a research file, a drawing module and one generator that checks itself.

- [`docs/reference/duck-research.md`](../reference/duck-research.md) answers the four questions from primary sources and lists what could not be verified.
- [`docs/reference/duck-poster/art.py`](../reference/duck-poster/art.py) draws five ducks and a duckling as original SVG.
- [`docs/reference/duck-poster/make_poster.py`](../reference/duck-poster/make_poster.py) lays out the page, prints the PDF with headless Chrome and fails if a printed fact is missing from the research file.
- `task poster-ducks` runs it.

**The main finding changes the brief.** The mallard was rare in Massachusetts before the 1930s. Thoreau's journal has no mallard heading. The family duck of 1845 was the American black duck, and the showy one was the wood duck.

## Diagrams

```mermaid
flowchart LR
    S["Sources<br/>Thoreau, Mass Audubon,<br/>swimming papers"] --> R["duck-research.md<br/>findings, proposals,<br/>not verified"]
    R --> M["make_poster.py"]
    A["art.py<br/>five ducks, a duckling"] --> M
    M -->|"facts, names, lengths<br/>and URLs checked"| H["poster.html"]
    H -->|"headless Chrome"| P["walden-ducks-a3.pdf"]
    P -->|"pdfinfo: one A3 page,<br/>12 source links"| L["layout-review.json"]
    P -->|"pdftoppm"| N["poster.png"]
```

## Mockups

[![Ducks on Walden Pond, A3 landscape](2026-12-23-walden-ducks-study/poster.png)](2026-12-23-walden-ducks-study/poster.html)

The built poster. Panel 01 shows the five ducks to one scale, with the mallard greyed out as "not in 1845". Panel 02 shows a black duck hen and seven ducklings in line over her wave. Panels 03 and 04 cover the stroke, the speeds and the brood sizes. Panel 05, on the dark ground, is the proposal for the level. The decision it asks for: a black duck hen with a Ducklings setting of 0 to 12, default 7.

## Out of scope

- Checking the ducklings' down colours against photographs before modelling. No open source described them.
- Building the black duck, the wood ducks and the ducklings into the Walden Pond level. The level itself is still a design proposal.
- Reading today's eBird list for the reservation. The level is set in 1845–47.
- A link from the Walden Pond plan to this study. Another session has that plan open with uncommitted changes.

## Verification

1. `task poster-ducks` builds one A3 landscape page with all 12 source links and at least 6 mm of margin.

```
$ task poster-ducks
task: [poster-ducks] python3 docs/reference/duck-poster/make_poster.py
{'pages': 1, 'page_mm': [420.2, 297.01], 'margin_mm': [10.2, 7.8, 10.9, 7.3], 'sources': 12, 'facts': 19}
```

**PASS** — one page, 420 × 297 mm, the smallest margin 7.3 mm, 12 sources and 19 facts checked.

2. Mutation: change one fact in a copy of the research file. The build fails.

```
$ sed -i 's/| 158\(.\)% |/| 157\1% |/' <copy>/duck-research.md; python3 <copy>/duck-poster/make_poster.py
AssertionError: not in duck-research.md: ['158 %']
```

**PASS** — the poster cannot print a number the research file does not hold.

3. The PDF embeds its fonts.

```
$ pdffonts docs/reference/duck-poster/walden-ducks-a3.pdf
AAAAAA+IBMPlexMono-SmBld             CID TrueType      Identity-H       yes yes yes      4  0
BAAAAA+IBMPlexSerif-SmBld            CID TrueType      Identity-H       yes yes yes      5  0
CAAAAA+IBMPlexSans-SmBld             CID TrueType      Identity-H       yes yes yes      6  0
DAAAAA+IBMPlexSans                   CID TrueType      Identity-H       yes yes yes      7  0
EAAAAA+IBMPlexSans-Medm              CID TrueType      Identity-H       yes yes yes     30  0
FAAAAA+IBMPlexSerif-MedmItalic       CID TrueType      Identity-H       yes yes yes     31  0
```

**PASS** — six faces, all embedded.

4. Look at the rendered page for overlaps.

Rendered at 130 dpi and read twice. The first render had seven faults: a scale bar off the right edge, neck streaks outside the neck, an angle label over a caption, drag figures over the hen's tail, speed labels touching, a count over the seventh duckling and the merganser's bill on a column rule. The second render has none of them. Close-ups at 220 dpi of the wood ducks and the footer are clean.

**PASS** — by eye. The script does not detect overlaps.

### Checklist

- [x] **Steps recorded.** Four steps above, each with output and a verdict.
- [x] **Tests.** The generator's own asserts: 19 facts, 5 Latin names, 5 lengths, 12 source URLs, page count, page size, margins. Run by `task poster-ducks`. There is no separate pytest file, as with the crab poster.
- [x] **Regression guard.** n/a — no bug was fixed. The mutation in step 2 shows the fact guard works.
- [x] **Baseline failures.** None seen. Nothing else was run.
- [x] **Generated files fresh.** `task poster-ducks` rebuilt `poster.html`, the PDF, `poster.png` and `layout-review.json` after the last edit.
- [x] **Real target.** The PDF is the target. It was opened on Will's desktop with `xdg-open`. It has not been printed.
- [x] **Before and after evidence.** n/a — a new document. The plan bundle holds the built page.
- [x] **Shared state restored.** n/a — nothing shared was changed. The mutation ran in a scratch copy, since removed.
- [x] **Docs.** Research file, poster README, this plan, the plan index and the Taskfile description.
- [x] **TODO.** A Done line links this plan.
- [x] **Commits.** One commit of the new files plus hand-staged lines in `TODO.md` and the plan index, which hold other people's uncommitted changes.
- [x] **Cleanup.** No worktree was made. Scratch files are in the session scratchpad.

**Not verified:** the ducklings' colours, Fish's two formation papers, the full text of Prange and Schmidt-Nielsen, and alternate paddling in a black duck on the surface. The [research file](../reference/duck-research.md#not-verified) says what was used instead. The poster has not been printed on paper.
