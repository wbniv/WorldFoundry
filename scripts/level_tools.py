#!/usr/bin/env python3
"""Put the level tools in this checkout, compiling each version of them only once per machine.

    python3 scripts/level_tools.py                 # every level tool
    python3 scripts/level_tools.py cdpack-rs       # only the named ones
    python3 scripts/level_tools.py --list          # what is stored, and what this checkout needs
    python3 scripts/level_tools.py --export DIR    # copy only the tools' source, for the image build

Builds use the tools at wftools/<crate>/target/release/<tool>. This fills those paths from a store
shared by every checkout, keyed by the tool's source, the compiler and the Linux version. When the
store has no copy, the tool is compiled here and the result is stored. Run it where the tools will
run: a container's copy and the host's are different keys, so neither gets the other's binary.

The store is WF_LEVEL_TOOLS_STORE, by default ~/.cache/wf-level-tools;
scripts/in-linux-container.sh mounts the host's store and sets it. The Blender image also holds the
versions it was built with (WF_LEVEL_TOOLS_IMAGE, read-only), used when the store has no copy.
Deleting the store is safe.
WF_LEVEL_TOOLS_STORE=off compiles in place, as before. Copies unused for 60 days are removed.
Plan: docs/plans/2026-12-31-shared-level-tools.md
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import time
import tomllib

ROOT = Path(__file__).resolve().parents[1]
# crate directory under wftools/ -> the files a build of it leaves for others to use
TOOLS = {
    "iffcomp-rs": ["target/release/iffcomp"],
    "levcomp-rs": ["target/release/levcomp"],
    "textile-rs": ["target/release/textile"],
    "cdpack-rs": ["target/release/cdpack"],
    "oas2oad-rs": ["target/release/oas2oad"],
    "wf_attr_edit": ["target/release/catalog", "target/release/libwf_attr_edit.so",
                     "target/release/libwf_attr_edit.a"],
    "wf_py": ["target/release/libwf_core.so"],
    "prep": ["prep"],
}
PREP_HEADERS = ("pigsys", "cpplib", "streams")  # wftools/prep/build.sh compiles against these
KEEP_DAYS = 60
FORMAT = "1"  # change it to retire every stored copy
OUTSIDE = re.compile(r'include(?:_str|_bytes)?!\(\s*"((?:\.\./)+[^"]+)"')


def closure(crate):
    """The crate and every crate it uses by path, sorted."""
    seen, todo = set(), [(ROOT / "wftools" / crate).resolve()]
    while todo:
        folder = todo.pop()
        if folder in seen:
            continue
        seen.add(folder)
        manifest = tomllib.loads((folder / "Cargo.toml").read_text())
        for table in [manifest, *manifest.get("target", {}).values()]:
            for kind in ("dependencies", "build-dependencies", "dev-dependencies"):
                for value in table.get(kind, {}).values():
                    if isinstance(value, dict) and "path" in value:
                        todo.append((folder / value["path"]).resolve())
    return sorted(seen)


def sources(tool):
    """Every file whose content decides what the build of TOOL makes."""
    if tool == "prep":
        folder = ROOT / "wftools/prep"
        found = [p for p in folder.rglob("*") if p.is_file() and p != folder / "prep"
                 and p.suffix in (".cc", ".c", ".hp", ".h", ".hpi", ".inc", ".sh", ".y", ".l")]
        for name in PREP_HEADERS:
            found += [p for p in (ROOT / "wfsource/source" / name).rglob("*") if p.suffix in (".hp", ".h", ".hpi", ".inc")]
        return sorted(found)
    found = set()
    for folder in closure(tool):
        found |= {p for p in (folder / "Cargo.toml", folder / "build.rs") if p.is_file()}
        for p in (folder / "src").rglob("*"):
            if not p.is_file():
                continue
            found.add(p)
            if p.suffix == ".rs":
                for rel in OUTSIDE.findall(p.read_text()):
                    outside = (p.parent / rel).resolve()
                    if outside.is_file():
                        found.add(outside)
    found.add(ROOT / "wftools" / tool / "Cargo.lock")
    return sorted(found)


def compiler(tool):
    command = ["g++", "--version"] if tool == "prep" else ["rustc", "-vV"]
    return subprocess.run(command, check=True, capture_output=True, text=True).stdout


def linux():
    release = platform.freedesktop_os_release()
    return "%s %s %s" % (release.get("ID"), release.get("VERSION_ID"), platform.machine())


def key(tool):
    digest = hashlib.sha256()
    for part in (FORMAT, tool, linux(), compiler(tool), os.environ.get("RUSTFLAGS", "")):
        digest.update(part.encode() + b"\0")
    for path in sources(tool):
        digest.update(str(path.relative_to(ROOT)).encode() + b"\0" + hashlib.sha256(path.read_bytes()).digest())
    return digest.hexdigest()[:24]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def place(source, target):
    """Copy SOURCE over TARGET in one step, so a build already running the old file keeps it."""
    target.parent.mkdir(parents=True, exist_ok=True)
    handle, name = tempfile.mkstemp(dir=target.parent, prefix="." + target.name)
    os.close(handle)
    try:
        shutil.copyfile(source, name)
        os.chmod(name, 0o755)
        os.replace(name, target)
    except BaseException:
        Path(name).unlink(missing_ok=True)
        raise


def compile_tool(tool):
    folder = ROOT / "wftools" / tool
    if tool == "prep":
        done = subprocess.run(["bash", str(folder / "build.sh")], capture_output=True, text=True)
        if done.returncode:
            sys.stderr.write(done.stdout + done.stderr)
            raise SystemExit("level-tools: prep did not compile")
        return
    # An inherited CARGO_TARGET_DIR would put the tool where nothing looks for it.
    env = {k: v for k, v in os.environ.items() if k != "CARGO_TARGET_DIR"}
    if subprocess.run(["cargo", "build", "--quiet", "--release", "--locked",
                       "--manifest-path", str(folder / "Cargo.toml")], env=env).returncode:
        raise SystemExit("level-tools: %s did not compile" % tool)


def stored(entry, names):
    """The entry's files if it is complete and undamaged, else None."""
    try:
        listed = json.loads((entry / "files.json").read_text())
        files = {name: entry / Path(name).name for name in names}
        if all(sha(path) == listed[name] for name, path in files.items()):
            return files
    except (OSError, ValueError, KeyError):
        pass
    return None


