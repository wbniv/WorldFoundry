#!/usr/bin/env python3
"""The dynamic symbols each Android library may export, and the ones it must.

One list, three readers:

  * CMake writes a linker version script from it (--version-script LIB), so the linker hides
    everything else whatever static archive joins the link later. Before 2026-12-29 the
    hiding was a list of archives to exclude (--exclude-libs): the Rust attribute library
    joined the link, nobody added it, and libwf_game.so went from 20 exports to 1,843.
    libwf_dream.so, the screensaver library, never had the list and exported 3,961.
  * scripts/release-gate.py (exports) checks a built library: required <= exported <= allowed.
  * tests/test_android_size_trim.py checks the list against the sources.

Allowed is what the sources mark for export: WF_ANDROID_EXPORT functions and JNI entry points.
Required is what Android looks up by name: ANativeActivity_onCreate for the NativeActivity
app, and one Java_... function for every `native` method the Java sources declare. A native
method with no exported function is an UnsatisfiedLinkError on the device, so the gate
catches it on the build machine.

Plan: docs/plans/2026-12-29-release-gate.md (finding 1).
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SRC = REPO / "wfsource" / "source"

# libwf_game.so. Only ANativeActivity_onCreate is looked up by name (the framework's
# NativeActivity dlsym()s it, AndroidManifest android.app.lib_name=wf_game). android_main is
# called directly by android_native_app_glue.c; the others are WF_ANDROID_EXPORT HAL calls, kept
# visible as docs/plans/2026-04-18-android-size-trim-iter-2.md specifies.
WF_GAME_EXPORTS = {
    "ANativeActivity_onCreate", "android_main",
    "WFAndroidEglInit", "WFAndroidEglTerm", "WFAndroidSetHudEnabled",
    "WFAndroidGetAssetManager", "WFAndroidHasWindow", "WFAndroidPumpEvents",
    "WFAndroidPhoneOverlayRects", "HALCreateAAssetAccessor",
    "HALNotifySuspend", "HALNotifyResume", "HALIsSuspended", "HALPumpSuspendedEvents",
    "HALWindowCloseRequested", "HALCloseWindow", "HALRequestClose",
    "SetHostGLContext", "GetHostGLContext", "ClearHostGLContext",
    # Added with their features, each marked WF_ANDROID_EXPORT in the source:
    "WFAndroidRequestClose", "WFAndroidCloseRequested",               # 1bfe10f5c, 2026-10-02
    "HALLifecycleGeneration",                                         # 402d0f2f1, 2026-10-03
    "WFAndroidTouchLayout",                                           # ef99d415e, 2026-10-09
    "WFAndroidInputProbeFlash", "WFAndroidInputProbeSwapped",         # 8200a7663, 2026-11-13 (WF_INPUT_PROBE builds)
    "WFAndroidSetBundleAsset",                                        # e381a6b13, 2026-11-21
}

# Per library: where its JNI functions are defined (C++), and where the Java that calls them is.
LIBRARIES = {
    "wf_game": {
        "file": "libwf_game.so",
        "native": [SRC],
        "java": [REPO / "android" / "app" / "src"],
        "also_allowed": WF_GAME_EXPORTS,
        "also_required": {"ANativeActivity_onCreate"},
    },
    "wf_dream": {
        "file": "libwf_dream.so",
        "native": [REPO / "android" / "screensaver" / "src" / "main" / "cpp"],
        "java": [REPO / "android" / "screensaver" / "src"],
        "also_allowed": set(),
        "also_required": set(),
    },
}
BY_FILE = {spec["file"]: name for name, spec in LIBRARIES.items()}

_JNI_DEFINITION = re.compile(r"\bJNIEXPORT\b[^;{()]*?\bJNICALL\s+(Java_\w+)\s*\(")
_NATIVE_METHOD = re.compile(r"^[^/\n*]*\bnative\b[^;(=]*?\b(\w+)\s*\(", re.M)
_KOTLIN_EXTERNAL = re.compile(r"^[^/\n*]*\bexternal\s+fun\s+(\w+)\s*\(", re.M)


def _strip_comments(text: str) -> str:
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    return re.sub(r"//[^\n]*", "", text)


def jni_definitions(dirs) -> set[str]:
    """Every JNIEXPORT ... JNICALL Java_... function defined under dirs."""
    found: set[str] = set()
    for d in dirs:
        for p in sorted(Path(d).rglob("*")):
            if p.suffix in {".cc", ".cpp", ".c", ".mm", ".h", ".hp", ".hpp"}:
                found |= set(_JNI_DEFINITION.findall(_strip_comments(p.read_text(errors="replace"))))
    return found


def jni_mangle(name: str) -> str:
    """JNI short-name mangling of a class or method name (JNI spec, "Resolving Native Method Names")."""
    out = []
    for ch in name:
        if ch == ".":
            out.append("_")
        elif ch == "_":
            out.append("_1")
        elif ch.isascii() and ch.isalnum():
            out.append(ch)
        else:
            out.append("_0%04x" % ord(ch))
    return "".join(out)


def java_natives(dirs) -> set[str]:
    """The Java_... name of every native method declared in the Java and Kotlin sources under dirs.

    The class is the file's own (its stem): none of these sources declares a native method in a
    nested class, and one that did would show up as a missing symbol, which is the safe side.
    """
    found: set[str] = set()
    for d in dirs:
        for p in sorted(Path(d).rglob("*")):
            if p.suffix not in {".java", ".kt"}:
                continue
            text = _strip_comments(p.read_text(errors="replace"))
            package = re.search(r"^\s*package\s+([\w.]+)", text, re.M)
            methods = _NATIVE_METHOD.findall(text) if p.suffix == ".java" else _KOTLIN_EXTERNAL.findall(text)
            cls = (package.group(1) + "." if package else "") + p.stem
            found |= {"Java_%s_%s" % (jni_mangle(cls), jni_mangle(m)) for m in methods}
    return found


def allowed(lib: str) -> set[str]:
    spec = LIBRARIES[lib]
    return set(spec["also_allowed"]) | jni_definitions(spec["native"])


def required(lib: str) -> set[str]:
    spec = LIBRARIES[lib]
    return set(spec["also_required"]) | java_natives(spec["java"])


def version_script(lib: str) -> str:
    names = sorted(allowed(lib))
    lines = ["# Written by scripts/android_exports.py --version-script %s: do not edit." % lib,
             "# Everything not named here is local to lib%s.so." % lib, "{", "  global:"]
    lines += ["    %s;" % n for n in names]
    lines += ["  local:", "    *;", "};", ""]
    return "\n".join(lines)


def check(lib: str, exported: set[str]) -> list[str]:
    """Problems with a built library's defined dynamic symbols; empty when it conforms."""
    problems = []
    extra = sorted(exported - allowed(lib))
    missing = sorted(required(lib) - exported)
    if extra:
        problems.append("%d exported symbols are not in the allowed set: %s%s" % (
            len(extra), ", ".join(extra[:5]), " ..." if len(extra) > 5 else ""))
    if missing:
        problems.append("%d required symbols are not exported: %s" % (len(missing), ", ".join(missing)))
    return problems


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version-script", metavar="LIB", choices=sorted(LIBRARIES),
                   help="print the linker version script for LIB (wf_game or wf_dream)")
    p.add_argument("--list", metavar="LIB", choices=sorted(LIBRARIES),
                   help="print the allowed symbols of LIB, one per line; required ones are marked")
    a = p.parse_args()
    if a.version_script:
        sys.stdout.write(version_script(a.version_script))
    elif a.list:
        need = required(a.list)
        for name in sorted(allowed(a.list) | need):
            print("%s%s" % (name, "  (required)" if name in need else ""))
    else:
        p.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
