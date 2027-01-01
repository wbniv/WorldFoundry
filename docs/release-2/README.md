# World Foundry 2.0 release preview

Open [index.html](index.html) directly. The preview has no server or build dependency at viewing time. [Palette](palette.html) shows the CSS swatches.

## Private review

Run `task deploy-preview DRY_RUN=true` from the repository root to verify and package this gallery locally.
Run `task deploy-preview` to publish it at [preview.worldfoundry.org/v2/](https://preview.worldfoundry.org/v2/).
The command uses the sibling `../worldfoundry.org` checkout and its Cloudflare setup.
The first upload prompts for a shared password. Reviewers sign in as `preview`.
Later uploads reuse that password. Change it with `task deploy-preview ROTATE=true`.
The deployed gallery includes the disabled card data and images, so only share it with people who can see those too.

## Hiding a card

Set `"enabled": false` on the main image key in [sources.json](sources.json) and run `python3 docs/release-2/media.py`. Commit the JSON and generated [visibility.js](visibility.js). The gallery excludes hidden cards before building the filters, counts and search results. The catalog, sources and thumbnails remain available. Remove the flag or set it to `true` and rerun the command to restore the card.

## Replacing artwork

1. Find the key in [sources.json](sources.json). Demo keys match the level IDs in [demos.js](demos.js). Each [feature](features.js) specifies the output filename, artwork type and accessible description after its copy. The filename stem is the source key. The hero uses three of these keys in [gallery.js](gallery.js).
2. Refresh the referenced capture or change its repository-relative source. A width and quality request a WebP thumbnail from ImageMagick’s `convert`. SVG and WebP originals without those options are copied directly. A `crop` uses ImageMagick geometry before resizing. A `time` selects a video frame in seconds with FFmpeg.
3. Run `python3 docs/release-2/media.py` from the repository root. It checks the source bytes, conversion settings and thumbnail bytes against [media-lock.json](media-lock.json). It rebuilds only changed or missing files. Commit the source, recipe, generated media and lock changes together.
4. Run `python3 docs/release-2/media.py --check` for a read-only check. Run `python3 -m pytest -q tests/test_release_gallery.py` to check the cards and dependencies too. Review the crop in both the card and expanded views. Hide the FPS counter in captures for publication.

## Regeneration

The [illustrated plan](../plans/2026-12-31-world-foundry-2-card-artwork.md#source-tracking-and-delivery) gives the commands for regenerating diagrams, the type sample and Blender studies. The optional `inputs` list tracks shared scripts, fonts and reference material. When these change, regenerate and inspect affected sources **before** refreshing the lock. The media tool packages the reviewed originals and does not run Blender or recapture levels. The condo image comes from the guided tour video. Desktop captures live in [captures](captures/).

## Language examples

The Languages filter compares snippets that copy one mailbox to another. The WebAssembly excerpt assumes the host function imports in the [language guide](../scripting-languages.md#reference-scripts-snowgoons-player--director).

## Bamboo Tipper and Pond

[The clock](../../wflevels/bamboo_tipper_pond/README.md) uses a level setting for its FPS counter. After rebuilding the standalone clock, run this from the repository root with a debug-enabled desktop build. Check the capture at full size before replacing the gallery original and refreshing the media lock.

```sh
scripts/in-linux-container.sh xvfb-run -a python3 wflevels/bamboo_tipper_pond/capture_pc.py 10:08:11 gallery.png --no-fps '--property=BambooPondSettings.Show framerate=0'
cp build-docker/bamboo-pond-captures/gallery.png docs/release-2/captures/bamboo_tipper_pond.png
python3 docs/release-2/media.py
```

## Playable preview

The [release page](https://preview.worldfoundry.org/v2/) shows 92 feature cards and opens screenshots. **Demos** in the navigation and **Play in browser** lead to the [playable gallery](https://preview.worldfoundry.org/v2/play/), which lists demos first and then features with launch targets. **What’s new** returns to the full release page. The game frame loads from `play/engine/` only after a card is activated.

The private deploy task stages [the player](play/stage.mjs) using the sibling site's installed browser-game-player package. Build the current web runtime with `task build-web -- --out /build/gallery-web` from the repository root. Refresh that build after engine changes or edits to the nine [preloaded levels](../../CMakeLists.txt#L1333). Run `task deploy-preview DRY_RUN=true` to check the package. When opening the original HTML from disk, **Demos** opens a separate offline screenshot gallery. **Play in browser** links to the public player.

Visible demo IDs select their own standalone IFFs. [Feature targets](play/launch.js) use the original media key, including when a diagram is showing. The release build preloads nine levels and its UI font. The other levels use one gzip file per scene, expanded into the engine's virtual filesystem in the selected player. Use an up-to-date browser with WebGL 2, WebAssembly and DecompressionStream. Settings and platform cards launch the illustrated scene. Android services such as Homeboard audio are separate from browser playback.

Keep compiled levels current before packaging. The staging script reads `wflevels/` plus the outputs of the [Crab Tanks](../../wflevels/crab_tanks/build.sh), [Crab Choir](../../wflevels/crab_choir/build.sh) and [Signal Cathedral](../../wflevels/signal_cathedral/build.sh) builders under `build/`. Two feature-only fixtures live alongside the adapter. Refresh the ray from `build/pose-example/pose_ray-standalone.iff` after rebuilding the [POSE example](../plans/2026-12-21-unified-animation.md). Rebuild the [three pines](../plans/2026-12-31-world-foundry-2-card-artwork.md) using the scale capture instructions. Review both in the player when refreshing them.

To test from the repository root before deployment, run the local check below. Its staging directory is temporary. Use loopback only.

```sh
out=$(mktemp -d)
mkdir "$out/v2"
cp -r docs/release-2/{media,*.js,*.css,*.woff2,logo.png} "$out/v2/"
node docs/release-2/play/stage.mjs "$out/v2"
python3 -m http.server 17828 --bind 127.0.0.1 --directory "$out"
```

Open [the local gallery](http://localhost:17828/v2/). Run `python3 docs/release-2/play/check.py` with Playwright and Chrome installed for a browser check. Add `--all` to open every route.
