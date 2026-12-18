# Nine-room ending replay on cast1, 2026-10-12

Cast1 (`chromecast-test-01`) ran two frozen diagnostic APKs with the nine-room
`scene9` level and the existing room-MBR-fix runtime. Both coordinator-owned
`record` jobs completed successfully. These were level-scripted runs because the
coordinator's recording workflow cannot send the desktop verifier's arbitrary
input sequence while it records.

| Run | Coordinator job | Recorded video | What it drove | Result |
| --- | --- | --- | --- | --- |
| Short replay | `J‑b2c917cca7bd` | [capture.mp4](capture.mp4), 97.45 s | Temple → God → Temple → Truth → Temple → Reason, repeated | Reason reached; subsequent cycles advanced; no stall observed |
| Ending stress | `J‑aa8902a67b78` | [ending-stress.mp4](ending-stress.mp4), 117.54 s | 16 story histories × 3 ending-room visits, then God → Truth → Reason | Reason reached; final screen still rendered; no stall observed |

The ending stress script sets story state and advances between rooms directly.
It does **not** reproduce the verifier's full card-reading and controller-input
history. These recordings show that its room-transition pattern did not stall
cast1 in these runs. The later desktop isolation is documented below.
The footage uses the older dialogue font: the `rooms-eval` worktree does not
contain the later Atkinson font integration from the main game branch. Do not
use this footage to review current typography.

The short replay script also sets `godCompleted` without a matching God choice.
That inconsistent state hides the Temple art, producing the black scene with
only the player visible. The user confirmed seeing this in a later live run
(`J‑22dcc33a10ac`); it is a diagnostic-script defect, not valid gameplay
evidence. Do not use the black transition to judge the nine-room level.
The [live-confirmed recording](live-confirmed.mp4) preserves that observation.

Will also reported depth flicker where the Reason gate posts meet the curved
arch. Every gate uses the shared `arch()` geometry in `blender_scene.py`. The
posts overlapped the curve, and each curved segment included a coincident end
face. A level-art fix removes the hidden post caps and shared segment faces;
the Blender rebuild changed exactly the 20 gate meshes. The corrected close
view is [reason-gate-fixed.mp4](reason-gate-fixed.mp4), coordinator job
`J‑afc4e9ebca60`. Will reported that the arch looked good on cast1. The
[broader gate tour](gate-joint-check.mp4), job `J‑b7850e3fc313`, ran cleanly.

The final screenshots are [short replay](final-screen.png) and [ending stress](ending-stress-final.png).
The exact level scripts are [short replay](diagnostic-script.fth) and [ending stress](ending-stress-script.fth).
Coordinator receipts are [short replay](short-replay-receipt.json) and [ending stress](ending-stress-receipt.json).
Unredacted native logs are retained only in the downloaded `/tmp` evidence bundles.

## Desktop Truth-room return isolation (2026-10-12)

The desktop verifier's apparent Reason-entry stall begins earlier. In the
nine-room level, a debug-bridge teleport from Temple to TruthRoom at `(300,-5)`
and back to Temple at `(0,-3)` lets one Temple update/render complete; after
that, mailbox 110 (level time) stops advancing and the desktop window stays
black. The same direct test passed for LoveRoom and BeingRoom returns, and the
two-room control passed its full ending replay. A GDB sample during the stop
placed the main thread in Mesa/Gallium from `ModernRendererBackend::Flush` during
`Level::RenderScene`; it did not identify the underlying invalid resource or
driver operation.

The nine-room level rebuilt from the same mesh inputs reproduced the stop with
both `scene:set_transform` and direct X/Y/Z position-mailbox writes through the
debug bridge. Sending the camera transform in the same bridge batch did not
help. Removing the broad `fy-visual` visibility-mailbox pass also did not help.

A level-scripted diagnostic performed the same Truth-to-Temple return in the
same rebuilt level and advanced more than ten game-time units afterward on
desktop. A second version wrote only the Player's X/Y/Z position mailboxes;
it omitted `fy-teleport`'s speed reset and camera cut and also continued.
Thus the controlled difference is **when/how the position writes enter the
engine**: `DebugServer_DrainQueue` applies bridge mutations in `WFGame::StepFrame`
before `Level::update`, while Forth position writes occur within `Level::update`
before its room-migration completion calls. The precise renderer resource
failure on the early bridge path is still unproven.

This does not establish a Chromecast-versus-desktop gameplay difference:
level-scripted Truth returns continued on both desktop and cast1. The desktop
verifier should drive this transition through a level-owned script hook or
ordinary gameplay input rather than a pre-update debug-bridge teleport. No
engine source was changed during this isolation. Temporary test fixtures and
logs are under `/tmp/rooms-scripted-truth`, `/tmp/rooms-scripted-raw-truth`,
`/tmp/rooms-rebuilt-baseline`, and `/tmp/rooms-verify-output/`.

## Verifier rerun and cast1 transport loss (2026-10-12)

The verifier now has a `--scripted-position` mode. A fixture builder inserts a
Player-only test hook into a copy of the chapter script and recompiles the
nine-room level. The verifier sends a position request through mailboxes; the
Player applies it during its own update and acknowledges it. The source level
and production Player script are unchanged. The builder and verifier edits are
in the `finding-your-way-rooms` worktree. The hook fixture receipt records the
compiled level hash.

The full ending-only desktop run with this hook passed **1,629/1,629 checks**
across both camera modes, including all 16 story histories and the final
God → Truth → Reason → Love replay. Evidence is in
`/tmp/rooms-verify-output/functional-B-hook-full-endings-movement-diagnostic/`.
One earlier run failed the first camera-1 free-movement check immediately after
input release; a bounded wait for the resulting position broadcast resolved
that timing-sensitive check on the complete rerun. Neither hook run reproduced
the earlier black-window stall.

The saved verifier files were copied unchanged to a writable `/tmp` checkout
for an ending smoke test. That run passed **189/189 checks** in both camera
modes, including free movement and the final four-room replay; its evidence is
in `/tmp/rooms-verify-output/durable-copied-smoke/`.

A new cast1 record job (`J‑bb785e17f33e`) completed and produced a 46.48-second
capture, but its script had already finished by the time recording began: the
clip shows a static Temple and does not verify the four-room route. A looping
version was installed and launched by job `J‑74c878bddd78`; recording started,
then the coordinator lost device transport. Cleanup could not confirm a return
to the prior foreground app. The installed looping diagnostic may remain on
cast1. An automatic reconnect and one coordinator `readd` both failed; the
device was `recovery-required` with no active job at 10:47 Bangkok time. No
further device control was attempted, and cast2 was left alone. Evidence is in
`/tmp/rooms-verify-output/cast1-scripted-four-replay/` and
`/tmp/rooms-verify-output/cast1-loop-attempt/`.
