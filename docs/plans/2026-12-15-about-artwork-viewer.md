# Full-screen artwork from the About setting

**Request (Will, 2026-12-15):** selecting the artwork in a level's About setting should show the full artwork covering the screen, or nearly so with restrained ornamentation.

## Behavior

- Selecting the About artwork opens a screen-filling viewer on TV and touch layouts. Preserve the artwork's aspect ratio and scale it to fit; center it over a dark, unobtrusive backdrop with a small border and a clear close hint.
- Back closes the viewer and returns to the same About sheet and focused row. Touch users can tap the image to open it and use the visible close control or device Back gesture to dismiss it.
- Keep the existing Name and Version information and thumbnail in the About sheet. The viewer must show the original artwork, including its full composition, at its original resolution; the Gompa source is 1200 × 675. Update the packaged level artwork and its loader to carry that image alongside the thumbnail. Do not change settings values or save behavior.
- If a level has no picture, leave its current explanatory state in place and do not open an empty viewer.

## Implementation

The current About control is rendered separately by `wfsource/source/game/runtime_property_ui.cc` (TV) and `wfsource/source/game/runtime_property_touch.cc` (touch), while shared navigation and Back handling live in `engine/runtime_property_form.*`. Viewer state and input are implemented. Extend the artwork package and loader to retain the source image, and render it as a texture rather than emitting a rectangle per pixel; the current rectangle renderer makes the 256 × 144 thumbnail visibly pixelated and does not scale to the original. Fit the entire image to the available bounds. Keep the image inside the level bundle and preserve the existing thumbnail presentation.

## Verification

- [x] Check the shared form opens and dismisses the viewer, returns to the About row, and refuses to open an absent card.
- [x] Compare each rebuilt clock's original image dimensions and RGB bytes to its source.
- [x] Build the Android engine and APK, run focused property-presentation and touch-layout tests, and capture the viewer on cast1 at 1920 × 1080.
- [x] Exercise the About touch target, close button and Back in the touch-layout harness at Pixel dimensions; the viewer returns to the About row without producing a rectangle per image pixel.
- [x] On the Pixel at 2244 × 1008, tap About and Close and inspect the full image and its proportions. A right-edge system Back swipe also returned from the artwork to the About sheet (J‑095205d34bce; cleanup completed).
- [x] Check an artwork source with a non-16:9 aspect ratio on cast1: Tide Harbour's 1440 × 900 [original](../diagnostics/about-tide-original-art-cast1-2026-12-15/input-frame-007.png) fits with side margins, without cropping (J‑aff8c86553ac; cleanup completed).
- [x] Exercise the viewer on a Metal device: Codemagic's Mac mini M2 rendered Gompa's [full artwork](../diagnostics/about-artwork-metal-2026-12-15/gompa.png) at 1280 × 720.

The Metal bitmap pass temporarily disables indexed-palette mode for artwork and glyphs, then restores the scene's mode; this prevents an indexed level from interpreting RGB artwork as palette indices. The shader regression checks and Metal device capture pass.

## Status

The level exporter now stores the 256 × 144 thumbnail and original RGB artwork together in an `ABUT` version 2 payload. The viewer uploads the original as a texture and draws it at the largest size that fits the screen. All 19 rebuilt clock levels have been checked against their source image dimensions and pixels. The TV and touch form share viewer state; the thumbnail remains in the About row. The Clocks APK passed its bundle and ABI checks.

On cast1, job J‑6b273d2f0496 installed APK SHA-256 `c77f53cb2a8d5089206a1f8e72e8c60fc39e51e5240156a84e3bd74f0f4e5df0`, opened Gompa's [original artwork](../diagnostics/about-original-art-cast1-2026-12-15/input-frame-007.png), and returned to the [About sheet](../diagnostics/about-original-art-cast1-2026-12-15/input-frame-009.png) on Back. Cleanup completed and the device reported ready.

The final APK, SHA-256 `66c2fd2bccd4238c18538f172e9867ea5a8cec0b22b4b7533314195ec2c6fe6a`, adds a visible touch Close background and keeps the existing Metal scene shader unchanged. On cast1 J‑4c160f6baa9b, Gompa's [original](../diagnostics/about-original-art-final-cast1-pass-2026-12-15/input-frame-006.png) opened and Back returned to [About](../diagnostics/about-original-art-final-cast1-pass-2026-12-15/input-frame-008.png); cleanup completed. An earlier attempt J‑b61cedf467c1 showed the image but the process was killed by signal 9 before the Back check; the cause was not established. On Pixel J‑057f81547c3e, Tide Harbour's [original](../diagnostics/about-original-art-pixel-2026-12-15/input-frame-009.png) opened from the touch About card, and [Close returned to About](../diagnostics/about-original-art-pixel-2026-12-15/input-frame-011.png); cleanup completed. A follow-up system Back attempt J‑0bd1a011608c was inconclusive: the displayed level changed independently and the target left the foreground before the gesture was sent; coordinator cleanup completed.

After the Pixel was unlocked, retry J‑095205d34bce opened Tide Harbour's [full artwork](../diagnostics/about-pixel-back-pass-2026-12-15/input-frame-003.png), sent a right-edge system Back swipe, and captured the [About sheet](../diagnostics/about-pixel-back-pass-2026-12-15/input-frame-005.png). The session completed and restored its temporary device settings.

Codemagic [build 55](https://codemagic.io/app/6aafa6886ab3f21cf431a6cb/build/6b20ff239b345c83c150fde2) compiled the macOS Metal backend, opened Gompa's viewer through the debug bridge and captured its full artwork on a Mac mini M2. Its headless smoke, FPS and deterministic comparison checks passed. The overall workflow failed later in the separate windowed loading-screen check, which reported missing loading artwork; it skipped the remaining window close-path checks. The macOS build configuration includes QuartzCore explicitly for the current Xcode SDK.

**2026‑12‑16: the Mac workflow passes, and the capture now proves it shows the artwork.** Build [56](https://codemagic.io/app/6aafa6886ab3f21cf431a6cb/build/6b227c7ef480bc923a7894f5) passed its About check on the wrong page: the settings form had gained pages, so a fixed number of key presses stopped short of About, and the check accepted any picture. `tests/capture_metal_about_artwork.py` now presses Down past the last page, where About always is, and fails under 20,000 colours (the artwork has about 460,000, a settings page about 1,200). Build [6b2281c9](https://codemagic.io/app/6aafa6886ab3f21cf431a6cb/build/6b2281c9f43b99ef37bf880a) passes every step ([artwork](../diagnostics/apple-loading-2026-12-16/mac-about-artwork.png)).
