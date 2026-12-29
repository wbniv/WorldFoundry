#!/usr/bin/env python3
"""release-gate.py: the checks a release artifact must pass before it ships.

One check per defect that once reached a release build unseen
(docs/plans/2026-12-29-release-gate.md):

  exports            an Android library exports only the symbols in scripts/android_exports.py,
                     and every JNI entry point the Java sources call
  container-build    the artifact came out of the build container: the web engine's stamp says so
                     and names this exact file; a release APK carries its stamp as an asset
                     (assets/wf-build-stamp.json, written by android/build.gradle.kts)
  no-self-tests      no self-test is compiled in (memory/pooltest.cc, WF_SELF_TESTS)
  no-build-paths     no absolute path of a source file, so the bytes do not depend on where the
                     checkout stood; the toolchain's own constant paths are allowed by name
  no-foreign-shader  a GL build carries no Metal shader source
  quiet-run          a release run prints only lines on the allow-list below, and nothing once
                     it is past start-up

Usage:
  release-gate.py binary ARTIFACT...     static checks. ARTIFACT is a .wasm, an .apk, an Android
                                         .so, or a directory holding lib/<abi>/*.so
  release-gate.py output LOG...          quiet-run, on a console log written by
                                         scripts/wasm-size/smoke.js ("out|err <frame> <text>")
  release-gate.py summary RESULTS        print the table for a results file and exit by it
Options:
  --results FILE     also append the rows to FILE (tab-separated), for `summary`
  --set-aside        with `binary`: rename each ARTIFACT file that fails a check to
                     <name>.failed-release-gate, so that a build that failed the gate leaves
                     nothing at the path an install would take; a later pass removes that
                     copy. The Gradle build uses it.
  -h, --help         this text

A missing artifact is a failure, never a skip. Exit status: 0 every check passed, 1 a check
failed, 2 usage error. The release builds run `binary` on what they build: the web build in
scripts/build-web-container.sh, every release APK inside Gradle (android/build.gradle.kts).
`task release-gate` (scripts/release-gate.sh) runs everything and prints one table.
"""

from __future__ import annotations

import hashlib
import json
import re
import struct
import sys
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
import android_exports  # noqa: E402

PASS, FAIL = "PASS", "FAIL"
SET_ASIDE_SUFFIX = ".failed-release-gate"

# ── quiet-run: what a release run may print ─────────────────────────────────────────────
# Every entry names who reads the line, or why it stands. A line that matches nothing fails
# the check: delete the print, or put it behind DBSTREAM, or add an entry with its reason.
STARTUP_FRAMES = 60   # after this many animation frames a release build prints nothing at all
ALLOWED_OUTPUT = [
    (r"UI_FONT \d+x\d+ atlas, \d+ bytes$", "read by tests/test_ui_font_missing.py and the phone-pad harnesses"),
    (r"VIEW authored=", "read by tests/authored_view_test.cc and scripts/ios_sim_chapter.py"),
    (r"modern backend: \d+ varying vectors", "read by tests/test_shader_varyings.py"),
    (r"Level::Level: leveldata= ", "counted by tests/check_engine_lifetimes.py and tests/test_game_shutdown.py"),
    (r"VideoMemory: GL_MAX_TEXTURE_SIZE \d+ GL_MAX_RENDERBUFFER_SIZE \d+$", "one line of driver limits, the first thing asked for in a device report"),
    (r"audio: miniaudio v[\d.]+ ready$", "one line: which audio backend version came up"),
    (r"audio: MusicPlayer — soundfont not found: ", "known gap: the web bundle ships no soundfont (plan, Out of scope)"),
    (r"audio: sfx\[\d+\] not found: wflevels/qbert_practice/sfx/", "known gap: game.cc loads the Q*bert effects in every game and the web bundle has none (plan, Out of scope)"),
    (r"ROOM-RENDER scope=[\w-]+ source=", "read by scripts/ios_sim_chapter.py and tests/test_ios_sim_chapter.py: the room-render scope in force"),
]
# Lines the browser itself writes to the console. They carry no frame number and may come at any time.
BROWSER_NOTICES = [
    (r"^The ScriptProcessorNode is deprecated\.", "Chromium, about miniaudio's Web Audio backend"),
    (r"^The AudioContext was not allowed to start\.", "Chromium's autoplay policy: the test page gets no click"),
]

# ── no-build-paths ──────────────────────────────────────────────────────────────────────
_SOURCE_PATH = re.compile(
    rb"(?<![\w.\-/])/(?:[\w.+\-@~]+/)+[\w.+\-]+\.(?:cc|cpp|cxx|c|h|hp|hpi|hpp|inc|mm|m|rs|S)\b")
