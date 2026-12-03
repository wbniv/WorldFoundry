"""Film the yak gait study in the real engine, then cut it into a video, a GIF and a strip of frames.

The engine's wall clock runs on real time (wallclock.hp), so a single running engine cannot be stepped to exact clock
instants. Each frame is therefore its own engine run with the clock frozen at that instant (WF_WALL_CLOCK=...@0):
slow, but every frame is the director's exact pose at its time, whatever the machine load. Several engines run at once.

    frames   (in the Linux container, under xvfb)  one PNG per instant into OUT/frames/<shot>/
    encode   (host: needs ffmpeg)                   OUT/frames -> mp4, GIF and PNG strip in DEST

wflevels/yak_gait_study/capture.sh runs both. Plan: docs/plans/2026-12-03-yak-gait-study.md.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / 'tests'), str(HERE)]
import gait  # noqa: E402

SHOTS = {'side': 0.0, 'three-quarter': gait.LAP}          # each shot is one whole lap, starting at 10:00 + this
# Crops of the 1280 x 720 frame: the video's (16:9, both shots) stops above the black band the 1 m near plane leaves
# along the side shot's bottom (gait.py, SHOTS); the GIF's and the strip's frame the side-on yak and its hooves.
VIDEO_CROP = (170, 30, 1170, 592)
YAK_CROP = (320, 40, 1020, 520)
HOOF_CROP = (330, 395, 1000, 480)


def instants(fps, seconds):
    """[(shot, index, seconds past 10:00)] for `seconds` of each shot; whole milliseconds, as WF_WALL_CLOCK takes them."""
    n = round(seconds * fps)
    return [(shot, i, round(start + i / fps, 3)) for shot, start in SHOTS.items() for i in range(n)]


def stamp(seconds):
    whole = int(seconds)
    return f'10:{whole // 60:02}:{whole % 60:02}.{round((seconds - whole) * 1000):03}'


def one_frame(engine, png, seconds, port, width, height):
    from debug_bridge_client import BridgeClient
    from PIL import Image
    indices = json.loads((HERE / 'actor-map.json').read_text())['indices']
    want = gait.at(seconds)
    cmd = [str(engine), f'-L{ROOT}/wflevels/yak_gait_study-standalone.iff', '-rate20', f'-width={width}', f'-height={height}',
           '--no-fps', '--vram-width=4096', '--vram-height=2048', '--vram-slot-width=1024', '--vram-slot-height=1024',
           '--vram-perm-width=1024', '--vram-perm-height=1024', '--debug-bind', '127.0.0.1', '--debug-port', str(port)]
    env = dict(os.environ, WF_WALL_CLOCK=stamp(seconds) + '@0', WF_REST_PORT='0')
    log = png.with_suffix('.log')
    with log.open('w') as handle:
        proc = subprocess.Popen(cmd, cwd=ROOT / 'wfsource/source/game', env=env, stdout=handle, stderr=subprocess.STDOUT)
        try:
            client = BridgeClient(port=port, timeout=60)
            try:
                watches = [(indices[name], mb) for name in ('Camera', gait.YAK) for mb in (3009, 3010, 3011)]
                for idx, mb in watches + [(indices['Player'], 1906)]:
                    client.watch(idx, mb)
                cam = [want['Camera', a] for a in 'xyz']
                yak = [want[gait.YAK, a] for a in 'xyz']

                def posed(_):
                    v = client.mailbox_values
                    return (v.get((indices['Player'], 1906), 0) > .5 and all(k in v for k in watches)
                            and all(abs(v[indices['Camera'], 3009 + k] - cam[k]) < .01 for k in range(3))
                            and all(abs(v[indices[gait.YAK], 3009 + k] - yak[k]) < .01 for k in range(3)))
                if not client.wait_for(posed, timeout=60):
                    raise RuntimeError(f'{png.name}: the camera or the yak never reached the reference pose; see {log}')
                client.send({'op': 'screenshot', 'filename': str(png)})
                reply = client.wait_for(lambda m: m.get('op') in ('screenshot_done', 'error'), timeout=60)
                if not reply or reply['op'] != 'screenshot_done':
                    raise RuntimeError(f'{png.name}: screenshot failed ({reply}); see {log}')
            finally:
                client.close()
        finally:
            if proc.poll() is None:
                proc.terminate()
            proc.wait(timeout=30)
    extrema = Image.open(png).convert('RGB').getextrema()
    if max(hi - lo for lo, hi in extrema) < 30:
        raise RuntimeError(f'{png.name}: no visible scene {extrema}')
    log.unlink()


def fingerprint(args):
    """What the frames depend on: the level file, the engine and the frame size. Frames left by an earlier run are reused
    (a run can resume) only while this is unchanged; otherwise a rebuilt level would be filmed with the old one's frames."""
    import hashlib
    h = hashlib.sha256()
    for path in (ROOT / 'wflevels/yak_gait_study-standalone.iff', args.engine.resolve()):
        h.update(path.read_bytes())
    h.update(f'{args.width}x{args.height}'.encode())
    return h.hexdigest()


