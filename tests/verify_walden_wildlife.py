"""Bake optional Blender preview keys from the exported Mirror Cove director."""

import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from test_walden_pond_settings import director_frames


SEASONS = ("spring", "summer", "autumn", "winter")


def bake(path, season=None):
    frames = []
    with TemporaryDirectory() as tmp, director_frames(Path(tmp)) as sample:
        for i in range(30 * 24):
            if season:
                state = sample(
                    10,
                    0,
                    elapsed=i / 24,
                    Season=1 + SEASONS.index(season),
                    **{
                        "Wildlife timing": 1,
                        "Time of day": 3,
                        "Seasonal ice": int(season == "winter"),
                        "Ducks": 1,
                        "Wakes": 1,
                    },
                )
                frames.append(state["seasonal"])
                continue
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
    path.write_text(
        json.dumps(dict(season=season, frames=frames) if season else frames)
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("path", type=Path)
    parser.add_argument("--season", choices=SEASONS)
    bake(**vars(parser.parse_args()))
