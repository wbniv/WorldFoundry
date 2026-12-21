# World Foundry app badge standard

Status: set D approved by the user on 2026-10-02.

Applies to every current and future World Foundry game icon and TV banner. The game artwork fills the tile; the World Foundry graphic is stamped at bottom-right. TV banners also carry the game name bottom-left.

## Source and crop

Use the repository's [wflogo.png](../../wflogo.png), never the website favicon. Preserve the original source file. Its size is 108 × 133 pixels; the graphic panel is the Pillow crop box **(4, 25, 82, 129)**, with right and bottom exclusive. This removes the top WORLD and right FOUNDRY lettering and all black frame borders, and retains the globe/diagonal/red-square graphic. Keep that 78 × 104 graphic rectangular, preserving aspect ratio, with no square tile or extra side padding. Retain the light grey globes and original white background. Use Lanczos resizing. Add no outer border (white or black) and no side padding.

## Shared implementation

Use [scripts/add-wf-logo.py](../../scripts/add-wf-logo.py) for every stamp. The default reads and crops the original logo automatically; `--logo` accepts an already cropped alternate PNG. Always stamp clean source artwork rather than stamping over a previously badged image.

```bash
scripts/add-wf-logo.py clean-icon.png -o branded-icon.png
scripts/gen-android-icons.py  # regenerate Android game icons
python3 scripts/gen-screensaver-android-icons.py crabs  # standalone WF Crabs
```

| Asset | Badge longer side / shorter canvas side | Placement |
|---|---:|---|
| Legacy square | 0.26 | 0.05 edge margin |
| Legacy round | 0.24 | Inside circle, along bottom-right 45° radius |
| Adaptive foreground | 0.17 | Inside visible circle of diameter 72/108 of canvas |
| TV banner | 0.22 | 0.05 edge margin |

For round and adaptive assets, the entire rectangular badge must stay inside the visible circle. Keep the shared generator's scale and placement parameters for future games. Inspect both square and circular previews before shipping; use fresh APKs and verify the installed resources, since Google TV caches tile art.

This standard supersedes the favicon choice in the [2026-10-01 icons plan](../plans/2026-10-01-android-icons.md).


For an artwork release, increment Android `versionCode` and update `versionName`; each successive published APK must have a higher version code ([Android versioning guidance](https://developer.android.com/studio/publish/versioning)). Verify the icon visible in Google TV's actual app row after installing, as well as the PNGs inside the APK. An installed-APK checksum alone does not establish that the launcher is displaying the new artwork. Preserve launcher settings and app data during refresh attempts.


## Adding a standalone Android screensaver

WF Crabs 0.1 pointed at two unbadged drawables. The APK also contained the default Aquarium mipmaps, so finding a branded PNG somewhere in the archive would have missed the bug.

1. Keep clean artwork in `android/screensaver/art-src/`. Register the flavor in [the screensaver generator](../../scripts/gen-screensaver-android-icons.py). Use `write_icons` for all five densities. Use the shared banner function or stamp a pre-titled 640 × 360 banner once with `badge.add_logo(banner, scale=.22, margin=.05)`.
2. Set the application's `android:icon`, `android:roundIcon` and `android:banner` to `@mipmap/ic_launcher`, `@mipmap/ic_launcher_round` and `@drawable/tv_banner`. Inherit the two adaptive XML files from `src/main/res/mipmap-anydpi-v26/`. Supply the flavor's own PNGs, including `ic_launcher_foreground`. Keep the launcher activity on the application defaults.
3. Add the flavor to [the APK asset checker](../../scripts/check-screensaver-apk-assets.py) and run it from the release build task. It uses Android SDK `aapt2` to follow the compiled manifest and adaptive references, checks the lower-right badge and compares the decoded APK art with the flavor's generated resources. This catches fallback Aquarium artwork even if it carries a valid WF badge.
4. Run the regression checks and inspect a fresh install in the TV app row. A personal-use reservation can defer launcher verification after a successful background install.

For Crabs, run these commands from the repository root with Pillow and the Android SDK available.

```sh
python3 scripts/gen-screensaver-android-icons.py crabs
python3 -m pytest -q tests/test_screensaver_brand.py tests/test_screensaver_apk_assets.py
task build-crabs-apk
python3 scripts/check-screensaver-apk-assets.py crabs android/screensaver/build/outputs/apk/crabs/release/screensaver-crabs-release.apk
```

The shared launcher check covers Aquarium, Clocks, Crabs, Planted Tank and Seahorse Grid. Advent uses separate single-density drawables. The internal Tide and Lava test packages are outside the release roster.