# Paths the toolchains compile into their own prebuilt libraries. They are the same for every
# build with that toolchain, whatever the checkout, so they do not break reproducibility.
TOOLCHAIN_PATHS = [
    (rb"/rustc/[0-9a-f]{40}/", "Rust standard library sources, named by the compiler's commit"),
    (rb"/rust/deps/", "crates the Rust standard library is built from"),
    (rb"/buildbot/src/android/", "the NDK's prebuilt C++ runtime and compiler runtime"),
    (rb"/emsdk/emscripten/", "Emscripten's prebuilt system libraries"),
    (rb"/b/s/w/ir/", "Emscripten's prebuilt system libraries (their build bot's root)"),
]

FOREIGN_SHADER_TOKENS = [b"__METAL_VERSION__", b"metal_stdlib", b"using namespace metal"]
NO_SELF_TESTS_MARKER = b"--memory-test: not in this build"
APK_STAMP = "assets/wf-build-stamp.json"
POOLTEST = REPO / "wfsource" / "source" / "memory" / "pooltest.cc"


def self_test_strings() -> list[bytes]:
    """Text that only the self-test prints: the longer pieces of pooltest.cc's string literals."""
    text = re.sub(r"//[^\n]*", "", POOLTEST.read_text(errors="replace"))
    pieces: set[bytes] = set()
    for literal in re.findall(r'"((?:[^"\\\n]|\\.)*)"', text):
        for piece in re.split(r"\\.|%[-+ #0-9.]*[a-zA-Z]+", literal):
            if len(piece) >= 20:
                pieces.add(piece.encode())
    return sorted(pieces)


# ── reading artifacts ───────────────────────────────────────────────────────────────────
def elf_defined_dynamic_symbols(data: bytes) -> set[str]:
    """Names of the defined symbols in an ELF file's .dynsym (what `nm -D --defined-only` lists)."""
    if data[:4] != b"\x7fELF":
        raise ValueError("not an ELF file")
    is64, little = data[4] == 2, data[5] == 1
    e = "<" if little else ">"
    if is64:
        shoff, = struct.unpack_from(e + "Q", data, 0x28)
        shentsize, shnum = struct.unpack_from(e + "HH", data, 0x3A)
    else:
        shoff, = struct.unpack_from(e + "I", data, 0x20)
        shentsize, shnum = struct.unpack_from(e + "HH", data, 0x2E)
    sections = []
    for i in range(shnum):
        o = shoff + i * shentsize
        if is64:
            _, typ, _, _, off, size, link, _, _, entsize = struct.unpack_from(e + "IIQQQQIIQQ", data, o)
        else:
            _, typ, _, _, off, size, link, _, _, entsize = struct.unpack_from(e + "IIIIIIIIII", data, o)
        sections.append((typ, off, size, link, entsize))
    names: set[str] = set()
    for typ, off, size, link, entsize in sections:
        if typ != 11:   # SHT_DYNSYM
            continue
        str_off = sections[link][1]
        for o in range(off, off + size, entsize or (24 if is64 else 16)):
            if is64:
                name, info, _, shndx = struct.unpack_from(e + "IBBH", data, o)
            else:
                name, _, _, info, _, shndx = struct.unpack_from(e + "IIIBBH", data, o)
            if shndx == 0 or name == 0:   # undefined, or the null symbol
                continue
            end = data.index(b"\0", str_off + name)
            names.add(data[str_off + name:end].decode("latin-1"))
    return names


def _libraries(artifact: Path):
    """(label, bytes) for each native library an Android artifact holds."""
    if artifact.suffix == ".apk":
        with zipfile.ZipFile(artifact) as z:
            members = sorted(n for n in z.namelist() if re.fullmatch(r"lib/[^/]+/[^/]+\.so", n))
            return [("%s: %s" % (artifact.name, n), z.read(n)) for n in members]
    if artifact.is_dir():
        return [(str(p.relative_to(artifact.parent)), p.read_bytes()) for p in sorted(artifact.glob("lib/*/*.so"))]
    return [(str(artifact), artifact.read_bytes())]


# ── the checks ──────────────────────────────────────────────────────────────────────────
def check_exports(label: str, data: bytes):
    lib = android_exports.BY_FILE.get(label.rsplit("/", 1)[-1].rsplit(": ", 1)[-1])
    if lib is None:
        return FAIL, "no export list for this library in scripts/android_exports.py"
    exported = elf_defined_dynamic_symbols(data)
    problems = android_exports.check(lib, exported)
    if problems:
        return FAIL, "; ".join(problems)
    return PASS, "%d exported, all in the list, %d required present" % (len(exported), len(android_exports.required(lib)))


