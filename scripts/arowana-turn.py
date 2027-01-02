"""Sample the level's zForth pose channels for the Blender turn and A3 plate."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
from test_arowana_motion import make_vm, assert_safe


def main(output):
    with TemporaryDirectory() as directory:
        run = make_vm(Path(directory))
        rows = run(f'reset 1 0 0 7.5 0\nstep 90 8192 {1/30}\nstep 120 16384 {1/30}\n', 'remote')
    assert_safe(rows)
    frames = []
    for row in rows[89:]:
        frames.append(dict(location=[row[k] for k in ('x', 'y', 'z')],
                           rotation=[row['roll'], -row['pitch'], row['yaw']],
                           pose=[row[f'pose{i}'] for i in range(36)]))
    output.write_text(json.dumps(frames) + '\n')


if __name__ == '__main__':
    main(Path(sys.argv[1]))
