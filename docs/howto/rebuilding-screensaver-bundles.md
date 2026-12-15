# Rebuilding the Clocks and Aquarium bundles

`wflevels/clocks-cd.iff`, `wflevels/aquarium-cd.iff`, and `wflevels/aquarium-menu-cd.iff` are generated local outputs. They are not source assets and are not committed. Their Android asset entries are symlinks to the corresponding local bundles; the Aquarium Dream's separate generated `aquarium-screensaver-cd.iff` is also local.

The committed `wflevels/clocks-menu.manifest` and `wflevels/aquarium-menu.manifest` define the level roster and order. Each listed `*-standalone.iff` is a committed input. The packer is built from `wftools/cdpack-rs`; the relevant `shell.fth` or `shell-menu.fth` and `ui-font.wfga` are committed. Clocks level builds also consume the concept art named in `scripts/clock_about.py`. The individual level sources, asset dependencies and generated schemas remain in the repository.

- `task clocks-update` rebuilds changed clock levels and packs the Clocks bundle. `task build-clocks-apk` runs that update before packaging.
- `task aquarium-update` rebuilds changed aquarium levels and packs the single-tank and menu bundles. `task build-aquarium-screensaver-apk` also builds the Dream variants and bundle before packaging.
- `task build-cd-iff-aquarium` packs only the single-tank bundle from the existing standalone level.
- `task clocks-check` and `task aquarium-check` regenerate from committed sources and compare tracked outputs. The generated bundles are built during those checks but are not compared against a committed bundle.

Incremental build nodes track the packer, shell, UI font, manifest and every standalone level, and rebuild if an output is missing or an input changes. The container build pins the toolchain used for level regeneration. A level build can also have source-specific dependencies; its build script and dependency mapping remain authoritative.
