# Character lineup

Run `wflevels/spawn_study/run.sh` from the project root. The camera moves on a 12-second arc and pulls back at either end to frame all five characters. Press **←** or **→** to cycle through the cast. **Space** advances and **↓** returns to the lineup.

![Five characters on illuminated plinths](../../docs/release-2/media/spawn_study.webp)

The director spawns five character templates and repeats one glowing badge on the plinths. Selecting a portrait switches the camera to a separate turntable. The director retires the previous portrait and spawns a fresh instance of the selected template. The original lineup stays in place. Mailboxes 730–734 hold the selection, previous input, displayed selection, current portrait actor and turn phase. Mailbox 735 tracks the camera arc. The arc pauses during portraits and resumes on return.

Pepe's pale ginger coat, forehead markings, cream ruff and plume tail come from two photo references. The lemur takes its dark mask and bright eyes from the Indri mascot. The models use baked vertex colours. Blender shows the template definitions before the director assembles the scene.

## Rebuild and capture

With the gallery web engine in `build-docker/gallery-web`, Chrome and Playwright installed, run these commands from the repository root.

```sh
wflevels/spawn_study/build.sh
python3 wflevels/spawn_study/capture.py --arc build/lineup-arc --portraits docs/plans/2026-12-31-world-foundry-2-card-artwork/characters
python3 docs/release-2/media.py
```

The capture script checks the input and actor mailboxes while saving [the five portraits](../../docs/plans/2026-12-31-world-foundry-2-card-artwork.md#character-lineup).
