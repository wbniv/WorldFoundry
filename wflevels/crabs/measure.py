"""Compare individual Crabs costs on one desktop binary and level with matching starts."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "build/crabs"
GAME = ROOT / "engine/wf_game"
LEVEL = OUT / "crabs-standalone.iff"


SWITCHES = ("Rig updates", "Crab meshes", "Shore dressing", "Water layers")
CASES = {
    "baseline": {}, "no-red-rigs": {"Animated reds": 0}, "half-red-rigs": {"Animated reds": 4},
    "no-rigs": {"Rig updates": 0}, "no-crabs": {"Crab meshes": 0},
    "no-dressing": {"Shore dressing": 0}, "no-water": {"Water layers": 0},
    "pooled": {"Placement": 1}, "runtime": {"Placement": 2}, "repeat": {},
}


def measure(name, parse_only):
    settings = {"View": 0, "Layout": 0, "Scatter preview": 0, "Show framerate": 1,
                "Placement": 0, "Seed mode": 0, "Seed": 1, "Minimum gap": 6,
                "Shell pairs": 14, "Mud residents": 2, "Forest residents": 8,
                "Animated reds": 8, **dict.fromkeys(SWITCHES, 1), **CASES[name]}
    expected = (10 + settings["Animated reds"]) if settings["Rig updates"] else 0
    log = OUT / f"profile-{name}.log"
    if not parse_only:
        env = dict(
            os.environ,
            SDL_VIDEODRIVER="offscreen",
            LD_LIBRARY_PATH=str(ROOT / "engine/libs"),
            WF_REST_PORT="0",
        )
        args = [
            GAME,
            "-L" + str(LEVEL),
            "-width=1024",
            "-height=576",
            "--frame-profile",
            *(f"--property=CrabSettings.{key}={value}" for key, value in settings.items()),
        ]
        with log.open("w") as stream:
            with subprocess.Popen(
                args, env=env, cwd=ROOT / "wfsource/source/game", stdout=stream, stderr=subprocess.STDOUT
            ) as game:
                try:
                    game.wait(timeout=43)
                    raise RuntimeError(f"Game quit early, see {log}")
                except subprocess.TimeoutExpired:
                    game.terminate()
    raw = log.read_text()
    rows = []
    windows = raw.split("frame-window: ")[1:]
    if "launch-override rejected" in raw or len(windows) < 8:
        raise ValueError(f"Expected eight complete profile windows, see {log}")
    for index, part in enumerate(windows[:8]):
        start, end = map(int, re.match(r"start-ns=(\d+) end-ns=(\d+)", part).groups())
        if index == 0:
            origin = start
        if index < 2:
            continue
        frames = int(re.search(r"frame-profile: total frames=(\d+)", part)[1])
        deforms = float(re.search(r"frame-count: fish-deformations frames=\d+ mean=([\d.]+)", part)[1])
        if deforms != expected:
            raise ValueError(f"Unexpected deformation count {deforms} in {log}")
        rows.append(
            dict(
                start_s=(start - origin) / 1e9,
                end_s=(end - origin) / 1e9,
                frames=frames,
                per_frame={key: float(re.search(rf"frame-count: {key} frames=\d+ mean=([\d.]+)", part)[1])
                           for key in ("draws", "triangles", "upload-bytes", "fish-deformations")},
                fps=round(frames * 1e9 / (end - start), 2),
            )
        )
    mean = sum(r["frames"] for r in rows) / (rows[-1]["end_s"] - rows[0]["start_s"])
    print(name, [row["fps"] for row in rows], round(mean, 2), flush=True)
    return dict(case=name, settings=settings, deformations_per_frame=deforms, mean_fps=round(mean, 2), windows=rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--parse-only", action="store_true", help="Read existing logs for the current binary and level"
    )
    parser.add_argument("--cases", choices=CASES, nargs="+", default=list(CASES))
    args = parser.parse_args()
    report = dict(
        platform="Linux SDL offscreen GL",
        resolution=[1024, 576],
        game_sha256=hashlib.sha256(GAME.read_bytes()).hexdigest(),
        level_sha256=hashlib.sha256(LEVEL.read_bytes()).hexdigest(),
        settings=dict(
            view="wide",
            layout_seed=1,
            scatter_preview=False,
            walk_and_swim=True,
            claw_actions=True,
            feeding_morph=True,
            algae_wave=True,
            show_fps=True,
        ),
        population=18,
        red_population=8,
        warmup_windows=2,
        runs=[measure(name, args.parse_only) for name in args.cases],
    )
    (OUT / "desktop.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
