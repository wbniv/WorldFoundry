# Seahorse collision bounds in Aquarium and Seahorse Grid

The Blender exporter samples DFRM clips before it reads the mesh bounds for the level. Clearing the animation action left the rig in the final frame of `swim`. Commit `b95b82b31` restores the original bone transforms after sampling, including when sampling fails. Commit `6ed5d8597` updates the exported levels.

## Verification

The [Blender regression](../../../tests/test_dfrm_export.py) failed against `ec6ce7656` and passed with the fix. The two test runs covered 128 cases, including an interrupted export on a manually posed rig.

| Build | Result against `ec6ce7656` |
|---|---|
| Planted Tank | All 12 seahorse bodies recovered their original bounds. The compiled level and both IFF files matched byte for byte. |
| Seahorse Grid | The generator copies Planted Tank actors. Only the 24 body bounds changed in both IFF files. |
| Aquarium sources | The 12 original tanks lost duplicate Mesh Name and Model Type fields on 579 actors. Each retained value matched both earlier copies. |
| Aquarium bundles | All 14 menu payloads and 14 screensaver payloads matched their respective standalone inputs. The screensaver variants retained the corrected bounds on all 36 bodies. |

## Android release

Both release APKs passed the launcher and packaged asset checks. The coordinator received frozen copies of these builds.

| APK | SHA-256 |
|---|---|
| Aquarium | `3ef5bb52cc4ea9c95ae88a26f91d1b50c6fae0f120fa5270b6778a08f1ccce3a` |
| Seahorse Grid | `d4d7f3febe5d63a1f2c430c1b69d70de4c251c2e81388b07ea35fe6b0b9ae7e4` |

The coordinator verified the installed SHA-256 against the frozen APK for both apps on Cast1 and Pixel 8 Pro. Cast2 remained queued at the December 21 check.

| Target | Aquarium | Seahorse Grid |
|---|---|---|
| Cast1 | Installed, launcher check incomplete · J‑66e59123823b and J‑c0cf60aba0d9 | Installed, launcher artwork verified · J‑f3e73f7d424c |
| Pixel 8 Pro | Completed · J‑c9dcf893380a | Completed · J‑45b039c95671 |
| Cast2 | Queued · J‑719a89ce2010 | Queued · J‑e75380806728 |

Both Cast1 Aquarium jobs reported a foreground change after verifying the installation. On the first attempt, the TV switched from Home to Clocks. The launcher artwork check remains open. The completed Pixel jobs have no separate TV launcher artwork result.

Cast2 ended the wireless debugging handshake on the coordinator’s reconnect attempts. Both jobs remain with the coordinator. Check the batch before resubmitting.

```sh
task chromecast:watch BATCH=B-c910e0795030
task chromecast:watch BATCH=B-db8fe0c78878
```
