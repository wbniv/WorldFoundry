# Packed textures: a level's pictures can live inside its `.blend`

**Status:** done, 2026‑12‑17. Will approved it the same day ("yes"), after asking why a level needs "an external file instead of everything in a single blender file".

## Context

Blender can store ("pack") a picture inside the `.blend` file. The World Foundry exporter ignored that. It wrote only the picture's *file name* into each mesh, and the texture packer (`textile`) then looked for a file of that name beside the mesh. So a `.blend` with every picture packed still failed to build unless the loose `.tga` files were sent along with it.

Today one of the 29 `.blend` files in `wflevels/` has a packed picture ([`sea_stars_assets.blend`](../../wflevels/aquarium_sea_stars/sea_stars_assets.blend)), and it also keeps the loose file.

## Approach

When the exporter writes a level, it also writes out every packed picture that the exported meshes use, beside the meshes, under the name the mesh refers to. Nothing after the exporter changes: `levcomp`, `textile` and the engine see the same files as before.

The work is in [`export_level.py`](../../wftools/wf_blender/export_level.py), with the file rules in a small module of their own, `packed_textures.py`, that needs no Blender to test.

**The rules**

| Case | What happens |
|---|---|
| Packed, no file of that name there | Written, byte for byte as packed |
| Packed, the same file is already there | Left alone |
| Packed, a different file that an earlier export wrote | Replaced |
| Packed, a different file the exporter did not write | **Export refused**, naming the file. Somebody may have edited it; the exporter never overwrites it |
| Packed as JPEG or another format `textile` cannot read | **Export refused**, naming the picture. `textile` reads TGA, BMP and PNG |
| Two different packed pictures with one file name | **Export refused**, naming both |
| Painted on since it was packed | **Export refused**: the packed copy is older than what is on screen |
| A picture painted in Blender and packed, with no file name | Written as `<image name>.png`, and the mesh refers to that |
| Not packed | As before: the file must be there |

Files the exporter wrote are listed with their SHA-256 in `packed-textures.json` beside the meshes. That list is how it tells its own older copy from somebody's edit.

All refusals are worked out before anything is written, so a refused export leaves the folder as it was.

**Palette materials** name their picture in the `wf_palette_texture` property and not in a node. If a packed image in the file has that name, it is written too.

**Baseline** is the worked example: its generator packs its pictures, so [`baseline.blend`](../../wflevels/baseline/baseline.blend) exports and builds from an empty folder.

## Diagrams

```mermaid
flowchart LR
    B["level.blend<br/>meshes + packed pictures"] --> E["wf_blender export"]
    E --> M["mesh .iff files<br/>(picture names)"]
    E --> T["picture files<br/>(new: from the .blend)"]
    E --> L["level.lev"]
    M --> X["textile: atlas pages"]
    T --> X
    L --> C["levcomp / iffcomp"]
    X --> C
    C --> G["level .iff"]
```

```mermaid
flowchart TD
    P["Packed picture used by an exported mesh"] --> F{"Readable format,<br/>not repainted since packing?"}
    F -- no --> R["Refuse the export, name the picture"]
    F -- yes --> D{"File of that name<br/>already there?"}
    D -- no --> W["Write it, list its SHA-256"]
    D -- "yes, same bytes" --> K["Leave it"]
    D -- "yes, different" --> O{"Listed as written<br/>by an earlier export?"}
    O -- yes --> W
    O -- no --> R
```

No mockup: the only visible change is the text of the export message.

Two things stay as they are. The object schemas (`.oad`) are part of the World Foundry tools, not of a level, so they stay outside the `.blend`. And packing is the author's choice: levels with loose files work as before.

## Verification

1. Run the rules' own tests and the Blender tests in the containers; every case in the table has one.

```
$ python3 -m pytest -q tests/test_packed_textures.py tests/test_blender_addon_export.py tests/test_wf_blender_actor_refs.py   (wf-blender:local, Blender 5.0.1)
1 failed, 27 passed in 30.46s
$ python3 -m pytest -q tests/test_packed_textures.py tests/test_wf_blender_actor_refs.py tests/test_baseline_*.py(3) tests/test_mesh_matte.py tests/test_export_*.py(3) tests/test_clock_dependencies.py tests/test_advent_dependencies.py
126 passed in 90.79s (0:01:30)
$ python3 -m pytest -q tests/test_dfrm_export.py
18 passed, 1 skipped in 4.16s      (skipped: node is not installed)
```

