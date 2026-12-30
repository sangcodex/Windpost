"""Validate shipped characters and their working-pose pivots directly in Blender."""
from pathlib import Path
import sys
import math

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import numpy as np

root = Path(__file__).resolve().parents[2] / "ArtSource" / "Characters"
people = ["Courier","Baker","Florist","Keeper"]
pets = ["Cat","CatSit","CatNap"]
animals = ["Tern","Trout"]
allowed = set("Matte Wood Bark Paint Plaster Brick Stone Roof Tile Metal Brass Ceramic Glass Glow Eye Fabric Leather Fur Hair Skin Leaf Needle Petal Flower Grass Stem Fruit Moss".split())


def silhouette(meshes,subject):
    """Cast the same orthographic grid at each LOD. The person grid is about 40 pixels high."""
    vertices=[]
    triangles=[]
    colors=[]
    offset=0
    for obj in meshes:
        mesh=obj.data
        coords=np.empty(3*len(mesh.vertices),np.float32)
        mesh.vertices.foreach_get("co",coords)
        matrix=np.asarray(obj.matrix_world)
        vertices.extend((coords.reshape((-1,3))@matrix[:3,:3].T+matrix[:3,3]).tolist())
        indices=np.empty(len(mesh.loop_triangles)*3,np.int32)
        mesh.loop_triangles.foreach_get("vertices",indices)
        loops=indices.reshape((-1,3))
        triangles.extend((loops+offset).tolist())
        palette=np.array([mat.diffuse_color[:3] for mat in mesh.materials],np.float32)
        codes=np.empty(len(mesh.loop_triangles),np.int32)
        mesh.loop_triangles.foreach_get("material_index",codes)
        paint=palette[codes]
        if 'Tint' in mesh.color_attributes:
            tint=np.empty(len(mesh.vertices)*4,np.float32)
            mesh.color_attributes["Tint"].data.foreach_get("color",tint)
            paint*=tint.reshape((-1,4))[loops,:3].mean(axis=1)
        colors.append(paint)
        offset+=len(mesh.vertices)
    shades=np.concatenate(colors)
    tree=BVHTree.FromPolygons(vertices,triangles,all_triangles=True)
    unit=.041 if subject in people else (.026 if subject in pets else .024)
    reach=1.1 if subject in people else .61
    half=math.ceil(reach/unit)
    center=Vector((0,0,.79 if subject in people else (.268 if subject in pets else .12)))
    samples=[]
    for yaw,tilt in [(.23,.14),(1.261,.51),(3.58,.73)]:
        ray=Vector((math.sin(yaw)*math.cos(tilt),math.cos(yaw)*math.cos(tilt),-math.sin(tilt)))
        side=ray.cross(Vector((0,0,1))).normalized()
        up=side.cross(ray)
        start=center-ray*2.
        hit=np.full((55,55,3),-1.,np.float32)
        for i in range(-half,half+1):
            line=start+up*(i*unit)
            for j in range(-half,half+1):
                index=tree.ray_cast(line+side*(j*unit),ray,4.)[2]
                if index is not None:
                    hit[27+i,27+j]=shades[index]
        assert np.any(hit>=0),subject
        samples.append(hit)
    return samples


def check_material(mat,tint):
    tree=mat.node_tree
    shader=next(node for node in tree.nodes if node.type=="BSDF_PRINCIPLED")
    base=shader.inputs["Base Color"]
    assert tuple(base.default_value)==tuple(mat.diffuse_color),mat.name
    assert shader.inputs["Roughness"].default_value==mat.roughness,mat.name
    assert shader.inputs["Metallic"].default_value==mat.metallic,mat.name
    if base.is_linked:
        mix=base.links[0].from_node
        assert tint and mix.type=="MIX_RGB" and mix.blend_type=="MULTIPLY",mat.name
        assert mix.inputs[0].default_value==1. and tuple(mix.inputs[1].default_value)==tuple(mat.diffuse_color)
        attr=mix.inputs[2].links[0].from_node
        assert attr.type=="VERTEX_COLOR" and attr.layer_name=="Tint",mat.name


