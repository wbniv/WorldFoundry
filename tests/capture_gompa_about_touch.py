#!/usr/bin/env python3
"""Draw Cloudgate Gompa's touch settings form on its About sheet (plan 2026-12-12-gompa-about-sheet.md).

The desktop engine never turns the touch form on (only the Android hosts call touchConfigure), so this builds the
level's real settings catalog (monasterysettings.oad, with the field ids and read-only flags of the phone asset),
cuts the About card out of the built level, runs the engine's own touch layout over them in
tests/about_touch_capture.cpp, and paints the resulting rectangles and glyph quads (the same lists the Android
renderer draws, rectangles first, then text, alpha blended) into a PNG. It is the layout's draw list, not a GL frame.

  scripts/in-linux-container.sh python3 tests/capture_gompa_about_touch.py \
      --level wflevels/monastery_village-standalone.iff --out about-touch.png

Default screen: a Pixel 8 Pro held sideways, 2244 x 1008 px at density 2.25, as tests/runtime_property_touch_layout_test.cpp.
"""
import argparse
import importlib.util
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import about_art  # noqa: E402

spec = importlib.util.spec_from_file_location('property_fixture', ROOT / 'tests/fixtures/build_property_fixture.py')
fixture = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fixture)

OAD = ROOT / 'wfsource/source/oas/monasterysettings.oad'
ASSET = ROOT / 'wflevels/monastery_village/settings-capabilities.json'
BACKDROP = (0x06, 0x0c, 0x14)                # what shows round the form: the scene is behind it on a phone


def rprp(oad=OAD, asset=ASSET):
    """Build the runtime settings catalog from the OAD and the phone asset's ids."""
    owner = json.loads(asset.read_text())['objects'][0]
    bindings = {'title': owner['title'],
                'fields': {s['key']: {'id': int(s['id']), 'readonly': s['readonly']} for s in owner['settings']}}
    catalog = fixture.catalog(oad, bindings, owner['owner'])
    return b'RP01' + struct.pack('<I', 1) + catalog[8:]


def about_chunk(level):
    data = level.read_bytes()
    size = struct.unpack_from('<I', data, about_art.SECTOR + 4)[0]
    for off in range(about_art.SECTOR + 44, about_art.SECTOR + 8 + size - 11, 4):
        if data[off:off + 4] == about_art.TAG:
            at, length = struct.unpack_from('<II', data, off + 4)
            return data[about_art.SECTOR + at:about_art.SECTOR + at + length]
    raise SystemExit(f'{level} carries no About card')


def harness(out):
    game = ROOT / 'wfsource/source/game'
    subprocess.run([
        'c++', '-std=c++17', '-O1', '-I' + str(ROOT / 'wfsource/source'), str(ROOT / 'tests/about_touch_capture.cpp'),
        *[str(game / n) for n in ('runtime_property_ui.cc', 'runtime_settings_ui.cc', 'runtime_property_touch.cc',
                                  'ui_font.cc', 'bitmap_text.cc')],
        *[str(ROOT / 'engine' / n) for n in ('runtime_properties.cpp', 'runtime_property_form.cpp',
                                             'runtime_property_host.cpp')],
        str(ROOT / 'wftools/wf_attr_edit/target/release/libwf_attr_edit.a'), '-ldl', '-lpthread', '-lm', '-o', str(out)],
        check=True)


def paint(dump):
    data = dump.read_bytes()
    w, h, n = struct.unpack_from('<III', data, 0)
    off = 12
    rects = [struct.unpack_from('<ffffI', data, off + i * 20) for i in range(n)]
    off += n * 20
    (nq,) = struct.unpack_from('<I', data, off)
    off += 4
    quads = [struct.unpack_from('<ffffffffI', data, off + i * 36) for i in range(nq)]
    off += nq * 36
    aw, ah = struct.unpack_from('<II', data, off)
    atlas = np.frombuffer(data, np.uint8, aw * ah, off + 8).reshape(ah, aw).astype(np.float32) / 255
    canvas = np.empty((h, w, 3), np.float32)
    canvas[:] = np.array(BACKDROP, np.float32) / 255

    def blend(x0, y0, x1, y1, rgba, coverage=None):
        c = np.array([(rgba >> 24) & 255, (rgba >> 16) & 255, (rgba >> 8) & 255], np.float32) / 255
        a = (rgba & 255) / 255
        ix0, iy0, ix1, iy1 = (max(0, int(round(v))) for v in (x0, y0, x1, y1))
        ix1, iy1 = min(w, ix1), min(h, iy1)
        if ix1 <= ix0 or iy1 <= iy0:
            return
        alpha = a if coverage is None else a * coverage[:iy1 - iy0, :ix1 - ix0, None]
        region = canvas[iy0:iy1, ix0:ix1]
        region[:] = region * (1 - alpha) + c * alpha

    for x0, y0, x1, y1, rgba in rects:
        blend(x0, y0, x1, y1, rgba)
    for x0, y0, x1, y1, u0, v0, u1, v1, rgba in quads:
        qw, qh = int(round(x1)) - int(round(x0)), int(round(y1)) - int(round(y0))
        if qw <= 0 or qh <= 0:
            continue
        src = atlas[int(round(v0 * ah)):int(round(v1 * ah)), int(round(u0 * aw)):int(round(u1 * aw))]
        if src.size == 0:
            continue
        cov = np.asarray(Image.fromarray((src * 255).astype(np.uint8)).resize((qw, qh), Image.BILINEAR),
                         np.float32) / 255
        blend(x0, y0, x1, y1, rgba, cov)
    return Image.fromarray((canvas * 255 + .5).clip(0, 255).astype(np.uint8))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--level', required=True, type=Path)
    ap.add_argument('--out', required=True, type=Path)
    ap.add_argument('--oad', type=Path, default=OAD, help='settings object OAD')
    ap.add_argument('--asset', type=Path, default=ASSET, help='phone settings capabilities JSON')
    ap.add_argument('--size', default='2244x1008', help='screen in pixels, WxH')
    ap.add_argument('--density', default='2.25')
    args = ap.parse_args()
    w, h = (int(v) for v in args.size.split('x'))
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        (tmp / 'gompa.rprp').write_bytes(rprp(args.oad, args.asset))
        (tmp / 'about.abut').write_bytes(about_chunk(args.level))
        harness(tmp / 'about_touch_capture')
        run = subprocess.run([str(tmp / 'about_touch_capture'), str(tmp / 'gompa.rprp'),
                              str(ROOT / 'wfsource/source/game/ui-font.wfga'), str(tmp / 'about.abut'),
                              str(w), str(h), args.density, str(tmp / 'draw.bin')],
                             check=True, capture_output=True, text=True)
        print(run.stdout, end='')
        args.out.parent.mkdir(parents=True, exist_ok=True)
        paint(tmp / 'draw.bin').save(args.out)
    print('captured', args.out)
    return 0


if __name__ == '__main__':
    sys.exit(main())
