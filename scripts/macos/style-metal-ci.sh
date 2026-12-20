#!/bin/bash
set -euo pipefail

usage() {
    cat <<'EOF'
usage: scripts/macos/style-metal-ci.sh [-h|--help]

Codemagic macos-style-metal step: the Metal half of the reef plan's step 14
(docs/plans/2026-11-08-reef-tanks-finish.md, W4 "Shader gates").

  1. Sweep. Builds Debug Metal engines at the pre-style baseline and at the
     style candidate (tests/fixtures/renderer/style-scene.json "sweep"), runs
     every *-standalone.iff of the baseline tree on both, and captures frame
     20. With every new Camera field at its default the two must be
     pixel-identical.
  2. Shared style scene. Builds this checkout's engine and renders the
     scenes in style-scene.json ("scenes") for tests/test_style_shading_
     invariant.py to compare with Linux GL (within 1/255 per channel).

Engines are Debug, like macos-desktop-debug, whose captures these match.
(The Metal --capture-frame is not gated on DESIGNER_CHEATS; the Linux one is.)

Writes $OUT_DIR/style-metal/: sweep/<level>-{baseline,candidate}.png,
scene/<name>-metal.png, summary.json and per-run logs. Prints the verdicts
and exits 0; the gates are the pytest cases that read these files.

Environment:
  CM_BUILD_DIR   repo checkout (required; Codemagic sets it)
  OUT_DIR        where results go (default: $CM_BUILD_DIR)
  STYLE_SKIP_SWEEP=1   only render the shared scenes
EOF
}

case "${1:-}" in
    -h|--help) usage; exit 0 ;;
    "") ;;
    *) echo "unexpected argument: $1" >&2; usage >&2; exit 2 ;;
esac

: "${CM_BUILD_DIR:?CM_BUILD_DIR is required}"
OUT="${OUT_DIR:-$CM_BUILD_DIR}/style-metal"
FIXTURE="$CM_BUILD_DIR/tests/fixtures/renderer/style-scene.json"
COMPARE="$CM_BUILD_DIR/tests/compare_renderer_frames.py"
mkdir -p "$OUT/sweep" "$OUT/scene" "$OUT/logs"

json() { python3 -c "import json,sys; d=json.load(open('$FIXTURE')); print($1)"; }
stamp() { date -u +%Y-%m-%dT%H:%M:%SZ; }
# macOS has no coreutils timeout; perl's alarm kills a hung run.
limit() { local s=$1; shift; perl -e 'alarm shift; exec @ARGV or die "exec: $!"' "$s" "$@"; }

prepare_tree() {   # $1 = source tree: unpack Jolt the way the desktop workflow does
    local tree=$1
    if [ ! -d "$tree/engine/vendor/jolt-physics-5.5.0" ]; then
        ( cd "$tree/engine/vendor"
          tar -xzf jolt-physics-5.5.0.tar.gz
          extracted=$(tar -tzf jolt-physics-5.5.0.tar.gz | head -1 | cut -d/ -f1)
          mv "$extracted" jolt-physics-5.5.0 )
    fi
}

build_engine() {   # $1 = source tree, $2 = build dir, $3 = label; echoes the binary
    local tree=$1 build=$2 label=$3 started
    started=$(date +%s)
    prepare_tree "$tree"
    mkdir -p "$build"
    rm -rf "$build/CMakeCache.txt" "$build/CMakeFiles"
    ( cd "$build" && cmake -G Ninja -DCMAKE_BUILD_TYPE=Debug -DCMAKE_OSX_ARCHITECTURES=arm64 \
          -DWF_ASAN=OFF "$tree" >"$OUT/logs/configure-$label.log" 2>&1 \
      && ninja wf_game >"$OUT/logs/build-$label.log" 2>&1 ) \
      || { echo "$(stamp) BUILD FAILED: $label (see logs/{configure,build}-$label.log)" >&2
           tail -20 "$OUT/logs/configure-$label.log" "$OUT/logs/build-$label.log" >&2 2>/dev/null || true; return 1; }
    echo "$(stamp) built $label in $(( $(date +%s) - started )) s" >&2
    echo "$tree/engine/wf_game.app/Contents/MacOS/wf_game"
}

