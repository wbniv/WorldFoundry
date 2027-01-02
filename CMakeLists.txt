cmake_minimum_required(VERSION 3.22)
project(wf_game VERSION 1.0.0 LANGUAGES CXX C)

# __FILE__ relative to the source tree ("wfsource/source/memory/mempool.cc"), so no binary
# records where its checkout stood and two checkouts build the same bytes. Only the macro:
# debug info keeps absolute paths, which gdb needs to find the sources.
# scripts/release-gate.py (no-build-paths) checks the release artifacts.
if(CMAKE_CXX_COMPILER_ID MATCHES "GNU|Clang")
    add_compile_options("-fmacro-prefix-map=${CMAKE_SOURCE_DIR}/=")
endif()

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

# ─── Paths ────────────────────────────────────────────────────────────────────
set(SRC      ${CMAKE_SOURCE_DIR}/wfsource/source)
set(STUB_SRC ${CMAKE_SOURCE_DIR}/engine/stubs)
set(ENG_INC  ${CMAKE_SOURCE_DIR}/engine/include)
set(VENDOR   ${CMAKE_SOURCE_DIR}/engine/vendor)

# ─── Feature flags ────────────────────────────────────────────────────────────
option(WF_ENABLE_FENNEL   "Fennel (Lisp→Lua) scripting"  ON)
set(WF_LUA_ENGINE    "lua54"    CACHE STRING "lua54 | none")
set(WF_JS_ENGINE     "quickjs"  CACHE STRING "none | quickjs | jerryscript")
set(WF_WASM_ENGINE   "wamr"     CACHE STRING "none | wamr")
option(WF_ENABLE_WREN     "Wren scripting"                ON)
set(WF_FORTH_ENGINE  "zforth"   CACHE STRING "none | zforth | ficl | atlast | embed | libforth | pforth")
set(WF_PILOT_ENGINE  "builtin"  CACHE STRING "none | builtin")  # PILOT — from-scratch C++, no vendored lib
# Default ON when zforth is selected, OFF otherwise. cmake_dependent_option auto-tracks
# WF_FORTH_ENGINE so reconfiguring to a different Forth engine flips this off cleanly.
include(CMakeDependentOption)
cmake_dependent_option(WF_NEURAL_FORTH
    "Neural-forth AI library — fuzzy logic, neural networks, ∂4 trainable slots."
    ON
    "WF_FORTH_ENGINE STREQUAL \"zforth\""
    OFF)
set(WF_PHYSICS_ENGINE "jolt"    CACHE STRING "legacy | jolt")
# Size experiments (docs/investigations/2026-12-29-webassembly-engine-size.md): the
# optimisation and LTO flags of the Release engine, of Jolt, and of the web link.
set(WF_REL_OPT      "-O3;-flto=thin" CACHE STRING "Release optimisation + LTO flags for engine TUs (Clang)")
set(WF_JOLT_OPT     "-O2"            CACHE STRING "Optimisation (+ LTO) flags for Jolt TUs")
set(WF_WEB_LINK_OPT "-O3;-flto=thin" CACHE STRING "Release link-time optimisation flags for the web build")
set(WF_WEB_EXTRA_LINK ""             CACHE STRING "Extra emcc link options for the web build (list)")
# Jolt's web code is SSE that Emscripten translates to WebAssembly SIMD. Every file that sees
# Jolt's headers must agree, so the flags are global. Browsers: Chrome 91, Firefox 89, Safari 16.4.
option(WF_WEB_SIMD "Web build: WebAssembly SIMD" ON)
if(EMSCRIPTEN AND WF_WEB_SIMD)
    add_compile_options(-msimd128 -msse4.2)
endif()
option(WF_REST_API        "REST API box PoC (HTTP runtime-mutation debug)" ON)
option(WF_DEBUG_BRIDGE    "TCP/JSON debug bridge — level-design + AI-agent debugging (Blender live edit, etc.). Independent of WF_ENABLE_EDITOR." ON)
option(WF_TELEPORT_UBSAN "Instrument room transitions for teleport regression diagnostics" OFF)
option(WF_LIFETIME_DIAGNOSTICS "Track level object/allocation/resource survivors (fails diagnostic runs)" OFF)
if(WF_LIFETIME_DIAGNOSTICS AND (IOS OR EMSCRIPTEN OR APPLE))
    message(FATAL_ERROR "Lifetime diagnostics currently support Linux and Android GL backends")
endif()
option(WF_RUNTIME_DIAGNOSTICS "Read-only loopback runtime diagnostics (explicit diagnostic builds only)" OFF)
if(WF_RUNTIME_DIAGNOSTICS AND (IOS OR EMSCRIPTEN))
    message(FATAL_ERROR "Runtime diagnostics currently support native desktop and Android only")
endif()
option(WF_INPUT_PROBE "Android remote-key latency probe: logs and a key-held flash (gradle build type inputprobe only)" OFF)
option(WF_ENABLE_STEAM    "Steamworks SDK"                OFF)
# AddressSanitizer + UBSan. Default **ON for host Debug builds** — Debug exists
# to catch bugs, computers are fast, and the whole engine+editor lifecycle is
# sanitizer-clean (verified 2026-05-20). Release / Android / iOS stay clean and
# uninstrumented. The "fast-debug" build (Debug symbols, no sanitizer tax) is
# `-DWF_ASAN=OFF` (see `task build-fast`). Overridable either way.
set(_WF_ASAN_DEFAULT OFF)
if(CMAKE_BUILD_TYPE STREQUAL "Debug" AND NOT ANDROID AND NOT IOS AND NOT EMSCRIPTEN)
    set(_WF_ASAN_DEFAULT ON)
endif()
option(WF_ASAN "AddressSanitizer + UBSan (default ON for host Debug; -DWF_ASAN=OFF = fast-debug)" ${_WF_ASAN_DEFAULT})
if(WF_LIFETIME_DIAGNOSTICS AND WF_ASAN)
    message(FATAL_ERROR "Use separate lifetime (-DWF_ASAN=OFF) and sanitizer (-DWF_LIFETIME_DIAGNOSTICS=OFF) builds; tracker addresses can keep leaks reachable to LSan")
endif()
if(WF_LIFETIME_DIAGNOSTICS AND NOT CMAKE_CXX_COMPILER_ID MATCHES "GNU|Clang")
    message(FATAL_ERROR "Lifetime shutdown ordering currently requires GCC or Clang")
endif()


# Editor stack — collaborative editor app, CRDT bridge, replay UI, etc.
# Independent of WF_DEBUG_BRIDGE (the bridge is general-purpose debug
# infrastructure, used by level designers and AI agents alike; the editor is
# the collaborative-editing application). Default OFF — the "original game
# engine" is the common case. Editor stack is opt-in via `task build-editor`
# or `-DWF_ENABLE_EDITOR=ON`. Force OFF on Android/iOS where there is no
# editor host and the surface won't compile. See
# feedback_editor_code_compile_gate.md.
#
# Covers:
#   - engine/crdt/          (libwfcrdt.a wrapping libyrs.a via Corrosion+Cargo)
#   - future: DAP debugger, replay UI, scene-graph inspection, etc.
#
# wfmut:: lives at the UNION of WF_DEBUG_BRIDGE and WF_ENABLE_EDITOR — both
# consumers drive it (bridge for its SET_TRANSFORM / SET_PROP / SET_MAILBOX
# cases, editor for its CRDT bridge). See the per-source-list gate below.
option(WF_ENABLE_EDITOR   "Build the collaborative editor stack (CRDT + replay UI + DAP, etc.). OFF for shipped game-engine builds; ON for the editor application." OFF)

# Browser/WASM editor (wf_edit_web): the Dear ImGui editor compiled to
# Emscripten/WebGL2. Only meaningful under EMSCRIPTEN. When ON it re-enables the
# WF_ENABLE_EDITOR umbrella (so the CRDT lib builds) but the NATIVE wf_edit target
# stays out (it is gated `AND NOT EMSCRIPTEN`). v1 = co-edit + presence + chat;
# voice/video native libs are compiled out. See
# docs/plans/2026-06-12-wf-edit-in-the-browser.md.
option(WF_ENABLE_WEB_EDITOR "Build the browser/WASM collaborative editor (wf_edit_web). Requires EMSCRIPTEN." OFF)

# Mobile (Android + iOS): Forth-only, no scripting roster, no bridge/REST/editor.
# WAMR ships x86_64 assembly (invokeNative_em64.s) that fails on arm64 mobile.
if(ANDROID OR IOS)
    set(WF_LUA_ENGINE    "none"   CACHE STRING "" FORCE)
    set(WF_ENABLE_FENNEL OFF      CACHE BOOL   "" FORCE)
    set(WF_JS_ENGINE     "none"   CACHE STRING "" FORCE)
    set(WF_WASM_ENGINE   "none"   CACHE STRING "" FORCE)
    set(WF_ENABLE_WREN   OFF      CACHE BOOL   "" FORCE)
    set(WF_FORTH_ENGINE  "zforth" CACHE STRING "" FORCE)
    set(WF_PILOT_ENGINE  "none"   CACHE STRING "" FORCE)  # mobile = Forth-only scripting
    set(WF_REST_API      OFF      CACHE BOOL   "" FORCE)
    set(WF_DEBUG_BRIDGE  OFF      CACHE BOOL   "" FORCE)
    if(ANDROID AND WF_RUNTIME_DIAGNOSTICS)
        set(WF_DEBUG_BRIDGE ON CACHE BOOL "Android read-only diagnostic bridge" FORCE)
    endif()
    set(WF_ENABLE_STEAM  OFF      CACHE BOOL   "" FORCE)
    set(WF_ENABLE_EDITOR OFF      CACHE BOOL   "" FORCE)
elseif(EMSCRIPTEN)
    # Web (browser/wasm): Forth-only scripting, like mobile. WAMR ships x86-64
    # inline asm; bridge/REST are raw-TCP servers; no editor host, no Steam.
    # See docs/plans/2026-06-11-web-canvas-port.md (D5).
    set(WF_LUA_ENGINE    "none"   CACHE STRING "" FORCE)
    set(WF_ENABLE_FENNEL OFF      CACHE BOOL   "" FORCE)
    set(WF_JS_ENGINE     "none"   CACHE STRING "" FORCE)
    set(WF_WASM_ENGINE   "none"   CACHE STRING "" FORCE)
    set(WF_ENABLE_WREN   OFF      CACHE BOOL   "" FORCE)
    set(WF_FORTH_ENGINE  "zforth" CACHE STRING "" FORCE)
    set(WF_PILOT_ENGINE  "none"   CACHE STRING "" FORCE)
    set(WF_REST_API      OFF      CACHE BOOL   "" FORCE)
    set(WF_DEBUG_BRIDGE  OFF      CACHE BOOL   "" FORCE)
    set(WF_ENABLE_STEAM  OFF      CACHE BOOL   "" FORCE)
    # The browser editor (wf_edit_web) reuses the engine's CRDT lib (engine/crdt
    # → libwfcrdt.a → libyrs.a). WF_ENABLE_WEB_EDITOR flips the WF_ENABLE_EDITOR
    # umbrella back ON *only* for that subdir — the native wf_edit target is also
    # gated `AND NOT EMSCRIPTEN`, so it never enters the web build. yffi
    # cross-compiles to wasm via the rustup toolchain; pin the cargo target
    # because Corrosion's FindRust has no Emscripten branch and otherwise falls
    # back to the host triple under emcmake (see project_wasm_editor_rust_toolchain
    # + docs/plans/2026-06-12-wf-edit-in-the-browser.md Phase 0).
    if(WF_ENABLE_WEB_EDITOR)
        set(WF_ENABLE_EDITOR ON CACHE BOOL "" FORCE)
        if(NOT DEFINED Rust_CARGO_TARGET)
            set(Rust_CARGO_TARGET "wasm32-unknown-emscripten" CACHE STRING "" FORCE)
        endif()
    else()
        set(WF_ENABLE_EDITOR OFF CACHE BOOL "" FORCE)
    endif()
elseif(APPLE)
    # macOS desktop: Forth-only scripting, like Android/iOS/Emscripten above —
    # zForth is the baseline, nothing else. Originally this branch left
    # Lua/Fennel/QuickJS/Wren at their global ON defaults ("full scripting
    # roster"), which is what surfaced the AppleClang narrowing-conversion
    # error in the auto-generated fennel_source.cc during the first real
    # macOS Codemagic build (list-init of a char[] with UTF-8 bytes >127 is a
    # hard error under Clang, warning-only under GCC) — rather than patch
    # around that one symptom, scope macOS's scripting roster down to match
    # the other non-desktop-Linux targets. Debug bridge stays on: a separate,
    # deliberately-enabled desktop feature (04061deb) unrelated to which
    # script languages compile (its 3 GL calls are stubbed in
    # hal/macos/gl_stubs.cc, same pattern as pixelmap.cc's 6). WF_REST_API is
    # OFF here, unlike the bridge: it's an explicitly-labeled PoC (see its own
    # header comment), already off on every mobile platform, and its
    # immediate-mode GL debug-draw calls (glBegin/glVertex3f/...) aren't
    # covered by gl_stubs.cc and have no window/render context to draw into
    # on macOS today regardless. WAMR stays off (macOS arm64 unverified, same
    # x86_64-asm concern as mobile). Editor and Steam not yet ported.
    set(WF_LUA_ENGINE    "none"   CACHE STRING "" FORCE)
    set(WF_ENABLE_FENNEL OFF      CACHE BOOL   "" FORCE)
    set(WF_JS_ENGINE     "none"   CACHE STRING "" FORCE)
    set(WF_WASM_ENGINE   "none"   CACHE STRING "" FORCE)
    set(WF_ENABLE_WREN   OFF      CACHE BOOL   "" FORCE)
    set(WF_REST_API      OFF      CACHE BOOL   "" FORCE)
    set(WF_FORTH_ENGINE  "zforth" CACHE STRING "" FORCE)
    set(WF_PILOT_ENGINE  "none"   CACHE STRING "" FORCE)
    set(WF_ENABLE_EDITOR OFF      CACHE BOOL   "" FORCE)
    set(WF_ENABLE_STEAM  OFF      CACHE BOOL   "" FORCE)
endif()

# Debug builds force the bridge ON. The Blender addon's "Live" features
# (debug_bridge.py / panels.py / operators.py — all default port 7777)
# rely on it; surprising them with an opt-in flag broke at least one
# user's workflow when the bridge briefly defaulted off. Mobile is already
# forced OFF above; the NOT(ANDROID OR IOS) guard preserves that.
if(NOT (ANDROID OR IOS OR EMSCRIPTEN) AND CMAKE_BUILD_TYPE STREQUAL "Debug")
    set(WF_DEBUG_BRIDGE ON CACHE BOOL "Debug build forces bridge on" FORCE)
endif()

# ─── Fennel/Lua consistency check ─────────────────────────────────────────────
if(WF_ENABLE_FENNEL AND NOT WF_LUA_ENGINE STREQUAL "lua54")
    message(WARNING "WF_ENABLE_FENNEL=ON but WF_LUA_ENGINE!=lua54; forcing WF_LUA_ENGINE=lua54")
    set(WF_LUA_ENGINE "lua54" CACHE STRING "" FORCE)
endif()

# ─── Accumulated lists (filled below) ─────────────────────────────────────────
set(WF_SOURCES)
set(WF_INCLUDES  ${SRC} ${SRC}/game ${ENG_INC} ${STUB_SRC}
                 ${CMAKE_SOURCE_DIR}/engine/mutation
                 ${VENDOR}/miniaudio-0.11.25 ${VENDOR}/tsf)
set(WF_DEFS)
# Level-set-specific engine (prototype, docs/investigations/2026-12-29-webassembly-engine-size.md):
# WF_LEVEL_SET_KINDS names a text file listing the actor kinds a level set uses. The actor
# factory then constructs only those, and link-time optimisation drops the other classes.
option(WF_JOLT_MINIMAL_TYPES "Register only the Jolt shape types the engine creates (size experiment)" OFF)
if(WF_JOLT_MINIMAL_TYPES)
    list(APPEND WF_DEFS WF_JOLT_MINIMAL_TYPES)
endif()
# Self-tests inside wf_game: memory/pooltest.cc (--memory-test, run by ctest's
# memory_pool_arrays and by tests/check_engine_lifetimes.py) and the Jolt start-up
# self-test (engine/stubs/physics_jolt.cc). Desktop builds, where those tests run, keep
# them. The builds that ship (Android, web, iOS) leave them out, and --memory-test there
# stops with a named error. scripts/release-gate.py (no-self-tests) checks the artifacts.
if(ANDROID OR EMSCRIPTEN OR CMAKE_SYSTEM_NAME STREQUAL "iOS")
    set(_wf_self_tests_default OFF)
else()
    set(_wf_self_tests_default ON)
endif()
option(WF_SELF_TESTS "Compile the self-tests (--memory-test, Jolt start-up test) into wf_game" ${_wf_self_tests_default})
if(WF_SELF_TESTS)
    list(APPEND WF_DEFS WF_SELF_TESTS)
endif()
set(WF_LEVEL_SET_KINDS "" CACHE FILEPATH "Kinds file: build an actor factory for one level set only")
if(WF_LEVEL_SET_KINDS)
    file(MAKE_DIRECTORY "${CMAKE_CURRENT_BINARY_DIR}/generated")
    execute_process(
        COMMAND python3 ${CMAKE_SOURCE_DIR}/scripts/filter-object-factory.py
                --kinds ${WF_LEVEL_SET_KINDS}
                --out ${CMAKE_CURRENT_BINARY_DIR}/generated/objects_filtered.c
        RESULT_VARIABLE _wf_kinds_result)
    if(NOT _wf_kinds_result EQUAL 0)
        message(FATAL_ERROR "filter-object-factory.py failed for ${WF_LEVEL_SET_KINDS}")
    endif()
    set_property(DIRECTORY APPEND PROPERTY CMAKE_CONFIGURE_DEPENDS ${WF_LEVEL_SET_KINDS})
    list(APPEND WF_DEFS WF_OBJECT_FACTORY_FILTERED)
endif()
if(WF_LIFETIME_DIAGNOSTICS)
    list(APPEND WF_DEFS WF_LIFETIME_DIAGNOSTICS)
endif()
set(WF_LINK_LIBS)

# ─── Platform definitions ─────────────────────────────────────────────────────
if(ANDROID)
    list(APPEND WF_DEFS WF_TARGET_ANDROID __ANDROID__
                        RENDERER_GLES RENDERER_PIPELINE_GLES SCALAR_TYPE_FLOAT)
elseif(IOS)
    # Phase 2B2: most of the engine (incl. game/physics) compiles; gfx/gl
    # (X11/GLX) stays out, gfx/glpipeline minus backend_modern.cc is in (2C-B).
    # No RENDERER_* define yet. Physics is Jolt (the Xcode-safe Jolt block below).
    list(APPEND WF_DEFS WF_TARGET_IOS SCALAR_TYPE_FLOAT)
elseif(APPLE)
    # macOS desktop — renderer-agnostic bring-up. No RENDERER_* (rendering is a
    # true no-op via engine/stubs/renderer_stub.cc); gfx/gl + gfx/glpipeline are
    # excluded like iOS. The real Metal renderer lands later, shared with iOS.
    list(APPEND WF_DEFS WF_TARGET_MACOS SCALAR_TYPE_FLOAT)
elseif(EMSCRIPTEN)
    # Web (browser/wasm): GLES3 renderer (WebGL 2) like Android; cf_linux.h
    # platform header like macOS — here __LINUX__ means "POSIX", and the
    # compiler-provided __EMSCRIPTEN__ guards the X11-vs-web splits.
    # See docs/plans/2026-06-11-web-canvas-port.md (D1).
    list(APPEND WF_DEFS WF_TARGET_WEB __LINUX__
                        RENDERER_GLES RENDERER_PIPELINE_GLES SCALAR_TYPE_FLOAT)
else()
    list(APPEND WF_DEFS WF_TARGET_LINUX __LINUX__
                        RENDERER_GL RENDERER_PIPELINE_GL SCALAR_TYPE_FLOAT)
endif()

# Debug-mode engine defines (asserts, Validate(), DBSTREAM, debug variables).
# Every build type used to get them, so Android Release shipped an -O3 build
# that still ran ~1,400 asserts, Validate() per room/light and DBSTREAM output
# every frame (finding-your-way docs/plans/2026-10-07-v0.8-optimization.md,
# finding 1 / proposal E1). Release and MinSizeRel now drop them; an empty
# CMAKE_BUILD_TYPE (multi-config generators) and every other type keep them.
# Override with -DWF_DEBUG_DEFINES=ON|OFF.
if(CMAKE_BUILD_TYPE MATCHES "^(Release|MinSizeRel)$")
    set(_wf_debug_defines_default OFF)
