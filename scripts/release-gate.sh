#!/usr/bin/env bash
# release-gate.sh: the release gate, end to end. Builds what can be built here, runs every
# check of scripts/release-gate.py on it, and prints one table. `task release-gate` runs it.
# Plan: docs/plans/2026-12-29-release-gate.md.
set -euo pipefail

usage() {
    cat <<'EOF2'
Usage: scripts/release-gate.sh [-h|--help] [--only PART]... [--no-build] [--frames N] [APK...]

Parts, all run unless --only names some:
  web       build the browser engine in the Linux test container
            (scripts/build-web-container.sh), run the static checks on build-web/wf_game.wasm,
            run it for N frames of Snowgoons in headless Chromium (scripts/wasm-size/smoke.sh)
            and check what it printed (quiet-run)
  android   build libwf_game.so and libwf_dream.so for both ABIs in the Android build container
            (scripts/android-native-libs.sh) and run the static checks on them
  apks      run the static checks on each APK named on the command line

  --only PART   run only this part; repeat for several. The last line then says the run was
                partial: only a full run is a release verdict
  --no-build    check what is already built instead of building (web and android)
  --frames N    animation frames for the browser run (default 240)

Something that is missing or does not build is a FAIL row, never a skip.
Results: build-docker/release-gate/results.tsv and the logs beside it.
Exit: 0 every check passed, 1 a check failed, 2 usage error.
EOF2
}
only=() build=1 frames=240 apks=()
while [ $# -gt 0 ]; do
    case "$1" in
        -h|--help) usage; exit 0 ;;
        --only) [ $# -ge 2 ] || { usage >&2; exit 2; }; only+=("$2"); shift 2 ;;
        --no-build) build=0; shift ;;
        --frames) [ $# -ge 2 ] || { usage >&2; exit 2; }; frames="$2"; shift 2 ;;
        -*) echo "release-gate: unknown option $1" >&2; usage >&2; exit 2 ;;
        *) apks+=("$1"); shift ;;
    esac
done
for part in ${only[@]+"${only[@]}"}; do
    case "$part" in web|android|apks) ;; *) echo "release-gate: --only is web, android or apks" >&2; exit 2 ;; esac
done
case "$frames" in ''|*[!0-9]*) echo "release-gate: --frames needs a number" >&2; exit 2 ;; esac
selected() {
    [ "${#only[@]}" -eq 0 ] && return 0
    local part; for part in "${only[@]}"; do [ "$part" = "$1" ] && return 0; done
    return 1
}

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$root"
work="$root/build-docker/release-gate"
mkdir -p "$work"
results="$work/results.tsv"
: >"$results"
log() { printf '%s release-gate: %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$*"; }
row() { printf '%s\t%s\t%s\t%s\n' "$1" "$2" "$3" "$4" >>"$results"; }   # verdict check artifact detail
gate() { python3 scripts/release-gate.py "$@" --results "$results" >/dev/null || true; }

if selected web; then
    built=1
    if [ "$build" = 1 ]; then
        log "web: building in the container (log: $work/web-build.log)"
        # --no-gate: the checks run below, into the one table.
        if scripts/in-linux-container.sh scripts/build-web-container.sh --no-gate >"$work/web-build.log" 2>&1; then
            row PASS web-build build-web "built in the Linux test container"
        else
            row FAIL web-build build-web "the build failed: see $work/web-build.log"
            built=0
        fi
    fi
    if [ "$built" = 1 ]; then
        gate binary build-web/wf_game.wasm
        if [ -f build-web/wf_game.wasm ] && [ -f build-web/wf_game.data ]; then
            log "web: $frames frames of Snowgoons in headless Chromium (log: $work/web-run.log)"
            rm -f build-web/smoke-snowgoons-standalone.log
            if FRAMES="$frames" scripts/wasm-size/smoke.sh --site build-web snowgoons-standalone >"$work/web-run.log" 2>&1; then
                row PASS browser-run build-web "$frames frames drawn, no trap: build-web/smoke-snowgoons-standalone.png"
            else
                row FAIL browser-run build-web "$(tail -1 "$work/web-run.log" | cut -c1-160)"
            fi
            gate output build-web/smoke-snowgoons-standalone.log
        else
            row FAIL browser-run build-web "no wf_game.wasm or wf_game.data to run"
        fi
    fi
fi

if selected android; then
    built=1
    if [ "$build" = 1 ]; then
        log "android: building both libraries for both ABIs (log: $work/android-build.log)"
        if scripts/android-native-libs.sh >"$work/android-build.log" 2>&1; then
            row PASS android-build build-docker/android-native "libwf_game.so and libwf_dream.so, arm64-v8a and armeabi-v7a"
        else
            row FAIL android-build build-docker/android-native "$(tail -1 "$work/android-build.log" | cut -c1-160)"
            built=0
        fi
    fi
    if [ "$built" = 1 ]; then
        for abi in arm64-v8a armeabi-v7a; do
            for lib in libwf_game.so libwf_dream.so; do
                gate binary "build-docker/android-native/lib/$abi/$lib"
            done
        done
    fi
fi

if selected apks; then
    for apk in ${apks[@]+"${apks[@]}"}; do
        gate binary "$apk"
    done
    if [ "${#apks[@]}" -eq 0 ] && [ "${#only[@]}" -gt 0 ]; then
        row FAIL artifact "(no APK named)" "--only apks needs at least one APK path"
    fi
fi

rc=0
python3 scripts/release-gate.py summary "$results" || rc=$?
if [ "${#only[@]}" -gt 0 ]; then
    echo "partial run (--only ${only[*]}): not a release verdict"
fi
exit "$rc"
