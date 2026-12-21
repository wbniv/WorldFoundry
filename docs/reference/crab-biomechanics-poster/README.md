# How crabs move

[![A3 poster showing an Atlantic ghost crab step, a claw hinge, swimming beats and seven portraits](poster.png)](crab-biomechanics-a3.pdf)

[Print PDF](crab-biomechanics-a3.pdf) · [Browser version](poster.html) ·
[Research and references](../crab-research.md) · [Level plan](../../plans/2026-12-21-crabs.md)

Print one landscape A3 sheet at actual size. The PDF has embedded fonts,
vector drawings and clickable sources. The PNG is a 90 dpi preview.

The joint overlay illustrates the [proposed shared crab skeleton](../../plans/2026-12-21-crabs.md#shared-skeleton-proposal).
It marks the leg pivots for the walking study. The 27-joint authoring plan
also includes eyes and movable fingers. The [ray demonstration](../../plans/2026-12-21-unified-animation.md)
shows the working animation stages. The crab drawings predate a playable rig. The three poses simplify
the contact sequence and the graph shows frequency only. Each portrait
has its own scale. All illustrations are drawn by [art.py](art.py).

Run `task poster-crabs` from the repository root with Python 3, Playwright
for Python, Chrome or Chromium, the IBM Plex Sans, Serif and Mono fonts,
and Poppler's pdfinfo and pdftoppm. [make_poster.py](make_poster.py) checks
the names and source URLs against the research notes, prints [poster.html](poster.html),
checks the PDF page count, dimensions and links, and renders the preview.
[Layout review](layout-review.json) lists estimated SVG margins in left,
top, right, bottom order. After editing, inspect the rendered PDF for
overlaps within the page.
