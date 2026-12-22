"""Capture Baseline and compare matched GL renders to the finest Phong pot at each position."""
import argparse
import csv
import json
import os
from pathlib import Path
import re
import subprocess
import time

import numpy as np
from PIL import Image

from memory_settings_fixture import load, project_legacy
from teapot import face_count

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LEVEL = ROOT/'wflevels/baseline-standalone.iff'
LADDER = [face_count(n) for n in json.loads((HERE/'baseline.json').read_text())['teapots']['segments']]


def reference(out):
    """Repack a scratch level. Preserve actor IDs, transforms, UVs, light and camera."""
    text = (HERE/'baseline.iff.txt').read_text()
    text, count = re.subn(r'\[ "teapot_\d+\.iff" \]', f'[ "teapot_{LADDER[-1]}.iff" ]', text)
    if count != len(LADDER):
        raise ValueError('Expected one packed model per teapot pair')
    source = out/'reference.iff.txt'
    source.write_text(text)
    payload = out/'reference.iff'
    subprocess.run([ROOT/'wftools/iffcomp-rs/target/release/iffcomp', '-binary', '-o='+str(payload), source],
                   cwd=HERE, check=True, stdout=subprocess.DEVNULL)
    data = LEVEL.read_bytes()
    assert data[4096:4100] == b'LVAS'
    # The diagnostic reference loads sixteen of the largest meshes.
    settings = dict(load(), room_asset_bytes=54_000_000, active_room_slots=1)
    path = out/'reference-standalone.iff'
    path.write_bytes(project_legacy(data[:4096]+payload.read_bytes(), settings))
    return path


def capture(out, name, flat, phong, level=LEVEL, stream=False):
    path = out/(name+'.png')
    args = [ROOT/'engine/wf_game', '-width=1600', '-height=900', '--vram-width=5120',
            '--vram-height=2048', '--vram-slot-width=1024', '--vram-slot-height=1024',
            '--vram-perm-width=1024', '--vram-perm-height=1024', '--frame-step-smoke=25',
            '--cycles=1', '-rate20', '--capture-frame=20='+str(path),
            '--property=BaselineSettings.Time of day=2', '--static-mesh='+str(int(not stream)),
            '--property=BaselineSettings.Cel row=0', f'--property=BaselineSettings.Flat row='+str(flat),
            '--property=BaselineSettings.Phong row='+str(phong)]
    args.append('-L'+str(level) if level else '7')
    env = dict(os.environ, WF_WALL_CLOCK='2026-12-22T12:00:00@0', WF_REST_PORT='0',
               ASAN_OPTIONS='detect_leaks=0', LD_LIBRARY_PATH=str(ROOT/'engine/libs'))
    log = path.with_suffix('.log')
    with log.open('w') as output:
        if level:
            subprocess.run(args, cwd=ROOT/'wfsource/source/game', env=env, stdout=output,
                           stderr=subprocess.STDOUT, check=True, timeout=180)
        else:
            # Frame-step smoke is standalone only. Exit the owned disc process after capture.
            args.remove('--frame-step-smoke=25')
            args.remove('--cycles=1')
            if path.exists():
                path.rename(path.with_suffix('.previous.png'))
            with subprocess.Popen(args, cwd=ROOT/'wfsource/source/game', env=env,
                                  stdout=output, stderr=subprocess.STDOUT) as proc:
                deadline = time.monotonic()+180
                try:
                    while time.monotonic()<deadline:
                        if path.exists() and path.read_bytes().endswith(bytes.fromhex('49454e44ae426082')):
                            break
                        if proc.poll() is not None:
                            raise RuntimeError(f'Engine exited early, see {log}')
                        time.sleep(.2)
                    else:
                        raise TimeoutError(log)
                finally:
                    proc.terminate()
    assert not re.search('zforth compile error|launch-override rejected|AssertMsg:', log.read_text(errors='replace'))
    print(path, flush=True)


def compare(out):
    def read(name):
        with Image.open(out/(name+'.png')) as image:
            assert image.size == (1600, 900)
            return np.asarray(image.convert('RGB'), dtype=float)
    both, flat, phong, empty, ref, stream, bundle = map(read, ('both','flat','phong','empty','reference','stream','bundle'))
    # The main disc has a live follow camera. Detect the ceramic silhouettes
    # independently of the camera height instead of relying on frame-step coordinates.
    def groups(axis):
        indices = np.flatnonzero(axis)
        return [g for g in np.split(indices, np.flatnonzero(np.diff(indices)>4)+1) if len(g)>5]
    for frame in (both, bundle):
        pots = (frame[:375,:,0] > frame[:375,:,2]+13) & (frame[:375,:,0] > 55)
        rows = groups(pots.any(axis=1))
        assert len(rows) == 2
        assert all(len(groups(pots[row].any(axis=0))) == len(LADDER) for row in rows)
    assert np.array_equal(both[218:275], flat[218:275])
    assert np.array_equal(flat[112:187], empty[112:187])
    assert not np.array_equal(both[112:187], empty[112:187])
    assert np.max(np.abs(stream[218:275] - phong[218:275])) <= 2
    with (out/'measurements.csv').open('w') as file:
        writer = csv.writer(file)
        writer.writerow(['triangles','pixels','flat_mae','phong_mae','reduction_pct','outline_mismatch_pct'])
        # Fixed 1600x900 spawn framing. Exclude labels and FPS from each measurement.
        for i, count in enumerate(LADDER):
            region = np.s_[217:273, 338+116*i:454+116*i]
            def mask(img):
                return np.any(img[region] != empty[region], axis=2)
            subject, target = mask(flat), mask(ref)
            assert np.array_equal(subject, mask(phong))
            common = subject & target
            inside = np.lib.stride_tricks.sliding_window_view(np.pad(common, 2), (5, 5)).all((-1, -2))
            assert inside.sum() > 500
            def error(img):
                return np.abs((img[region]-ref[region])[inside] @ [.2126,.7152,.0722]).mean()/255
            f, p = error(flat), error(phong)
            gap = (subject ^ target).sum()/(subject | target).sum()
            writer.writerow([count, inside.sum(), round(f,5), round(p,5), round(100*(1-p/f),1), round(100*gap,2)])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--measure-only', action='store_true')
    args = parser.parse_args()
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=True)
    if not args.measure_only:
        capture(out, 'both', 1, 1)
        capture(out, 'flat', 1, 0)
        capture(out, 'phong', 0, 1)
        capture(out, 'stream', 0, 1, stream=True)
        capture(out, 'empty', 0, 0)
        capture(out, 'reference', 0, 1, level=reference(out))
        capture(out, 'bundle', 1, 1, level=None)
    compare(out)
