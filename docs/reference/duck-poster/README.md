# Ducks on Walden Pond

[![A3 poster showing five ducks to scale, a black duck leading seven ducklings in line, a paddling stroke and brood sizes](poster.png)](walden-ducks-a3.pdf)

[Print PDF](walden-ducks-a3.pdf) · [Browser version](poster.html) ·
[Research and references](../duck-research.md) · [Plan](../../plans/2026-12-23-walden-ducks-study.md) ·
[Walden Pond clock](../../plans/2026-12-22-walden-pond.md)

Print one landscape A3 sheet at actual size. The PDF has embedded fonts,
vector drawings, clickable sources and two QR codes. The PNG is a 90 dpi preview.

The poster answers four questions for the Walden Pond clock: what the ducks
look like, how they swim, how ducklings follow and how many there are. Its
main finding is that the ducks of 1845 were black ducks and wood ducks, not
mallards. Panel 05 holds our proposals for the level. They are design, not
research, and nothing in them is built.

All illustrations are drawn by [art.py](art.py). The five adults share one
scale. The ducklings' colours are a guess, as the poster says. The side view
of the brood uses the spacing and speed of the wave model in source 12.

Run `task poster-ducks` from the repository root with Python 3, Playwright
for Python, the `qrcode` package, Chrome or Chromium, the IBM Plex Sans, Serif
and Mono fonts, and Poppler's pdfinfo and pdftoppm. [make_poster.py](make_poster.py)
computes the wavelength and the wake angle, checks every printed fact, Latin
name, length and source URL against the research notes, prints
[poster.html](poster.html), checks the PDF page count, size and links, and
renders the preview. [Layout review](layout-review.json) lists the SVG margins
in left, top, right, bottom order. After editing, look at the rendered PDF for
overlaps within the page: the script does not detect them.
