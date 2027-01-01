#!/usr/bin/env python3
"""blend.py: make a level's Blender scene when it is missing or out of date, then open it in Blender.

    task blend                      list the levels and whether each scene is ready
    task blend -- NAME              make it if needed, then open it (part of a name is enough)
    task blend -- NAME --no-open    only make it
    task blend -- NAME --fresh      make it again even if it looks up to date
    task blend -- --all             make every one that needs it, open none

The level's own build runs in the Blender image, on a scratch copy of its folder, and stops at the
point where it would export the level (wftools/wf_blender/scene_file.py). The rest of wflevels/ and
docs/ are read-only meanwhile, so no level file in this checkout changes. Scenes are kept in
build-docker/blend/, each with a .json that records the files it was made from.

Editing a scene in Blender does not change the level: the level's script is its source. A scene you
saved over is kept under a dated name before a new one takes its place.

Exit: 0 done; 1 a scene could not be made or opened; 2 usage error.
"""
from __future__ import annotations

import argparse
import difflib
import fcntl
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import level_producers as lp  # noqa: E402

ROOT = lp.ROOT
OUT = ROOT / "build-docker" / "blend"
SAVED = 86                       # scene_file.SAVED
TIMEOUT = 900
JOBS = 3                         # scenes made at once by --all

# Blender files that are sources themselves: opened as they are.
SOURCES = {
    "baseline": "wflevels/baseline/baseline.blend",
    "aquarium_cichlid": "wflevels/aquarium_cichlid/cichlid.blend",
    "aquarium_sea_stars-assets": "wflevels/aquarium_sea_stars/sea_stars_assets.blend",
    "crabs-placement": "wflevels/crabs/placement.blend",
    "cuckoo_village_assets": "wflevels/cuckoo_village_assets/village_assets.blend",
    "discus_asset": "wflevels/discus_asset/discus.blend",
    "faery_garden-planting": "wflevels/faery_garden/planting.blend",
    "hour_tree-art": "wflevels/hour_tree/hour_tree_art.blend",
    "walden_duck_assets": "wflevels/walden_duck_assets/walden-ducks.blend",
}
# Levels whose roster script runs Blender itself rather than through a build.sh.
RECIPES = {
    "aquarium": "blender --background --python-exit-code 1 --python wflevels/aquarium/blender_create_aquarium.py",
}
# Folders a recipe writes to besides its own.
ALSO_WRITES = {"cuckoo_village": ["cuckoo_village_layout"]}
# Levels with a build script that no scene can be made from, and why.
NO_SCENE = {
    "flag_spike": "it is an experiment that builds several levels at once",
    "tide_spike": "it is an experiment that builds several levels at once",
}
# Written as text by a script, without Blender.
TEXT = ("snowgoons", "seahorse_grid", "style_")


class Failed(Exception):
    pass


def paint(code: str, text: str) -> str:
    return f"\033[{code}m{text}\033[0m" if sys.stdout.isatty() and not os.environ.get("NO_COLOR") else text


def say(mark: str, text: str) -> None:
    code = {"✓": "38;2;63;160;95", "!": "38;2;190;140;30", "✗": "38;2;205;80;65"}.get(mark)
    print(f"{paint(code, mark)} {text}" if code else f"{mark}{text}", flush=True)


def title(level: str) -> str:
    return level.replace("_", " ").replace("-", " ").title()


def size(path: Path) -> str:
    return f"{path.stat().st_size / 1e6:.1f} MB"


def sha(path: Path) -> str:
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


# ── What there is ──────────────────────────────────────────────────────────────────────
def recipes(root: Path) -> dict[str, dict]:
    """level -> {"script": the bash lines to run in the Blender image, "env": [...], "name": ...}"""
    out: dict[str, dict] = {}
    for prod in lp.producers(root):
        for level in prod["levels"]:
            if level in SOURCES or level in NO_SCENE or level.startswith(TEXT):
                continue
            if level in RECIPES:
                script = RECIPES[level]
            elif (root / f"wflevels/{level}/build.sh").is_file():
                script = f"bash wflevels/{level}/build.sh"
            elif prod["command"][:3] == ["scripts/in-linux-container.sh", "bash", "-c"]:
                script = prod["command"][3]
            else:
                continue
            if "blender" in script or "python3" in script or "build.sh" in script:
                out[level] = {"script": script}
    return out


