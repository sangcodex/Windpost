"""A temporary mineral gallery using only saved Deepwork source files."""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build import *
from studio import light

reset(94)
items=[("Gantry",(-1.86,.639,.0),-.057,1.),("RescueCage",(-1.832,.538,.114),.067,1.),
       ("Survey",(2.832,.35,0.),-.37,1.36),("Signal",(.369,-.849,.0),.074,1.),
       ("Quartz",(4.409,-.811,.0),.24,1.08),("Glowcap",(1.489,-1.087,0.),.17,1.27)]
if "detail" in sys.argv:
    items=[("Survey",(0,.442,0.),-.061,1.),("Signal",(-1.325,.0,.0),.311,1.),
           ("Glowcap",(.226,-.466,.0),.217,1.),("Quartz",(1.64,.23,.0),-.26,.87)]
for name,pos,rot,scale in items:
    with bpy.data.libraries.load(str(FOLDER/(name+".blend"))) as (src,dst):
        dst.objects=src.objects
    for obj in dst.objects:
        bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.update()
    for obj in dst.objects:
        if not obj.parent:
            matrix=Matrix.Translation(V(pos)) @ Matrix.Rotation(rot,4,'Z') @ Matrix.Scale(scale,4)
            obj.matrix_world=matrix @ obj.matrix_world
for mat in bpy.data.materials:
    if not mat.node_tree or not mat.name.startswith(("Eye_","Glow_")):
        continue
    shader=mat.node_tree.nodes['Principled BSDF']
    shader.inputs["Emission Color"].default_value=mat.diffuse_color
    shader.inputs["Emission Strength"].default_value=1.384 if mat.name.startswith("Eye_") else 3.357
scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.cycles.device='CPU'
scene.cycles.samples=3
scene.cycles.max_bounces=2
scene.cycles.use_denoising=True
scene.render.resolution_x=938
scene.render.resolution_y=528
scene.render.resolution_percentage=100
scene.render.image_settings.file_format="PNG"
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
scene.world=bpy.data.worlds.new("Sky")
scene.world.node_tree.nodes.get("Background").inputs[0].default_value=(.221,.312,.451,1.)
bpy.ops.mesh.primitive_plane_add(size=140,location=(0,0,-.018))
tile=bpy.context.active_object
mat=bpy.data.materials.new('Neutral')
mat.node_tree.nodes['Principled BSDF'].inputs["Base Color"].default_value=(.183,.229,.267,1.)
tile.data.materials.append(mat)
light('SUN',(5,-7,6),(0,0,0),3.137,(1,.753,.514),.123)
light('AREA',(-5,4,7),(0,0,1.54),1217.,(.395,.716,1.),4.22)
camera=bpy.data.cameras.new("Study")
ob=bpy.data.objects.new("Study",camera)
scene.collection.objects.link(ob)
scene.camera=ob
center=V((.0,.0,.921 if "detail" in sys.argv else 2.307))
ob.location=center+V((2.14,-15,3.137))
ob.rotation_euler=(center-ob.location).to_track_quat('-Z','Y').to_euler()
camera.type='ORTHO'
camera.ortho_scale=4.49 if "detail" in sys.argv else 11.56
scene.render.filepath=str(ROOT/".local"/"Wilds"/"Deepwork"/("detail.png" if "detail" in sys.argv else "gallery.png"))
bpy.ops.render.render(write_still=True)
