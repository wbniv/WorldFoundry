# How a yak walks: the A3 poster

[![The landscape poster](poster.png)](yak-walk-a3-landscape.pdf)

An A3 landscape poster, 420 × 297 mm, about animating four‑footed animals, told through Cloudgate Gompa's yaks. The plan, sources and decisions are in [the poster plan](../../plans/2026-12-15-yak-walk-poster.md).

| File | What it is |
|---|---|
| [`yak-walk-a3-landscape.pdf`](yak-walk-a3-landscape.pdf) | the print: one A3 page, links and QR code clickable |
| [`poster.html`](poster.html), [`poster.png`](poster.png) | the page Chrome prints, and a 90 dpi picture of the PDF |
| [`layout-review.json`](layout-review.json) | pages, page size, bottom margin and link count, as the build measured them |
| [`make_poster.py`](make_poster.py) | builds all four from the reviewed layout in [`make_posters.py`](../../plans/2026-12-15-yak-walk-poster/make_posters.py) |
| [`art/`](art/PROVENANCE.md), [`prompts/`](prompts/), [`pose_guide.py`](pose_guide.py), [`run_codex.py`](run_codex.py) | the Codex paintings, their prompts, and the leg‑pose guide they were checked against |

Build and check:

```
task poster-yak-walk        # needs google-chrome or chromium, pdfinfo, pdftoppm
task test-poster-yak-walk   # in the linux-test container
```

The Forth on the poster is read from the shipped `wflevels/monastery_village/monastery_village.lev`, with names for its mailbox numbers; the test turns the names back into numbers and finds each line in the level.
