"""
World Foundry level import / export operators.

  WF_OT_import_level  — read a .lev text IFF → populate Blender scene
  WF_OT_export_level  — write Blender scene → .lev text IFF

Face hand: the engine and Blender both use (v1−v0)×(v2−v0). The exporter writes
Blender's triangle order directly, and the importer reads it directly. Models
produced before this convention change require the reviewed offline migration
in docs/plans/2026-10-16-blender-normal-convention-engine-wide.md.

.lev format (text IFF):

  { 'LVL'
      { 'OBJ'
          { 'NAME' "objname" }
          { 'VEC3' { 'NAME' "Position" }             { 'DATA' x y z } }
          { 'EULR' { 'NAME' "Orientation" }           { 'DATA' a b c } }
          { 'BOX3' { 'NAME' "Global Bounding Box" }   { 'DATA' x0 y0 z0 x1 y1 z1 } }
          { 'STR'  { 'NAME' "Class Name" }            { 'DATA' "typename" } }
          { 'I32'  { 'NAME' "field" } { 'DATA' 0l }  { 'STR' "0" } }
          { 'FX32' { 'NAME' "field" } { 'DATA' 0.0(1.15.16) } { 'STR' "0.0" } }
          { 'STR'  { 'NAME' "field" } { 'DATA' "val" } }
      }
      ...
  }

Coordinate system: both WF and Blender use right-hand Z-up.
  wf_to_bl and bl_to_wf are identity transforms.
  (The earlier Y↔Z swap was wrong — WF is Z-up, confirmed by
  mesh vertex data and Jolt physics output.)
"""

import math
import os
import re
import struct

import bpy
import bmesh
from bpy.props import StringProperty
from bpy_extras.io_utils import ExportHelper, ImportHelper

import wf_core

if os.environ.get("WF_SCENE_FILE"):
    try:
        from . import scene_file  # noqa: F401  (notes the files a level script reads)
    except ImportError:
        pass

# ── helpers shared with operators.py ─────────────────────────────────────────

SCHEMA_PATH_KEY = "wf_schema_path"


# Object colours are linear RGB. Keep preview helpers out of material exports.
VOLUME_COLORS = {
    "actbox": (1.0, .38, .03),       # amber
    "actboxor": (.05, .65, 1.0),     # sky blue
    "room": (.60, .25, 1.0),         # violet
    "collision": (1.0, .08, .40),    # pink
    "Include": (.06, .88, .40),      # mint
    "Exclude": (1.0, .12, .055),     # vermilion
}


def style_volume(obj, *, collision_only=False):
    """Style an editor volume without changing its WF fields or materials."""
    if obj.type != 'MESH':
        return False
    kind = os.path.splitext(os.path.basename(obj.get(SCHEMA_PATH_KEY, "")))[0].lower()
    if collision_only:
        role = "collision"
    elif kind in ("actbox", "actboxor", "room"):
        if obj.get("wf_Model Type") in ("Mesh", "Matte", "Scarecrow", "Emitter", 1, 2, 5, 6):
            return False
        op = obj.get("placement_operation")
        role = op if kind != "room" and op in ("Include", "Exclude") else kind
    else:
        return False
    obj.display_type = 'WIRE'
    obj.hide_render = True
    obj.color = (*VOLUME_COLORS[role], 1.0)
    return True


def style_level_volumes(objects):
    """Run after assigning schemas and placement tags, before saving a level."""
    count = sum(style_volume(obj) for obj in objects)
    if count:
        for screen in bpy.data.screens:
            for area in screen.areas:
                if area.type == 'VIEW_3D':
                    area.spaces.active.shading.wireframe_color_type = 'OBJECT'
    return count


def _prop_key(field_key: str) -> str:
    return f"wf_{field_key}"


def _seed_defaults(obj, schema):
    for field in schema.fields():
        if field.kind == "Section":
            sk = f"wf__open_{field.key}"
            if sk not in obj:
                obj[sk] = bool(field.default_raw)
            continue
        if field.kind in ("Group", "GroupEnd", "Skip", "Annotation"):
            continue
        if field.show_as == 6:
            continue
        key = _prop_key(field.key)
        if key in obj:
            continue
        if field.kind == "Float":
            obj[key] = field.default_display
        elif field.kind == "Bool":
            obj[key] = int(bool(field.default_raw))
        elif field.kind == "Enum":
            items = field.enum_items()
            idx = field.default_raw
            obj[key] = items[idx] if 0 <= idx < len(items) else (items[0] if items else "")
        elif field.kind in ("Str", "ObjRef", "FileRef"):
            obj[key] = ""
        else:
            obj[key] = field.default_raw


def _collect_values(obj, schema) -> dict:
    values = {}
    for field in schema.visible_fields():
        key = _prop_key(field.key)
        val = obj.get(key)
        if val is not None:
            values[field.key] = val
    return values


# ── text IFF parser ───────────────────────────────────────────────────────────

def _strip_line_comments(text: str) -> str:
    """Remove // comments that are not inside quoted strings."""
    result = []
    for line in text.splitlines():
        out = []
        in_str = False
        i = 0
        while i < len(line):
            c = line[i]
            if c == '"':
                in_str = not in_str
                out.append(c)
            elif not in_str and line[i:i+2] == '//':
                break
            else:
                out.append(c)
            i += 1
        result.append(''.join(out))
    return '\n'.join(result)


def _tokenize(text: str):
    """Yield tokens: '{', '}', ('str', value), ('tag', value), ('num', value), ('word', value)."""
    text = _strip_line_comments(text)
    i = 0
    n = len(text)
    while i < n:
        c = text[i]
        if c in ' \t\n\r':
            i += 1
        elif c == '{':
            yield ('{',)
            i += 1
        elif c == '}':
            yield ('}',)
            i += 1
        elif c == "'":
            # FOURCC tag: 'ABCD'
            j = i + 1
            while j < n and text[j] != "'":
                j += 1
            yield ('tag', text[i+1:j])
            i = j + 1
        elif c == '"':
            # Quoted string.  Handle standard C-style escapes so that
            # multi-line script text (`\n`, `\t`, `\\`, `\"`) survives
            # round-tripping — a bare `\n` → `n` strip (the previous
            # behaviour) corrupts every embedded newline in Director and
            # Player scripts.
            j = i + 1
            buf = []
            ESCAPES = {'n': '\n', 't': '\t', 'r': '\r', '0': '\0',
                       '\\': '\\', '"': '"', "'": "'"}
            while j < n and text[j] != '"':
                if text[j] == '\\' and j + 1 < n:
                    buf.append(ESCAPES.get(text[j+1], text[j+1]))
                    j += 2
                else:
                    buf.append(text[j])
                    j += 1
            yield ('str', ''.join(buf))
            i = j + 1
        elif c in '-0123456789.' or (c == '-' and i + 1 < n and text[i+1].isdigit()):
            # Number (possibly with (1.15.16) suffix and/or trailing 'l')
            j = i
            while j < n and (text[j] in '-0123456789.eE+' or
                              (text[j] == '(' and '.' in text[j:j+10])):
                if text[j] == '(':
                    k = text.find(')', j)
                    j = k + 1 if k >= 0 else j + 1
                else:
                    j += 1
            # eat optional trailing 'l'
            if j < n and text[j] == 'l':
                j += 1
            raw = text[i:j]
            # strip (1.15.16) suffix to get the float
            raw_clean = re.sub(r'\([^)]*\)', '', raw).rstrip('l').strip()
            try:
                yield ('num', float(raw_clean))
            except ValueError:
                yield ('word', raw)
            i = j
        elif c.isalpha() or c == '_':
            j = i
            while j < n and (text[j].isalnum() or text[j] in '_'):
                j += 1
            yield ('word', text[i:j])
            i = j
        else:
            i += 1


class _Parser:
    def __init__(self, tokens):
        self._toks = list(tokens)
        self._pos = 0

    def _peek(self):
        return self._toks[self._pos] if self._pos < len(self._toks) else None

    def _next(self):
        t = self._toks[self._pos]
        self._pos += 1
        return t

    def parse_chunk(self):
        """Parse { 'TAG' ... } → {'tag': str, 'children': list, 'scalars': list}"""
        t = self._next()
        assert t == ('{',), f"expected {{ got {t}"
        tag_tok = self._next()
        assert tag_tok[0] == 'tag', f"expected tag, got {tag_tok}"
        tag = tag_tok[1]
        children = []
        scalars = []
        while True:
            p = self._peek()
            if p is None or p == ('}',):
                break
            if p == ('{',):
                children.append(self.parse_chunk())
            elif p[0] in ('str', 'num', 'word'):
                scalars.append(self._next())
            else:
                self._next()  # skip unexpected
        close = self._next()
        assert close == ('}',), f"expected }} got {close}"
        return {'tag': tag, 'children': children, 'scalars': scalars}

    def parse_top(self):
        chunks = []
        while self._peek() is not None:
            if self._peek() == ('{',):
                chunks.append(self.parse_chunk())
            else:
                self._next()
        return chunks


def _parse_lev(text: str):
    tokens = _tokenize(text)
    parser = _Parser(tokens)
    top = parser.parse_top()
    # find LVL chunk
    for chunk in top:
        if chunk['tag'].strip() == 'LVL':
            return chunk
    return top[0] if top else None


def _child_by_tag(chunk, tag):
    for c in chunk['children']:
        if c['tag'].strip() == tag:
            return c
    return None


def _children_by_tag(chunk, tag):
    return [c for c in chunk['children'] if c['tag'].strip() == tag]


def _data_scalars(chunk):
    data = _child_by_tag(chunk, 'DATA')
    if data:
        return [t[1] for t in data['scalars'] if t[0] in ('num', 'str', 'word')]
    return []


def _name_value(chunk):
    """Return the DATA or STR content of a named chunk."""
    name_chunk = _child_by_tag(chunk, 'NAME')
    if name_chunk is None:
        return None, None
    name = name_chunk['scalars'][0][1] if name_chunk['scalars'] else ''
    data = _data_scalars(chunk)
    if not data:
        # some STR chunks use a nested STR instead of DATA
        str_chunk = _child_by_tag(chunk, 'STR')
        if str_chunk and str_chunk['scalars']:
            data = [str_chunk['scalars'][0][1]]
        elif str_chunk and str_chunk.get('children'):
            pass
    return name, data


# ── coordinate transform ──────────────────────────────────────────────────────

def wf_to_bl(wf_x, wf_y, wf_z):
    """WF Z-up → Blender Z-up (identity — both use right-hand Z-up)."""
    return (wf_x, wf_y, wf_z)


def bl_to_wf(bl_x, bl_y, bl_z):
    """Blender Z-up → WF Z-up (identity)."""
    return (bl_x, bl_y, bl_z)


# ── binary mesh reader ────────────────────────────────────────────────────────
#
# Parses a MODL .iff file and returns (vertices, faces, uvs).
#
# On-disk structs (all little-endian):
#   Vertex3DOnDisk  [24 bytes]: fixed32 u, v;  uint32 color;  fixed32 x, y, z
#   _TriFaceOnDisk  [ 8 bytes]: int16 v1, v2, v3, materialIndex
#
# fixed32 is 1.15.16 — divide raw int32 by 65536.0 to get float.

_FIXED32_SCALE = 1.0 / 65536.0
_VERTEX_SIZE   = 24   # sizeof(Vertex3DOnDisk)
_FACE_SIZE     =  8   # sizeof(_TriFaceOnDisk)


def _read_iff_chunks(data: bytes) -> dict:
    """Parse flat IFF children from a payload blob → {tag: bytes}."""
    chunks = {}
    off = 0
    while off + 8 <= len(data):
        tag  = data[off:off+4].decode('ascii', errors='replace').rstrip('\x00')
        size = struct.unpack_from('<I', data, off + 4)[0]
        off += 8
        payload = data[off:off + size]
        if tag in ('MSHD', 'UV2 ', 'NORM') and (tag in chunks or len(payload) != size):
            raise ValueError(f'Duplicate or truncated {tag}')
        chunks[tag] = payload
        off += size
        if size % 4:
            off += 4 - (size % 4)
    return chunks


