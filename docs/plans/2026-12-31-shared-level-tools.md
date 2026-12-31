# Compile the level tools once and share them between checkouts

## Context

Every level build runs a handful of our own tools (`iffcomp`, `levcomp`, `textile`, `cdpack`, `catalog`, the Blender add-on's `wf_core`). The container images hold only the Rust compiler, so each new checkout compiled its own set, even when the source was the same as next door. On 2026‑12‑31 that cost **150 s** in a new worktree. Will, 2026‑12‑31: “why did you have to compile the tools? aren't they prebuilt in the container? seems like they should be”.

Putting them only in the image would tie an image rebuild to every tool change (33 since October), and an image could then hold a different version from the checkout using it. Will had no objection to the rebuilds, so the Blender image now holds a copy as well: it is used when it matches the checkout exactly, and an out-of-date image costs one compile, never a wrong tool.

## Approach

[`scripts/level_tools.py`](../../scripts/level_tools.py) fills the paths every build already uses (`wftools/<crate>/target/release/<tool>`) from one store per machine, `~/.cache/wf-level-tools`. A tool is compiled only when the store has no copy of that version. No level script changes.

A version is a hash of the crate's source and lock file, every crate it uses by path, `RUSTFLAGS`, the compiler and the Linux release. The host, the Ubuntu 24.04 container and the 26.04 Blender container therefore never exchange binaries.

```mermaid
flowchart TD
    A[Level build, pack script or task] --> B[scripts/level_tools.py]
    B --> C[Hash source, lock file,<br/>compiler and Linux release]
    C --> D{Stored and undamaged?}
    D -- yes --> E[Put it in this checkout<br/>if it differs]
    D -- no --> K{Same version in<br/>the Blender image?}
    K -- yes --> E
    K -- no --> F[cargo build --locked]
    F --> G{Source unchanged<br/>while compiling?}
    G -- yes --> H[Store it for every checkout]
    G -- no --> I[Use it here only]
    H --> J[Tool at its usual path]
    I --> J
    E --> J
```

- **Containers.** [`scripts/in-linux-container.sh`](../../scripts/in-linux-container.sh) mounts the store at `/level-tools`.
- **Image.** [`scripts/build-blender-image.sh`](../../scripts/build-blender-image.sh) builds Blender and the compilers as `wf-blender-base:local`, then [`docker/Dockerfile.level-tools`](../../docker/Dockerfile.level-tools) compiles the tools into `/opt/level-tools` and gives `wf-blender:local`. `task blender-image-tools` repeats only the second step, so a tool change never needs the hour-long Blender build, even when Docker's cache is empty. The Ubuntu 24.04 test image does not hold them.
- **Callers.** `wf_level_build_tools`, the Clocks, Aquarium and Advent pack scripts, `task levels-build`, `task tools-build`, `task build-test-tools` and every task that needs `cdpack`.
- **Safety.** Each stored file is checked against its recorded SHA‑256 before use. Files are put in place in one step, so a running build keeps the copy it started with.
- **Upkeep.** Copies unused for 60 days are removed. Deleting the store is safe. `WF_LEVEL_TOOLS_STORE=off` compiles in place, as before.
- **Once only.** The pack scripts treat `scripts/level-build.sh` as an input to every level, so the next Clocks, Aquarium or Advent regeneration rebuilds all its levels one time.

No mockup: the only visible output is one line naming what was compiled or taken from the store.

## Verification

1. A checkout without tools gets them from the store. **PASS**

   ```text
   first checkout:       level-tools: compiled: iffcomp-rs, levcomp-rs, textile-rs, cdpack-rs, wf_attr_edit, wf_py
                         tools ready in 150442 ms
   tools deleted, again: level-tools: from the store: iffcomp-rs, levcomp-rs, textile-rs, cdpack-rs, wf_attr_edit, wf_py
                         tools ready in 525 ms
   ```

2. A level built with stored tools is the same as one built with freshly compiled tools. **PASS** (Pier Boogie, Blender container)

   ```text
   level identical with stored and freshly compiled tools: 9308ef01a605d1ae
   ```

3. `scripts/in-linux-container.sh python3 -m pytest -q tests/test_level_tools.py` and the suites of the changed scripts. **PASS** for the change

   ```text
   tests/test_level_tools.py: 9 passed
   with the pack, producer and main cd.iff suites: 33 passed, 8 failed
   the same 8 in the main checkout, without this change: 4 passed, 4 failed
   ```

   Four of the eight need level files this partial checkout does not hold.

4. The Blender image supplies the tools to a checkout with an empty store. **PASS**

   ```text
   task blender-image-tools (first build): 236 s, 25 MB in /opt/level-tools
   level-tools: from the image: iffcomp-rs, levcomp-rs, textile-rs, cdpack-rs, oas2oad-rs, wf_attr_edit, wf_py, prep
   9102 ms, nothing compiled
   Signal Cathedral built in the new image: exit 0, 27 s
   tests/test_level_tools.py: 12 passed
   ```

   Building from the listed source alone also exposed a fault in the first version: `prep`'s list left out `.hpi` headers, so a change to one would have kept the old `prep`. Fixed, with a test that compiles `prep` from its listed files only.

### Checklist

- [x] **Tests.** [`tests/test_level_tools.py`](../../tests/test_level_tools.py): sharing, changed source and going back, other compiler or flags, damaged copy, failed compile, off, removal after 60 days.
- [x] **Real target.** The Blender container, on a complete level build.
- [x] **Generated files fresh.** The Pier Boogie rebuild differs from the committed level only because the committed one predates the lamp settings; restored, not committed.
- [x] **Baseline failures.** Failing before this change too: `test_aquarium_update_skips_and_rebuilds_only_affected_tank`, `test_every_tracked_level_is_built_or_listed`, `test_generated_bundle_matches_the_manifest`, `test_build_script_reproduces_the_generated_bundle`. All four were fixed afterwards on 2026‑12‑31; the last two now pack their own bundle and are renamed.
- [x] **Docs.** [CLAUDE.md](../../CLAUDE.md), script help.
- [x] **Before and after evidence.** Timings above.

**Not verified:** a full Clocks, Aquarium or Advent regeneration, and `task levels-build`, with the new step. They call the same function that step 2 ran. Also not run: a full `task blender-image-public` through the new two-step script (about 50 minutes); the base is the image already in use, retagged.
