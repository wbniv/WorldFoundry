"""Check paired engine captures and report the lighting response of the relief."""

from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent


def frame(site, bearing, strength):
    with Image.open(HERE / f"{site}-{bearing}-{strength}.png") as image:
        assert image.size == (1280, 720)
        return np.asarray(image.convert("RGB"), dtype=np.int16)[:675]  # omit FPS


for site in ("Detail", "Cafe", "Farm"):
    changes = []
    for bearing in (30, 150):
        change = frame(site, bearing, 85) - frame(site, bearing, 0)
        assert not change[:60, 490:730].any(), f"{site} sky changed"
        if site == "Cafe":
            assert not change[250:290, 690:708].any(), "clock face changed"
        changes.append(change)
    # Exclude the village's ordinary lighting response by differencing the
    # raised-minus-flat images. The remaining effect must depend on bearing.
    response = np.max(np.abs(changes[1] - changes[0]), axis=2)
    fraction = np.mean(response >= 8)
    print(f"{site}  {fraction:.1%} of pixels changed by at least 8 levels")
    assert fraction > 0.001, f"{site} relief is insensitive to light direction"
