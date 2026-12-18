#!/usr/bin/env bash
# run.sh: how much slower is engine-like work in interpreted Hermes than in compiled C?
#
# Roku's RSG 2.0 SDK runs TypeScript on Hermes. hermes-bench.c and hermes-bench.js do the
# same three jobs (transform and light triangles, sort and split them, fill textured
# pixels). This script compiles the C with gcc and runs the JavaScript with the Hermes
# command-line tool, all inside the Linux test container with no network, then prints
# the times and the Hermes-to-native ratios.
#
# The Hermes tool is downloaded once from its GitHub release and checked by SHA-256.
set -euo pipefail

usage() {
    cat <<'EOF'
Usage: run.sh [-h|--help] [RUNS]

Runs the native and Hermes benchmarks RUNS times each (default 7), interleaved, in the
Linux test container, and prints a summary. Raw output goes to
~/tmp/roku-hermes-bench/output.txt.
EOF
}
case "${1:-}" in
    -h|--help) usage; exit 0 ;;
esac

HERMES_URL="https://github.com/facebook/hermes/releases/download/v0.13.0/hermes-cli-linux.tar.gz"
HERMES_SHA256="aead6eb0b8f563bb022354352eae32dad96c933330b6c1941b6db17674ca68ae"

if [ "${1:-}" = "--inside" ]; then
    # Inside the container: sources at /bench (read-only), Hermes at /hermes (read-only).
    runs="$2"
    echo "cpu:$(grep -m1 'model name' /proc/cpuinfo | cut -d: -f2) | load $(cut -d' ' -f1-3 /proc/loadavg) | $(gcc --version | head -1)"
    /hermes/hermes --version 2>&1 | grep -E 'release version|bytecode version' || true
    gcc -O2 -o /tmp/k_o2 /bench/hermes-bench.c -lm
    gcc -O3 -march=native -o /tmp/k_o3 /bench/hermes-bench.c -lm
    gcc -O2 -fno-tree-vectorize -o /tmp/k_nv /bench/hermes-bench.c -lm
    for i in $(seq 1 "$runs"); do
        echo "== native-O2 $i";        /tmp/k_o2
        echo "== native-O3-native $i"; /tmp/k_o3
        echo "== native-O2-novec $i";  /tmp/k_nv
        echo "== hermes-O $i";         /hermes/hermes -O /bench/hermes-bench.js
        if command -v node >/dev/null; then echo "== node $i"; node /bench/hermes-bench.js; fi
    done
    echo "load after $(cut -d' ' -f1-3 /proc/loadavg)"
    exit 0
fi

runs="${1:-7}"
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
root="$(cd "$here/../../.." && pwd)"
work="$HOME/tmp/roku-hermes-bench"
mkdir -p "$work/hermes"

if [ ! -x "$work/hermes/hermes" ]; then
    curl -fsSL -o "$work/hermes-cli-linux.tar.gz" "$HERMES_URL"
    echo "$HERMES_SHA256  $work/hermes-cli-linux.tar.gz" | sha256sum -c - >/dev/null
    tar -xzf "$work/hermes-cli-linux.tar.gz" -C "$work/hermes"
fi

WF_CONTAINER_NETWORK=none WF_CONTAINER_MEMORY=2g \
WF_CONTAINER_MOUNTS="$here:/bench:ro $work/hermes:/hermes:ro" \
    "$root/scripts/in-linux-container.sh" bash /bench/run.sh --inside "$runs" > "$work/output.txt" 2>&1 \
    || { tail -20 "$work/output.txt" >&2; exit 1; }

python3 "$here/summarize.py" "$work/output.txt"
