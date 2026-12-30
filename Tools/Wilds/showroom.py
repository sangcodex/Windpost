"""A temporary mixed-light model inspection stage; none of it is saved to disk."""
from forms import *


def lamp(label,center,offset,size,power,tone,span):
    data=bpy.data.lights.new(label,"AREA")
    data.shape='DISK'
    data.color=tone
    data.energy=power*span*span
    data.size=size*span
    obj=bpy.data.objects.new(label,data)
    bpy.context.collection.objects.link(obj)
    obj.location=center+V(offset)*span
    obj.rotation_euler=(center-obj.location).to_track_quat('-Z','Y').to_euler()


def shot(name,center,extents,args):
    scene=bpy.context.scene
    scene.render.engine='CYCLES'
    scene.cycles.device='CPU'
    scene.cycles.samples=3
    scene.cycles.max_bounces=2
    scene.cycles.diffuse_bounces=2
    scene.cycles.glossy_bounces=1
    scene.cycles.use_denoising=True
    scene.render.resolution_x=724
    scene.render.resolution_y=520
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGB'
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    scene.view_settings.exposure=-.2
    scene.world=bpy.data.worlds.new("Lake skylight")
    scene.world.color=(.23,.32,.465)
    span=max(extents)
    bpy.ops.mesh.primitive_plane_add(size=span*200,location=(0,0,-.004))
    stage=bpy.context.active_object
    velvet=bpy.data.materials.new("Canvas")
    velvet.diffuse_color=(.34,.394,.45,1.)
    velvet.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value=velvet.diffuse_color
    stage.data.materials.append(velvet)
    lamp("Window",center,(-.67,-1.04,1.59),1.04,103,(1.,.81,.63),span)
    lamp("Sky",center,(1.1,-.72,.71),1.54,39,(.63,.81,1.),span)
    lamp("Rim",center,(.41,1.026,1.19),.893,115,(1.,.77,.46),span)
    lens=bpy.data.cameras.new("Pose")
    camera=bpy.data.objects.new("Pose",lens)
    bpy.context.collection.objects.link(camera)
    scene.camera=camera
    yaw=.67
    tilt=.252 if name not in ("TideTortoise","SilkSpider") else .459
    if "reverse" in args:
        yaw=-2.346
        tilt=.442
    if "front" in args:
        yaw=-.092
    if "side" in args:
        yaw=1.43
    if "flight" in args:
        tilt=.616
        yaw=-.292
    angle=V((sin(yaw)*cos(tilt),-cos(yaw)*cos(tilt),sin(tilt)))
    distance=span*3.2
    camera.location=center+angle*distance
    camera.rotation_euler=(-angle).to_track_quat('-Z','Y').to_euler()
    lens.lens=72. if name=="TideTortoise" else (84. if name=="GaleWing-fold" else 97.)
    scene.render.filepath=str(OUT/(name+"-"+next((a for a in ["front","side","reverse","flight"] if a in args),"review")+".png"))
    bpy.ops.render.render(write_still=True)
