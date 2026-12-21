"""Relink a Unix Makefiles build of wf_game as JavaScript in a scratch directory."""

import argparse
import ctypes as c
import filecmp
import os
from pathlib import Path
import resource
import shlex
import subprocess


ROOT = Path(__file__).resolve().parents[3]
SDK = ROOT / "engine/vendor/emsdk-6.0.0"
TARGET = "wasm32-unknown-emscripten"


def lower_invokes(source, output):
    # Run LLVM's lower-invoke after Rust LTO so it also covers the standard library.
    # Use rustc's own LLVM, since the system LLVM can read a different IR version.
    sysroot = Path(subprocess.check_output(["rustc", "--print", "sysroot"], text=True).strip())
    libraries = list((sysroot / "lib").glob("libLLVM.so.22*"))
    if len(libraries) != 1:
        raise SystemExit(f"Expected rustup's LLVM 22 shared library under {sysroot}/lib")
    llvm = c.CDLL(str(libraries[0]))
    ptr, string = c.c_void_p, c.c_char_p

    def bind(name, result, *args):
        fn = getattr(llvm, "LLVM" + name)
        fn.restype, fn.argtypes = result, args
        return fn

    read = bind("CreateMemoryBufferWithContentsOfFile", c.c_int,
                string, c.POINTER(ptr), c.POINTER(string))
    parse = bind("ParseBitcode2", c.c_int, ptr, c.POINTER(ptr))
    run = bind("RunPasses", ptr, ptr, string, ptr, ptr)
    write = bind("WriteBitcodeToFile", c.c_int, ptr, string)
    buffer, module, message = ptr(), ptr(), string()
    if read(bytes(source), c.byref(buffer), c.byref(message)):
        raise SystemExit(message.value.decode())
    if parse(buffer, c.byref(module)):
        raise SystemExit(f"Cannot read Rust bitcode from {source}")
    options = bind("CreatePassBuilderOptions", ptr)()
    error = run(module, b"function(lower-invoke,simplifycfg),verify", None, options)
    if error:
        raise SystemExit(bind("GetErrorMessage", string, ptr)(error).decode())
    if write(module, bytes(output)):
        raise SystemExit(f"Cannot write {output}")


def link_command(build, work):
    recipe = build / "CMakeFiles/wf_game.dir/link.txt"
    if not recipe.exists():
        raise SystemExit(f"Missing {recipe}. Build wf_game with CMake Unix Makefiles first.")
    args = shlex.split(recipe.read_text())
    if (Path(args[0]).resolve() != (SDK / "upstream/emscripten/em++").resolve()
            or args.count("-o") != 1 or "-flto=thin" not in args):
        raise SystemExit("Expected an Emscripten 6.0.0 Release link command with ThinLTO.")
    args[args.index("-o") + 1] = str(work / "site/wf_game.html")
    # CMake sometimes puts the libraries in a response file.
    for i, arg in enumerate(args):
        if arg.startswith("@") and arg.endswith("/linkLibs.rsp"):
            args[i:i + 1] = shlex.split((build / arg[1:]).read_text())
            break
    rust = "runtime-properties/libwf_attr_edit.a"
    if args.count(rust) != 1:
        raise SystemExit(f"Expected one {rust} in {recipe}. Check the link layout.")
    args.remove(rust)
    return args + [
        "-lc", "-lcompiler_rt", str(work / "attr.o"),
        "-sWASM=0", "-sSUPPORT_LONGJMP=emscripten", "-sDISABLE_EXCEPTION_CATCHING=1",
        "-Wl,--threads=4", "-O0", "-g0", "-sASSERTIONS=0", "-Wl,--lto-O1",
        "-sBINARYEN_EXTRA_PASSES=llvm-memory-copy-fill-lowering,alignment-lowering",
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path, help="empty output directory")
    parser.add_argument("--build", type=Path, default=ROOT / "build-web")
    args = parser.parse_args()
    build, work = args.build.resolve(), args.work.resolve()
    work.mkdir(parents=True, exist_ok=True)
    if any(work.iterdir()):
        raise SystemExit(f"Choose an empty directory. {work} already has files.")
    link = link_command(build, work)
    site = work / "site"
    site.mkdir()
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    os.environ.setdefault("BINARYEN_CORES", "4")

    def run(stage, command, cwd=ROOT):
        path = work / f"{stage}.log"
        print(f"{stage} → {path}", flush=True)
        with path.open("w") as log:
            print(shlex.join(map(str, command)), file=log, flush=True)
            result = subprocess.run(command, cwd=cwd, stdout=log, stderr=subprocess.STDOUT)
        if result.returncode:
            raise SystemExit(path.read_text(errors="replace")[-2000:])

    run("cargo", [
        "cargo", "rustc", "--locked", "--offline", "--target-dir", work / "rust",
        "--target", TARGET, "--release", "--lib", "--manifest-path",
        "wftools/wf_attr_edit/Cargo.toml", "--crate-type", "staticlib",
        "--", "-Clto=fat", "-Cpanic=abort", "--emit=llvm-bc",
    ])
    bitcode, = (work / "rust" / TARGET / "release/deps").glob("wf_attr_edit-*.bc")
    lower_invokes(bitcode, work / "attr.bc")
    run("clang", [
        SDK / "upstream/bin/clang", "--target=" + TARGET, "-c", work / "attr.bc",
        "-O1", "-fno-exceptions", "-o", work / "attr.o",
    ])
    run("link", link, cwd=build)
    if list(site.glob("*.wasm")) or not (site / "wf_game.js").stat().st_size:
        raise SystemExit("Expected JavaScript output without a .wasm file.")
    if not filecmp.cmp(build / "wf_game.data", site / "wf_game.data", shallow=False):
        raise SystemExit("The preloaded files changed since the web build. Refresh it and retry.")
    print(f"Identical level data. Serve {site}")


if __name__ == "__main__":
    main()