**PASS.** The one failure is the stale Q\*bert golden, which fails the same way without this change (step 2). The UDIM refusal is the one rule without a test.

2. Show that the new Blender test fails without the change.

With `export_level.py` from before the change put back:

```
FAILED test_blender_addon_export_qbert_practice   Export output differs from golden at byte 1072.
FAILED test_packed_pictures_are_exported          check_packed_textures.py line 81, in <module>
2 failed, 2 passed
$ diff -rq <old exporter's output> <new exporter's output>
old and new exporter: identical (19 meshes + .lev)
```

**PASS.** The new test fails without the change, and for a level with no packed pictures both exporters write the same bytes.

3. Build Baseline from its loose files before the change and from the packed `.blend` after it, and compare the finished level byte for byte.

```
before: default-standalone.iff sha256 49159037a8e7f787a8b718df81650d2ed7199d875bb704fd451b54217352e7bf
Packed into wflevels/baseline/baseline.blend : grid.tga, labels.tga, skyday.tga, skynight.tga, skywarm.tga, teapot-labels.tga, uv.tga
after:  default-standalone.iff sha256 49159037a8e7f787a8b718df81650d2ed7199d875bb704fd451b54217352e7bf
baseline.blend: 920,998 -> 932,241 bytes
```

**PASS.** The level did not change, so `wflevels/baseline-standalone.iff` did not either.

4. Copy only `baseline.blend` to an empty folder, export and build there, and compare the finished level with step 3.

```
folder before: baseline.blend
Exported 33 objects to /build/alone/baseline/baseline.lev; wrote 6 packed textures: grid.tga, labels.tga, skyday.tga, skynight.tga, skywarm.tga, teapot-labels.tga
49159037a8e7f787a8b718df81650d2ed7199d875bb704fd451b54217352e7bf  /build/alone/baseline-standalone.iff
49159037a8e7f787a8b718df81650d2ed7199d875bb704fd451b54217352e7bf  wflevels/baseline-standalone.iff
IDENTICAL
```

**PASS.** The export needed only the `.blend` and the schemas from the source tree. The binary build after it also needs the level's two small text files, `textile.flags` and `baseline-standalone.iff.txt`, which I copied in, and Baseline's own memory settings.

5. Run the level from step 4 on the desktop engine and look at the picture.

```
linux: capture frame 120 -> /build/alone/shot.png (1280x720) written, non-black pixels 921600/921600
```

![Baseline built from its Blender file alone](2026-12-17-packed-textures-in-the-blend/baseline-from-the-blend-alone.png)

**PASS.** The grid, the labels and the sky are all textured.

6. Run the add-on's existing export test (its golden `.lev` must not change) on every Blender version of `task blender-matrix`.

`task blender-matrix` could not run: the Blender image has no `curl`, and lacks `libSM`, `libICE` and `libGL`, which the upstream Blenders need. `scripts/install-blender.sh` now downloads with Python where there is no `curl`. The libraries were supplied by hand for this check:

| Blender | Packed pictures (new) | Vertex colours | Face direction | Q\*bert golden |
|---|---|---|---|---|
| 5.0.1 | pass | pass | pass | fails: stale golden |
| 4.5.10 | pass | pass | pass | fails: stale golden |
| 4.2.21 | pass | pass | cannot open the test file | cannot open the test file |
| 4.0.2 | pass | pass | cannot open the test file | cannot open the test file |

**PASS for this change; the golden part could not be checked.** The golden has been stale since `750a8db4a`, and that commit also saved the test file with Blender 5, which 4.0 and 4.2 cannot read. Both are older than this change. Step 2's comparison stands in for the golden on 5.0.1.

**Follow-up, 2026-12-18: `task blender-matrix` runs again.** The image gained `libsm6`, `libice6` and `libgl1` (both Dockerfiles, last layer), `install-blender.sh` reports why a Blender will not start, and the Q\*bert case no longer needs a file every Blender can read. Results of `task blender-matrix` on the rebuilt `wf-blender:local` (from `docker/Dockerfile.blender.public`; Blender 5.0.1, python3-numpy 2.3.5, Pillow 12.1.1, pytest 9.0.2, maturin 1.11.5 as pinned):

