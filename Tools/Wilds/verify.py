"""Independent two-thread Blender checks for Echo Atlas locomotion and mount sockets."""
from pathlib import Path
import sys

sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from build import SUBJECTS, MODEL_DIR
from poses import fold

ALLOWED={"matte","wood","bark","paint","plaster","brick","stone","roof","tile","metal","brass","ceramic",
         "glass","glow","eye","fabric","leather","fur","hair","skin","leaf","needle","petal","flower",
         "grass","stem","fruit","moss","water","snow"}
QUADS={"Boar","Pony","GaleWing","FrostWolf","Sheep","Cow","Fox","Hound","TideTortoise"}
BOSSES={"CrystalCrab","TideTortoise"}


def node(key):
    return bpy.data.objects["WP_"+key]


def socket(key,target):
    x,y,z=node(key).matrix_world.translation
    assert np.allclose([-x,z,-y],target,atol=.0015),(key,(-x,z,-y),target)


def chain(*names):
    for p,q in zip(names,names[1:]):
        assert node(q).parent==node(p),(p,q)


def points(obj):
    data=np.empty(len(obj.data.vertices)*3,np.float32)
    obj.data.vertices.foreach_get("co",data)
    m=np.asarray(obj.matrix_world)
    return data.reshape((-1,3))@m[:3,:3].T+m[:3,3]


def union(meshes,key):
    sub=[node(key)]+list(node(key).children_recursive)
    return np.concatenate([points(o) for o in meshes if o.parent in sub])


def raymesh(meshes):
    verts=[]
    faces=[]
    for ob in meshes:
        xyz=points(ob)
        indices=np.empty(3*len(ob.data.loop_triangles),np.int32)
        ob.data.loop_triangles.foreach_get('vertices',indices)
        faces.extend((indices.reshape(-1,3)+len(verts)).tolist())
        verts.extend(xyz.tolist())
    return BVHTree.FromPolygons(verts,faces,all_triangles=True)


def check_mount(name,meshes):
    flight=name=="GaleWing"
    center=(0,1.56,-.08) if flight else (0,1.23,-.022)
    socket("Seat",center)
    tree=raymesh(meshes)
    hit=tree.ray_cast(Vector((0,-center[2],center[1]+.42)),Vector((0,0,-1)),.6)
    assert hit[0] and abs(hit[0].z-center[1])<.024,(name,hit)
    for side,s in [("L",-1),("R",1)]:
        socket("Stirrup"+side,(s*.33,1.018,.024) if flight else (s*.303,.725,.062))
        socket("Grip"+side,(s*.134,1.723,.261) if flight else (s*.131,1.395,.304))
        chain("Body","Seat")
        chain("Body","Grip"+side)
        chain("Body","Stirrup"+side)
    if flight:
        chain("Body","WingL","WingTipL")
        chain("Body","WingR","WingTipR")
        span=np.ptp(union(meshes,"Body")[:,0])
        fold()
        bpy.context.view_layer.update()
        folded=np.ptp(union(meshes,"Body")[:,0])
        assert 5.8<span<6.3 and folded<2.26,(span,folded)
        print("WING span",round(span,3),"folded",round(folded,3))


def check_boss(name,meshes):
    for part in ("PlateL","PlateR","BackPlate"):
        chain("Body","Armor",part)
        assert len(union(meshes,part))>75
    chain("Body","Core")
    if name=="CrystalCrab":
        socket("Core",(0,1.03,.91))
        for side in "LR":
            chain("Body","Arm"+side,"Claw"+side,"Pincer"+side)
        origin=Vector((0,-1.68,1.03))
    else:
        socket("Core",(0,1.98,2.37))
        chain("Body","Platform","House","Banner")
        socket("Platform",(0,2.55,0))
        socket("House",(0,2.55,-1.11))
        origin=Vector((0,-3.72,1.98))
        for suffix,s in [("L",-1),("R",1)]:
            for key in ["Fore","Hind"]:
                chain("Body",key+suffix,key+"Lock"+suffix)
                socket(key+"Lock"+suffix,(s*2.04,.72,1.47) if key=="Fore" else (s*2.07,.68,-1.34))
        supports=raymesh([o for o in meshes if o.parent==node("Platform")])
        hits=[]
        for x in [-1.36,-.64,0,.64,1.36]:
            for y in [-2.20,-1.78,-1.15,-.77,-.26]:
                p=supports.ray_cast(Vector((x,y,4.21)),Vector((0,0,-1)),1.94)[0]
                if p:
                    hits.append(p.z)
        assert len(hits)==25 and min(hits)>2.535 and max(hits)<2.59,hits
        print("DECK samples",len(hits),"range",round(min(hits),4),round(max(hits),4))
    armor=[node("Armor")]+list(node("Armor").children_recursive)
    head=Vector((0,1,0))
    covered=raymesh([o for o in meshes if o.parent in armor]).ray_cast(origin,head,2.5)[3]
    exposed=raymesh([o for o in meshes if o.parent==node("Core")]).ray_cast(origin,head,2.5)[3]
    after=raymesh([o for o in meshes if o.parent not in armor]).ray_cast(origin,head,2.5)[3]
    assert covered is not None and exposed is not None and covered<exposed,(name,covered,exposed)
    assert abs(after-exposed)<.006,(name,after,exposed)
    print("BOSS",name,"covered",round(covered,3),"exposed",round(after,3))


