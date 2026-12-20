"""Small linear companion map for three painted accents in Midnight Painters."""

import numpy as np

# Strength, gloss and roughness. Loose straw and branches retain ordinary paint.
ACCENTS = {
    "hay": (0.80, 0.24, 0.68),
    "needles": (0.51, 0.13, 0.78),
    "yellow": (0.35, 0.07, 0.90),
}
DETAILS = {"frond": "needles", "straw": "hay"}
# Trees framing the square and the southern approach, including the review view.
FEATURE_TREES = {
    "Cypress0",
    "Cypress2",
    "Cypress5",
    "Cypress12",
    "Cypress13",
    "Cypress43",
}


def surface(model, key):
    if key == "hay" and model.startswith("Harvest"):
        return key
    if key == "needles" and model in FEATURE_TREES:
        return key
    if key == "yellow" and model == "Square1":
        return key
    return "oil"


def smooth(a, passes=1):
    for _ in range(passes):
        for axis in (0, 1):
            a = (np.roll(a, 1, axis) + 2 * a + np.roll(a, -1, axis)) * 0.25
    return a


def bake(rgb, swatches):
    """Derive slopes from local pigment contrast inside each selected swatch."""
    size = len(rgb)
    result = np.empty_like(rgb)
    result[:] = (128, 128, 0)
    for key in ACCENTS:
        row, col = divmod(swatches.index(key), 3)
        # Blender pixels start at the bottom of this three-by-three atlas.
        row = 2 - row
        y = slice(row * size // 3, (row + 1) * size // 3)
        x = slice(col * size // 3, (col + 1) * size // 3)
        value = rgb[y, x] @ np.array([0.27, 0.62, 0.11], np.float32)
        fine = smooth(value)
        contrast = fine - smooth(fine, 8)
        edge = np.hypot(*np.gradient(fine))
        scale = max(float(np.percentile(edge, 85)), 0.012)
        crest = np.tanh(edge / scale)
        height = smooth(0.58 * np.tanh(contrast / scale) + 0.42 * crest)
        dy, dx = np.gradient(height)
        # V reverses on export. Centre the neutral value in its RGB555 bin.
        result[y, x, 0] = 132 - 312 * dx
        result[y, x, 1] = 132 + 312 * dy
        result[y, x, 2] = 248 * crest
    return np.clip(result, 0, 255) / 255