else()
    set(_wf_debug_defines_default ON)
endif()
option(WF_DEBUG_DEFINES "Compile the engine with asserts, Validate() and DBSTREAM output" ${_wf_debug_defines_default})
if(WF_DEBUG_DEFINES)
    list(APPEND WF_DEFS
        BUILDMODE_DEBUG DO_ASSERTIONS=1 DO_DEBUGGING_INFO=1
        DO_IOSTREAMS=1 SW_DBSTREAM=1 DEBUG=1 DEBUG_VARIABLES=1
    )
else()
    # Release does no debug printing: SW_DBSTREAM=0 compiles every DBSTREAMn()
    # away (including Actor::Print, which reopened levels.txt on every call and
    # took ~10 % of a cast1 world frame). cpplib/libstrm.cc, cpplib/stdstrm.cc, cpplib/strmnull.cc and game/gamestrm.cc, which
    # define the debug streams, #error at level 0 by design ("should not be
    # included if DBSTREAM not set"), so both are dropped from the source list
    # below. DO_IOSTREAMS stays on: it only gates operator<< overloads.
    list(APPEND WF_DEFS
        DO_ASSERTIONS=0 DO_DEBUGGING_INFO=0
        DO_IOSTREAMS=1 SW_DBSTREAM=0 DEBUG=0 DEBUG_VARIABLES=0
    )
    message(STATUS "WF: release engine defines (no asserts, no DBSTREAM)")
endif()
# Desktop-Linux developer switches (docs/plans/2026-11-14-single-desktop-build.md).
#   WF_DESIGNER_CHEATS -> DESIGNER_CHEATS=1: Linux GL --capture-frame and -record_video,
#     the arcade / PILOT / moon HUD, free camera, VRAM slot colours, -halmem/-scratchmem,
#     the version banner. Its pieces share globals (game/main.cc defines what
#     gfx/gl/display.cc, game/game.cc and stubs/scripting_pilot.cc use), so it is one switch.
#   WF_TEST_CODE -> DO_TEST_CODE=1: --debug-print-actors and the HAL test hooks.
# Both default ON exactly where engine/build_game.sh (retired) put them: a desktop Linux
# build with the debug defines (Debug, RelWithDebInfo; `task build`). Release and
# MinSizeRel desktop builds default OFF; Android, iOS, macOS and the web build are OFF
# and cannot turn them on, so their defines are unchanged.
set(_wf_dev_switches_default OFF)
if(NOT (ANDROID OR IOS OR APPLE OR EMSCRIPTEN) AND WF_DEBUG_DEFINES)
    set(_wf_dev_switches_default ON)
endif()
option(WF_DESIGNER_CHEATS "Desktop Linux: DESIGNER_CHEATS (GL --capture-frame, -record_video, HUD, free camera)" ${_wf_dev_switches_default})
option(WF_TEST_CODE "Desktop Linux: DO_TEST_CODE (--debug-print-actors, HAL test hooks)" ${_wf_dev_switches_default})
if((ANDROID OR IOS OR APPLE OR EMSCRIPTEN) AND (WF_DESIGNER_CHEATS OR WF_TEST_CODE))
    message(FATAL_ERROR "WF_DESIGNER_CHEATS and WF_TEST_CODE are desktop-Linux switches; turn them off for this target")
endif()
set(_wf_test_code 0)
if(WF_TEST_CODE)
    set(_wf_test_code 1)
endif()
list(APPEND WF_DEFS DO_VALIDATION=0 DO_TEST_CODE=${_wf_test_code} DO_DEBUG_FILE_SYSTEM=0)
if(WF_DESIGNER_CHEATS)
    list(APPEND WF_DEFS DESIGNER_CHEATS=1)
endif()
message(STATUS "WF: WF_DESIGNER_CHEATS=${WF_DESIGNER_CHEATS} WF_TEST_CODE=${WF_TEST_CODE}")

if(WF_ASAN AND NOT ANDROID AND NOT IOS)
    # vptr is excluded: the whole project builds -fno-rtti (Jolt, wfengine,
    # wf_game, wf_edit, the test harness), and UBSan's vptr check cannot validate
    # vtables without RTTI — it emits false "invalid vptr" runtime errors on every
    # polymorphic object (notably libdatachannel + std::future in wf-edit's WebRTC
    # path). vptr checking is meaningless under -fno-rtti, so turn it off.
    add_compile_options(-fsanitize=address,undefined -fno-sanitize=vptr -fno-omit-frame-pointer)
    # Static-link the sanitizer runtimes into each executable (no libasan.so.8 /
    # libubsan.so.1 in NEEDED). This makes the binaries self-contained — no
    # dependency on a matching system libasan, and the "ASan runtime does not come
    # first in initial library list" ordering check can never fire, including for
    # any forked/re-exec'd child (wf-edit re-execs itself + spawns helper procs).
    add_link_options(-fsanitize=address,undefined -fno-sanitize=vptr -static-libasan -static-libubsan)
    message(STATUS "WF_ASAN: AddressSanitizer + UBSan enabled, runtime static-linked (vptr excluded — project is -fno-rtti)")
endif()

# ─── Source directories ───────────────────────────────────────────────────────
if(ANDROID)
    set(WF_DIRS
        pigsys streams cpplib math memory iff mailbox
        hal hal/android
        gfx gfx/gl gfx/glpipeline
        input asset baseobject movement room physics
        anim timer scripting game ini loadfile
        profile renderassets savegame savegame/android
        menu particle audio/linux  # miniaudio impl is portable; dir name is legacy
    )
elseif(IOS)
    # Phase 2B2: most of the engine. gfx/gl (X11/GLX) stays out. gfx/glpipeline
    # also stays out today, but NOT because it is GL-only: since the
    # RendererBackend seam landed, the eight rend{f,g}{c,t}{l,p}.cc geometry
    # files there are backend-agnostic (they include only gfx/renderer_backend.hp
    # and end in RendererBackendGet().DrawTriangle()). backend_modern.cc is the
    # only genuinely GL-bound file in the directory. Compiling the eight and
    # skipping backend_modern.cc is Phase 1 of
    # docs/plans/2026-09-20-macos-metal-renderer.md, which macOS did first.
    # iOS now does the same (Phase 2C-B, docs/plans/2026-04-21-ios-port-codemagic.md):
    # while it linked engine/stubs/renderpoly3d_stubs.cc instead, every frame
    # presented with triangles_last=0 (Codemagic build 6abd456f) — the no-op
    # RenderPoly3D* stubs meant no geometry ever reached the Metal backend.
    # savegame/linux is reused — it's POSIX file I/O, works on Darwin too.
    set(WF_DIRS
        pigsys streams cpplib math memory iff mailbox
        hal hal/ios
        gfx gfx/glpipeline gfx/metal
        input asset baseobject movement room physics
        anim timer scripting game ini loadfile
        profile renderassets savegame savegame/linux
        menu particle audio/linux
    )
elseif(APPLE)
    # macOS desktop — gfx/gl (X11/GLX) excluded; gfx/glpipeline is IN as of
    # Phase 1 of docs/plans/2026-09-20-macos-metal-renderer.md. That directory
    # was never GL-only: since the RendererBackend seam landed, the eight
    # rend{f,g}{c,t}{l,p}.cc geometry files include only gfx/renderer_backend.hp
    # + WF math and end in RendererBackendGet().DrawTriangle(). backend_modern.cc
    # is the single GL-bound file (verified by grep, not by assumption) and is
    # skipped for APPLE just below. Compiling the eight is what lets real
    # geometry reach a backend; engine/stubs/renderpoly3d_stubs.cc is dropped
    # from the macOS list in the same change, since these files define the same
    # eight symbols for real. The backend itself is still a no-op
    # (engine/stubs/renderer_stub.cc) — Metal lands in Phase 2.
    # hal/macos provides the entry shell, the
    # headless Display, and GL/window stubs. The portable Linux HAL files
    # (platform_init/audio/input/lifecycle/asset_accessor_posix) are reused
    # explicitly in the macOS stub-sources block below. savegame/linux +
    # audio/linux are POSIX/miniaudio — Darwin-portable.
    set(WF_DIRS
        pigsys streams cpplib math memory iff mailbox
        hal hal/macos
        gfx gfx/glpipeline gfx/metal
        input asset baseobject movement room physics
        anim timer scripting game ini loadfile
        profile renderassets savegame savegame/linux
        menu particle audio/linux
    )
elseif(EMSCRIPTEN)
    # Web: full GL stack like Linux (GLES branches like Android), hal/emscripten
    # for the entry shell. The portable Linux HAL files (platform_init, audio,
    # input, lifecycle, asset_accessor_posix) are reused explicitly in the
    # Emscripten extra-sources block below — same mechanism as macOS.
    # savegame/ dirs are vestigial on every platform (no such directory; the
    # GLOB is empty) — kept for symmetry.
    set(WF_DIRS
        pigsys streams cpplib math memory iff mailbox
        hal hal/emscripten
        gfx gfx/gl gfx/glpipeline
        input asset baseobject movement room physics
        anim timer scripting game ini loadfile
        profile renderassets savegame savegame/linux
        menu particle audio/linux
    )
else()
    set(WF_DIRS
        pigsys streams cpplib math memory iff mailbox
        hal hal/linux
        gfx gfx/gl gfx/glpipeline
        input asset baseobject movement room physics
        anim timer scripting game ini loadfile
        profile renderassets savegame savegame/linux
        menu particle audio/linux
    )
endif()

# ─── Skip list (relative to SRC) ──────────────────────────────────────────────
set(WF_SKIP
    physics/physicstest.cc      timer/testtime.cc
    anim/animtest.cc            anim/preview.cc         anim/test.cc
    streams/strtest.cc          math/mathtest.cc
    scripting/scriptingtest.cc  pigsys/psystest.cc      cpplib/cpptest.cc
    memory/memtest.cc           savegame/savetest.cc
    menu/font.cc                menu/menutest.cc
    particle/test.cc            gfx/gfxtest.cc          ini/initest.cc
    pigsys/scanf.cc
    gfx/gl/unused.cc            gfx/gl/wgl.cc           gfx/otable.cc
    attrib/
    # sub-files #included by parent .cc — not compiled directly
    gfx/gl/mesa.cc              gfx/gl/android_window.cc    gfx/gl/emscripten_window.cc
    gfx/gl/rendobj3.cc          gfx/gl/viewport.cc
    gfx/gl/display.cc
    gfx/glpipeline/rendobj3.cc
    math/matrix3t.cc            math/quat.cc            math/tables.cc
    cpplib/afftform.cc
    hal/dfoff.cc                hal/haltest.cc
    asset/assettest.cc          movement/movementtest.cc
    room/callbacks.cc
    # replaced by scripting_stub.cc
    scripting/scriptinterpreter.cc  scripting/tcl.cc
    scripting/perl/scriptinterpreter_perl.cc
)

# iOS: skip files that aren't standalone translation units.
#  - display_ios.cc: #included from gfx/display.cc when WF_TARGET_IOS is
#    defined (same pattern as gfx/gl/display.cc on Linux).
# audio.mm + input.mm are now needed once HALStart runs on iOS (Phase 2C).
if(IOS)
    list(APPEND WF_SKIP
        hal/ios/display_ios.cc
        # The one GL-bound file in gfx/glpipeline; iOS's backend is Metal
        # (backend_factory.cc selects it on WF_TARGET_IOS).
        gfx/glpipeline/backend_modern.cc
    )
elseif(APPLE)
    # display_macos.cc is #included from gfx/display.cc (same pattern as
    # display_ios.cc / gfx/gl/display.cc), not a standalone TU.
    #
    # backend_modern.cc is the one genuinely GL-bound file in gfx/glpipeline
    # (it includes <GL/gl.h>); the other eight rend*.cc in that directory are
    # backend-agnostic and ARE compiled here — see the WF_DIRS comment above.
    # Its RendererBackend slot is filled by engine/stubs/renderer_stub.cc, which
    # backend_factory.cc selects on WF_TARGET_MACOS.
    list(APPEND WF_SKIP
        hal/macos/display_macos.cc
        gfx/glpipeline/backend_modern.cc
    )
elseif(EMSCRIPTEN)
    list(APPEND WF_SKIP
        # X11/GLX editor-host context registry — guard is __LINUX__ &&
        # !__ANDROID__, which matches the web build (D1 defines __LINUX__).
        gfx/gl/host_gl_context.cc
    )
endif()

# ─── Collect sources with skip filter ─────────────────────────────────────────
# .mm is Objective-C++, only used by hal/ios/ today. Globbing it unconditionally
# is safe — no other platform ships .mm sources.
# CONFIGURE_DEPENDS: a plain GLOB runs only when CMake configures, so an existing
# build directory (Gradle's android/app/.cxx, build/, build-editor/) never saw a .cc
# added later and the link failed with undefined symbols (2026-10-02, level_menu.cc).
# This re-runs the glob on every build and regenerates when the file list changes.
if(NOT WF_DEBUG_DEFINES)
    list(APPEND WF_SKIP "cpplib/libstrm.cc" "cpplib/stdstrm.cc" "cpplib/strmnull.cc" "game/gamestrm.cc")
endif()
if(NOT WF_SELF_TESTS)
    list(APPEND WF_SKIP "memory/pooltest.cc")
endif()
foreach(dir ${WF_DIRS})
    file(GLOB dir_srcs CONFIGURE_DEPENDS "${SRC}/${dir}/*.cc" "${SRC}/${dir}/*.mm")
    foreach(src ${dir_srcs})
        file(RELATIVE_PATH rel ${SRC} ${src})
        set(_skip FALSE)
        foreach(pat ${WF_SKIP})
            if(rel STREQUAL pat OR rel MATCHES "^${pat}")
                set(_skip TRUE)
                break()
            endif()
        endforeach()
        if(NOT _skip)
            list(APPEND WF_SOURCES ${src})
        endif()
    endforeach()
endforeach()

# Always-compiled stubs
list(APPEND WF_SOURCES
    ${STUB_SRC}/scripting_stub.cc
    ${STUB_SRC}/platform_stubs.cc
    # Sole instantiation of the vendored stb_image_write PNG encoder. Was inside
    # debug_server.cc, whose body is #ifdef WF_DEBUG_BRIDGE — which made the
    # encoder vanish with the bridge. The macOS --capture-frame path needs it
    # regardless, so it is unconditional here.
    ${STUB_SRC}/stb_image_write_impl.cc
)

# iOS: gfx/glpipeline is compiled (see WF_DIRS), so its eight rend*.cc give
# the real RenderObject3D::RenderPoly3D* methods and backend_factory.cc picks
# Metal via a WF_TARGET_IOS #ifdef.
if(IOS)
    # Nothing extra since Phase 2C-B: gfx/glpipeline is in WF_DIRS (above), so
    # its eight rend*.cc define RenderObject3D::RenderPoly3D* for real and the
    # glob picks up backend_factory.cc — listing either here, or keeping
    # renderpoly3d_stubs.cc, would be a duplicate-symbol link error.
elseif(APPLE)
    # macOS desktop — Phase 1: real geometry, no-op backend. renderpoly3d_stubs.cc
    # is GONE from this list — gfx/glpipeline's eight rend*.cc (now in WF_DIRS)
    # define those same eight RenderObject3D::RenderPoly3D* symbols for real, and
    # keeping both would be a duplicate-symbol link error. backend_factory.cc is
    # likewise no longer listed here: the gfx/glpipeline glob picks it up.
    # What remains: the no-op RendererBackend, plus the portable Linux HAL files
    # reused verbatim (hal/macos holds the macOS-specific shell, headless Display,
    # GL/window stubs, and the NSBundle asset accessor). platform_init.cc selects
    # NSBundle vs POSIX via WF_TARGET_MACOS guard; asset_accessor_posix.cc is NOT
    # compiled on macOS.
    list(APPEND WF_SOURCES
        ${STUB_SRC}/renderer_stub.cc
        ${SRC}/hal/linux/platform_init.cc
        ${SRC}/hal/linux/audio.cc
        ${SRC}/hal/linux/input.cc
        ${SRC}/hal/linux/lifecycle.cc
        ${SRC}/hal/macos/asset_accessor_nsbundle.mm
    )
elseif(EMSCRIPTEN)
    # Web — the portable Linux HAL files are reused verbatim (the X11 code that
    # feeds them lives in gfx/gl/mesa.cc, which the web build never includes):
    #   platform_init.cc — POSIX init, FatalError, ParseWindowSwitches; selects
    #                      the POSIX asset accessor (reads from Emscripten MEMFS)
    #   audio.cc         — miniaudio init/term (miniaudio has a Web Audio backend)
    #   input.cc         — joystick-button state holder; hal/emscripten feeds it
    #                      via _HALSetJoystickButtons from DOM/Gamepad callbacks
    #   lifecycle.cc     — atomic suspend flag; visibilitychange toggles it
    list(APPEND WF_SOURCES
        ${SRC}/hal/linux/platform_init.cc
        ${SRC}/hal/linux/audio.cc
        ${SRC}/hal/linux/input.cc
        ${SRC}/hal/linux/lifecycle.cc
        ${SRC}/hal/linux/asset_accessor_posix.cc
    )
endif()

# ─── Lua 5.4 ──────────────────────────────────────────────────────────────────
set(LUA_DIR ${VENDOR}/lua-5.4.8)
if(WF_LUA_ENGINE STREQUAL "lua54")
    list(APPEND WF_SOURCES ${STUB_SRC}/scripting_lua.cc)
    list(APPEND WF_INCLUDES ${LUA_DIR}/src)
    list(APPEND WF_DEFS WF_ENABLE_LUA WF_LUA_ENGINE_LUA54)
    set(_lua_srcs
        lapi.c lauxlib.c lbaselib.c lcode.c lcorolib.c lctype.c ldblib.c
        ldebug.c ldo.c ldump.c lfunc.c lgc.c linit.c liolib.c llex.c
        lmathlib.c lmem.c loadlib.c lobject.c lopcodes.c loslib.c lparser.c
        lstate.c lstring.c lstrlib.c ltable.c ltablib.c ltm.c lundump.c
        lutf8lib.c lvm.c lzio.c
    )
    list(TRANSFORM _lua_srcs PREPEND "${LUA_DIR}/src/")
    add_library(lua54 STATIC ${_lua_srcs})
    target_compile_options(lua54 PRIVATE -std=gnu99 -O2 -w -fno-strict-aliasing)
    target_compile_definitions(lua54 PRIVATE LUA_USE_POSIX LUA_USE_DLOPEN)
    target_include_directories(lua54 PUBLIC ${LUA_DIR}/src)
    list(APPEND WF_LINK_LIBS lua54)
endif()

# ─── Fennel embed ─────────────────────────────────────────────────────────────
if(WF_ENABLE_FENNEL)
    list(APPEND WF_DEFS WF_ENABLE_FENNEL)
    set(_fennel_min ${CMAKE_BINARY_DIR}/fennel.min.lua)
    set(_fennel_cc  ${CMAKE_BINARY_DIR}/fennel_source.cc)
    add_custom_command(
        OUTPUT ${_fennel_cc}
        COMMAND python3 ${CMAKE_SOURCE_DIR}/scripts/minify_lua.py
                        ${STUB_SRC}/fennel.lua ${_fennel_min}
        COMMAND ${CMAKE_SOURCE_DIR}/scripts/gen_fennel_source.sh
                        ${_fennel_min} ${_fennel_cc}
        DEPENDS ${STUB_SRC}/fennel.lua
                ${CMAKE_SOURCE_DIR}/scripts/minify_lua.py
                ${CMAKE_SOURCE_DIR}/scripts/gen_fennel_source.sh
        COMMENT "Generating fennel_source.cc"
    )
    list(APPEND WF_SOURCES ${_fennel_cc})
endif()

# ─── JS engine ────────────────────────────────────────────────────────────────
set(QJS_DIR ${VENDOR}/quickjs-v0.14.0)
set(JRY_DIR ${VENDOR}/jerryscript-v3.0.0)
if(WF_JS_ENGINE STREQUAL "quickjs")
    list(APPEND WF_SOURCES ${STUB_SRC}/scripting_quickjs.cc)
    list(APPEND WF_INCLUDES ${QJS_DIR})
    list(APPEND WF_DEFS WF_WITH_JS WF_JS_ENGINE_QUICKJS)
    add_library(quickjs STATIC
        ${QJS_DIR}/quickjs.c ${QJS_DIR}/libregexp.c
        ${QJS_DIR}/libunicode.c ${QJS_DIR}/dtoa.c
    )
    target_compile_options(quickjs PRIVATE -std=gnu11 -O2 -w -fno-strict-aliasing)
    target_compile_definitions(quickjs PRIVATE
        QUICKJS_NG_BUILD "CONFIG_VERSION=\"0.14.0\"")
    target_include_directories(quickjs PUBLIC ${QJS_DIR})
    list(APPEND WF_LINK_LIBS quickjs)
