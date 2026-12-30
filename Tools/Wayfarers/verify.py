"""Check each resident against the actual player rig, at both resolutions."""
from mathutils import Vector
from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build import ACTORS, DEST
import bpy
import numpy as np


def load(path):
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    skeleton={}
    bounds=[]
    count=0
    for ob in bpy.context.scene.objects:
        if ob.type=="EMPTY":
            assert ob.name.startswith("WP_")
            skeleton[ob.name]=(ob.parent.name if ob.parent else "",tuple(tuple(row) for row in ob.matrix_local))
            continue
        assert ob.type=="MESH" and ob.parent and ob.parent.name.startswith("WP_")
        assert not ob.data.validate(clean_customdata=False),ob.name
        count+=len(ob.data.loop_triangles)
        bounds.extend(ob.matrix_world@Vector(v) for v in ob.bound_box)
        for mat in ob.data.materials:
            shader=next(n for n in mat.node_tree.nodes if n.type=="BSDF_PRINCIPLED")
            tint=shader.inputs["Base Color"]
            assert tuple(tint.default_value)==tuple(mat.diffuse_color)
            if tint.is_linked:
                layer=ob.data.color_attributes["Tint"]
                assert layer.data_type=="FLOAT_COLOR"
    box=np.array(bounds)
    assert np.isfinite(box).all() and -.004<box[:,2].min()<.01
    return skeleton,np.stack([box.min(0),box.max(0)]),count


reference,_,_=load(DEST.parent/"Characters"/"Courier.blend")
for name in ACTORS:
    near,box,a=load(DEST/(name+".blend"))
    far,bounds,b=load(DEST/(name+"_Far.blend"))
    assert a>45000 and 12000<b<19000
    assert near==far and len(near)==20
    assert {k:v[0] for k,v in near.items()}=={k:v[0] for k,v in reference.items()}
    assert np.max(np.abs(box-bounds))<.035
    assert (1.05 if name=="Child" else 1.5)<box[1,2]<(1.26 if name=="Child" else 1.9)
    print("WAYFARER VERIFIED",name,a,b,round(box[1,2],3),flush=True)