def check_no_build_paths(data: bytes):
    found = []
    for m in _SOURCE_PATH.finditer(data):
        path = m.group(0)
        if not any(re.match(prefix, path) for prefix, _ in TOOLCHAIN_PATHS):
            found.append(path.decode("latin-1"))
    found = sorted(set(found))
    if found:
        return FAIL, "%d absolute source paths: %s%s" % (len(found), ", ".join(found[:5]), " ..." if len(found) > 5 else "")
    return PASS, "no absolute source path outside the toolchain's own"


def check_no_self_tests(data: bytes):
    present = [s.decode() for s in self_test_strings() if s in data]
    if present:
        return FAIL, "memory/pooltest.cc is linked in (%d of its strings, e.g. \"%s\"): configure with WF_SELF_TESTS=OFF" % (
            len(present), present[0])
    if NO_SELF_TESTS_MARKER not in data:
        return FAIL, "the WF_SELF_TESTS=OFF message of game/main.cc is absent: this is not a build without self-tests"
    return PASS, "built with WF_SELF_TESTS=OFF"


def check_no_foreign_shader(data: bytes):
    present = [t.decode() for t in FOREIGN_SHADER_TOKENS if t in data]
    if present:
        return FAIL, "Metal shader source in a GL build: " + ", ".join(present)
    return PASS, "no Metal shader source"


def check_container_build(wasm: Path, data: bytes):
    stamp_path = wasm.parent / "wf-build-stamp.json"
    if not stamp_path.is_file():
        return FAIL, "no %s: build with `task build-web` (scripts/build-web-container.sh)" % stamp_path.name
    try:
        stamp = json.loads(stamp_path.read_text())
    except ValueError as error:
        return FAIL, "%s does not parse: %s" % (stamp_path.name, error)
    if not stamp.get("container"):
        return FAIL, "the stamp does not say the build ran in the container"
    if stamp.get("wasm_sha256") != hashlib.sha256(data).hexdigest():
        return FAIL, "the stamp names another wf_game.wasm (rebuilt outside `task build-web`?)"
    return PASS, "%s, emcc %s, rustc %s" % (stamp.get("image", "?"), stamp.get("emcc", "?"), stamp.get("rustc", "?"))


def check_apk_container_build(apk: Path):
    """The stamp Gradle packs into every release variant (android/build.gradle.kts, WfBuildStamp)."""
    with zipfile.ZipFile(apk) as z:
        try:
            stamp = json.loads(z.read(APK_STAMP))
        except KeyError:
            return FAIL, "no %s: build it with scripts/android-gradle.sh, or the APK's task" % APK_STAMP
        except ValueError as error:
            return FAIL, "%s does not parse: %s" % (APK_STAMP, error)
    if not isinstance(stamp, dict) or stamp.get("container") is not True:
        return FAIL, "built outside the container: use scripts/android-gradle.sh, or the APK's task"
    return PASS, "%s, ndk %s, jdk %s" % (stamp.get("image", "?"), stamp.get("ndk", "?"), stamp.get("jdk", "?"))


def check_binary(artifact: Path) -> list[tuple[str, str, str, str]]:
    rows = []
    shown = str(artifact)
    if not artifact.exists():
        return [(FAIL, "artifact", shown, "missing: build it first")]
    if artifact.suffix == ".wasm":
        data = artifact.read_bytes()
        verdict, detail = check_container_build(artifact, data)
        rows.append((verdict, "container-build", shown, detail))
        for name, check in (("no-self-tests", check_no_self_tests), ("no-build-paths", check_no_build_paths),
                            ("no-foreign-shader", check_no_foreign_shader)):
            verdict, detail = check(data)
            rows.append((verdict, name, shown, detail))
        return rows
    if artifact.suffix == ".apk":
        try:
            verdict, detail = check_apk_container_build(artifact)
        except zipfile.BadZipFile as error:
            return [(FAIL, "artifact", shown, "not a readable APK: %s" % error)]
        rows.append((verdict, "container-build", shown, detail))
    libs = _libraries(artifact)
    if not libs:
        return rows + [(FAIL, "artifact", shown, "holds no lib/<abi>/*.so")]
    for label, data in libs:
        try:
            verdict, detail = check_exports(label, data)
        except (ValueError, struct.error) as error:
            verdict, detail = FAIL, "cannot read the symbol table: %s" % error
        rows.append((verdict, "exports", label, detail))
        for name, check in (("no-self-tests", check_no_self_tests), ("no-build-paths", check_no_build_paths),
                            ("no-foreign-shader", check_no_foreign_shader)):
            verdict, detail = check(data)
            rows.append((verdict, name, label, detail))
    return rows


