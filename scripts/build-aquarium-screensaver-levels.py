#!/usr/bin/env python3
"""Build isolated, auto-driven variants of the aquarium tanks in wflevels/aquarium-menu.manifest.

The canonical gameplay levels and their player scripts stay untouched. Each
variant starts from the exported .lev, swaps only the Player's script, then uses
the usual level compiler. Run canonical tank build tasks first when art changes.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys

from level_asset_links import link_source_assets
import level_manifest
import rotation_timer
import build_node
import aquarium_about

ROOT = Path(__file__).resolve().parent.parent
LEVELS = ROOT / "wflevels"
# The roster is wflevels/aquarium-menu.manifest, the one place a tank is added; its order is the
# screensaver bundle's table-of-contents order, which the Dream's LevelCatalog.indexOf relies on.
TANKS = level_manifest.read().ids
SCRIPT_NAMES = {"aquarium": "aquarium_screensaver.fth",
                "aquarium_tiger_barbs": "tiger_barbs_screensaver.fth",
                "aquarium_sea_stars": "sea_stars_screensaver.fth",
                "aquarium_discus": "discus_screensaver.fth"}
SCRIPT_FIELD = re.compile(r"(\{ 'STR' \{ 'NAME' \"Script\" \} \{ 'STR' )"
                          r"(\"(?:\\.|[^\"\\])*\")", re.S)


def check_roster(tanks, levels: Path = LEVELS) -> None:
    """Stop, naming the ids, when the manifest lists a tank that has no wflevels/<id>/ directory."""
    missing = [tank for tank in tanks if not (levels / tank).is_dir()]
    if missing:
        raise ValueError("wflevels/aquarium-menu.manifest lists " + ", ".join(missing)
                         + ", which has no wflevels/<id>/ directory")


def player_script(level_text: str, tank: str, driver: str) -> str:
    blocks = level_text.split("\t{ 'OBJ'")
    matches = [i for i, block in enumerate(blocks)
               if re.search(r"\{ 'NAME' \"Player\" \}", block)]
    if len(matches) != 1:
        raise ValueError(f"{tank}: expected one Player block, got {len(matches)}")
    index = matches[0]
    found = SCRIPT_FIELD.search(blocks[index])
    if not found:
        raise ValueError(f"{tank}: Player script missing")
    script = json.loads(found.group(2))
    if tank == "aquarium_sea_stars":
        if ": st-dream 0 ;" not in script or not script.rstrip().endswith("st-tick"):
            raise ValueError("Sea Stars: unexpected Player controller")
        script = script.replace(": st-dream 0 ;", ": st-dream 1 ;")
    elif tank in SCRIPT_NAMES:
        entry = "aq-player-tick"
        if not script.rstrip().endswith(entry):
            raise ValueError(f"{tank}: unexpected Player entry")
        script = script.rstrip()[:-len(entry)] + driver + "\naq-screensaver-tick\n"
    else:
        entry = "ar-player-tick" if tank == "aquarium_arowana" else (
            "sh-player-tick" if tank == "aquarium_blue_shrimp" else "tk-player-tick")
        if not script.rstrip().endswith(entry):
            raise ValueError(f"{tank}: unexpected Player entry")
        # These controllers already accept held/released button masks. Swap
        # only the Player's input source; the Director keeps its own script.
        mailbox = "780" if tank == "aquarium_arowana" else "760"
        if "INDEXOF_HARDWARE_JOYSTICK1_RAW" not in script:
            raise ValueError(f"{tank}: input mailbox not found")
        script = script.replace("INDEXOF_HARDWARE_JOYSTICK1_RAW", mailbox)
        script = script.rstrip()[:-len(entry)] + driver + "\nss-drive\n" + entry + "\n"
    blocks[index] = blocks[index][:found.start(2)] + json.dumps(script) + blocks[index][found.end(2):]
    return "\t{ 'OBJ'".join(blocks)


def check_actor_settings(level: bytes, tank: str) -> None:
    """Check that the compiled variant uses actor descriptors and no catalog."""
    if b"RPRP" in level:
        raise ValueError(f"{tank}: unexpected RPRP catalog")
    expected = {"aquarium_plants": b"Hold seconds", "aquarium_jellyfish": b"Pulse tempo",
                "aquarium_thai_reef": b"Colonies", "aquarium_thai_reef_anime": b"Colonies"}.get(tank)
    if expected is not None and expected not in level:
        raise ValueError(f"{tank}: missing settings actor descriptor")


def planted_saltwater_variant(level_text: str) -> str:
    """Give the Planted Urchin Dream its authored saltwater setting."""
    blocks = level_text.split("\t{ 'OBJ'")
    settings_blocks = [i for i, block in enumerate(blocks) if re.search(r"\{ 'NAME' \"PlantedTankSettings\" \}", block)]
    if len(settings_blocks) != 1:
        raise ValueError("aquarium_plants: expected one settings actor")
    i = settings_blocks[0]
    water = r"\{ 'I32'\s+\{ 'NAME' \"Water type\" \}.*?\}\s*\}"
    setting = "{ 'I32' { 'NAME' \"Water type\" } { 'DATA' 1l } }"
    if re.search(water, blocks[i]):
        blocks[i] = re.sub(water, lambda _: setting, blocks[i], count=1)
    else:
        marker = "{ 'NAME' \"PlantedTankSettings\" }"
        blocks[i] = blocks[i].replace(marker, marker + "\n\t\t" + setting, 1)
    return "\t{ 'OBJ'".join(blocks)


def asset_names(asset_list: Path) -> set[str]:
    names = set(re.findall(r"ROOM_ENTRY\(\s*([^,\s]+)\s*,", asset_list.read_text()))
    if not names or any(Path(name).name != name for name in names):
        raise ValueError(f"{asset_list}: invalid or empty mesh list")
    return names


def dream_source_assets(tank: str) -> list[Path]:
    """Canonical level, wrapper, referenced meshes and their texture inputs."""
    source = LEVELS / tank
    asset_list = source / "asset.inc"
    paths = {source / (tank + ".lev"), source / (tank + "-standalone.iff.txt"),
             source / "textile.flags", source / "mesh.flags", asset_list}
    for name in asset_names(asset_list):
        mesh = source / name
        paths.add(mesh)
        if not mesh.is_file():
            raise FileNotFoundError(mesh)
        for texture in re.findall(rb"[A-Za-z0-9_-]+\.(?:tga|png|jpg)", mesh.read_bytes(), re.I):
            paths.add(source / texture.decode("ascii"))
    if tank == "aquarium_discus":
        paths.add(source / "discus-palettes.bin")
    return sorted(paths)


def check_dream_assets(tank: str) -> None:
    source = LEVELS / tank / "asset.inc"
    target = LEVELS / (tank + "_screensaver") / "asset.inc"
    if asset_names(source) != asset_names(target):
        raise ValueError(f"{tank}: Dream mesh dependencies differ from the canonical level")


def build(tank: str) -> Path:
    source = LEVELS / tank
    target_name = tank + "_screensaver"
    target = LEVELS / target_name
    target.mkdir(exist_ok=True)
    script_name = SCRIPT_NAMES.get(tank, "screensaver_player.fth")
    driver_source = LEVELS / "aquarium" if tank == "aquarium_tiger_barbs" else (
        LEVELS / "aquarium_thai_reef" if tank == "aquarium_thai_reef_anime" else source)
    driver = (driver_source / script_name).read_text()
    source_lev = source / (tank + ".lev")
    if not source_lev.is_file():
        raise FileNotFoundError(f"{source_lev}: build the canonical tank first")
    level_text = player_script(source_lev.read_text(), tank, driver)
    level_text = rotation_timer.inject(level_text)
    if tank == "aquarium_plants":
        level_text = planted_saltwater_variant(level_text)
    (target / (target_name + ".lev")).write_text(level_text)
    wrapper = (source / (tank + "-standalone.iff.txt")).read_text()
    old_ref, new_ref = f'"../{tank}.iff"', f'"../{target_name}.iff"'
    if old_ref not in wrapper:
        raise ValueError(f"{tank}: wrapper does not reference the canonical level")
    (target / (target_name + "-standalone.iff.txt")).write_text(wrapper.replace(old_ref, new_ref))
    link_source_assets(source, target)
    (target / ".gitignore").write_text("# Generated screensaver level and linked assets\n*\n")
    subprocess.run(["bash", "wftools/wf_blender/build_level_binary.sh", target_name],
                   cwd=ROOT, check=True)
    if tank == 'aquarium_discus':
        from attach_indexed_palette import attach
        result = LEVELS / (target_name + '-standalone.iff')
        result.write_bytes(attach(result.read_bytes(), (source / 'discus-palettes.bin').read_bytes()))
    # The Dream compiles its own level from the exported .lev, so it needs the tank's About card too.
    result = LEVELS / (target_name + "-standalone.iff")
    result.write_bytes(aquarium_about.attach(tank, result.read_bytes()))
    check_actor_settings((LEVELS / (target_name + "-standalone.iff")).read_bytes(), tank)
    return LEVELS / (target_name + "-standalone.iff")


PLANTED = "planted_tank_screensaver"
PLANTED_BUNDLE = LEVELS / "planted-screensaver-cd.iff"
ANIMAL_NAMES = ("urchin", "goby", "seahorse", "rainbow")
ANIMAL_MESHES = ("sea_urchin", "urchin_", "goby", "seahorse_", "_rock_")
ANIMAL_WORDS = ("uf-foot", "us-spine", "sh-tick", "swim-deform", "1160", "1161")


def script_of(level_text: str, name: str) -> str:
    """The Script field of the one OBJ block named `name`."""
    blocks = [block for block in level_text.split("\t{ 'OBJ'")
              if re.search(r"\{ 'NAME' \"" + re.escape(name) + r"\" \}", block)]
    if len(blocks) != 1:
        raise ValueError(f"{PLANTED}: expected one {name} block, got {len(blocks)}")
    found = SCRIPT_FIELD.search(blocks[0])
    if not found:
        raise ValueError(f"{PLANTED}: {name} script missing")
    return json.loads(found.group(2))


def check_planted(level_text: str, actor_map: dict, asset_inc: str) -> None:
    """Spike S4's asserts: plants only, an invisible Player, the plants registered by index."""
    indices = actor_map["indices"]
    animals = [name for name in indices if any(word in name.lower() for word in ANIMAL_NAMES)]
    if animals:
        raise ValueError(f"{PLANTED}: animal actors in the level: {animals}")
    if indices.get("Director") != 4:
        raise ValueError(f"{PLANTED}: Director is {indices.get('Director')}, expected 4")
    player = [block for block in level_text.split("\t{ 'OBJ'") if re.search(r"\{ 'NAME' \"Player\" \}", block)]
    if len(player) != 1 or not re.search(r"\"Visibility Mailbox\" \} \{ 'DATA' 0l \}", player[0]):
        raise ValueError(f"{PLANTED}: expected one Player block with Visibility Mailbox 0")
    meshes = re.findall(r"\"([\w.-]+\.iff)\"", level_text + asset_inc)
    stray = sorted({m for m in meshes if any(word in m for word in ANIMAL_MESHES)})
    if stray:
        raise ValueError(f"{PLANTED}: animal meshes referenced: {stray}")
    director = script_of(level_text, "Director")
    registered = [(int(k), int(a)) for k, a in re.findall(r"(\d+) (\d+) plant-register", director)]
    expected = [(k, indices[f"plant_chunk_{k:02d}"]) for k in range(8)]
    if registered != expected:
        raise ValueError(f"{PLANTED}: plant-register pairs {registered}, expected {expected}")
    words = [word for word in ANIMAL_WORDS if word in director]
    if words:
        raise ValueError(f"{PLANTED}: animal words in the Director script: {words}")
    writes = re.findall(r"(\S+) (?:INDEXOF_END_OF_LEVEL|1905) (?:tk!|write-mailbox)", director)
    if not writes or set(writes) != {"1"}:
        raise ValueError(f"{PLANTED}: END_OF_LEVEL must only be written with 1, found {writes}")


