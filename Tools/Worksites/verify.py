"""Check real baked geometry, street clearance and the animated pieces in Blender."""
from pathlib import Path
import sys
import numpy as np
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build import *

PIVOTS={
    "Station":{"Hour","Minute","Hammer"},
    "Forge":{"Fire","Smoke","Bellows"},
    "Altar":{"Dial","Core","Lens"}
}


def check(name):
    bpy.ops.wm.open_mainfile(filepath=str(DEST/(name+".blend")),load_ui=False,use_scripts=False)
    scene=bpy.context.scene
    graph=bpy.context.evaluated_depsgraph_get()
    anchors={o.name[3:]:o for o in scene.objects if o.type=="EMPTY"}
    assert set(anchors)==PIVOTS.get(name,set()),(name,list(anchors))
    objects=[o for o in scene.objects if o.type=="MESH"]
    assert len(objects)+len(anchors)==len(scene.objects)
    vertices=[]
    triangles=[]
    meshes=[]
    articulated={name:[] for name in anchors}
    for obj in objects:
        final=obj.evaluated_get(graph)
        mesh=final.data
        assert all(mat and mat.diffuse_color[3]==1. for mat in mesh.materials),obj.name
        values=np.empty(len(mesh.vertices)*3,np.float32)
        mesh.vertices.foreach_get("co",values)
        m=np.asarray(final.matrix_world)
        pts=values.reshape((-1,3))@m[:3,:3].T+m[:3,3]
        assert np.isfinite(pts).all()
        indices=np.empty(len(mesh.loop_triangles)*3,np.int32)
        mesh.loop_triangles.foreach_get("vertices",indices)
        triangles.extend((indices.reshape((-1,3))+len(vertices)).tolist())
        vertices.extend(pts.tolist())
        meshes.extend([obj.name]*len(mesh.loop_triangles))
        if obj.parent:
            articulated[obj.parent.name[3:]].append(pts)
    coords=np.array(vertices)
    extent=np.ptp(coords,axis=0)
    assert 1.85<=extent[0]<=2.35 and .78<=extent[1]<=1.18,(name,extent)
    assert -.009<coords[:,2].min()<.009 and 1.9<coords[:,2].max()<3.51,(name,extent)
    assert len(triangles)>=9000
    def parts(key):
        return np.concatenate(articulated[key])-np.asarray(anchors[key].matrix_world.translation)
    if name in ("Inn","Market","Fish"):
        bvh=BVHTree.FromPolygons(vertices,triangles,all_triangles=True)
        tests=0
        for x in np.linspace(-.765,.765,29):
            for y in np.linspace(-.357,.414,26):
                _,_,triangle,_=bvh.ray_cast(V((x,y,3.)),V((0,0,-1)),2.)
                assert triangle is not None,(name,"awning gap",x,y)
                mesh=meshes[triangle]
                assert any(code in mesh for code in ("Canvas","Quay - fishing net")),(name,mesh,x,y)
                tests+=1
        print("CANVAS",name,tests)
    if name=="Station":
        assert abs(coords[coords[:,2]<1.855,0]).max()<=.36
        for key,low,high in [("Hour",.121,.152),("Minute",.171,.21),("Hammer",.227,.28)]:
            length=np.linalg.norm(parts(key),axis=1).max()
            assert low<length<high,(key,length)
        p=parts("Hammer")
        for a in np.linspace(-.4,.4,10):
            swing=p[:,0]*cos(a)+p[:,2]*sin(a)
            assert abs(swing).max()<.132
    elif name=="Altar":
        for key in ["Core","Dial","Lens"]:
            assert len(parts(key))>14
        lens=parts("Lens")
        radius=np.linalg.norm(lens[:,:2],axis=1).max()
        assert radius<.562,radius
        assert abs(lens[:,2]).max()<.567
    elif name=="Forge":
        assert not any("anvil" in obj.name.lower() for obj in objects)
        assert len(parts("Fire"))>50
        assert len(parts("Bellows"))>55
        assert anchors["Smoke"].matrix_world.translation.z>2.4
    print("WORKSITE VERIFIED",name,len(triangles),*(round(v,4) for v in extent),flush=True)


for name in SITES:
    check(name)