def frames(args):
    out = args.out.resolve() / 'frames'
    stamp_file, mark = out / 'fingerprint', fingerprint(args)
    if out.exists() and (not stamp_file.exists() or stamp_file.read_text().strip() != mark):
        print(f'{out}: frames are from another level or engine build: rendering them all again', flush=True)
        shutil.rmtree(out)
    out.mkdir(parents=True, exist_ok=True)
    stamp_file.write_text(mark + '\n')
    todo = []
    for shot, i, seconds in instants(args.fps, args.seconds):
        png = out / shot / f'f{i:04}.png'
        png.parent.mkdir(parents=True, exist_ok=True)
        if not png.exists():
            todo.append((png, seconds))
    print(f'{len(todo)} frames to render with {args.jobs} engines', flush=True)

    def work(k):
        png, seconds = todo[k]
        one_frame(args.engine.resolve(), png, seconds, args.port + k % (4 * args.jobs), args.width, args.height)
        if k % 20 == 0:
            print(f'{k + 1}/{len(todo)} {png.parent.name}/{png.name} at {stamp(seconds)}', flush=True)

    with ThreadPoolExecutor(args.jobs) as pool:
        list(pool.map(work, range(len(todo))))
    (args.out.resolve() / 'frames.json').write_text(json.dumps({'fps': args.fps, 'seconds': args.seconds,
                                                                'shots': SHOTS, 'cycle': gait.CYCLE}, indent=2) + '\n')