def build_planted(pack_bundle: bool = True) -> Path:
    """Build the plants-only screensaver and its actor-derived provider metadata."""
    source = LEVELS / PLANTED
    lev = source / (PLANTED + ".lev")
    if not lev.is_file():
        raise FileNotFoundError(f"{lev}: run bash wflevels/{PLANTED}/build.sh (Blender) first")
    subprocess.run(["bash", "wftools/wf_blender/build_level_binary.sh", PLANTED], cwd=ROOT, check=True)
    check_planted(lev.read_text(), json.loads((source / "actor-map.json").read_text()),
                  (source / "asset.inc").read_text() if (source / "asset.inc").is_file() else "")
    standalone = LEVELS / (PLANTED + "-standalone.iff")
    if b"RPRP" in standalone.read_bytes():
        raise ValueError(f"{PLANTED}: unexpected RPRP catalog")
    # The provider advertises the same OAD fields as the runtime actor.
    subprocess.run(["python3", "scripts/gen-settings-capabilities.py",
                    "--oad", str(ROOT / "wfsource/source/oas/plantedtanksettings.oad"),
                    "--inherited-oad", str(ROOT / "wfsource/source/oas/actor.oad"),
                    "--actor-map", str(source / "actor-map.json"), "--actor-name", "PlantedTankSettings",
                    "--type", "PlantedTankSettings", "--title", "Planted Tank Screensaver",
                    "--exclude", "Seahorses", "--exclude", "Greeting", "--out",
                    str(ROOT / "android/screensaver/src/planted/assets/planted-settings.json")],
                   cwd=ROOT, check=True)
    if not pack_bundle:
        return standalone
    subprocess.run([str(ROOT / "wftools/cdpack-rs/target/release/cdpack"),
                    str(ROOT / "wfsource/source/game/shell.fth"), str(standalone),
                    "-o", str(PLANTED_BUNDLE)], cwd=ROOT, check=True)
    if b"UIFT" not in PLANTED_BUNDLE.read_bytes()[:2048]:
        raise RuntimeError("cdpack is stale: rebuild wftools/cdpack-rs to include the UI font")
    # The flavor's asset, linked the way the Aquarium and Seahorse flavors are.
    assets = ROOT / "android/screensaver/src/planted/assets"
    assets.mkdir(parents=True, exist_ok=True)
    link = assets / "cd.iff"
    if link.is_symlink() or link.exists():
        link.unlink()
    link.symlink_to(Path(os.path.relpath(PLANTED_BUNDLE, assets)))
    print(f"planted screensaver asset: {link}", flush=True)
    return PLANTED_BUNDLE


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tanks", nargs="*", choices=(*TANKS, "planted"),
                        help="Default: every tank in the manifest. 'planted' builds only the Planted Tank screensaver bundle")
    parser.add_argument("--aquarium-only", action="store_true",
                        help="Build the Aquarium variants and bundle without rebuilding Seahorse Grid")
    parser.add_argument("--incremental", action="store_true",
                        help="Update only changed Aquarium variants and bundle; requires --aquarium-only")
    args = parser.parse_args()
    if args.aquarium_only and args.tanks:
        parser.error("--aquarium-only builds the complete Aquarium roster; do not specify tanks")
    if args.incremental and not args.aquarium_only:
        parser.error("--incremental requires --aquarium-only")
    if "planted" in args.tanks:
        if len(args.tanks) != 1:
            parser.error("'planted' builds on its own")
        print(f"planted screensaver output: {build_planted(os.environ.get('WF_PLANTED_SKIP_BUNDLE') != '1')}", flush=True)
        return
    check_roster(TANKS)
    if args.incremental:
        import PIL   # cuts the About cards, so its version is a build input
        os.environ["WF_BUILD_PILLOW_VERSION"] = PIL.__version__
    for tank in args.tanks or TANKS:
        print(f"Screensaver level: {tank}", flush=True)
        if args.incremental:
            source = LEVELS / tank
            driver_source = (LEVELS / "aquarium" if tank == "aquarium_tiger_barbs" else
                             LEVELS / "aquarium_thai_reef" if tank == "aquarium_thai_reef_anime" else source)
            inputs = [Path(__file__), ROOT / "scripts/level_asset_links.py", ROOT / "scripts/attach_indexed_palette.py", ROOT / "scripts/rotation_timer.py",
                      ROOT / "wftools/wf_blender/build_level_binary.sh",
                      ROOT / "wftools/iffcomp-rs/target/release/iffcomp",
                      ROOT / "wftools/levcomp-rs/target/release/levcomp",
                      ROOT / "wftools/textile-rs/target/release/textile", *dream_source_assets(tank),
                      *aquarium_about.inputs(tank),
                      driver_source / SCRIPT_NAMES.get(tank, "screensaver_player.fth")]
            outputs = [LEVELS / (tank + "_screensaver.iff"), LEVELS / (tank + "_screensaver-standalone.iff"),
                       LEVELS / (tank + "_screensaver") / "asset.inc"]
            build_node.run(ROOT / "build-docker/build-nodes" / ("dream-" + tank + ".json"), inputs, outputs,
                           ["python3", str(Path(__file__)), tank], ["WF_LEVCOMP_ARGS", "WF_BUILD_PILLOW_VERSION"],
                           excludes=["__pycache__", "*.pyc", "*.md", "*.log", "*.log.htm"],
                           schema_level=source / (tank + ".lev"), allow_schema_only=True, trace_schemas=True)
            check_dream_assets(tank)
        else:
            print(build(tank), flush=True)
    if not args.tanks:
        bundles = [("aquarium", [LEVELS / (tank + "_screensaver-standalone.iff") for tank in TANKS])]
        if not args.aquarium_only:
            subprocess.run(["python3", "scripts/build-seahorse-grid-level.py"], cwd=ROOT, check=True)
            bundles.append(("seahorse", [LEVELS / "seahorse_grid-standalone.iff"]))
        for flavor, levels in bundles:
            bundle = LEVELS / f"{flavor}-screensaver-cd.iff"
            command = [
                str(ROOT / "wftools/cdpack-rs/target/release/cdpack"),
                str(ROOT / "wfsource/source/game/shell.fth"),
                *(str(level) for level in levels),
                "-o", str(bundle),
            ]
            if args.incremental:
                build_node.run(ROOT / "build-docker/build-nodes/aquarium-dream-bundle.json",
                               [ROOT / "wfsource/source/game/shell.fth", ROOT / "wfsource/source/game/ui-font.wfga",
                                ROOT / "wftools/cdpack-rs/target/release/cdpack", *levels],
                               [bundle], command, [])
            else:
                subprocess.run(command, cwd=ROOT, check=True)
            if b"UIFT" not in bundle.read_bytes()[:2048]:
                raise RuntimeError("cdpack is stale: rebuild wftools/cdpack-rs to include the UI font")
            assets = ROOT / f"android/screensaver/src/{flavor}/assets"
            assets.mkdir(parents=True, exist_ok=True)
            link = assets / "cd.iff"
            relative = Path(os.path.relpath(bundle, assets))
            if not link.is_symlink() or Path(os.readlink(link)) != relative:
                if link.is_symlink() or link.exists():
                    link.unlink()
                link.symlink_to(relative)
            print(f"{flavor} screensaver bundle: {bundle}", flush=True)


if __name__ == "__main__":
    try:
        main()
    except build_node.FullSchemaViewRequired as error:
        sys.exit(build_node.report_schema_retry(error))
