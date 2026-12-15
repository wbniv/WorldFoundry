# Aquarium: an About sheet and Mipmapping in every tank

**Status:** built and checked on the desktop engine; merged to `2026-new-level` 2026‑12‑15 (`4abf17209`); installed on cast1 the same day, where Clownfish passes ([evidence](../diagnostics/clocks-aquarium-cast1-2026-12-15/README.md)).
**Asked for:** every tank of [the Aquarium pack](../../wflevels/aquarium-menu.manifest) gets the standard **About** sheet (name, version, picture), and a rebuild so that it also carries **Mipmapping**.
**Builds on:** [standard level settings](../level-building.md#standard-level-settings), [the Gompa's About sheet](2026-12-12-gompa-about-sheet.md), [the full-screen artwork viewer](2026-12-15-about-artwork-viewer.md), [the tanks' settings](2026-12-11-aquarium-tank-settings.md).

## Design

```mermaid
flowchart LR
  O["11 tank settings types<br/>include about_settings.inc"] --> L["level compiler"]
  G["tank generator"] --> L --> S["standalone level"]
  T["scripts/aquarium_about.py<br/>name, version, picture"] --> C["About card"]
  S --> A["attach the card<br/>last build step"]
  C --> A --> M["menu bundle"]
  G --> D["Dream variant<br/>own compile, no card"] --> B["Dream bundle"]
```

- The include goes after `global_settings.inc`, so the sheet is last and no field id moves.
- One table, `CARDS` in [`scripts/aquarium_about.py`](../../scripts/aquarium_about.py), holds the 12 cards, as `scripts/clock_about.py` does for the clocks. The script, `scripts/about_art.py` and the picture are build inputs of the tank.
- The Dream (screensaver) compiles its own copy of each tank and gets no card. The Dream and its preview take no remote input, so nobody can open the form there, and 12 cards would add 38&nbsp;MB. Only a test tool that starts a tank by name (the `LEVEL` extra) reads that copy with the remote on; its About sheet then says "This level carries no About card". The first version attached the cards there too; the review took them out.
- The form and the viewer are the engine's own and do not change, so the real captures below stand in for mockups.

## The 12 tanks

The name is the tank's row in the menu. Three settings types use a shorter name (Clownfish, Betta, Arowana), and both Thai Reefs share one type.

| Tank | Name on the card | Version | Picture | Source | Standalone before | after |
|---|---|---|---|---|---|---|
| `aquarium` | Clownfish & Sea Anemone | 1.0.0 | [frame-b-1920x1080.png](2026-09-30-aquarium-chromecast/frame-b-1920x1080.png) | Existing concept render from the Chromecast plan | 190,464 | 6,531,072 |
| `aquarium_blue_shrimp` | Blue Shrimp | 1.0.0 | [blue-shrimp.png](2026-12-15-aquarium-about/art/blue-shrimp.png) | Engine capture | 321,536 | 3,209,216 |
| `aquarium_betta` | Calm Betta | 1.0.0 | [betta.png](2026-12-15-aquarium-about/art/betta.png) | Engine capture | 227,328 | 3,110,912 |
| `aquarium_jellyfish` | Jellyfish | 1.0.0 | [jellyfish.png](2026-12-15-aquarium-about/art/jellyfish.png) | Engine capture | 143,360 | 3,024,896 |
| `aquarium_lionfish` | Lionfish | 1.0.0 | [lionfish.png](2026-12-15-aquarium-about/art/lionfish.png) | Engine capture | 868,352 | 3,491,840 |
| `aquarium_plants` | Planted Tank | 1.0.0 | [planted-tank.png](2026-12-15-aquarium-about/art/planted-tank.png) | Engine capture, cropped: grown tank, seed 713 | 1,832,960 | 4,585,472 |
| `aquarium_arowana` | Asian Arowana | 1.0.0 | [arowana.png](2026-12-15-aquarium-about/art/arowana.png) | Engine capture | 348,160 | 3,233,792 |
| `aquarium_tiger_barbs` | Tiger Barbs | 1.0.0 | [tiger-barbs.png](2026-12-15-aquarium-about/art/tiger-barbs.png) | Engine capture | 296,960 | 3,119,104 |
| `aquarium_thai_reef` | Gulf of Thailand Reef | 1.0.0 | [thai-reef.png](2026-12-15-aquarium-about/art/thai-reef.png) | Engine capture | 8,099,840 | 9,547,776 |
| `aquarium_thai_reef_anime` | Gulf of Thailand Reef - Anime | 1.0.0 | [thai-reef-anime.png](2026-12-15-aquarium-about/art/thai-reef-anime.png) | Engine capture | 7,843,840 | 9,324,544 |
| `aquarium_sea_stars` | Sea Stars | 1.0.0 | [sea-stars.png](2026-12-15-aquarium-about/art/sea-stars.png) | Engine capture | 2,342,912 | 4,874,240 |
| `aquarium_discus` | Discus | 1.0.0 | [discus.png](2026-12-15-aquarium-about/art/discus.png) | Engine capture | 1,232,896 | 3,592,192 |

Sizes are bytes. The Aquarium APK holds both bundles, so it grows by about 30&nbsp;MB:

| Bundle | Before | After |
|---|---|---|
| Menu, `wflevels/aquarium-menu-cd.iff` | 26,525,696 | 60,422,144 |
| Dream, `wflevels/aquarium-screensaver-cd.iff` | 26,533,888 | 22,446,080 |

The 12 cards are 38&nbsp;MB, nearly all of it uncompressed full-screen artwork. Both bundles also lost 4&nbsp;MB: since `b7ebf8f5d` (2026‑12‑04) the level compiler stores a one-room level's textures once, in the permanent page, and no longer again in a room page. The textured tanks had not been rebuilt since, or had been put back by `f7d411732`. Their scenes are unchanged (step 3).

Only the clownfish had a clean picture of its own under `docs/plans/` or `android/screensaver/art-src/`. The rest of the art there is framed mockups, labelled sheets, or another level. The other 11 pictures are captures of the rebuilt levels with the framerate number off, made by [`make_art.py`](2026-12-15-aquarium-about/make_art.py).

## Verification

1. Every tank's form shows Mipmapping under Display, and the About sheet with the right name, version and picture; OK opens the full artwork.
2. No `ABOUT_CARD` error in any engine log.
3. The scene is the same before and after the rebuild.
4. Existing field ids do not move.
5. The Aquarium and settings tests pass.
6. The Dream variants carry Mipmapping and no card.

### 1 and 2. Forms, cards and logs: PASS

[`tests/capture_aquarium_about.py`](../../tests/capture_aquarium_about.py) drives the form in the desktop engine, and compares the artwork on screen with the card's picture (mean difference of 255).

```
aquarium: ok, artwork difference 0.65, no ABOUT_CARD line
aquarium_blue_shrimp: ok, artwork difference 0.86, no ABOUT_CARD line
aquarium_betta: ok, artwork difference 1.04, no ABOUT_CARD line
aquarium_jellyfish: ok, artwork difference 0.77, no ABOUT_CARD line
aquarium_lionfish: ok, artwork difference 0.73, no ABOUT_CARD line
aquarium_plants: ok, artwork difference 1.57, no ABOUT_CARD line
aquarium_arowana: ok, artwork difference 0.17, no ABOUT_CARD line
aquarium_tiger_barbs: ok, artwork difference 1.55, no ABOUT_CARD line
aquarium_thai_reef: ok, artwork difference 1.46, no ABOUT_CARD line
aquarium_thai_reef_anime: ok, artwork difference 1.18, no ABOUT_CARD line
aquarium_sea_stars: ok, artwork difference 0.63, no ABOUT_CARD line
aquarium_discus: ok, artwork difference 1.30, no ABOUT_CARD line
```

Mipmapping was read by eye in the Display captures. The first Betta run saved the wrong sheet as "display": the form repeats a held key after 350 ms, and one slow frame was longer. The script now holds a key for one frame and reads the rail back; only Betta was run again with that version.

<img src="2026-12-15-aquarium-about/display-sheets.png" width="900">

<img src="2026-12-15-aquarium-about/about-sheets.png" width="900">

<img src="2026-12-15-aquarium-about/artwork-sheets.png" width="900">

The Planted Tank's seed strip ("Seed: … | Freshwater | Hold A: settings") stays on top of the full artwork. That is the engine's drawing order, not changed here.

### 3. Scenes before and after: PASS, with explained differences

159 frames per tank. No actor moved by any amount in any tank. Pixels are compared at frames 60 and 160, leaving out the framerate number.

| Tanks | Pixels that differ | Cause |
|---|---|---|
| Clownfish, Blue Shrimp, Betta, Jellyfish, Arowana, Tiger Barbs, Discus | 0 | |
| Lionfish | about 12 | not traced |
| Planted Tank (seed 713) | 9 and 18, by at most 10 of 255 | not traced |
| Sea Stars (seed 713) | 15,492 at frame 60, none by more than 32 | rocks use their own mip texture since `62ec9a29a` |
| Thai Reef, Layout Fixed | about 76,000; about 380 by more than 32 | rock mip texture since `62ec9a29a`, and the baked light on the rock came out slightly different |
| Thai Reef Anime, Layout Fixed | about 21,600; about 250 by more than 32 | the same |

The reef rock keeps the same faces and texture coordinates; only baked light values differ (mean under 1 of 255, largest 51). Why the bake differs is not known. Two builds on this machine gave identical files.

Before on the left of each pair, after on the right:

<img src="2026-12-15-aquarium-about/scenes-before-after.png" width="900">

### 4. Field ids: PASS

For all 11 settings types the old catalog is an exact prefix of the new one; only About and its sheet header are added.

### 5. Tests

`scripts/audit-level-settings.py --roster levels` says yes for all 12 tanks (before: 12 missing Mipmapping). `gen-aquarium-settings-assets.py --check` and `verify_aquarium_tank_settings_forth.py` (7 tanks, 0 failures) pass.

Full selection: 601 passed, 32 failed, 15 skipped. The 32:

| Failures | Cause | Now |
|---|---|---|
| 9 in `test_aquarium_tank_settings`, `test_sea_stars_settings`, `test_settings_capabilities_catalog` | they list the sheets, and About is new | tests updated, pass |
| 1 in `test_level_memory_settings` | file missing from the sparse checkout | file added, passes |
| 19 in `test_global_level_settings`, one per clock | built clock levels are not in this sparse checkout | not run here; no clock file changed |
| `test_no_settings_holder_declares…` | `balconysettings.oas`, not touched here | still fails |
| `test_generated_player_variants…` | the test leaves out the rotation timer line and escaping that the Dream builder adds | still fails |
| `test_single_bundle_shares_state…` | the packer lists two inputs the test's command does not; neither file touched here | still fails |

On the merged tree, 2026‑12‑15 21:10: 316 passed and 1 failed (`test_no_settings_holder_declares…`) in the eight affected files, the 19 clock tests included. The review also fixed `scripts/plant_settings_actor.py`, which could not read a tank whose About card is followed by padding, and two Planted Tank expectations.

The last three fail the same way in an export of `f70aa3523`. The Planted Tank count in `test_settings_capabilities_catalog` was already wrong there as well (10 fields, the test wanted 9). After the updates, the six affected files gave 156 passed.

### 6. Dream variants: PASS

Rebuilt in the review, 2026‑12‑15 20:30, after the cards were taken out of the Dream's build:

```text
aquarium-screensaver-cd.iff  22446080 bytes  Mipmapping=24  ABUT=0
aquarium-menu-cd.iff         60422144 bytes  Mipmapping=24  ABUT=24
```

Each tank names Mipmapping twice, and each card shows its tag twice. Every one of the 12 Dream files is its menu tank without the card, to within one 2,048-byte sector.

### Checklist

- [x] **Steps recorded.** Above.
- [x] **Tests.** Run in `wf-linux-test`; counts above.
- [x] **Regression guard.** `tests/test_aquarium_about.py`: card, name, version, picture, Mipmapping and own settings type for every tank.
- [x] **Baseline failures.** Three, named above, confirmed at `f70aa3523`.
- [x] **Generated files fresh.** The `.oad` tests and the phone asset `--check` pass. `task aquarium-check` was not run.
- [x] **Real target.** cast1, 2026‑12‑15: About, its artwork and Mipmapping in Clownfish, 60.4 FPS on screen ([evidence](../diagnostics/clocks-aquarium-cast1-2026-12-15/README.md)). The other 11 tanks were seen on the desktop engine only.
- [x] **Before and after evidence.** The sheets above.
- [x] **Shared state restored.** n/a: no device or shared setting was used.
- [x] **Docs.** The Aquarium row in [level building](../level-building.md).
- [x] **TODO.** Device check and the three old failures added at the merge.
- [x] **Commits.** Merged and pushed, `4abf17209`.
- [x] **Cleanup.** Worktree and branch removed after the merge.

**Not verified:** load time and memory on a device with the larger bundles; 11 of the 12 tanks on a device; `task aquarium-check`; why the reef light bake differs.

## What the rebuild found

Commit `f7d411732` (2026‑12‑14) replaced seven tanks (Clownfish, Blue Shrimp, Betta, Lionfish, Arowana, Tiger Barbs, Discus) with older builds. They lost Speed, Population where they had it, and Mipmapping. This rebuild brings those back; `tests/test_aquarium_about.py` now checks that each built tank holds its own settings type.

The `.lvl` growth is then accounted for: 2,984 bytes for About on those seven, and 1,496 more for Mipmapping on the other five.
