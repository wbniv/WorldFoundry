"""The release gate catches what it is there to catch, and every release build runs it.

Plan: docs/plans/2026-12-29-release-gate.md. Six defects reached release builds unseen (Rust
symbols exported from the Android libraries, a web engine that only built on one host, a
self-test linked into the shipped engine, a release build that printed every frame, build paths
in the binary, Metal shader source in the GL build). scripts/release-gate.py holds one check per
defect. For each check this file plants the defect in a small made-up artifact and asserts the
check fails, then asserts it passes without it; and it pins the fixes and the wiring in the
sources, so that removing one fails here before any build.

No test here skips: the one check that existed before (tests/test_android_size_trim.py, on a built
library) skipped when nothing was built, and the defect it guarded was live for weeks.

    python3 -m pytest tests/test_release_gate.py -v
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import re
import struct
import subprocess
import sys
import zipfile
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parent.parent
SRC = REPO / "wfsource" / "source"
GATE = REPO / "scripts" / "release-gate.py"

sys.path.insert(0, str(REPO / "scripts"))
import android_exports  # noqa: E402

_spec = importlib.util.spec_from_file_location("release_gate", GATE)
gate = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(gate)

CLEAN = b"\0".join([gate.NO_SELF_TESTS_MARKER, b"wfsource/source/memory/mempool.cc", b"#define WC2 vec2"]) + b"\0"


def make_elf(symbols: list[str], bits: int = 64) -> bytes:
    """A minimal ELF shared object whose .dynsym defines exactly these symbols."""
    strtab = b"\0"
    offsets = []
    for name in symbols:
        offsets.append(len(strtab))
        strtab += name.encode() + b"\0"
    if bits == 64:
        symtab = struct.pack("<IBBHQQ", 0, 0, 0, 0, 0, 0)
        symtab += b"".join(struct.pack("<IBBHQQ", off, 0x12, 0, 1, 0x1000, 4) for off in offsets)
        header_size, section_size, entsize = 64, 64, 24
    else:
        symtab = struct.pack("<IIIBBH", 0, 0, 0, 0, 0, 0)
        symtab += b"".join(struct.pack("<IIIBBH", off, 0x1000, 4, 0x12, 0, 1) for off in offsets)
        header_size, section_size, entsize = 52, 40, 16
    sym_off = header_size
    str_off = sym_off + len(symtab)
    shoff = str_off + len(strtab)
    if bits == 64:
        header = b"\x7fELF" + bytes([2, 1, 1, 0]) + b"\0" * 8
        header += struct.pack("<HHIQQQIHHHHHH", 3, 183, 1, 0, 0, shoff, 0, header_size, 0, 0, section_size, 3, 0)
        sections = struct.pack("<IIQQQQIIQQ", 0, 0, 0, 0, 0, 0, 0, 0, 0, 0)
        sections += struct.pack("<IIQQQQIIQQ", 0, 11, 2, 0, sym_off, len(symtab), 2, 1, 8, entsize)
        sections += struct.pack("<IIQQQQIIQQ", 0, 3, 2, 0, str_off, len(strtab), 0, 0, 1, 0)
    else:
        header = b"\x7fELF" + bytes([1, 1, 1, 0]) + b"\0" * 8
        header += struct.pack("<HHIIIIIHHHHHH", 3, 40, 1, 0, 0, shoff, 0, header_size, 0, 0, section_size, 3, 0)
        sections = struct.pack("<IIIIIIIIII", 0, 0, 0, 0, 0, 0, 0, 0, 0, 0)
        sections += struct.pack("<IIIIIIIIII", 0, 11, 2, 0, sym_off, len(symtab), 2, 1, 4, entsize)
        sections += struct.pack("<IIIIIIIIII", 0, 3, 2, 0, str_off, len(strtab), 0, 0, 1, 0)
    return header + symtab + strtab + sections


# What android/build.gradle.kts writes into a release APK built by scripts/android-gradle.sh.
APK_STAMP = {"container": True, "image": "wf-android-build:local", "ndk": "26.2.11394342", "jdk": "21.0.5"}


def verdicts(rows) -> dict[str, str]:
    return {check: verdict for verdict, check, _, _ in rows}


# ── 1. exports ──────────────────────────────────────────────────────────────────────────
def test_elf_reader_lists_the_defined_dynamic_symbols():
    for bits in (64, 32):
        assert gate.elf_defined_dynamic_symbols(make_elf(["alpha", "Java_x_Y_z"], bits)) == {"alpha", "Java_x_Y_z"}


def test_exports_fails_on_a_leaked_symbol_and_on_a_missing_jni_function():
    dream = sorted(android_exports.required("wf_dream"))
    assert len(dream) >= 13
    ok = make_elf(dream) + CLEAN
    assert gate.check_exports("lib/arm64-v8a/libwf_dream.so", ok)[0] == gate.PASS
    # What shipped until 2026-12-29: the Rust core's symbols and the C++ runtime, exported.
    leaked = make_elf(dream + ["_RNvCs1234_12wf_attr_edit5check", "zf_eval", "__cxa_throw"]) + CLEAN
    verdict, detail = gate.check_exports("lib/arm64-v8a/libwf_dream.so", leaked)
    assert verdict == gate.FAIL and "3 exported symbols are not in the allowed set" in detail
    # A native method the Java side declares, with no function: UnsatisfiedLinkError on the device.
    verdict, detail = gate.check_exports("libwf_dream.so", make_elf(dream[1:]) + CLEAN)
    assert verdict == gate.FAIL and dream[0] in detail
    assert gate.check_exports("libsomething_else.so", ok)[0] == gate.FAIL


def test_exports_for_the_game_library_needs_its_entry_point():
    names = sorted(android_exports.required("wf_game")) + ["android_main", "HALNotifySuspend"]
    assert gate.check_exports("libwf_game.so", make_elf(names))[0] == gate.PASS
    names.remove("ANativeActivity_onCreate")
    assert gate.check_exports("libwf_game.so", make_elf(names))[0] == gate.FAIL


def test_apk_and_directory_artifacts_are_opened(tmp_path):
    lib = make_elf(sorted(android_exports.required("wf_dream"))) + CLEAN
    apk = tmp_path / "screensaver-x-release.apk"
    with zipfile.ZipFile(apk, "w") as z:
        z.writestr("lib/arm64-v8a/libwf_dream.so", lib)
        z.writestr("lib/armeabi-v7a/libwf_dream.so", lib + b"/home/somebody/repo/wfsource/source/hal/mempool.cc\0")
        z.writestr("assets/cd.iff", b"not a library")
        z.writestr(gate.APK_STAMP, json.dumps(APK_STAMP))
    rows = gate.check_binary(apk)
    assert len(rows) == 9
    assert [r[0] for r in rows if "arm64-v8a" in r[2]] == [gate.PASS] * 4
    assert {r[1]: r[0] for r in rows if "armeabi-v7a" in r[2]}["no-build-paths"] == gate.FAIL
    (tmp_path / "lib" / "arm64-v8a").mkdir(parents=True)
    (tmp_path / "lib" / "arm64-v8a" / "libwf_dream.so").write_bytes(lib)
    assert [r[0] for r in gate.check_binary(tmp_path)] == [gate.PASS] * 4
    empty = tmp_path / "empty.apk"
    with zipfile.ZipFile(empty, "w") as z:
        z.writestr("assets/cd.iff", b"")
    assert (gate.FAIL, "artifact", str(empty), "holds no lib/<abi>/*.so") in gate.check_binary(empty)
    broken = tmp_path / "broken.apk"
    broken.write_bytes(b"not a zip")
    assert gate.check_binary(broken)[0][:2] == (gate.FAIL, "artifact")


# ── 2. container-build ──────────────────────────────────────────────────────────────────
def _web(tmp_path, wasm: bytes, stamp: dict | None):
    (tmp_path / "wf_game.wasm").write_bytes(wasm)
    if stamp is not None:
        (tmp_path / "wf-build-stamp.json").write_text(json.dumps(stamp))
    return verdicts(gate.check_binary(tmp_path / "wf_game.wasm"))


def test_container_build_needs_a_stamp_that_names_this_wasm(tmp_path):
    wasm = b"\0asm" + CLEAN
    good = {"container": True, "image": "wf-linux-test:local", "emcc": "6.0.0", "rustc": "1.85.1",
            "wasm_sha256": hashlib.sha256(wasm).hexdigest()}
    assert set(_web(tmp_path, wasm, good).values()) == {gate.PASS}
    assert _web(tmp_path, wasm, dict(good, container=False))["container-build"] == gate.FAIL
    assert _web(tmp_path, wasm + b"rebuilt on the host", good)["container-build"] == gate.FAIL
    (tmp_path / "wf-build-stamp.json").unlink()
    assert _web(tmp_path, wasm, None)["container-build"] == gate.FAIL


def test_container_build_needs_a_container_stamp_in_a_release_apk(tmp_path):
    lib = make_elf(sorted(android_exports.required("wf_dream"))) + CLEAN

    def check(stamp: bytes | None):
        apk = tmp_path / "screensaver-x-release.apk"
        with zipfile.ZipFile(apk, "w") as z:
            z.writestr("lib/arm64-v8a/libwf_dream.so", lib)
            if stamp is not None:
                z.writestr("assets/wf-build-stamp.json", stamp)
        rows = gate.check_binary(apk)
        assert len(rows) == 5
        assert [r[0] for r in rows if r[1] != "container-build"] == [gate.PASS] * 4
        return next((r[0], r[3]) for r in rows if r[1] == "container-build")

    # Gradle on a host: WF_BUILD_IMAGE is not set there.
    verdict, detail = check(json.dumps(dict(APK_STAMP, container=False, image="")).encode())
    assert verdict == gate.FAIL and "scripts/android-gradle.sh" in detail
    # An APK from before the stamp, or one whose stamp was lost.
    verdict, detail = check(None)
    assert verdict == gate.FAIL and "wf-build-stamp.json" in detail
    for bad in (b"{", b"[]", b"{}", b'{"container": "false"}'):
        assert check(bad)[0] == gate.FAIL, bad
    verdict, detail = check(json.dumps(APK_STAMP).encode())
    assert verdict == gate.PASS and "26.2.11394342" in detail


def test_the_web_build_runs_in_the_container_with_the_pinned_toolchain():
    tasks = yaml.safe_load((REPO / "Taskfile.yml").read_text())["tasks"]
    cmds = " ".join(tasks["build-web"]["cmds"])
    assert "scripts/in-linux-container.sh scripts/build-web-container.sh" in cmds
    assert "emsdk_env.sh" not in cmds and "setup-emsdk" not in tasks["build-web"].get("deps", [])
    dockerfile = (REPO / "docker" / "Dockerfile.linux-test").read_text()
    assert re.search(r"git -C /opt/emsdk checkout --quiet --detach [0-9a-f]{40}\b", dockerfile), \
        "the image no longer pins the emsdk manager to a commit"
    assert "./emsdk install 6.0.0" in dockerfile
    assert "rustup target add --toolchain 1.85.1 wasm32-unknown-emscripten" in dockerfile
    script = (REPO / "scripts" / "build-web-container.sh").read_text()
    assert "release-gate.py binary" in script and "wf-build-stamp.json" in script
    # The size-investigation harness no longer borrows the host's SDK and Rust.
    assert "WF_CONTAINER_MOUNTS" not in (REPO / "scripts" / "wasm-size" / "run.sh").read_text()


def test_every_android_build_runs_in_the_android_container():
    tasks = yaml.safe_load((REPO / "Taskfile.yml").read_text())["tasks"]
    docker = (REPO / "docker" / "Dockerfile.android-build").read_text()
    instructions = "\n".join(line for line in docker.splitlines() if not line.lstrip().startswith("#"))
    assert "FROM wf-linux-test:local" in instructions
    assert "ENV WF_BUILD_IMAGE=wf-android-build:local" in instructions
    assert "docker/Dockerfile.android-build -t wf-android-build:local" in " ".join(tasks["android-build-image"]["cmds"])
    entry = (REPO / "scripts" / "in-linux-container.sh").read_text()
    assert 'ensure_image "$image" Dockerfile.android-build' in entry

    # One set of versions: the image, the Gradle files, the NDK-only build and the Taskfile's host SDK.
    pins = tasks["android-sdk-install"]["vars"]
    assert f'ARG CMDTOOLS_VERSION={pins["CMDTOOLS_VERSION"]}\n' in instructions
    assert f'ARG CMDTOOLS_SHA256={pins["CMDTOOLS_SHA256"]}\n' in instructions and "sha256sum -c -" in instructions
    for package in (pins["PLATFORM"], pins["BUILDTOOLS"], pins["CMAKEPKG"]):
        assert f'"{package}"' in instructions, package
    for module in ("app", "screensaver"):
        text = (REPO / "android" / module / "build.gradle.kts").read_text()
        assert f'"platforms;android-{re.search(r"compileSdk = (.+)", text).group(1)}"' in instructions, module
        ndk = re.search(r'ndkVersion = "(.+)"', text).group(1)
        assert f'"ndk;{ndk}"' in instructions, module
        cmake = re.search(r'version = "([\d.]+)\+?"', text[text.index("externalNativeBuild"):]).group(1)
        assert f'"cmake;{cmake}"' in instructions, module
    native = (REPO / "scripts" / "android-native-libs.sh").read_text()
    assert f"ndk_version={ndk} " in native and "WF_CONTAINER_IMAGE=android-build exec" in native
    rust = re.search(r"--default-toolchain (\S+)", (REPO / "docker" / "Dockerfile.linux-test").read_text()).group(1)
    assert re.search(rf"rustup target add --toolchain {re.escape(rust)} \\\s+aarch64-linux-android armv7-linux-androideabi",
                     instructions)

    wrapper = (REPO / "scripts" / "android-gradle.sh").read_text()
    assert "export WF_CONTAINER_IMAGE=android-build" in wrapper
    # The host's signing key, read-only, and a stop without it: a new key would not install over the apps.
    assert "$keystore:/android-user/debug.keystore:ro" in wrapper and "ANDROID_USER_HOME=/android-user" in instructions
    assert wrapper.index('if [ ! -f "$keystore" ]') < wrapper.index("in-linux-container.sh\" bash")
    assert "$volume:/gradle" in wrapper and "volume=wf-gradle-cache" in wrapper and "GRADLE_USER_HOME=/gradle" in instructions
    assert "sdk.dir=/opt/android-sdk\n" in (REPO / "docker" / "android-local.properties").read_text()

    # No caller starts Gradle on the host.
    for name, task in tasks.items():
        cmds = " ".join(c if isinstance(c, str) else json.dumps(c) for c in task.get("cmds", []))
        assert "gradlew" not in cmds, f"task {name} runs Gradle outside scripts/android-gradle.sh"
        if "check-screensaver-apk-assets.py" in cmds:   # compares JPEGs, so it needs the encoder Gradle used
            assert "WF_CONTAINER_IMAGE=android-build scripts/in-linux-container.sh python3 scripts/check-screensaver" in cmds, name
    for script in sorted((REPO / "scripts").glob("*.sh")):
        if script.name != "android-gradle.sh":
            assert "gradlew" not in script.read_text(), script


def test_the_android_wrapper_stops_without_the_signing_key(tmp_path):
    run = subprocess.run(["bash", str(REPO / "scripts" / "android-gradle.sh"), ":app:assembleQbertRelease"],
                         capture_output=True, text=True, env={"PATH": "/usr/bin:/bin", "HOME": str(tmp_path)})
    assert run.returncode == 1 and f"FAIL no {tmp_path}/.android/debug.keystore" in run.stderr
    assert list(tmp_path.iterdir()) == []
    usage = subprocess.run(["bash", str(REPO / "scripts" / "android-gradle.sh"), "--help"], capture_output=True, text=True)
    assert usage.returncode == 0 and "Usage:" in usage.stdout


# ── 3. no-self-tests ────────────────────────────────────────────────────────────────────
def test_no_self_tests_fails_when_pooltest_is_linked_in():
    strings = gate.self_test_strings()
    assert len(strings) >= 8 and all(len(s) >= 20 for s in strings)
    assert gate.check_no_self_tests(CLEAN)[0] == gate.PASS
    assert gate.check_no_self_tests(CLEAN + strings[0])[0] == gate.FAIL
    # Without the WF_SELF_TESTS=OFF message there is no proof the switch was off.
    assert gate.check_no_self_tests(b"an engine from before the switch")[0] == gate.FAIL


def test_self_tests_are_off_in_shipping_builds_and_fail_loudly_when_asked_for():
    cmake = (REPO / "CMakeLists.txt").read_text()
    block = cmake[cmake.index("if(ANDROID OR EMSCRIPTEN OR CMAKE_SYSTEM_NAME STREQUAL \"iOS\")"):]
    assert re.match(r'[^\n]*\n\s*set\(_wf_self_tests_default OFF\)', block)
    assert "option(WF_SELF_TESTS" in cmake and 'list(APPEND WF_SKIP "memory/pooltest.cc")' in cmake
    main = (SRC / "game" / "main.cc").read_text()
    off = main[main.index("#ifdef WF_SELF_TESTS"):main.index("#endif", main.index("#ifdef WF_SELF_TESTS"))]
    assert "TestPoolArrays" in off.split("#else")[0]
    assert gate.NO_SELF_TESTS_MARKER.decode() in off.split("#else")[1] and "_Exit( 2 )" in off.split("#else")[1]
    jolt = (REPO / "engine" / "stubs" / "physics_jolt.cc").read_text()
    assert re.search(r"#ifdef WF_SELF_TESTS\n\s*RunSelftest\(\);\n#endif", jolt)


# ── 4. quiet-run ────────────────────────────────────────────────────────────────────────
STARTUP = [
    "out 0 The ScriptProcessorNode is deprecated. Use AudioWorkletNode instead. (https://bit.ly/audio-worklet)",
    "err 0 audio: miniaudio v0.11.25 ready",
    "err 0 UI_FONT 1024x2048 atlas, 2770432 bytes",
    "out 1 VideoMemory: GL_MAX_TEXTURE_SIZE 8192 GL_MAX_RENDERBUFFER_SIZE 8192",
    "out 1 Level::Level: leveldata= 0x2c4840, object count  = 40",
    "err 2 VIEW authored=0.000 screen=1.778 hfov=91.5 vfov=60.0 maximum=0.000 surface=1227x690",
    "err 2 modern backend: 31 varying vectors (OpenGL ES promises 15)",
    "err 0 ROOM-RENDER scope=all-active source=default",
    "out 0 The AudioContext was not allowed to start. It must be resumed (or created) after a user gesture on the page.",
]


def _log(tmp_path, lines):
    path = tmp_path / "smoke.log"
    path.write_text("\n".join(lines) + "\n")
    return gate.check_output(path)[0]


def test_quiet_run_allows_the_start_up_lines_and_nothing_else(tmp_path):
    assert _log(tmp_path, STARTUP)[0] == gate.PASS
    # What a release build printed until 2026-12-29: debug leftovers at start-up ...
    verdict, _, _, detail = _log(tmp_path, STARTUP + ["err 0 [Actor] idx=3 class=12 commonOff=40 NumberOfLocalMailboxes=4"])
    assert verdict == gate.FAIL and "not on the allow-list" in detail
    # ... and five lines for every slow frame.
    verdict, _, _, detail = _log(tmp_path, STARTUP + ["out 180 delta too large: 0.25", "out 180 timeofday:17:5"])
    assert verdict == gate.FAIL
    # An allowed line is still a failure when it keeps coming after start-up.
    verdict, _, _, detail = _log(tmp_path, STARTUP + ["out 200 Level::Level: leveldata= 0x2c4840, object count  = 40"])
    assert verdict == gate.FAIL and "after frame %d" % gate.STARTUP_FRAMES in detail
    assert _log(tmp_path, ["what is this"])[0] == gate.FAIL
    assert gate.check_output(tmp_path / "no-such.log")[0][0] == gate.FAIL


def test_every_allowed_line_has_a_reason_and_the_frame_dump_is_gone():
    for pattern, reason in gate.ALLOWED_OUTPUT + gate.BROWSER_NOTICES:
        re.compile(pattern)
        assert len(reason) > 20, pattern
    display = (SRC / "gfx" / "gl" / "display.cc").read_text()
    for line in display.splitlines():
        if "delta too large" in line and not line.lstrip().startswith("//"):
            assert "DBSTREAM1(" in line, line
    assert "lasttimeofday" not in display
    for path, text in (("game/actor.cc", '"[Actor] idx='), ("gfx/material.cc", '"material: texture='),
                       ("gfx/pixelmap.cc", '"PixelMap::Load: this = "'), ("movement/movementmanager.cc", '",setting _memory to "')):
        lines = [l for l in (SRC / path).read_text().splitlines() if text in l]
        assert lines and all("DBSTREAM3(" in l for l in lines), path
    assert '"jolt: ' not in (REPO / "engine" / "stubs" / "physics_jolt.cc").read_text()


def test_the_smoke_log_carries_frame_numbers():
    js = (REPO / "scripts" / "wasm-size" / "smoke.js").read_text()
    assert "window.__frames + '\\u0001'" in js and "frame + ' ' + text" in js


# ── 5. no-build-paths ───────────────────────────────────────────────────────────────────
def test_no_build_paths_fails_on_a_checkout_path_and_allows_the_toolchains():
    assert gate.check_no_build_paths(CLEAN)[0] == gate.PASS
    for planted in (b"memory allocation failure! /src/wfsource/source/memory/mempool.cc,%d",
                    b"/home/somebody/WorldFoundry/wfsource/source/game/movecam.cc",
                    b"/Users/builder/wf/wftools/wf_oad/src/lib.rs",
                    b"/tmp/cargo/registry/src/index.crates.io-6f17d22bba15001f/serde-1.0.0/src/de.rs"):
        verdict, detail = gate.check_no_build_paths(CLEAN + planted + b"\0")
        assert verdict == gate.FAIL and "1 absolute source paths" in detail, planted
    toolchain = (b"/rustc/8bab26f4f68e0e26f0bb7960be334d5b520ea452/library/core/src/fmt/mod.rs\0"
                 b"/rust/deps/hashbrown-0.17.1/src/raw.rs\0"
                 b"/buildbot/src/android/ndk-release-r26/toolchain/llvm-project/libcxxabi/src/abort_message.cpp\0")
    assert gate.check_no_build_paths(CLEAN + toolchain)[0] == gate.PASS
    # A relative path, and a URL, are not build paths.
    assert gate.check_no_build_paths(b"see https://example.org/docs/page.c and engine/stubs/a.cc\0")[0] == gate.PASS


def test_the_builds_map_source_paths():
    cmake = (REPO / "CMakeLists.txt").read_text()
    assert 'add_compile_options("-fmacro-prefix-map=${CMAKE_SOURCE_DIR}/=")' in cmake
    # Before the first target, or the option reaches none of them.
    assert cmake.index("-fmacro-prefix-map") < cmake.index("add_library(")
    rust = (REPO / "scripts" / "build-runtime-property-core.py").read_text()
    assert "--remap-path-prefix={ROOT}/=" in rust


# ── 6. no-foreign-shader ────────────────────────────────────────────────────────────────
def test_no_foreign_shader_fails_on_metal_source():
    assert gate.check_no_foreign_shader(CLEAN)[0] == gate.PASS
    for token in gate.FOREIGN_SHADER_TOKENS:
        assert gate.check_no_foreign_shader(CLEAN + b"#ifdef " + token)[0] == gate.FAIL


def test_shared_shader_files_leave_the_type_aliases_to_each_backend():
    gfx = SRC / "gfx"
    for name in ("watercolor.inc", "underwater.inc"):
        assert "__METAL_VERSION__" not in (gfx / name).read_text(), name
    gl = (gfx / "glpipeline" / "backend_modern.cc").read_text()
    metal = (gfx / "metal" / "backend_metal.mm").read_text()
    for alias, glsl, msl in (("UW2", "vec2", "float2"), ("UW3", "vec3", "float3"), ("WC2", "vec2", "float2"),
                             ("WC3", "vec3", "float3"), ("WC4", "vec4", "float4"), ("WC_DX", "dFdx", "dfdx"),
                             ("WC_DY", "dFdy", "dfdy")):
        assert f'"#define {alias} {glsl}\\n"' in gl, alias
        assert f"#define {alias} {msl}\n" in metal, alias
        # Defined before the shared file that uses it.
        shared = "underwater.inc" if alias.startswith("UW") else "watercolor.inc"
        assert gl.index(f"#define {alias} ") < gl.index(f'#include "../{shared}"')
        assert metal.index(f"#define {alias} ") < metal.index(f'#include "../{shared}"')


# ── the gate itself, and its wiring ─────────────────────────────────────────────────────
def test_a_missing_artifact_is_a_failure_not_a_skip(tmp_path):
    rows = gate.check_binary(tmp_path / "never-built.apk")
    assert rows == [(gate.FAIL, "artifact", str(tmp_path / "never-built.apk"), "missing: build it first")]
    run = subprocess.run([sys.executable, str(GATE), "binary", str(tmp_path / "never-built.apk")],
                         capture_output=True, text=True)
    assert run.returncode == 1 and "FAIL" in run.stdout and "1 FAIL" in run.stdout


def test_command_line_exit_codes_and_results_file(tmp_path):
    lib = tmp_path / "libwf_dream.so"
    lib.write_bytes(make_elf(sorted(android_exports.required("wf_dream"))) + CLEAN)
    results = tmp_path / "results.tsv"
    ok = subprocess.run([sys.executable, str(GATE), "binary", str(lib), "--results", str(results)],
                        capture_output=True, text=True)
    assert ok.returncode == 0 and "4 PASS, 0 FAIL" in ok.stdout, ok.stdout
    bad = subprocess.run([sys.executable, str(GATE), "binary", str(tmp_path / "gone.so"), "--results", str(results)],
                         capture_output=True, text=True)
    assert bad.returncode == 1
    summary = subprocess.run([sys.executable, str(GATE), "summary", str(results)], capture_output=True, text=True)
    assert summary.returncode == 1 and "5 checks, 4 PASS, 1 FAIL" in summary.stdout
    assert subprocess.run([sys.executable, str(GATE), "--help"], capture_output=True).returncode == 0
    assert subprocess.run([sys.executable, str(GATE), "binary"], capture_output=True).returncode == 2
    (tmp_path / "empty.tsv").write_text("")
    assert subprocess.run([sys.executable, str(GATE), "summary", str(tmp_path / "empty.tsv")],
                          capture_output=True).returncode == 1


def test_set_aside_moves_a_failing_artifact_off_its_path_and_leaves_a_passing_one(tmp_path):
    """A build that fails the gate must not leave the artifact where an install would find it."""
    good = tmp_path / "good" / "libwf_dream.so"
    bad = tmp_path / "bad" / "libwf_dream.so"
    for lib in (good, bad):
        lib.parent.mkdir()
    good.write_bytes(make_elf(sorted(android_exports.required("wf_dream"))) + CLEAN)
    bad.write_bytes(good.read_bytes() + b"/home/builder/checkout/wfsource/source/game/planted.cc\0")
    run = subprocess.run([sys.executable, str(GATE), "binary", "--set-aside", str(good), str(bad)],
                         capture_output=True, text=True)
    assert run.returncode == 1, run.stdout
    aside = Path(str(bad) + gate.SET_ASIDE_SUFFIX)
    assert good.is_file() and not bad.exists() and aside.is_file()
    assert f"set aside as {aside}" in run.stdout
    # The next build passes: the copy the failed one left is gone.
    bad.write_bytes(good.read_bytes())
    assert subprocess.run([sys.executable, str(GATE), "binary", "--set-aside", str(bad)],
                          capture_output=True).returncode == 0
    assert bad.is_file() and not aside.exists()
    # Without the option the gate only reads.
    bad.write_bytes(good.read_bytes() + b"/home/builder/checkout/wfsource/source/game/planted.cc\0")
    assert subprocess.run([sys.executable, str(GATE), "binary", str(bad)], capture_output=True).returncode == 1
    assert bad.is_file()


def test_every_release_build_runs_the_gate():
    """Web: the build script gates its own output. Android: Gradle gates every release APK
    itself (android/build.gradle.kts), so no route to an APK goes round it: not a task of the
    Taskfile, not `scripts/android-gradle.sh assembleClocksRelease` typed by hand, not `package…Release`."""
    tasks = yaml.safe_load((REPO / "Taskfile.yml").read_text())["tasks"]
    assert "scripts/release-gate.sh" in " ".join(tasks["release-gate"]["cmds"])
    script = (REPO / "scripts" / "release-gate.sh").read_text()
    for step in ("build-web-container.sh", "smoke.sh --site build-web", "android-native-libs.sh",
                 "gate binary", "gate output", "release-gate.py summary"):
        assert step in script, step

    android = REPO / "android"
    root = (android / "build.gradle.kts").read_text()
    code = "\n".join(line for line in root.splitlines() if not line.lstrip().startswith("//"))
    for wiring in (
        "subprojects {",                                        # every module, also a future one
        'plugins.withId("com.android.application")',
        'variant.buildType.name != "release"',                  # release variants, each of them
        'tasks.register<Exec>("releaseGate$cap")',
        '"scripts/release-gate.py", "binary", "--set-aside"',   # a failing APK leaves its path
        "dependsOn(variant.packageApplicationProvider)",        # never on a stale APK
        "variant.packageApplicationProvider.configure { finalizedBy(gate) }",   # every route to an APK
        "variant.assembleProvider.configure { dependsOn(gate) }",
        'withBuildType("release")',                             # the build stamp, on the same variants
        'providers.environmentVariable("WF_BUILD_IMAGE").orElse("")',
        '"container" to image.get().isNotEmpty()',
        "addGeneratedSourceDirectory(stamp, WfBuildStamp::outputDir)",
    ):
        assert wiring in code, f"android/build.gradle.kts lost: {wiring}"
    for switch in ("findProperty", "hasProperty", "gradleProperty", "onlyIf", "enabled", "isIgnoreExitValue",
                   "System.getenv"):
        assert switch not in code, f"android/build.gradle.kts: `{switch}` could turn the release gate off"

    # The rule reaches a module only if it is an application module of this build.
    modules = re.findall(r'include\(":(\w+)"\)', (android / "settings.gradle.kts").read_text())
    assert {"app", "screensaver"} <= set(modules)
    for module in modules:
        text = (android / module / "build.gradle.kts").read_text()
        assert 'id("com.android.application")' in text, f"android/{module} is not covered by the release gate"

    # Nothing in the repository's own build commands excludes the gate task, and the Taskfile
    # does not run the gate a second time on what Gradle has just checked.
    release = {}
    for name, task in tasks.items():
        cmds = " ".join(c if isinstance(c, str) else json.dumps(c) for c in task.get("cmds", []))
        if re.search(r"assemble\w*Release", cmds):
            release[name] = cmds
    assert {"build-apk", "build-clocks-apk", "build-aquarium-screensaver-apk", "build-planted-apk"} <= set(release)
    for name, cmds in release.items():
        assert "scripts/android-gradle.sh " in cmds, f"task {name} assembles a release APK outside the container"
        assert "release-gate.py binary" not in cmds, f"task {name}: Gradle already runs the gate on this APK"
    callers = [REPO / "Taskfile.yml", REPO / "codemagic.yaml", *sorted((REPO / "scripts").glob("*.sh"))]
    for path in callers:
        if path.exists():
            assert not re.search(r"-x\s+\S*releaseGate|--exclude-task\s+\S*releaseGate", path.read_text()), path
