"""Compile passive level volumes into the Crabs director. Dimensions in cm."""

from math import tau
from pathlib import Path

# Slot, footprint radius, pool capacity, then local Include/Exclude areas.
# A four-coordinate shape is a box (centre, half extents), three is a circle.
PATCHES = (
    (0, 18, 14, [(510, 124, 290, 72)], [(510, 205, 290, 21)]),
    (14, 69, 2, [(-390, 157, 260, 100)], []),
    (16, 55, 8, [(-440, 430, 355, 150)], [(-560, 422, 40)]),
)


FAMILIES = ("shells", "mud", "forest")


def from_scene(objects):
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from area_volumes import from_scene as read
    return read(objects, FAMILIES, PATCHES)


def load_patches(source):
    if source == "scripted":
        return PATCHES
    import bpy

    path = Path(__file__).with_suffix(".blend") if source == "blender" else Path(source).resolve()
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    bpy.context.view_layer.update()
    return from_scene(bpy.context.scene.objects)


def constraint(shape, include):
    word = ('inside-' if include else 'clear-') + ('circle' if len(shape) == 3 else 'box')
    return ' '.join(map(str, shape)) + ' ' + word


def sampler(patches):
    lines = [Path(__file__).with_suffix('.fth').read_text(), ': area-step']
    for patch, (slot, radius, capacity, includes, excludes) in enumerate(patches, 1):
        x0 = min(x - half[0] for x, y, *half in includes)
        x1 = max(x + half[0] for x, y, *half in includes)
        y0 = min(y - half[-1] for x, y, *half in includes)
        y1 = max(y + half[-1] for x, y, *half in includes)
        tests = [constraint(shape, True) for shape in includes]
        fits = tests[0] + ''.join(' ' + t + ' |' for t in tests[1:])
        fits += ''.join(' ' + constraint(shape, False) + ' &' for shape in excludes)
        lines += [f'287 getc {patch} = if',
                  f'483 getc 0 = if {500+slot*3} {radius} {capacity} patch-start then',
                  f'{x0} {y0} {x1-x0+1} {y1-y0+1} candidate {fits} if accept-site then then']
    lines.append('''483 getc 1 + 483 putc
    nsites 490 getc = 483 getc 1500 >= | if
      483 getc 287 getc 491 + putc 0 483 putc 287 getc 1 + 287 putc
      287 getc 4 = if publish-sites then
    then ;
: placement
  277 getc 2 = if
    287 getc 0 = 302 getc 0 <> | if
      placement-seed 285 getc <> 283 getc 286 getc <> | 287 getc 0 = | if
        placement-seed 285 putc 283 getc 286 putc 1 287 putc 0 483 putc
      then
    then
    287 getc 4 < if 64 0 do 287 getc 4 < if area-step then loop then
  else
    0 287 putc 277 getc 288 putc
    14 289 putc 2 290 putc 8 291 putc
  then
  288 getc 0 = if 14 289 putc 2 290 putc 8 291 putc then ;
''')
    return '\n'.join(lines)


def pool(indices, layouts):
    # Compare every value affecting actor transforms and visibility. A completed
    # revision also marks the pool dirty even if the settings stayed the same.
    lines = ["placement"]
    for i, mb in enumerate((288, 301, 302, 274, 280, 281, 282)):
        lines.append(f"{mb} getc {620+i} getc <> if 1 499 putc {mb} getc {620+i} putc then")
    lines += ["498 getc 0 = 499 getc 0 <> | if 1 498 putc 0 499 putc",
              "288 getc 2 = if 302 getc else 0 then 617 putc"]
    for layout in range(3):
        lines.append(f'301 getc {layout} = if 1 else 0 then dup 288 getc 0 = if dup {220+layout} putc '
                     f'else 0 {220+layout} putc then drop 288 getc 2 = if drop 0 then 302 getc * {223+layout} putc')
    for family, key in enumerate(('shells', 'mud', 'forest')):
        start, _, capacity, _, _ = PATCHES[family]
        for i in range(capacity):
            slot = start + i
            addr = 400 + 3 * slot
            active = f'{289+family} getc {280+family} getc min {i} >'
            if family:
                lines.append(f'288 getc 0 = {active} | if 1 else 0 then dup {650+slot-14} putc 274 getc * {640+slot-14} putc')
            if slot <= 16:
                lines.append(f'288 getc 0 <> {active} & if 1 else 0 then {600+slot} putc')
            lines.append('288 getc 2 <> if')
            xyz = [layout[key][i] for layout in layouts]
            homes = ' '.join(f'{v.x:.5f} {v.y:.5f}' for v in xyz)
            lines.append(f'{homes} placed {addr+1} putc {addr} putc')
            if family == 0:
                angles = ' '.join(f'{v.heading/tau:.6f} 0' for v in xyz)
                lines.append(f'{angles} placed drop {addr+2} putc')
            lines.append('then')
            if slot <= 16:
                actor = indices[f'Site{slot}']
                lines.append(f'{600+slot} getc if {addr} getc {addr+1} getc 0 {actor} xyz')
                if family == 0:
                    lines.append(f'{addr+2} getc INDEXOF_ROTATION_C {actor} write-actor-mailbox')
                lines.append('then')
    lines.append('then')
    return lines
