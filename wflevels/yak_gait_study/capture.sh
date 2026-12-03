#!/usr/bin/env bash
# Film the yak gait study: frames in the Linux container (one engine run per frozen clock instant, under xvfb),
# then the mp4, GIF and PNG strip on the host with ffmpeg. Extra arguments go to the frames step (e.g. --jobs 6).
set -euo pipefail
case "${1:-}" in
    -h|--help) sed -n '2,3p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
esac
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
[[ -x build-docker/wf-game/src/engine/wf_game ]] \
    || scripts/in-linux-container.sh scripts/build-wf-game-container.sh
[[ -f wflevels/yak_gait_study-standalone.iff ]] || bash wflevels/yak_gait_study/build.sh
# xvfb-run must not be the container's PID 1, and the deadline is a failure guard only
WF_CONTAINER_LABELS="org.wbniv.project=worldfoundry org.wbniv.purpose=yak-gait-study-frames" \
    scripts/in-linux-container.sh bash -c \
    "timeout 3000 xvfb-run -a -s '-screen 0 1280x720x24' python3 wflevels/yak_gait_study/capture.py frames $*"
python3 wflevels/yak_gait_study/capture.py encode