def check(name,far=False):
    label=name+("_Far" if far else "")
    bpy.ops.wm.open_mainfile(filepath=str(root / (label+".blend")),load_ui=False,use_scripts=False)
    scene=bpy.context.scene
    assert scene.unit_settings.scale_length==1
    nodes={o.name.removeprefix("WP_"):o for o in scene.objects if o.type=="EMPTY"}
    required={"Body","Head"}
    if name in people:
        required.update(("Spine","Blink","Scarf","Bag"))
        for s in "LR":
            required.update(k+s for k in ["Arm","Elbow","Hand","Coat","Leg","Knee","Foot"])
    elif name in pets:
        required.update(("Blink","Tail","Tip","Bell"))
        for s in "LR":
            required.update(k+s for k in ["Ear","Fore","Wrist","Hind","Hock"])
    elif name=="Trout":
        required.update(("Tail","FinL","FinR"))
    elif name=="Tern":
        required.update(("WingL","WingR"))
    assert required==set(nodes), (name, required^set(nodes))
    assert nodes["Body"].parent is None
    meshes=[]
    for ob in scene.objects:
        if ob.type=="EMPTY":
            continue
        assert ob.type=="MESH" and ob.parent and ob.parent.name.startswith("WP_"), ob.name
        mesh=ob.data
        assert not mesh.validate(clean_customdata=False), ob.name
        assert all(mat.name.split("_")[0] in allowed for mat in mesh.materials), ob.name
        assert len(mesh.loop_triangles)>0
        for mat in mesh.materials:
            check_material(mat,"Tint" in mesh.color_attributes)
        if 'Tint' in mesh.color_attributes:
            attr=mesh.color_attributes['Tint']
            assert attr.domain=="POINT" and attr.data_type=="FLOAT_COLOR"
            colors=np.empty(len(attr.data)*4,np.float32)
            attr.data.foreach_get("color",colors)
            assert colors.min()>=0 and colors.max()<=1.001,ob.name
            if colors.min()<1.:
                for mat in mesh.materials:
                    bsdf=next(node for node in mat.node_tree.nodes if node.type=="BSDF_PRINCIPLED")
                    assert bsdf.inputs["Base Color"].is_linked,mat.name
        meshes.append(ob)
    coords=[ob.matrix_world@Vector(x) for ob in meshes for x in ob.bound_box]
    assert all(math.isfinite(x) for p in coords for x in p)
    if name not in animals:
        assert -.003<=min(p.z for p in coords)<=.004
    if name in people:
        assert 1.48<max(p.z for p in coords)<1.86
    count=sum(len(ob.data.loop_triangles) for ob in meshes)
    if far:
        low,high=(10000,20000) if name in people else ((8000,15000) if name in pets else (700,1300))
        assert low<=count<=high,(name,count)
    else:
        assert (5000 if name in animals else 30000)<count<130000
    rig={joint:(node.parent.name if node.parent else "",tuple(tuple(row) for row in node.matrix_local)) for joint,node in nodes.items()}
    tinted={ob.name for ob in meshes if "Tint" in ob.data.color_attributes}
    used={ob.parent.name for ob in meshes}
    print("CHARACTER VERIFIED",label,len(nodes),count,flush=True)
    extents=np.asarray(coords)
    bounds=np.stack([extents.min(axis=0),extents.max(axis=0)])
    return rig,tinted,used,count,np.stack(silhouette(meshes,name)),bounds


contact=[]
for name in people+pets+animals:
    near=check(name)
    far=check(name,True)
    assert near[:3]==far[:3],(name,"bind transform, mesh attachment or tint mismatch")
    assert np.max(np.abs(near[5]-far[5]))<.034, (name,"bounds drift",near[5]-far[5])
    a,b=near[4],far[4]
    left,right=a[...,0]>=0,b[...,0]>=0
    overlap=(left&right).sum(axis=(1,2))/(left|right).sum(axis=(1,2))
    visible=left&right
    error=np.abs(a[visible]**(1/2.2)-b[visible]**(1/2.2)).mean()
    print("LOD VERIFIED",name,"triangles",near[3],far[3],"silhouette",np.round(overlap,4),
          "tone_error",round(float(error),4),flush=True)
    assert overlap.min()>(.82 if name in animals else .92),(name,overlap)
    assert error<(.16 if name in animals else .10),(name,error)
    if "--proof" in sys.argv:
        contact.append(np.vstack([row for pair in zip(a,b) for row in pair][::-1]))
if contact:
    rgb=np.hstack(contact)
    rgb[rgb<0]=.22
    output=root.parents[1]/".local"/"Characters"
    output.mkdir(exist_ok=True,parents=True)
    image=bpy.data.images.new("Silhouette check",width=rgb.shape[1],height=rgb.shape[0],float_buffer=True)
    image.pixels.foreach_set(np.dstack((rgb,np.ones(rgb.shape[:2],np.float32))).reshape(-1))
    image.filepath_raw=str(output/"lod-40.png")
    image.file_format="PNG"
    image.save()
print("All character assets verified",flush=True)
