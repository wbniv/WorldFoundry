# Cloudgate Gompa

A cuckoo clock monastery above the clouds: a terraced village, a switchback stair, a cliff monastery with a gate-tower dial, prayer flags, long horns, masked dancers, a drummer and a yak that calls the hour. Second pass (2026‑12‑02): the doors swing open and the dancers walk out of them, the stable yak steps out for the count, a three-yak caravan crosses the swaying bridge three times a quarter (timed to the Journey), a pack yak and villagers climb the stair, vultures, chimney smoke, a summit plume, a waterfall and water wheel, washing and bunting, butter lamps and a glowing dial at night, and a separately painted dusk. See the plan's "Built" section for what is and is not done (no sound: the engine has no per-level sound hook).

- Plan: [docs/plans/2026-12-02-himalayan-monastery-cuckoo-village.md](../../docs/plans/2026-12-02-himalayan-monastery-cuckoo-village.md)
- Build: `bash wflevels/monastery_village/build.sh` (Blender container) writes `wflevels/monastery_village{,-standalone}.iff`.
- `timeline.py` is the reference model and `director.py` compiles the same programme (via `wflevels/clock_common/clockexpr.py`) to zForth; `tests/verify_monastery_village_forth.py` runs it in the engine's VM.
- Settings (`MonasterySettings`): Camera motion, Window lights, Snowfall (Winter months / On / Off), Show framerate.
- Desktop captures: `capture.py OUT HH:MM:SS... [--still]` (inside the Linux container under xvfb with the dev engine).

**The yaks** (Will: "the yaks are the star of this level") are built in `yaks.py` (geometry: lofted torso with a hump, layered fur locks, mane, tail, legs with hooves and feathering, a broad head with horns, ears, eyes, forelock, beard and ruff, a woven blanket and roped packs) with explicit UVs into the painted 1024 x 512 sheet from `yaktex.py` (original procedural art). `detail` 2 is for the yaks the camera passes close to, 1 for the far herd. `bash wflevels/monastery_village/yak_preview.sh OUT` renders close-ups with Cycles in the Blender container.
