"""A chunk is read in whole sectors, header included. The Tourbillon's level data came out at 102396 bytes: with its 8-byte
header it ends 4 bytes into a new sector, the loader read one sector too few, and the engine refused the level."""
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.skipif(shutil.which("c++") is None, reason="needs a C++ compiler")
def test_every_chunk_size_is_read_whole(tmp_path):
    source = tmp_path / "sectors.cc"
    source.write_text('''#include "iff/chunksectors.hp"
int main() {
    for (int size = 0; size < 3 * 2048; ++size) {
        const int bytes = chunkSectorBytes(size, 2048);
        if (bytes % 2048 || bytes < size + 8 || bytes >= size + 8 + 2048) return 1;
    }
    return chunkSectorBytes(102396, 2048) == 104448 ? 0 : 2;
}''')
    exe = tmp_path / "sectors"
    subprocess.run(["c++", "-std=c++17", f"-I{ROOT / 'wfsource/source'}", str(source), "-o", str(exe)], check=True)
    assert subprocess.run([str(exe)]).returncode == 0


def test_the_loaders_use_it():
    for name in ("iff/disktoc.cc", "asset/assets.cc", "game/level.cc"):
        text = (ROOT / "wfsource/source" / name).read_text()
        assert "chunkSectorBytes(" in text and "_SECTOR_SIZE-(" not in text and "_SECTOR_SIZE - (" not in text, name
