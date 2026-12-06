#!/usr/bin/env python3
"""Add generated mip pages after their base texture in a levcomp IFF source."""

import argparse
import re
import struct
from pathlib import Path

PAGE = re.compile(
    r"(?m)^(?P<indent>[ \t]*)\{ 'ASS' \$1(?P<room>[0-9a-fA-F]{3})fff"
    r'l \[ "(?:[^"\n]*/)?(?P<base>(?:Perm|Room\d+)\.tga)" \] \}[^\n]*$'
)
def pages(ruv: Path) -> dict[int, bool]:
    data = ruv.read_bytes()
    if len(data) < 12 or data[:4] != b"rmuv":
        raise ValueError(f"invalid RMUV header in {ruv}")
    size, count = struct.unpack_from("<II", data, 4)
    if size != 4 + count * 48 or len(data) != 8 + size:
        raise ValueError(f"invalid RMUV size in {ruv}")
    result = {}
    for i in range(count):
        flags = struct.unpack_from("<H", data, 12 + i * 48 + 46)[0]
        page = (flags >> 1) & 31
        if (flags & 1) and not page:
            raise ValueError(f"invalid mip page {page} in {ruv}")
        if page:
            mipmapped = bool(flags & 1)
            if page in result and result[page] != mipmapped:
                raise ValueError(f"inconsistent mip flags for page {page} in {ruv}")
            result[page] = mipmapped
    return result


def dimensions(path: Path) -> tuple[int, int]:
    with path.open("rb") as stream:
        header = stream.read(18)
    if len(header) != 18 or header[0:3] != b"\0\0\2" or header[16] != 16:
        raise ValueError(f"invalid TGA header in {path}")
    return struct.unpack_from("<HH", header, 12)


def add_mips(source: Path, atlas_dir: Path, compact: bool = False) -> None:
    text = source.read_text()

    def add(match: re.Match) -> str:
        stem = Path(match["base"]).stem
        selected = pages(atlas_dir / f"{stem}.ruv")
        if not selected:
            return match[0]
        width, height = dimensions(atlas_dir / match["base"])
        # A merged one-room level retains Room0's RMUV, but its empty page
        # samples the permanent page and has no mip images of its own.
        if width == 0 and height == 0:
            return match[0]
        additions = []
        for page, mipmapped in sorted(selected.items()):
            base = atlas_dir / f"{stem}.miptex{page}.tga"
            width, height = dimensions(base)
            if width <= 0 or height <= 0 or (mipmapped and (width & (width - 1) or height & (height - 1))):
                raise ValueError(f"invalid standalone dimensions in {base}")
            level = 0
            while True:
                image = base if level == 0 else atlas_dir / f"{stem}.miptex{page}.mip{level}.tga"
                expected = (max(1, width >> level), max(1, height >> level))
                if dimensions(image) != expected:
                    raise ValueError(f"{image} dimensions do not match {expected}")
                image_path = image.as_posix()
                if '"' in image_path or "\n" in image_path:
                    raise ValueError(f"unsupported path {image_path!r}")
                if level > 12:
                    raise ValueError(f"{base} has too many mip levels")
                asset_id = f"1{match['room']}{0xd00 + (page - 1) * 16 + level:03x}"
                if re.search(r"\$" + re.escape(asset_id) + r"l\b", text, flags=re.IGNORECASE):
                    raise ValueError(f"reserved mip texture asset ID {asset_id} already exists in {source}")
                additions.append(f'{match["indent"]}{{ \'ASS\' ${asset_id}l [ "{image_path}" ] }}')
                # Textile caps this packed page at level 3: at deeper levels
                # the independent tiles can no longer retain safe gutters.
                if not mipmapped or level == 3:
                    break
                level += 1
        prefix = ""
        if compact and stem == "Perm":
            for image in (atlas_dir / match["base"], atlas_dir / f"{stem}.miptex1.tga"):
                data = image.read_bytes()[18:]
                if any(value > 0x8000 for (value,) in struct.iter_unpack("<H", data)):
                    raise ValueError(f"partial alpha in compact texture {image}")
            marker_id = f"5{match['room']}ffe"
            if re.search(r"\$" + marker_id + r"l\b", text, re.IGNORECASE):
                raise ValueError(f"reserved texture format asset ID {marker_id} already exists in {source}")
            marker = atlas_dir / "Perm.texture-format"
            marker.write_bytes(b"WF16")
            prefix = f'{match["indent"]}{{ \'ASS\' ${marker_id}l [ "{marker.as_posix()}" ] }}\n'
        return prefix + match[0] + "\n" + "\n".join(additions)

    updated, count = PAGE.subn(add, text)
    if count == 0:
        raise ValueError(f"no texture page entries found in {source}")
    source.write_text(updated)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("iff_source", type=Path)
    parser.add_argument("atlas_dir", type=Path)
    parser.add_argument("compact", nargs="?", choices=("0", "1"), default="0")
    args = parser.parse_args()
    add_mips(args.iff_source, args.atlas_dir, args.compact == "1")