| Blender | Q\*bert golden | Face direction | Vertex colours | Packed pictures (new) |
|---|---|---|---|---|
| 5.0.1 | fails: stale golden (byte 1072) | pass | pass | pass |
| 4.5.10 | fails: stale golden (byte 1072); opens the Blender 5 file | pass | pass | pass |
| 4.2.21 | skipped: cannot open the file; regenerated, which differs from the golden in float noise | pass (on the regeneration) | pass | pass |
| 4.0.2 | skipped: cannot open the file; same as 4.2.21 | pass (on the regeneration) | pass | pass |

The matrix still exits 1: the two golden failures are the stale golden (parked item in `TODO.md`), and the two skips are shown as skips, not passes.

How the Q\*bert case works on 4.0 and 4.2: the test asks the Blender whether it can open `qbert_practice.blend`; if not, it regenerates the scene with that Blender from `blender_create_qbert.py` in a scratch copy of the level folder (the shipped `.blend` and `.iff` are not touched) and exports that. Checked on 2026-12-18: a 5.0.1 regeneration exports byte for byte what the checked-in file exports (276,421 bytes, identical), so the regeneration is the same level. 4.0.2, 4.2.21 and 4.5.10 regenerations differ from it in the `slopeA` to `slopeD` fields of two actors, by about 1e-8 (4.0.2 and 4.2.21 agree with each other, 4.5.10 differs from both). That float noise is why the golden comparison is an explicit skip on a regenerated file and not a pass or a failure; the face-direction test and the `wf_core` export still run on it. The generator needed one change for this: upstream Blenders bundle a Python without Pillow, so `_generate_curse_bubble_texture` keeps the committed `curse_bubble_text.tga` when Pillow cannot be imported.

Two things found on the way. `download.blender.org` has answered scripts with a Cloudflare challenge (HTTP 403) since 2026-12-18, so `install-blender.sh` falls back to the official mirrors [mirrors.dotsrc.org](https://mirrors.dotsrc.org/blender/release/) and [ftp.nluug.nl](https://ftp.nluug.nl/pub/graphics/blender/release/), and the tarball and its SHA-256 manifest come from the same mirror (the three mirrors tried gave the same 4.0.2 checksum). `docker/Dockerfile.blender.public` no longer built from scratch (the live build tools raised `gcc-16-base` past the snapshot's, so apt could not install `blender`); its build tools now go in after the snapshot packages. The public image was rebuilt from that file in full (about 50 minutes, mostly the snapshot mirror). `docker/Dockerfile.blender` (the lab stack) has no such step and was not rebuilt: its registry `registry.lab.home.arpa:5000` has no route from this machine, so `task blender-image` fails at `FROM`.


### Checklist

- [x] **Steps recorded.** All six, above.
- [x] **Tests.** `tests/test_packed_textures.py`, and `test_packed_pictures_are_exported` in `tests/test_blender_addon_export.py`; counts under steps 1 and 6.
- [x] **Regression guard.** The Blender test fails without the change (step 2). A second guard covers `install.sh`, whose fixed file list had left out three modules the exporter imports.
- [x] **Baseline failures.** The Q\*bert golden, stale since `750a8db4a`, and its test file that Blender 4.0 and 4.2 cannot open (the matrix now regenerates it for them; see the follow-up under step 6).
- [x] **Generated files fresh.** Baseline rebuilt before and after: same bytes as committed.
- [x] **Real target.** The exporter ran in Blender 5.0.1, 4.5.10, 4.2.21 and 4.0.2; the level ran on the desktop engine. The level's bytes are unchanged, so no device run was needed.
- [x] **Before and after evidence.** Same SHA-256 before and after; the picture under step 5.
- [x] n/a — **Shared state restored.** No device or shared setting was touched.
- [x] **Docs.** [`level-building.md`](../level-building.md#keeping-the-textures-inside-the-blend), [Baseline's README](../../wflevels/baseline/README.md), the script headers.
- [x] **TODO.** Moved to Done. The broken `task blender-matrix` has its own item.
- [x] **Commits.** Only this work's files; see `git log -- wftools/wf_blender/packed_textures.py`.
- [x] **Cleanup.** The unpacked Blenders and the test folders are removed. The worktree goes once this is merged.

**Not verified:** the add-on as installed in a desktop Blender. The installer is tested against a temporary folder; an existing install needs `task blender-install` again to get the new modules. Exporting through Blender's File menu was not tried by hand.
