# Discus integration: preserved local changes

Before merging `discus-tank` into `2026-new-level`, 44 local files overlapping the merge were saved in `overlapping-local-files.tar` and verified. `status.json` records their pre-merge Git statuses; `tracked-staged.patch` and `tracked-unstaged.patch` preserve the original tracked diffs against pre-merge commit `4bf91d8b`. Both patches were verified byte-for-byte against the corresponding temporary stash diffs before that stash was removed.

The two pre-merge untracked Discus files whose contents differed from the integrated versions are also available as `pre-merge-untracked/README.md` and `pre-merge-untracked/model.py`. The other 24 overlapping untracked files matched the integrated content exactly.

The existing staged deletion of `docs/howto/combine-levels-chooser-and-screensaver-launch.md` and the staged and unstaged history edits were restored. Both local modified SMB binary outputs were restored byte for byte. During stash restoration, two Aquarium test assertions relating to the retired standalone Aquarium app conflicted with their upstream removal; the merged test keeps the upstream removal. Their earlier local changes remain recoverable from the tracked patch and file archive. The nonconflicting local Snowgoons assertion was retained. The merged Discus, palette and Aquarium Android tests passed: 32 passed, two skipped.
