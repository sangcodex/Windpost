"""Rebuild the six copper-gallery pieces in their own Blender files."""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from rigging import *

FOLDER=Path(__file__).resolve().parents[2]/"ArtSource"/"Deepwork"
MODELS=("Gantry","RescueCage","Quartz","Glowcap","Signal","Survey")


def build(name):
    reset(374+MODELS.index(name)*163)
    if name=="Gantry":
        gantry()
    elif name=="RescueCage":
        cage()
    else:
        import workings
        getattr(workings,name.lower())()
    bpy.context.view_layer.update()
    graph=bpy.context.evaluated_depsgraph_get()
    allpts=[]
    count=0
    for obj in bpy.context.scene.objects:
        if obj.type=="MESH":
            ev=obj.evaluated_get(graph)
            allpts.extend(ev.matrix_world@V(p) for p in ev.bound_box)
            count+=len(ev.data.loop_triangles)
        if obj.type=="EMPTY":
            x,y,z=obj.matrix_world.translation
            print("SOCKET",name,obj.name,tuple(round(i,4) for i in (-x,z,-y)),flush=True)
    extents=[(round(min(v[i] for v in allpts),4),round(max(v[i] for v in allpts),4)) for i in range(3)]
    print("DEEPWORK",name,count,extents,flush=True)
    for space in (area.spaces.active for area in bpy.context.screen.areas if area.type=="VIEW_3D"):
        space.shading.color_type='MATERIAL'
        space.shading.light='STUDIO'
        space.overlay.show_extras=False
        space.region_3d.view_distance=1.62*max(b-a for a,b in extents)
        space.region_3d.view_location=(0,0,extents[2][1]*.5)
        space.region_3d.view_rotation=V((-.4,1,-.16)).to_track_quat('-Z','Y')
        space.region_3d.view_perspective='ORTHO'
    bpy.ops.wm.save_as_mainfile(filepath=str(FOLDER/(name+'.blend')),check_existing=False,compress=True)


if __name__=="__main__":
    args=sys.argv[sys.argv.index("--")+1:]
    for model in MODELS if "all" in args else args:
        build(model)