def save(entry, folder, names):
    entry.parent.mkdir(parents=True, exist_ok=True)
    part = Path(tempfile.mkdtemp(dir=entry.parent, prefix=".part-"))
    try:
        for name in names:
            shutil.copyfile(folder / name, part / Path(name).name)
        (part / "files.json").write_text(json.dumps({n: sha(part / Path(n).name) for n in names}, indent=1))
        part.chmod(0o755)
        if entry.exists():  # damaged, or another checkout stored the same version first
            if stored(entry, names):
                return
            shutil.rmtree(entry)
        try:
            part.rename(entry)
        except OSError:
            if not stored(entry, names):
                raise
    finally:
        shutil.rmtree(part, ignore_errors=True)


def export(target, tools):
    """Copy this script and every source file of TOOLS under TARGET, at their paths in the checkout."""
    for path in {Path(__file__).resolve(), *(p for tool in tools for p in sources(tool))}:
        copy = target / path.relative_to(ROOT)
        copy.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, copy)


def ensure(tool, store, image=None):
    """Put TOOL in place; returns 'in place', 'from the store', 'from the image' or 'compiled'."""
    folder, names = ROOT / "wftools" / tool, TOOLS[tool]
    if store is None:
        compile_tool(tool)
        return "compiled"
    wanted = key(tool)
    entry = store / tool / wanted
    files, origin = stored(entry, names), "from the store"
    if files:
        os.utime(entry)
    elif image:
        files, origin = stored(image / tool / wanted, names), "from the image"
    if files is None:
        compile_tool(tool)
        if key(tool) == wanted:  # the source did not change while it compiled
            save(entry, folder, names)
        return "compiled"
    changed = [n for n, p in files.items() if not (folder / n).is_file() or sha(folder / n) != sha(p)]
    for name in changed:
        place(files[name], folder / name)
    return origin if changed else "in place"


def prune(store):
    limit = time.time() - KEEP_DAYS * 86400
    for entry in store.glob("*/*"):
        if entry.is_dir() and entry.stat().st_mtime < limit:
            shutil.rmtree(entry, ignore_errors=True)


def store_path():
    value = os.environ.get("WF_LEVEL_TOOLS_STORE", "")
    if value == "off":
        return None
    return Path(value) if value else Path.home() / ".cache/wf-level-tools"


def image_path():
    value = os.environ.get("WF_LEVEL_TOOLS_IMAGE", "")
    return Path(value) if value else None


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("tools", nargs="*", metavar="TOOL", help="any of: " + ", ".join(TOOLS))
    parser.add_argument("--list", action="store_true", help="show the store and this checkout's versions; change nothing")
    parser.add_argument("--export", type=Path, metavar="DIR", help="copy the tools' source to DIR; change nothing else")
    args = parser.parse_args()
    unknown = [t for t in args.tools if t not in TOOLS]
    if unknown:
        parser.error("unknown tool %s; the tools are %s" % (", ".join(unknown), ", ".join(TOOLS)))
    store, image, tools = store_path(), image_path(), args.tools or list(TOOLS)
    if args.export:
        export(args.export, tools)
        return
    if args.list:
        print("store: %s (%s)" % (store or "off", linux()))
        for tool in tools:
            wanted = key(tool)
            state = next((name for name, base in (("stored", store), ("in image", image))
                          if base and stored(base / tool / wanted, TOOLS[tool])), "not stored")
            kept = len([p for p in (store / tool).glob("*") if not p.name.startswith(".")]) if store else 0
            print("%-13s %s  %-10s  %d kept" % (tool, wanted, state, kept))
        return
    results = {}
    for tool in tools:
        results.setdefault(ensure(tool, store, image), []).append(tool)
    if store and store.is_dir():
        prune(store)
    for state in ("compiled", "from the store", "from the image"):
        if state in results:
            print("level-tools: %s: %s" % (state, ", ".join(results[state])), file=sys.stderr)


if __name__ == "__main__":
    main()
