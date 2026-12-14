# Clocks direct-launch remote input, 2026‑12‑14

The Android launcher now forwards remote and gamepad input to a directly launched level as well as to its chooser. The launcher explicitly opts in; Dream-style launches and previews remain non-interactive. A direct level retains the settings drawer: Back closes an open form first and exits the direct launch when no form is open. The chooser retains its existing Back-to-menu behavior. The Yule Numerals help now distinguishes Roman I–XII from the 24-hour styles.

The Clocks release APK, SHA-256 `f319c858ac24241513220e615556923c65a36229fff8e1f063b4dec6e925bb19`, passed the bundle, roster, rotation and loading-art audit and contains both Android ABIs. Cast1 jobs used that same frozen APK:

| Job | Result and evidence |
| --- | --- |
| J‑135b3eab7802 | Direct Yule `LEVEL` launch: held OK opened [settings](direct-check/input-frame-001.png); remote navigation selected [Roman](direct-check/input-frame-002.png), with corrected help; Back closed the form and the [Roman scene](direct-check/input-frame-003.png) appeared. The scripted check and cleanup completed. |
| J‑dc0ab0056e1f | Chooser launch: selected Tide Harbour, held OK opened [settings](chooser-check/input-frame-001.png), Back closed the form, and another Back [returned to the chooser](chooser-check/input-frame-003.png). The check and cleanup completed. |
| J‑7c2210a16af5 | Interactive direct Yule launch: settings opened, Roman and Still were selected and then restored to Runes and Journey. Back closed the form; a second Back exited the direct launch. The coordinator marked the job `target-left-foreground` after the intentional exit, and reported cast1 ready after cleanup. The [receipt and input timeline](direct-back/) retain that outcome. |

The scripted checks use `recipe.json` in their evidence directories. The direct and chooser paths above each ran on cast1; automated source and launch-mode checks cover the Dream and preview opt-out. Dream and preview behavior was not separately exercised on a device in that pass.

The same frozen APK was also tested on the Pixel 8 Pro by directly launching Yule Lads' Cove (`iceland_cuckoo_village`) with the level extra. Job J‑b63b36f6d180 completed with cleanup and the Pixel ready. The captured [direct-launch frame](../input-frame-J-b63b36f6d180-001.png) shows the village scene and FPS counter, with no touch controls or settings entry visible. This confirms the direct-launch touch UI issue on Pixel; a chooser-launched comparison was not performed in this session.