def _load_mesh_iff(filepath: str):
    """
    Load a World Foundry MODL .iff and return (verts, faces, uvs) ready for Blender.

    verts — list of (x, y, z) in Blender space (Z-up)
    faces — list of (v1, v2, v3) int indices
    uvs   — list of (u, v) per vertex (parallel to verts)
    Returns None if the file cannot be parsed.
    """
    try:
        data = open(filepath, 'rb').read()
    except OSError:
        return None

    if len(data) < 8:
        return None

    # Outer MODL wrapper
    outer_tag  = data[0:4].decode('ascii', errors='replace').rstrip('\x00')
    outer_size = struct.unpack_from('<I', data, 4)[0]
    if outer_tag != 'MODL':
        return None

    inner = data[8:8 + outer_size]
    chunks = _read_iff_chunks(inner)

    vrtx_data = chunks.get('VRTX', b'')
    face_data  = chunks.get('FACE', b'')
    matl_data  = chunks.get('MATL', b'')

    if not vrtx_data or not face_data:
        return None

    n_verts = len(vrtx_data) // _VERTEX_SIZE
    n_faces = len(face_data) // _FACE_SIZE

    verts = []
    uvs   = []
    for i in range(n_verts):
        base = i * _VERTEX_SIZE
        u_raw, v_raw = struct.unpack_from('<ii', vrtx_data, base)
        # skip color (4 bytes at base+8)
        x_raw, y_raw, z_raw = struct.unpack_from('<iii', vrtx_data, base + 12)
        wf_x = x_raw * _FIXED32_SCALE
        wf_y = y_raw * _FIXED32_SCALE
        wf_z = z_raw * _FIXED32_SCALE
        # WF Y-up → Blender Z-up
        verts.append(wf_to_bl(wf_x, wf_y, wf_z))
        uvs.append((u_raw * _FIXED32_SCALE, v_raw * _FIXED32_SCALE))

    faces          = []
    face_mat_idxs  = []
    for i in range(n_faces):
        base = i * _FACE_SIZE
        v1, v2, v3, mat_idx = struct.unpack_from('<hhhh', face_data, base)
        faces.append((v1, v2, v3))          # WF and Blender share one face hand
        face_mat_idxs.append(mat_idx)

    _MATL_SIZE = 264  # sizeof(_MaterialOnDisk) = 4+4+256
    n_mats   = len(matl_data) // _MATL_SIZE
    materials = []
    for i in range(n_mats):
        base = i * _MATL_SIZE
        flags, color = struct.unpack_from('<iI', matl_data, base)
        tex = matl_data[base+8:base+264].split(b'\x00')[0].decode('ascii', errors='replace')
        materials.append({'flags': flags, 'color': color, 'tex': tex})

    if 'OPAC' in chunks:
        payload = chunks['OPAC']
        if len(payload) < 8:
            raise ValueError('Invalid OPAC material metadata header')
        version, count = struct.unpack_from('<II', payload)
        if version != 1 or count != n_mats or len(payload) != 8 + 4 * count:
            raise ValueError('Invalid OPAC material metadata')
        for i, material in enumerate(materials):
            value = struct.unpack_from('<I', payload, 8 + 4 * i)[0]
            if value > 65536:
                raise ValueError('OPAC opacity outside 0..1')
            material['opacity'] = value / 65536
    if 'MSHD' in chunks:
        _shader_module().decode(chunks['MSHD'], materials, filepath)
    if 'NORM' in chunks:
        if not materials or len(chunks['NORM']) != 4 * n_verts:
            raise ValueError(f'{filepath}: mismatched NORM count')
        normals = []
        for word, in struct.iter_unpack('<I', chunks['NORM']):
            vec = tuple(((((word >> shift) & 1023) ^ 512) - 512) / 511 for shift in (0, 10, 20))
            if word >> 30 or abs(math.hypot(*vec)-1) > .002:
                raise ValueError(f'{filepath}: invalid NORM vector')
            normals.append(vec)
        materials[0]['normals'] = normals
    if 'UV2 ' in chunks:
        if not materials or len(chunks['UV2 ']) != 4 * n_verts:
            raise ValueError(f'{filepath}: mismatched UV2 count')
        materials[0]['uv2'] = [(u/65535, v/65535) for u,v in struct.iter_unpack('<HH',chunks['UV2 '])]
    return verts, faces, uvs, face_mat_idxs, materials


def _make_blender_material(name: str, mat_info: dict, tex_path: str | None):
    """Create a Blender material with an optional Image Texture node."""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]

    r = ((mat_info['color'] >> 16) & 0xFF) / 255.0
    g = ((mat_info['color'] >>  8) & 0xFF) / 255.0
    b = ( mat_info['color']        & 0xFF) / 255.0
    bsdf.inputs['Base Color'].default_value = (r, g, b, 1.0)
    for key, value in mat_info.get('shader', {}).items():
        mat[key] = value
    opacity = mat_info.get('opacity', 1.0)
    if opacity < 1.0:
        mat['wf_opacity'] = opacity
        bsdf.inputs['Alpha'].default_value = opacity
        mat.surface_render_method = 'DITHERED'

    if tex_path:
        img = bpy.data.images.get(os.path.basename(tex_path))
        if img is None:
            img = bpy.data.images.load(tex_path)
        tex_node = mat.node_tree.nodes.new('ShaderNodeTexImage')
        tex_node.image = img
        uv_node = mat.node_tree.nodes.new('ShaderNodeUVMap')
        uv_node.uv_map = 'UVMap'
        nt = mat.node_tree
        nt.links.new(uv_node.outputs['UV'],       tex_node.inputs['Vector'])
        nt.links.new(tex_node.outputs['Color'],   bsdf.inputs['Base Color'])

    return mat


def _write_iff_chunk(tag: str, payload: bytes) -> bytes:
    """Serialize a single IFF chunk: 4-byte tag + LE size + payload + padding."""
    tag_bytes = tag.encode('ascii')[:4].ljust(4, b'\x00')
    size = len(payload)
    pad = (4 - size % 4) % 4
    return tag_bytes + struct.pack('<I', size) + payload + b'\x00' * pad


def _actor_refs_module():
    try:
        from . import actor_refs
    except ImportError:          # loaded outside the add-on package (tests, scripts)
        import actor_refs
    return actor_refs


def _scene_file_module():
    try:
        from . import scene_file
    except ImportError:          # loaded outside the add-on package
        import scene_file
    return scene_file


def _shader_module():
    try:
        from . import material_shaders
    except ImportError:
        import material_shaders
    return material_shaders


def _dfrm_module():
    try:
        from . import dfrm_chunk
    except ImportError:          # loaded outside the add-on package (tests, scripts)
        import dfrm_chunk
    return dfrm_chunk


def _mrph_module():
    try:
        from . import mrph_chunk
    except ImportError:          # loaded outside the add-on package (tests, scripts)
        import mrph_chunk
    return mrph_chunk


def _packed_textures_module():
    try:
        from . import packed_textures
    except ImportError:          # loaded outside the add-on package (tests, scripts)
        import packed_textures
    return packed_textures