def find(name: str, names: list[str]) -> str:
    """The one level NAME means. Raises Failed with what to type instead."""
    key = re.sub(r"[\s-]+", "_", name.strip().lower())
    flat = {n: n.replace("-", "_").lower() for n in names}
    exact = [n for n in names if name == n] or [n for n in names if flat[n] == key]
    if exact:
        return exact[0]
    part = [n for n in names if key in flat[n]]
    if len(part) == 1:
        return part[0]
    if part:
        raise Failed(f'"{name}" matches {len(part)} levels:\n' + "\n".join(f"  {n}" for n in part))
    words = [n for n in names if set(key.split("_")) & set(flat[n].split("_"))]
    near = difflib.get_close_matches(key, list(flat.values()), 3, 0.6)
    guess = list(dict.fromkeys([n for n in names if flat[n] in near] + words))[:3]
    raise Failed(f'No level matches "{name}".' + ("\n  Did you mean " + " or ".join(guess) + "?" if guess else
                                                 "\n  task blend lists them all."))


# ── Is it up to date? ──────────────────────────────────────────────────────────────────
def fixed_inputs(root: Path, level: str) -> set[str]:
    """Files that shape a scene without being seen by the running script: what runs before it."""
    folder = root / "wflevels" / level
    own = {str(p.relative_to(root)) for p in folder.glob("*") if p.suffix in (".py", ".sh") and p.is_file()}
    return own | {"wftools/wf_blender/scene_file.py"}


def named_files(root: Path, files) -> set[str]:
    """Data files that the given scripts name, beside themselves or from wflevels/ or the root. Blender
    itself reads pictures and .blend libraries, which the running script's record can miss."""
    found = set()
    for script in files:
        if not script.endswith((".py", ".sh")):
            continue
        folder = (root / script).parent
        for name in set(re.findall(r"""['"/]?([\w./-]+\.(?:png|jpe?g|tga|blend|json|csv|fth|ttf|otf))\b""",
                                   (root / script).read_text(errors="replace"))):
            for base in (folder, folder.parent, root):
                if (base / name).is_file() and root in (base / name).resolve().parents:
                    found.add(str((base / name).resolve().relative_to(root)))
                    break
    return found


def fingerprint(root: Path, files) -> dict[str, str]:
    return {f: sha(root / f) if (root / f).is_file() else "missing" for f in sorted(files)}


def read_record(level: str) -> dict:
    try:
        return json.loads((OUT / f"{level}.json").read_text())
    except (OSError, ValueError):
        return {}


def state(root: Path, level: str) -> tuple[str, dict]:
    """missing, stale, ready or edited (edited and otherwise up to date), with the record."""
    record = read_record(level)
    scene = OUT / f"{level}.blend"
    if not scene.is_file() or not record:
        return "missing", record
    inputs = record["inputs"]
    now = fingerprint(root, set(inputs) | fixed_inputs(root, level))
    if record.get("unsettled") or now != inputs:
        return "stale", record
    return ("edited" if is_edited(level, record) else "ready"), record


def is_edited(level: str, record: dict) -> bool:
    scene = OUT / f"{level}.blend"
    seen = scene.stat()
    if [seen.st_mtime_ns, seen.st_size] == record.get("stat"):
        return False
    return sha(scene) != record.get("sha256")


# ── Make it ────────────────────────────────────────────────────────────────────────────
def known_files(root: Path, files: list[str]) -> set[str]:
    """Those Git tracks, or would: built files are not inputs."""
    asked = [f for f in files if (root / f).is_file()]
    if not asked:
        return set()
    ignored = subprocess.run(["git", "check-ignore", "-z", "--stdin"], cwd=root, input="\0".join(asked),
                             capture_output=True, text=True)
    return set(asked) - set(ignored.stdout.split("\0"))


def reason(log: Path) -> str:
    """The error, and the script line it came from."""
    text = log.read_text(errors="replace")
    errors = [l.strip() for l in text.splitlines()
              if re.match(r"^\s*(\w+\.)*\w*(Error|Exception|Interrupt|Exit)\b.*", l) or re.match(r"^\s*(Error|error):", l)]
    where = re.findall(r'File "(?:/src/)?((?:wflevels|scripts|wftools)[^"]*)", line (\d+)', text)
    last = errors[-1] if errors else (text.strip().splitlines() or ["no output"])[-1].strip()
    return last[:200] + (f" ({Path(where[-1][0]).name}:{where[-1][1]})" if where and errors else "")


def copy_folders(root: Path, level: str, script: str, scratch: Path) -> list[str]:
    """Scratch copies of the folders the recipe writes to, as container mounts over a read-only wflevels/ and
    docs/. The field definitions are copied too: some recipes compile their own."""
    folders = {level, *ALSO_WRITES.get(level, ())} | set(re.findall(r"wflevels/([A-Za-z0-9_.-]+)/", script))
    mounts = [f"{root}/wflevels:/src/wflevels:ro"]
    if (root / "docs").is_dir():
        mounts.append(f"{root}/docs:/src/docs:ro")
    if (root / "wfsource/source/oas").is_dir():
        shutil.copytree(root / "wfsource/source/oas", scratch / "-oas", symlinks=True)
        mounts.append(f"{scratch / '-oas'}:/src/wfsource/source/oas")
    for name in sorted(folders):
        if (root / "wflevels" / name).is_dir():
            shutil.copytree(root / "wflevels" / name, scratch / name, symlinks=True,
                            ignore=shutil.ignore_patterns("__pycache__", "*.blend1"))
            mounts.append(f"{scratch / name}:/src/wflevels/{name}")
    (scratch / "-build").mkdir()
    (root / "build").mkdir(exist_ok=True)
    mounts.append(f"{scratch / '-build'}:/src/build")
    return mounts


