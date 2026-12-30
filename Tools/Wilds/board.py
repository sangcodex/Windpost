"""Small side-by-side silhouette test. Reads the saved files, no writes to ArtSource."""
import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from showroom import *

args=sys.argv[sys.argv.index("--")+1:]
subjects=[a for a in args if (MODEL_DIR/(a+".blend")).exists()]
reset()
for index,name in enumerate(subjects):
    with bpy.data.libraries.load(str(MODEL_DIR/(name+".blend"))) as (src,dst):
        dst.objects=src.objects
    for ob in dst.objects:
        bpy.context.collection.objects.link(ob)
    bpy.context.view_layer.update()
    pts=[ob.matrix_world@V(p) for ob in dst.objects if ob.type=="MESH" for p in ob.bound_box]
    span=V([max(p[i] for p in pts)-min(p[i] for p in pts) for i in range(3)])
    center=V([(max(p[i] for p in pts)+min(p[i] for p in pts))*.5 for i in range(3)])
    scale=min(.99/span.z,1.41/max(span.y,span.x))
    angle=(-.738 if index%2==0 else .936) if "side" not in args else 1.44
    if "rear" in args:
        angle=pi-angle
    offset=V((-1.59+index%3*1.59,0.,.639+1.36*(1-index//3)))
    spin=mathutils.Matrix.Rotation(angle,3,'Z')
    for obj in dst.objects:
        if not obj.parent:
            obj.location=offset+scale*(spin@(obj.location-center))
            obj.scale=(scale,)*3
            obj.rotation_euler.z=angle
shot("Sheet-"+subjects[0],V((0,0,1.31)),V((4.32,1.,2.69)),["front"])
