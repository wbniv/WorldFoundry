"""Bake optional Blender preview keys from the exported Mirror Cove director."""

import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from test_walden_pond_settings import director_frames


def bake(path):
    frames = []
    with TemporaryDirectory() as tmp, director_frames(Path(tmp)) as sample:
        for i in range(30 * 24):
            frame = sample(10, 0, elapsed=i / 24, **{"Wildlife timing": 1})
            if not frame["visitors"]:
                frames.append(None)
                continue
            ((name, position),) = frame["visitors"].items()
            frames.append(
                dict(
                    name=name,
                    position=position,
                    rotation=frame["rotation"],
                    shadow=frame.get("shadow"),
                    angles=[frame[1250 + j] for j in range(int(frame[1802]))],
                )
            )
    path.write_text(json.dumps(frames))


if __name__ == "__main__":
    bake(Path(sys.argv[1]))
