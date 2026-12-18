#!/usr/bin/env bash
# blender-matrix.sh: run the wf_blender add-on export test against several upstream Blender
# releases, on demand. It replaced the matrix in .github/workflows/blender-addon-tests.yml
# (retired 2026-11-27). Run it before widening the worldfoundry-blender-addons apt pin.
# The local CI's blender-addon step covers only the Blender image's own Blender.
#
# Everything runs in the Blender image (WF_CONTAINER_IMAGE=blender): the official tarballs
# download, verify and unpack there (scripts/install-blender.sh) into
# ~/.cache/blender-matrix-scratch/blender-<version>, which disk-hygiene ages out after
# 7 days. The wf_core wheel is built once with maturin, then the test runs once per version.
# Plan: docs/plans/2026-11-27-retire-github-actions.md (Phase 1, D2)
#
# Blenders older than the one that saved wflevels/qbert_practice/qbert_practice.blend cannot open
# it, so the test regenerates the scene with them (tests/test_blender_addon_export.py, _qbert_input).
#
# usage: blender-matrix.sh [VERSION ...]     (default: 4.0.2 4.2.21 4.5.10 5.0.1)
#        blender-matrix.sh -h|--help
# output: a verdict per version, then each test case with its result and the reason it failed
#        or was skipped; a Blender that will not start shows the error it printed
# exit:  0 every version passed; 1 at least one failed or skipped; 2 usage
set -euo pipefail
case "${1-}" in
    -h|--help) sed -n '2,20p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
    -*) echo "blender-matrix.sh: unknown option $1" >&2; exit 2 ;;
esac
repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
versions=("$@")
[ ${#versions[@]} -gt 0 ] || versions=(4.0.2 4.2.21 4.5.10 5.0.1)
cache="$HOME/.cache/blender-matrix-scratch"
mkdir -p "$cache" "$HOME/.cache/wf-local-ci-cargo"
export WF_CONTAINER_IMAGE=blender
export WF_CONTAINER_MOUNTS="$cache:/opt/blender-matrix $HOME/.cache/wf-local-ci-cargo:/tmp/cargo"
export WF_CONTAINER_LABELS="org.wbniv.project=WorldFoundry-wbniv org.wbniv.purpose=blender-matrix org.wbniv.source=scripts/blender-matrix.sh"
log() { printf '%s blender-matrix: %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$*"; }

log "building the wf_core wheel"
(cd "$repo" && scripts/in-linux-container.sh bash -c 'cd wftools/wf_py && maturin build --release --quiet')

declare -A verdict
for v in "${versions[@]}"; do
    log "Blender $v"
    rc=0
    (cd "$repo" && WF_CONTAINER_ENV="BL=$v" scripts/in-linux-container.sh bash -c 'set -euo pipefail
        bash scripts/install-blender.sh "$BL" "/opt/blender-matrix/blender-$BL"
        BLENDER_BIN="/opt/blender-matrix/blender-$BL/blender" \
            COLUMNS=250 python3 -m pytest -v -rfEs -p no:cacheprovider tests/test_blender_addon_export.py') \
        >"$cache/blender-$v.log" 2>&1 || rc=$?
    summary="$(grep -E '^=+ .* in [0-9.]+s' "$cache/blender-$v.log" | tail -1 || true)"
    if [ "$rc" -eq 0 ] && [[ "$summary" == *passed* ]] && [[ "$summary" != *skipped* ]]; then
        verdict[$v]=PASS
    elif [ "$rc" -eq 0 ] && [[ "$summary" == *passed* ]]; then
        verdict[$v]="SKIPPED (a case did not run, so not a pass; log: $cache/blender-$v.log)"
    else
        verdict[$v]="FAIL (log: $cache/blender-$v.log)"
    fi
    log "Blender $v: ${verdict[$v]}"
done

# case_lines VERSION: one line per test case of that version's log: name, result, reason.
# A skip's reason is on its own result line (pytest -v); a failure's is in the short summary
# (-rfE), cut to its first line.
case_lines() {
    local log="$cache/blender-$1.log" name result rest reason
    while read -r name result rest; do
        name="${name#*::}"
        if [ "$result" = SKIPPED ]; then
            reason="$(sed -E 's/^\((.*)\) *(\[ *[0-9]+%\])?$/\1/; s/ *\[ *[0-9]+%\]$//' <<<"$rest")"
        elif [ "$result" = PASSED ]; then
            reason=""
        else
            reason="$(grep -E "^(FAILED|ERROR) .*::${name} - " "$log" | head -1 | sed -E 's/^[A-Z]+ [^ ]+ - //' || true)"
        fi
        printf '      %-52s %-8s %s\n' "$name" "$result" "$reason"
    done < <(grep -E '^tests/test_blender_addon_export.py::[A-Za-z0-9_]+ +(PASSED|FAILED|SKIPPED|ERROR)' "$log" || true)
}

echo
status=0
for v in "${versions[@]}"; do
    printf '  %-8s %s\n' "$v" "${verdict[$v]}"
    cases="$(case_lines "$v")"
    if [ -n "$cases" ]; then
        printf '%s\n' "$cases"
    else
        # No test ran: the Blender never started (a missing library, a failed download).
        echo "      no test result; the end of the log:"
        tail -n 8 "$cache/blender-$v.log" | sed 's/^/        | /'
    fi
    [ "${verdict[$v]}" = PASS ] || status=1
done
exit "$status"