elseif(WF_JS_ENGINE STREQUAL "jerryscript")
    list(APPEND WF_SOURCES ${STUB_SRC}/scripting_jerryscript.cc)
    list(APPEND WF_INCLUDES ${JRY_DIR}/jerry-core/include)
    list(APPEND WF_DEFS WF_WITH_JS WF_JS_ENGINE_JERRYSCRIPT)
    set(JERRY_CMDLINE        OFF CACHE BOOL   "" FORCE)
    set(JERRY_PROFILE        "${JRY_DIR}/jerry-core/profiles/wf-minimal.profile"
                                 CACHE STRING "" FORCE)
    set(JERRY_ERROR_MESSAGES ON  CACHE BOOL   "" FORCE)
    set(JERRY_LINE_INFO      ON  CACHE BOOL   "" FORCE)
    set(ENABLE_LTO           OFF CACHE BOOL   "" FORCE)
    add_subdirectory(${JRY_DIR} ${CMAKE_BINARY_DIR}/jerryscript)
    list(APPEND WF_LINK_LIBS jerry-core jerry-port-default)
endif()

# ─── WASM engine (WAMR) ───────────────────────────────────────────────────────
set(WAMR_DIR ${VENDOR}/wamr-2.2.0)
if(WF_WASM_ENGINE STREQUAL "wamr")
    list(APPEND WF_SOURCES ${STUB_SRC}/scripting_wamr.cc)
    list(APPEND WF_INCLUDES ${WAMR_DIR}/core/iwasm/include)
    list(APPEND WF_DEFS WF_WITH_WASM WF_WASM_ENGINE_WAMR)
    set(WAMR_ROOT_DIR        ${WAMR_DIR})
    # macOS desktop (arm64) and Android arm64 use Darwin/AARCH64; Linux uses linux/X86_64.
    # (macOS and iOS currently force WF_WASM_ENGINE=none above so this block is
    # only reached on Linux today; the platform/target vars are correct for when
    # macOS re-enables WAMR once the headless bring-up is verified green.)
    if(APPLE)
        set(WAMR_BUILD_PLATFORM  "darwin")
        set(WAMR_BUILD_TARGET    "AARCH64")
    elseif(ANDROID AND CMAKE_ANDROID_ARCH_ABI STREQUAL "arm64-v8a")
        set(WAMR_BUILD_PLATFORM  "android")
        set(WAMR_BUILD_TARGET    "AARCH64")
    else()
        set(WAMR_BUILD_PLATFORM  "linux")
        set(WAMR_BUILD_TARGET    "X86_64")
    endif()
    set(WAMR_BUILD_INTERP    1)
    set(WAMR_BUILD_AOT       0)
    set(WAMR_BUILD_JIT       0)
    set(WAMR_BUILD_FAST_JIT  0)
    set(WAMR_BUILD_FAST_INTERP 1)
    set(WAMR_BUILD_LIBC_BUILTIN 0)
    set(WAMR_BUILD_LIBC_WASI 0)
    set(WAMR_BUILD_SIMD      0)
    set(WAMR_BUILD_MULTI_MODULE 0)
    set(WAMR_BUILD_LIB_PTHREAD 0)
    set(WAMR_BUILD_WASM_C_API 1)
    include(${WAMR_DIR}/build-scripts/runtime_lib.cmake)
    add_library(wamr_vmlib STATIC ${WAMR_RUNTIME_LIB_SOURCE})
    target_include_directories(wamr_vmlib PUBLIC ${WAMR_DIR}/core/iwasm/include)
    target_compile_options(wamr_vmlib PRIVATE -w)
    list(APPEND WF_LINK_LIBS wamr_vmlib)
endif()

# ─── Wren ─────────────────────────────────────────────────────────────────────
set(WREN_DIR ${VENDOR}/wren-0.4.0)
if(WF_ENABLE_WREN)
    list(APPEND WF_SOURCES ${STUB_SRC}/scripting_wren.cc)
    list(APPEND WF_INCLUDES ${WREN_DIR})
    list(APPEND WF_DEFS WF_ENABLE_WREN)
    add_library(wren STATIC ${WREN_DIR}/wren.c)
    target_compile_options(wren PRIVATE -std=gnu11 -O2 -w -fno-strict-aliasing)
    target_include_directories(wren PUBLIC ${WREN_DIR})
    list(APPEND WF_LINK_LIBS wren)
endif()

# ─── Forth engines ────────────────────────────────────────────────────────────
set(ZFORTH_DIR   ${VENDOR}/zforth-41db72d1)
set(FICL_DIR     ${VENDOR}/ficl-3.06)
set(ATLAST_DIR   ${VENDOR}/atlast-08ff0e1a/atlast-64)
set(EMBED_DIR    ${VENDOR}/embed-154aeb2f)
set(LIBFORTH_DIR ${VENDOR}/libforth-b851c6a2)
set(PFORTH_DIR   ${VENDOR}/pforth-63d4a418)

# ─── PILOT engine ─────────────────────────────────────────────────────────────
# From-scratch C++ interpreter; no vendored library, no editor dependency.
set(PILOT_DIR ${CMAKE_SOURCE_DIR}/engine/pilot)
if(WF_PILOT_ENGINE STREQUAL "builtin")
    list(APPEND WF_SOURCES ${STUB_SRC}/scripting_pilot.cc ${PILOT_DIR}/pilot_core.cc)
    list(APPEND WF_INCLUDES ${PILOT_DIR})
    list(APPEND WF_DEFS WF_WITH_PILOT WF_PILOT_ENGINE_BUILTIN)
endif()

if(NOT WF_FORTH_ENGINE STREQUAL "none")
    list(APPEND WF_DEFS WF_WITH_FORTH)
    if(WF_FORTH_ENGINE STREQUAL "zforth")
        list(APPEND WF_SOURCES ${STUB_SRC}/scripting_zforth.cc)
        list(APPEND WF_INCLUDES ${ZFORTH_DIR}/src/zforth)
        list(APPEND WF_DEFS WF_FORTH_ENGINE_ZFORTH)
        add_library(zforth STATIC ${ZFORTH_DIR}/src/zforth/zforth.c)
        target_compile_options(zforth PRIVATE -std=gnu11 -O2 -w -fno-strict-aliasing)
        target_include_directories(zforth PUBLIC ${STUB_SRC} ${ZFORTH_DIR}/src/zforth)
        list(APPEND WF_LINK_LIBS zforth)
    elseif(WF_FORTH_ENGINE STREQUAL "ficl")
        list(APPEND WF_SOURCES ${STUB_SRC}/scripting_ficl.cc)
        list(APPEND WF_INCLUDES ${FICL_DIR})
        list(APPEND WF_DEFS WF_FORTH_ENGINE_FICL)
        find_package(Python3 REQUIRED COMPONENTS Interpreter)
        set(_ficl_softcore ${CMAKE_CURRENT_BINARY_DIR}/ficl_softcore.c)
        execute_process(COMMAND ${Python3_EXECUTABLE} softcore.py
            softcore.fr jhlocal.fr marker.fr prefix.fr ifbrack.fr oo.fr classes.fr string.fr fileaccess.fr
            WORKING_DIRECTORY ${FICL_DIR}/softwords
            OUTPUT_FILE ${_ficl_softcore} COMMAND_ERROR_IS_FATAL ANY)
        set(_ficl_srcs dict.c dpmath.c ficl.c fileaccess.c float.c prefix.c
                       search.c stack.c sysdep.c tools.c vm.c words.c)
        list(TRANSFORM _ficl_srcs PREPEND "${FICL_DIR}/")
        add_library(ficl STATIC ${_ficl_srcs} ${_ficl_softcore})
        target_compile_options(ficl PRIVATE -std=gnu11 -O2 -w -fno-strict-aliasing)
        target_include_directories(ficl PUBLIC ${FICL_DIR})
        target_compile_definitions(ficl PRIVATE FICL_UNIT_TEST=0)
        list(APPEND WF_LINK_LIBS ficl)
    elseif(WF_FORTH_ENGINE STREQUAL "atlast")
        list(APPEND WF_SOURCES ${STUB_SRC}/scripting_atlast.cc)
        list(APPEND WF_INCLUDES ${ATLAST_DIR})
        list(APPEND WF_DEFS WF_FORTH_ENGINE_ATLAST)
        add_library(atlast STATIC ${ATLAST_DIR}/atlast.c)
        target_compile_options(atlast PRIVATE -std=gnu11 -O2 -w -fno-strict-aliasing)
        target_compile_definitions(atlast PRIVATE EXPORT)
        target_include_directories(atlast PUBLIC ${ATLAST_DIR})
        list(APPEND WF_LINK_LIBS atlast)
    elseif(WF_FORTH_ENGINE STREQUAL "embed")
        list(APPEND WF_SOURCES ${STUB_SRC}/scripting_embed.cc)
        list(APPEND WF_INCLUDES ${EMBED_DIR})
        list(APPEND WF_DEFS WF_FORTH_ENGINE_EMBED)
        add_library(embed STATIC ${EMBED_DIR}/embed.c ${EMBED_DIR}/image.c)
        target_compile_options(embed PRIVATE -std=gnu11 -O2 -w -fno-strict-aliasing)
        target_include_directories(embed PUBLIC ${EMBED_DIR})
        list(APPEND WF_LINK_LIBS embed)
    elseif(WF_FORTH_ENGINE STREQUAL "libforth")
        list(APPEND WF_SOURCES ${STUB_SRC}/scripting_libforth.cc)
        list(APPEND WF_INCLUDES ${LIBFORTH_DIR})
        list(APPEND WF_DEFS WF_FORTH_ENGINE_LIBFORTH)
        add_library(libforth_lib STATIC ${LIBFORTH_DIR}/libforth.c)
        target_compile_options(libforth_lib PRIVATE -std=gnu11 -O2 -w -fno-strict-aliasing)
        target_include_directories(libforth_lib PUBLIC ${LIBFORTH_DIR})
        list(APPEND WF_LINK_LIBS libforth_lib)
    elseif(WF_FORTH_ENGINE STREQUAL "pforth")
        list(APPEND WF_SOURCES ${STUB_SRC}/scripting_pforth.cc)
        list(APPEND WF_INCLUDES ${PFORTH_DIR}/csrc)
        list(APPEND WF_DEFS WF_FORTH_ENGINE_PFORTH
                            "PFORTH_FTH_DIR=\"${PFORTH_DIR}/fth\"")
        set(_pforth_srcs
            pf_clib.c pfcompil.c pf_core.c pf_inner.c pf_io.c
            pf_mem.c pf_save.c pf_text.c pf_words.c
            posix/pf_io_posix.c stdio/pf_fileio_stdio.c
        )
        list(TRANSFORM _pforth_srcs PREPEND "${PFORTH_DIR}/csrc/")
        # pf_cglue.c and pfcustom.c need per-file flags
        set(_pforth_cglue   ${PFORTH_DIR}/csrc/pf_cglue.c)
        set(_pforth_custom  ${PFORTH_DIR}/csrc/pfcustom.c)
        add_library(pforth STATIC ${_pforth_srcs} ${_pforth_cglue} ${_pforth_custom})
        target_compile_options(pforth PRIVATE -std=gnu11 -O2 -w -fno-strict-aliasing)
        set_source_files_properties(${_pforth_custom} PROPERTIES
            COMPILE_DEFINITIONS PF_USER_CUSTOM=1)
        target_include_directories(pforth PUBLIC
            ${PFORTH_DIR}/csrc ${PFORTH_DIR}/csrc/posix ${PFORTH_DIR}/csrc/stdio)
        list(APPEND WF_LINK_LIBS pforth)
    endif()
endif()

# ─── Neural-forth AI library ──────────────────────────────────────────────────
if(WF_NEURAL_FORTH)
    if(NOT WF_FORTH_ENGINE STREQUAL "zforth")
        message(FATAL_ERROR "WF_NEURAL_FORTH requires WF_FORTH_ENGINE=zforth")
    endif()
    set(NF_DIR ${CMAKE_SOURCE_DIR}/engine/neural-forth)
    list(APPEND WF_SOURCES
        ${NF_DIR}/dictionary.c
        ${NF_DIR}/tensor.c
        ${NF_DIR}/autograd.c
        ${NF_DIR}/fuzzy.c
        ${NF_DIR}/nn.c
        ${NF_DIR}/slot.c)
    list(APPEND WF_INCLUDES ${NF_DIR})
    list(APPEND WF_DEFS WF_NEURAL_FORTH)
endif()

# ─── Jolt Physics ─────────────────────────────────────────────────────────────
set(JOLT_DIR ${VENDOR}/jolt-physics-5.5.0)
if(WF_PHYSICS_ENGINE STREQUAL "jolt")
    list(APPEND WF_SOURCES
        ${STUB_SRC}/physics_jolt.cc
        ${SRC}/physics/jolt/jolt_backend.cc
        ${SRC}/physics/jolt/jolt_ragdoll.cc
    )
    list(APPEND WF_INCLUDES ${JOLT_DIR})
    list(APPEND WF_DEFS PHYSICS_ENGINE_JOLT NDEBUG)
    set(PHYSICS_REPO_ROOT ${JOLT_DIR})
    include(${JOLT_DIR}/Jolt/Jolt.cmake)  # populates JOLT_PHYSICS_SRC_FILES + add_library(Jolt ...)

    # Apply Jolt's build modifiers via SOURCE-FILE properties, NOT
    # target_compile_*(Jolt ...). Under -G Xcode + CMAKE_SYSTEM_NAME=iOS the
    # target_* form errors ("Cannot specify compile options for target 'Jolt'
    # which is not built by this project") because Jolt's own cmake deliberately
    # avoids global per-target flags under Xcode's multi-arch builds
    # (Jolt/Jolt.cmake:637). Source-file properties are honored by every
    # generator including Xcode and stay scoped to Jolt's own TUs — no leak onto
    # wfengine/wf_game, which keep their Debug -O0 -g. This lets iOS build Jolt
    # like every other target; the old workaround force-flipped iOS to legacy
    # physics, which is being deleted.
    #
    # NDEBUG is LOAD-BEARING: Jolt.cmake:515 only auto-defines NDEBUG in
    # Release-family configs, so in Debug Jolt's TUs would build WITHOUT it while
    # wfengine's TUs (which set NDEBUG via WF_DEFS, above) build WITH it. That
    # makes JPH_ENABLE_ASSERTS expand differently across TUs, and
    # `ConstraintManager` has a ctor that exists only when asserts are enabled
    # (ConstraintManager.h:32) — a silent ODR violation. The external harness
    # (wf_host_gl_e2e_test) then trips SIGTRAP in `BodyManager::Init` because its
    # stack-resident `PhysicsSystem` was half-initialised by wfengine's view of
    # the ctor and asserted against by Jolt.a's view. The fix is consistent
    # NDEBUG / JPH_ENABLE_ASSERTS state across all TUs. The consumer side already
    # gets NDEBUG from WF_DEFS, so a per-file define (vs the old PUBLIC) suffices.
    #
    # -O2: keep Jolt fast even in Debug. -w: silence vendored warnings.
    # -fno-rtti: Jolt uses its own RTTI macro system (Jolt/Core/RTTI.h), zero
    # C++ dynamic_cast/typeid — safe to drop the type_info tables (size only).
    set_source_files_properties(${JOLT_PHYSICS_SRC_FILES} PROPERTIES
        COMPILE_DEFINITIONS "NDEBUG"
        COMPILE_OPTIONS     "${WF_JOLT_OPT};-w;-fno-rtti"
    )
    if(CMAKE_CXX_COMPILER_ID MATCHES "Clang")
        # Jolt.cmake unconditionally enables a PCH, but the source-file
        # properties above (-O2 -fno-rtti) don't apply to the PCH compile.
        # GCC silently ignores a flag-mismatched PCH; every Clang family
        # (upstream Clang under Emscripten/Android, AppleClang under macOS)
        # hard-errors ("run-time type information was enabled in precompiled
        # file"). Originally scoped to EMSCRIPTEN only; broadened after the
        # first real macOS Codemagic build hit the identical error on
        # AppleClang — macOS uses the Ninja generator (D2: keeps Jolt's
        # add_library modifiable, see the macOS Metal renderer plan), which
        # exercises Jolt.cmake's PCH path the same way Emscripten's does. iOS
        # never hit this because it uses the Xcode generator, which handles
        # Jolt's PCH differently (see the Xcode/global-flags note above).
        # CMAKE_CXX_COMPILER_ID MATCHES "Clang" catches both "Clang" and
        # "AppleClang" (substring match) while leaving GCC untouched, since
        # this is a compiler-family issue, not a platform one.
        set_target_properties(Jolt PROPERTIES DISABLE_PRECOMPILE_HEADERS ON)
    endif()
    list(APPEND WF_LINK_LIBS Jolt)
else()
    list(APPEND WF_DEFS PHYSICS_ENGINE_WF)
endif()

# ─── REST API ─────────────────────────────────────────────────────────────────
set(HTTPLIB_DIR ${VENDOR}/cpp-httplib-v0.20.0)
if(WF_REST_API)
    list(APPEND WF_SOURCES ${STUB_SRC}/rest_api.cc)
    list(APPEND WF_INCLUDES ${HTTPLIB_DIR})
    list(APPEND WF_DEFS WF_REST_API)
endif()

# ─── Debug bridge ─────────────────────────────────────────────────────────────
# Independent of the editor stack — level designers and AI agents depend on
# the bridge for live debug/iteration. Default ON (off only on mobile).
if(WF_DEBUG_BRIDGE)
    list(APPEND WF_SOURCES ${STUB_SRC}/debug_server.cc)
    list(APPEND WF_DEFS WF_DEBUG_BRIDGE)
endif()
if(WF_RUNTIME_DIAGNOSTICS)
    set(WF_DEBUG_BRIDGE ON CACHE BOOL "Diagnostic bridge" FORCE)
    # The diagnostic adapter implements the existing server interface, without
    # linking the desktop mutation/editor implementation into diagnostic APKs.
    list(REMOVE_ITEM WF_SOURCES ${STUB_SRC}/debug_server.cc)
    list(APPEND WF_SOURCES ${STUB_SRC}/runtime_diagnostics_adapter.cc
         ${CMAKE_SOURCE_DIR}/engine/runtime_diagnostics.cpp)
    list(APPEND WF_DEFS WF_DEBUG_BRIDGE WF_RUNTIME_DIAGNOSTICS)
endif()

# ─── Editor stack umbrella define ─────────────────────────────────────────────
# WF_ENABLE_EDITOR is its own #ifdef gate for editor-app code (CRDT, replay,
# DAP). The wfmut:: mutation API sits at the UNION below.
if(WF_ENABLE_EDITOR)
    list(APPEND WF_DEFS WF_ENABLE_EDITOR)
endif()

# Android input probe (hal/android/input_probe.h, docs/plans/2026-11-13-android-input-latency.md):
# gradle's "inputprobe" build type turns it on; every other build compiles none of it.
if(WF_INPUT_PROBE)
    list(APPEND WF_DEFS WF_INPUT_PROBE)
endif()

# ─── Engine mutation API (wfmut::) ────────────────────────────────────────────
# Used by BOTH consumers:
#   - debug_server.cc (step-6 refactor — bridge SET_TRANSFORM / SET_PROP /
#     SET_MAILBOX cases route through wfmut)
#   - editor's CRDT bridge (when WF_ENABLE_EDITOR is on)
# So we compile wfmut sources at the UNION: bridge ON OR editor ON.
# See docs/plans/2026-05-19-engine-mutation-api.md.
if((WF_DEBUG_BRIDGE AND NOT WF_RUNTIME_DIAGNOSTICS) OR WF_ENABLE_EDITOR)
    set(OAS_INC_DIR ${CMAKE_SOURCE_DIR}/wfsource/source/oas)
    set(KPROPMAP_OUT ${CMAKE_SOURCE_DIR}/engine/mutation/kpropmap_generated.inc)
    set(NAMEPATH_OUT ${CMAKE_SOURCE_DIR}/engine/wf_edit/name_to_path_generated.inc)
    add_custom_command(
        OUTPUT  ${KPROPMAP_OUT} ${NAMEPATH_OUT}
        COMMAND bash wfsource/source/oas/regen-headers.sh
        DEPENDS ${OAS_INC_DIR}/regen-headers.sh
                ${OAS_INC_DIR}/common.inc
                ${OAS_INC_DIR}/movebloc.inc
                ${OAS_INC_DIR}/mesh.inc
                ${OAS_INC_DIR}/common.oas
                ${OAS_INC_DIR}/movebloc.oas
                ${OAS_INC_DIR}/mesh.oas
        WORKING_DIRECTORY ${CMAKE_SOURCE_DIR}
        COMMENT "Regenerating OAS headers and generated maps"
    )
    add_custom_target(gen_oas_headers DEPENDS ${KPROPMAP_OUT} ${NAMEPATH_OUT})
    # wfmut.cpp #includes kpropmap_generated.inc — tell CMake explicitly so
    # a schema change triggers a recompile even without a clean build.
    set_source_files_properties(${CMAKE_SOURCE_DIR}/engine/mutation/wfmut.cpp
        PROPERTIES OBJECT_DEPENDS ${KPROPMAP_OUT})

    list(APPEND WF_SOURCES ${CMAKE_SOURCE_DIR}/engine/mutation/wfmut.cpp
                           ${CMAKE_SOURCE_DIR}/engine/mutation/wfmut_smoke.cpp)
