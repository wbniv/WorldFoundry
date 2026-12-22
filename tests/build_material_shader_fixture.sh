#!/usr/bin/env bash
# Run after building midnight_painters and the release Textile executable.
set -eu
cd "$(dirname "$0")/.."
d="$PWD/build-docker/shader-test"
level="$d/midnight_painters"
mkdir -p "$level"
cp wflevels/midnight_painters/{*.iff,*-standalone.iff.txt,*.tga,midnight_painters.lev,textile.flags} "$level/"
python3 - "$level" <<'PY'
from math import cos, pi
from pathlib import Path
from PIL import Image
import sys
folder = Path(sys.argv[1])
Image.new('RGB',(64,64),(224,168,80)).save(folder/'base.tga')
ridge = Image.new('RGB',(128,128))
ridge.putdata([(128+round(96*cos(x*pi/12)),128+round(24*cos(y*pi/8)),208)
               for y in range(128) for x in range(128)])
ridge.save(folder/'test_ridge.tga')
PY
blender -b --factory-startup --python-exit-code 1 -P tests/material_shader_fixture.py -- "$level"
WF_LEVEL_DIR="$level" WF_LEVEL_OUT_DIR="$d" bash wftools/wf_blender/build_level_binary.sh midnight_painters