_LOG_LINE = re.compile(r"^(out|err) (\d+) (.*)$")


def check_output(log: Path) -> list[tuple[str, str, str, str]]:
    shown = str(log)
    if not log.is_file():
        return [(FAIL, "quiet-run", shown, "missing: run scripts/wasm-size/smoke.sh first")]
    unknown, late, total = [], [], 0
    for raw in log.read_text(errors="replace").splitlines():
        m = _LOG_LINE.match(raw)
        if not m:
            return [(FAIL, "quiet-run", shown, "not a smoke.js console log (line %r)" % raw[:60])]
        total += 1
        frame, text = int(m.group(2)), m.group(3)
        if any(re.search(pattern, text) for pattern, _ in BROWSER_NOTICES):
            continue
        if not any(re.search(pattern, text) for pattern, _ in ALLOWED_OUTPUT):
            unknown.append(text)
        if frame > STARTUP_FRAMES:   # allowed or not: nothing prints once the engine is running
            late.append("frame %d: %s" % (frame, text))
    problems = []
    if unknown:
        shapes = sorted({re.sub(r"\d+(\.\d+)?", "N", t)[:70] for t in unknown})
        problems.append("%d lines not on the allow-list (%d kinds): %s%s" % (
            len(unknown), len(shapes), " | ".join(shapes[:5]), " ..." if len(shapes) > 5 else ""))
    if late:
        problems.append("%d lines after frame %d: %s" % (len(late), STARTUP_FRAMES, late[0][:90]))
    if problems:
        return [(FAIL, "quiet-run", shown, "; ".join(problems))]
    return [(PASS, "quiet-run", shown, "%d lines, all on the allow-list, none after frame %d" % (total, STARTUP_FRAMES))]


# ── output ──────────────────────────────────────────────────────────────────────────────
def table(rows) -> str:
    use_colour = sys.stdout.isatty()
    width_check = max([len(r[1]) for r in rows] + [5])
    width_artifact = min(max([len(r[2]) for r in rows] + [8]), 64)
    lines = []
    for verdict, check, artifact, detail in rows:
        word = verdict
        if use_colour:
            word = ("\033[38;2;46;160;67m" if verdict == PASS else "\033[1;38;2;248;81;73m") + verdict + "\033[0m"
        if len(artifact) > width_artifact:
            artifact = "…" + artifact[-(width_artifact - 1):]
        lines.append("%s  %-*s  %-*s  %s" % (word, width_check, check, width_artifact, artifact, detail))
    failed = sum(1 for r in rows if r[0] != PASS)
    lines.append("")
    lines.append("release gate: %d check%s, %d PASS, %d FAIL" % (
        len(rows), "" if len(rows) == 1 else "s", len(rows) - failed, failed))
    return "\n".join(lines)


def main(argv: list[str]) -> int:
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0 if argv else 2
    command, args = argv[0], argv[1:]
    results = None
    if "--results" in args:
        i = args.index("--results")
        if i + 1 >= len(args):
            print("release-gate: --results needs a file", file=sys.stderr)
            return 2
        results = Path(args[i + 1])
        del args[i:i + 2]
    if any(a in ("-h", "--help") for a in args):
        print(__doc__)
        return 0
    set_aside = "--set-aside" in args
    args = [a for a in args if a != "--set-aside"]
    moved = []
    if command == "summary":
        if len(args) != 1 or not Path(args[0]).is_file():
            print("release-gate: summary needs one results file", file=sys.stderr)
            return 2
        rows = [tuple(line.split("\t", 3)) for line in Path(args[0]).read_text().splitlines() if line]
        if not rows:
            rows = [(FAIL, "artifact", args[0], "no check ran")]
    elif command in ("binary", "output") and args:
        rows = []
        for a in args:
            found = check_binary(Path(a)) if command == "binary" else check_output(Path(a))
            rows += found
            if set_aside and command == "binary" and Path(a).is_file():
                aside = Path(a + SET_ASIDE_SUFFIX)
                if any(r[0] != PASS for r in found):
                    Path(a).replace(aside)
                    moved.append(aside)
                else:
                    aside.unlink(missing_ok=True)   # the copy an earlier failed build left
        if results is not None:
            with results.open("a") as f:
                for row in rows:
                    f.write("\t".join(row) + "\n")
    else:
        print(__doc__, file=sys.stderr)
        return 2
    print(table(rows))
    for aside in moved:
        print("release gate: set aside as %s" % aside)
    return 0 if all(r[0] == PASS for r in rows) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
