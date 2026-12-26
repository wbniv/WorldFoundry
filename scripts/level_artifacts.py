"""Generated files consumed by downstream level variants."""
from pathlib import Path
import re

ENTRY = re.compile(r"ROOM_ENTRY\(\s*([^,\s]+)\s*,")
ENTRY_START = re.compile(r"ROOM_ENTRY\s*\(")
TEXTURE = re.compile(rb"[A-Za-z0-9_-]+\.(?:tga|png|jpg)", re.I)


def artifacts(level: Path, *, strict: bool = False) -> list[Path]:
    directory = level.parent
    index = directory / "asset.inc"
    result = {level, index}
    if not index.is_file():
        return sorted(result)
    try:
        text = index.read_text()
    except (OSError, UnicodeError) as error:
        if strict:
            raise ValueError(f"{index}: unreadable generated asset list") from error
        return sorted(result | {directory / ".invalid-asset-list"})
    names = ENTRY.findall(text)
    if ("FILE_HEADER(" not in text or len(names) != len(ENTRY_START.findall(text))
            or any(Path(name).name != name for name in names)):
        if strict:
            raise ValueError(f"{index}: invalid generated asset list")
        return sorted(result | {directory / ".invalid-asset-list"})
    # SMB levels share a sibling mesh library. Read the literal MESH_DIR
    # assignment from mesh.flags without evaluating the shell file.
    mesh_dir = directory
    flags = directory / "mesh.flags"
    if flags.is_file():
        shared = re.search(r"^MESH_DIR=\.\./([a-zA-Z0-9_-]+)$", flags.read_text(), re.M)
        if shared:
            mesh_dir = directory.parent / shared.group(1)
    for name in names:
        mesh = mesh_dir / name
        result.add(mesh)
        if mesh.is_file():
            result.update(directory / name.decode("ascii") for name in TEXTURE.findall(mesh.read_bytes()))
    return sorted(result)
