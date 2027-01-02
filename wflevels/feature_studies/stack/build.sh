#!/bin/bash
# Run in the same container as scripts/build-web-container.sh after task build-web.
set -e
. "$EMSDK/emsdk_env.sh" >/dev/null 2>&1
set -u
export EM_CACHE=/build/emcache
mkdir -p /build/stack
em++ -O3 -DNDEBUG -fno-rtti -std=c++17 -Iengine/vendor/jolt-physics-5.5.0 \
  wflevels/feature_studies/stack/stack.cpp /build/web-tree/libJolt.a \
  -sMODULARIZE -sEXPORT_ES6 -sENVIRONMENT=web -sSTACK_SIZE=262144 \
  -sEXPORTED_FUNCTIONS=_reset_stack,_shoot,_step_stack -sEXPORTED_RUNTIME_METHODS=HEAPF32 \
  -o /build/stack/blocks.js
