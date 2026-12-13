# Numerals and the dial: attached resources

The files a village plan or build copies or imports for its clock dial. The standard they implement is [numerals-and-dial.md](../numerals-and-dial.md); the main guide is [How to build a cuckoo clock village](../../cuckoo-clock-village.md).

| File | What it gives a plan |
|---|---|
| [dial_numerals.py](dial_numerals.py) | The labels: 24-hour rings in three styles (`runes`, `roman` with XXIV for 00, `arabic` 00 to 23), `ROMAN_12` for a 12-hour dial, `position_angle` (clockwise or reversed). Runes and Roman letters as flat straight strokes, no font (`GLYPHS`, `strokes`, `width`, `quad`); seven-segment digits as boxes (`seven_segment_boxes`). `fit` and `tallest` (every label clear of its neighbours, the minute ticks and the boss). Which half of the day: `ring_cells` (one ring of one style at a time), `aperture` (sun 06:00 to 17:59, moon otherwise), `face_lit`, and `unambiguous` (proves a cue tells every reading from the one 12 hours later). `hand_revs` (continuous hands, optionally reversed). `label_pixels` (an estimate of a label's height on screen). `dial_circle` and `compose_numerals` (draw numerals onto a generated dial texture by script, never by the image generator). Plain Python; Pillow for the compositing helpers. |
| [example_dial.py](example_dial.py) | The worked example: the three 24-hour styles' early and late rings, and a 12-hour Roman dial with its aperture and lit face by day and at night. Writes `example-dial.png`. |
| [example-dial.png](example-dial.png) | The example's picture (stand-in colours, not art). |
| [test_dial_numerals.py](test_dial_numerals.py) | The tests: labels, strokes inside their boxes, fit, the ring switch, the aperture's and a lit face's ambiguity, continuous hands; and that the module rebuilds Yule Lads' Cove's labels, strokes, boxes, ring cells, hands and seven-segment digits, the German village's 24-hour labels, Roman ring and reversed dial and hands, the Yule Lads' Cove plan's pixel heights, and (when the font is present) Marigold Plaza's composited dial byte for byte. |

**Using them.** From a village's generator, `layout_data.py` or texture script:

```python
import sys; sys.path.insert(0, '<repo>/docs/howto/cuckoo-clock-village/numerals-and-dial')
import dial_numerals as DN
```

Copy the file into the level only if the level must build without this tree; otherwise import it, so a fix reaches every village.

**Running the tests** (in the container, never on the host):

```
scripts/in-linux-container.sh python3 -m pytest -q docs/howto/cuckoo-clock-village/numerals-and-dial/test_dial_numerals.py
scripts/in-linux-container.sh bash -c 'cd /src/docs/howto/cuckoo-clock-village/numerals-and-dial && python3 example_dial.py'
```

**Not extracted** (gaps):

- **The Liberation Serif test skips in the built linux-test image until it is rebuilt.** [`Dockerfile.linux-test`](../../../../docker/Dockerfile.linux-test) installs `fonts-liberation` since 2026‑12‑13, but the local `wf-linux-test:local` tag was not rebuilt then (under 8 GB free). The composite was proved that day in a one-off copy of the image with the package installed: `compose_dial.py`, now calling `compose_numerals`, wrote a `dial-face-numerals.png` byte-identical to the shipped one (SHA-256 `98efaf92…f848c3`), and the reproduction test passed.
- **The meshes.** Turning strokes and boxes into faces needs each level's mesh helper (Yule Lads' Cove's `scene.stroke` and `scene.box`, the German village's `Part.beam`); that stays in each generator.
- **The director's Forth.** The ring switch is three lines a style in each level's director, with that level's cell numbers and word names; the sub-HOWTO shows the pattern.
- **The fit's tick and boss radii** are not constants of Yule Lads' Cove's `numerals.py`: its timeline self-test passes 0.86 of the dial radius and 0.1 m, and the test here does the same with the original 1.95 m radius multiplied by the current scale, rather than reading it from the level.
- **The German village's Roman and 24-hour strokes** (`bavaria.dial_numerals`, `dial_24h_numerals`) use fixed sizes for its 0.35 m label ring; only the labels and angles are shared.
