"""Single low-cost shipyard still. Never saves the temporary lighting or water plane."""
from pathlib import Path
import argparse
import sys

import bpy
from mathutils import Vector

root = Path(__file__).resolve().parents[2]
output = root / '.local/Harbor'
output.mkdir(parents=True, exist_ok=True)
parser = argparse.ArgumentParser()
parser.add_argument('name', choices=['Ferry','Skiff','Dock','PaperBoat'])
parser.add_argument('--side', type=int, default=0)
parser.add_argument('--size', type=int, default=760)
parser.add_argument('--samples',type=int,default=3)
opts = parser.parse_args(sys.argv[sys.argv.index('--') + 1:])
bpy.ops.wm.open_mainfile(filepath=str(root/'ArtSource/Harbor'/(opts.name+'.blend')),load_ui=False)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = opts.samples
scene.cycles.max_bounces = 2
scene.cycles.diffuse_bounces = 1
scene.cycles.glossy_bounces = 1
scene.cycles.use_denoising = True
scene.render.resolution_x = opts.size
scene.render.resolution_y = int(opts.size * .82)
scene.render.resolution_percentage = 100
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'AgX - Medium High Contrast'
scene.world = bpy.data.worlds.new('Lake ambience')
background = scene.world.node_tree.nodes['Background']
background.inputs[0].default_value = (.674,.787,1.,1)
background.inputs[1].default_value = .72
sun = bpy.data.lights.new('Sun','SUN')
sun.angle = .081
sun.energy = 5.2
sun.color = (1.,.87,.732)
light = bpy.data.objects.new('Sun',sun)
scene.collection.objects.link(light)
light.rotation_euler = Vector((-5.,2.95,-6.4)).to_track_quat('-Z','Y').to_euler()
cam = bpy.data.cameras.new('Inspector')
camera = bpy.data.objects.new('Inspector',cam)
scene.collection.objects.link(camera)
scene.camera = camera
cam.type = 'ORTHO'
settings = {
    'Dock': [(0,0,.53),7.94, -1.06],
    'Ferry': [(0,0,2.718),7.97, 0.0],
    'PaperBoat': [(0,0,.06),.755,.0],
    'Skiff': [(0,0,.17),5.51,.0],
}
pos, cam.ortho_scale, level = settings[opts.name]
axis = [Vector((1.,-.56,.51)),Vector((-.61,.61,.76)),Vector((1.,.16,.19)),Vector((.34,-.45,1.25))][opts.side]
if opts.name=='Ferry':
    axis.z *= .57
camera.location = Vector(pos) + axis*15
camera.rotation_euler = (-axis).to_track_quat('-Z','Y').to_euler()
bpy.ops.mesh.primitive_plane_add(size=300.,location=(0,0,level))
stage = bpy.context.object
mat = bpy.data.materials.new('Background')
mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.078,.365,.413,1.)
stage.data.materials.append(mat)
scene.render.image_settings.file_format = 'PNG'
scene.render.filepath = str(output/(opts.name+str(opts.side)+'.png'))
bpy.ops.render.render(write_still=True)
