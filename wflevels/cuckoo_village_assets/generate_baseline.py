import sys
from pathlib import Path
sys.path.insert(0,'wftools')
import bpy, wf_blender
wf_blender.register()
keep={'Room','SunLight','Camera','Director','LevelObj','Matte','cs_wide','LookAt','Player','AmbientLight'}
for obj in list(bpy.context.scene.objects):
    if obj.name not in keep:bpy.data.objects.remove(obj,do_unlink=True)
bpy.ops.mesh.primitive_cube_add(size=.2,location=(1,0,2))
o=bpy.context.object;o.name='baseline_marker';o['wf_schema_path']=str(Path.cwd()/'wfsource/source/oas/platform.oad');o['wf_Mobility']='Anchored';o['wf_Model Type']='Mesh';o['wf_Mass']=0.0;o['wf_Visibility Mailbox']=1;o['wf_Mesh Name']='marker.iff';o['wf_original_mesh_name']='marker.iff'
bpy.ops.wf.export_level(filepath='/tmp/cuckoo-empty/cuckoo_empty.lev')
