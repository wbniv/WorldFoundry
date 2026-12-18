# Planted Tank level audit, 2026-12-07

This row is **not complete**. The installed Aquarium app was measured on
chromecast-test-01 in coordinator job J‑8c636a654cc4. The intent selected
`aquarium_plants`, and the screenshot shows the normal saltwater scene. After
45 seconds of warmup, the 30-second capture averaged **14.14 presented FPS**;
successive five-second frame counts were 15.4, 14.6, 14.0, 13.6, 13.8 and
13.6 FPS. These are fixed, non-overlapping windows; the weakest was 13.6 FPS.
The surface reports a 16.683333 ms refresh interval. See
[raw coordinator evidence](device-baseline/) and [recipe](profile.json).
Whole-app snapshots were GL mtrack 35,532 KiB, PSS 110,176 KiB and RSS
158,440 KiB; these are not texture allocations or peak measurements.

The generated level now authors the FPS display enabled. A scratch export and
screensaver cook, built with matching production schema and tools, contain one
room, a 1024×512 PERM page and an empty 0×0 room page. The desktop settings
form opened with saltwater selected. Its level clock advanced from 4.03 to 6.05
seconds before opening and stayed at 7.066348 for eight seconds with the form
open ([samples](pause-values.json), [form](settings-open.png)). The attempted
close did not take effect ([capture](after-close.png)), so resume and a moving
actor remain unverified. The sampled goby was hidden in saltwater and is not
evidence of animation pause. An initial scratch compile using different schema
tools failed a class assertion; recompiling with tools matching the desktop
engine resolved the mismatch.

The six source textures are 256×256. Goby fins, seahorse fins and urchin feet
use transparent materials, and some share their atlas with opaque geometry;
RGB source alpha alone does not establish safe mip filtering. Goby and rock
are freshwater-only in the normal screensaver variant. A scratch Textile cook
produced a goby-rock mip chain, but neither atlas boundaries nor visual quality
and actual runtime residency have been verified. No mip chain is approved for
release and no matched off/on/off comparison has been measured. A live
comparison setting has been added to the existing level settings with an
enabled default. The matching desktop engine builds and its
[settings form](updated-settings-open.png) shows the Rendering section; the
switch and its effect on actual mip residency still need verification.

The installed-app device settings job J‑0208daade28f completed its input
sequence but failed because the app left the foreground. The settings-open
capture shows the scene with no form; the Back input returned to the launcher.
See [device settings evidence](device-settings/). The updated scratch build has
not been tested on the device. Check all settings, resume and moving animation,
complete the texture/material classification and matched comparison, and
verify runtime allocation, loading and memory peaks before closing this row.
The bundle must be rebuilt and deployed only after every Aquarium level passes
its checks.

Local regression tests: `pytest -q tests/test_aquarium_plants.py
tests/test_plant_runtime.py tests/test_planted_screensaver.py
tests/test_plant_atlas_dependencies.py tests/test_tank_dependencies.py`:
46 passed, 2 skipped.

After adding the rendering setting, the matching production desktop engine and
scratch level built successfully. `pytest -q tests/test_global_level_settings.py
tests/test_planted_screensaver.py` reported 62 passed, 2 skipped and one
failure: the existing `balconysettings.oas` declares unrelated Off/On radio
buttons where the suite expects checkboxes. Further attempts to close the
desktop form did not produce a verified resume, so that check remains open.
