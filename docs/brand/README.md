# World Foundry brand kit for documents

The look of [worldfoundry.org](https://worldfoundry.org/) ([its design notes](https://github.com/wbniv/worldfoundry.org/blob/main/DESIGN.md)), for reports and press material rendered from Markdown.

| Token | Value | Use |
|---|---|---|
| Surface | `#1a1714` | page |
| Raised surface | `#241f1b` | table headers, code |
| Text | `#f2ede6` | body |
| Muted text | `#b8aea3` | captions, secondary |
| Accent | `#f80000` | molten red: rules, headings' marks, links |
| Border | `#3a322c` | table lines |
| Display font | Anton 400 | titles and section headings, upper case, wide tracking |
| Body font | Space Grotesk 400, 500, 700 | text |

The logo is [wflogo.png](../../wflogo.png), pixel art: show it at a whole multiple of 108×133 with `image-rendering: pixelated`.

[`scripts/wf-brand-html.py`](../../scripts/wf-brand-html.py) renders a Markdown file with `md-to-html.sh`, then applies these colours and embeds the fonts in [fonts/](fonts/), so the page stays self-contained. Both fonts are under the [SIL Open Font License 1.1](https://openfontlicense.org/) ([Anton](https://fonts.google.com/specimen/Anton/license), [Space Grotesk](https://fonts.google.com/specimen/Space+Grotesk/license)); the files are the Latin subsets worldfoundry.org serves.