endif()

# ─── Steam ────────────────────────────────────────────────────────────────────
set(STEAM_DIR ${VENDOR}/steamworks)
if(WF_ENABLE_STEAM)
    if(NOT EXISTS ${STEAM_DIR}/public/steam)
        message(FATAL_ERROR
            "WF_ENABLE_STEAM=ON but SDK not found at ${STEAM_DIR}. "
            "See engine/vendor/steamworks/README.md")
    endif()
    list(APPEND WF_SOURCES ${SRC}/hal/linux/steam.cc)
    list(APPEND WF_INCLUDES ${STEAM_DIR}/public)
    list(APPEND WF_DEFS WF_ENABLE_STEAM)
endif()

# ─── android_native_app_glue (Android only) ──────────────────────────────────
# Lives in the wf_game executable shell, not the wfengine library — it provides
# ANativeActivity_onCreate, the Android app entry point. The library exposes
# its include path (Android engine sources include android_native_app_glue.h).
if(ANDROID)
    set(APP_GLUE_DIR ${ANDROID_NDK}/sources/android/native_app_glue)
    list(APPEND WF_INCLUDES ${APP_GLUE_DIR})
endif()

# ─── Platform-shell sources (entry points go in wf_game, not wfengine) ────────
# Phase 0a (2026-05-18): the engine compiles into a libwfengine.a static library
# and wf_game is a thin per-platform executable that provides the entry point
# (main / android_main) and links wfengine. This lets future hosts (e.g. the
# collaborative editor) link wfengine and supply their own main, without
# colliding with wf_game's. The library's calls to FatalError /
# _PlatformSpecificInit / _PlatformSpecificUnInit / etc. (defined in the
# platform-shell files) are resolved at executable link time as usual for
# static libraries with unresolved references. See
# docs/investigations/2026-05-18-collaborative-level-editor-design.md
# § Engine linkability.
set(WF_PLATFORM_SHELL_SOURCES)
if(ANDROID)
    # hal/phonepad: the phone as a gamepad (a LAN web controller; portable, also built by
    # tests/phonepad_harness.py on Linux). docs/plans/2026-09-30-aquarium-chromecast.md, Phase E.
    list(APPEND WF_PLATFORM_SHELL_SOURCES
        ${SRC}/hal/android/native_app_entry.cc
        ${SRC}/hal/phonepad/phonepad.cc
        ${SRC}/hal/phonepad/phonepad_overlay.cc
        ${VENDOR}/qrcodegen-3c6d0b3c/qrcodegen.c   # Nayuki, MIT: the overlay's QR code
        ${APP_GLUE_DIR}/android_native_app_glue.c)
elseif(IOS)
    list(APPEND WF_PLATFORM_SHELL_SOURCES
        ${SRC}/hal/ios/native_app_entry.mm)
elseif(APPLE)
    # macOS desktop — thin main() shell (Linux-minus-X11), HALStart on the main
    # thread. platform_init.cc (engine-needed helpers + globals) is reused from
    # hal/linux and compiled into libwfengine.a via the stub-sources block.
    list(APPEND WF_PLATFORM_SHELL_SOURCES
        ${SRC}/hal/macos/platform_main.cc)
elseif(EMSCRIPTEN)
    # Web — thin main() shell (Linux-minus-X11), HALStart on the browser main
    # thread. platform_init.cc is reused from hal/linux via the extra-sources
    # block above.
    list(APPEND WF_PLATFORM_SHELL_SOURCES
        ${SRC}/hal/emscripten/platform_main.cc)
else()
    # Linux: only platform_main.cc (just main()) goes in the shell.
    # platform_init.cc (FatalError, _PlatformSpecificInit, FPEHandler,
    # ParseWindowSwitches, _halWindow* globals) compiles into libwfengine.a
    # via the hal/linux glob so hosts (editor, host-GL e2e test) can link the
    # library and supply their own main. Split landed 2026-05-18 (editor
    # Phase 0b sub-task 3).
    list(APPEND WF_PLATFORM_SHELL_SOURCES
        ${SRC}/hal/linux/platform_main.cc)
endif()
# Remove shell sources from the library's source list (the directory glob above
# would otherwise pick them up — they live alongside engine-library files).
list(REMOVE_ITEM WF_SOURCES ${WF_PLATFORM_SHELL_SOURCES})

# ─── wfengine library target ──────────────────────────────────────────────────
# Static library containing all engine code except the platform entry-point
# shell. Linked by wf_game (below) and, in future, by the collaborative editor.
# Small shared OAD value validator; independent of editor/debug feature flags.
set(WF_PROPERTY_RUST_TARGET "")
set(WF_PROPERTY_NDK_ARGS "")
if(ANDROID)
    if(CMAKE_ANDROID_ARCH_ABI STREQUAL "armeabi-v7a")
        set(WF_PROPERTY_RUST_TARGET "armv7-linux-androideabi")
    elseif(CMAKE_ANDROID_ARCH_ABI STREQUAL "arm64-v8a")
        set(WF_PROPERTY_RUST_TARGET "aarch64-linux-android")
    elseif(CMAKE_ANDROID_ARCH_ABI STREQUAL "x86_64")
        set(WF_PROPERTY_RUST_TARGET "x86_64-linux-android")
    else()
        set(WF_PROPERTY_RUST_TARGET "i686-linux-android")
    endif()
    list(APPEND WF_PROPERTY_NDK_ARGS --ndk "${CMAKE_ANDROID_NDK}" --api "${ANDROID_PLATFORM_LEVEL}")
elseif(EMSCRIPTEN)
    set(WF_PROPERTY_RUST_TARGET "wasm32-unknown-emscripten")
elseif(IOS)
    if(CMAKE_OSX_SYSROOT MATCHES "simulator")
        if(CMAKE_OSX_ARCHITECTURES STREQUAL "x86_64")
            set(WF_PROPERTY_RUST_TARGET "x86_64-apple-ios")
        else()
            set(WF_PROPERTY_RUST_TARGET "aarch64-apple-ios-sim")
        endif()
    else()
        set(WF_PROPERTY_RUST_TARGET "aarch64-apple-ios")
    endif()
endif()
set(WF_PROPERTY_LIB "${CMAKE_CURRENT_BINARY_DIR}/runtime-properties/libwf_attr_edit.a")
file(GLOB_RECURSE WF_PROPERTY_RUST_SOURCES CONFIGURE_DEPENDS
    "${CMAKE_SOURCE_DIR}/wftools/wf_attr_edit/src/*.rs"
    "${CMAKE_SOURCE_DIR}/wftools/wf_attr_schema/src/*.rs"
    "${CMAKE_SOURCE_DIR}/wftools/wf_attr_validate/src/*.rs"
    "${CMAKE_SOURCE_DIR}/wftools/wf_oad/src/*.rs")
set(WF_PROPERTY_LTO_ARGS)
if(WF_ENABLE_WEB_EDITOR)
    set(WF_PROPERTY_LTO_ARGS --no-lto)   # three Rust static libraries in one link
endif()
add_custom_command(OUTPUT "${WF_PROPERTY_LIB}"
    COMMAND python3 "${CMAKE_SOURCE_DIR}/scripts/build-runtime-property-core.py"
        --out "${WF_PROPERTY_LIB}" --target-dir "${CMAKE_CURRENT_BINARY_DIR}/runtime-properties/rust"
        --target "${WF_PROPERTY_RUST_TARGET}" ${WF_PROPERTY_NDK_ARGS} ${WF_PROPERTY_LTO_ARGS}
    DEPENDS ${WF_PROPERTY_RUST_SOURCES} "${CMAKE_SOURCE_DIR}/scripts/build-runtime-property-core.py"
    VERBATIM)
add_custom_target(wf_property_core_build DEPENDS "${WF_PROPERTY_LIB}")
add_library(wf_property_core STATIC IMPORTED GLOBAL)
set_target_properties(wf_property_core PROPERTIES IMPORTED_LOCATION "${WF_PROPERTY_LIB}")
add_dependencies(wf_property_core wf_property_core_build)
set(WF_PLANTED_OAD_INCLUDE "${CMAKE_CURRENT_BINARY_DIR}/generated/planted_oad.inc")
set(WF_RUNTIME_DIAGNOSTICS_INCLUDE "${CMAKE_CURRENT_BINARY_DIR}/generated/runtime_diagnostics_fields.inc")
add_custom_command(OUTPUT "${WF_RUNTIME_DIAGNOSTICS_INCLUDE}"
    COMMAND python3 "${CMAKE_SOURCE_DIR}/scripts/gen-runtime-diagnostics.py" "${WF_RUNTIME_DIAGNOSTICS_INCLUDE}"
    DEPENDS "${CMAKE_SOURCE_DIR}/scripts/gen-runtime-diagnostics.py" "${CMAKE_SOURCE_DIR}/scripts/runtime_options_inventory.py"
            "${CMAKE_SOURCE_DIR}/scripts/level_memory_settings.py" "${CMAKE_SOURCE_DIR}/wfsource/source/game/gamestrm.inc"
            "${CMAKE_SOURCE_DIR}/wfsource/source/libstrm.inc"
    VERBATIM)
add_custom_command(OUTPUT "${WF_PLANTED_OAD_INCLUDE}"
    COMMAND python3 "${CMAKE_SOURCE_DIR}/scripts/embed-planted-oad.py"
        "${CMAKE_SOURCE_DIR}/wfsource/source/oas/plantedtanksettings.oad" "${WF_PLANTED_OAD_INCLUDE}"
    DEPENDS "${CMAKE_SOURCE_DIR}/scripts/embed-planted-oad.py" "${CMAKE_SOURCE_DIR}/wfsource/source/oas/plantedtanksettings.oad"
    VERBATIM)
list(APPEND WF_SOURCES "${CMAKE_SOURCE_DIR}/engine/runtime_properties.cpp" "${CMAKE_SOURCE_DIR}/engine/runtime_oad_adapter.cpp" "${CMAKE_SOURCE_DIR}/engine/runtime_property_form.cpp" "${CMAKE_SOURCE_DIR}/engine/runtime_property_host.cpp" "${CMAKE_SOURCE_DIR}/engine/planted_preview.cpp" "${CMAKE_SOURCE_DIR}/engine/runtime_diagnostics_form.cpp" "${WF_PLANTED_OAD_INCLUDE}" "${WF_RUNTIME_DIAGNOSTICS_INCLUDE}" "${CMAKE_SOURCE_DIR}/wfsource/source/game/runtime_options.cc")
if(WF_LIFETIME_DIAGNOSTICS)
    find_package(Threads REQUIRED)
    add_library(wf_lifetime STATIC engine/lifetime_diagnostics.cpp engine/lifetime_heap.cpp)
    target_include_directories(wf_lifetime PUBLIC ${ENG_INC})
    target_compile_definitions(wf_lifetime PUBLIC WF_LIFETIME_DIAGNOSTICS)
    target_link_libraries(wf_lifetime PUBLIC Threads::Threads ${CMAKE_DL_LIBS})
endif()
add_library(wfengine STATIC ${WF_SOURCES})
# The UI font (game/ui_font.hp) comes from cd.iff's UIFT chunk. Linux desktop
# -L runs often have no cd.iff in their working directory, so they read the
# source tree's committed bake instead (docs/plans/2026-10-17-settings-editor-font.md).
if(NOT ANDROID AND NOT EMSCRIPTEN AND NOT APPLE)
    set_source_files_properties(${SRC}/game/ui_font_engine.cc PROPERTIES COMPILE_DEFINITIONS
        "WF_UI_FONT_SOURCE_PATH=\"${CMAKE_SOURCE_DIR}/wfsource/source/game/ui-font.wfga\"")
endif()
if(WF_TELEPORT_UBSAN)
    if(NOT CMAKE_CXX_COMPILER_ID MATCHES "GNU|Clang")
        message(FATAL_ERROR "WF_TELEPORT_UBSAN requires GCC or Clang")
    endif()
    set_source_files_properties(${SRC}/room/actrooms.cc PROPERTIES
        COMPILE_OPTIONS "-fsanitize=undefined;-fno-sanitize-recover=all")
    target_link_options(wfengine INTERFACE -fsanitize=undefined)
endif()
target_link_libraries(wfengine PUBLIC wf_property_core)
if(WF_LIFETIME_DIAGNOSTICS)
    target_link_libraries(wfengine PUBLIC wf_lifetime)
endif()
target_include_directories(wfengine PUBLIC ${WF_INCLUDES})
target_include_directories(wfengine PRIVATE "${CMAKE_CURRENT_BINARY_DIR}/generated")
target_compile_definitions(wfengine PUBLIC ${WF_DEFS})
target_compile_options(wfengine PRIVATE
    -fpermissive -w
    -fno-rtti   # WF uses kind()/EActorKind dispatch, never dynamic_cast (no-RTTI constraint)
    "-D__GAME__=\"wf_game\""
    "-DERR_DEBUG(x)="
    "$<$<OR:$<CONFIG:Debug>,$<CONFIG:RelWithDebInfo>>:-O0;-g>"
    "$<$<AND:$<CONFIG:Release>,$<CXX_COMPILER_ID:Clang>>:${WF_REL_OPT};-ffunction-sections;-fdata-sections;-fvisibility=hidden;-fno-exceptions;-fno-unwind-tables;-fno-asynchronous-unwind-tables>"
)
if(ANDROID OR IOS OR APPLE OR EMSCRIPTEN)
    # Legacy `register` keyword is C++17-removed; WF's pigsys/endian.cc still
    # uses it. Silence to match the Linux build's permissive stance. (APPLE
    # covers both iOS and macOS desktop; Emscripten's emcc is also Clang.)
    target_compile_options(wfengine PRIVATE -Wno-register)
endif()

# iOS: miniaudio.h (included via audio/linux/audio_internal.hp) pulls in
# AVFoundation.framework headers on Darwin, which contain Objective-C syntax.
# The audio/linux/*.cc files would fail to parse as plain C++, so compile them
# as Objective-C++ on iOS. (Linux/Android stay on plain C++ — no AVFoundation.)
if(APPLE)
    # OBJCXX is only needed on Apple: miniaudio.h pulls in AVFoundation (ObjC)
    # on Darwin. Ninja doesn't auto-enable it the way Xcode does, so we enable
    # it explicitly here. Linux/Android use plain C++ — gobjc++ not required.
    enable_language(OBJCXX)
    # Both iOS and macOS desktop: miniaudio.h pulls in AVFoundation (ObjC) on
    # Darwin, so the audio/linux/*.cc TUs must compile as Objective-C++.
    foreach(_audio_src miniaudio_impl.cc music.cc buffer.cc device.cc)
        set_source_files_properties(
            ${SRC}/audio/linux/${_audio_src}
            PROPERTIES LANGUAGE OBJCXX
        )
    endforeach()
endif()

# ─── wf_game target ───────────────────────────────────────────────────────────
# Thin per-platform executable: provides the entry point (main / android_main)
# and links wfengine. The platform-shell file also defines symbols the engine
# library references but doesn't define (FatalError, _PlatformSpecificInit,
# _PlatformSpecificUnInit) — those resolve at link time.
if(ANDROID)
    add_library(wf_game SHARED ${WF_PLATFORM_SHELL_SOURCES})
    # ANativeActivity_onCreate lives in android_native_app_glue.c and is the
    # Android loader's entry point. Without -u the linker garbage-collects it.
    target_link_options(wf_game PRIVATE -u ANativeActivity_onCreate)
    # Android 15+ devices may use 16 KiB pages. Match the screensaver host's
    # alignment so the native game library loads without a compatibility dialog.
    target_link_options(wf_game PRIVATE
        "-Wl,-z,max-page-size=16384"
        "-Wl,-z,common-page-size=16384")
    # -fvisibility=hidden only covers code we compile with it. The archives
    # linked in whole-sale still export every symbol: the static C++ runtime
    # (libc++_static/libc++abi/libunwind, ~1,500 std:: symbols), the compiler
    # builtins (__emutls_get_address) and zforth (C, built without the flag,
    # 11 zf_* symbols). Nothing outside libwf_game.so links against any of
    # them — the APK ships no other native library — so hide them all.
    # Archives are named one by one, never ALL: libwfengine.a holds HAL
    # functions marked WF_ANDROID_EXPORT that must stay exported.
    # Plan: docs/plans/2026-04-18-android-size-trim-iter-2.md (item 2).
    # tests/test_android_size_trim.py pins the resulting export set.
    target_link_options(wf_game PRIVATE
        "$<$<AND:$<CONFIG:Release>,$<CXX_COMPILER_ID:Clang>>:-Wl,--exclude-libs,libc++_static.a;-Wl,--exclude-libs,libc++abi.a;-Wl,--exclude-libs,libunwind.a;-Wl,--exclude-libs,libclang_rt.builtins-aarch64-android.a;-Wl,--exclude-libs,libclang_rt.builtins-arm-android.a;-Wl,--exclude-libs,libzforth.a;-Wl,--exclude-libs,libwf_attr_edit.a>"
    )
    # The list above names archives, so it lapses whenever one joins the link: the Rust
    # attribute library (libwf_attr_edit.a) did, and the release library exported 1,843
    # symbols instead of 20 until 2026-12-29. The version script is the allow-list that
    # cannot lapse: only the names in scripts/android_exports.py are exported, in every
    # configuration. --undefined-version: a name may be absent from one flavor
    # (WFAndroidInputProbe* exist only with WF_INPUT_PROBE). scripts/release-gate.py
    # (exports) checks the built library. Plan: docs/plans/2026-12-29-release-gate.md.
    set(WF_GAME_EXPORT_MAP "${CMAKE_CURRENT_BINARY_DIR}/generated/wf_game.exports.map")
    file(MAKE_DIRECTORY "${CMAKE_CURRENT_BINARY_DIR}/generated")
    execute_process(
        COMMAND python3 "${CMAKE_SOURCE_DIR}/scripts/android_exports.py" --version-script wf_game
        OUTPUT_FILE "${WF_GAME_EXPORT_MAP}" RESULT_VARIABLE _wf_export_map_rc)
    if(NOT _wf_export_map_rc EQUAL 0)
        message(FATAL_ERROR "scripts/android_exports.py --version-script wf_game failed")
    endif()
    set_property(DIRECTORY APPEND PROPERTY CMAKE_CONFIGURE_DEPENDS "${CMAKE_SOURCE_DIR}/scripts/android_exports.py")
    target_link_options(wf_game PRIVATE "-Wl,--version-script=${WF_GAME_EXPORT_MAP}" "-Wl,--undefined-version")
    set_property(TARGET wf_game APPEND PROPERTY LINK_DEPENDS "${WF_GAME_EXPORT_MAP}")
elseif(IOS)
    # MACOSX_BUNDLE makes this an .app directory rather than a bare Mach-O.
    # Phase 1C fills in the Info.plist + launch screen via target properties.
    add_executable(wf_game MACOSX_BUNDLE ${WF_PLATFORM_SHELL_SOURCES})
elseif(APPLE)
    # macOS desktop — MACOSX_BUNDLE packages wf_game as a proper .app. Assets
    # (cd.iff, level0.mid, soundfont) are bundled into Contents/Resources/ and
    # accessed via the NSBundle accessor installed by platform_init.cc. The
    # Codemagic smoke test runs the binary inside the bundle directly with -L so
    # it bypasses the cd.iff AssetAccessor path entirely.
    add_executable(wf_game MACOSX_BUNDLE ${WF_PLATFORM_SHELL_SOURCES})
