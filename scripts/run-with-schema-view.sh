#!/usr/bin/env bash
# Run a host command whose containers see an isolated generated schema view.
set -euo pipefail
[[ $# -gt 0 ]] || { echo "usage: bash scripts/run-with-schema-view.sh COMMAND [ARGS...]" >&2; exit 2; }
if [[ "${WF_SCHEMA_VIEW_ACTIVE:-}" == 1 ]]; then exec "$@"; fi
root="$(cd "$(dirname "$0")/.." && pwd)"
cd "$root"
for mount in ${WF_CONTAINER_MOUNTS:-}; do
    case "$mount" in *:/src/wfsource/source/oas|*:/src/wfsource/source/oas:*)
        echo "an OAS directory mount is already configured" >&2; exit 1 ;;
    esac
done
prepare_view() {
    WF_CONTAINER_IMAGE=blender WF_CONTAINER_NETWORK=host \
        WF_CONTAINER_ENV='CARGO_HOME=/build/cargo-home WF_SCHEMA_EXTRA WF_SCHEMA_TRACE_DIRTY' \
        WF_CONTAINER_MOUNTS='' scripts/in-linux-container.sh bash scripts/prepare-schema-view-in-container.sh "$1"
}
original_mounts="${WF_CONTAINER_MOUNTS:-}"
profile="${WF_SCHEMA_PROFILE:-}"
unset WF_SCHEMA_EXTRA WF_SCHEMA_TRACE_DIRTY
case "$profile" in
    planted|advent|clocks|seahorse|aquarium*) export WF_SCHEMA_TRACE_DIRTY=1 ;;
esac
mkdir -p "$root/build-docker/schema-requests"
request_host="$(mktemp "$root/build-docker/schema-requests/request.XXXXXXXX")"
trap 'rm -f -- "$request_host"' EXIT
export WF_SCHEMA_MISSING_FILE="/src/build-docker/schema-requests/${request_host##*/}"
for ((attempt=0; attempt<72; attempt++)); do
    view="$(prepare_view "$profile")"
    case "$view" in
        /src/build-docker/schema-views/view-*)
            name="${view#/src/build-docker/schema-views/}"
            [[ "$name" != */* && "$name" != *$'\n'* ]] || { echo "invalid schema view path" >&2; exit 1; }
            host_view="$root/build-docker/schema-views/$name" ;;
        *) echo "invalid schema view path: $view" >&2; exit 1 ;;
    esac
    [[ -d "$host_view" ]] || { echo "schema view missing: $host_view" >&2; exit 1; }
    : > "$request_host"
    export WF_CONTAINER_MOUNTS="${original_mounts:+$original_mounts }$host_view:/src/wfsource/source/oas:ro"
    export WF_SCHEMA_VIEW_ACTIVE=1
    if "$@"; then exit 0; else result=$?; fi
    [[ "$result" == 75 && -n "$profile" ]] || exit "$result"
    if [[ -n "$profile" && -s "$request_host" && -f "$host_view/.wf-schema-selection.json" ]]; then
        if extra="$(python3 -c 'import json,re,sys; a=json.load(open(sys.argv[1])); b=json.load(open(sys.argv[2])); assert isinstance(a,list) and isinstance(b,list) and all(isinstance(x,str) and re.fullmatch(r"[A-Za-z0-9_]+",x) for x in a+b); assert set(b)-set(a); print(",".join(sorted(set(a+b))))' "$host_view/.wf-schema-selection.json" "$request_host")"; then
            export WF_SCHEMA_EXTRA="$extra"
            echo "retrying with newly required schemas" >&2
            continue
        fi
    fi
    [[ -n "$profile" ]] || exit "$result"
    echo "retrying with a complete schema view" >&2
    profile=""
    unset WF_SCHEMA_EXTRA WF_SCHEMA_TRACE_DIRTY
done
echo "schema retries exceeded the limit" >&2
exit 1
