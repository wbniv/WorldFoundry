"""The Advent app's wf_args.txt must not cap the perm page below the level's cooked page.

Since b7ebf8f5d a one-room level cooks its textures into the perm page; Advent's is 2048 x 1920. The app's
wf_args.txt kept --vram-perm-width/height=1024 from before that change, so every launch of the 2026-12-12
build aborted on cast1 ("VideoMemory: the level's perm page is 2048x1920, over its 1024x1024 limit").
docs/plans/2026-12-03-advent-camera.md, "The Depth haze checkbox"; the rule is in
docs/plans/2026-12-04-single-room-levels-use-perm-vram.md ("Defaults change": an app keeps only its slot).
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = (ROOT / 'scripts' / 'advent-levels.sh').read_text()


def written_args():
    """Every argument list advent-levels.sh writes to wf_args.txt (the printf and the build-node writer)."""
    printf = re.search(r"printf '%s\\n' (.*?) > \"\$out/wf_args.txt\"", SCRIPT, re.S)
    assert printf, 'advent-levels.sh no longer writes wf_args.txt with printf'
    node = re.search(r'advent-assets/wf_args.txt"\)\.write_text\("(.*?)"\)', SCRIPT)
    assert node, 'advent-levels.sh no longer writes wf_args.txt through its build node'
    return [re.findall(r"'([^']+)'", printf.group(1)), [a for a in node.group(1).split('\\n') if a]]


def test_both_writers_agree():
    a, b = written_args()
    assert a == b


def test_no_perm_or_ceiling_override():
    for args in written_args():
        assert not any(a.startswith(('--vram-perm-', '--vram-width', '--vram-height')) for a in args), args
        assert '--vram-slot-width=2048' in args and '--vram-slot-height=2048' in args


def test_engine_perm_default_fits_the_cooked_page():
    vmem = (ROOT / 'wfsource' / 'source' / 'gfx' / 'vmem.cc').read_text()
    width = int(re.search(r'int VideoMemory::VRAMPermanentWidth\s*=\s*(\d+);', vmem).group(1))
    height = int(re.search(r'int VideoMemory::VRAMPermanentHeight\s*=\s*(\d+);', vmem).group(1))
    assert width >= 2048 and height >= 1920
