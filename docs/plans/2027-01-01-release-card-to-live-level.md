# Play a level from its release card

**World Foundry 2.0 · Design proposal · 1 January 2027**

Click **Crab Tanks**. The rows above and below slide apart. Its neighbors slip sideways. The screenshot lifts out of the card and grows into the center of the window, leaving a narrow strip of the gallery at the edges. As it settles, the crabs start moving. Close the level and the screenshot slides back into its original slot.

Try the [interactive motion study](2027-01-01-release-card-to-live-level/motion.html). Start with the middle card, then try a corner. Switch **Simulated first frame** to **Late** or **Failed load**, or slow the motion down to inspect the return. This study uses existing stills to stand in for the running engine. Crab Tanks, Lunar South Pole, Condo walkthrough and Triple-axis Tourbillon have a second capture for the handoff.

## How it moves

The selected image should be the one continuous point of attention. Keep it sharp, upright and in its original proportions. Start loading the level on the same click. Never stretch the animation to match the network.

| From the click | What the visitor sees | What the page does |
|---|---|---|
| 0 ms | The selected card lifts slightly. Its title and description begin to fade. | Measure the visible grid, start the selected player and place a copy of the current image exactly over the original. |
| 0–170 ms | The card surface falls away. A soft shadow separates the image from the row. | Keep the source slot in layout. Lock background scroll without changing the page width. |
| 0–600 ms | Rows above glide up together. Rows below glide down together. The rest of the selected row parts to the left and right. | Leave about 22 px of the nearest neighbors visible on desktop and 10 px on narrow screens. Dim them to half strength. |
| 0–680 ms | The picture travels toward the center and enlarges smoothly. The rows settle just before it arrives. | Ease in and out with `cubic-bezier(.42, 0, .16, 1)`. Fade in the title and Close control over the last quarter. |
| At 680 ms or the first scene frame, whichever is later | The picture comes alive in place. | Begin a 90 ms dissolve immediately when both conditions hold. Keep the player stationary and fade only the screenshot. |
| Close · 440 ms | The original picture returns to the card and the rows come back together. | Reverse from the current position, including an interrupted opening. Restore the selected card, scroll position and keyboard focus. |

These timings are starting values. Use a single clock for the opening and move the neighboring rows as groups. Avoid a ripple across every tile. On a slow load, keep the full screenshot at center and show **Loading [level name]…** with real progress when available. A warm load waits invisibly behind the moving image. There is no second Play button.

## Which cards open levels?

Review **all 72 visible demos and 92 visible features** in the [release gallery](2026-12-31-world-foundry-2-release-page.md). Every card representing a runnable level gets a launch target, including feature cards that show the same level as a demo. A platform logo, a general diagram or an editor tool with incidental scenery keeps its current image viewer. Preserve disabled entries and the single condo walkthrough.

**There is a packaging gap.** The local site’s selected browser component exposes eight of the 72 demo IDs. Nine standalone levels are packed into its data file. The ninth, PILOT, needs a selectable entry. The other 63 need individual build and browser checks. These are inventory counts, not evidence that every native level runs in WebGL.

| Card or group | Proposed target or check |
|---|---|
| Snowgoons, Lunar South Pole, Q*bert practice, Marble Madness, World 1-1 through 1-4 | Exercise all eight existing routes. Keep each level’s startup arguments, especially Moon’s texture memory settings. |
| Browser player and Embedded rendering | Both lead to `moon_site01`. Keep the overview map in the launch preset if the browser supports it. |
| Key lighting, Backface culling and Frame stepping | Check `snowgoons`, `qbert_practice` and `smb_w1_3` respectively. Preserve the diagrams and their Engine view switches. |
| PILOT demo | Verify `pilot_demo-standalone` in the player configuration and show the running script. Keep the link from the language example. |
| Impasto shading, Spawn templates, Particle effects | Use `impasto_study`, `spawn_study` and `monastery_village`. Confirm the relevant brushstrokes, robots or snow appear. |
| Translucent materials, Deformed surfaces, Ambient light from Blender | Check `aquarium_blue_shrimp`, `aquarium_jellyfish` and `aquarium_idle` against their captures. |
| Audio-reactive screensavers and Crab Tanks | Verify `crab_tanks` and document the browser’s audio input. A moving idle scene alone cannot demonstrate live audio response. |
| Skeletal rigging, Per-object scale and other study captures | Trace the actual fixture and its assets even if it has no Demos entry. Never silently substitute another scene. |
| Remaining cards | Record the exact target, an explicit reason the card is image-only, or a concrete blocker and next check. Include alternate authoring variants and generated data views. |

Use a reviewed mapping from **section + stable card key** to a level ID and optional startup preset. A demo key comes from [demos.js](../release-2/demos.js). A feature key comes from its original media stem in [features.js](../release-2/features.js), before any diagram switch. An image can appear in both sections. Keep launch data separate from [artwork dependencies](../release-2/sources.json). Validate both against the visibility list.