def container(root: Path, level: str, script: str, scene: Path, mounts: list[str], log: Path) -> int | str:
    label = f"org.wbniv.blend={level}-{os.getpid()}"
    env = dict(os.environ, WF_CONTAINER_IMAGE="blender", WF_CONTAINER_NETWORK="host",
               WF_CONTAINER_MOUNTS=" ".join(mounts), WF_CONTAINER_LABELS=label,
               WF_CONTAINER_MEMORY=os.environ.get("WF_CONTAINER_MEMORY", "8g"),
               WF_CONTAINER_ENV=f"CARGO_HOME=/build/cargo-home PYTHONDONTWRITEBYTECODE=1 WF_SCENE_FILE=/src/{scene.relative_to(root)}")
    with open(log, "w") as f:
        proc = subprocess.Popen(["scripts/in-linux-container.sh", "bash", "-c", "set -euo pipefail\n" + script],
                                cwd=root, env=env, stdout=f, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
        try:
            return proc.wait(timeout=TIMEOUT)
        except BaseException as stop:
            ids = subprocess.run(["docker", "ps", "-q", "--filter", f"label={label}"], capture_output=True, text=True).stdout.split()
            if ids:
                subprocess.run(["docker", "kill", *ids], capture_output=True)
            proc.wait()
            if isinstance(stop, subprocess.TimeoutExpired):
                return "timeout"
            raise


def make(root: Path, level: str, script: str, run=container) -> tuple[Path, Path | None]:
    """Make LEVEL's scene. Returns (the scene, your edited copy if there was one). The old scene stays
    in place unless a new one was saved."""
    (OUT / "logs").mkdir(parents=True, exist_ok=True)
    scene, fresh = OUT / f"{level}.blend", OUT / f".{level}.new.blend"
    listing, log = Path(f"{fresh}.json"), OUT / "logs" / f"{level}.log"
    scratch = OUT / ".scratch" / f"{level}-{os.getpid()}"
    with open(OUT / f".{level}.lock", "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        try:
            shutil.rmtree(scratch, ignore_errors=True)
            scratch.mkdir(parents=True)
            fresh.unlink(missing_ok=True)
            listing.unlink(missing_ok=True)
            start, clock = time.time(), time.monotonic()
            mounts = copy_folders(root, level, script, scratch)
            if level.startswith("condo_"):
                source = Path(os.path.expanduser("~/docs/aircon"))      # the surveyed units, outside the repository
                if not source.is_dir():
                    raise Failed(f"{title(level)} is made from {source}/, which this PC does not have.")
                mounts.append(f"{source}:{source}:ro")
            code = run(root, level, script, fresh, mounts, log)
            if not (fresh.is_file() and listing.is_file()):
                why = f"stopped after {TIMEOUT // 60} minutes" if code == "timeout" else reason(log)
                if code == 0:
                    why = "it finished without exporting a scene from Blender"
                raise Failed(f"{title(level)}'s script failed." + (" The old scene is untouched." if scene.is_file() else "")
                             + f"\n  {why}\n  Full log: {log.relative_to(root)}")
            read = set(json.loads(listing.read_text()))
            levels = [f for f in read | fixed_inputs(root, level) if f.startswith("wflevels/") and (root / f).is_file()]
            read = known_files(root, sorted(read | named_files(root, levels)))
            # A file the run wrote itself before reading it is not an input.
            read = {f for f in read if not ((c := scratch / Path(*Path(f).parts[1:])).is_file() and f.startswith("wflevels/")
                                            and c.stat().st_mtime > start)}
            files = read | fixed_inputs(root, level)
            record = {"made": datetime.now().astimezone().isoformat(timespec="seconds"),
                      "seconds": round(time.monotonic() - clock, 1), "sha256": sha(fresh),
                      "inputs": fingerprint(root, files)}
            if any((root / f).is_file() and (root / f).stat().st_mtime > start for f in files):
                record["unsettled"] = True        # a source changed during the run
            kept = None
            old = read_record(level)
            if scene.is_file() and old and is_edited(level, old):
                stamp = datetime.fromtimestamp(scene.stat().st_mtime).strftime("%Y-%m-%d-%H%M%S")
                kept = OUT / f"{level}-edited-{stamp}.blend"
                os.rename(scene, kept)
            os.replace(fresh, scene)
            seen = scene.stat()
            record["stat"] = [seen.st_mtime_ns, seen.st_size]
            (OUT / f"{level}.json").write_text(json.dumps(record, indent=1) + "\n")
            return scene, kept
        finally:
            shutil.rmtree(scratch, ignore_errors=True)
            fresh.unlink(missing_ok=True)
            listing.unlink(missing_ok=True)


# Shows the World Foundry fields of a selected object, with this checkout's add-on, in this window only.
ADDON = ("import sys\n"
         "if 'wf_blender' not in sys.modules:\n"
         "    sys.path.insert(0, {wftools!r})\n"
         "    import wf_blender\n"
         "    wf_blender.register()\n")


def open_in_blender(path: Path) -> None:
    blender = shutil.which("blender")
    if not blender:
        raise Failed(f"Blender is not installed on this PC. The scene is at {path.relative_to(ROOT)}")
    if not (os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")):
        raise Failed(f"There is no screen to open Blender on. The scene is at {path.relative_to(ROOT)}")
    (OUT / "logs").mkdir(parents=True, exist_ok=True)
    with open(OUT / "logs" / "blender-window.log", "w") as f:
        subprocess.Popen([blender, str(path), "--python-expr", ADDON.format(wftools=str(ROOT / "wftools"))], stdout=f, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                         start_new_session=True)
    say("✓", "Opening in Blender")


def when(record: dict) -> str:
    return datetime.fromisoformat(record["made"]).strftime("%Y-%m-%d %H:%M")


def ready(root: Path, level: str, script: str, fresh: bool = False) -> Path:
    """LEVEL's scene, made if it has to be."""
    status, record = state(root, level)
    scene = OUT / f"{level}.blend"
    if status in ("ready", "edited") and not fresh:
        say("✓", f"{level} is up to date (made {when(record)})" + (", with your changes" if status == "edited" else ""))
        return scene
    print(paint("2", f"Making the Blender scene for {title(level)}…"), flush=True)
    scene, kept = make(root, level, script)
    if kept:
        say("!", f"You had edited the old scene. Your copy is kept as\n  {kept.relative_to(root)}")
    say("✓", f"{scene.relative_to(root)}  {size(scene)}, {read_record(level)['seconds']:.0f} s")
    return scene


def show_list(root: Path, made: dict) -> None:
    names = sorted([*made, *SOURCES])
    wide = max(map(len, names)) + 2
    words = {"ready": ("●", "ready"), "edited": ("●", "ready, edited"), "stale": ("◐", "out of date"), "missing": ("○", "not made yet")}
    for name in names:
        if name in SOURCES:
            print(f"  ◆ {name:<{wide}}source file, opens as it is")
            continue
        status, record = state(root, name)
        mark, word = words[status]
        print(f"  {mark} {name:<{wide}}{word:<15}{when(record) if record else ''}".rstrip())
    print("\n  task blend -- NAME     make if needed, then open\n  task blend -- --all    make every one, open none")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="task blend --", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("name", nargs="*", help="a level, or part of its name")
    ap.add_argument("--no-open", action="store_true")
    ap.add_argument("--fresh", action="store_true")
    ap.add_argument("--all", action="store_true")
    args = ap.parse_args(argv)
    if args.all and args.name:
        ap.error("give a name or --all, not both")
    made = recipes(ROOT)
    try:
        if args.all:
            failed = []

            def one(level: str) -> None:
                try:
                    ready(ROOT, level, made[level]["script"], args.fresh)
                except Failed as e:
                    say("✗", str(e))
                    failed.append(level)

            with ThreadPoolExecutor(JOBS) as pool:
                list(pool.map(one, sorted(made)))
            print(f"\n{len(made) - len(failed)} of {len(made)} scenes are ready in {OUT.relative_to(ROOT)}/")
            if failed:
                say("✗", "Not made: " + ", ".join(sorted(failed)))
            return 1 if failed else 0
        if not args.name:
            show_list(ROOT, made)
            return 0
        name = "_".join(args.name)
        text = [n for n in lp.committed_levs(ROOT) if n not in made and n not in SOURCES and n not in NO_SCENE]
        level = find(name, [*made, *SOURCES, *text, *NO_SCENE])
        if level in NO_SCENE:
            raise Failed(f"{level} has no Blender scene to open: {NO_SCENE[level]}.")
        if level in text:
            raise Failed(f"{level} has no Blender script: it exists only as\n  a text level, wflevels/{level}/{level}.lev.")
        scene = ROOT / SOURCES[level] if level in SOURCES else ready(ROOT, level, made[level]["script"], args.fresh)
        if not args.no_open:
            open_in_blender(scene)
        return 0
    except Failed as e:
        say("✗", str(e))
        return 1


if __name__ == "__main__":
    sys.exit(main())
