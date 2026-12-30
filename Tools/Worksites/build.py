"""Build market assets and interactive mechanisms as editable Blender projects."""
from pathlib import Path
import sys

sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from frame import *
import stalls

DEST=ROOT/"ArtSource"/"Worksites"
SITES=("Inn","Fish","Market","Forge","Station","Altar")


def build(name):
    reset(72491+37*SITES.index(name))
    if name in ("Inn","Fish","Market"):
        getattr(stalls,name.lower())()
    else:
        import mechanisms
        getattr(mechanisms,name.lower())()
    bpy.context.view_layer.update()
    graph=bpy.context.evaluated_depsgraph_get()
    count=0
    verts=[]
    anchors=[]
    for ob in bpy.context.scene.objects:
        if ob.type=="EMPTY":
            anchors.append(ob.name)
            continue
        mesh=ob.evaluated_get(graph)
        count+=len(mesh.data.loop_triangles)
        verts.extend(ob.matrix_world@V(v) for v in mesh.bound_box)
    bounds=[(round(min(v[i] for v in verts),4),round(max(v[i] for v in verts),4)) for i in range(3)]
    print("WORKSITE",name,"triangles",count,"bounds",bounds,"anchors",anchors,flush=True)
    for space in (area.spaces.active for area in bpy.context.screen.areas if area.type=='VIEW_3D'):
        space.shading.color_type='MATERIAL'
        space.shading.light='STUDIO'
        space.overlay.show_extras=False
        space.region_3d.view_distance=4.
        space.region_3d.view_location=(0,0,bounds[2][1]*.5)
        space.region_3d.view_rotation=V((-.6,1.,-.46)).to_track_quat('-Z','Y')
        space.region_3d.view_perspective='ORTHO'
    bpy.ops.wm.save_as_mainfile(filepath=str(DEST/(name+".blend")),compress=True,check_existing=False)


if __name__=="__main__":
    args=sys.argv[sys.argv.index("--")+1:]
    for name in SITES if "all" in args else args:
        build(name)
