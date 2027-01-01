# Play World Foundry levels from a separate gallery

**Deployed to the password-protected preview · 1 January 2027**

| Page | What visitors see | What happens on click |
|---|---|---|
| [What’s new in World Foundry 2.0](https://preview.worldfoundry.org/v2/) | 92 features only | A picture opens in the image viewer. **Demos** and **Play in browser** lead to the playable gallery. |
| [Play World Foundry](https://preview.worldfoundry.org/v2/play/) | 72 demos, then 34 examples under **Features in action** | A card opens its level in place. The expand button still enlarges the artwork. **← What’s new** returns to the release page. |

**In the January 1 build, 106 playable cards opened 74 distinct scenes.** All 72 demos had their own routes. The feature cards reused 22 of those demos and added two studies, the spotted ray and the three pines. The other 58 features stay on the release page. Both pages share the existing password.

## Playback review · 1 January

[Watch two launches of Robot lineup](2027-01-01-release-card-to-live-level/playback.html) from the staged gallery in Chrome. The silent recording shows the actual WebAssembly player at a desktop viewport of 1152 × 720. Both launches returned to the original scroll position and removed the player frame.

**Next fix · Smooth the return.** Select **First return · ¼ speed** under the recording. The poster briefly appears near its original size, expands again and then settles as the rows return. This is easiest to see around 8.6 seconds. The rows and poster should move back together in one continuous motion.

1. Inspect the first paint after **Back to cards** in [the close handler](../release-2/play/launch.js). Record the poster bounds before and after replacing its keyframes and reversing playback. Check the short card fade separately from the longer poster movement.
2. Keep the poster at the player bounds until the reverse animation starts. If the window changed size during play, use the current card rectangle as the destination.
3. Replay a center card and a corner card, then close while opening. Check that the poster shrinks continuously, the caption reappears only as it lands and the grid returns without a jump. Repeat with reduced motion enabled.

**Viewport check · PASS.** Crab Tanks stayed in the same player as Chrome changed from 390 × 844 to 844 × 390 and back. The canvas and controls fit inside the frame in both orientations. Closing removed the frame and preserved the search for Crab Tanks.

## Try the transition

On the playable page, search for **Crab Tanks** and select the card. The screenshot grows into the center while the engine loads. Use **Back to cards**, Escape or browser Back to return to the same search and scroll position. Clear the search and try a card in the middle of a full grid to see the neighboring rows slide apart.

Try the [interactive motion study](2027-01-01-release-card-to-live-level/motion.html). Start with the middle card, then try a corner. Switch **Simulated first frame** to **Late** or **Failed load**, or slow the motion down to inspect the return. This study uses existing stills to stand in for the running engine. Crab Tanks, Lunar South Pole, Condo walkthrough and Triple-axis Tourbillon have a second capture for the handoff.

## How the deployed transition works

| Time | What happens |
|---|---|
| On selection | The gallery measures the visible cards, keeps the original grid in place and starts one player behind the picture. |
| First 170 ms | The card background and copy fade out. If the card shows a diagram, its engine capture fades in when available. |
| First 600 ms | The rows above and below slide apart. Neighbors in the same row move sideways. About 22 px remain visible at the edges on desktop and 10 px on narrow screens. |
| First 680 ms | The picture moves to the center and grows in proportion. The easing curve is `cubic-bezier(.42, 0, .16, 1)`. The title and return button fade in near the end. |
| Once centered and drawn | The picture fades over 90 ms to reveal the live canvas. If the scene is still loading, the centered screenshot stays visible with a loading indicator. |
| On close | The player is removed and the animation reverses from its current position. A full return takes 440 ms. Focus returns to the originating card. |

The [player adapter](../release-2/play/adapter.js) uses Emscripten’s first `postMainLoop` callback after [the engine’s web tick](../../wfsource/source/game/game.cc#L1238). The [gallery](../release-2/play/launch.js) checks the message origin, source window and player instance before revealing the scene. This keeps a late message from a closed level from taking over a later launch.

Reduced motion skips the slide and zoom. On resize, the gallery finishes the opening and hides the old row copies. A failed load, lost graphics context or 45-second timeout leaves **Retry**, **View screenshot** and **Back to cards** available.

## Dedicated feature studies

**Next step · 2 January.** Follow [One study per playable feature](2027-01-02-feature-studies.md) for all 34 cards in **Features in action**. Keep the spotted ray and three pines. Author 32 new studies. Each feature gets its own subject, interaction and opening capture. Ordinary levels keep their own cards in Demos.

The [January 1 launch mapping](../release-2/play/launch.js) used artwork keys and shared demo routes. The new plan separates study identity from artwork and requires a real demonstration on the appropriate platform before enabling playback.

## Packaging and maintenance

The [staging script](../release-2/play/stage.mjs) builds the [playable page](../release-2/play/index.html) under `/v2/play/` and puts the player frame and assets under `/v2/play/engine/`. The release page omits the entire demo section, including the search box, filters, count and catalog script. Its [PILOT link](https://preview.worldfoundry.org/v2/play/?demo=pilot_demo) opens the Demos page filtered to that example. The playable page mounts a frame only after a card is selected.

The [web build](../../CMakeLists.txt#L1333) packs nine levels, including PILOT, and the UI font. Each of the other 65 scenes has its own compressed file. The browser downloads the selected file and adds it to the engine’s virtual filesystem. Yak gait and both modeled reef studies need the larger texture slots configured in the staging script.

Follow the [build and local test instructions](../release-2/README.md#playable-preview) when refreshing levels. Keep the single condo walkthrough and existing disabled entries. For each new feature, build and check its dedicated study before linking the card. Verify the opening capture, the interaction and the return to the filtered grid.

## Verification · 1 January

**PASS** for local playback and the live password challenge.

| Check | Result |
|---|---|
| Initial browser coverage | All 74 distinct scenes drew a frame in local Chrome. The yak and two modeled reefs passed after the texture slot correction. |
| After separating the pages | The [browser check](../release-2/play/check.py) found 106 playable cards and 74 targets. Snowgoons, Lunar South Pole, Spotted ray and Crab Tanks ran through the new paths. |
| Navigation and controls | Checked the release image viewer, links between pages, held and released movement, Escape, browser Back, interrupted opening, retry, scroll and filter restoration. |
| Layout | Checked the playable gallery at 1440, 390 and 320 px. No horizontal overflow. |
| Automated checks | Five [gallery tests](../../tests/test_release_gallery.py) and twelve preview Worker tests passed. |
| Live access | Anonymous requests for both pages, the launch script, frame, WebAssembly and a level file returned HTTP 401. |

**Remaining review.** Verify signed-in playback on the deployed site. On a physical phone, record the opening, handoff and return with a cold load and a repeat load. Check rotation, touch controls and sound. The viewport checks above used desktop Chrome, and the recording has no audio track.

World Foundry commits `d850754ba` and `1d55c01fb` implemented playback and separated the pages. Website commits `49730a1` and `57fc4b9` added staging and updated access checks. The initial split, which still included a duplicate demo grid on the release page, deployed as Worker version `b05baebd-7d09-44e6-bc05-a4c92edeae46`.
