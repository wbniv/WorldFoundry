# Cloudgate Gompa renderer spikes (2026‑12‑06), saved as a patch

The `/tmp/wf-gompa-deploy` worktree held three opt-in engine experiments that were never committed. The
2026‑12‑07 cleanup removed the worktree and left its files only in
`.worktree-preservation/gompa-deploy.tar.gz`. On 2026‑12‑12 the engine changes were saved here as
[`gompa-deploy-renderer-spikes.patch`](gompa-deploy-renderer-spikes.patch) (10 files, 154 insertions, 9
deletions) so the archive could be deleted. The patch is a `git diff` from the worktree's base commit
`808a76f07`. It applies cleanly there (`git apply --cached --check` against that tree) and does **not** apply to
the current branch, because `game.cc` and `display.cc` have moved on. Treat it as reference for repeating an
experiment, not as code to merge. The engine needs Will's permission for any change.

| Spike | Files | Results |
|---|---|---|
| **Mipmapping test.** Android only. Mailbox 235 (the live **Mipmapping test** setting) sets `wf_gompa_mipmap_spike`. The backend then runs `glGenerateMipmap` on each 4096‑square atlas, again after any sub-image update, and switches minification to `GL_LINEAR_MIPMAP_LINEAR`. Logs `GOMPA_MIPMAP_TEST` and `GOMPA_MIPMAP_GENERATED`. | `game.cc`, `backend_modern.cc` | 19.98 → 29.74 → 19.97 presented FPS, off/on/off: [path to 30 FPS, "Mipmapping worktree spike"](../2026-12-05-gompa-path-to-30-fps.md). Superseded by production mipmapping: Textile-packed mip levels (`5d2c651b9`), and the **Mipmapping** row in `global_settings.inc` calling `SetMipmappingEnabled`. |
| **Shader repeat within a packed tile.** Material flag `TEXTURE_ATLAS_REPEAT` (2048), `Material::AtlasRepeatRect`, `SetAtlasRepeat` on the backend and its draining wrapper. The vertex shader projects object-space position onto the face's dominant plane at 0.25 per metre. The fragment shader samples `rect.xy + fract(uv) * rect.zw`. | `material.cc/.hp`, `renderer_backend.hp`, `backend_factory.cc`, `backend_modern.cc`, `rendobj3.cc`, `static_mesh.cc` | Original 1,662 terrace faces, without the four-metre fragments; about 4,920 fewer submitted triangles; 19.88–20.01 FPS against 19.20–20.00 for the original before and after, in cast1 job J‑08b179623201: [Gompa 30 FPS summary, "Atlas texture repeat"](../2026-12-12-gompa-30-fps-and-snow-summary.md#atlas-texture-repeat). The generator and exporter side (`wf_atlas_repeat`, `generate.py:120`; `flags \|= 2048`, `export_level.py:812`) was already committed at the base. |
| **Page-flip profile scopes.** `wf_profile::PostFrameScope` adds page-flip, final-flush and swap sections (CPU and wall clock) to the five-second `frame-profile:` window. It also zeroes the frame after `end_frame`, so a modal settings screen that renders without `update()` cannot carry time over. | `runtime_profile.hp`, `display.cc` | The page-flip, final-flush and swap rows of the path-to-30-FPS investigation's profile table. Not on the branch today. If that measurement is wanted again, this is the code to port. |

`atlas-repeat-spike:` (first eight materials) and `GOMPA_MIPMAP_*` are the log lines these spikes print.
None of this archive's built outputs were kept. That means the 18 frozen coordinator APKs (520 MB) and the
rebuilt `clocks-cd.iff` and `monastery_village.iff` with its standalone twin. Rebuilding them needs the patch
on `808a76f07` plus the level build.

The atlas-repeat investigation and the raw evidence folder `docs/investigations/2026-12-05-gompa-30-fps/` were condensed on 2026‑12‑12 into the [Gompa 30 FPS summary](../2026-12-12-gompa-30-fps-and-snow-summary.md); the raw files were not committed.
