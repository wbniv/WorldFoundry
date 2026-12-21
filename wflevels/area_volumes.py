"""Read passive placement volumes in centimetres for level directors."""

from pathlib import Path


def from_scene(objects, families, specs):
    """Read tagged ActBox or ActBoxOR volumes before the game scene is generated."""
    from mathutils import Vector

    patches = {
        key: (*spec[:3], [], []) for key, spec in zip(families, specs, strict=True)
    }
    for obj in objects:
        if not any(
            k in obj
            for k in ("placement_family", "placement_operation", "placement_shape")
        ):
            continue
        kind = Path(obj.get("wf_schema_path", "")).stem.lower()
        if kind not in ("actbox", "actboxor") or obj.type != "MESH":
            raise ValueError(f"{obj.name}: expected an ActBox or ActBoxOR mesh")
        family = obj.get("placement_family")
        op = obj.get("placement_operation")
        shape = obj.get("placement_shape")
        if (
            family not in patches
            or op not in ("Include", "Exclude")
            or shape not in ("Rectangle", "Circle")
        ):
            raise ValueError(
                f"{obj.name}: check placement_family, placement_operation and placement_shape"
            )
        # Use the actual mesh bounds after both object and parent transforms.
        corners = [obj.matrix_world @ Vector(v) for v in obj.bound_box]
        x, y, z = zip(*corners)
        if min(z) > 0 or max(z) < 0:
            raise ValueError(
                f"{obj.name}: volume must intersect the Z=0 placement plane"
            )
        cx, cy = (round(50 * (min(axis) + max(axis))) for axis in (x, y))
        w, h = (round(50 * (max(axis) - min(axis))) for axis in (x, y))
        if min(w, h) <= 0 or abs(cx) + w > 6000 or abs(cy) + h > 6000:
            raise ValueError(f"{obj.name}: empty or outside the 60 m placement bounds")
        if shape == "Circle" and w != h:
            raise ValueError(f"{obj.name}: a Circle needs equal X and Y dimensions")
        area = (cx, cy, w) if shape == "Circle" else (cx, cy, w, h)
        patches[family][3 if op == "Include" else 4].append(area)
    for family, patch in patches.items():
        if not patch[3]:
            raise ValueError(f"{family}: missing Include volume")
    return tuple(patches.values())
