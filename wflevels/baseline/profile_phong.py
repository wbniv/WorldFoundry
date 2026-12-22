"""Measure the same eight actors in place through the desktop debug bridge."""
import argparse
import csv
import json
import os
from pathlib import Path
import re
import statistics
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT/'tests'))
from debug_bridge_client import BridgeClient


def render_ns(pid, root=Path("/proc")):
    """i915 reports cumulative render engine occupancy per DRM client, shared by duplicated FDs."""
    clients = {}
    for fd in (root / str(pid) / 'fdinfo').iterdir():
        try:
            text = fd.read_text()
        except FileNotFoundError:
            continue
        busy = re.search(r'drm-engine-render:\s*(\d+) ns', text)
        if busy:
            client = re.search(r'drm-client-id:\s*(\d+)', text)[1]
            device = re.search(r'drm-pdev:\s*(\S+)', text)[1]
            clients[device, client] = int(busy[1])
    if not clients:
        raise RuntimeError('No per-client DRM render engine counters')
    return sum(clients.values())


def next_window(log, proc):
    deadline = time.monotonic()+20
    stats = {}
    while proc.poll() is None and time.monotonic() < deadline:
        line = log.readline()
        if not line:
            time.sleep(.002)
            continue
        if line.startswith('frame-window:'):
            stats['start'], stats['end'] = map(int, re.findall(r'ns=(\d+)', line))
            stats['gpu'] = render_ns(proc.pid)
            stats['lag'] = time.monotonic_ns()-stats['end']
        match = re.match(r'frame-(?:profile|count): (\S+) frames=(\d+) mean=([\d.]+)', line)
        if match and 'end' in stats:
            stats['frames'] = int(match[2])
            stats[match[1]] = float(match[3])
            if match[1] == 'matte-draws':
                return stats
    raise RuntimeError('Missing engine profile window')


def cost_window(log, proc, index, mode, writer):
    # Synchronize to the next engine boundary, then take six full intervals.
    seconds_total = frames_total = 0
    cpu_total = gpu_total = 0
    with Path(log.name).open(errors='replace') as reader:
        reader.seek(0, 2)
        prev = next_window(reader, proc)
        for part in range(6):
            row = next_window(reader, proc)
            assert row['start'] == prev['end'] and row['gpu'] >= prev['gpu']
            frames = row['frames']
            seconds = (row['end']-row['start'])/1e9
            gpu = (row['gpu']-prev['gpu'])/frames
            writer.writerow([index, mode, part+1, frames, seconds, frames/seconds,
                             row['total']*1e6, row['render']*1e6, gpu, row['lag'],
                             row['triangles'], row['draws'], row['static-draws']])
            seconds_total += seconds
            frames_total += frames
            cpu_total += row['total']*1e6*frames
            gpu_total += row['gpu']-prev['gpu']
            prev = row
    scale = 60*1125/1e9/frames_total
    print(f"{index} {mode} {frames_total/seconds_total:.2f} FPS over {seconds_total:.2f} s,"
          f" update + render CPU {cpu_total*scale:.1f}, GPU render engine {gpu_total*scale:.1f}"
          " normalized scanlines/frame (60 Hz, 1125 scanlines, no physical scanout measurement)",
          flush=True)


def measure(args, output):
    ids = json.loads((HERE/'actor-map.json').read_text())['indices']
    pots = [idx for name, idx in ids.items() if name.startswith('Teapot_')]
    assert len(pots) == 8
    binary = ROOT / 'engine/wf_game'
    cmd = [str(binary), '-L'+str(ROOT/'wflevels/baseline-standalone.iff'),
           '-width=1280', '-height=720', '--debug-bind', '127.0.0.1', '--debug-port', str(args.port),
           '--vram-width=5120', '--vram-height=2048', '--vram-slot-width=1024',
           '--vram-slot-height=1024', '--vram-perm-width=1024', '--vram-perm-height=1024',
           '--property=BaselineSettings.Time of day=2', '--property=BaselineSettings.Show framerate=1',
           '--property=BaselineSettings.Cel row=0',
           '--property=BaselineSettings.Phong row='+str(int(args.both)),
           '--static-mesh='+str(int(not args.stream))]
    if args.cost:
        cmd.append('--frame-profile')
    env = dict(os.environ, WF_REST_PORT='0', ASAN_OPTIONS='detect_leaks=0',
               LD_LIBRARY_PATH=str(ROOT/'engine/libs'), WF_WALL_CLOCK='2026-12-22T12:00:00@0')
    with output.with_suffix('.log').open('w') as log, output.open('w') as file:
        writer = csv.writer(file)
        if args.cost:
            writer.writerow(['window','mode','part','frames','seconds','fps','cpu_ns','render_ns',
                             'gpu_ns','lag_ns','triangles','draws','static_draws'])
        else:
            writer.writerow(['window', 'mode', 'elapsed_s', 'fps'])
        proc = subprocess.Popen(cmd, cwd=ROOT/'wfsource/source/game', env=env, stdout=log, stderr=log)
        bridge = None
        try:
            bridge = BridgeClient('127.0.0.1', args.port, timeout=45)
            bridge.watch(ids['Player'], 1903)
            for actor in pots:
                bridge.watch(actor, 3058)
            modes = ['both'] if args.both else ['flat', 'phong', 'flat']
            for index, mode in enumerate(modes*args.repeat, 1):
                # Isolate shader cost without changing any other draw, including the labels.
                for actor in pots:
                    bridge.set_mailbox(3058, int(mode == 'phong'), actor)
                time.sleep(10)
                assert proc.poll() is None
                assert all(bridge.mailbox_values.get((a, 3058)) == int(mode == 'phong') for a in pots)
                if args.cost:
                    cost_window(log, proc, index, mode, writer)
                    file.flush()
                    continue
                start = time.monotonic()
                with bridge._lock:
                    bridge._inbox.clear()
                samples = []
                while True:
                    elapsed = time.monotonic()-start
                    if elapsed >= 30:
                        break
                    with bridge._lock:
                        messages, bridge._inbox = bridge._inbox, []
                    for msg in messages:
                        if msg.get('op') == 'mailbox' and msg['mailbox'] == 1903 and msg['value'] > 0:
                            samples.append(msg['value'])
                            writer.writerow([index, mode, round(elapsed, 4), msg['value']])
                    time.sleep(.005)
                file.flush()
                assert proc.poll() is None and len(samples) >= 10
                print(index, mode, len(samples), 'samples, median FPS', round(statistics.median(samples), 2),
                      'p10', round(sorted(samples)[len(samples)//10], 2), flush=True)
        finally:
            if bridge:
                bridge.close()
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--port', type=int, default=7796)
    parser.add_argument('--cost', action='store_true', help='Profile thread CPU and Linux i915 render engine time')
    parser.add_argument('--stream', action='store_true')
    parser.add_argument('--both', action='store_true')
    parser.add_argument('--repeat', type=int, default=3)
    args = parser.parse_args()
    measure(args, args.output)
