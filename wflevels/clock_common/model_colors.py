"""Author color variants using the existing actor RGB mailboxes and mesh exporter."""


def share_colors(objects, indices, script, tick, groups):
    """Each group lists actor names and the solid material slots allowed to vary.

    Put those slots first so they fit mailboxes 3037..3039. Leave geometry,
    textures and remaining materials to the exporter's exact comparison.
    Reserve global user mailbox 1812 for one-time initialization in these clocks.
    """
    writes = []
    for names, slots in groups:
        assert 1 <= len(slots) <= 3
        base = objects[names[0]].data.materials
        reference = [base[i] for i in slots]
        for name in names:
            mesh = objects[name].data
            order = list(slots) + [i for i in range(len(mesh.materials)) if i not in slots]
            materials = [mesh.materials[i] for i in order]
            for index, first in enumerate(reference):
                mat = materials[index]
                if mat != first:
                    assert mat.get("wf_prelit", False) == first.get("wf_prelit", False)
                    assert mat.get("wf_double_sided", False) == first.get("wf_double_sided", False)
                    color = mat.node_tree.nodes.get("Principled BSDF").inputs["Base Color"]
                    assert not color.is_linked
                    # Same float-to-byte conversion as export_level.py.
                    rgb = sum(int(c * 255) << shift for c, shift in zip(color.default_value, (16, 8, 0)))
                    writes.append(f"{rgb} {3037 + index} {indices[name]} write-actor-mailbox")
                    materials[index] = first
            for i, mat in enumerate(materials):
                mesh.materials[i] = mat
            for poly in mesh.polygons:
                poly.material_index = order.index(poly.material_index)
    marker = f": {tick}"
    assert script.count(marker) == 1
    init = "\n".join([marker, "1812 read-mailbox 0 = if", *writes, "1 1812 write-mailbox then"])
    return script.replace(marker, init)