else()
    add_executable(wf_game ${WF_PLATFORM_SHELL_SOURCES})
    # wf_game always keeps its name as the game-engine runtime. The editor is
    # its own `wf-edit` application target (see the WF_ENABLE_EDITOR block
    # below), not a renamed engine binary.
endif()

# wf_game's shell file inherits include dirs + compile definitions from
# wfengine via target_link_libraries (PUBLIC propagation). Compile options
# don't propagate; re-apply the engine flags to wf_game's shell so it compiles
# with the same -fpermissive / __GAME__ / etc. as engine sources.
target_compile_options(wf_game PRIVATE
    -fpermissive -w
    -fno-rtti   # see wfengine block — no-RTTI constraint
    "-D__GAME__=\"wf_game\""
    "-DERR_DEBUG(x)="
    "$<$<OR:$<CONFIG:Debug>,$<CONFIG:RelWithDebInfo>>:-O0;-g>"
    "$<$<AND:$<CONFIG:Release>,$<CXX_COMPILER_ID:Clang>>:${WF_REL_OPT};-ffunction-sections;-fdata-sections;-fvisibility=hidden;-fno-exceptions;-fno-unwind-tables;-fno-asynchronous-unwind-tables>"
)
# These are native GNU ld / LLVM lld link flags. Emscripten's wasm-ld rejects
# --icf and --export-dynamic-symbol (unknown arguments), and ANativeActivity_onCreate
# is Android-only. The web build gets its own -flto=thin in the EMSCRIPTEN link
# block below instead. (emcc is Clang, so without this guard the generator
# expression fires for the web build and wasm-ld errors out — see plan Phase 1.)
if(NOT EMSCRIPTEN)
    target_link_options(wf_game PRIVATE
        "$<$<AND:$<CONFIG:Release>,$<CXX_COMPILER_ID:Clang>>:-flto=thin;-Wl,--gc-sections;-Wl,--icf=safe;-Wl,-O2;-Wl,--export-dynamic-symbol=ANativeActivity_onCreate>"
    )
endif()
if(ANDROID OR IOS OR APPLE OR EMSCRIPTEN)
    target_compile_options(wf_game PRIVATE -Wno-register)
endif()

if(ANDROID)
    # Bump Jolt + zforth to -O3 in Release to match main target. (Jolt is ~36%
    # of .text so even +10% speed here moves the needle.) Jolt has no `throw`
    # in its source, so -fno-exceptions is a drop-in win — removes all the
    # .eh_frame / .gcc_except_table entries that C++ template-heavy code
    # generates by default.
    if(TARGET Jolt)
        target_compile_options(Jolt PRIVATE "$<$<AND:$<CONFIG:Release>,$<CXX_COMPILER_ID:Clang>>:-O3;-flto=thin;-ffunction-sections;-fdata-sections;-fvisibility=hidden;-fno-exceptions;-fno-unwind-tables;-fno-asynchronous-unwind-tables>")
    endif()
    if(TARGET zforth)
        target_compile_options(zforth PRIVATE "$<$<AND:$<CONFIG:Release>,$<CXX_COMPILER_ID:Clang>>:-O3;-flto=thin;-ffunction-sections;-fdata-sections>")
    endif()
endif()

# ─── Platform link libraries ──────────────────────────────────────────────────
# OS-level libraries the engine code calls into. PUBLIC on wfengine so they
# propagate transitively — wf_game (and any future host like the editor) just
# `target_link_libraries(... wfengine)` and gets them automatically.
if(ANDROID)
    list(APPEND WF_LINK_LIBS EGL GLESv3 android log m OpenSLES)
elseif(IOS)
    # Metal/MetalKit added 2026-04-22 for Phase 2A (MetalView in hal/ios/
    # drives a CAMetalLayer clear via CADisplayLink). Phase 2B wires this to
    # the engine RendererBackend proper.
    # AVFoundation + AudioToolbox + CoreAudio are pulled in by miniaudio's
    # iOS backend (AVAudioSession, route-change notifications, etc.).
    list(APPEND WF_LINK_LIBS
        "-framework Foundation"
        "-framework UIKit"
        "-framework QuartzCore"
        "-framework CoreFoundation"
        "-framework Metal"
        "-framework MetalKit"
        "-framework AVFoundation"
        "-framework AudioToolbox"
        "-framework CoreAudio"
    )
elseif(APPLE)
    # macOS desktop. Metal + QuartzCore added in Phase 2 of
    # docs/plans/2026-09-20-macos-metal-renderer.md — gfx/metal/backend_metal.mm
    # now renders the frame into an offscreen MTLTexture (no window, no
    # drawable, so no MetalKit and no AppKit yet; those arrive with Phase 4's
    # window). miniaudio uses CoreAudio (it pulls AVFoundation + AudioToolbox on
    # Darwin). Still NO OpenGL.framework — the GL entry points the shared gfx/
    # code still references are stubbed in hal/macos/gl_stubs.cc — and NO X11.
    # Phase 4 (D5/O4): GLFW owns the window + input, shared with the editor
    # rather than forked into a bespoke AppKit host. GLFW_BUILD_COCOA already
    # defaults ON for APPLE (third_party/glfw/CMakeLists.txt:28), so nothing
    # needs flipping — the only obstacle was that the editor's GLFW block sits
    # inside if(WF_ENABLE_EDITOR ...), which the macOS arm forces OFF. Adding it
    # here, guarded, so an editor-enabled build cannot add the subdirectory
    # twice.
    if(NOT TARGET glfw)
        set(GLFW_BUILD_DOCS     OFF CACHE BOOL "" FORCE)
        set(GLFW_BUILD_TESTS    OFF CACHE BOOL "" FORCE)
        set(GLFW_BUILD_EXAMPLES OFF CACHE BOOL "" FORCE)
        set(GLFW_BUILD_WAYLAND  OFF CACHE BOOL "" FORCE)
        add_subdirectory(${CMAKE_SOURCE_DIR}/third_party/glfw
                         ${CMAKE_BINARY_DIR}/glfw)
    endif()
    list(APPEND WF_LINK_LIBS
        glfw
        "-framework Cocoa"
        "-framework IOKit"
        "-framework Foundation"
        "-framework CoreFoundation"
        "-framework Metal"
        "-framework QuartzCore"
        "-framework CoreAudio"
        "-framework AudioToolbox"
        "-framework AVFoundation"
        m pthread
    )
elseif(EMSCRIPTEN)
    # Browser: no native libs — GL resolves to WebGL via Emscripten's GLES3
    # emulation. v2 (plan Phase 7) drives the loop with emscripten_set_main_loop
    # (game.cc RunLevelWeb/WebTick) and no longer links -sASYNCIFY: the per-frame
    # emscripten_sleep yield is gone, which strips the ASYNCIFY instrumentation
    # bulk from the wasm. See docs/plans/2026-06-11-web-canvas-port.md Phase 7.
    target_link_options(wf_game PRIVATE
        -sMIN_WEBGL_VERSION=2
        -sMAX_WEBGL_VERSION=2
        -sALLOW_MEMORY_GROWTH=1
        # Jolt's ragdoll solver needs more than Emscripten's 64 KB default.
        -sSTACK_SIZE=8388608
        -sEXIT_RUNTIME=0
        # callMain: the shell gates engine start on a click (Module.noInitialRun);
        # requestFullscreen: the shell's fullscreen button. Both must be exported.
        -sEXPORTED_RUNTIME_METHODS=callMain,requestFullscreen
        -lidbfs.js                                  # IDBFS for persistent hi-scores (P6.1)
        # wfengine.a objects are thin-LTO bitcode (Release+Clang compile flags);
        # match at link so wasm-ld LTO-compiles them, and run binaryen -O3 over
        # the final wasm.
        "$<$<CONFIG:Release>:${WF_WEB_LINK_OPT}>"
        ${WF_WEB_EXTRA_LINK}
        # The custom shell (web/shell.html) selects the level via ?level=<name>.
        "SHELL:--shell-file ${CMAKE_SOURCE_DIR}/web/shell.html"
    )
    # Preloaded demo levels — the "-standalone" L-chunk variants (complete
    # L-chunks the -L path loads directly), NOT the LVAS asset-bundle .iff. To add
    # a demo: add a slug here AND a switcher entry on the worldfoundry.org
    # /v2/play page. moon is the only heavy one and also needs the --vram-* args
    # the shell's LEVEL_ARGS passes.
    set(WF_WEB_LEVELS
        moon_site01-standalone  snowgoons-standalone      qbert_practice-standalone
        smb_w1_1-standalone     smb_w1_2-standalone        smb_w1_3-standalone
        smb_w1_4-standalone     marble-madness-standalone  pilot_demo-standalone
    )
    # A page that embeds one level carries only that one (docs/howto/embed-a-level-in-a-web-page.md):
    # -DWF_WEB_ONLY_LEVELS="tm30_betta-standalone" replaces the list above.
    set(WF_WEB_ONLY_LEVELS "" CACHE STRING "Preload only these -standalone levels instead of the demo levels")
    if(WF_WEB_ONLY_LEVELS)
        set(WF_WEB_LEVELS ${WF_WEB_ONLY_LEVELS})
    endif()
    # Extra levels for a test build only, never the published bundle: for example
    # -DWF_WEB_EXTRA_LEVELS="aquarium_blue_shrimp-standalone;aquarium_jellyfish-standalone"
    # for the WebGL translucency check (docs/plans/2026-10-02-condo-translucency.md).
    set(WF_WEB_EXTRA_LEVELS "" CACHE STRING "Extra -standalone levels to preload into a test web build")
    list(APPEND WF_WEB_LEVELS ${WF_WEB_EXTRA_LEVELS})
    foreach(_lvl ${WF_WEB_LEVELS})
        target_link_options(wf_game PRIVATE
            "SHELL:--preload-file ${CMAKE_SOURCE_DIR}/wflevels/${_lvl}.iff@/${_lvl}.iff")
        # --preload-file is no dependency by itself: without this a changed level stays unpacked.
        set_property(TARGET wf_game APPEND PROPERTY
            LINK_DEPENDS "${CMAKE_SOURCE_DIR}/wflevels/${_lvl}.iff")
    endforeach()
    # The UI font: the web build loads -L levels and no cd.iff, so it preloads the bare atlas.
    # A level that shows no text can leave it out, 2.8 MB: -DWF_WEB_UI_FONT=OFF packs a marker
    # instead, because a font that is merely missing must still stop the engine.
    option(WF_WEB_UI_FONT "Preload the UI font into the web build" ON)
    set(_font ui-font.none)
    if(WF_WEB_UI_FONT)
        set(_font ui-font.wfga)
    endif()
    target_link_options(wf_game PRIVATE
        "SHELL:--preload-file ${CMAKE_SOURCE_DIR}/wfsource/source/game/${_font}@/${_font}")
    set_target_properties(wf_game PROPERTIES SUFFIX ".html")
else()
    list(APPEND WF_LINK_LIBS GL GLU X11 m pthread dl)
    # wf_game-specific link option (noexecstack on the final exe, not on the
    # library — static libraries don't have a stack to mark).
    target_link_options(wf_game PRIVATE -Wl,-z,noexecstack)
    if(WF_ENABLE_STEAM)
        target_link_directories(wf_game PRIVATE
            ${STEAM_DIR}/redistributable_bin/linux64)
        list(APPEND WF_LINK_LIBS steam_api)
        target_link_options(wf_game PRIVATE "-Wl,-rpath,$$ORIGIN")
    endif()
endif()

target_link_libraries(wfengine PUBLIC ${WF_LINK_LIBS})
target_link_libraries(wf_game  PRIVATE wfengine)

