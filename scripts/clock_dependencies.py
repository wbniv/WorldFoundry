#!/usr/bin/env python3
"""Discover audited local source dependencies for selected clock generators."""
from __future__ import annotations

import ast
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from clock_about import CARDS

ROOT = Path(__file__).resolve().parent.parent
ENTRYPOINTS = {
    "minute_machine": ("blender_create_minute_machine.py",),
    "tide_harbour": ("blender_create_tide_harbour.py",),
    "cuckoo_village": ("blender_create_cuckoo_village.py",),
    "corolla_gauge": ("generate.py", "palette_assets.py"),
    **{name: ("generate.py",) for name in (
        "train_loops", "bamboo_tipper_pond", "triple_axis_tourbillon", "moon_lantern",
        "metronome_forest", "lighthouse", "anamorphic_shards", "hour_tree", "mirror_haze",
        "globe_sun_ring", "lava_lamp", "monastery_village", "lantern_bridge", "dutch_cuckoo_village",
        "iceland_cuckoo_village")},
    "iceland_cuckoo_village": ("generate.py", "about.py"),
    "shackleton_shift_cuckoo_village": ("generate.py", "about.py", "materials.py"),
    "bruegel_winter": ("generate.py", "about.py", "materials.py"),
    "faery_garden": ("generate.py", "about.py", "materials.py"),
    "gnome_cuckoo_village": ("generate.py", "about.py"),
    "walden_ducks": ("generate.py", "about.py"),
    "mexican_cuckoo_village": ("generate.py", "about.py"),
    "walden_pond": ("generate.py", "maps.py", "railway.py", "performance.py", "atmosphere.py"),
    "midnight_painters": ("generate.py", "about.py"),
    "mondriaan_cuckoo_village": ("generate.py", "about.py"),
    "train_loops": ("generate.py", "about.py"),
}
ASSET_EXTENSIONS = {".png", ".jpg", ".jpeg", ".ttf", ".otf", ".fth", ".json", ".csv", ".blend"}
EXTERNAL = {"PIL", "addon_utils", "bmesh", "bpy", "bpy_extras", "mathutils", "numpy", "wf_blender", "wf_core"}
SHARED = {"model_colors": "wflevels/clock_common/model_colors.py",
          "planar_reflection": "wflevels/planar_reflection.py",
          "moon_phase": "wflevels/clock_common/moon_phase.py",
          "moon_geometry": "wflevels/clock_common/moon_geometry.py",
          "moon_forth": "wflevels/clock_common/moon_forth.py",
          "clock_mesh": "wflevels/clock_common/clock_mesh.py",
          "clockexpr": "wflevels/clock_common/clockexpr.py",
          "sky_dome": "wflevels/clock_common/sky_dome.py",
          "time_of_day": "wflevels/clock_common/time_of_day.py",
          # the village HOWTO's shared modules, which five generators and two timelines import (2026-12-18)
          "day_night": "docs/howto/cuckoo-clock-village/day-night-and-sky/day_night.py",
          "texture_geometry": "wflevels/clock_common/texture_geometry.py",
          "season_calendar": "docs/howto/cuckoo-clock-village/seasonal-events/season_calendar.py"}
CROSS_LEVEL = {"cuckoo_village": {
                   "dial_numerals": "docs/howto/cuckoo-clock-village/numerals-and-dial/dial_numerals.py",
                   "flowers": "wflevels/cuckoo_village_assets/flowers.py"},
               "monastery_village": {
                   "cloth_strings": "docs/howto/cuckoo-clock-village/cloth/cloth_strings.py",
                   "cloth_texture": "docs/howto/cuckoo-clock-village/cloth/cloth_texture.py",
                   "translucency": "docs/howto/cuckoo-clock-village/smoke-and-translucency/translucency.py",
                   "water": "docs/howto/cuckoo-clock-village/water/water.py"},
               "lantern_bridge": {"water": "docs/howto/cuckoo-clock-village/water/water.py"},
               "dutch_cuckoo_village": {"forth": "wflevels/cuckoo_village/forth.py",
                                         "timeline": "wflevels/cuckoo_village/timeline.py",
                                         "water": "docs/howto/cuckoo-clock-village/water/water.py"},
               # Yule Lads' Cove reads the plan's layout numbers and the village HOWTO's layout checks
               "iceland_cuckoo_village": {
                   "about_art": "scripts/about_art.py",
                   "dial_numerals": "docs/howto/cuckoo-clock-village/numerals-and-dial/dial_numerals.py",
                   "layout_data": "docs/plans/2026-12-02-icelandic-cuckoo-village/layout_data.py",
                   "village_layout_checks": "docs/howto/cuckoo-clock-village/village_layout_checks.py"}}
