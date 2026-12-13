# Palette study: attached resources

The colour study a village plan does **right after its concept art** and before any texture map, flag or mockup is made. The standard is in the village HOWTO, [Palette study](../../cuckoo-clock-village.md#palette-study).

| File | What it gives a plan |
|---|---|
| [palette_study.py](palette_study.py) | Measures the concept painting: 12 colours by coverage (weighted k-means in OKLab), three bands, hue and value histograms, WCAG contrast pairs, value ramps and illustrative day and night grades. `--check page.png palette.json` says how far a texture page strays from the measured palette. |
| [test_palette_study.py](test_palette_study.py) | The tests: deterministic output, honest coverage, the plan's names, WCAG ratios, the page check, no pure-black swatch (black is the engine's transparent key). |

**Using it**, from a village's plan bundle (in the container, never on the host):

```
python3 docs/howto/cuckoo-clock-village/palette-study/palette_study.py \
    --art docs/plans/<plan>/concept-painting.png --out docs/plans/<plan>/palette-study \
    --title "<Village>: colour and palette study" [--named name=#hex ...] [--pair "label|#fg|#bg|use" ...]
bash docs/howto/cuckoo-clock-village/render_pngs.sh docs/plans/<plan>/palette-study
```

It writes `palette-study.html`, `palette.json` and `palette.gpl`. Quantize the PNG to 224 colours if it passes 512 KB. Marigold Plaza's [study](../../../plans/2026-12-12-mexican-cuckoo-village/palette-study/palette-study.html) is the worked example; its `build_palette_study.py` is the thin wrapper to copy.

**Running the tests:**

```
task linux-container -- python3 -m pytest -q docs/howto/cuckoo-clock-village/palette-study/test_palette_study.py
```

**What the study is for.** One measured palette (`palette.json`) that the texture prompts, the flag and string colour banks, the mockups' stand-in colours and the day and night grades all read, so the village keeps the colours the concept art made. Where the plan's own named colours differ from the measurement, the page shows it and the plan says which wins.