Generate a small launch manifest from verified player bundles. Each entry supplies the exact allowed slug, frame path, poster, aspect ratio, inputs and build identity. Check that each route selects its own packaged IFF. Reject unknown slugs before the player can fall back to Snowgoons. Mark missing browser support as **Screenshot only** with a reason during rollout. Count those gaps until resolved. Eight playable demos are the first milestone.

## From the grid to the engine

1. **Make the whole card operable.** In [gallery.js](../release-2/gallery.js), use one native button labeled “Play [level]” with a hit area covering the card. Keep an independent enlarge action, diagram toggle and existing links above it. Make them siblings so keyboard and touch interactions never trigger two actions. If a diagram is showing, dissolve to its engine capture in the original slot as the card lifts. Update the Demos introduction and preserve the image viewer for static artwork.
2. **Measure the layout the visitor actually sees.** The [grid](../release-2/style.css) contains individual articles. After filters, group visible cards by measured top edge within a small tolerance. Use the closest row boundaries to calculate a common vertical displacement for each side. Move same-row neighbors horizontally as two groups. A single column needs only vertical motion. Leave missing neighbors absent at the ends of the grid.
3. **Animate a copy in a full-window layer.** Keep the real grid intact. Animate only visible neighbors and a one-row buffer, clipping the rest. Anchor the selected image to its fitted pixel rectangle, including letterboxing. Give the player its final dimensions from the start. Translate and uniformly scale the screenshot from its measured bounds into that rectangle. Use transforms and opacity in the Web Animations API. Reserve space for player controls, safe areas and Close. Recalculate on resize, rotation or viewport changes. Keep the player instance alive.
4. **Mount one player behind the picture.** Reuse the site’s `@wbniv/browser-game-player` component and its verified, same-origin frame. Start it eagerly on activation, at its final size, with input and audio gated during the move. Never mount a frame for each thumbnail. Preserve the gallery’s offline image mode when opened from disk. Exercise gameplay over a local web server and the protected preview.
5. **Wait for the first scene.** Track arrival and frame availability independently for each launch. In the inspected 0.1.6 adapter, `ready` follows `Module.callMain()`. Neither that event nor iframe load proves the level is visible. Add a validated first-scene-frame notification to the player adapter and host, tied to the current instance. First test an existing render or presentation hook against known scene captures. Exclude startup clears and loading screens. If a reliable signal needs an engine change, propose that hook separately for approval. A fixed delay cannot establish readiness.
6. **Hand over control.** Once both signals arrive, reveal the real canvas, focus it without scrolling and expose the level’s controls. Preserve the player’s gesture requirements for sound and fullscreen. Keep Close reachable throughout, including while the game owns keyboard focus. Exit fullscreen before closing. Forward an unhandled Escape through the player’s validated host channel.
7. **Return safely.** Close, Escape and browser Back cancel the same session. Restore the poster before disposing of the frame. Stop audio and input, abort outstanding work, remove listeners and ignore late messages from superseded sessions. Preserve filters, search, scroll, diagram choice and focus. For a failed load, timeout or lost context, keep the picture with **Retry**, **View screenshot** and **Back to cards**. Retry only the selected level.

Use a labeled modal with background focus contained, visible keyboard focus and a polite status announcement. For reduced motion, leave rows stationary and switch directly to the centered poster with the same loading and return behavior. On phones, keep the controls usable in either orientation. Never force rotation or fullscreen.

## Delivery and proof

1. **Audit and package.** Compare [the web build](../../CMakeLists.txt#L1333), level manifests and [gallery checks](../../tests/test_release_gallery.py) with the sibling site’s `browser-player.json` and selected component receipt. Produce a coverage report for both sections. Start with Moon and Snowgoons, then verify the remaining six configured routes and PILOT. For broader coverage, separate shared runtime files from selected level data or use small verified packs. Keep unrelated levels out of the first download. Check scripting, renderer, memory and external input needs per level.
2. **Prove the handoff locally.** Implement the grid motion and player lifecycle behind a test switch. Compare a warm start with a throttled cold start. Record click, request start, arrival, first scene frame, reveal and first accepted input. Confirm loading overlaps the move and the first visible scene matches the card. Compare the poster with the opening camera and prepare a matching capture where the jump is distracting.
3. **Exercise every mapped card.** Test three, two and one columns, first and last rows, a single search result, filtered gaps, partial scroll, tablet rotation and reduced motion. Cover keyboard, touch, quick cancellation, replay, failed downloads, stale events and repeated opens. During a live run check movement and release, sound, Close and Back. After closing, require zero player frames and no continuing audio. Keep screenshot-only behavior covered too.
4. **Stage the private preview.** The existing site script `scripts/deploy-preview.sh` copies gallery files only. Extend its allowlist to include the host code, launch manifest and verified bundles under the same protected origin. Check the Worker challenges anonymous requests for the page, scripts, frame, WASM and data. Verify signed-in playback and deep scrolling before sharing. Preserve the password and keep the public site unchanged.

**Completion requires** a tested target for every eligible card, an accounted-for inventory with no silent omissions, and a recording of the outward motion, first-frame handoff and return on both desktop and phone. Track any native-only gaps explicitly. This document and its motion study leave the live gallery unchanged.
