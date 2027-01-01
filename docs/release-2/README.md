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
