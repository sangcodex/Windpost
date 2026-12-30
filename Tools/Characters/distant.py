"""Produce rig-compatible distant meshes from the finished Blender character files."""
from pathlib import Path
import sys

import bmesh
import bpy

ROOT=Path(__file__).resolve().parents[2]/"ArtSource"/"Characters"
PEOPLE=("Courier","Baker","Florist","Keeper")
CATS=("Cat","CatSit","CatNap")
WILDLIFE=("Tern","Trout")
SUBJECTS=PEOPLE+CATS+WILDLIFE


def trim_islands(mesh,threshold):
    """Discard disconnected stitches and flecks smaller than a fraction of a pixel."""
    bm=bmesh.new()
    bm.from_mesh(mesh)
    remove=[]
    for vert in bm.verts:
        vert.tag=False
    for start in bm.verts:
        if start.tag:
            continue
        stack=[start]
        start.tag=True
        points=[]
        while stack:
            vert=stack.pop()
            points.append(vert)
            for edge in vert.link_edges:
                other=edge.other_vert(vert)
                if not other.tag:
                    other.tag=True
                    stack.append(other)
        if len(points)>250:
            continue
        span=sorted(max(p.co[i] for p in points)-min(p.co[i] for p in points) for i in range(3))
        if span[2]<threshold or (span[1]<threshold*.25 and span[2]<threshold*1.8):
            remove.extend(points)
    if remove and len(remove)<len(bm.verts):
        bmesh.ops.delete(bm,geom=remove,context='VERTS')
        bm.to_mesh(mesh)
        mesh.update()
    bm.free()


def importance(obj,subject):
    """Spend the geometry budget on silhouette, face and painted areas."""
    bone=obj.parent.name.removeprefix("WP_")
    if bone=="Blink":
        return 1.33
    if subject in PEOPLE:
        if obj.name.startswith(("Portrait","Peaked cap","Cap pin","Florist - willow")):
            return 1.57
        if obj.name.startswith(("Coat - pleated","Wool - twin","Boot - cut","Wool - gathered")):
            return 1.25
        if obj.name.startswith(("Satchel","Post bag","Waist","Underlap","Coat - piping","Wool - gauntlet")):
            return .77
        if bone.startswith(("Foot","Hand","Elbow")):
            return .69
    if subject in CATS:
        if obj.name.startswith(("Marmalade","Portrait","Resting coat - folded")):
            return 1.55
        if bone=="Bell":
            return .57
    if subject=="Tern" and bone=="Head":
        return 1.36
    return 1.


def build(name):
    source=ROOT/(name+".blend")
    dest=ROOT/(name+"_Far.blend")
    bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
    bpy.context.preferences.filepaths.save_version=0
    meshes=[obj for obj in bpy.context.scene.objects if obj.type=="MESH"]
    before=sum(len(o.data.loop_triangles) for o in meshes)
    budget=15900 if name in PEOPLE else (11300 if name in CATS else 1030)
    for obj in meshes:
        cutoff=.0155 if name in PEOPLE else (.007 if name in CATS else .0058)
        if obj.parent.name=="WP_Blink":
            cutoff=.003
        trim_islands(obj.data,cutoff)
    weighted=sum(len(o.data.loop_triangles)*importance(o,name) for o in meshes)
    for obj in meshes:
        ratio=min(1.,max(importance(obj,name)*budget/weighted,
                        18./len(obj.data.loop_triangles)))
        if ratio>=1.:
            continue
        dec=obj.modifiers.new("Silhouette LOD","DECIMATE")
        dec.decimate_type='COLLAPSE'
        dec.ratio=ratio
        dec.use_collapse_triangulate=True
    graph=bpy.context.evaluated_depsgraph_get()
    reduced={obj:bpy.data.meshes.new_from_object(obj.evaluated_get(graph),preserve_all_data_layers=True,
                                                 depsgraph=graph) for obj in meshes if obj.modifiers}
    for obj,mesh in reduced.items():
        # Collapsing very small loops can leave duplicate faces in a closed shell.
        mesh.validate(clean_customdata=False)
        mesh.update()
        assert len(mesh.loop_triangles)>0,(name,obj.name)
        original=obj.data
        obj.modifiers.clear()
        obj.data=mesh
        mesh.name=original.name+" - far"
        if original.users==0:
            bpy.data.meshes.remove(original)
    count=sum(len(o.data.loop_triangles) for o in meshes)
    print(f"DISTANT {name} near={before} far={count} ratio={count/before:.3f}",flush=True)
    assert .86*budget<count<1.18*budget,(name,count)
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,check_existing=False,copy=True)


if __name__=="__main__":
    names=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    for name in names or SUBJECTS:
        if name not in SUBJECTS:
            raise ValueError(name)
        build(name)
