"""Preview the non-emissive Crab Tanks floor with World Foundry's secondary lights."""
import math


def floor_preview(floor, ambient, lamps):
    """Build after export. Use editable Blender lamps and the authored material."""
    tree = floor.data.materials[0].node_tree
    nodes = tree.nodes

    def node(kind, label, x, y):
        item = nodes.new('ShaderNode' + kind)
        item.label = label
        item.location = (x, y)
        return item

    def connect(socket, value):
        if hasattr(value, 'node'):
            tree.links.new(value, socket)
        else:
            socket.default_value = value

    def driven(socket, owner, path, index=None):
        curve = socket.driver_add('default_value', index) if index is not None else socket.driver_add('default_value')
        driver = curve.driver
        driver.type = 'AVERAGE'
        ref = driver.variables.new()
        ref.type = 'SINGLE_PROP'
        target = ref.targets[0]
        target.id_type = owner.id_type
        target.id = owner
        target.data_path = path

    def vector(op, a, b, x, y):
        item = node('VectorMath', op, x, y)
        item.operation = op
        connect(item.inputs[0], a)
        if b is not None:
            connect(item.inputs['Scale' if op == 'SCALE' else 1], b)
        return item.outputs['Value' if op == 'DOT_PRODUCT' else 'Vector']

    def scalar(op, a, b, x, y):
        item = node('Math', op, x, y)
        item.operation = op
        connect(item.inputs[0], a)
        connect(item.inputs[1], b)
        return item.outputs[0]

    # The Floor export uses the material, unlike the prelit vertex-painted tanks.
    bsdf = nodes['Principled BSDF']
    tint = node('RGB', 'Floor material', -200, 800)
    tint.outputs[0].default_value = bsdf.inputs['Base Color'].default_value
    nodes.remove(bsdf)
    sky = node('RGB', 'Ambient', -200, 1050)
    for i, channel in enumerate(('Red','Green','Blue')):
        driven(sky.outputs[0], ambient, f'["wf_light{channel}"]', i)
    base = vector('MULTIPLY', tint.outputs[0], sky.outputs[0], 100, 800)

    # backend_modern.cc, WF_SCENE fixture loop. Use world space for positions
    # and normals so the footprint stays attached as the camera moves.
    spill = (0, 0, 0)
    for number, lamp in enumerate(lamps):
        y = -number * 1100
        geo = node('NewGeometry', 'Receiver', -2000, y)
        pos = node('CombineXYZ', lamp.name, -2000, y-440)
        color = node('RGB', 'Point colour', -200, y-310)
        for i in range(3):
            driven(pos.inputs[i], lamp, f'location[{i}]')
            driven(color.outputs[0], lamp.data, f'color[{i}]', i)
        radius = node('Value', 'Cutoff distance', -1750, y-650)
        driven(radius.outputs[0], lamp.data, 'cutoff_distance')
        watts = node('Value', 'Point watts', -1080, y-780)
        driven(watts.outputs[0], lamp.data, 'energy')
        ray = vector('SUBTRACT', pos.outputs[0], geo.outputs['Position'], -1760, y)
        direction = vector('NORMALIZE', ray, None, -1510, y)
        dot = vector('DOT_PRODUCT', direction, geo.outputs['Normal'], -1290, y)
        facing = scalar('MAXIMUM', dot, 0, -1070, y)
        d2 = vector('DOT_PRODUCT', ray, ray, -1510, y-350)
        r2 = scalar('MULTIPLY', radius.outputs[0], radius.outputs[0], -1510, y-650)
        relative = scalar('DIVIDE', d2, r2, -1290, y-350)
        fade = scalar('SUBTRACT', 1, relative, -1070, y-350)
        fade.node.use_clamp = True
        soft = scalar('ADD', 1, d2, -1070, y-560)
        weight = scalar('DIVIDE', fade, soft, -850, y-350)
        power = scalar('DIVIDE', watts.outputs[0], 4*math.pi, -850, y-780)
        incident = scalar('MULTIPLY', facing, weight, -630, y)
        strength = scalar('MULTIPLY', incident, power, -410, y)
        pool = vector('SCALE', color.outputs[0], strength, -180, y)
        spill = vector('ADD', spill, pool, 80, y)

    # The scene pass writes base² + base*spill. The compositor takes its
    # square root. Convert that display value to linear for Blender Standard.
    total = vector('ADD', base, spill, 350, 450)
    lit = vector('MULTIPLY', base, total, 570, 450)
    def gamma(value, exponent, x):
        item = node('Gamma', 'Power', x, 450)
        connect(item.inputs[0], value)
        item.inputs[1].default_value = exponent
        return item.outputs[0]

    display = gamma(lit, .5, 790)
    # This material stays above the linear toe and below the highlight shoulder.
    shifted = vector('ADD', display, (.055,)*3, 1010, 450)
    normalized = vector('SCALE', shifted, 1/1.055, 1230, 450)
    emission = node('Emission', 'Runtime floor', 1670, 450)
    connect(emission.inputs[0], gamma(normalized, 2.4, 1450))
    output = nodes['Material Output']
    output.location = (1890, 450)
    connect(output.inputs['Surface'], emission.outputs[0])
