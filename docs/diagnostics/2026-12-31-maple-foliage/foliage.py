"""Six moving pond laps. Only foliage switches change, leaving sway and mipmapping on."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]/'investigations/2026-12-31-mature-maple'))
import replay

KEYS = ('Early leaves', 'Tip leaves', 'Leaf sprays', 'Leaf cards')
MODES = {
    'square': (1, 1, 1, 0),
    'trimmed': (1, 1, 1, 1),
    'no-early': (0, 1, 1, 0),
    'no-tips': (1, 0, 1, 0),
    'no-sprays': (1, 1, 0, 0),
    'no-cards': (1, 0, 0, 0),
}
OUT = replay.ROOT/'build-docker/maple-foliage'


if __name__ == '__main__':
    if sys.argv[1:] == ['--check']:
        import check
        for i, (name, values) in enumerate(MODES.items()):
            check.check(i, name, values, KEYS, OUT)
    else:
        replay.prepare(OUT, KEYS, MODES)
