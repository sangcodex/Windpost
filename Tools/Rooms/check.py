"""Review room layers in an isolated studio with camera at player eye height."""
import bpy
import sys
from pathlib import Path
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/".local"/"Rooms"
OUT.mkdir(exist_ok=True,parents=True)


def link(name):
    path=ROOT/'ArtSource'/'Rooms'/(name+'.blend')
    with bpy.data.libraries.load(str(path)) as (src,dst):
        dst.objects=src.objects
    for obj in dst.objects:
        bpy.context.collection.objects.link(obj)


def light(xyz,power,radius,color):
    data=bpy.data.lights.new("Practical",'POINT')
    ob=bpy.data.objects.new("Practical",data)
    bpy.context.collection.objects.link(ob)
    ob.location=xyz
    data.energy=power
    data.shadow_soft_size=radius
    data.color=color


def inspect(name,shot):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    link("Room")
    if name!="Room":
        link(name)
    for mat in bpy.data.materials:
        if not mat.name.startswith(("Glass_","Glow_")):
            continue
        pbr=mat.node_tree.nodes.get("Principled BSDF")
        pbr.inputs["Emission Color"].default_value=mat.diffuse_color
        pbr.inputs["Emission Strength"].default_value=2.5 if mat.name.startswith("Glass_") else 3.4
    sc=bpy.context.scene
    sc.render.engine="CYCLES"
    sc.cycles.samples=4
    sc.cycles.use_denoising=True
    sc.cycles.max_bounces=2
    sc.cycles.glossy_bounces=1
    sc.cycles.diffuse_bounces=2
    sc.render.resolution_percentage=100
    sc.render.resolution_x=880
    sc.render.resolution_y=540
    sc.render.image_settings.file_format="PNG"
    sc.view_settings.view_transform="AgX"
    sc.view_settings.look="AgX - Medium High Contrast"
    sc.view_settings.exposure=.19
    m=(1.,.685,.36)
    light((0,0,2.564),350,.66,m)
    light((0,2.394,.602),79,.32,(1,.226,.066))
    for x in [-3.38,3.38]:
        for y in [-1.47,1.47]:
            light((x,y,2.058),127,.69,(.78,.897,1.))
    for x in [-1.11,1.11]:
        light((x,-2.946,1.77),44,.29,m)
    if "WP_Pendulum" in bpy.data.objects:
        bpy.data.objects['WP_Pendulum'].rotation_euler.y=.101
        bpy.data.objects['WP_ClockHour'].rotation_euler.y=.955
        bpy.data.objects['WP_ClockMinute'].rotation_euler.y=-.53
    cam=bpy.data.cameras.new("Indoor")
    ob=bpy.data.objects.new("Indoor",cam)
    bpy.context.collection.objects.link(ob)
    sc.camera=ob
    xyz,point,lens={
        "front":((0,-2.958,1.528),(0,2.0,1.443),23),
        "rear":((0,1.94,1.52),(0,-2.56,1.39),21),
        "left":((.083,-1.7,1.54),(-2.86,.95,1.287),23),
        "right":((.114,-1.93,1.551),(3.05,.9,1.17),23),
        "hearth":((.38,.41,1.43),(0,2.945,1.396),26),
        "desk":((-.766,-.27,1.56),(-2.443,.42,1.016),26),
        "case":((-1.956,1.877,1.571),(-2.491,2.99,1.43),27),
        "clock":((1.749,-1.136,1.458),(2.616,-3.11,1.476),23),
        "bakery":((-1.266,1.477,1.591),(-2.47,2.99,1.316),26),
    }[shot]
    ob.location=xyz
    ob.rotation_euler=(Vector(point)-Vector(xyz)).to_track_quat('-Z','Y').to_euler()
    cam.lens=lens
    sc.render.filepath=str(OUT/(name+"-"+shot+".png"))
    bpy.ops.render.render(write_still=True)


args=sys.argv[sys.argv.index("--")+1:]
inspect(*args)
