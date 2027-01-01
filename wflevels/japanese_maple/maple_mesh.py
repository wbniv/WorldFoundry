"""Build the same morph meshes for the measuring scene and garden clock."""
import bpy
import tree


def plant(texture, actor, pos=(0,0,0), include_full=False):
    layers = {}
    garden = {**tree.GARDEN, **dict(tree.card_layers())}
    for index,seed in enumerate(tree.SPECIMENS):
        def add(name,group,channel):
            key = f'S{seed}{name}' if index else name
            layers[key] = channel+index*tree.STRIDE
            make_group(key,group,layers[key],pos,texture,actor)
        for name,group in tree.garden_meshes(seed).items():
            add(name,group,garden[name])
        if include_full:
            for name,group in tree.generate(seed=seed).items():
                add(name,group,106 if name.startswith('Wood') else 108 if group.uv else 107)
    return layers


def surface(name, texture=None):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (1,1,1,1)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value = (1,1,1,1)
    if texture:
        node = mat.node_tree.nodes.new('ShaderNodeTexImage')
        node.image = bpy.data.images.load(str(texture),check_existing=True)
    return mat


def make_group(name,g,mailbox,pos,texture,actor):
    leaves = (mailbox-100)%tree.STRIDE+100 not in (103,106)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(g.pose[-1],[],g.faces)
    mesh.update()
    if g.uv:
        material = surface('Spray',texture)
        material['wf_alpha_cutout'] = True
        uv = mesh.uv_layers.new(name='UVMap')
        for loop in mesh.loops:
            uv.data[loop.index].uv = g.uv[loop.vertex_index]
    else:
        material = surface('Foliage' if leaves else 'Bark')
    material['wf_baked_vertex_color'] = True
    material['wf_prelit'] = True
    material['wf_double_sided'] = True
    mesh.materials.append(material)
    layer = mesh.color_attributes.new('shade','BYTE_COLOR','CORNER')
    for loop in mesh.loops:
        layer.data[loop.index].color_srgb = (*g.shades[loop.vertex_index],1)
    obj = actor(name,'platform',mesh=mesh,pos=pos,bounds=(-4,-4,-.3,4,4,5),
                fields={'Visibility Mailbox':mailbox})
    if mailbox not in (103,104,105,109):
        obj.hide_render = True
        obj.hide_set(True)
    obj['wf_baked_vertex_color'] = 'shade'
    obj['wf_morph'] = mesh['wf_morph'] = True
    obj.shape_key_add(name='Basis')
    for age,points in zip(tree.AGES[:-1],g.pose[:-1]):
        key = obj.shape_key_add(name=f'morph_age{age}',from_mix=False)
        for v,p in zip(key.data,points):
            v.co = p
        for t in tree.AGES:
            key.value = float(t==age)
            key.keyframe_insert('value',frame=t*30+1)
    wind = obj.shape_key_add(name='morph_wind',from_mix=False)
    wind.slider_min = -1
    for v,p in zip(wind.data,g.wind()):
        v.co = p
    # Preview the same autumn tint in Blender. Export keeps the vertex shade
    # independent of the runtime tint applied by the director.
    nodes,links = material.node_tree.nodes,material.node_tree.links
    if nodes.get('shade') is None:
        attr = nodes.new('ShaderNodeVertexColor')
        attr.name = attr.layer_name = 'shade'
        colour = attr.outputs['Color']
        if g.uv:
            tex = next(n for n in nodes if n.type=='TEX_IMAGE')
            # WF measures V from the top. Blender samples the same TGA from the bottom.
            uv = nodes.new('ShaderNodeTexCoord')
            invert = nodes.new('ShaderNodeVectorMath')
            invert.operation = 'MULTIPLY_ADD'
            invert.inputs[1].default_value = (1, -1, 1)
            invert.inputs[2].default_value = (0, 1, 0)
            links.new(uv.outputs['UV'], invert.inputs[0])
            links.new(invert.outputs['Vector'], tex.inputs['Vector'])
            links.new(tex.outputs['Alpha'],nodes.get('Principled BSDF').inputs['Alpha'])
            tex.image.pack()
            colour = tex.outputs['Color']
        mul = nodes.new('ShaderNodeMixRGB')
        mul.blend_type = 'MULTIPLY'
        mul.inputs[0].default_value = 1
        mul.inputs[2].default_value = (1,.064,.010,1) if leaves else (1,1,1,1)
        links.new(colour,mul.inputs[1])
        links.new(mul.outputs[0],nodes.get('Principled BSDF').inputs['Base Color'])


def prepare_export():
    # The exporter discovers the image via the direct Base Color link. Leave
    # the preview tint in the saved scene and supply the untinted source here.
    spray = bpy.data.materials['Spray'].node_tree
    tex = next(n for n in spray.nodes if n.type=='TEX_IMAGE')
    spray.links.new(tex.outputs['Color'],spray.nodes.get('Principled BSDF').inputs['Base Color'])