def encode(args):
    from PIL import Image, ImageDraw
    src = args.out.resolve() / 'frames'
    meta = json.loads((args.out.resolve() / 'frames.json').read_text())
    fps = meta['fps']
    dest = args.dest.resolve()
    dest.mkdir(parents=True, exist_ok=True)
    ffmpeg = shutil.which('ffmpeg')
    assert ffmpeg, 'encode needs ffmpeg'
    work = args.out.resolve() / 'concat'
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir()
    k = 0
    for shot in SHOTS:                                       # side lap, then three-quarter lap: 28.8 s of one continuous clock
        for png in sorted((src / shot).glob('f*.png')):
            os.link(png, work / f'f{k:05}.png')
            k += 1
    video = dest / 'gait-study.mp4'
    subprocess.run([ffmpeg, '-y', '-v', 'error', '-framerate', str(fps), '-i', str(work / 'f%05d.png'),
                    '-vf', 'crop={2}:{3}:{0}:{1},scale=960:-2'.format(VIDEO_CROP[0], VIDEO_CROP[1], VIDEO_CROP[2] - VIDEO_CROP[0],
                                                                      VIDEO_CROP[3] - VIDEO_CROP[1]), '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '24', '-preset', 'slow',
                    '-movflags', '+faststart', str(video)], check=True)
    # the GIF: one gait cycle of the side shot, cropped to the yak, looping forever (seamless: a cycle is one stride)
    side = sorted((src / 'side').glob('f*.png'))[:round(meta['cycle'] * fps)]
    box = YAK_CROP
    gif = dest / 'gait-study-side.gif'
    pal = args.out.resolve() / 'palette.png'
    crop = f'crop={box[2] - box[0]}:{box[3] - box[1]}:{box[0]}:{box[1]},scale=480:-1:flags=lanczos'
    listing = args.out.resolve() / 'gif.txt'
    listing.write_text(''.join(f"file '{p}'\nduration {1 / fps}\n" for p in side))
    subprocess.run([ffmpeg, '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', str(listing),
                    '-vf', f'{crop},palettegen=max_colors=96', str(pal)], check=True)
    subprocess.run([ffmpeg, '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', str(listing), '-i', str(pal),
                    '-lavfi', f'{crop},fps={fps}[x];[x][1:v]paletteuse=dither=bayer:bayer_scale=4', '-loop', '0', str(gif)],
                   check=True)
    # the strip: eight instants a cycle apart by eighths, side shot, cropped low to the hooves, phase labelled
    tiles = []
    for j in range(8):
        i = round(j * meta['cycle'] * fps / 8)
        im = Image.open(side[i]).convert('RGB').crop(box)
        im = im.resize((im.width * 360 // im.height, 360), Image.LANCZOS)
        ImageDraw.Draw(im).text((8, 6), f'phase {j}/8  (t = {i / fps:.2f} s)', fill=(20, 20, 20))
        tiles.append(im)
    tw, th = tiles[0].size
    sheet = Image.new('RGB', (tw * 4, th * 2), (255, 255, 255))
    for j, im in enumerate(tiles):
        sheet.paste(im, ((j % 4) * tw, (j // 4) * th))
    sheet.save(dest / 'gait-study-strip.png', optimize=True)
    # the hooves: the band below the fur skirt, every eighth of a cycle, stacked so each hoof's track reads downwards
    rows = []
    for j in range(8):
        i = round(j * meta['cycle'] * fps / 8)
        im = Image.open(side[i]).convert('RGB').crop(HOOF_CROP)
        im = im.resize((im.width * 3 // 2, im.height * 3 // 2), Image.LANCZOS)
        ImageDraw.Draw(im).text((6, 4), f'{j}/8', fill=(20, 20, 20))
        rows.append(im)
    hooves = Image.new('RGB', (rows[0].width, rows[0].height * 8), (255, 255, 255))
    for j, im in enumerate(rows):
        hooves.paste(im, (0, j * im.height))
    hooves.save(dest / 'gait-study-hooves.png', optimize=True)
    three = sorted((src / 'three-quarter').glob('f*.png'))
    shutil.copyfile(three[len(three) // 3], dest / 'gait-study-three-quarter.png')
    for path in (video, gif, dest / 'gait-study-strip.png', dest / 'gait-study-hooves.png', dest / 'gait-study-three-quarter.png'):
        print(path, f'{path.stat().st_size / 1e6:.2f} MB')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('step', choices=('frames', 'encode'))
    ap.add_argument('--out', type=Path, default=ROOT / 'build-docker/yak-gait-study')
    ap.add_argument('--dest', type=Path, default=ROOT / 'docs/plans/2026-12-02-himalayan-monastery-cuckoo-village/yaks')
    ap.add_argument('--engine', type=Path, default=ROOT / 'build-docker/wf-game/src/engine/wf_game')
    ap.add_argument('--fps', type=int, default=20)
    ap.add_argument('--seconds', type=float, default=gait.LAP, help='seconds of each shot (default one lap)')
    ap.add_argument('--jobs', type=int, default=4)
    ap.add_argument('--port', type=int, default=18100)
    ap.add_argument('--width', type=int, default=1280)
    ap.add_argument('--height', type=int, default=720)
    args = ap.parse_args()
    frames(args) if args.step == 'frames' else encode(args)


if __name__ == '__main__':
    main()