CROSS_LEVEL["train_loops"] = {"about_art": "scripts/about_art.py"}
CROSS_LEVEL["bamboo_tipper_pond"] = {name: f"wflevels/japanese_maple/{name}.py"
                                     for name in ("director", "maple_mesh")}
CROSS_LEVEL["bamboo_tipper_pond"]["scatter"] = "wflevels/scatter.py"
CROSS_LEVEL["midnight_painters"] = {
    "about_art": "scripts/about_art.py",
    "layout_data": "docs/plans/2026-12-19-midnight-painters/layout_data.py",
    "village_layout_checks": "docs/howto/cuckoo-clock-village/village_layout_checks.py"}
CROSS_LEVEL["shackleton_shift_cuckoo_village"] = {"about_art":"scripts/about_art.py", "dial_numerals":"docs/howto/cuckoo-clock-village/numerals-and-dial/dial_numerals.py"}
CROSS_LEVEL["bruegel_winter"] = {
    "zfight": "docs/howto/cuckoo-clock-village/smoke-and-translucency/zfight.py",
    "about_art": "scripts/about_art.py",
    "dial_numerals": "docs/howto/cuckoo-clock-village/numerals-and-dial/dial_numerals.py"}
CROSS_LEVEL["gnome_cuckoo_village"] = CROSS_LEVEL["bruegel_winter"]
CROSS_LEVEL["walden_pond"] = {"walden_ducks": "wflevels/walden_ducks/generate.py"}
CROSS_LEVEL["mexican_cuckoo_village"] = {
    **{f"marigold_{part}": f"wflevels/marigold_common/marigold_{part}.py" for part in (
        "camera", "cast", "clearance", "clock", "director", "dressing", "export", "expr", "forth", "kit",
        "life", "materials", "mesh", "troupe")},
    "about_art": "scripts/about_art.py",
    "layout_data": "docs/plans/2026-12-12-mexican-cuckoo-village/layout_data.py",
    "village_layout_checks": "docs/howto/cuckoo-clock-village/village_layout_checks.py",
    "dial_numerals": "docs/howto/cuckoo-clock-village/numerals-and-dial/dial_numerals.py",
    "cloth_strings": "docs/howto/cuckoo-clock-village/cloth/cloth_strings.py",
    "water": "docs/howto/cuckoo-clock-village/water/water.py"}
CROSS_LEVEL["walden_ducks"] = {"about_art": "scripts/about_art.py"}
CROSS_LEVEL["faery_garden"] = {**CROSS_LEVEL["bruegel_winter"],
                              "scatter": "wflevels/scatter.py",
                              "area_volumes": "wflevels/area_volumes.py"}
CROSS_LEVEL["mondriaan_cuckoo_village"] = {
    "about_art": "scripts/about_art.py",
    "zfight": "docs/howto/cuckoo-clock-village/smoke-and-translucency/zfight.py",
    "dial_numerals": "docs/howto/cuckoo-clock-village/numerals-and-dial/dial_numerals.py"}


def executed_nodes(tree: ast.AST, is_entrypoint: bool):
    """Skip CLI-only branches of modules imported by the generator."""
    stack = [tree]
    while stack:
        node = stack.pop()
        yield node
        if isinstance(node, ast.keyword) and node.arg in {"metavar", "help"}:
            continue  # argparse display text, not a file opened by the generator
        if (not is_entrypoint and isinstance(node, ast.If) and isinstance(node.test, ast.Compare)
                and isinstance(node.test.left, ast.Name) and node.test.left.id == "__name__"
                and len(node.test.ops) == 1 and isinstance(node.test.ops[0], ast.Eq)
                and len(node.test.comparators) == 1 and isinstance(node.test.comparators[0], ast.Constant)
                and node.test.comparators[0].value == "__main__"):
            stack.extend(node.orelse)
        else:
            stack.extend(ast.iter_child_nodes(node))


