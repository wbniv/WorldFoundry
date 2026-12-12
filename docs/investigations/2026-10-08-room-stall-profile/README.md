# Room-load stall profiling commits (2026‑10‑08), saved as a patch

Four commits from the local branch `rooms-stall-profile` that were never merged and are on no ref or remote. They were
preserved only inside a 1 GB full-history git bundle (`rooms-stall-profile.bundle`, tip `c82bb0813`) kept in the
worktree archives. On 2026‑12‑12 they were saved here as `rooms-stall-profile.patch` (`git format-patch`, 4 commits,
11 files, 167 insertions, 17 deletions), so the bundle could be deleted.

- `profile: attribute room-loading stalls with buffered phase timings`
- `profile: distinguish collision vertex logging from mesh construction`
- `perf: gate verbose Jolt mesh logs with engine debug setting`
- `profile: time Jolt mesh-settings preparation separately`

It adds phase timings to `runtime_profile.hp` and the asset, level, texture, pixelmap, room and Jolt paths. It also
gates the verbose Jolt mesh log. It is instrumentation from a stall investigation two months ago, based on commit
`2b893d484`, and applies with `git am` only if the touched files have not moved on; expect conflicts. Treat it as
reference, not a branch to merge.
