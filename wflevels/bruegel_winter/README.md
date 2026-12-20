# Winter on the Ice

A 3D Clocks village based on [Pieter Bruegel the Elder’s *Winter Landscape with Skaters and Bird Trap*](../../docs/plans/2026-12-20-bruegel-winter-village.md), Brussels, inv. 8724. The skaters occupy the bend of the river. Two crows, feeding birds and a propped plank share the near bank. A dragon banks over the fields while two players pass a ball on the near ice.

[Desktop captures and verification](../../docs/diagnostics/bruegel-winter-2026-12-20/README.md) · [Loading illustration](../../docs/plans/2026-12-20-bruegel-winter-village/loading.png)

## Building and checking

Run from the repository root. The first two commands are for a new settings registration or a fresh desktop runtime.

```sh
task gen-oas-headers
scripts/in-linux-container.sh scripts/build-wf-game-container.sh --dev
bash scripts/clocks-levels.sh update bruegel_winter
python3 scripts/pack-clocks-bundle.py
pytest -q tests/test_bruegel_winter.py
scripts/in-linux-container.sh xvfb-run -a python3 wflevels/bruegel_winter/capture.py /build/winter banking Ice NightArabic journey Panel day Empty FullFront hour
```

Select **Winter on the Ice** in the Clocks menu, or run the standalone file in a development build with `-L/path/to/wflevels/bruegel_winter-standalone.iff`. Use the pack's 2048 × 2048 permanent texture page. The capture tool sets the VRAM options, fixes the wall clock, and checks the actual camera coordinates before saving each frame.

## Reviewing the scene

- **Still** holds the river view. **Journey** follows a closed spline four times per quarter and returns for the skating procession. Camera inspection mailbox 690 selects normal behaviour at 0, Still at 1 and the views in `layout.REVIEW` starting at 2.
- Hands show local time. The light override changes the sky, lights, skater tints and windows independently. The optional Arabic ring changes at noon and midnight. Houses selects 0–12 sites, ten by default.
- **Parade** sends four skaters across the ice for eight seconds each quarter and 24 seconds on the hour. The crow on the belfry bows once per hour counted. Turning off skaters also hides the skating procession.
- **Dragon**, **Birds**, **Skaters** and **Background** are independent live switches. Watch at 10:08 local time for the dragon directly over the bend. The flight repeats every 80 seconds. Compare with the Panel shot at that same time with the dragon hidden.
- The director poses each actor from wall time, so settings changes and clock jumps require no simulation catch-up. Each animated mesh uses a basis and five shape keys. The director interpolates between neighbouring poses with the existing Morph deformer. The test runs the director in zForth and checks the weight range, clock, camera, visibility and switch isolation. Geometry checks cover pose topology and coplanar overlaps on static scenery.

## Art and implementation

The [museum record](https://fine-arts-museum.be/nl/de-collectie/pieter-i-bruegel-winterlandschap-met-schaatsers-en-vogelknip) identifies the panel. The About sheet uses the [public-domain reproduction](https://commons.wikimedia.org/wiki/File%3ABruegel%2C_Pieter_%28I%29_-_Winterlandschap_met_schaatsers_en_vogelknip%2C_1565.jpg) archived with the plan. The [measured palette](../../docs/plans/2026-12-20-bruegel-winter-village/bruegel-1565-rmfab-8724.json) sets the colours of the figures, trees, distant fields and architectural details. It also guided the painted [sky](textures/haze.png) and [surface atlas](textures/winter.png). The atlas has snow and ice across the top, with plaster and timber below. The build exports both textures as RGB TGA files. The loading illustration was generated from the banking shot and the original painting. The clock, dragon and choreography are additions. All geometry is generated locally. Neither the modern playmat nor a calendar illustration is used as a level asset.

Camera, dial and exporter conventions follow the other native villages. The clock uses the shared day/night, skydome and numeral helpers. The level is silent.
