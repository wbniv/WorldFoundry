# World Foundry 2.0 release preview

Open [index.html](index.html) directly. The preview has no server or build dependency at viewing time. [Palette](palette.html) shows the CSS swatches.

## Private review

Run `task deploy-preview DRY_RUN=true` from the repository root to verify and package this gallery locally.
Run `task deploy-preview` to publish it at [preview.worldfoundry.org/v2/](https://preview.worldfoundry.org/v2/).
The command uses the sibling `../worldfoundry.org` checkout and its Cloudflare setup.
The first upload prompts for a shared password. Reviewers sign in as `preview`.
Later uploads reuse that password. Change it with `task deploy-preview ROTATE=true`.
The deployed gallery includes the disabled card data and images, so only share it with people who can see those too.

## Parking a card

Set `"parked": true` in [sources.json](sources.json) for a card to revisit later. Run `python3 docs/release-2/media.py` and commit both the recipe and the generated visibility list. Remove the flag and regenerate to restore the card. Parked cards retain their artwork, copy and dependencies and have a separate list from disabled cards. The PILOT language card and demo are both parked.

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

The [release page](https://preview.worldfoundry.org/v2/) shows 91 feature cards and opens screenshots. **Demos** in the navigation and **Play in browser** lead to the [playable gallery](https://preview.worldfoundry.org/v2/play/), which lists demos first and then features with launch targets. **What’s new** returns to the full release page. The game frame loads from `play/engine/` only after a card is activated.

The private deploy task stages [the player](play/stage.mjs) using the sibling site's installed browser-game-player package. Build the current web runtime with `task build-web -- --out /build/gallery-web` from the repository root. Refresh that build after engine changes or edits to the nine [preloaded levels](../../CMakeLists.txt#L1345). Ragdoll pile needs a web runtime built on or after 2 January 2027, because older ones crash on it. Run `task deploy-preview DRY_RUN=true` to check the package. When opening the original HTML from disk, **Demos** opens a separate offline screenshot gallery. **Play in browser** links to the public player.

Visible demo IDs select their own standalone IFFs. List the study IDs at the end of each interactive row in [features.js](features.js). Embedded rendering offers two examples, Face to face and Bathysphere. Both get a playable card, while the release page keeps a single feature with the Moon overview. [The study catalog](play/studies.json) holds its title, instructions and availability. An unfinished study stays off the playable page. The release page still shows its feature. Keep diagrams as the default where present. The Engine view and the animation use the study’s own web capture.

### Build the studies

Build the [dedicated levels](../../wflevels/feature_studies/) before staging. Run `python3 wflevels/build-study.py` with Blender and the level tools installed to build all 36 studies, including the two Android studies. Pass one or more IDs to build just those. For an incremental build use `task levels-build -- --only study_saturn,study_fan`. Each optional producer writes its standalone IFF to `build/feature-studies/`.

The gallery has 70 demo cards and 34 playable feature cards. Baseline and Spectrum garden appear in both sections, giving 102 distinct levels. Baseline level opens the [actual starter level](../../wflevels/baseline/README.md) shared with the Baseline demo. First footprint remains disabled in the catalog. The other 33 features have dedicated browser studies. The catalog's `buttons` entries bind the shared player's on-screen controls to each study's actual inputs. **Remote lighthouse** needs a paired Android session. Its level and cover are available for testing. Leave its web entry disabled until the [TV checks](../../wflevels/feature_studies/README.md#android-tv) are complete.

### Sample projects in the four data views

The web build adds the same [fictional studio](play/studio.mjs) to each Data views download. The [adapter](play/mount-studio.mjs) reads paths, sizes and ages from the final TREE chunk, creates 176 empty files of the specified sizes in the player’s in-memory filesystem, then passes the original standalone bytes to World Foundry. The engine reads this directory through its usual file APIs. Desktop builds still scan the working directory. No phone files are read or uploaded.

### Music

Crab Tanks, Crab Choir, Signal Cathedral and Spectrum garden have **Play with music** on their cards, and music controls instead of the joystick. Clicking the card downloads the piece and starts it when the level appears. [music.js](play/music.js) plays it and writes its loudness to the inputs Homeboard uses on a TV. [The music folder](play/music/README.md) holds the pieces, their credits and the list of levels. To give another sound-reactive level music, add its ID and its opening piece to `levels` in [pieces.json](play/music/pieces.json).

After changing a study, recapture it from the web runtime and check the opening composition and controls. For example, run the following from the repository root.

```sh
python3 wflevels/build-study.py study_saturn
python3 wflevels/feature_studies/capture.py study_saturn
python3 docs/release-2/media.py
python3 docs/release-2/media.py --check
```

For a new study, declare its dependencies in [the build manifest](../../wflevels/build-levels.json) and [the image inventory](sources.json). Include the capture script with the image inputs. The browser downloads a compressed level on selection unless it is one of the nine regular demos packed with the web runtime. Stage from current demo builds in `wflevels/` and the Crab Tanks, Crab Choir and Signal Cathedral build directories. Use a browser with WebGL 2, WebAssembly and DecompressionStream.

To test from the repository root before deployment, run the local check below. Its staging directory is temporary. Use loopback only.

```sh
out=$(mktemp -d)
mkdir "$out/v2"
cp -r docs/release-2/{media,*.js,*.css,*.woff2,logo.png} "$out/v2/"
node docs/release-2/play/stage.mjs "$out/v2"
python3 -m http.server 17828 --bind 127.0.0.1 --directory "$out"
```

Open [the local gallery](http://localhost:17828/v2/). Run `python3 docs/release-2/play/check.py` with Playwright and Chrome installed for a browser check. Add `--studies` to exercise every enabled study, `--mobile` for three touch launches in phone emulation, `--music` for the music controls, or `--all` for every route. Add `--gpu` to draw with the graphics card, which is several times faster. To check the deployed site instead, set `WF_GALLERY=https://preview.worldfoundry.org` and put its password in `WF_GALLERY_PASSWORD`. The checks also cover the video file, touch input, loading measurements, pause and step controls, the depth gauge and the About sheet.
