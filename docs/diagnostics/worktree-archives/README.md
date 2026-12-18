# Worktree cleanup, 2026-11-23

Archives here preserve local files from removed worktrees, including ignored build outputs. They can contain local configuration; they are not fresh build evidence and should not be published without review. Paths inside each archive are relative to the corresponding former worktree. Where non-ignored files were copied into the main checkout, conflicting paths received worktree-specific suffixes.

- `clocks-package-ignored.tar.gz`: ignored files from `.worktrees/clocks-package`; archive gzip integrity and all 5,729 listed entries verified before removal.
- `cuckoo-village-ignored.tar.gz`: ignored files from `.worktrees/cuckoo-village`; archive gzip integrity and all 5,067 listed entries verified before removal.
- `tide-harbour-ignored.tar.gz`: all 11,995 listed entries and gzip integrity verified before removing the merged worktree.
- `sea-stars-ignored.tar.gz`: all 15,644 listed entries and gzip integrity verified before removing the merged worktree.

## Remaining after cleanup

As of the latest audit on 2026-11-23, the main checkout has four additional worktrees: `marble-madness-3d-astra` and `marble-madness-3d-fable` contain unique work; `.worktrees/anamorphic-shards` and `.worktrees/anamorphic-merge` are being used for the Anamorphic Shards work and merge. Leave active work alone. The main checkout also has substantial unrelated local changes. The clocks package rename is present in committed mainline as `org.worldfoundry.game.clocks`.

The remaining local branches besides `2026-new-level` and `master` are `anamorphic-shards`, `feat/shared-model-geometry`, `marble-madness-3d-astra` and `marble-madness-3d-fable`. The `feat/shared-model-geometry` worktree was removed but its unique unmerged branch remains. Do not infer that an unmerged branch is safe to delete just because its worktree is gone. The standalone `/tmp/wf-discus-finish` checkout is not a registered worktree; its approximately 6.3 GB of local files need an audit before removal.

The merged `feat/sea-stars` branch was deleted only after verifying it is an ancestor of the current branch; its remote tracking branch was older. The detached LOD worktree was removed after verifying its commit is reachable from the remote-tracking branch. Five existing stashes remain, including the clocks-merge safety stash, until their changes have been independently audited.

## Further cleanup

- `marble-madness-3d-astra-ignored.tar.gz`: 1,812 ignored entries archived and verified. The checkout remains: Git refused to remove a worktree containing submodules. Its submodules were restored after the attempt; its unmerged branch remains.
- `clocks-combined-ignored.tar.gz`, `tide-panel-ignored.tar.gz`, `aquarium-rename-ignored.tar.gz`: ignored artifacts archived with gzip integrity and entry-list verification. Unique untracked files were copied to the main checkout, with suffixes where paths differed. The respective worktrees and local branch references were removed only after confirming their tips were on the live `origin/2026-new-level`.
- The Q*bert pipeline branch's only unique-ancestry commit `fcab5226` had a patch-equivalent commit `6de8e06a` on the live remote; its local branch reference was removed.

## Follow-up audit

`clocks-combined-ignored.tar.gz` (15,194 entries), `tide-panel-ignored.tar.gz` (3,556), and `aquarium-rename-ignored.tar.gz` (2,960) were verified before those worktrees were removed; their branch tips were confirmed on the live origin. `cuckoo-layout-push-local.tar.gz` (15 entries) and `minute-machine-local.tar.gz` (15,230) preserve untracked and ignored files before those worktrees were removed. The former branch remains on its exact live remote tip. The latter was subsequently merged into mainline as `4bf91d8b`, and its local branch was removed.

- `candle-spike-local.tar` preserves 11,972 modified, untracked and ignored entries, verified against the checkout by content hash before removal. `candle-spike-tracked.patch` separately records the tracked changes. The local branch was removed after its exact tip, `c44f37d6a961006b7c5c7f8b73246cf79b0c7a13`, was confirmed on `origin` as `candle-flicker-spike`. The flicker variants and close-up study remain experiments; the planned real visual comparison was not completed.
- `gpu-skinning-ignored.tar.gz` preserves the ignored outputs from the removed GPU skinning worktree; unique untracked evidence was copied into the main checkout. Its branch remains on origin.
- The local references `clocks-one-app`, `feat/exporter-vertex-colour`, `feat/ram-level-settings`, `gpu-skinning-proposal`, `menu-key-latch`, `perf/compact-vertex`, and `test/apple-fyw-2026-10-31` were removed after their exact tips were confirmed on live same-named origin branches. Those remote branches retain the work; this does not establish that it was merged into mainline.
- `discus-tank-local.tar` preserves 15,549 modified, untracked and ignored files from `/home/will/tmp/touch-aq-yhpl`, with regular-file contents verified before removal. This includes the unrelated modified Seahorse outputs. The Discus branch tip `ab3d04a3` was merged in `b3c108b0`, then its worktree and local branch were removed. Existing main-checkout changes were stashed and restored; the pre-merge overlap snapshot, verified staged and unstaged patches, and two older untracked Discus files are under `../discus-integration-snapshot-2026-11-23/`. Both temporary integration stashes were removed after verification.

## Removed 2026-12-12

Will approved deleting the eight ignored-build-output archives (sea-stars, clocks-combined, tide-harbour, cuckoo-village, clocks-package, aquarium-rename, gpu-skinning, tide-panel; 3.7 GB), which hold regenerable build output of worktrees whose branches are merged or on origin. The archives with local, unique work (candle-spike, discus-tank, rooms-stall-profile, minute-machine, marble-madness-3d-astra) remain.

Also removed 2026-12-12 (Will approved): minute-machine-local.tar.gz (branch merged as 4bf91d8b), discus-tank-local.tar (Discus merged as b3c108b0), marble-madness-3d-astra-ignored.tar.gz (build objects; the branch itself remains), and candle-spike-local.tar after its studies were saved to docs/investigations/2026-11-22-candle-flicker-spike (e86ab9d46); candle-spike-tracked.patch stays. rooms-stall-profile.bundle and cuckoo-layout-push-local.tar.gz remain.

rooms-stall-profile.bundle removed 2026-12-12 (Will approved): its 4 unmerged commits were saved as docs/investigations/2026-10-08-room-stall-profile/rooms-stall-profile.patch (44e52d392).