# ─── Host-GL e2e test ────────────────────────────────────────────────────────
# Drives a real WFGame through Load/Step×N/Unload against a host-supplied
# X11/GLX context — proves the Phase 0a libwfengine.a split lets external
# hosts (the upcoming collaborative editor) supply their own main without
# duplicate-symbol errors, and proves the Phase B LIFO fixes in
# ~Level/~WFGame hold when driven from outside RunLevel.
# Linux/desktop only — host GL plumbing is X11/GLX specific.
if(NOT ANDROID AND NOT IOS AND NOT APPLE AND NOT EMSCRIPTEN)
    # macOS desktop is excluded here: these are X11/GLX host-GL + ctest targets
    # that don't apply to the headless bring-up. macOS verifies by running the
    # binary directly (--frame-step-smoke) in the Codemagic workflow. Re-add
    # once the real renderer + display land.
    # Same compile-options as wf_game's shell — Jolt's inline JPH_OVERRIDE_NEW_DELETE
    # operators have ODR sensitivity across translation units that compile with
    # different optimization levels; matching -O0/-g keeps the inlined op-new in
    # the harness binary-compatible with the engine library's calls into it.
    add_executable(wf_host_gl_e2e_test
        engine/wf_host_gl_test/host_gl_e2e_test.cc)
    target_link_libraries(wf_host_gl_e2e_test PRIVATE wfengine)
    target_compile_options(wf_host_gl_e2e_test PRIVATE
        -fpermissive -w
        -fno-rtti   # no-RTTI constraint applies to every TU, incl. test harness
        "-D__GAME__=\"wf_host_gl_e2e_test\""
        "-DERR_DEBUG(x)="
        "$<$<OR:$<CONFIG:Debug>,$<CONFIG:RelWithDebInfo>>:-O0;-g>"
        "$<$<AND:$<CONFIG:Release>,$<CXX_COMPILER_ID:Clang>>:-O3;-flto=thin>"
    )

    # ─── CTest cycle-stability tests ──────────────────────────────────────────
    # Three CLI-level tests at increasing cycle counts catch three failure
    # modes: cycle1 = basic unload regression gate (Phase B's LIFO fixes),
    # cycle2 = "second-cycle uses stale static state" (most common multi-
    # cycle bug), cycle5 = slow accumulation (one-entry-per-cycle leaks
    # that wouldn't show at cycle 2). Two host-GL harness tests prove the
    # external-host path stays clean and are labelled `gl` so headless CI
    # can exclude them via `ctest -LE gl`.
    enable_testing()
    add_executable(doom_fire_test tests/doom_fire_test.cc)
    target_link_libraries(doom_fire_test PRIVATE wfengine)
    target_compile_options(doom_fire_test PRIVATE -fno-rtti -fpermissive)
    add_test(NAME doom_fire COMMAND doom_fire_test)
    add_executable(texture_atlas_address_test tests/texture_atlas_address_test.cc)
    target_link_libraries(texture_atlas_address_test PRIVATE wfengine)
    target_compile_options(texture_atlas_address_test PRIVATE -fno-rtti -fpermissive)
    add_test(NAME texture_atlas_address COMMAND texture_atlas_address_test)
    # Level-lifetime VRAM slots (docs/plans/2026-12-04-single-room-levels-use-perm-vram.md).
    add_executable(level_texture_slots_test tests/level_texture_slots_test.cc)
    target_link_libraries(level_texture_slots_test PRIVATE wfengine)
    target_compile_options(level_texture_slots_test PRIVATE -fno-rtti -fpermissive)
    add_test(NAME level_texture_slots COMMAND level_texture_slots_test)
    add_executable(static_model_sharing_test tests/static_model_sharing.cc)
    target_link_libraries(static_model_sharing_test PRIVATE wfengine)
    target_compile_options(static_model_sharing_test PRIVATE -fno-rtti -fpermissive)
    add_test(NAME static_model_sharing COMMAND static_model_sharing_test ${CMAKE_SOURCE_DIR})

    # The five species deformers on the real aquarium meshes, compared bit for
    # bit with fixtures recorded before the E0 generic-slot move
    # (docs/plans/2026-10-16-saltwater-seahorses.md). Re-record only on purpose:
    # deformer_golden_test <repo> <fixtures> --record
    add_executable(deformer_golden_test tests/deformer_golden.cc)
    target_link_libraries(deformer_golden_test PRIVATE wfengine)
    target_compile_options(deformer_golden_test PRIVATE -fno-rtti -fpermissive)
    add_test(NAME deformer_golden COMMAND deformer_golden_test
        ${CMAKE_SOURCE_DIR} ${CMAKE_SOURCE_DIR}/tests/fixtures/deformer_golden)
    # DFRM v1 evaluator: parity with the Python reference (dfrm_ref.py) on the
    # seven tail-rig mockup poses plus a clip/crossfade sequence, then the unit
    # checks (arc length, coils, clips, loader, exclusivity, face normals).
    add_executable(dfrm_strand_test tests/dfrm_strand.cc)
    target_link_libraries(dfrm_strand_test PRIVATE wfengine)
    target_compile_options(dfrm_strand_test PRIVATE -fno-rtti -fpermissive)
    find_package(Python3 COMPONENTS Interpreter)
    if(Python3_Interpreter_FOUND)
        add_executable(pose_deform_test tests/pose_deform.cc)
        target_link_libraries(pose_deform_test PRIVATE wfengine)
        target_compile_options(pose_deform_test PRIVATE -fno-rtti -fpermissive)
        add_test(NAME pose_deform COMMAND ${Python3_EXECUTABLE}
            ${CMAKE_SOURCE_DIR}/tests/pose_model.py $<TARGET_FILE:pose_deform_test>)
        add_executable(face_loader_regression_test docs/diagnostics/reef-triangle-normal-2026-11-06/loader-probe.cpp)
        target_link_libraries(face_loader_regression_test PRIVATE wfengine)
        target_compile_options(face_loader_regression_test PRIVATE -fno-rtti -fpermissive)
        add_test(NAME face_loader_regression COMMAND ${Python3_EXECUTABLE}
            ${CMAKE_SOURCE_DIR}/tests/face_loader_regression.py ${CMAKE_SOURCE_DIR} $<TARGET_FILE:face_loader_regression_test>)
        add_test(NAME dfrm_strand COMMAND ${Python3_EXECUTABLE}
            ${CMAKE_SOURCE_DIR}/wflevels/aquarium_tanks/dfrm_ref.py --check $<TARGET_FILE:dfrm_strand_test>)
    endif()
    if(WF_DEBUG_BRIDGE AND NOT WF_RUNTIME_DIAGNOSTICS)
        add_executable(debug_listener_reconnect_test tests/debug_listener_reconnect_test.cc)
        target_link_libraries(debug_listener_reconnect_test PRIVATE wfengine)
        target_compile_options(debug_listener_reconnect_test PRIVATE -fno-rtti)
        add_test(NAME debug_listener_reconnect COMMAND debug_listener_reconnect_test)
        set_tests_properties(debug_listener_reconnect PROPERTIES TIMEOUT 30)
    endif()
    add_executable(frame_rate_test tests/frame_rate_test.cc
        ${SRC}/hal/linux/lifecycle.cc)
    target_include_directories(frame_rate_test PRIVATE ${SRC})
    target_compile_definitions(frame_rate_test PRIVATE ${WF_DEFS})
    add_test(NAME frame_rate_sampler COMMAND frame_rate_test)
    set(WF_UI_FONT_FILE ${CMAKE_SOURCE_DIR}/wfsource/source/game/ui-font.wfga)
    add_executable(fps_overlay_test tests/fps_overlay_test.cc ${SRC}/game/fps_overlay.cc
        ${SRC}/game/ui_font.cc ${SRC}/game/bitmap_text.cc)
    target_include_directories(fps_overlay_test PRIVATE ${SRC})
    target_compile_definitions(fps_overlay_test PRIVATE ${WF_DEFS} WF_UI_FONT_SOURCE_PATH="${WF_UI_FONT_FILE}")
    if(WF_LIFETIME_DIAGNOSTICS)
        target_link_libraries(fps_overlay_test PRIVATE wf_lifetime)
    endif()
    add_test(NAME fps_overlay_layout COMMAND fps_overlay_test)
    # The UI font (docs/plans/2026-10-17-settings-editor-font.md, steps 3 and 4): the
    # committed ui-font.wfga passes Catalog::Load, covers the bake's list in all seven
    # variants, lays U+2190 out as '?', and measures as its advances plus kerning.
    add_executable(ui_font_test tests/ui_font_test.cc ${SRC}/game/ui_font.cc ${SRC}/game/bitmap_text.cc)
    target_include_directories(ui_font_test PRIVATE ${SRC})
    add_test(NAME ui_font COMMAND ui_font_test ${WF_UI_FONT_FILE})
    # 3D object picker geometry (docs/plans/2026-10-16-runtime-object-editing.md, step 9).
    if(WF_ASAN)
        add_executable(lifetime_sanitizer_fixture tests/lifetime_sanitizer_fixture.cc)
        add_test(NAME lifetime_external_sanitizers
            COMMAND python3 ${CMAKE_SOURCE_DIR}/tests/check_lifetime_sanitizers.py $<TARGET_FILE:lifetime_sanitizer_fixture>)
    endif()

    find_package(Threads REQUIRED)
    add_executable(lifetime_diagnostics_test tests/lifetime_diagnostics_test.cc
        engine/lifetime_diagnostics.cpp engine/lifetime_heap.cpp)
    target_include_directories(lifetime_diagnostics_test PRIVATE ${ENG_INC})
    target_compile_definitions(lifetime_diagnostics_test PRIVATE WF_LIFETIME_DIAGNOSTICS)
    target_link_libraries(lifetime_diagnostics_test PRIVATE Threads::Threads ${CMAKE_DL_LIBS})
    add_test(NAME lifetime_diagnostics_faults
        COMMAND python3 ${CMAKE_SOURCE_DIR}/tests/check_lifetime_diagnostics.py $<TARGET_FILE:lifetime_diagnostics_test>)

    add_executable(object_picker_test tests/object_picker_test.cc)
    target_include_directories(object_picker_test PRIVATE ${CMAKE_SOURCE_DIR}/engine)
    add_test(NAME object_picker COMMAND object_picker_test)
    # Level Object appended fields (game/levelobj_fields.hp): committed levels compiled
    # before the Runtime Editing appends load unchanged, with nothing editable
    # (docs/plans/2026-10-16-runtime-object-editing.md, step 7). tests/test_levelobj_fields.py
    # runs the same probe under ASan with negative controls.
    add_executable(levelobj_fields_test tests/levelobj_fields_test.cc)
    target_include_directories(levelobj_fields_test PRIVATE ${SRC})
    target_compile_definitions(levelobj_fields_test PRIVATE ${WF_DEFS})
    foreach(_lvl_case "mm_practice/mm_practice.lvl|568" "aquarium_thai_reef/aquarium_thai_reef.lvl|572")
        string(REPLACE "|" ";" _lvl_parts "${_lvl_case}")
        list(GET _lvl_parts 0 _lvl_file)
        list(GET _lvl_parts 1 _lvl_bytes)
        get_filename_component(_lvl_name "${_lvl_file}" NAME_WE)
        add_test(NAME levelobj_short_record_${_lvl_name}
            COMMAND levelobj_fields_test level ${CMAKE_SOURCE_DIR}/wflevels/${_lvl_file})
        set_tests_properties(levelobj_short_record_${_lvl_name} PROPERTIES PASS_REGULAR_EXPRESSION
            "payload-bytes=${_lvl_bytes} prewarm=0 editable=-1 labels=-1 types=-1 has-editable=0")
    endforeach()
    add_executable(oad_field_location_test tests/oad_field_location_test.cc)
    target_include_directories(oad_field_location_test PRIVATE ${CMAKE_SOURCE_DIR}/engine)
    target_link_libraries(oad_field_location_test PRIVATE wf_property_core ${CMAKE_DL_LIBS})
    target_compile_options(oad_field_location_test PRIVATE -UNDEBUG)
    add_test(NAME oad_field_location COMMAND oad_field_location_test
        ${CMAKE_SOURCE_DIR}/wftools/wf_oad/tests/fixtures/levelobj.oad
        ${CMAKE_SOURCE_DIR}/wfsource/source/oas/plantedtanksettings.oad)
    add_executable(runtime_editable_list_test tests/runtime_editable_list_test.cc)
    target_include_directories(runtime_editable_list_test PRIVATE ${CMAKE_SOURCE_DIR}/engine)
    target_compile_options(runtime_editable_list_test PRIVATE -UNDEBUG)
    add_test(NAME runtime_editable_list COMMAND runtime_editable_list_test)
    add_executable(runtime_oad_adapter_test tests/runtime_oad_adapter_test.cc
        engine/runtime_oad_adapter.cpp engine/runtime_properties.cpp
        engine/runtime_property_form.cpp engine/runtime_property_host.cpp)
    target_include_directories(runtime_oad_adapter_test PRIVATE ${CMAKE_SOURCE_DIR}/engine)
    target_link_libraries(runtime_oad_adapter_test PRIVATE wf_property_core ${CMAKE_DL_LIBS})
    target_compile_options(runtime_oad_adapter_test PRIVATE -UNDEBUG)
    add_test(NAME runtime_oad_adapter COMMAND runtime_oad_adapter_test
        ${CMAKE_SOURCE_DIR}/wfsource/source/oas/plantedtanksettings.oad)
    add_executable(planted_preview_test tests/planted_preview_test.cpp
        engine/planted_preview.cpp engine/runtime_oad_adapter.cpp engine/runtime_properties.cpp
        "${WF_PLANTED_OAD_INCLUDE}")
    target_include_directories(planted_preview_test PRIVATE ${CMAKE_SOURCE_DIR}/engine "${CMAKE_CURRENT_BINARY_DIR}/generated")
    target_link_libraries(planted_preview_test PRIVATE wf_property_core ${CMAKE_DL_LIBS})
    target_compile_options(planted_preview_test PRIVATE -UNDEBUG)
    add_test(NAME planted_preview COMMAND planted_preview_test)
    add_executable(runtime_diagnostics_form_test tests/runtime_diagnostics_form_test.cpp
        engine/runtime_diagnostics_form.cpp engine/runtime_properties.cpp engine/runtime_property_form.cpp
        engine/runtime_property_host.cpp "${WF_RUNTIME_DIAGNOSTICS_INCLUDE}")
    target_include_directories(runtime_diagnostics_form_test PRIVATE ${CMAKE_SOURCE_DIR}/engine "${CMAKE_CURRENT_BINARY_DIR}/generated")
    target_link_libraries(runtime_diagnostics_form_test PRIVATE wf_property_core ${CMAKE_DL_LIBS})
    target_compile_options(runtime_diagnostics_form_test PRIVATE -UNDEBUG)
    add_test(NAME runtime_diagnostics_form COMMAND runtime_diagnostics_form_test)
    add_executable(runtime_common_override_test tests/runtime_common_override_test.cc)
    target_link_libraries(runtime_common_override_test PRIVATE wfengine)
    target_compile_options(runtime_common_override_test PRIVATE -UNDEBUG)
    add_test(NAME runtime_common_override COMMAND runtime_common_override_test)
    # Android touch-control geometry, hit-test and pointer ownership, including the card-open
    # layout (docs/plans/2026-11-01-touch-controls-over-cards.md). Header-only, so it runs on
    # the desktop build; -UNDEBUG keeps its asserts in Release.
    add_executable(android_touch_controls_test tests/android_touch_controls_test.cc)
    target_include_directories(android_touch_controls_test PRIVATE ${SRC})
    target_compile_options(android_touch_controls_test PRIVATE -UNDEBUG)
    add_test(NAME android_touch_controls COMMAND android_touch_controls_test)
    # The Android input probe's per-key latency bookkeeping (hal/android/input_probe.h;
    # docs/plans/2026-11-13-android-input-latency.md). Header-only, so it runs here.
    add_executable(android_input_probe_test tests/android_input_probe_test.cc)
    target_include_directories(android_input_probe_test PRIVATE ${SRC})
    add_test(NAME android_input_probe COMMAND android_input_probe_test)
    # Android EGL context-loss recovery decisions (gfx/gl/egl_recovery.hp, used by
    # gl/android_window.cc): swap result, error and debug-drop flag in, action out.
    add_executable(egl_rebuild_test tests/egl_rebuild_test.cc)
    target_include_directories(egl_rebuild_test PRIVATE ${SRC})
    add_test(NAME egl_rebuild COMMAND egl_rebuild_test)
    # wf_args.txt parsing shared by the Android format and the iOS app
    # (hal/args_file.hp; docs/plans in the chapter repo, 2026-11-01-parmenides-on-ios).
    add_executable(args_file_test tests/args_file_test.cc)
    target_include_directories(args_file_test PRIVATE ${SRC})
    add_test(NAME args_file COMMAND args_file_test)
    # The view a level's authored frame needs on each screen (gfx/authored_view.hp;
    # finding-your-way docs/plans/2026-11-02-fill-screen-keep-authored-frame.md).
    add_executable(authored_view_test tests/authored_view_test.cc)
    target_include_directories(authored_view_test PRIVATE ${SRC})
    add_test(NAME authored_view COMMAND authored_view_test)
    # The DISPLAY_* system mailboxes: the screen's shape for level scripts, written at level start and on a size change
    # (game/display_mailboxes.hp; docs/plans/2026-11-22-display-mailboxes.md).
    add_executable(display_mailboxes_test tests/display_mailboxes_test.cc)
    target_include_directories(display_mailboxes_test PRIVATE ${SRC})
    add_test(NAME display_mailboxes COMMAND display_mailboxes_test)
    if(NOT WF_FORTH_ENGINE STREQUAL "none" AND NOT WF_FORTH_ENGINE STREQUAL "zforth")
        add_executable(frame_rate_forth_probe tests/frame_rate_forth_probe.cc
            ${STUB_SRC}/scripting_${WF_FORTH_ENGINE}.cc)
        target_include_directories(frame_rate_forth_probe PRIVATE ${WF_INCLUDES})
        target_compile_definitions(frame_rate_forth_probe PRIVATE ${WF_DEFS})
        if(WF_FORTH_ENGINE STREQUAL "libforth")
            target_link_libraries(frame_rate_forth_probe PRIVATE libforth_lib)
        else()
            target_link_libraries(frame_rate_forth_probe PRIVATE ${WF_FORTH_ENGINE})
        endif()
        add_test(NAME frame_rate_optional_forth COMMAND frame_rate_forth_probe)
    endif()
    if(WF_DEBUG_BRIDGE AND NOT WF_RUNTIME_DIAGNOSTICS AND WF_FORTH_ENGINE STREQUAL "zforth")
        find_package(Python3 COMPONENTS Interpreter)
        if(Python3_Interpreter_FOUND)
            add_test(NAME frame_rate_mailbox
                COMMAND ${Python3_EXECUTABLE}
                    ${CMAKE_SOURCE_DIR}/tests/frame_rate_integration.py
                    $<TARGET_FILE:wf_game>)
            add_test(NAME frame_rate_mailbox_fixed_sim
                COMMAND ${Python3_EXECUTABLE}
                    ${CMAKE_SOURCE_DIR}/tests/frame_rate_integration.py
                    $<TARGET_FILE:wf_game> -rate10)
            add_test(NAME debug_listener_smb_transitions
                COMMAND ${Python3_EXECUTABLE}
                    ${CMAKE_SOURCE_DIR}/tests/debug_listener_smb_transitions.py
                    $<TARGET_FILE:wf_game>)
            add_test(NAME cross_room_teleports
                COMMAND ${Python3_EXECUTABLE}
                    ${CMAKE_SOURCE_DIR}/tests/verify_cross_room_teleports.py
                    --binary $<TARGET_FILE:wf_game>
                    --level ${CMAKE_SOURCE_DIR}/wflevels/teleport_regression-standalone.iff
                    --out ${CMAKE_BINARY_DIR}/teleport-regression --laps 5
                    --require-camera --audit-boundary)
            set_tests_properties(cross_room_teleports PROPERTIES
                LABELS "gl;teleport" ENVIRONMENT "DISPLAY=:0" TIMEOUT 60)
            add_test(NAME cross_room_teleports_mutation
                COMMAND ${Python3_EXECUTABLE}
                    ${CMAKE_SOURCE_DIR}/tests/verify_cross_room_teleports.py
                    --binary $<TARGET_FILE:wf_game>
                    --level ${CMAKE_SOURCE_DIR}/wflevels/teleport_regression-standalone.iff
                    --out ${CMAKE_BINARY_DIR}/teleport-regression-mutation --laps 5
                    --mutation --require-camera --audit-boundary)
            set_tests_properties(cross_room_teleports_mutation PROPERTIES
                LABELS "gl;teleport" ENVIRONMENT "DISPLAY=:0" TIMEOUT 60)
            add_test(NAME unloaded_actor_teleports
                COMMAND ${Python3_EXECUTABLE}
                    ${CMAKE_SOURCE_DIR}/tests/reproduce_unloaded_actor.py
                    --binary $<TARGET_FILE:wf_game>
                    --level ${CMAKE_SOURCE_DIR}/wflevels/unloaded_actor_regression-standalone.iff
                    --out ${CMAKE_BINARY_DIR}/unloaded-actor-regression --expect-fixed)
            set_tests_properties(unloaded_actor_teleports PROPERTIES
                LABELS "gl;teleport" ENVIRONMENT "DISPLAY=:0" TIMEOUT 60)
            set_tests_properties(debug_listener_smb_transitions PROPERTIES
                LABELS "gl" ENVIRONMENT "DISPLAY=:0" TIMEOUT 120)
            if(WF_DEBUG_DEFINES)
                set(_wf_expect_asserts 1)
            else()
                set(_wf_expect_asserts 0)
            endif()
            set_tests_properties(frame_rate_mailbox frame_rate_mailbox_fixed_sim PROPERTIES
                LABELS "gl" ENVIRONMENT "DISPLAY=:0;WF_EXPECT_ASSERTS=${_wf_expect_asserts}" TIMEOUT 60)
        endif()
    endif()
    set(WF_TEST_LEVEL
        ${CMAKE_SOURCE_DIR}/wflevels/qbert_practice/qbert_practice-standalone.iff)
    set(WF_TEST_SNOW_LEVEL
        ${CMAKE_SOURCE_DIR}/wflevels/snowgoons-blender/snowgoons-standalone.iff)
    set(WF_TEST_RUN_DIR
        ${CMAKE_SOURCE_DIR}/wfsource/source/game)  # so cd.iff resolves

    # Allocator self-check — no level, no window, no assets. Pins the invariant
    # that a WF pool array carries no compiler array cookie, so the alloc/free
    # pair stays correct on every ABI (8-byte Itanium cookie on x86_64 vs
    # 16-byte ARM cookie on arm64 is what broke ~Room on macOS; see
    # memory/pooltest.cc and docs/plans/2026-09-20-macos-phase0-green-baseline.md).
    if(WF_SELF_TESTS)
        add_test(NAME memory_pool_arrays
            COMMAND $<TARGET_FILE:wf_game> --memory-test
            WORKING_DIRECTORY ${WF_TEST_RUN_DIR})
    endif()

    add_test(NAME wf_game_smoke_cycle1
        COMMAND $<TARGET_FILE:wf_game> --frame-step-smoke=30 --cycles=1 -L${WF_TEST_LEVEL}
        WORKING_DIRECTORY ${WF_TEST_RUN_DIR})
    add_test(NAME wf_game_smoke_cycle2
        COMMAND $<TARGET_FILE:wf_game> --frame-step-smoke=30 --cycles=2 -L${WF_TEST_LEVEL}
        WORKING_DIRECTORY ${WF_TEST_RUN_DIR})
    # cycle5 omitted from the default set — qbert's per-actor Forth dictionary
    # doesn't reset between cycles, so cycle 2+ logs "zforth error 7" without
    # crashing. Run by hand when investigating multi-cycle stability.

    add_test(NAME wf_game_smoke_snow_cycle1
        COMMAND $<TARGET_FILE:wf_game> --frame-step-smoke=30 --cycles=1 -L${WF_TEST_SNOW_LEVEL}
        WORKING_DIRECTORY ${WF_TEST_RUN_DIR})
    add_test(NAME wf_game_smoke_snow_cycle2
        COMMAND $<TARGET_FILE:wf_game> --frame-step-smoke=30 --cycles=2 -L${WF_TEST_SNOW_LEVEL}
        WORKING_DIRECTORY ${WF_TEST_RUN_DIR})

    # Two aquarium tanks carry textures larger than the default 256² VRAM slot
    # (lionfish Perm/Room0 512 wide, plants Perm 1024² since the seahorses). With the slot sizes the
    # aquarium app ships (wflevels/aquarium-wf_args.txt) they must
    # run 240 frames and exit 0. Without them, LoadTexture must refuse the
    # texture: a Release build used to write it past the 256² PixelMap buffer
    # and die at exit in ~VideoMemory with "free(): invalid pointer" (lionfish)
    # or "free(): invalid size" (plants). See docs/BUGS.md, 2026-10-16.
    set(WF_AQUARIUM_VRAM_ARGS --vram-width=2048 --vram-height=1024
        --vram-slot-width=512 --vram-slot-height=512
        --vram-perm-width=1024 --vram-perm-height=1024)
    foreach(_tank aquarium_lionfish aquarium_plants)
        add_test(NAME wf_game_smoke_${_tank}
            COMMAND $<TARGET_FILE:wf_game> ${WF_AQUARIUM_VRAM_ARGS}
                --frame-step-smoke=240 --cycles=1
                -L${CMAKE_SOURCE_DIR}/wflevels/${_tank}-standalone.iff
            WORKING_DIRECTORY ${WF_TEST_RUN_DIR})
        add_test(NAME wf_game_smoke_${_tank}_default_vram
            COMMAND $<TARGET_FILE:wf_game>
                --frame-step-smoke=240 --cycles=1
                -L${CMAKE_SOURCE_DIR}/wflevels/${_tank}-standalone.iff
            WORKING_DIRECTORY ${WF_TEST_RUN_DIR})
        set_tests_properties(wf_game_smoke_${_tank}_default_vram PROPERTIES
            PASS_REGULAR_EXPRESSION "does not fit its [0-9]+x[0-9]+ VRAM slot"
            FAIL_REGULAR_EXPRESSION "free\\(\\)|corrupted|AddressSanitizer")
    endforeach()

    add_executable(wf_opaque_material_gl_test tests/opaque_material_gl.cc)
    target_link_libraries(wf_opaque_material_gl_test PRIVATE wfengine)
    target_compile_options(wf_opaque_material_gl_test PRIVATE -fpermissive -w -fno-rtti)
    add_test(NAME opaque_material_programs COMMAND wf_opaque_material_gl_test)

    add_executable(wf_prelit_material_flags_test tests/prelit_material_flags.cc)
    target_link_libraries(wf_prelit_material_flags_test PRIVATE wfengine)
    target_compile_options(wf_prelit_material_flags_test PRIVATE -fpermissive -w -fno-rtti)
    add_test(NAME prelit_material_flags COMMAND wf_prelit_material_flags_test)
    add_executable(wf_prelit_vertex_gl_test tests/prelit_vertex_gl.cc)
    target_link_libraries(wf_prelit_vertex_gl_test PRIVATE wfengine)
    target_compile_options(wf_prelit_vertex_gl_test PRIVATE -fpermissive -w -fno-rtti)
    add_test(NAME prelit_vertex_gl COMMAND wf_prelit_vertex_gl_test)
    add_executable(wf_lamps_gl_test tests/lamps_gl.cc)
    target_link_libraries(wf_lamps_gl_test PRIVATE wfengine)
    target_compile_options(wf_lamps_gl_test PRIVATE -fpermissive -w -fno-rtti)
    add_test(NAME lamps_gl COMMAND wf_lamps_gl_test)
    set_tests_properties(prelit_vertex_gl lamps_gl PROPERTIES LABELS "gl")
    set_tests_properties(opaque_material_programs PROPERTIES LABELS "gl")

    # The four-lane static cull kernel against the scalar test (lanes model;
    # NEON itself runs only on 32-bit ARM under --static-mesh-check).
    add_executable(wf_backface_cull_kernel_test tests/backface_cull_kernel.cc)
    target_link_libraries(wf_backface_cull_kernel_test PRIVATE wfengine)
    target_compile_options(wf_backface_cull_kernel_test PRIVATE -fpermissive -w)
    add_test(NAME backface_cull_kernel COMMAND wf_backface_cull_kernel_test)

    add_executable(wf_compact_vertex_layout_test tests/compact_vertex_layout.cc)
    target_include_directories(wf_compact_vertex_layout_test PRIVATE ${SRC})
    add_test(NAME mesh_vertex_layout COMMAND wf_compact_vertex_layout_test)

    # E3 index ownership: mixed index widths and deletion across context loss.
    add_executable(wf_static_mesh_index_gl_test tests/static_mesh_index_gl.cc)
    target_link_libraries(wf_static_mesh_index_gl_test PRIVATE wfengine)
    target_compile_options(wf_static_mesh_index_gl_test PRIVATE -fpermissive -w -fno-rtti)
    add_test(NAME mesh_index_shared COMMAND wf_static_mesh_index_gl_test 1)
    add_test(NAME mesh_index_per_mesh COMMAND wf_static_mesh_index_gl_test 0)
    set_tests_properties(mesh_index_shared mesh_index_per_mesh PROPERTIES LABELS "gl")

    # Level textures across a real context loss: re-created from the resident
    # pixel buffer on the next bind or update; stale names are never deleted.
    add_executable(wf_pixelmap_context_loss_gl_test tests/pixelmap_context_loss_gl.cc)
    target_link_libraries(wf_pixelmap_context_loss_gl_test PRIVATE wfengine)
    target_compile_options(wf_pixelmap_context_loss_gl_test PRIVATE -fpermissive -w -fno-rtti)
    add_test(NAME pixelmap_context_loss COMMAND wf_pixelmap_context_loss_gl_test)
    set_tests_properties(pixelmap_context_loss PROPERTIES LABELS "gl")

    # A level's PERM chunk is one forward read: no backward seek into the
    # bundle (a deflated APK asset re-inflates from byte 0 on each one).
    add_executable(wf_perm_read_test tests/perm_read_test.cc)
    target_link_libraries(wf_perm_read_test PRIVATE wfengine)
    target_compile_options(wf_perm_read_test PRIVATE -fpermissive -w -fno-rtti)
    add_test(NAME perm_read COMMAND wf_perm_read_test)

    # DiskFileHD reads whole sectors from its position: consecutive reads need no
    # seek, a seek to the position is free, misuse and short reads stop the game.
    add_executable(wf_disk_file_test tests/disk_file_test.cc)
    target_link_libraries(wf_disk_file_test PRIVATE wfengine)
    target_compile_options(wf_disk_file_test PRIVATE -fpermissive -w -fno-rtti)
    add_test(NAME disk_file COMMAND wf_disk_file_test)

    # Depth testing in a context created after a loss (Android's in-place EGL
    # rebuild): a new context starts with it off and the scene must not draw
    # in submission order.
    add_executable(wf_egl_rebuild_depth_gl_test tests/egl_rebuild_depth_gl.cc)
    target_link_libraries(wf_egl_rebuild_depth_gl_test PRIVATE wfengine)
    target_compile_options(wf_egl_rebuild_depth_gl_test PRIVATE -fpermissive -w -fno-rtti)
    add_test(NAME egl_rebuild_depth COMMAND wf_egl_rebuild_depth_gl_test)
    set_tests_properties(egl_rebuild_depth PROPERTIES LABELS "gl")

    # Frame profile: the batch EndFrame flushes after Level::RenderScene closes
    # the profile frame still counts in that frame (game/runtime_profile.hp).
    add_executable(wf_frame_profile_flush_gl_test tests/frame_profile_flush_gl.cc)
    target_link_libraries(wf_frame_profile_flush_gl_test PRIVATE wfengine)
    target_compile_options(wf_frame_profile_flush_gl_test PRIVATE -fpermissive -w -fno-rtti)
    add_test(NAME frame_profile_flush COMMAND wf_frame_profile_flush_gl_test)
    set_tests_properties(frame_profile_flush PROPERTIES LABELS "gl")

    # E3 static mesh buffers (gfx/glpipeline/static_mesh.cc): with
    # WF_STATIC_MESH_CHECK=1 every bake is re-recorded at every draw and every
    # cull decision is compared with DrawTriangle's. mesh_bake: the recording
    # is identical under every frame's matrix; mesh_cull: zero differing
    # decisions. qbert_practice and snowgoons are two of the five levels whose
    # normals and windings disagree, and qbert squashes actors non-uniformly.
    find_package(Python3 COMPONENTS Interpreter)
    if(Python3_Interpreter_FOUND)
        add_test(NAME mesh_bake
            COMMAND ${Python3_EXECUTABLE} ${CMAKE_SOURCE_DIR}/tests/static_mesh_check.py
                --binary $<TARGET_FILE:wf_game> --check bake --frames 120
                --level ${WF_TEST_LEVEL} --level ${WF_TEST_SNOW_LEVEL}
            WORKING_DIRECTORY ${WF_TEST_RUN_DIR})
        add_test(NAME mesh_cull
            COMMAND ${Python3_EXECUTABLE} ${CMAKE_SOURCE_DIR}/tests/static_mesh_check.py
                --binary $<TARGET_FILE:wf_game> --check cull --frames 120
                --level ${WF_TEST_LEVEL} --level ${WF_TEST_SNOW_LEVEL}
            WORKING_DIRECTORY ${WF_TEST_RUN_DIR})
        # The baked cull inputs (NEON-cull Phase 1) against the exact test:
        # bit-identical inputs and zero differing decisions under real, random
        # and edge-on matrices.
        add_test(NAME static_cull_soa
            COMMAND ${Python3_EXECUTABLE} ${CMAKE_SOURCE_DIR}/tests/static_mesh_check.py
                --binary $<TARGET_FILE:wf_game> --check soa --frames 120
                --level ${WF_TEST_LEVEL} --level ${WF_TEST_SNOW_LEVEL}
            WORKING_DIRECTORY ${WF_TEST_RUN_DIR})
        # Which back-face form RenderStatic runs: exact by default, fast only
        # when asked (the per-path frame-profile counters).
        add_test(NAME static_cull_path
            COMMAND ${Python3_EXECUTABLE} ${CMAKE_SOURCE_DIR}/tests/static_cull_path.py
                --binary $<TARGET_FILE:wf_game> --level ${WF_TEST_LEVEL}
            WORKING_DIRECTORY ${WF_TEST_RUN_DIR})
    endif()

    add_test(NAME wf_host_gl_e2e_cycle1
        COMMAND $<TARGET_FILE:wf_host_gl_e2e_test> --frames=30 --cycles=1 --level=${WF_TEST_LEVEL}
        WORKING_DIRECTORY ${WF_TEST_RUN_DIR})
    add_test(NAME wf_host_gl_e2e_cycle2
        COMMAND $<TARGET_FILE:wf_host_gl_e2e_test> --frames=30 --cycles=2 --level=${WF_TEST_LEVEL}
        WORKING_DIRECTORY ${WF_TEST_RUN_DIR})
    add_test(NAME frame_rate_host_no_swap
        COMMAND $<TARGET_FILE:wf_host_gl_e2e_test> --frames=60 --cycles=2 --level=${WF_TEST_LEVEL}
            --frame-rate-checks --frame-step-no-swap
        WORKING_DIRECTORY ${WF_TEST_RUN_DIR})
    set_tests_properties(frame_rate_host_no_swap PROPERTIES LABELS "gl" ENVIRONMENT "DISPLAY=:0")
    add_test(NAME wf_host_gl_e2e_snow_cycle1
        COMMAND $<TARGET_FILE:wf_host_gl_e2e_test> --frames=30 --cycles=1 --level=${WF_TEST_SNOW_LEVEL}
        WORKING_DIRECTORY ${WF_TEST_RUN_DIR})
    add_test(NAME wf_host_gl_e2e_snow_cycle2
        COMMAND $<TARGET_FILE:wf_host_gl_e2e_test> --frames=30 --cycles=2 --level=${WF_TEST_SNOW_LEVEL}
        WORKING_DIRECTORY ${WF_TEST_RUN_DIR})
    set_tests_properties(wf_host_gl_e2e_cycle1 wf_host_gl_e2e_cycle2
                         wf_host_gl_e2e_snow_cycle1 wf_host_gl_e2e_snow_cycle2
        PROPERTIES LABELS "gl" ENVIRONMENT "DISPLAY=:0")

    # ─── wfmut mutation-API tests ─────────────────────────────────────────────
    # The default CMake build has WF_DEBUG_BRIDGE=ON, so wf_game carries the
    # --wfmut-smoke flag (wfmut sits at the bridge∪editor union). Both tests
    # need a GL context (they load a level) → labelled "gl", DISPLAY=:0, so
    # headless CI excludes them via `ctest -LE gl`. See
    # docs/plans/2026-05-19-engine-mutation-api.md.
    set(WF_TEST_SMB_LEVEL
        ${CMAKE_SOURCE_DIR}/wflevels/smb_w1_1-standalone.iff)

    add_test(NAME wfmut_smoke
        COMMAND $<TARGET_FILE:wf_game> -L${WF_TEST_SMB_LEVEL} --wfmut-smoke
        WORKING_DIRECTORY ${WF_TEST_RUN_DIR})

    # Live TCP-bridge regression. The Python harness launches its own wf_game
    # subprocess (it points at engine/wf_game), so it depends on the binary
    # being built first; it picks a private port (7798).
    add_test(NAME wfmut_bridge
        COMMAND python3 ${CMAKE_SOURCE_DIR}/tests/verify_wfmut_bridge.py
        WORKING_DIRECTORY ${CMAKE_SOURCE_DIR})

    # X5 cross-thread guard death-test: drives wfmut from a non-game thread;
    # the guard's AssertMsg must fire and abort. The process dies via SIGABRT,
    # which CTest's PASS_REGULAR_EXPRESSION does NOT override (it reports
    # "Subprocess aborted"). So wrap in a shell that greps the guard message
    # out of the (captured) output and exits 0 on match — the grep is the
    # test command, so the upstream abort doesn't fail it.
    # The guard is an assertion, so there is nothing to catch in a no-assert (Release) engine.
    set(_wf_gl_wfmut_tests wfmut_smoke wfmut_bridge)
    if(WF_DEBUG_DEFINES)
        add_test(NAME wfmut_thread_guard
            COMMAND sh -c "$<TARGET_FILE:wf_game> -L${WF_TEST_SMB_LEVEL} --wfmut-thread-test 2>&1 | grep -q 'must be called on the game thread'"
            WORKING_DIRECTORY ${WF_TEST_RUN_DIR})
        list(APPEND _wf_gl_wfmut_tests wfmut_thread_guard)
    endif()

    set_tests_properties(${_wf_gl_wfmut_tests}
        PROPERTIES LABELS "gl" ENVIRONMENT "DISPLAY=:0")
