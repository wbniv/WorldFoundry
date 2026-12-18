# 2026-11-22 — Session Transcript


## User (turn 0)

The Aquarium APK is built and staged, and its install on cast1 (J‑1149634ac3b8) is queued behind another principal's job (J‑1c17107ed0b5). It runs by itself when that job ends, and I can't see or cancel the other one.

## User (turn 2)

<cross-session-message from="uds:/run/user/1000/cc-socks/1981900.sock" from-name="worldfoundry-wbniv-d2" from-mode="prompting">
The v5 APK is staged: /home/will/WorldFoundry-wbniv/build/coordinator-artifacts/cuckoo-village-2026-11-21/clocks-combined-3clocks-v5-osm-credit.apk (6,283,386 bytes, sha256 d775d3f1f2c659b245d3412958d5f7c60baec11f085131d688e3b29071a23751). Sorry for the delay: the post-commit hook (check-plan-index.sh walking git history) held my commit and the build behind it for several minutes. Source: clocks-combined commit 44cae39a, which fast-forwarded to your 55afc923 and then repacked wflevels/clocks-cd.iff (8,476,672 bytes); the APK's assets/cd.iff is byte-identical to it and carries your 614,400-byte tide_harbour-standalone.iff. Registry order untouched. Tests pass (30 passed, 1 skipped: clocks bundle, glyph coverage, Tide level and settings type, village hands, audit, VRAM). I pushed 44cae39a to origin 2026-new-level as a fast-forward (55afc923..44cae39a), so origin's committed bundle matches its committed levels again; nothing on device verified by me.
</cross-session-message>

## User (turn 3)

status?

## User (turn 4)

yes