def check(name):
    bpy.ops.wm.open_mainfile(filepath=str(MODEL_DIR/(name+".blend")),load_ui=False,use_scripts=False)
    scene=bpy.context.scene
    assert scene.unit_settings.scale_length==1 and node("Body").parent is None
    meshes=[o for o in scene.objects if o.type=="MESH"]
    assert all(o.type in ("EMPTY","MESH") for o in scene.objects)
    for mesh_obj in meshes:
        assert mesh_obj.parent and mesh_obj.parent.name.startswith("WP_")
        mesh=mesh_obj.data
        assert not mesh.validate(clean_customdata=False),(name,mesh_obj.name)
        assert len(mesh.loop_triangles)>0
        for mat in mesh.materials:
            assert mat.name.partition("_")[0].lower() in ALLOWED,mat.name
            shader=next(n for n in mat.node_tree.nodes if n.type=="BSDF_PRINCIPLED")
            assert tuple(shader.inputs['Base Color'].default_value)==tuple(mat.diffuse_color)
            if shader.inputs['Base Color'].is_linked:
                assert "Tint" in mesh.color_attributes
        if 'Tint' in mesh.color_attributes:
            attr=mesh.color_attributes["Tint"]
            colors=np.empty(len(attr.data)*4,np.float32)
            attr.data.foreach_get("color",colors)
            assert np.isfinite(colors).all() and colors.max()<=1.001 and colors.min()>=0.
    xyz=union(meshes,"Body")
    dims=np.ptp(xyz,axis=0)
    assert np.isfinite(xyz).all() and -.012<xyz[:,2].min()<.012,(name,xyz[:,2].min())
    assert .14<dims.min() and dims.max()<8.5
    if name in QUADS:
        chain("Body","Head","Jaw")
        chain("Head","Blink")
        chain("Body","Tail","Tip")
        for side in "LR":
            for upper,lower in [("Fore","Wrist"),("Hind","Hock")]:
                chain("Body",upper+side,lower+side)
                assert abs(union(meshes,lower+side)[:,2].min())<.012,(name,lower+side)
    if name in ["SilkSpider","CrystalCrab"]:
        for s in "LR":
            for n in range(1,5 if name=="SilkSpider" else 4):
                key=str(n)+s
                chain("Body","Leg"+key,"Knee"+key)
                assert abs(union(meshes,"Knee"+key)[:,2].min())<.012
    if name in BOSSES:
        check_boss(name,meshes)
    if name in ("Pony","GaleWing"):
        check_mount(name,meshes)
    if name in ("Hen","Owl"):
        chain("Body","Head","Blink")
        for s in "LR":
            chain("Body","Wing"+s)
            chain("Body","Leg"+s)
    if name=="HelperBot":
        chain("Body","Head","Blink")
        chain("Body","Rotor")
        for s in "LR":
            chain("Body","Arm"+s,"Hand"+s)
            chain("Body","Wheel"+s)
    if name=="Slime":
        for k in ("Blink","Core","Sprout"):
            chain("Body",k)
    count=sum(len(o.data.loop_triangles) for o in meshes)
    assert 2500<count<175000
    print("WILD VERIFIED",name,count,*(round(x,3) for x in dims),flush=True)


if __name__=="__main__":
    for name in SUBJECTS:
        check(name)