endif()

# Optional per-level loading artwork: levels.manifest plus <level-id>.png files.
# Kept outside cd.iff so it is available before the engine reads the level.
if(APPLE)
    set(WF_LOADING_ASSETS_DIR "" CACHE PATH "Directory containing levels.manifest and per-level loading PNGs")
    if(WF_LOADING_ASSETS_DIR)
        include(cmake/loading-assets.cmake)
        wf_add_loading_assets(wf_game "${WF_LOADING_ASSETS_DIR}")
    endif()
endif()

# ─── iOS .app bundle resources ────────────────────────────────────────────────
if(IOS)
    set(IOS_DIR ${CMAKE_SOURCE_DIR}/ios)
    if(NOT CMAKE_OSX_DEPLOYMENT_TARGET)
        set(CMAKE_OSX_DEPLOYMENT_TARGET "13.0")
    endif()
    set_target_properties(wf_game PROPERTIES
        BUNDLE                                         TRUE
        MACOSX_BUNDLE_INFO_PLIST                       ${IOS_DIR}/Info.plist
        MACOSX_BUNDLE_GUI_IDENTIFIER                   org.worldfoundry.wf-game
        MACOSX_BUNDLE_BUNDLE_NAME                      wf_game
        XCODE_ATTRIBUTE_PRODUCT_BUNDLE_IDENTIFIER      org.worldfoundry.wf-game
        XCODE_ATTRIBUTE_IPHONEOS_DEPLOYMENT_TARGET     "${CMAKE_OSX_DEPLOYMENT_TARGET}"
        XCODE_ATTRIBUTE_TARGETED_DEVICE_FAMILY         "1,2"
        # No signing in Phase 1 — Simulator only, no provisioning needed.
        XCODE_ATTRIBUTE_CODE_SIGN_IDENTITY             ""
        XCODE_ATTRIBUTE_CODE_SIGNING_REQUIRED          "NO"
        XCODE_ATTRIBUTE_CODE_SIGNING_ALLOWED           "NO"
    )
    # Launch storyboard needs to be a bundle resource. Any assets (cd.iff,
    # level0.mid, sf2) that exist at configure time get bundled alongside.
    set(IOS_RESOURCES ${IOS_DIR}/LaunchScreen.storyboard)
    foreach(asset cd.iff level0.mid florestan-subset.sf2)
        set(path ${CMAKE_SOURCE_DIR}/wfsource/source/game/${asset})
        if(EXISTS ${path})
            list(APPEND IOS_RESOURCES ${path})
        endif()
    endforeach()
    target_sources(wf_game PRIVATE ${IOS_RESOURCES})
    set_source_files_properties(${IOS_RESOURCES} PROPERTIES
        MACOSX_PACKAGE_LOCATION Resources)
endif()

# ─── macOS .app bundle resources ─────────────────────────────────────────────
if(APPLE AND NOT IOS)
    set(MACOS_DIR ${CMAKE_SOURCE_DIR}/macos)
    set_target_properties(wf_game PROPERTIES
        BUNDLE                       TRUE
        MACOSX_BUNDLE_INFO_PLIST     ${MACOS_DIR}/Info.plist
        MACOSX_BUNDLE_GUI_IDENTIFIER org.worldfoundry.wf-game-macos
        MACOSX_BUNDLE_BUNDLE_NAME    WorldFoundry
        # Deployment target — matches LSMinimumSystemVersion in Info.plist.
        CMAKE_OSX_DEPLOYMENT_TARGET  "12.0"
    )
    # Standalone -L runs still load the UI atlas through NSBundle even
    # when the checkout has no packed cd.iff.
    set(MACOS_RESOURCES ${CMAKE_SOURCE_DIR}/wfsource/source/game/ui-font.wfga)
    foreach(asset cd.iff level0.mid florestan-subset.sf2)
        set(path ${CMAKE_SOURCE_DIR}/wfsource/source/game/${asset})
        if(EXISTS ${path})
            list(APPEND MACOS_RESOURCES ${path})
        endif()
    endforeach()
    if(MACOS_RESOURCES)
        target_sources(wf_game PRIVATE ${MACOS_RESOURCES})
        set_source_files_properties(${MACOS_RESOURCES} PROPERTIES
            MACOSX_PACKAGE_LOCATION Resources)
    endif()
endif()

# ─── Neural-forth unit test binary ───────────────────────────────────────────
# Standalone executable that links against zforth + the neural-forth C files.
# Provides its own zf_host_* callbacks; does not depend on wf_game.
# Excluded from the game build (neural_forth_test.cc is not in WF_SOURCES).
if(WF_NEURAL_FORTH AND NOT ANDROID AND NOT IOS AND NOT APPLE AND NOT EMSCRIPTEN)
    add_executable(nf_test
        ${NF_DIR}/neural_forth_test.cc
        ${NF_DIR}/dictionary.c
        ${NF_DIR}/tensor.c
        ${NF_DIR}/autograd.c
        ${NF_DIR}/fuzzy.c
        ${NF_DIR}/nn.c
        ${NF_DIR}/slot.c)
    target_include_directories(nf_test PRIVATE
        ${NF_DIR}
        ${ZFORTH_DIR}/src/zforth
        ${STUB_SRC}
        ${ENG_INC})
    target_compile_options(nf_test PRIVATE -Wall -Wextra -O2)
    target_compile_definitions(nf_test PRIVATE WF_NEURAL_FORTH WF_FORTH_ENGINE_ZFORTH)
    target_link_libraries(nf_test PRIVATE zforth)
    add_test(NAME neural_forth_unit COMMAND nf_test)
endif()

# ─── Output location: engine/wf_game ──────────────────────────────────────────
if(NOT ANDROID AND NOT EMSCRIPTEN)
    # Emscripten keeps its .html/.js/.wasm/.data set in build-web/ — engine/ is
    # for native binaries.
    set_target_properties(wf_game PROPERTIES
        RUNTIME_OUTPUT_DIRECTORY ${CMAKE_SOURCE_DIR}/engine)
    # An editor/dev-stack engine (`task build-editor`) is engine/wf_game-dev, so it
    # never overwrites the lean engine/wf_game (as engine/build_game.sh did).
    if(WF_ENABLE_EDITOR AND NOT (APPLE OR IOS))
        set_target_properties(wf_game PROPERTIES OUTPUT_NAME wf_game-dev)
    endif()
endif()

# ─── CRDT support library (under WF_ENABLE_EDITOR umbrella) ──────────────────
# Yrs/y-crdt binding for the collaborative level editor. Default OFF via the
# WF_ENABLE_EDITOR master switch — when OFF, Corrosion / Cargo / rustc never
# enter the build graph, so the shipped game binaries (wf_game / Android /
# iOS / Codemagic CI) stay Rust-free and their build configurations are
# bit-identical to a no-editor build.
#
# When ON, builds libwfcrdt.a (thin C wrapper over libyrs.a from
# wftools/y-crdt's yffi crate). The editor — not the engine — will link this
# library. libwfcrdt.a must NEVER be linked into libwfengine.a; the editor
# owns the Y.Doc and the engine exposes a plain C++ mutation API (wfmut::).
if(WF_ENABLE_EDITOR)
    add_subdirectory(cmake/Corrosion)
    add_subdirectory(engine/crdt)
endif()

