#!/usr/bin/env python3
"""Audited source inputs and outputs of the two Advent 24 Buildings level builds.

Both levels come from one Blender generator, wflevels/advent_24_buildings/
blender_create_advent_24_buildings.py, run with --mode=app (wflevels/advent_24_buildings)
or --mode=dream (wflevels/advent_24_buildings_screensaver). The generator puts its own
directory and wflevels/clock_common on sys.path, so a build reads:

  - the generator and every local module it imports (layout, buildings, surprises, forth,
    and clock_common's sky_dome with whatever that imports), following imports inside
    functions too and skipping the `if __name__ == "__main__"` branch of imported modules;
  - the texture sources it names, from wflevels/advent_24_buildings/textures/src;
  - each level's own build.sh, textile.flags and -standalone.iff.txt wrapper
    (scripts/advent-levels.sh adds the shared tools and the OAD schemas).

timeline.py is deliberately not an input: it is the reference model the VM test compares
forth.py against, and the generator never imports it.

The audit refuses to guess. It raises on an import it cannot place (not stdlib, not one of
the known external modules), on a named asset that does not exist, and on an asset file
name built at run time (an f-string or concatenation ending in a texture extension), since
a name it cannot see would never invalidate the build.

    python3 scripts/advent_dependencies.py inputs  app|dream
    python3 scripts/advent_dependencies.py outputs app|dream
"""
from __future__ import annotations

import ast
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
GENERATOR = "wflevels/advent_24_buildings/blender_create_advent_24_buildings.py"
SOURCE_DIRS = ("wflevels/advent_24_buildings", "wflevels/clock_common")
TEXTURES = "wflevels/advent_24_buildings/textures/src"
LEVELS = {"app": "advent_24_buildings", "dream": "advent_24_buildings_screensaver"}
# Imported by the generator but not part of this tree's sources. wf_blender and wf_core live
# under wftools/wf_blender (wf_core.so is built from wftools/wf_py), which the build node
# hashes as a directory; bpy, bmesh, mathutils and numpy come from the Blender container image.
EXTERNAL = {"bpy", "bmesh", "mathutils", "numpy", "wf_blender", "wf_core"}
# Data files the generator reads that are committed inputs, not outputs (.json is otherwise treated as generated).
DATA_FILES = ("wflevels/advent_24_buildings/windows.json",)
ASSET_EXTENSIONS = {".png", ".jpg", ".jpeg", ".ttf", ".otf", ".fth", ".csv"}
# The generator writes these; they are outputs, never inputs.
GENERATED_EXTENSIONS = {".tga", ".iff", ".blend", ".json", ".txt", ".flags", ".inc", ".lev"}


def executed_nodes(tree: ast.AST, is_entrypoint: bool):
    """Walk a module, skipping the CLI-only branch of an imported module."""
    stack = [tree]
    while stack:
        node = stack.pop()
        yield node
        if (not is_entrypoint and isinstance(node, ast.If) and isinstance(node.test, ast.Compare)
                and isinstance(node.test.left, ast.Name) and node.test.left.id == "__name__"
                and len(node.test.ops) == 1 and isinstance(node.test.ops[0], ast.Eq)
                and len(node.test.comparators) == 1 and isinstance(node.test.comparators[0], ast.Constant)
                and node.test.comparators[0].value == "__main__"):
            stack.extend(node.orelse)
        else:
            stack.extend(ast.iter_child_nodes(node))


def _asset_suffix(text: str) -> bool:
    return Path(text).suffix.lower() in ASSET_EXTENSIONS and "\n" not in text


def _built_asset_name(item: ast.AST) -> bool:
    """`prefix + 'x.png'`, `'%s.png' % n` and `'{}.png'.format(n)`: names the audit cannot see."""
    def text(node: ast.AST) -> bool:
        return isinstance(node, ast.Constant) and isinstance(node.value, str) and _asset_suffix(node.value)
    if isinstance(item, ast.BinOp):
        return (isinstance(item.op, ast.Add) and text(item.right)) or (isinstance(item.op, ast.Mod) and text(item.left))
    return (isinstance(item, ast.Call) and isinstance(item.func, ast.Attribute) and item.func.attr == "format"
            and text(item.func.value))


def _find_module(name: str, importer: Path, root: Path) -> Path | None:
    for directory in (importer.parent, *(root / d for d in SOURCE_DIRS)):
        candidate = directory / (name + ".py")
        if candidate.is_file():
            return candidate
    return None


