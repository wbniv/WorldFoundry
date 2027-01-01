# The Marigold kit

The parts two Mexican cuckoo clock villages share: Marigold Plaza ([`mexican_cuckoo_village`](../mexican_cuckoo_village/README.md)) and the planned island village. One kit, two layouts: Will, 2026‑12‑13, "2 versions using the same resources". The plan is [2026-12-12-mexican-cuckoo-village.md](../../docs/plans/2026-12-12-mexican-cuckoo-village.md#two-versions-one-kit).

**The rule:** nothing here imports a village. Shared numbers come in through the layout module a function is given; whatever differs (a house site, a stair's points, `ground_z`) is an argument. [`tests/test_marigold_kit.py`](../../tests/test_marigold_kit.py) checks that, and that the parts build from both layouts.

| File | What it holds |
|---|---|
| [marigold_mesh.py](marigold_mesh.py) | The plain-data mesh and scene, and the block shapes |
| [marigold_clock.py](marigold_clock.py) | The clock as a function of the time: hands, numeral rings, sun and moon, hatch and the hour calls, and whether everything fits on the dial |
| [marigold_cast.py](marigold_cast.py) | The four performers and the Xoloitzcuintli: meshes, texture atlas, skeletons, and the same posing arithmetic as the engine |
| [marigold_troupe.py](marigold_troupe.py) | The show: the promenade and the three solos as a function of the time, every performer's place and bones |
| [marigold_life.py](marigold_life.py) | The village's life by the clock, the date and the settings: sky and lights, windows, candles, houses, papel picado, fountain, seasonal sets; the model and its zForth |
| [marigold_dressing.py](marigold_dressing.py) | The things that life moves or switches: strings, candles, beds, water, ofrendas, lanterns and the piñata |
| [marigold_expr.py](marigold_expr.py) | Formulas written once, turned into both the Python model and zForth |
| [render_cast.py](render_cast.py), [cast_sheet.py](cast_sheet.py) | The design sheets of the cast (Blender, then one page) |
| [marigold_kit.py](marigold_kit.py) | The parts: clock house, dial, hands, numerals, aperture, hatch, the Xoloitzcuintli, bays, performers, houses, portales, fountain, stairs, lookouts, docks |
| [marigold_materials.py](marigold_materials.py) | Which picture or tone a face gets, each map's real size, and how the build cooks it |
| [marigold_camera.py](marigold_camera.py) | The Journey and Still as a function of the clock, and the self-test |
| [marigold_forth.py](marigold_forth.py), [marigold_director.py](marigold_director.py) | The zForth director, compiled from the camera, the clock, the troupe and the life one for one; [`tests/verify_marigold_forth.py`](../../tests/verify_marigold_forth.py) checks it in the real VM |
| [marigold_clearance.py](marigold_clearance.py) | The build gate: the camera route clears the scenery, and the front view sees the show |
| [marigold_export.py](marigold_export.py) | The gates and the Blender export a village's `generate.py` calls |
| [textures/](textures/) | The Codex texture maps, prompts, provenance and catalogue (the cast uses four, the village the rest) |

A village keeps its `layout.py` (the numbers, the route and its timing), `scene.py` (its ground, and which parts stand where), `timeline.py`, `director.py`, `generate.py` and `build.sh`. The names start with `marigold_` because the build tools follow plain module names, not packages.

**After any change here,** rebuild every village that uses the kit. A change meant to alter nothing must leave the level files byte-identical: `git diff --stat` is then empty for them.
