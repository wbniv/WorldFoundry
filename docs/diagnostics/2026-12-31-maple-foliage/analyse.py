"""Make the offline frame plots from the two six-lap cast1 runs."""
import argparse
import gzip
import json
import math
from pathlib import Path
from statistics import mean

from foliage import HERE, MODES
from measure import CYCLE, HZ, cost, extract, reduce

ARCHIVE = HERE/'samples.json.gz'
PACKAGE = 'org.worldfoundry.wf_game.pondfoliage'
NAMES = list(MODES)


def spikes(sample):
    """Assign the longer presentation intervals to camera time, including switches."""
    first = math.ceil(sample['phase']) + 3
    elapsed = 0
    for interval in sample['intervals_ns']:
        elapsed += interval
        if interval * HZ / 1e9 < 2.5:
            continue
        clock = sample['phase'] + elapsed / 1e9
        second = clock % 60
        matched = first <= clock < first + CYCLE and 2 <= second < 58
        yield dict(mode=NAMES[int(clock // 60) % len(NAMES)], matched=matched,
                   second=round(second, 3), elapsed=round(elapsed / 1e9, 3),
                   scanlines=cost(interval))


def analyse(samples):
    assert len(samples) == 2
    result = reduce(samples, names=NAMES)
    for i, (sample, run) in enumerate(zip(samples, result['full'], strict=True)):
        run['spikes'] = list(spikes(sample))
        assert len(run['spikes']) == run['long']
        for key, mode in result['modes'].items():
            assert mode['runs'][i]['long'] == sum(
                s['matched'] and s['mode'] == key for s in run['spikes'])
    return result


def report(samples, result):
    for i, row in enumerate(result['full'], 1):
        print('Full run', i, {k: v for k, v in row.items() if k not in ('counts', 'spikes')})
        print('Excluded spikes', [s['second'] for s in row['spikes'] if not s['matched']])
    modes = result['modes']
    windows = [(10,15), (20,25), (21,31), (37,42), (47,52)]
    print('FPS windows', windows)
    for name, row in modes.items():
        print(name, {k: v for k, v in row.items() if k not in ('counts','runs')})
        print('  windows', [round(mean(row['counts'][a-2:b-2]), 2) for a,b in windows])
        for run, lap, base in zip(result['full'], row['runs'], modes['square']['runs'], strict=True):
            times = [s['second'] for s in run['spikes'] if s['mode'] == name and s['matched']]
            print('  FPS, gain, low, start, worst, at, long frames, first few',
                  round(lap['fps'], 3), round(lap['fps']-base['fps'], 3),
                  lap['low'], lap['at'], lap['worst'], lap['peak'], len(times), times[:12])
    for shift in (-1, 1):
        check = reduce(samples, shift=shift, names=NAMES)['modes']
        print('Offset', shift, 'max FPS change',
              max(abs(row['fps']-check[name]['fps']) for name, row in modes.items()))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--evidence', type=Path, help='Import coordinator run-1 and run-2')
    args = parser.parse_args()
    if args.evidence:
        samples = [extract(args.evidence/f'run-{n}', PACKAGE) for n in (1, 2)]
    else:
        samples = json.loads(gzip.decompress(ARCHIVE.read_bytes()))
    result = analyse(samples)
    report(samples, result)
    if args.evidence:
        data = json.dumps(samples, separators=(',', ':')).encode()
        ARCHIVE.write_bytes(gzip.compress(data, mtime=0))
    text = json.dumps(result, allow_nan=False, separators=(',', ':'))
    (HERE/'measurements.js').write_text('const laps = ' + text + ';\n')