def _find_asset(value: str, importer: Path, root: Path) -> Path | None:
    for base in (importer.parent, root / TEXTURES, root / SOURCE_DIRS[0], root):
        candidate = base / value
        if candidate.is_file():
            return candidate
    return None


def source_dependencies(root: Path = ROOT) -> list[Path]:
    """The generator, its local modules and the assets they name (shared by both modes)."""
    entry = root / GENERATOR
    if not entry.is_file():
        raise FileNotFoundError(entry)
    result: set[Path] = set()
    pending = [entry]
    while pending:
        path = pending.pop()
        if path in result:
            continue
        result.add(path)
        tree = ast.parse(path.read_text(), filename=str(path))
        for item in executed_nodes(tree, path == entry):
            if isinstance(item, (ast.Import, ast.ImportFrom)):
                if isinstance(item, ast.ImportFrom):
                    modules = [item.module.split(".")[0]] if item.module and not item.level else []
                else:
                    modules = [alias.name.split(".")[0] for alias in item.names]
                for module in modules:
                    local = _find_module(module, path, root)
                    if local is not None:
                        pending.append(local)
                    elif module not in sys.stdlib_module_names and module not in EXTERNAL:
                        raise ValueError(f"{path.relative_to(root)}: import of {module!r} is not audited; "
                                         f"add it to EXTERNAL in scripts/advent_dependencies.py or put the module "
                                         f"under {' or '.join(SOURCE_DIRS)}")
            elif isinstance(item, ast.JoinedStr):
                tail = item.values[-1] if item.values else None
                if isinstance(tail, ast.Constant) and isinstance(tail.value, str) and _asset_suffix(tail.value):
                    raise ValueError(f"{path.relative_to(root)}:{item.lineno}: asset name built at run time "
                                     f"(f-string ending {tail.value!r}); name each file as a literal")
            elif isinstance(item, (ast.BinOp, ast.Call)) and _built_asset_name(item):
                raise ValueError(f"{path.relative_to(root)}:{item.lineno}: asset name built at run time "
                                 f"(concatenation or formatting); name each file as a literal")
    for path in tuple(result):
        tree = ast.parse(path.read_text(), filename=str(path))
        for item in executed_nodes(tree, path == entry):
            if not (isinstance(item, ast.Constant) and isinstance(item.value, str)):
                continue
            value = item.value
            if Path(value).suffix.lower() in GENERATED_EXTENSIONS or not _asset_suffix(value):
                continue
            found = _find_asset(value, path, root)
            if found is None:
                raise FileNotFoundError(f"{path.relative_to(root)} names {value!r}, which is not under "
                                        f"{TEXTURES} or beside the module")
            result.add(found)
    for name in DATA_FILES:
        data = root / name
        if (root / GENERATOR).is_file() and data.is_file():
            result.add(data)
    return sorted(result)


def level_files(mode: str, root: Path = ROOT) -> list[Path]:
    """The hand-written files that sit in one level's own directory."""
    name = LEVELS[mode]
    directory = root / "wflevels" / name
    files = [directory / "build.sh", directory / "textile.flags", directory / f"{name}-standalone.iff.txt",
             directory / "mesh.flags"]
    return [path for path in files if path.is_file()]


def dependencies(mode: str, root: Path = ROOT) -> list[Path]:
    if mode not in LEVELS:
        raise ValueError(f"unknown Advent mode {mode!r}; expected one of {sorted(LEVELS)}")
    return sorted(set(source_dependencies(root)) | set(level_files(mode, root)))


def outputs(mode: str, root: Path = ROOT) -> list[Path]:
    """What a successful build leaves: the engine files plus the committed generator outputs."""
    if mode not in LEVELS:
        raise ValueError(f"unknown Advent mode {mode!r}; expected one of {sorted(LEVELS)}")
    name = LEVELS[mode]
    directory = root / "wflevels" / name
    return [root / "wflevels" / f"{name}.iff", root / "wflevels" / f"{name}-standalone.iff",
            directory / f"{name}.lev", directory / f"{name}.blend", directory / "actor-map.json"]


def main(argv: list[str]) -> int:
    if len(argv) == 2 and argv[0] in {"-h", "--help"}:
        print(__doc__)
        return 0
    if len(argv) != 2 or argv[0] not in {"inputs", "outputs"}:
        print("usage: advent_dependencies.py inputs|outputs app|dream", file=sys.stderr)
        return 2
    paths = dependencies(argv[1]) if argv[0] == "inputs" else outputs(argv[1])
    for path in paths:
        print(path.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
