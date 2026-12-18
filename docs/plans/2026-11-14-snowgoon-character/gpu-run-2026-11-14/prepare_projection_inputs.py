#!/usr/bin/env python3
"""Turn the white concept-sheet margin transparent for four-view UV projection."""
from pathlib import Path
import json

import numpy as np
from PIL import Image
from scipy import ndimage


RUN = Path(__file__).resolve().parent
SOURCE = RUN / "inputs"
OUT = RUN / "projection-inputs"
OUT.mkdir(exist_ok=False)
views = {}
for name in ("front", "left", "back", "right"):
    rgb = np.asarray(Image.open(SOURCE / f"{name}.png").convert("RGB"))
    # Candidate background pixels are near-neutral white. Flood only from the
    # canvas border so white snow inside closed black outlines remains opaque.
    near_white = (rgb.min(axis=2) >= 242) & ((rgb.max(axis=2) - rgb.min(axis=2)) <= 18)
    labels, _ = ndimage.label(near_white, structure=np.ones((3, 3), bool))
    border_labels = np.unique(np.concatenate((labels[0], labels[-1], labels[:, 0], labels[:, -1])))
    background = np.isin(labels, border_labels) & (labels > 0)
    background = ndimage.binary_dilation(background, iterations=1)
    alpha = np.where(background, 0, 255).astype(np.uint8)
    rgba = np.dstack((rgb, alpha))
    image = Image.fromarray(rgba, "RGBA")
    image.save(OUT / f"{name}.png")
    ys, xs = np.nonzero(alpha)
    views[name] = {
        "path": f"{name}.png",
        "size": list(image.size),
        "figureBox": [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1],
        "opaque_pixels": int((alpha > 0).sum()),
    }
(OUT / "manifest.json").write_text(json.dumps(views, indent=2) + "\n")
print(json.dumps(views, indent=2))
