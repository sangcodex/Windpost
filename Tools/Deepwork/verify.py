"""Check the six mine assets, traversable cross-section and cage sockets."""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build import *
import numpy as np
from mathutils.bvhtree import BVHTree

PINS={"Gantry":["LampL","LampR","CogL","CogR"],
      "RescueCage":["Cage","Gate","Hook","LampL","LampR"],
      "Signal":["Needle","Lever","Core"],"Survey":["Lamp"],
      "Quartz":["Seam","Light"],"Glowcap":["Spores"]}


def check(name):
    bpy.ops.wm.open_mainfile(filepath=str(FOLDER/(name+".blend")),load_ui=False,use_scripts=False)
    scene=bpy.context.scene
    deps=bpy.context.evaluated_depsgraph_get()
    pins={o.name[3:]:o for o in scene.objects if o.type=="EMPTY"}
    assert set(pins)==set(PINS[name]),(name,pins)
    verts=[]
    faces=[]
    for o in scene.objects:
        if o.type=="EMPTY":
            continue
        assert o.type=="MESH"
        ev=o.evaluated_get(deps)
        mesh=ev.data
        for mat in mesh.materials:
            node=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
            assert tuple(node.inputs['Base Color'].default_value)==tuple(mat.diffuse_color)
        m=np.asarray(ev.matrix_world)
        coords=np.empty(3*len(mesh.vertices),np.float32)
        ids=np.empty(3*len(mesh.loop_triangles),np.int32)
        mesh.vertices.foreach_get("co",coords)
        mesh.loop_triangles.foreach_get("vertices",ids)
        points=coords.reshape((-1,3))@m[:3,:3].T+m[:3,3]
        faces.extend((ids.reshape((-1,3))+len(verts)).tolist())
        verts.extend(points.tolist())
    allpts=np.asarray(verts)
    assert np.isfinite(allpts).all()
    extent=np.ptp(allpts,axis=0)
    assert -.09<allpts[:,2].min()<.011
    assert len(faces)>2600
    x,y,z=allpts.T
    geo=BVHTree.FromPolygons(verts,faces,all_triangles=True)
    if name=="Gantry":
        assert 6.15<extent[0]<6.32
        hits=[]
        for xx in np.linspace(-1.80,1.80,37):
            for yy in np.linspace(-.24,.24,9):
                result=geo.ray_cast(V((xx,yy,0.)),UP,6.)[0]
                assert result is not None
                hits.append(result.z)
        assert min(hits)>=4.40,min(hits)
        assert not np.any((np.abs(x)<2.23)&(z<2.54))
        print("CLEAR",len(hits),min(hits),max(hits))
    if name=="RescueCage":
        assert pins['Gate'].parent==pins['Cage']
        assert pins['Hook'].parent==pins['Cage']
        hits=[geo.ray_cast(V((xx,yy,1.84)), -UP,2.)[0].z for xx in [-.28,.0,.28] for yy in [-.18,.0,.18]]
        assert min(hits)>.175 and max(hits)<.194,hits
        for j in range(11):
            angle=-j*pi/20.
            pins['Gate'].rotation_euler.z=angle
            bpy.context.view_layer.update()
            if j==10:
                # Right-angled leaf lies outside the entry strip.
                lowx=min(abs((o.matrix_world@v.co).x) for o in pins['Gate'].children for v in o.data.vertices)
                assert lowx>.53,lowx
    print("MINE VERIFIED",name,len(faces),*(round(v,3) for v in extent),flush=True)


for n in MODELS:
    check(n)