def dependencies(clock: str, root: Path = ROOT) -> list[Path]:
    if clock not in ENTRYPOINTS:
        raise ValueError(f"clock source discovery has not been audited: {clock}")
    directory = root / "wflevels" / clock
    result = {directory / "build.sh", directory / "textile.flags", directory / "mesh.flags",
              directory / f"{clock}-standalone.iff.txt"}        # the wrapper: the level's memory sizes
    if clock in CARDS:
        result.update((root / "scripts/clock_about.py", root / "scripts/about_art.py",
                       root / CARDS[clock][2]))
    if clock == "bamboo_tipper_pond":
        result.add(root / "wflevels/japanese_maple/spray.py")
        result.add(directory / "thicket.py")
    if clock == "shackleton_shift_cuckoo_village":
        result.add(root / "wflevels/moon_site01/earth.tga")
    if clock == "mexican_cuckoo_village":      # the kit names its texture maps by key
        result.update((root / "wflevels/marigold_common/textures/src").glob("*.png"))
    if clock == "gnome_cuckoo_village":
        result.add(directory / "woodland.json.gz")
        result.update(root / "docs/plans/2026-12-22-gnome-cuckoo-village" / name for name in
                      ("geometry.js", "export.cjs", "layout.json", "vendor/three.min.js"))
    if clock in ("walden_ducks", "walden_pond"):
        # The study builds its models separately and loads day_night by path.
        result.update(root / "wflevels/walden_duck_assets" / name for name in
                      ("walden-ducks.blend", "walden-ducks-atlas.png", "models.json"))
        result.add(root / SHARED["day_night"])
        if clock == "walden_pond":
            # The clock calls only the rig loader and wake generator. Resolve the
            # study's imports there, without treating its outputs as pond inputs.
            result.update(p for p in dependencies("walden_ducks", root)
                          if p.suffix == ".py" and p.parent.name == "walden_ducks")
    if clock == "monastery_village":
        result.update((root / "scripts/about_art.py", directory / "about.py",
                       root / "docs/plans/2026-12-02-himalayan-monastery-cuckoo-village/bridge-view.png"))
    generated_manifest = directory / "generated-assets.txt"
    generated = set()
    if generated_manifest.exists():
        result.add(generated_manifest)
        for line in generated_manifest.read_text().splitlines():
            name = line.strip()
            if not name or name.startswith("#"):
                continue
            path = Path(name)
            if path.is_absolute() or ".." in path.parts:
                raise ValueError(f"{generated_manifest}: invalid generated asset {name!r}")
            generated.add(directory / path)
    pending = [directory / name for name in ENTRYPOINTS[clock]]
    while pending:
        path = pending.pop()
        if path in result:
            continue
        if not path.is_file():
            raise FileNotFoundError(path)
        result.add(path)
        tree = ast.parse(path.read_text(), filename=str(path))
        for item in executed_nodes(tree, path.name in ENTRYPOINTS[clock]):
            if isinstance(item, ast.Import):
                modules = [alias.name.split(".")[0] for alias in item.names]
            elif isinstance(item, ast.ImportFrom) and item.level:
                raise ValueError(f"{path}:{item.lineno}: relative import is not audited")
            elif isinstance(item, ast.ImportFrom) and item.module:
                modules = [item.module.split(".")[0]]
            elif (isinstance(item, ast.Call) and
                  ((isinstance(item.func, ast.Name) and item.func.id == "__import__") or
                   (isinstance(item.func, ast.Attribute) and item.func.attr == "import_module"))):
                if not item.args or not isinstance(item.args[0], ast.Constant) or not isinstance(item.args[0].value, str):
                    raise ValueError(f"{path}:{item.lineno}: dynamically computed import is not audited")
                modules = [item.args[0].value.split(".")[0]]
            else:
                modules = []
            for module in modules:
                candidates = [path.parent / (module + ".py"), directory / (module + ".py")]
                shared = CROSS_LEVEL.get(clock, {}).get(module, SHARED.get(module))
                if shared:
                    candidates.append(root / shared)
                candidate = next((item for item in candidates if item.is_file()), None)
                if candidate is not None:
                    pending.append(candidate)
                elif module not in EXTERNAL and module not in sys.stdlib_module_names:
                    raise ValueError(f"{path}: import of {module!r} is not audited")
            if isinstance(item, ast.Constant) and isinstance(item.value, str):
                value = item.value
                if Path(value).suffix.lower() not in ASSET_EXTENSIONS or "\n" in value:
                    continue
                candidate = root / value if value.startswith(("wflevels/", "docs/")) else directory / value
                # Generator output metadata is written, not read, during the build.
                if candidate.name in {"actor-map.json", clock + ".blend"} or candidate in generated:
                    continue
                # Assets such as the Thai font may live in a subdirectory even
                # when the filename is a separate literal in a Path expression.
                matches = list(directory.rglob(value)) if "/" not in value else []
                result.update(path for path in (matches or [candidate]) if path not in generated)
    if clock == "triple_axis_tourbillon":
        # generate.py puts the names together (key + "-source.png"), so the scan above finds only the ending.
        result.discard(directory / "-source.png")
        result.update(directory.glob("*-source.png"))
    if clock == "mexican_cuckoo_village":      # the kit's path, which the scan reads as the level's own
        result.discard(directory / "textures/src/sky-panorama.png")
    return sorted(result)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: clock_dependencies.py CLOCK")
    for dependency in dependencies(sys.argv[1]):
        print(dependency.relative_to(ROOT) if dependency.is_relative_to(ROOT) else dependency)