capture() {   # $1 engine, $2 game dir, $3 png, $4 log, rest: args
    local engine=$1 game=$2 png=$3 log=$4; shift 4
    ( cd "$game" && limit 300 "$engine" "$@" --capture-frame=20="$png" >"$log" 2>&1 ) || true
    [ -s "$png" ]
}

echo "$(stamp) style-metal: start (checkout $(git -C "$CM_BUILD_DIR" rev-parse --short HEAD))"
SUMMARY="$OUT/summary.tsv"
: >"$SUMMARY"

# ---- 1. sweep: baseline vs candidate on Metal ------------------------------------------
if [ "${STYLE_SKIP_SWEEP:-0}" != 1 ]; then
    BASE_REV=$(json "d['sweep']['baseline_rev']")
    CAND_REV=$(json "d['sweep']['candidate_rev']")
    # Optional third engine for a one-off experiment (style-scene.json sweep.probe_rev):
    # rendered beside the other two and compared with the baseline.
    PROBE_REV=$(json "d['sweep'].get('probe_rev', '')")
    if [ "$(git -C "$CM_BUILD_DIR" rev-parse --is-shallow-repository)" = true ]; then
        git -C "$CM_BUILD_DIR" fetch --quiet --unshallow origin || true
    fi
    git -C "$CM_BUILD_DIR" cat-file -e "$BASE_REV^{commit}" 2>/dev/null \
        || git -C "$CM_BUILD_DIR" fetch --quiet origin "$BASE_REV" "$CAND_REV"
    if [ -n "$PROBE_REV" ] && ! git -C "$CM_BUILD_DIR" cat-file -e "$PROBE_REV^{commit}" 2>/dev/null; then
        git -C "$CM_BUILD_DIR" fetch --quiet origin "$PROBE_REV" || git -C "$CM_BUILD_DIR" fetch --quiet origin '+refs/heads/scratch/*:refs/remotes/origin/scratch/*'
    fi
    WT="$CM_BUILD_DIR/.style-trees"
    rm -rf "$WT"; git -C "$CM_BUILD_DIR" worktree prune
    git -C "$CM_BUILD_DIR" worktree add --quiet --detach "$WT/baseline" "$BASE_REV"
    git -C "$CM_BUILD_DIR" worktree add --quiet --detach "$WT/candidate" "$CAND_REV"
    [ -n "$PROBE_REV" ] && git -C "$CM_BUILD_DIR" worktree add --quiet --detach "$WT/probe" "$PROBE_REV"
    # A worktree starts with empty submodules (third_party/glfw and friends).
    for tree in "$WT/baseline" "$WT/candidate" ${PROBE_REV:+"$WT/probe"}; do
        git -C "$tree" submodule update --init --recursive --quiet
    done
    # git-lfs or not, the cooked levels are ordinary blobs in this repo.
    BASE_BIN=$(build_engine "$WT/baseline" "$WT/build-baseline" baseline)
    CAND_BIN=$(build_engine "$WT/candidate" "$WT/build-candidate" candidate)
    PROBE_BIN=""
    [ -n "$PROBE_REV" ] && PROBE_BIN=$(build_engine "$WT/probe" "$WT/build-probe" probe)
    GAME="$WT/baseline/wfsource/source/game"
    read -r -a SWEEP_ARGS <<<"$(json "' '.join(d['sweep']['args'])")"
    identical=0; differs=0; missing=0
    for level in "$WT"/baseline/wflevels/*-standalone.iff; do
        name=$(basename "$level" -standalone.iff)
        extra=()
        vram=$(json "' '.join(map(str, d['sweep']['vram'].get('$name', [])))")
        if [ -n "$vram" ]; then
            read -r w h s p <<<"$vram"
            extra+=("--vram-width=$w" "--vram-height=$h" "--vram-slot-width=$s" "--vram-slot-height=$s"
                    "--vram-perm-width=1024" "--vram-perm-height=$p")
        fi
        while IFS= read -r arg; do
            [ -n "$arg" ] && extra+=("$arg")
        done < <(json "'\n'.join(d['sweep']['extra'].get('$name', []))")
        ok=1
        # Each engine runs twice: <side>-repeat separates run-to-run noise from a real change.
        sides=(baseline candidate baseline-repeat candidate-repeat)
        [ -n "$PROBE_BIN" ] && sides+=(probe)
        for side in "${sides[@]}"; do
            bin=$BASE_BIN; [ "${side%-repeat}" = candidate ] && bin=$CAND_BIN
            [ "$side" = probe ] && bin=$PROBE_BIN
            capture "$bin" "$GAME" "$OUT/sweep/$name-$side.png" "$OUT/logs/sweep-$name-$side.log" \
                "${SWEEP_ARGS[@]}" ${extra[@]+"${extra[@]}"} "-L$level" || ok=0
        done
        for side in baseline candidate; do
            same=same
            [ "$ok" = 1 ] && ! python3 "$COMPARE" "$OUT/sweep/$name-$side.png" "$OUT/sweep/$name-$side-repeat.png" \
                >"$OUT/logs/compare-$name-$side-repeat.log" 2>&1 && same=differs
            [ "$ok" = 1 ] && printf 'repeat\t%s-%s\t%s\n' "$name" "$side" "$same" | tee -a "$SUMMARY"
        done
        if [ "$ok" = 0 ]; then
            verdict=missing; missing=$((missing + 1))
        elif python3 "$COMPARE" "$OUT/sweep/$name-baseline.png" "$OUT/sweep/$name-candidate.png" \
                >"$OUT/logs/compare-$name.log" 2>&1; then
            verdict=identical; identical=$((identical + 1))
        else
            verdict=differs; differs=$((differs + 1))
        fi
        printf 'sweep\t%s\t%s\n' "$name" "$verdict" | tee -a "$SUMMARY"
        if [ -n "$PROBE_BIN" ] && [ "$ok" = 1 ]; then
            probe=identical
            python3 "$COMPARE" "$OUT/sweep/$name-baseline.png" "$OUT/sweep/$name-probe.png" \
                >"$OUT/logs/compare-$name-probe.log" 2>&1 || probe=differs
            printf 'probe\t%s\t%s\n' "$name" "$probe" | tee -a "$SUMMARY"
        fi
    done
    echo "$(stamp) SWEEP: identical=$identical differs=$differs missing=$missing"
fi

# ---- 2. shared style scene on this checkout's engine ------------------------------------
HEAD_BIN=$(build_engine "$CM_BUILD_DIR" "$CM_BUILD_DIR/build-macos" head)
read -r -a SCENE_ARGS <<<"$(json "' '.join(d['common_args'])")"
while IFS=$'\t' read -r name level; do
    if capture "$HEAD_BIN" "$CM_BUILD_DIR/wfsource/source/game" "$OUT/scene/$name-metal.png" \
            "$OUT/logs/scene-$name.log" "${SCENE_ARGS[@]}" "-L$CM_BUILD_DIR/$level"; then
        printf 'scene\t%s\tcaptured\n' "$name" | tee -a "$SUMMARY"
        same=same
        if ! capture "$HEAD_BIN" "$CM_BUILD_DIR/wfsource/source/game" "$OUT/scene/$name-metal-repeat.png" \
                "$OUT/logs/scene-$name-repeat.log" "${SCENE_ARGS[@]}" "-L$CM_BUILD_DIR/$level" \
            || ! python3 "$COMPARE" "$OUT/scene/$name-metal.png" "$OUT/scene/$name-metal-repeat.png" \
                >"$OUT/logs/compare-scene-$name-repeat.log" 2>&1; then
            same=differs
        fi
        printf 'repeat\tscene-%s\t%s\n' "$name" "$same" | tee -a "$SUMMARY"
    else
        printf 'scene\t%s\tmissing\n' "$name" | tee -a "$SUMMARY"
    fi
done < <(json "'\n'.join(k + '\t' + v for k, v in d['scenes'].items())")

python3 - "$SUMMARY" "$OUT/summary.json" "$(git -C "$CM_BUILD_DIR" rev-parse HEAD)" <<'PY'
import json, sys
rows = [line.rstrip('\n').split('\t') for line in open(sys.argv[1]) if line.strip()]
out = {'checkout': sys.argv[3], 'sweep': {}, 'scene': {}, 'repeat': {}, 'probe': {}}
for kind, name, verdict in rows:
    out[kind][name] = verdict
json.dump(out, open(sys.argv[2], 'w'), indent=2)
PY
echo "$(stamp) style-metal: done; results in $OUT"

# Set WF_METAL_IMPASTO=1 to exercise the two runtime-compiled paint pipelines.
if [ "${WF_METAL_IMPASTO:-0}" = 1 ]; then
    export WF_WALL_CLOCK=2026-12-12T12:00:00@0
    for pose in painted flat-surface flat-sky night; do
        surface=100; sky=95; hour=2
        case "$pose" in
            flat-surface) surface=0 ;;
            flat-sky) sky=0 ;;
            night) hour=4 ;;
        esac
        log="$OUT/logs/impasto-$pose.log"
        capture "$HEAD_BIN" "$CM_BUILD_DIR/wfsource/source/game" "$OUT/scene/impasto-$pose.png" "$log" \
            --frame-step-smoke=30 --cycles=1 -rate20 --no-fps -width=1280 -height=720 \
            --vram-width=4096 --vram-height=2048 --vram-slot-width=2048 --vram-slot-height=1024 \
            --vram-perm-width=2048 --vram-perm-height=2048 \
            "--property=MidnightPaintersSettings.Camera motion=1" \
            "--property=MidnightPaintersSettings.Time of day=$hour" \
            "--property=MidnightPaintersSettings.Surface relief=$surface" \
            "--property=MidnightPaintersSettings.Sky relief=$sky" \
            "-L$CM_BUILD_DIR/wflevels/midnight_painters-standalone.iff"
        grep -q 'Metal material SKYI bound for draw' "$log"
        if [ "$surface" = 0 ]; then
            if grep -q 'Metal material IMPA bound for draw' "$log"; then exit 1; fi
        else
            grep -q 'Metal material IMPA bound for draw' "$log"
        fi
    done
    python3 - "$OUT/scene" <<'PY'
import sys
from pathlib import Path
sys.path.insert(0, "tests")
from compare_renderer_frames import read_png
def frame(name):
    return read_png(Path(sys.argv[1]) / ("impasto-" + name + ".png"))
w, h, base = frame("painted")
for name in ("flat-surface", "flat-sky", "night"):
    width, height, pixels = frame(name)
    assert (w, h) == (width, height)
    changed = sum(base[i:i+3] != pixels[i:i+3] for i in range(0, len(base), 3))
    print(f"Metal impasto {name}: {changed} changed pixels")
    if not changed:
        raise SystemExit(f"No change for {name}")
PY
fi

# Compare the standard untextured pipeline with a fixed camera, clock and sky.
if [ "${WF_METAL_PIER:-0}" = 1 ]; then
    export WF_WALL_CLOCK=2026-12-20T10:08:00@0
    for fill in 0 50 100 default; do
        args=("--property=MondriaanSettings.Camera motion=1" "--property=MondriaanSettings.Time of day=2")
        if [ "$fill" != default ]; then
            args+=("--property=MondriaanSettings.Hemisphere fill=$fill")
        fi
        capture "$HEAD_BIN" "$CM_BUILD_DIR/wfsource/source/game" \
            "$OUT/scene/pier-$fill.png" "$OUT/logs/pier-$fill.log" \
            --frame-step-smoke=30 --cycles=1 -rate20 --no-fps -width=1280 -height=720 \
            --vram-width=4096 --vram-height=2048 --vram-slot-width=2048 --vram-slot-height=1024 \
            --vram-perm-width=2048 --vram-perm-height=2048 "${args[@]}" \
            "-L$CM_BUILD_DIR/wflevels/mondriaan_cuckoo_village-standalone.iff"
    done
    python3 - "$OUT/scene" <<'PY'
import sys
from pathlib import Path
sys.path.insert(0, "tests")
from compare_renderer_frames import read_png

def frame(fill):
    w, h, rgb = read_png(Path(sys.argv[1]) / f"pier-{fill}.png")
    assert (w, h) == (1280, 720)
    return rgb[:w * 670 * 3]  # Exclude the FPS overlay.

off, half, full, default = map(frame, (0, 50, 100, "default"))
changed = sum(off[i:i+3] != full[i:i+3] for i in range(0, len(off), 3))
print(f"Metal Pier Boogie full fill changed {changed} pixels")
assert changed > 10000
assert max(abs(a + b - 2*m) for a, b, m in zip(off, full, half)) <= 2
assert default == half
PY
fi
