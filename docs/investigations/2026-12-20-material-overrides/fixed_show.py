"""Freeze the authored scene and show clocks in a disposable comparison copy only."""
import argparse
from pathlib import Path


def freeze(data, minute, second):
    assert minute in (0, 45) and 0 <= second < 60
    # Preserve the level's byte layout, IDs and all assets. Scope changes to two
    # Forth words that only provide the director with its clock inputs.
    for name, replacement in (
        ("mg-scene-step", f"12 1813 mg! {minute*60+second} 1815 mg! 8000 1817 mg!"),
        ("mg-show-step", f"{8000*96+48+minute//15} 1830 mg! {second} 1831 mg! 45 1832 mg!"),
    ):
        token = f": {name}".encode()
        assert data.count(token) == 1
        start = data.index(token)
        end = data.index(b";", start) + 1
        word = f": {name} {replacement} ;".encode()
        assert len(word) <= end-start
        data = data[:start] + word.ljust(end-start) + data[end:]
    return data


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--minute", type=int, default=0)
    parser.add_argument("--second", type=int, default=10)
    args = parser.parse_args()
    data = Path("wflevels/monastery_village-standalone.iff").read_bytes()
    with args.output.open("xb") as out:
        out.write(freeze(data, args.minute, args.second))