def _material_image(mat):
    """The image node linked straight to the Principled Base Color, which is the one a mesh exports."""
    if mat is None or not mat.use_nodes:
        return None
    bsdf = next((n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    base_input = bsdf.inputs.get('Base Color') if bsdf else None
    if not base_input or not base_input.links:
        return None
    node = base_input.links[0].from_node
    return node.image if node.type == 'TEX_IMAGE' else None


def _texture_file_name(image) -> str:
    """The file name a mesh's MATL chunk gives textile for this image."""
    if image.packed_file:
        return _packed_textures_module().packed_file_name(image.filepath, image.name, image.packed_file.data)
    return os.path.basename(image.filepath or image.name)


def _packed_texture_writes(objects, directory: str):
    """Pictures packed in the .blend that the exported meshes use: ({file name: bytes}, [errors])."""
    used = {}
    companion_files = set()
    for obj in objects:
        if not (_has_mesh(obj) and getattr(obj.data, 'polygons', None)):
            continue
        for mat in obj.data.materials:
            image = _material_image(mat)
            if image is not None and image.packed_file:
                used[image.name_full] = image
            if mat is not None and mat.get('wf_shader') in ('IMPA', 'SKYI', 'LMAP'):
                key = 'wf_lightmap' if mat.get('wf_shader') == 'LMAP' else 'wf_relief'
                companion_files.add(str(mat.get(key, '')))
            if mat is not None and mat.get('wf_shader') == 'METL':
                companion_files.update(str(mat[key]) for key in ('wf_ALT1', 'wf_ALT2', 'wf_relief') if mat.get(key))
            if mat is not None and mat.get('wf_texture_palette', False):
                companion_files.add(str(mat.get('wf_palette_texture', '')))
    if companion_files:
        for image in bpy.data.images:
            if image.packed_file and _texture_file_name(image) in companion_files:
                used[image.name_full] = image
    errors, pictures = [], []
    for name, image in sorted(used.items()):
        if image.source == 'TILED':
            errors.append(f'packed picture "{name}" is a UDIM tile set; a mesh takes one picture')
        elif image.is_dirty:
            errors.append(f'packed picture "{name}" was painted on since it was packed; pack it again')
        else:
            pictures.append((name, _texture_file_name(image), image.packed_file.data))
    writes, refused = _packed_textures_module().plan_writes(pictures, directory)
    return writes, errors + refused


def _has_mesh(obj) -> bool:
    """Whether the exported actor names a mesh: an imported actor keeps what it was imported with."""
    orig_mesh = obj.get("wf_original_mesh_name", None)
    return bool((orig_mesh != "") if orig_mesh is not None else getattr(obj.data, 'polygons', None))


def _collect_morph(blobj):
    """MRPH inputs for one mesh, or None: target names and, per target, the
    shape key's position delta per Blender vertex and the name of its optional
    shade layer (a corner colour layer named like the key). Shape keys named
    ``morph_*``, in key order; ``wf_morph`` alone gives a pure tint chunk.
    docs/plans/2026-11-26-lava-lamp.md, E1."""
    mrph = _mrph_module()
    mesh = blobj.data
    keys = [k for k in (mesh.shape_keys.key_blocks if mesh.shape_keys else []) if k.name.startswith(mrph.PREFIX)]
    if not keys and not blobj.get('wf_morph', False):
        return None
    if len(keys) > mrph.MAX_TARGETS:
        raise ValueError(f'{blobj.name}: MRPH allows at most {mrph.MAX_TARGETS} morph_ shape keys, got {len(keys)}')
    if blobj.get('wf_lion_rig', False) or blobj.get('wf_dfrm_rig', False):
        raise ValueError(f'{blobj.name}: MRPH cannot share a mesh with LRIG or DFRM (one deformer per actor)')
    names, deltas, layers = [], [], []
    for key in keys:
        if key.relative_key is not None and key.relative_key != mesh.shape_keys.reference_key:
            raise ValueError(f'{blobj.name}: shape key {key.name} must be relative to the basis')
        names.append(mrph.target_name(key.name))
        deltas.append([tuple(k.co - v.co) for k, v in zip(key.data, mesh.vertices)])
        layers.append(key.name)
    return {'names': names, 'deltas': deltas, 'layers': layers}


def _dfrm_limits(pbone, name):
    """(ventral, dorsal, lateral, twist) degrees from a Limit Rotation constraint or wf_limits."""
    con = next((c for c in pbone.constraints if c.type == 'LIMIT_ROTATION'), None)
    if con is not None:
        import math
        if not (con.use_limit_x and con.use_limit_y and con.use_limit_z):
            raise ValueError(f'DFRM bone {name}: Limit Rotation must limit X, Y and Z')
        return (math.degrees(con.max_x), -math.degrees(con.min_x),
                math.degrees(max(abs(con.min_z), abs(con.max_z))),
                math.degrees(max(abs(con.min_y), abs(con.max_y))))
    if 'wf_limits' in pbone:
        return tuple(float(v) for v in pbone['wf_limits'])
    raise ValueError(f'DFRM bone {name} needs a Limit Rotation constraint or wf_limits')


def _dfrm_assign_action(ad, action):
    """Make ``action`` the active action and give it a slot.

    Blender 4.4+ (slotted actions) picks a slot on assignment only when one
    matches this armature. An action keyed on another armature, as when several
    seahorses share one set of clips, gets none: the pose then never moves and
    every frame would export as the rest pose. Fall back to the first slot.
    """
    ad.action = action
    if getattr(ad, 'action_slot', False) is None and len(getattr(action, 'slots', ())) > 0:
        ad.action_slot = action.slots[0]


def _collect_dfrm_rig(blobj):
    """Gather the DFRM inputs for one mesh: chain, transforms, weights, clips.

    The armature is the mesh's Armature modifier target (or its armature
    parent). By default chain bones are tail_00, tail_01, ... in order.
    A mesh with wf_dfrm_rig may set wf_dfrm_curves to a JSON string such as
    '[["left_00", "left_01"], ["right_00", "right_01"]]': each list is
    root-to-tip, and lists are ordered as the control-block curve records.
    Bone names must exist and occur once; the first curve needs at least two
    bones. The bind pose of each chain must be straight. Transform bones
    are head, eye_l and eye_r when present. Every action on the armature (its
    active action and NLA strips) is sampled at 30 fps; clip ids are 1-based
    in name order. See dfrm_chunk.py for the axis conventions.
    """
    import math
    dfrm = _dfrm_module()
    arm = next((m.object for m in blobj.modifiers if m.type == 'ARMATURE' and m.object), None)
    if arm is None and blobj.parent is not None and blobj.parent.type == 'ARMATURE':
        arm = blobj.parent
    if arm is None:
        raise ValueError('DFRM rig needs an Armature modifier or an armature parent')
    to_mesh = blobj.matrix_world.inverted() @ arm.matrix_world
    rot = to_mesh.to_3x3()
    bones = arm.data.bones
    if 'wf_dfrm_curves' in blobj:
        # JSON ordered bone-name lists; one chain keeps the legacy v1 encoding.
        groups = dfrm.parse_curve_names(blobj['wf_dfrm_curves'], bones)
    else:
        names = []
        while f'tail_{len(names):02d}' in bones:
            names.append(f'tail_{len(names):02d}')
        if not names:
            raise ValueError('DFRM rig has no tail_00 bone')
        groups = [names]
    chain_names = [name for group in groups for name in group]
    transform_names = [n for n in ('head', 'eye_l', 'eye_r') if n in bones]
    chains = []
    for group in groups:
        chain = []
        for name in group:
            b = bones[name]
            axes = rot @ b.matrix_local.to_3x3()
            bone = {'head': tuple(to_mesh @ b.head_local), 'tail': tuple(to_mesh @ b.tail_local),
                    'z_axis': tuple(axes.col[2]), 'limits': _dfrm_limits(arm.pose.bones[name], name)}
            if 'wf_half_width' in b:
                bone['half_width'] = float(b['wf_half_width'])
            chain.append(bone)
        chains.append(chain)
    transforms = []
    for name in transform_names:
        b, pb = bones[name], arm.pose.bones[name]
        con = next((c for c in pb.constraints if c.type == 'LIMIT_ROTATION' and c.use_limit_x), None)
        lo, hi = (math.degrees(con.min_x), math.degrees(con.max_x)) if con else (-180.0, 180.0)
        transforms.append({'pivot': tuple(to_mesh @ b.head_local),
                           'axis': tuple((rot @ b.matrix_local.to_3x3()).col[0]), 'lo': lo, 'hi': hi})
    groups = {g.index: g.name for g in blobj.vertex_groups}
    weights = [{groups[g.group]: g.weight for g in v.groups if g.group in groups} for v in blobj.data.vertices]
    bindings = dfrm.bind_vertices(weights, chain_names, transform_names)

    clips = []
    ad = arm.animation_data
    actions = set()
    if ad is not None:
        if ad.action is not None:
            actions.add(ad.action)
        for track in ad.nla_tracks:
            actions.update(st.action for st in track.strips if st.action is not None)
    if actions:
        scene = bpy.context.scene
        fps = scene.render.fps / scene.render.fps_base
        saved = (ad.action, ad.use_nla, scene.frame_current, scene.frame_subframe,
                 getattr(ad, 'action_slot', None))
        # Clearing an action leaves its last values on unkeyed channels.
        # Preserve the authored channels directly, without decomposing a
        # matrix (which can change Euler turns and negative scales).
        channels = ('location', 'rotation_euler', 'rotation_quaternion',
                    'rotation_axis_angle', 'scale')
        pose = [(bone, [tuple(getattr(bone, key)) for key in channels])
                for bone in arm.pose.bones]
        ad.use_nla = False
        try:
            for action in sorted(actions, key=lambda a: a.name):
                _dfrm_assign_action(ad, action)
                loop = bool(action.get('wf_loop', getattr(action, 'use_cyclic', False)))
                start, end = action.frame_range
                count = max(1, int(round((end - start) / fps * dfrm.FPS)) + (0 if loop else 1))
                frames = []
                for k in range(count):
                    frame = start + k * fps / dfrm.FPS
                    scene.frame_set(int(math.floor(frame)), subframe=frame - math.floor(frame))
                    row = []
                    for name in chain_names:
                        m = arm.pose.bones[name].matrix_basis.to_3x3()
                        row.extend(dfrm.decompose([list(r) for r in m]))
                    for name in transform_names:
                        m = arm.pose.bones[name].matrix_basis.to_3x3()
                        row.append(dfrm.angle_about_x([list(r) for r in m]))
                    frames.append(row)
                clips.append({'name': action.name, 'loop': loop, 'frames': frames})
        finally:
            ad.action, ad.use_nla = saved[0], saved[1]
            if saved[0] is not None and saved[4] is not None:
                ad.action_slot = saved[4]
            for bone, values in pose:
                for key, value in zip(channels, values):
                    setattr(bone, key, value)
            scene.frame_set(saved[2], subframe=saved[3])
    return {'chains': chains, 'transforms': transforms, 'bindings': bindings, 'clips': clips}


def _encode_mesh_iff(blobj, filepath: str) -> bytes:
    """
    Write a Blender mesh object as a World Foundry MODL binary .iff.

    Triangulates on the fly (does not modify the object).
    Positions and bind transforms use mesh-local Z-up coordinates.
    Return the complete bytes before assigning output names.
    """
    import bmesh as _bmesh
    import math
    mesh = blobj.data
    if mesh is None or not hasattr(mesh, 'vertices'):
        return b""

    rig = None
    if blobj.get('wf_lion_rig', False):
        names=('wf_lion_region','wf_lion_weight','wf_lion_pivot')
        if any(n not in mesh.attributes for n in names):
            raise ValueError('Lionfish rig requires region, weight and pivot point attributes')
        rig=[]
        for i in range(len(mesh.vertices)):
            region=int(mesh.attributes[names[0]].data[i].value)
            weight=float(mesh.attributes[names[1]].data[i].value)
            pivot=tuple(mesh.attributes[names[2]].data[i].vector)
            if not 0<=region<10 or not 0<=weight<=1 or not all(math.isfinite(v) for v in pivot):
                raise ValueError('Invalid lionfish rig point metadata')
            rig.append((region,round(weight*65536),*(round(v*65536) for v in pivot)))

    pose = None
    if blobj.get('wf_pose', False):
        try:
            from . import pose_chunk
        except ImportError:
            import pose_chunk
        pose = pose_chunk.collect(blobj)
    ragdoll = b''
    if blobj.get('wf_ragdoll'):
        try:
            from . import ragdoll_chunk
        except ImportError:
            import ragdoll_chunk
        arms = [m.object for m in blobj.modifiers if m.type == 'ARMATURE']
        names = [b.name for b in pose_chunk.joint_order(arms[0])] if pose is not None and arms else []
        if pose is not None and (pose[1] or blobj.data.shape_keys):
            raise ValueError(f"{blobj.name}: a ragdoll mesh bends by its joints only, without a wave or shape keys")
        ragdoll = _write_iff_chunk('RAGD', ragdoll_chunk.collect(blobj, pose[0] if pose is not None else [], names))

    # DFRM: per-vertex binding is part of the vertex identity,
    # like LRIG; offsets are computed from the final positions after the merge.
    dfrm_rig = _collect_dfrm_rig(blobj) if blobj.get('wf_dfrm_rig', False) else None
    dfrm_meta = ([(k, i, round(w * 65536)) for k, i, w in dfrm_rig['bindings']]
                 if dfrm_rig is not None else None)

    # MRPH: each target's position and shade delta is part of the vertex
    # identity too (a seam may carry different target shades).
    morph = _collect_morph(blobj)

    # Triangulate into a temporary bmesh
    bm = _bmesh.new()
    bm.from_mesh(mesh)
    _bmesh.ops.triangulate(bm, faces=bm.faces)

    uses_lightmap = any(mat and mat.get('wf_shader') == 'LMAP' for mat in mesh.materials)
    uv_layer = bm.loops.layers.uv.active
    light_layer = None
    if uses_lightmap:
        if len(mesh.uv_layers) < 2:
            bm.free()
            raise ValueError(f'{blobj.name}: LMAP requires a second UV map')
        uv_layer = bm.loops.layers.uv[mesh.uv_layers[0].name]
        light_layer = bm.loops.layers.uv[mesh.uv_layers[1].name]
    grain_layer = bm.loops.layers.float_vector.get('wf_grain')
    if grain_layer is not None and uses_lightmap:
        bm.free()
        raise ValueError(f'{blobj.name}: wf_grain and a lightmap share UV2')
    split_light = []
    normal_layer = bm.loops.layers.float_vector.get('wf_normal')
    split_normals = []
    color_name = blobj.get('wf_baked_vertex_color', '')
    color_layer = bm.loops.layers.color.get(color_name) if color_name else None
    if color_name and color_layer is None:
        bm.free()
        raise ValueError(f'{blobj.name}: missing corner byte color layer {color_name!r}')
    if color_layer is None and any(mat and mat.get('wf_baked_vertex_color', False) for mat in mesh.materials):
        bm.free()
        raise ValueError(f'{blobj.name}: baked material requires a vertex color layer')

    morph_layers = []
    if morph is not None:
        for name in morph['layers']:
            morph_layers.append(bm.loops.layers.color.get(name))
            if morph_layers[-1] is not None and color_layer is None:
                bm.free()
                raise ValueError(f'{blobj.name}: shade layer {name!r} needs a base vertex color layer')

    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()

    # Split vertices at UV seams: each unique (orig_vi, u_fixed, v_fixed) gets
    # its own VRTX entry.  This is necessary because VRTX stores one UV per
    # vertex — without splitting, seam edges pick up the wrong UV from whichever
    # loop was visited first.
    split_rig = []
    split_morph = []          # per split vertex: quantised MRPH deltas (empty without MRPH)
    split_verts = []          # list of (co, u, v, packed RGB)
    split_map   = {}          # (orig_vi, u_key, v_key, color) → new_vi

    face_triples = []         # list of (new_v1, new_v2, new_v3, mat_idx)

    for face in bm.faces:
        tri = []
        for loop in face.loops:
            orig_vi = loop.vert.index
            if uv_layer:
                u = loop[uv_layer].uv.x
                v = loop[uv_layer].uv.y
            else:
                u, v = 0.0, 0.0
            # Quantise to fixed-point to avoid spurious splits from float noise
            u_key = int(round(u * 65536))
            v_key = int(round(v * 65536))
            rgb = tuple(max(0, min(255, round(float(c) * 255))) for c in loop[color_layer][:3]) if color_layer else (255, 255, 255)
            packed_color = (rgb[0] << 16) | (rgb[1] << 8) | rgb[2]
            morph_meta = ()
            if morph is not None:
                mrph = _mrph_module()
                for t, layer in enumerate(morph_layers):
                    morph_meta += tuple(mrph.fixed(c) for c in morph['deltas'][t][orig_vi])
                    target = (tuple(max(0, min(255, round(float(c) * 255))) for c in loop[layer][:3])
                              if layer is not None else rgb)
                    morph_meta += tuple(mrph.shade((a - b) / 255) for a, b in zip(target, rgb))
            light_uv = ()
            if light_layer is not None:
                pair = loop[light_layer].uv
                if not all(0 <= c <= 1 for c in pair):
                    raise ValueError(f'{blobj.name}: UV2 outside unit square')
                light_uv = tuple(round(c*65535) for c in pair)
            elif grain_layer is not None:
                light_uv = _shader_module().encode_grain(loop[grain_layer])
            normal = ()
            if normal_layer is not None:
                n = loop[normal_layer]
                if not 0.998 <= n.length <= 1.002:
                    raise ValueError(f'{blobj.name}: wf_normal must be a unit vector')
                normal = (sum((round(c*511) & 1023) << (10*i) for i, c in enumerate(n)),)
            key = (orig_vi, u_key, v_key, packed_color, morph_meta, light_uv, normal)
            if key not in split_map:
                split_map[key] = len(split_verts)
                split_light.append(light_uv)
                split_normals.append(normal)
                split_verts.append((bm.verts[orig_vi].co.copy(), u, v, packed_color))
                split_rig.append((rig[orig_vi] if rig is not None else ()) +
                                 (dfrm_meta[orig_vi] if dfrm_meta is not None else ()) +
                                 (pose[2][orig_vi] if pose is not None else ()))
                split_morph.append(morph_meta)
            tri.append(split_map[key])
        face_triples.append((tri[0], tri[1], tri[2], face.material_index))

    # ── Canonicalize vertex + face order (deterministic export) ──────────────
    # split_verts/face_triples above are built in `bm.faces` encounter order,
    # which inherits the Blender mesh's internal polygon order. For meshes built
    # by `bpy.ops.object.join()` (goomba/koopa/…) that order is NON-deterministic
    # run-to-run, so the VRTX/FACE chunks churned every re-export with byte-
    # identical *geometry* (confirmed: identical vertex multiset, different order
    # — docs/investigations/2026-06-02-blender-export-nondeterminism.md). Re-key
    # vertices by their fixed-point (position, uv) so identical verts merge and
    # the order is canonical; remap + sort faces. Geometry/rendering unchanged;
    # the bytes are now reproducible.
    def _vkey(co, u, v, color):
        return (int(round(co.x * 65536)), int(round(co.y * 65536)), int(round(co.z * 65536)),
                int(round(u * 65536)), int(round(v * 65536)), color)
    # Metadata is part of identity: coincident roots with different rig roles
    # must not merge even when their position and UV are identical.
    keys = [_vkey(*v)+meta+mm+uv2+n for v,meta,mm,uv2,n in
            zip(split_verts, split_rig, split_morph, split_light, split_normals)]
    _canon={key:i for i,key in enumerate(sorted(set(keys)))}
    _old_to_new=[_canon[key] for key in keys]
    _canon_verts=[None]*len(_canon);_canon_rig=[None]*len(_canon);_canon_morph=[None]*len(_canon)
    for v,meta,mm,key in zip(split_verts,split_rig,split_morph,keys):
        _canon_verts[_canon[key]]=v;_canon_rig[_canon[key]]=meta;_canon_morph[_canon[key]]=mm
    split_verts=_canon_verts;split_rig=_canon_rig;split_morph=_canon_morph
    _faces = []
    for a, b, c, m in face_triples:
        na, nb, nc = _old_to_new[a], _old_to_new[b], _old_to_new[c]
        if na != nb and nb != nc and na != nc:   # drop tris collapsed by the merge
            _faces.append((na, nb, nc, m))
    _faces.sort()
    face_triples = _faces

    norm_chunk = b''
    if normal_layer is not None:
        if rig is not None or dfrm_meta is not None or pose is not None or morph is not None:
            raise ValueError(f'{blobj.name}: wf_normal requires a rigid mesh')
        normals = bytearray(4*len(_canon))
        for dst, packed in zip(_old_to_new, split_normals):
            struct.pack_into('<I', normals, dst*4, *packed)
        norm_chunk = _write_iff_chunk('NORM', normals)
    uv2_chunk = b''
    if uses_lightmap or grain_layer is not None:
        pairs = [None]*len(_canon)
        for dst, pair in zip(_old_to_new, split_light):
            pairs[dst] = pair
        uv2_chunk = _write_iff_chunk('UV2 ', b''.join(struct.pack('<HH', *pair) for pair in pairs))

    # Build VRTX payload
    vrtx = bytearray()
    for co, u, v, color in split_verts:
        wf_x, wf_y, wf_z = bl_to_wf(co.x, co.y, co.z)
        vrtx += struct.pack('<iiIiii',
                            int(u * 65536), int(v * 65536), color,
                            int(wf_x * 65536), int(wf_y * 65536), int(wf_z * 65536))

    # Build FACE payload
    face_data = bytearray()
    for v1, v2, v3, mat_idx in face_triples:
        face_data += struct.pack('<hhhh', v1, v2, v3, mat_idx)

    bm.free()

    # Build MATL payload from Blender material slots
    def _extract_mat_info(mat):
        flags = 0x00
        color = 0x00FFFFFF
        tex   = ""
        if mat is None or not mat.use_nodes:
            return flags, color, tex
        nt = mat.node_tree
        bsdf = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if bsdf is None:
            return flags, color, tex
        base_input = bsdf.inputs.get('Base Color')
        if base_input and base_input.links:
            from_node = base_input.links[0].from_node
            if from_node.type == 'TEX_IMAGE' and from_node.image:
                tex = _texture_file_name(from_node.image)
                flags = 0x02
        else:
            bc = base_input.default_value if base_input else None
            if bc:
                r = int(bc[0] * 255) & 0xFF
                g = int(bc[1] * 255) & 0xFF
                b = int(bc[2] * 255) & 0xFF
                color = (r << 16) | (g << 8) | b
        # A palette material must name its shared grayscale image explicitly.
        if mat.get('wf_texture_palette', False):
            tex=str(mat.get('wf_palette_texture',''))
            if not tex: raise ValueError('Palette material missing shared texture')
            flags |= 2|64
        if mat.get('wf_indexed_palette', False):
            if not tex or not (flags & 2): raise ValueError('Indexed palette material needs an index image')
            if flags & 64: raise ValueError('Indexed and two-color palettes cannot be combined')
            flags |= 128
        if mat.get('wf_double_sided', False): flags |= 8
        if mat.get('wf_prelit', False): flags |= 4
        if mat.get('wf_baked_vertex_color', False):
            if not (flags & 4): raise ValueError('Baked vertex colors require a prelit material')
            flags |= 1 | 32
        if mat.get('wf_alpha_cutout', False): flags |= 16
        if mat.get('wf_atlas_repeat', False): flags |= 2048
        return flags, color, tex

    mats = blobj.data.materials if blobj.data and blobj.data.materials else []
    matl = b''
    opacities = []
    shader_slots = []
    if mats:
        for mat in mats:
            mat_flags, mat_color, mat_tex = _extract_mat_info(mat)
            opacity = float(mat.get('wf_opacity', 1.0)) if mat else 1.0
            if not 0.0 <= opacity <= 1.0:
                raise ValueError(f'Material opacity outside 0..1: {opacity}')
            opacities.append(round(opacity * 65536))
            shader_slots.append((mat, mat_flags, mat_tex, opacity))
            tex_bytes = mat_tex.encode('ascii', errors='replace')[:255].ljust(256, b'\x00')
            matl += struct.pack('<iI', mat_flags, mat_color) + tex_bytes
    else:
        matl = struct.pack('<iI', 0, 0x00FFFFFF) + b'\x00' * 256

    # OPAC v1: uint32 version, uint32 count, then uint32 16.16 opacity
    # per MATL slot. Legacy MATL remains 264 bytes; absent OPAC is opaque.
    opac = b''
    if any(a < 65536 for a in opacities):
        payload = struct.pack('<II', 1, len(opacities))
        payload += struct.pack('<' + 'I' * len(opacities), *opacities)
        opac = _write_iff_chunk('OPAC', payload)
    lrig=b''
    if rig is not None:
        payload=struct.pack('<II',1,len(split_rig))
        payload+=b''.join(struct.pack('<Iiiii',*meta[:5]) for meta in split_rig)
        lrig=_write_iff_chunk('LRIG',payload)
    dfrm_chunk_bytes=b''
    if dfrm_rig is not None:
        bindings=[(meta[-3],meta[-2],meta[-1]/65536) for meta in split_rig]
        positions=[tuple(bl_to_wf(co.x,co.y,co.z)) for co,_u,_v,_c in split_verts]
        dfrm_chunk_bytes=_write_iff_chunk('DFRM',_dfrm_module().build_chunk_curves(
            dfrm_rig['chains'],positions,bindings,dfrm_rig['transforms'],dfrm_rig['clips']))
    mrph_chunk_bytes=b''
    if morph is not None:
        n=len(morph['names'])
        positions=[[tuple(v/65536 for v in mm[6*t:6*t+3]) for mm in split_morph] for t in range(n)]
        shades=[[tuple(v/_mrph_module().SHADE_ONE for v in mm[6*t+3:6*t+6]) for mm in split_morph] for t in range(n)]
        mrph_chunk_bytes=_write_iff_chunk('MRPH',_mrph_module().encode(morph['names'],positions,shades,len(split_verts)))
    pose_bytes = b''
    if pose is not None:
        pose_bytes = _write_iff_chunk('POSE', pose_chunk.encode(pose[0], pose[1], split_rig, morph is not None))
    mshd = b''
    if any(mat is not None and mat.get('wf_shader', 'STND') != 'STND' for mat in mats):
        mshd = _shader_module().encode(shader_slots, _write_iff_chunk, filepath)
    # Assemble MODL
    inner = (
        _write_iff_chunk('VRTX', bytes(vrtx)) + norm_chunk + uv2_chunk + lrig +
        _write_iff_chunk('MATL', matl) + opac + mshd +
        _write_iff_chunk('FACE', bytes(face_data)) + dfrm_chunk_bytes + mrph_chunk_bytes + pose_bytes + ragdoll
    )
    return _write_iff_chunk('MODL', inner)


def _write_mesh_iff(blobj, filepath: str) -> bool:
    modl = _encode_mesh_iff(blobj, filepath)
    if not modl:
        return False
    try:
        with open(filepath, 'wb') as f:
            f.write(modl)
        return True
    except OSError:
        return False


def _find_file_nocase(directory: str, filename: str) -> str | None:
    """Return the actual path for filename in directory, case-insensitively."""
    lower = filename.lower()
    try:
        for entry in os.listdir(directory):
            if entry.lower() == lower:
                return os.path.join(directory, entry)
    except OSError:
        pass
    return None


# ── OAD dir helpers ───────────────────────────────────────────────────────────

def _default_oad_dirs() -> list[str]:
    """Candidate OAD directories to search if none is explicitly set."""
    # TODO: replace this hardcoded path with an addon preference once Blender
    # allows opening a directory picker while a file-selector dialog is already
    # open (currently raises "Cannot activate a file selector dialog, one
    # already open").
    # TODO: replace with addon preference once Blender allows nested file pickers
    _HARDCODED_CANDIDATES = [
        "/home/will/WorldFoundry/wftools/wf_oad/tests/fixtures",
        "/home/will/WorldFoundry-wbniv/wftools/wf_oad/tests/fixtures",
        "/home/will/WorldFoundry/wftools/wf_oad/tests/fixtures",
    ]
    candidates = [p for p in _HARDCODED_CANDIDATES if os.path.isdir(p)]

    # Walk up from this file's real location to find wf_oad/tests/fixtures/ (realpath: the
    # add-on is often a symlink, e.g. /opt/wf-blender-scripts/addons/wf_blender in the Blender image)
    here = os.path.dirname(os.path.realpath(__file__))
    d = here
    for _ in range(6):
        fixtures = os.path.join(d, "wf_oad", "tests", "fixtures")
        if os.path.isdir(fixtures) and fixtures not in candidates:
            candidates.append(fixtures)
        oad = os.path.join(d, "levels.src", "oad")
        if os.path.isdir(oad) and oad not in candidates:
            candidates.append(oad)
        d = os.path.dirname(d)
    return candidates


def _find_oad(typename: str, oad_dir: str) -> str | None:
    """Return path to <typename>.oad, searching oad_dir then default locations."""
    lower = typename.lower()
    dirs = []
    if oad_dir and os.path.isdir(oad_dir):
        dirs.append(oad_dir)
    dirs.extend(_default_oad_dirs())
    for d in dirs:
        for fname in os.listdir(d):
            if fname.lower() == lower + '.oad':
                return os.path.join(d, fname)
    return None


# ── import operator ───────────────────────────────────────────────────────────

class WF_OT_import_level(bpy.types.Operator, ImportHelper):
    """Import a World Foundry .lev text IFF into the Blender scene"""
    bl_idname  = "wf.import_level"
    bl_label   = "Import WF Level (.lev)"
    bl_options = {'REGISTER', 'UNDO'}

    filename_ext = ".lev"
    filter_glob: StringProperty(default="*.lev", options={'HIDDEN'})

    oad_dir: StringProperty(
        name="OAD Directory",
        description="Directory containing .oad schema files",
        default="",
        subtype='DIR_PATH',
    )

    def invoke(self, context, event):
        # Pre-fill oad_dir from scene if set
        scene_oad = context.scene.get("wf_oad_dir", "")
        if scene_oad and not self.oad_dir:
            self.oad_dir = scene_oad
        return super().invoke(context, event)

    def execute(self, context):
        try:
            with open(self.filepath, 'r', encoding='utf-8', errors='replace') as f:
                text = f.read()
        except OSError as e:
            self.report({'ERROR'}, f"Cannot read file: {e}")
            return {'CANCELLED'}

        oad_dir = bpy.path.abspath(self.oad_dir) if self.oad_dir else ""

        # Save oad_dir to scene for next time
        if oad_dir:
            context.scene["wf_oad_dir"] = self.oad_dir

        lvl = _parse_lev(text)
        if lvl is None:
            self.report({'ERROR'}, "No LVL chunk found in file")
            return {'CANCELLED'}

        imported_objects = []
        skipped = 0

        for obj_chunk in _children_by_tag(lvl, 'OBJ'):
            name_chunk = _child_by_tag(obj_chunk, 'NAME')
            obj_name = name_chunk['scalars'][0][1] if (name_chunk and name_chunk['scalars']) else "wf_obj"

            # Position (VEC3)
            pos_wf = (0.0, 0.0, 0.0)
            vec3 = _child_by_tag(obj_chunk, 'VEC3')
            if vec3:
                d = _data_scalars(vec3)
                if len(d) >= 3:
                    pos_wf = (float(d[0]), float(d[1]), float(d[2]))

            # Bounding box (BOX3)
            bb_min_wf = (-0.5, -0.5, -0.5)
            bb_max_wf = ( 0.5,  0.5,  0.5)
            has_authored_bbox = False
            box3 = _child_by_tag(obj_chunk, 'BOX3')
            if box3:
                d = _data_scalars(box3)
                if len(d) >= 6:
                    bb_min_wf = (float(d[0]), float(d[1]), float(d[2]))
                    bb_max_wf = (float(d[3]), float(d[4]), float(d[5]))
                    has_authored_bbox = True

            # Class Name (STR with NAME "Class Name")
            typename = None
            for str_chunk in _children_by_tag(obj_chunk, 'STR'):
                n, d = _name_value(str_chunk)
                if n == "Class Name" and d:
                    typename = str(d[0])
                    break

            if typename is None:
                skipped += 1
                continue

            # Mesh Name field — look for a non-empty FILE/STR chunk named "Mesh Name"
            mesh_name = ""
            for chunk in obj_chunk['children']:
                tag = chunk['tag'].strip()
                if tag not in ('FILE', 'STR'):
                    continue
                nc = _child_by_tag(chunk, 'NAME')
                if nc and nc['scalars'] and nc['scalars'][0][1] == 'Mesh Name':
                    sc = _child_by_tag(chunk, 'STR')
                    if sc and sc['scalars']:
                        mesh_name = str(sc['scalars'][0][1]).strip()
                    break

            # Try to load actual mesh geometry (case-insensitive filename match)
            mesh_geo = None
            if mesh_name:
                level_dir = os.path.dirname(self.filepath)
                mesh_path = _find_file_nocase(level_dir, mesh_name)
                if mesh_path:
                    mesh_geo = _load_mesh_iff(mesh_path)

            # Orientation (EULR) — WF a,b,c → Blender rotation_euler
            rot_wf = (0.0, 0.0, 0.0)
            eulr = _child_by_tag(obj_chunk, 'EULR')
            if eulr:
                d = _data_scalars(eulr)
                if len(d) >= 3:
                    rot_wf = (float(d[0]), float(d[1]), float(d[2]))

            # Derive Blender location from BB centre
            cx_wf = (bb_min_wf[0] + bb_max_wf[0]) * 0.5
            cy_wf = (bb_min_wf[1] + bb_max_wf[1]) * 0.5
            cz_wf = (bb_min_wf[2] + bb_max_wf[2]) * 0.5
            bl_loc = wf_to_bl(cx_wf, cy_wf, cz_wf)

            if mesh_geo:
                # Real mesh geometry — vertices already in Blender space
                verts, faces, uvs, face_mat_idxs, materials = mesh_geo
                mesh = bpy.data.meshes.new(obj_name)
                mesh.from_pydata(verts, [], faces)
                mesh.update()

                # UV layer
                if uvs:
                    uv_layer = mesh.uv_layers.new(name="UVMap")
                    for poly in mesh.polygons:
                        for li in poly.loop_indices:
                            vi = mesh.loops[li].vertex_index
                            uv_layer.data[li].uv = uvs[vi]

                if materials and 'normals' in materials[0]:
                    directions = mesh.attributes.new('wf_normal', 'FLOAT_VECTOR', 'CORNER')
                    for loop in mesh.loops:
                        directions.data[loop.index].vector = materials[0]['normals'][loop.vertex_index]
                if materials and 'uv2' in materials[0]:
                    if any((m.get('shader') or {}).get('wf_shader') == 'METL' for m in materials):
                        grain = mesh.attributes.new('wf_grain', 'FLOAT_VECTOR', 'CORNER')
                        for loop in mesh.loops:
                            pair = materials[0]['uv2'][loop.vertex_index]
                            grain.data[loop.index].vector = _shader_module().decode_grain([round(c*65535) for c in pair])
                    else:
                        second = mesh.uv_layers.new(name="Lightmap")
                        for loop in mesh.loops:
                            second.data[loop.index].uv = materials[0]['uv2'][loop.vertex_index]
                        mesh.uv_layers.active_index = 0
                blobj = bpy.data.objects.new(obj_name, mesh)
                # Place object at actual WF world position (not bbox center).
                # Mesh vertices are already in WF local space relative to this origin.
                blobj.location = wf_to_bl(pos_wf[0], pos_wf[1], pos_wf[2])

                # Materials
                level_dir = os.path.dirname(self.filepath)
                for i, mat_info in enumerate(materials):
                    tex_path = None
                    if mat_info['tex']:
                        tex_path = _find_file_nocase(level_dir, mat_info['tex'])
                    mat_name = mat_info['tex'] or f"{obj_name}_mat{i}"
                    mat = _make_blender_material(mat_name, mat_info, tex_path)
                    blobj.data.materials.append(mat)

                # Per-face material index
                for poly in blobj.data.polygons:
                    if poly.index < len(face_mat_idxs):
                        poly.material_index = face_mat_idxs[poly.index]
            else:
                # Fallback: box sized to bounding box.
                # Scale and translate vertices in mesh-local space so the box
                # matches the WF local bbox exactly, then place the object at
                # pos_wf (object scale stays identity to preserve round-trip).
                sx = max(bb_max_wf[0] - bb_min_wf[0], 0.01)  # WF X → Blender X
                sy = max(bb_max_wf[1] - bb_min_wf[1], 0.01)  # WF Y → Blender Y
                sz = max(bb_max_wf[2] - bb_min_wf[2], 0.01)  # WF Z → Blender Z
                cx_local = (bb_min_wf[0] + bb_max_wf[0]) * 0.5
                cy_local = (bb_min_wf[1] + bb_max_wf[1]) * 0.5
                cz_local = (bb_min_wf[2] + bb_max_wf[2]) * 0.5

                mesh = bpy.data.meshes.new(obj_name)
                bm = bmesh.new()
                bmesh.ops.create_cube(bm, size=1.0)
                # Unit cube has verts at ±0.5; scale to extents then shift to bbox center.
                bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
                bmesh.ops.translate(bm, verts=bm.verts,
                                    vec=(cx_local, cy_local, cz_local))
                bm.to_mesh(mesh)
                bm.free()

                blobj = bpy.data.objects.new(obj_name, mesh)
                blobj.location = wf_to_bl(pos_wf[0], pos_wf[1], pos_wf[2])

            # Both WF and Blender are Z-up — rotation axes map directly.
            blobj.rotation_euler = (rot_wf[0], rot_wf[1], rot_wf[2])

            # Remember whether the source .lev had a Mesh Name.  Abstract
            # actors (camera, director, matte…) have none; the bbox-cube
            # fallback still gives them mesh data in Blender, but the
            # exporter must not re-emit a Mesh Name for them.
            blobj["wf_original_mesh_name"] = mesh_name
            if not mesh_geo:
                mesh["wf_bbox_proxy"] = True

            # Preserve the authored bbox so round-trip emits the exact same
            # BOX3.  Original .lev files often have bboxes wider than the
            # raw mesh extent (Max's collision-box authoring); recomputing
            # from mesh vertices would shrink the bbox and break runtime
            # coarse-collision checks for static platforms.
            #
            # Also remember whether the source .lev had a BOX3 at all.
            # max2lev.cc:374 (`process_bounding_box`) only emits BOX3 for
            # geometry objects; cameras / camshots / directors / mattes
            # get none, and iff2lvl defaults + expand_thin_bbox fills in
            # (-0.25,-0.25,-0.25)-(0,0,0).  Round-trip must skip BOX3
            # emission for those, or the default-path behaviour diverges
            # from the oracle.
            blobj["wf_had_authored_bbox"] = has_authored_bbox
            if has_authored_bbox:
                blobj["wf_original_bbox"] = (
                    float(bb_min_wf[0]), float(bb_min_wf[1]), float(bb_min_wf[2]),
                    float(bb_max_wf[0]), float(bb_max_wf[1]), float(bb_max_wf[2]),
                )

            context.collection.objects.link(blobj)

            # Editor Label is export metadata, not an OAD field: adding it to
            # actor.inc would shift every existing type's payload layout.
            for chunk in _children_by_tag(obj_chunk, 'STR'):
                name, value = _name_value(chunk)
                if name == "Editor Label" and value:
                    blobj["wf_Editor Label"] = str(value[0])
                    break

            # Import PATH animation data (if present)
            try:
                _import_path_block(blobj, obj_chunk, context.scene)
            except Exception as e_path:
                self.report({'WARNING'}, f"{obj_name}: PATH import error: {e_path}")

            # Attach OAD schema
            oad_path = _find_oad(typename, oad_dir)
            if oad_path:
                blobj[SCHEMA_PATH_KEY] = oad_path
                try:
                    schema = wf_core.load_schema(oad_path)
                    _seed_defaults(blobj, schema)
                    # Populate field values from remaining chunks
                    _apply_field_chunks(blobj, schema, obj_chunk)
                except LevConsistencyError as e_corrupt:
                    # Corrupt source — abort the whole import loudly rather than
                    # importing a wrong value (per 2026-05-22 camshot round-trip plan).
                    self.report({'ERROR'}, str(e_corrupt))
                    return {'CANCELLED'}
                except Exception as e:
                    self.report({'WARNING'}, f"{obj_name}: schema error: {e}")
            else:
                self.report({'WARNING'}, f"{obj_name}: no .oad for '{typename}'")

            imported_objects.append(blobj)

        style_level_volumes(imported_objects)
        self.report({'INFO'}, f"Imported {len(imported_objects)} objects ({skipped} skipped)")
        return {'FINISHED'}


class LevConsistencyError(Exception):
    """A .lev field is internally inconsistent (e.g. an enum whose DATA index
    and STR label disagree). Raised during import to hard-fail rather than
    silently guess which value is correct — the source must be regenerated."""


def _apply_field_chunks(blobj, schema, obj_chunk):
    """Populate wf_ custom properties from field chunks in an OBJ."""
    # Build a map from field name → field for quick lookup
    field_by_name = {}
    for field in schema.fields():
        field_by_name[field.label.lower()] = field
        field_by_name[field.key.lower()] = field

    skip_names = {"position", "orientation", "global bounding box", "class name"}

    for chunk in obj_chunk['children']:
        tag = chunk['tag'].strip()
        if tag not in ('I32', 'FX32', 'STR', 'F32'):
            continue
        name_chunk = _child_by_tag(chunk, 'NAME')
        if not name_chunk or not name_chunk['scalars']:
            continue
        field_name = str(name_chunk['scalars'][0][1])
        if field_name.lower() in skip_names:
            continue

        field = field_by_name.get(field_name.lower())
        if field is None:
            continue

        prop_key = _prop_key(field.key)
        data = _data_scalars(chunk)
        str_val = None
        str_child = _child_by_tag(chunk, 'STR')
        if str_child and str_child['scalars']:
            # WF IFF allows C-style adjacent-string concatenation
            # within a STR chunk: `{ 'STR' "line 1\n" "line 2\n" }` is
            # one logical string.  The tokenizer emits each as a
            # separate `('str', …)` scalar; concatenate them all.
            # Without this, multi-line script text (Director + Player
            # in snowgoons) gets truncated to the first line only.
            str_val = "".join(
                s[1] for s in str_child['scalars'] if s[0] == 'str'
            )
        if not data and tag == 'STR' and str_val is not None:
            # XDATA/string fields store value in a nested STR child, not DATA
            data = [str_val]
        if not data and str_val is None:
            continue

        if field.kind == "Int" or field.kind == "Bool":
            if data:
                try:
                    blobj[prop_key] = int(float(data[0]))
                except (ValueError, TypeError):
                    pass
        elif field.kind == "Float":
            if data:
                try:
                    blobj[prop_key] = float(data[0])
                except (ValueError, TypeError):
                    pass
        elif field.kind == "Enum":
            # Enum values may come as a DATA int (index) and/or a nested STR
            # label, e.g. `{ 'I32' { 'NAME' "Rotation" } { 'DATA' 1l } { 'STR' "Track" } }`.
            # When BOTH a DATA index and a STR *label* are present they must
            # agree: a disagreement means a corrupt .lev (e.g. a stale/buggy
            # decompile that wrote `DATA 0` alongside `STR "Track"`, which would
            # otherwise silently import as the wrong enum value — this is what
            # dropped the snowgoons CamShot from Track/Relative to Fixed/Absolute).
            # Hard-fail instead of guessing. A numeric STR (e.g. "1") is not a
            # label, so no cross-check applies and the DATA index is used.
            items = field.enum_items()
            data_idx = None
            if data:
                try:
                    data_idx = int(float(data[0]))
                except (ValueError, TypeError):
                    data_idx = None
            str_idx = items.index(str_val) if (str_val is not None and str_val in items) else None
            if (data_idx is not None and 0 <= data_idx < len(items)
                    and str_idx is not None and data_idx != str_idx):
                raise LevConsistencyError(
                    f"{blobj.name}: enum field {field_name!r} is corrupt — "
                    f"DATA index {data_idx} ({items[data_idx]!r}) disagrees with "
                    f"STR label {str_val!r} (index {str_idx}). Regenerate the .lev "
                    f"source (likely a stale/buggy decompile).")
            if str_idx is not None:
                blobj[prop_key] = items[str_idx]
            elif data_idx is not None and 0 <= data_idx < len(items):
                blobj[prop_key] = items[data_idx]
        elif field.kind in ("Str", "ObjRef", "FileRef", "Skip", "Annotation"):
            if data:
                blobj[prop_key] = str(data[0])


# ── export helper ─────────────────────────────────────────────────────────────

def scene_index_map(context) -> dict[int, str]:
    """{actor_idx: blender_obj_name} for the live debug bridge.

    Mirrors levcomp-rs `lev_parser::name_to_index`: the engine numbers actors
    1-based in `.lev` write order, and the exporter writes exactly the
    schema-bearing objects in `context.scene.objects` iteration order (see
    `export_scene_to_lev` below). Reproducing that order here keeps the bridge's
    name↔idx map in lockstep with the running level.
    """
    return {
        i + 1: o.name
        for i, o in enumerate(o for o in context.scene.objects if o.get(SCHEMA_PATH_KEY))
    }


def _sanitize_mesh_name(name: str) -> str:
    """Datablock name → filename-safe slug (lowercase, runs of non-alnum → '_')."""
    import re
    return re.sub(r'[^a-z0-9]+', '_', name.lower()).strip('_')


def color_matte_names(objects) -> list[str]:
    """Names of the matte actors whose Matte Type is Color. The engine clears every frame
    to that matte's Background Color (game/matte.cc), so a level may hold one."""
    def is_matte(o):
        return os.path.splitext(os.path.basename(str(o.get(SCHEMA_PATH_KEY, ""))))[0] == "matte"
    return [o.name for o in objects if is_matte(o) and o.get("wf_Matte Type") in ("Color", 1)]


def is_mesh_matte(obj) -> bool:
    """A matte actor whose Matte Type is Mesh: its mesh is drawn round the camera behind the world
    (game/level.cc, Level::RenderMeshMattes), so its Model Type is Matte, not Mesh."""
    return (os.path.splitext(os.path.basename(str(obj.get(SCHEMA_PATH_KEY, ""))))[0] == "matte"
            and obj.get("wf_Matte Type") in ("Mesh", 3))


def meshless_mesh_matte_names(objects) -> list[str]:
    """Names of the Mesh mattes with no faces to draw (the export refuses them)."""
    return [o.name for o in objects if is_mesh_matte(o)
            and not (getattr(o, "data", None) is not None and getattr(o.data, "polygons", None))]


def _resolve_mesh_names(records):
    """Resolve (actor, requested name, automatic name, bytes) before touching files."""
    by_actor, outputs, owners, canonical = {}, {}, {}, {}
    ordered = sorted(records)
    # Reserve explicit names first. Byte keys check equality even on hash collisions.
    for actor, requested, auto, data in ordered:
        if not requested:
            continue
        name = requested.lower()
        if name in outputs and outputs[name] != data:
            other = outputs[name]
            offset = next((i for i, (a, b) in enumerate(zip(other, data)) if a != b),
                          min(len(data), len(other)))
            raise ValueError(f"{name}: {owners[name]} and {actor} differ at mesh byte {offset}")
        if data in canonical and name not in outputs:
            print(f"Identical mesh under distinct explicit names: {canonical[data]}, {name}")
        outputs[name] = data
        owners[name] = actor
        by_actor[actor] = name
        canonical[data] = min(name, canonical.get(data, name))
    for actor, requested, auto, data in ordered:
        if requested:
            continue
        if data not in canonical:
            name = auto.lower()
            i = 0
            while name in outputs:
                i += 1
                name = f"{auto[:-4].lower()}_{i}.iff"
            outputs[name] = data
            canonical[data] = name
        by_actor[actor] = canonical[data]
    return by_actor, outputs


def _plan_mesh_exports(objects, mesh_dir, level_dir):
    records, external = [], set()
    directory = mesh_dir or level_dir
    for obj in objects:
        requested = obj.get(_prop_key("Mesh Name"), obj.get("wf_original_mesh_name", "")).strip()
        renderable = (_has_mesh(obj) and getattr(obj.data, 'polygons', None)
                      and not obj.data.get("wf_bbox_proxy"))
        if not requested and not renderable:
            continue
        stem = obj.data.name if mesh_dir and obj.data else obj.name
        auto = ((_sanitize_mesh_name(stem) or "mesh") if mesh_dir else stem) + ".iff"
        name = requested or auto
        if any(c in name for c in '/\\":\r\n') or not name.lower().endswith('.iff') or len(name) <= 4:
            raise ValueError(f"{obj.name}: invalid mesh filename {name!r}")
        if not renderable:
            path = _find_file_nocase(directory, requested)
            if not path:
                raise ValueError(f"{obj.name}: missing external mesh {requested}")
            with open(path, 'rb') as source:
                records.append((obj.name, requested, auto, source.read()))
            external.add(requested.lower())
            continue
        # Even linked datablocks may have different object-specific deformation data.
        data = _encode_mesh_iff(obj, requested or auto)
        if not data:
            raise ValueError(f"{obj.name}: cannot encode mesh")
        records.append((obj.name, requested, auto, data))
    names, outputs = _resolve_mesh_names(records)
    for name in external:
        outputs.pop(name)
    if mesh_dir:
        # A shared library can contain files owned by other scenes.
        for name in list(outputs):
            path = _find_file_nocase(mesh_dir, name)
            if path:
                with open(path, 'rb') as previous:
                    if previous.read() != outputs[name]:
                        raise ValueError(f"{name}: conflicts with shared library mesh {path}")
                del outputs[name]
    return names, outputs


def export_scene_to_lev(context, filepath: str, mesh_dir: str = "") -> tuple[bool, str]:
    """Write the current Blender scene to a .lev text IFF. Returns (ok, message).

    Blank Mesh Name selects automatic naming and byte-exact reuse. Explicit
    filenames are reserved before automatic names, independent of scene order.
    """
    if os.environ.get("WF_SCENE_FILE"):      # task blend: save the scene instead, and end Blender
        _scene_file_module().save_if_asked(context, style_level_volumes)
    objects = [o for o in context.scene.objects if o.get(SCHEMA_PATH_KEY)]
    if not objects:
        return False, "No WF objects in scene (attach schemas first)"
    # Actor references: `{{actor:NAME}}` in a script becomes NAME's index in this write
    # order, and object-reference fields are checked against the exported names
    # (wftools/wf_blender/actor_refs.py).
    refs = {"indices": _actor_refs_module().index_map(o.name for o in objects), "errors": []}
    # Resolve ownership before walking the scene so Blender object order is immaterial.
    by_name = {o.name: o for o in objects}
    owners = {}
    for owner in objects:
        name = owner.get(_prop_key("Linked light"))
        if not name:
            continue
        point = by_name.get(name)
        if (point is None or point.type != 'LIGHT' or point.data.type != 'POINT'
                or os.path.basename(point[SCHEMA_PATH_KEY]).lower() != "light.oad"):
            return False, f"{owner.name}: Linked light {name!r} must be an exported Point light"
        if name in owners or (point.parent and point.parent != owner) or point == owner:
            return False, f"{name}: conflicting light parents for {owner.name}"
        owners[name] = owner
    colour_mattes = color_matte_names(objects)
    if len(colour_mattes) > 1:
        return False, ("Export refused: a level holds at most one Color matte (the colour every frame "
                       "clears to), found " + ", ".join(colour_mattes))
    meshless = meshless_mesh_matte_names(objects)
    if meshless:
        return False, ("Export refused: a Mesh matte draws its mesh round the camera, but these have no faces: "
                       + ", ".join(meshless))
    massless = [o.name for o in objects if str(o.get(_prop_key("Mobility"), "")).startswith("Rigid")
                and not float(o.get(_prop_key("Mass"), 0)) > 0]
    if massless:
        return False, "Export refused: a rigid body needs a Mass above zero: " + ", ".join(massless)
    boneless = [o.name for o in objects if o.get(_prop_key("Mobility")) == "Ragdoll" and not o.get("wf_ragdoll")]
    if boneless:
        return False, "Export refused: a Ragdoll needs a mesh with a rig (wf_ragdoll): " + ", ".join(boneless)

    level_dir = os.path.dirname(filepath)
    mesh_out_dir = mesh_dir or level_dir          # where per-mesh .iff files land
    # Pictures packed in the .blend go beside the meshes, where textile looks for them
    # (packed_textures.py). Every reason to refuse is found before anything is written.
    texture_writes, texture_errors = _packed_texture_writes(objects, mesh_out_dir)
    if texture_errors:
        return False, "Export refused: " + "; ".join(texture_errors)

    try:
        mesh_names, mesh_outputs = _plan_mesh_exports(objects, mesh_dir, level_dir)
    except (OSError, ValueError) as exc:
        return False, f"Export refused: {exc}"

    lines = ["{ 'LVL' "]
    for obj in objects:
        schema_path = obj[SCHEMA_PATH_KEY]
        typename = os.path.splitext(os.path.basename(bpy.path.abspath(schema_path)))[0]

        orig_bbox = obj.get("wf_original_bbox", None)
        if orig_bbox is not None and len(orig_bbox) == 6:
            wf_local_min = (float(orig_bbox[0]), float(orig_bbox[1]), float(orig_bbox[2]))
            wf_local_max = (float(orig_bbox[3]), float(orig_bbox[4]), float(orig_bbox[5]))
        else:
            # bound_box is mesh-local (does NOT include obj.scale). Multiply by the
            # object's local scale so the collision BOX3 matches the *rendered* size:
            # the engine scales only the render mesh (rendacto.cc:481), never the bbox.
            # Identity scale (every level authored before the scale pipeline) ⇒ no-op.
            bl_scale = obj.matrix_world.to_scale()
            corners_local = [tuple(obj.bound_box[i][k] * bl_scale[k] for k in range(3)) for i in range(8)]
            bl_local_min = [min(c[i] for c in corners_local) for i in range(3)]
            bl_local_max = [max(c[i] for c in corners_local) for i in range(3)]
            wf_lmn_x, wf_lmn_y, wf_lmn_z = bl_to_wf(bl_local_min[0], bl_local_min[1], bl_local_min[2])
            wf_lmx_x, wf_lmx_y, wf_lmx_z = bl_to_wf(bl_local_max[0], bl_local_max[1], bl_local_max[2])
            wf_local_min = (
                min(wf_lmn_x, wf_lmx_x),
                min(wf_lmn_y, wf_lmx_y),
                min(wf_lmn_z, wf_lmx_z),
            )
            wf_local_max = (
                max(wf_lmn_x, wf_lmx_x),
                max(wf_lmn_y, wf_lmx_y),
                max(wf_lmn_z, wf_lmx_z),
            )

        loc_vals = list(obj.matrix_world.to_translation())
        rot_vals = list(obj.matrix_world.to_euler('XYZ'))
        if obj.animation_data and obj.animation_data.action:
            for bl_path, vals in (("location", loc_vals), ("rotation_euler", rot_vals)):
                for idx in range(3):
                    fc = obj.animation_data.action.fcurves.find(bl_path, index=idx)
                    if fc and fc.keyframe_points:
                        vals[idx] = fc.keyframe_points[0].co.y
        wf_pos = bl_to_wf(loc_vals[0], loc_vals[1], loc_vals[2])
        wf_rot = (rot_vals[0], rot_vals[1], rot_vals[2])

        def fp(v):
            return f"{v:.16f}(1.15.16)"

        lines.append("\t{ 'OBJ' ")
        lines.append(f'\t\t{{ \'NAME\' "{obj.name}" }}')

        path_lines = _emit_path_block(obj, fp)
        for pl in path_lines:
            lines.append("\t\t" + pl)

        lines.append(f"\t\t{{ 'VEC3' {{ 'NAME' \"Position\" }} {{ 'DATA' {fp(wf_pos[0])} {fp(wf_pos[1])} {fp(wf_pos[2])}  //x,y,z\n\t\t}} }}")
        lines.append(f"\t\t{{ 'EULR' {{ 'NAME' \"Orientation\" }} {{ 'DATA' {fp(wf_rot[0])} {fp(wf_rot[1])} {fp(wf_rot[2])}  //a,b,c\n\t\t}} }}")
        # Per-actor render scale (OAS x/y/z_scale). bl_to_wf is identity, so scale maps
        # component-wise. Emit ONLY when non-identity: identity-scale objects (every level
        # authored before the scale pipeline) stay byte-identical — levcomp defaults absent
        # Scale to (ONE,ONE,ONE). Drives the render mesh size; the BOX3 above carries collision.
        wf_scale = bl_to_wf(*obj.matrix_world.to_scale())
        if any(abs(s - 1.0) > 1e-6 for s in wf_scale):
            lines.append(f"\t\t{{ 'VEC3' {{ 'NAME' \"Scale\" }} {{ 'DATA' {fp(wf_scale[0])} {fp(wf_scale[1])} {fp(wf_scale[2])}  //x,y,z\n\t\t}} }}")
        had_bbox = obj.get("wf_had_authored_bbox", None)
        if had_bbox is not None:
            should_emit_bbox = bool(had_bbox)
        else:
            should_emit_bbox = bool(obj.data and obj.data.polygons)
        if should_emit_bbox:
            lines.append(
                f"\t\t{{ 'BOX3' {{ 'NAME' \"Global Bounding Box\" }} "
                f"{{ 'DATA' {fp(wf_local_min[0])} {fp(wf_local_min[1])} {fp(wf_local_min[2])} "
                f"{fp(wf_local_max[0])} {fp(wf_local_max[1])} {fp(wf_local_max[2])}  //min(x,y,z)-max(x,y,z)\n\t\t}} }}"
            )
        lines.append(f'\t\t{{ \'STR\' {{ \'NAME\' "Class Name" }} {{ \'DATA\' "{typename}" }} }}')
        editor_label = obj.get("wf_Editor Label")
        if editor_label:
            label = str(editor_label).replace('\\', '\\\\').replace('"', '\\"')
            label = label.replace('\n', '\\n').replace('\r', '\\r').replace('\t', '\\t')
            lines.append(f'\t\t{{ \'STR\' {{ \'NAME\' "Editor Label" }} {{ \'STR\' "{label}" }} }}')

        has_mesh = obj.name in mesh_names
        mesh_filename = mesh_names.get(obj.name, "")
        model_type = 1 if mesh_filename else 0
        if has_mesh and model_type == 1 and is_mesh_matte(obj):
            model_type = 5  # Matte: a Mesh matte
        if has_mesh:
            label = {1: "Mesh", 5: "Matte"}.get(model_type, "None")
            lines.append(f'\t\t{{ \'FILE\' {{ \'NAME\' "Mesh Name" }} {{ \'STR\' "{mesh_filename}" }} }}')
            lines.append(f'\t\t{{ \'I32\'  {{ \'NAME\' "Model Type" }} {{ \'DATA\' {model_type}l }} {{ \'STR\' "{label}" }} }}')

        # A native Blender LIGHT object carries its colour/type on the datablock
        # rather than in wf_light* custom properties.  Derive them into those
        # properties *before* the schema walk so `_emit_lev_fields` remains the
        # single emission path for lightRed/Green/Blue/lightType — light.oas stays
        # the only authority on the "Directional|Ambient" ordering (the index is
        # looked up from the schema's own enum_items(), never hand-written here).
        if typename.lower() == "light":
            if obj.type == 'LIGHT' and obj.data:
                obj[_prop_key("lightRed")]   = float(obj.data.color[0])
                obj[_prop_key("lightGreen")] = float(obj.data.color[1])
                obj[_prop_key("lightBlue")]  = float(obj.data.color[2])
                if obj.data.type == 'POINT':
                    obj[_prop_key("lightType")] = "Point"
                    # Isotropic source, energy in watts -> intensity in W/sr.
                    import math
                    power = obj.data.energy / (4 * math.pi)
                    radius = obj.data.cutoff_distance if obj.data.use_custom_distance else 7.0
                    if not (0 <= power <= 1024 and .01 <= radius <= 1024):
                        return False, f"{obj.name}: point power or cutoff outside Light OAD limits"
                    obj[_prop_key("Point power")] = power
                    obj[_prop_key("Point range")] = radius
                    parent = obj.parent or owners.get(obj.name)
                    if parent:
                        if obj.parent_type != 'OBJECT' or parent.name not in refs["indices"]:
                            return False, f"{obj.name}: attach the point to an exported actor (bone attachments unsupported)"
                        offset = parent.matrix_world.to_quaternion().inverted() @ (
                            obj.matrix_world.translation - parent.matrix_world.translation)
                        obj[_prop_key("Light parent")] = parent.name
                        for axis, value in zip("XYZ", offset):
                            obj[_prop_key("light"+axis)] = value
                    else:
                        obj[_prop_key("Light parent")] = ""
                else:
                    obj[_prop_key("lightType")] = "Directional"
            else:
                # A Light actor authored as a plain object without wf_light*
                # properties (e.g. the qbert_practice fixture) used to get these
                # defaults from the hand-written block; keep supplying them so the
                # emitted values are unchanged, just now via the schema walk.
                if obj.get(_prop_key("lightRed")) is None:
                    obj[_prop_key("lightRed")] = 1.0
                if obj.get(_prop_key("lightGreen")) is None:
                    obj[_prop_key("lightGreen")] = 1.0
                if obj.get(_prop_key("lightBlue")) is None:
                    obj[_prop_key("lightBlue")] = 1.0
                if obj.get(_prop_key("lightType")) is None:
                    obj[_prop_key("lightType")] = "Directional"

        try:
            resolved = bpy.path.abspath(schema_path)
            schema = wf_core.load_schema(resolved)
            emitted = _emit_lev_fields(obj, schema, fp, refs, mesh_emitted=has_mesh)
            for fl in emitted:
                lines.append("\t\t" + fl)
            if typename.lower() == "light":
                _warn_if_light_fields_missing(obj, emitted, resolved)
        except Exception as e_oad:
            # Loud, not silent: a schema that fails to load means this actor
            # silently loses its entire field set in the emitted .lev, which is
            # exactly the failure mode that hid a stale wf_schema_path in the
            # qbert_practice fixture for months (see
            # docs/plans/2026-09-20-export-level-light-field-duplication.md).
            # Report on stderr — visible in Blender's console, in CI logs, and in
            # the headless-export test's captured output — instead of a hidden
            # /tmp file. Still non-fatal: a level may legitimately carry an actor
            # whose schema isn't resolvable on this machine, and failing the whole
            # export for that would be a regression.
            import sys
            import traceback
            print(
                f"[wf_export] ERROR: {obj.name}: schema load failed for "
                f"{schema_path!r} — NO fields emitted for this actor: {e_oad}",
                file=sys.stderr,
            )
            traceback.print_exc(file=sys.stderr)

        # An asymmetric mesh can have a nonzero average normal even when
        # its trigger contact should use the entire authored bounding box.
        if (obj.data and hasattr(obj.data, 'polygons') and obj.data.polygons
                and not obj.get("wf_collision_box_only", False)):
            mesh = obj.data
            nx, ny, nz = 0.0, 0.0, 0.0
            for poly in mesh.polygons:
                nx += poly.normal.x
                ny += poly.normal.y
                nz += poly.normal.z
            n = len(mesh.polygons)
            if n > 0:
                nx, ny, nz = nx/n, ny/n, nz/n
                wf_a, wf_b, wf_c = bl_to_wf(nx, ny, nz)
                loc = obj.matrix_world.to_translation()
                wf_px, wf_py, wf_pz = bl_to_wf(loc.x, loc.y, loc.z)
                wf_d = wf_a * wf_px + wf_b * wf_py + wf_c * wf_pz
                lines.append(f"\t\t{{ 'FX32' {{ 'NAME' \"slopeA\" }} {{ 'DATA' {fp(wf_a)} }} {{ 'STR' \"{wf_a:f}\" }} }}")
                lines.append(f"\t\t{{ 'FX32' {{ 'NAME' \"slopeB\" }} {{ 'DATA' {fp(wf_b)} }} {{ 'STR' \"{wf_b:f}\" }} }}")
                lines.append(f"\t\t{{ 'FX32' {{ 'NAME' \"slopeC\" }} {{ 'DATA' {fp(wf_c)} }} {{ 'STR' \"{wf_c:f}\" }} }}")
                lines.append(f"\t\t{{ 'FX32' {{ 'NAME' \"slopeD\" }} {{ 'DATA' {fp(wf_d)} }} {{ 'STR' \"{wf_d:f}\" }} }}")

        lines.append("\t}")

    lines.append("}")
    if refs["errors"]:
        return False, "Export refused: " + "; ".join(refs["errors"])
    text = "\n".join(lines) + "\n"

    try:
        os.makedirs(level_dir, exist_ok=True)
        os.makedirs(mesh_out_dir, exist_ok=True)
        _packed_textures_module().write_files(texture_writes, mesh_out_dir)
        for name, data in mesh_outputs.items():
            with open(os.path.join(mesh_out_dir, name), "wb") as output:
                output.write(data)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(text)
    except OSError as e:
        return False, f"Cannot write file: {e}"

    message = (f"Exported {len(objects)} objects to {filepath}; "
               f"{len(mesh_names)} mesh references, {len(mesh_outputs)} files written")
    if texture_writes:
        message += f"; wrote {len(texture_writes)} packed textures: " + ", ".join(sorted(texture_writes))
    return True, message


# ── export operator ───────────────────────────────────────────────────────────

class WF_OT_export_level(bpy.types.Operator, ExportHelper):
    """Export the Blender scene as a World Foundry .lev text IFF"""
    bl_idname  = "wf.export_level"
    bl_label   = "Export WF Level (.lev)"
    bl_options = {'REGISTER'}

    filename_ext = ".lev"
    filter_glob: StringProperty(default="*.lev", options={'HIDDEN'})
    mesh_dir: StringProperty(
        default="",
        description="Optional shared mesh-library dir; meshes written there named by "
                    "datablock (dedup game-wide). Empty = per-level dir (historical).",
    )

    def execute(self, context):
        ok, msg = export_scene_to_lev(context, self.filepath, mesh_dir=self.mesh_dir)
        level = 'INFO' if ok else 'WARNING'
        self.report({level}, msg)
        return {'FINISHED'} if ok else {'CANCELLED'}


def _corner(obj, i):
    """Return world-space corner i of obj.bound_box."""
    from mathutils import Vector
    local = Vector(obj.bound_box[i])
    return obj.matrix_world @ local


def _import_path_block(blobj, obj_chunk, scene):
    """Parse a PATH sub-chunk from the .lev and create Blender keyframes.

    PATH layout:
      { 'PATH'
          { 'BPOS' x y z }
          { 'BROT' a b c w }
          { 'CHAN' { 'NAME' "position.x" } { 'TYPE' 0l } { 'RATE' t } { 'DIM' n } { 'DATA' t0 v0 t1 v1 ... } }
          ... (6 channels: position.x/y/z + rotation.a/b/c)
      }
    """
    path = _child_by_tag(obj_chunk, 'PATH')
    if not path:
        return

    fps = scene.render.fps / scene.render.fps_base

    # WF channel name → (Blender data_path, array_index, value transform)
    # Both Z-up — direct mapping, no axis swap.
    chan_map = {
        "position.x":  ("location", 0, lambda v: v),
        "position.y":  ("location", 1, lambda v: v),
        "position.z":  ("location", 2, lambda v: v),
        "rotation.a":  ("rotation_euler", 0, lambda v: v),
        "rotation.b":  ("rotation_euler", 1, lambda v: v),
        "rotation.c":  ("rotation_euler", 2, lambda v: v),
    }

    # Ensure the object has animation data
    if not blobj.animation_data:
        blobj.animation_data_create()
    action = bpy.data.actions.new(name=f"{blobj.name}_path")
    blobj.animation_data.action = action

    for chan_chunk in _children_by_tag(path, 'CHAN'):
        name_ch = _child_by_tag(chan_chunk, 'NAME')
        if not name_ch or not name_ch['scalars']:
            continue
        chan_name = str(name_ch['scalars'][0][1])

        mapping = chan_map.get(chan_name)
        if not mapping:
            continue
        bl_path, bl_idx, xform = mapping

        data_ch = _child_by_tag(chan_chunk, 'DATA')
        if not data_ch or not data_ch['scalars']:
            continue
        raw = [float(s[1]) for s in data_ch['scalars']]

        # DATA contains pairs: time0 value0 time1 value1 ...
        if len(raw) < 2:
            continue
        keys = [(raw[i], raw[i+1]) for i in range(0, len(raw)-1, 2)]

        fc = action.fcurves.new(data_path=bl_path, index=bl_idx)
        fc.keyframe_points.add(count=len(keys))
        for ki, (t, v) in enumerate(keys):
            frame = t * fps
            fc.keyframe_points[ki].co = (frame, xform(v))
            fc.keyframe_points[ki].interpolation = 'LINEAR'

    # Update the fcurves
    for fc in action.fcurves:
        fc.update()


def _emit_path_block(obj, fp) -> list[str]:
    """If the Blender object has animation keyframes, emit a PATH block
    with BPOS, BROT, and 6 CHAN chunks (position.x/y/z + rotation.a/b/c).

    Matches max2lev/max2lev.cc:158-306.  Returns empty list if no
    animation data exists on this object.
    """
    if not obj.animation_data or not obj.animation_data.action:
        return []

    action = obj.animation_data.action
    fcurves = action.fcurves
    if not fcurves:
        return []

    scene = bpy.context.scene
    fps = scene.render.fps / scene.render.fps_base

    # Map Blender fcurve channels → WF channel names.
    # Blender:  location[0]=X, location[1]=Y, location[2]=Z
    #           rotation_euler[0]=X, [1]=Y, [2]=Z
    # WF .lev:  position.x/y/z  rotation.a/b/c
    # With coordinate transform: wf_x=bl_x, wf_y=bl_z, wf_z=-bl_y
    # Both Z-up — direct mapping, no axis swap.
    channel_map = [
        ("position.x",  "location", 0, lambda v: v),
        ("position.y",  "location", 1, lambda v: v),
        ("position.z",  "location", 2, lambda v: v),
        ("rotation.a",  "rotation_euler", 0, lambda v: v),
        ("rotation.b",  "rotation_euler", 1, lambda v: v),
        ("rotation.c",  "rotation_euler", 2, lambda v: v),
    ]

    chan_data = {}  # name → [(time, value), ...]
    for wf_name, bl_path, bl_idx, xform in channel_map:
        fc = fcurves.find(bl_path, index=bl_idx)
        if fc and fc.keyframe_points:
            keys = []
            for kp in fc.keyframe_points:
                t = kp.co.x / fps  # frame → seconds
                v = xform(kp.co.y)
                keys.append((t, v))
            chan_data[wf_name] = keys
        else:
            chan_data[wf_name] = [(0.0, 0.0)]  # constant zero

    if all(len(v) <= 1 and (not v or v[0][1] == 0.0) for v in chan_data.values()):
        return []  # no meaningful animation

    lines = ["{ 'PATH' "]
    # BPOS — base position (all zeros; the actual position comes from keyframes)
    lines.append(f"\t{{ 'BPOS' {fp(0.0)} {fp(0.0)} {fp(0.0)} }}  //basePosition")
    # BROT — base rotation as quaternion (identity: 0,0,0,1)
    lines.append(f"\t{{ 'BROT' {fp(0.0)} {fp(0.0)} {fp(0.0)} {fp(1.0)} }}  //baseRotation")

    for wf_name in ["position.x", "position.y", "position.z",
                     "rotation.a", "rotation.b", "rotation.c"]:
        keys = chan_data[wf_name]
        num_keys = len(keys)
        end_time = keys[-1][0] if keys else 0.0
        chan_type = 0 if num_keys > 1 else 1  # 0=LINEAR, 1=CONSTANT

        lines.append("\t{ 'CHAN' ")
        lines.append(f'\t\t{{ \'NAME\' "{wf_name}" }}')
        lines.append(f"\t\t{{ 'TYPE' {chan_type}l }}")
        lines.append(f"\t\t{{ 'RATE' {fp(end_time)} }}")
        lines.append(f"\t\t{{ 'DIM' {num_keys}l }}")

        data_parts = []
        for i, (t, v) in enumerate(keys):
            data_parts.append(f"{fp(t)} {fp(v)}  //#{i}")
        lines.append("\t\t{ 'DATA' " + "\n\t\t\t\t".join(data_parts) + "\n\t\t}")

        lines.append("\t}")

    lines.append("}")
    return lines


def _light_prop_keys() -> list[str]:
    """The four custom-property keys a Light actor carries for its colour+type.

    Named via ``_prop_key`` so this stays a *property* lookup, not a second
    ``.lev`` emission path — see ``tests/test_export_level_light_fields.py``.
    """
    return [_prop_key("lightRed"), _prop_key("lightGreen"),
            _prop_key("lightBlue"), _prop_key("lightType")]


def _warn_if_light_fields_missing(obj, emitted, resolved_schema_path) -> None:
    """Loud on stderr when a Light actor's colour/type never reached the .lev.

    The schema walk is the single emission path for these fields, so it emits
    one only when the actor's schema *declares it visible*.  A stale or trimmed
    per-level `.oad` that marks them ``show_as == 6`` (hidden) therefore drops
    them in total silence, and `levcomp` falls back to light.oas's own default
    of 0 — a **black** light, i.e. a level that renders as an empty screen with
    no error anywhere.  That is exactly how `wflevels/dome` came to render
    black: `wflevels/oad/light.oad` is an older generation that hides all four.

    Non-fatal, matching the schema-load handler below: a level may legitimately
    carry an actor whose schema is odd on this machine, and failing the whole
    export for it would be a regression.  See
    docs/plans/2026-09-20-export-level-light-field-duplication.md.
    """
    import sys

    authored = [k for k in _light_prop_keys() if obj.get(k) is not None]
    if not authored:
        return                      # not a colour/type-carrying light; nothing to check
    blob = "\n".join(emitted)
    missing = [k for k in authored
               if f'"{k[len("wf_"):]}"' not in blob]
    if not missing:
        return
    print(
        f"[wf_export] ERROR: {obj.name}: authored "
        f"{', '.join(k[len('wf_'):] for k in missing)} as custom propert"
        f"{'y' if len(missing) == 1 else 'ies'}, but the schema walk emitted "
        f"NO chunk for them — {resolved_schema_path} does not declare them "
        f"visible (show_as 6 = hidden, or absent). levcomp will default them "
        f"to 0, i.e. a BLACK light. Point this level's OAD_DIR at a current "
        f"schema set, or refresh that .oad.",
        file=sys.stderr,
    )


def _emit_lev_fields(obj, schema, fp, refs=None, *, mesh_emitted=False) -> list[str]:
    """Walk every visible schema field and emit its value as a text-IFF
    chunk line matching the .lev format that iffcomp / levcomp-rs consume.

    Returns a list of single-line strings, one per field:
      { 'I32'  { 'NAME' "Mobility" } { 'DATA' 0l } { 'STR' "Anchored" } }
      { 'FX32' { 'NAME' "Mass" }     { 'DATA' 75.0(1.15.16) } { 'STR' "75.0" } }
      { 'STR'  { 'NAME' "Script" }   { 'STR' "write_mailbox(..." } }

    `refs` ({"indices": {name: actor index}, "errors": [...]}, from export_scene_to_lev)
    resolves `{{actor:NAME}}` in text fields and checks object references; an unknown
    actor reference is appended to refs["errors"] and the export is refused. A dangling
    object reference only warns: levcomp compiles it to "no object", and many template-
    derived levels carry harmless ones (Adjacent Room 1, Tool A).
    """
    import sys
    actor_refs = _actor_refs_module()

    def text_value(name, val):
        text = str(val)
        if refs is not None:
            try:
                text = actor_refs.resolve_actor_refs(text, refs["indices"], f"{obj.name}.{name}")
            except ValueError as e:
                refs["errors"].append(str(e))
        return text

    lines = []
    for field in schema.fields():
        if mesh_emitted and field.key in ("Mesh Name", "Model Type"):
            continue
        kind = field.kind
        if kind in ("Section", "Group", "GroupEnd"):
            continue
        key = _prop_key(field.key)
        val = obj.get(key)
        if val is None:
            continue
        # Skip hidden/structural fields UNLESS they carry a real value
        # (e.g. XDATA Script fields are marked kind="Skip" by the schema
        # but do hold script text that must round-trip).
        if kind == "Skip" and (val == "" or val == 0):
            continue
        if field.show_as == 6 and kind != "Skip":  # hidden non-content
            # Hidden fields are never seeded (_seed_defaults), so one set to a value other than its default was set
            # on purpose and is written: the lava lamp's Maximum surface height (a hidden global setting).
            try:
                deliberate = int(val) != int(field.default_raw)
            except (TypeError, ValueError):
                deliberate = False
            if not deliberate:
                continue

        # max2lev (oadobj.cc:504) writes GetName() = the internal key,
        # NOT the display label.  The .lev reader (iff2lvl) and our own
        # importer match by key, so round-tripping requires the key.
        name = field.key

        if kind == "Int" or kind == "Bool":
            iv = int(val)
            items = field.enum_items() if hasattr(field, 'enum_items') else []
            if items:
                label = items[iv] if 0 <= iv < len(items) else str(iv)
                lines.append(
                    f"{{ 'I32' {{ 'NAME' \"{name}\" }} "
                    f"{{ 'DATA' {iv}l }} "
                    f"{{ 'STR' \"{label}\" }} }}  //{_items_comment(items)}")
            else:
                lines.append(
                    f"{{ 'I32' {{ 'NAME' \"{name}\" }} "
                    f"{{ 'DATA' {iv}l }} {{ 'STR' \"{iv}\" }} }}")

        elif kind == "Float":
            fv = float(val)
            lines.append(
                f"{{ 'FX32' {{ 'NAME' \"{name}\" }} "
                f"{{ 'DATA' {fp(fv)} }} {{ 'STR' \"{fv}\" }} }}")

        elif kind == "Enum":
            label = str(val)
            items = field.enum_items()
            idx = items.index(label) if label in items else 0
            # max2lev (oadobj.cc:555): SHOW_AS_DROPMENU (4) omits DATA,
            # writes only STR with the label.  All other showAs values
            # (RADIOBUTTONS=5, etc.) write DATA(index) + STR(label).
            if field.show_as == 4:
                lines.append(
                    f"{{ 'I32' {{ 'NAME' \"{name}\" }} "
                    f"{{ 'STR' \"{label}\" }} }}")
            else:
                lines.append(
                    f"{{ 'I32' {{ 'NAME' \"{name}\" }} "
                    f"{{ 'DATA' {idx}l }} "
                    f"{{ 'STR' \"{label}\" }} }}  //{_items_comment(items)}")

        elif kind == "Str" or kind == "Annotation":
            # Re-escape control characters so the emitted iff.txt is a
            # single-line string literal (iffcomp doesn't accept raw
            # newlines inside `"..."`).  Mirrors the tokenizer's
            # escape-table on import.
            sv = (
                text_value(name, val)
                .replace('\\', '\\\\')
                .replace('"',  '\\"')
                .replace('\n', '\\n')
                .replace('\r', '\\r')
                .replace('\t', '\\t')
            )
            lines.append(
                f"{{ 'STR' {{ 'NAME' \"{name}\" }} "
                f"{{ 'STR' \"{sv}\" }} }}")

        elif kind == "ObjRef":
            sv = str(val)
            if refs is not None and actor_refs.dangling_reference(sv, refs["indices"]):
                if name in ("Light parent", "Light blocker", "Linked light"):
                    refs["errors"].append(f"{obj.name}.{name} references missing actor {sv}")
                    continue
                print(f"[wf_export] WARNING: {obj.name}.{name} names {sv!r}, which is not an "
                      "exported object; levcomp will write no object", file=sys.stderr)
            lines.append(
                f"{{ 'STR' {{ 'NAME' \"{name}\" }} "
                f"{{ 'STR' \"{sv}\" }} }}")

        elif kind == "FileRef":
            sv = str(val)
            lines.append(
                f"{{ 'FILE' {{ 'NAME' \"{name}\" }} "
                f"{{ 'STR' \"{sv}\" }} }}")

        elif kind == "Skip":
            # XDATA fields (Script, Notes, etc.) — emit as STR with the
            # stored text value, matching max2lev's XDATA→'STR' mapping.
            # Re-escape control characters (scripts can be multi-line).
            sv = (
                text_value(name, val)
                .replace('\\', '\\\\')
                .replace('"',  '\\"')
                .replace('\n', '\\n')
                .replace('\r', '\\r')
                .replace('\t', '\\t')
            )
            if sv:
                lines.append(
                    f"{{ 'STR' {{ 'NAME' \"{name}\" }} "
                    f"{{ 'STR' \"{sv}\" }} }}")

    return lines


def _items_comment(items):
    """Format enum items as a comment string: 'False|True'."""
    return '|'.join(items) if items else ''


def _extract_field_lines(oad_iff_txt: str) -> list[str]:
    """
    Pull the inner field chunk lines out of a TYPE-wrapped OAD iff.txt block.
    Strips the outer { 'TYPE' ... } wrapper and the NAME chunk.
    """
    lines = []
    depth = 0
    in_body = False
    skip_name = False

    for line in oad_iff_txt.splitlines():
        stripped = line.strip()
        if not in_body:
            # Wait for the opening { 'TYPE'
            if "TYPE" in stripped and stripped.startswith("{"):
                in_body = True
                depth = 1
                skip_name = True  # next top-level chunk is { 'NAME' ... }, skip it
            continue

        opens = stripped.count('{')
        closes = stripped.count('}')

        if depth == 1 and stripped.startswith("}"):
            break  # end of TYPE chunk

        if skip_name and depth == 1 and stripped.startswith("{") and "'NAME'" in stripped:
            # single-line NAME chunk — skip
            if closes >= opens:
                skip_name = False
                continue
            skip_name = False

        depth += opens - closes
        if depth >= 1:
            lines.append(line)

    return lines


# ── registration ──────────────────────────────────────────────────────────────

_CLASSES = [WF_OT_import_level, WF_OT_export_level]


def register():
    for cls in _CLASSES:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(_CLASSES):
        bpy.utils.unregister_class(cls)