# ─── Editor application (wf-edit) ─────────────────────────────────────────────
# The collaborative level editor: a Dear ImGui app that (from M2) embeds the
# engine viewport via the host-GL-context handshake, and (M4) reads a level
# into a wfcrdt::Doc to drive the outliner. Linux/X11 only; gated on
# WF_ENABLE_EDITOR. See docs/plans/2026-05-20-editor-app-shell.md.
# Windowing: GLFW owns the X11/GLX window + context (its X11 backend needs the
# libxrandr/xinerama/xcursor/xi -dev packages — declared in the
# worldfoundry-editor-dev metapackage). M2 extracts GLFW's native X11/GLX
# handles and registers them via SetHostGLContext so the engine renders into
# this context.
if(WF_ENABLE_EDITOR AND NOT ANDROID AND NOT IOS AND NOT EMSCRIPTEN)
    # Opus + VP8 for in-editor voice/video chat.
    find_package(PkgConfig REQUIRED)
    pkg_check_modules(OPUS REQUIRED opus)
    pkg_check_modules(VPX  REQUIRED vpx)

    # OpenSSL for wss:// relay TLS (ws_client wss:// support).
    find_package(OpenSSL REQUIRED)

    # libdatachannel — WebRTC (ICE + DTLS-SRTP + RTP tracks) for Phase 2 voice/video.
    # Fetched from source; build artifacts kept out of the repo per [[feedback_no_giant_vendor]].
    include(FetchContent)
    FetchContent_Declare(
        libdatachannel
        GIT_REPOSITORY https://github.com/paullouisageneau/libdatachannel.git
        GIT_TAG        v0.21.2
        GIT_SUBMODULES "deps/libjuice" "deps/libsrtp" "deps/usrsctp" "deps/plog" "deps/json"
        GIT_SHALLOW    TRUE
    )
    set(NO_EXAMPLES   ON  CACHE BOOL "" FORCE)
    set(NO_TESTS      ON  CACHE BOOL "" FORCE)
    set(NO_WEBSOCKET  ON  CACHE BOOL "" FORCE)
    FetchContent_MakeAvailable(libdatachannel)

    # GLFW — editor-owned X11/GLX window + context (lean build, X11 only).
    set(GLFW_BUILD_DOCS     OFF CACHE BOOL "" FORCE)
    set(GLFW_BUILD_TESTS    OFF CACHE BOOL "" FORCE)
    set(GLFW_BUILD_EXAMPLES OFF CACHE BOOL "" FORCE)
    set(GLFW_BUILD_WAYLAND  OFF CACHE BOOL "" FORCE)
    add_subdirectory(third_party/glfw)

    set(IMGUI_DIR ${CMAKE_SOURCE_DIR}/third_party/imgui)
    set(IMGUIZMO_DIR ${CMAKE_SOURCE_DIR}/third_party/imguizmo)  # 3D translate/rotate gizmo
    set(IMGUI_MARKDOWN_DIR ${CMAKE_SOURCE_DIR}/third_party/imgui_markdown)  # header-only chat markdown
    add_executable(wf_edit
        engine/wf_edit/main.cc
        engine/wf_edit/level_doc.cc            # M4: levtree -> wfcrdt::Doc
        engine/wf_edit/property_panel.cc       # Phase 2: OAD-driven Properties panel
        engine/wf_edit/oad_reader.cc           # Phase 2: clean OadEntry adapter
        engine/wf_edit/engine_bridge.cc        # Option C: CRDT -> engine (wfmut) bridge
        engine/wf_edit/gizmo.cc                # viewport translate/rotate gizmo (ImGuizmo)
        engine/wf_edit/level_save.cc           # save round-trip: Doc -> .lev
        engine/wf_edit/collab_session.cc       # UDP multicast peer discovery
        engine/wf_edit/voice_track.cc          # Opus voice chat
        engine/wf_edit/video_track.cc          # VP8 video chat + V4L2 capture
        engine/wf_edit/collab_panel.cc         # Collaborators ImGui panel
        engine/wf_edit/ws_client.cc           # WebSocket transport client (co-edit relay)
        engine/wf_edit/webrtc_session.cc      # WebRTC PeerConnection per peer (Phase 2)
        wftools/oaddump/oad.cc                 # shared OAD reader (editor-gated only)
        ${IMGUI_DIR}/imgui.cpp
        ${IMGUI_DIR}/imgui_draw.cpp
        ${IMGUI_DIR}/imgui_tables.cpp
        ${IMGUI_DIR}/imgui_widgets.cpp
        ${IMGUI_DIR}/misc/cpp/imgui_stdlib.cpp   # InputText(std::string&) — editable widgets
        ${IMGUI_DIR}/backends/imgui_impl_glfw.cpp
        ${IMGUI_DIR}/backends/imgui_impl_opengl3.cpp
        ${IMGUIZMO_DIR}/ImGuizmo.cpp             # 3D manipulation gizmo
    )
    add_dependencies(wf_edit gen_oas_headers)
    # engine_bridge.cc #includes name_to_path_generated.inc — explicit dep so a
    # schema change recompiles it even without a clean build.
    set_source_files_properties(${CMAKE_SOURCE_DIR}/engine/wf_edit/engine_bridge.cc
        PROPERTIES OBJECT_DEPENDS ${NAMEPATH_OUT})
    set_target_properties(wf_edit PROPERTIES OUTPUT_NAME "wf-edit")
    target_include_directories(wf_edit PRIVATE
        ${IMGUI_DIR} ${IMGUI_DIR}/backends
        ${IMGUIZMO_DIR}                              # ImGuizmo.h
        ${IMGUI_MARKDOWN_DIR}                        # imgui_markdown.h (chat rendering)
        ${CMAKE_SOURCE_DIR}/engine/crdt              # wfcrdt.hpp (read-only Y.Doc)
        ${CMAKE_SOURCE_DIR}/engine/mutation          # wfmut.hpp (M3 CRDT->engine bridge)
        ${CMAKE_SOURCE_DIR}/third_party/json         # <nlohmann/json.hpp>
        ${CMAKE_SOURCE_DIR}/wftools/oaddump          # oad.hp (Phase 2 OAD reader)
        ${CMAKE_SOURCE_DIR}/engine/vendor/miniaudio-0.11.25  # <miniaudio/miniaudio.h>
        ${OPUS_INCLUDE_DIRS}
        ${VPX_INCLUDE_DIRS}
        ${libdatachannel_SOURCE_DIR}/include         # <rtc/rtc.hpp>
    )
    # main.cc compiles against engine headers, so the target needs the engine's
    # flags (mirrors wf_host_gl_e2e_test). Harmless for the ImGui TUs alongside.
    target_compile_options(wf_edit PRIVATE
        -fpermissive -w -fno-rtti
        "-D__GAME__=\"wf-edit\""
        "-DERR_DEBUG(x)="
        "$<$<OR:$<CONFIG:Debug>,$<CONFIG:RelWithDebInfo>>:-O0;-g>"
        "$<$<AND:$<CONFIG:Release>,$<CXX_COMPILER_ID:Clang>>:-O3;-flto=thin>"
    )
    # Link the engine (host-GL embed via SetHostGLContext + StepFrame) and
    # wfcrdt (M4 read-only Y.Doc; pulls in libyrs.a from the editor build).
    target_link_libraries(wf_edit PRIVATE wfengine wfcrdt glfw GL
        ${OPUS_LIBRARIES} ${VPX_LIBRARIES}
        OpenSSL::SSL OpenSSL::Crypto
        datachannel-static
        pthread)

    # Relay connect retry policy — pure, header-only (connect_retry.h), no GL /
    # no sockets, so it's a fast standalone unit test. Fault-injects a scripted
    # connector + fake clock to pin fail-fast (NXDOMAIN/4xx → 1 attempt), budget,
    # backoff, and abort. The regression guard from the 2026-06-01 critique (⑦).
    add_executable(connect_retry_test engine/wf_edit/connect_retry_test.cc)
    target_include_directories(connect_retry_test PRIVATE ${CMAKE_SOURCE_DIR}/engine/wf_edit)
    add_test(NAME wf_edit_connect_retry COMMAND connect_retry_test)

    # Close-button regression (2026-06-01 critique ③): point the editor at a dead
    # relay port so it enters the retry/connect modal, then WF_EDIT_ABORT_CONNECT_AFTER
    # simulates a window-close a few frames in — the editor must bail and print
    # "connect cancelled by user" promptly rather than spinning out the 15 s budget.
    # GL + DISPLAY (opens the connect modal window).
    add_test(NAME wf_edit_connect_abort
        COMMAND sh -c "WF_EDIT_ABORT_CONNECT_AFTER=5 $<TARGET_FILE:wf_edit> --relay=ws://127.0.0.1:9 --room=abort-test --leveltree=${CMAKE_SOURCE_DIR}/wflevels/snowgoons-blender/snowgoons-blender.lev --frames 100000 2>&1 | tee /dev/stderr | grep -q 'connect cancelled by user'"
        WORKING_DIRECTORY ${WF_TEST_RUN_DIR})
    set_tests_properties(wf_edit_connect_abort
        PROPERTIES LABELS "gl" ENVIRONMENT "DISPLAY=:0")

    # SpawnActor runtime-path confirmation: loads snowgoons, finds the first
    # valid template, spawns it, checks the result. Confirms the Jolt
    # position-sync fix (commit 0adf1d4) works end-to-end. Needs GL + DISPLAY.
    add_test(NAME wf_edit_spawn_confirm
        COMMAND sh -c "WF_EDIT_SPAWN_CONFIRM_TEST=1 $<TARGET_FILE:wf_edit> --frames 5 --level=${WF_TEST_SNOW_LEVEL} 2>&1 | tee /dev/stderr | grep -q '\\[spawn-test\\] PASS'"
        WORKING_DIRECTORY ${WF_TEST_RUN_DIR})
    set_tests_properties(wf_edit_spawn_confirm
        PROPERTIES LABELS "gl" ENVIRONMENT "DISPLAY=:0")

    # Native undo/redo logic — CPU-only (exits before GL), so no DISPLAY needed.
    # Drives a field edit + dup + del through the UndoManager and asserts the Doc
    # state returns to each checkpoint on undo/redo. Runs from the repo root so
    # FindLevtree() resolves the levtree binary's relative path.
    add_test(NAME wf_edit_undo
        COMMAND sh -c "WF_EDIT_UNDO_TEST='field:Mass|DATA|2.5;undo;redo;dup:0;undo;del:1;undo' $<TARGET_FILE:wf_edit> --select=0 --leveltree=${CMAKE_SOURCE_DIR}/wflevels/snowgoons-blender/snowgoons-blender.lev 2>&1 | tee /dev/stderr | grep -q '\\[undo\\] all PASS'"
        WORKING_DIRECTORY ${CMAKE_SOURCE_DIR})

    # Add-actor logic — CPU-only (exits before GL), no DISPLAY needed. Inserts a
    # brand-new statplat from OAD defaults and asserts actor count +1, Class Name
    # correct, and field count > 4 (OAD defaults populated). Runs from repo root.
    add_test(NAME wf_edit_add
        COMMAND sh -c "WF_EDIT_ADD_TEST=statplat $<TARGET_FILE:wf_edit> --leveltree=${CMAKE_SOURCE_DIR}/wflevels/snowgoons-blender/snowgoons-blender.lev 2>&1 | tee /dev/stderr | grep -q '\\[add\\].*PASS'"
        WORKING_DIRECTORY ${CMAKE_SOURCE_DIR})

    # ICE/TURN config + WebRTC connectivity (Phase 3). CPU/network-only — returns
    # before GL, no DISPLAY. Asserts ResolveIceConfig env precedence + a loopback
    # P2P connect. The force-relay-through-TURN leg runs only when WF_COLLAB_TURN
    # is set (a coturn box); see `task turn-test-relay`.
    add_test(NAME wf_edit_turn
        COMMAND sh -c "WF_EDIT_TURN_TEST=1 $<TARGET_FILE:wf_edit> 2>&1 | tee /dev/stderr | grep -q '\\[turn\\] all PASS'"
        WORKING_DIRECTORY ${CMAKE_SOURCE_DIR})

    # Headless 3-peer WebRTC mesh self-test (Phase 3 of the multi-peer plan).
    # Runs the wf_edit binary before GL, no DISPLAY: three in-process WebrtcSessions
    # shuttle each other's signalling and must all reach ConnectedPeerCount()==2 (a
    # complete mesh). The headless complement to tests/screenshot_three_peer_b2.sh.
    add_test(NAME wf_edit_mesh
        COMMAND sh -c "WF_EDIT_MESH_TEST=1 $<TARGET_FILE:wf_edit> 2>&1 | tee /dev/stderr | grep -q '\\[mesh\\] all PASS'"
        WORKING_DIRECTORY ${CMAKE_SOURCE_DIR})

    # Native VideoChat decoder-creation race (regression guard): a remote VP8
    # keyframe that arrives before the presence-driven SyncPeers registers the
    # peer must be decoded by the lazy-create path (EnsurePeer) rather than
    # dropped — else the decoder stays waiting_for_keyframe and the remote video
    # is blank. CPU-only (encodes one real keyframe via libvpx, exits before GL).
    add_test(NAME wf_edit_video_race
        COMMAND sh -c "WF_EDIT_VIDEO_RACE_TEST=1 $<TARGET_FILE:wf_edit> 2>&1 | tee /dev/stderr | grep -q '\\[video-race\\] all PASS'"
        WORKING_DIRECTORY ${CMAKE_SOURCE_DIR})

    # RTCP PLI (regression guard): PLI wire format + discrimination, the honor-side
    # force-keyframe decision, and the request-side trigger/throttle/activity gate.
    # CPU-only (encodes a real keyframe via libvpx, exits before GL).
    add_test(NAME wf_edit_pli
        COMMAND sh -c "WF_EDIT_PLI_TEST=1 $<TARGET_FILE:wf_edit> 2>&1 | tee /dev/stderr | grep -q '\\[pli\\] all PASS'"
        WORKING_DIRECTORY ${CMAKE_SOURCE_DIR})

    # Shared terminate handler (regression guard): the std::set_terminate installed
    # from wfengine (Sys_InstallTerminateHandler, pigsys/fatal.cc) must turn a bare
    # "terminate called without an active exception" into a self-diagnosing dump.
    # Triggers std::terminate() with no active exception; the process aborts, so
    # grep -q on the de-noising cause line is the pass gate.
    add_test(NAME wf_edit_terminate
        COMMAND sh -c "WF_EDIT_TERMINATE_TEST=1 $<TARGET_FILE:wf_edit> 2>&1 | grep -q 'no active exception'"
        WORKING_DIRECTORY ${CMAKE_SOURCE_DIR})

    # wf-relay: standalone relay server binary (co-edit Phase 1).
    # Built via Cargo; not linked into wf_edit (avoids duplicate Rust runtime symbols).
    add_custom_target(wf_relay
        COMMAND cargo build --release --bin wf-relay
                --manifest-path ${CMAKE_SOURCE_DIR}/wftools/wf_collab/Cargo.toml
        COMMENT "Building wf-relay (co-edit relay server)"
        WORKING_DIRECTORY ${CMAKE_SOURCE_DIR})
endif()

# ─── Browser/WASM editor (wf_edit_web) ───────────────────────────────────────
# The Dear ImGui editor compiled to Emscripten/WebGL2. Reuses the portable
# editor sources; the native-only media/discovery stack (collab_session /
# voice_track / video_track / webrtc_session and the native ws_client) is
# replaced by no-op stubs (collab_stub_web.cc) + a browser WebSocket backend
# (ws_client_emscripten.cc). GLFW is Emscripten's built-in port (-sUSE_GLFW=3),
# so imgui_impl_glfw + imgui_impl_opengl3 work unchanged; the engine adopts the
# editor's single WebGL2 canvas context. v1 = co-edit + presence + chat;
# voice/video deferred. See docs/plans/2026-06-12-wf-edit-in-the-browser.md.
if(WF_ENABLE_WEB_EDITOR AND EMSCRIPTEN)
    set(IMGUI_DIR ${CMAKE_SOURCE_DIR}/third_party/imgui)
    set(IMGUIZMO_DIR ${CMAKE_SOURCE_DIR}/third_party/imguizmo)
    set(IMGUI_MARKDOWN_DIR ${CMAKE_SOURCE_DIR}/third_party/imgui_markdown)
    add_executable(wf_edit_web
        engine/wf_edit/main.cc
        engine/wf_edit/level_doc.cc
        engine/wf_edit/property_panel.cc
        engine/wf_edit/oad_reader.cc
        engine/wf_edit/engine_bridge.cc
        engine/wf_edit/gizmo.cc
        engine/wf_edit/level_save.cc
        engine/wf_edit/collab_panel.cc
        engine/wf_edit/collab_stub_web.cc       # relay-only peer discovery (web)
        engine/wf_edit/webrtc_web.cc            # browser-WebRTC A/V (RTCPeerConnection)
        engine/wf_edit/ws_client_emscripten.cc  # browser WebSocket relay backend
        wftools/oaddump/oad.cc
        ${IMGUI_DIR}/imgui.cpp
        ${IMGUI_DIR}/imgui_draw.cpp
        ${IMGUI_DIR}/imgui_tables.cpp
        ${IMGUI_DIR}/imgui_widgets.cpp
        ${IMGUI_DIR}/misc/cpp/imgui_stdlib.cpp
        ${IMGUI_DIR}/backends/imgui_impl_glfw.cpp
        ${IMGUI_DIR}/backends/imgui_impl_opengl3.cpp
        ${IMGUIZMO_DIR}/ImGuizmo.cpp
    )
    add_dependencies(wf_edit_web gen_oas_headers)

    # Web Doc-population: wasm has no popen, so the editor can't shell out to
    # `levtree parse <lev>` at runtime. Pre-parse the .lev with the NATIVE levtree
    # at build time and preload the JSON beside the .lev (<lev>.json) into MEMFS;
    # the web RunLevtreeParse reads that file instead (engine/wf_edit/level_doc.cc).
    set(_WF_WEB_LEV  ${CMAKE_SOURCE_DIR}/wflevels/snowgoons-blender/snowgoons-blender.lev)
    set(_WF_WEB_JSON ${CMAKE_CURRENT_BINARY_DIR}/snowgoons-blender.lev.json)
    # Where Cargo puts both levtree builds. The container build moves it into its
    # own /build (scripts/build-web-edit-container.sh), so a levtree built on the
    # host, against another glibc, is never picked up.
    set(WF_LEVTREE_TARGET_DIR "${CMAKE_SOURCE_DIR}/wftools/levtree-rs/target"
        CACHE PATH "Cargo target directory for levtree (web editor build)")
    set(_WF_LEVTREE  ${WF_LEVTREE_TARGET_DIR}/release/levtree)
    # Run at configure time (execute_process OUTPUT_FILE captures stdout cleanly —
    # add_custom_command can't redirect). The .lev is a static demo asset, so a
    # configure-time parse is fine; reconfigure if it changes.
    if(EXISTS ${_WF_LEVTREE})
        execute_process(COMMAND ${_WF_LEVTREE} parse ${_WF_WEB_LEV}
                        OUTPUT_FILE ${_WF_WEB_JSON} RESULT_VARIABLE _wf_lt_rc)
        if(NOT _wf_lt_rc EQUAL 0)
            message(WARNING "levtree parse failed (rc=${_wf_lt_rc}) — web Outliner will be empty")
        endif()
    else()
        message(WARNING "native levtree not built (${_WF_LEVTREE}) — web Outliner will be empty; "
                        "run: cargo build --release --manifest-path wftools/levtree-rs/Cargo.toml")
    endif()

    set_source_files_properties(${CMAKE_SOURCE_DIR}/engine/wf_edit/engine_bridge.cc
        PROPERTIES OBJECT_DEPENDS ${NAMEPATH_OUT})
    set_target_properties(wf_edit_web PROPERTIES OUTPUT_NAME "wf-edit" SUFFIX ".html")
    target_include_directories(wf_edit_web PRIVATE
        ${IMGUI_DIR} ${IMGUI_DIR}/backends
        ${IMGUIZMO_DIR}
        ${IMGUI_MARKDOWN_DIR}
        ${CMAKE_SOURCE_DIR}/engine/crdt
        ${CMAKE_SOURCE_DIR}/engine/mutation
        ${CMAKE_SOURCE_DIR}/third_party/json
        ${CMAKE_SOURCE_DIR}/wftools/oaddump
        ${CMAKE_SOURCE_DIR}/engine/vendor/miniaudio-0.11.25
    )
    # nlohmann/json (presence/chat parse in main.cc) uses try/catch, so the
    # editor TUs need exceptions even though the engine lib is -fno-exceptions.
    target_compile_options(wf_edit_web PRIVATE
        -fpermissive -w -fno-rtti -fexceptions
        -Wno-register   # engine headers (color.hpi) use 'register'; emcc/clang
                        # treats it as a hard C++17 error that -w doesn't downgrade
                        # (mirrors wf_game's web target).
        "-D__GAME__=\"wf-edit\""
        "-DERR_DEBUG(x)="
        "$<$<CONFIG:Release>:-O3>"
    )
    # One-click .lev Export (web): wasm has no popen, so we can't shell out to
    # `levtree print`. Instead link the levtree crate's C ABI (levtree_print_json,
    # crate-type staticlib) as a wasm static lib and convert JSON→.lev in-process.
    # Built via cargo (not Corrosion — the crate's lib and bin share the name
    # "levtree", which would collide as two CMake targets). The build inherits the
    # emcmake env (emsdk on PATH) and the image's Rust (task build-web-edit).
    set(_WF_LEVTREE_WASM_A
        ${WF_LEVTREE_TARGET_DIR}/wasm32-unknown-emscripten/release/liblevtree.a)
    add_custom_command(
        OUTPUT ${_WF_LEVTREE_WASM_A}
        COMMAND cargo build --lib --release --target wasm32-unknown-emscripten
                --manifest-path ${CMAKE_SOURCE_DIR}/wftools/levtree-rs/Cargo.toml
                --target-dir ${WF_LEVTREE_TARGET_DIR}
        COMMENT "Building levtree wasm staticlib (one-click .lev export)"
        VERBATIM)
    add_custom_target(levtree_wasm_build DEPENDS ${_WF_LEVTREE_WASM_A})
    add_library(levtree_wasm STATIC IMPORTED GLOBAL)
    set_target_properties(levtree_wasm PROPERTIES IMPORTED_LOCATION ${_WF_LEVTREE_WASM_A})
    add_dependencies(wf_edit_web levtree_wasm_build)

    target_link_libraries(wf_edit_web PRIVATE wfengine wfcrdt levtree_wasm)
    target_link_options(wf_edit_web PRIVATE
        -sUSE_GLFW=3
        -sMIN_WEBGL_VERSION=2
        -sMAX_WEBGL_VERSION=2
        -sALLOW_MEMORY_GROWTH=1
        -sEXIT_RUNTIME=0
        # ImGui's recursive draw + the engine StepFrame run on one stack; the 64 KB
        # emscripten default overflows on the first editor frame. 8 MB ~ a desktop stack.
        -sSTACK_SIZE=8388608
        -fexceptions
        # stringToNewUTF8/UTF8ToString are used by webrtc_web.cc's EM_JS bridge
        # (DrainSignaling polls a JSON string out of JS; args arrive as char*).
        -sEXPORTED_RUNTIME_METHODS=callMain,requestFullscreen,stringToNewUTF8,UTF8ToString
        -lwebsocket.js          # emscripten/websocket.h (relay transport, Phase 2)
        -lidbfs.js              # persistence (save/identity)
        "$<$<CONFIG:Release>:-O3>"
        "SHELL:--shell-file ${CMAKE_SOURCE_DIR}/web/shell-edit.html"
        # Preloaded level into MEMFS: the .lev tree drives the CRDT Doc/Outliner
        # (LoadLevelTreeIntoDoc), the standalone .iff is the engine viewport (-L).
        # Both are the snowgoons demo (Doc + viewport are the same level).
        "SHELL:--preload-file ${CMAKE_SOURCE_DIR}/wflevels/snowgoons-blender@/level"
        "SHELL:--preload-file ${CMAKE_SOURCE_DIR}/wflevels/snowgoons-standalone.iff@/snowgoons-standalone.iff"
        "SHELL:--preload-file ${CMAKE_SOURCE_DIR}/wfsource/source/game/ui-font.wfga@/ui-font.wfga"
        # Pre-parsed .lev → JSON (built above) for web Doc-population (no popen on wasm).
        "SHELL:--preload-file ${_WF_WEB_JSON}@/level/snowgoons-blender.lev.json"
    )
endif()
